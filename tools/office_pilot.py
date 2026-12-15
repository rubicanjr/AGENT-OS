"""Single-purpose D-205 pilot. Only paired Control calls submit, never the dispatcher."""
import http.client
import json
import os
import re
import subprocess
import threading
import time
from pathlib import Path

import d205_evidence as evidence
import office_stream as stream

DECISION = "D-209"
TASK = re.compile(r"D205-[A-Z0-9][A-Z0-9_-]{0,17}")
SESSION = re.compile(r"devin-[a-f0-9]{32}")
LOCK = threading.RLock()
PROMPT = "D-205’in temiz Windows kurulumu için gerekli dosyaları, her birinin repo içindeki yolunu ve dayandığı belge satırlarını çıkar."


def journal():
    path = Path(stream.stream_path())
    root = Path(stream.ROOT).resolve()
    if (not path.is_absolute() or path.name != "pilot.jsonl" or path.parent.parent != root
            or not re.fullmatch(r"\.d209-[a-z0-9_-]+", path.parent.name)
            or not path.parent.is_dir() or path.resolve() != path or path.is_symlink()
            or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1))):
        raise ValueError("isolated_journal_required")
    return path


def available():
    try:
        journal()
        return True
    except (OSError, ValueError, RuntimeError):
        return False


def schema():
    text = {"type": "string"}
    number = {"type": "integer"}
    def record(**props):
        return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}

    row = record(path=text, source_line=number, doc_lines={"type": "array", "items": number})
    return record(task_id=text, source_sha=text, report_blob=text, server_blob=text,
                  files={"type": "array", "items": row})


def request_body(task, sha):
    prompt = f"""BUILDER, read-only task {task} in rubicanjr/AGENT-OS. {PROMPT}
In your own VM run git worktree add --detach ../{task} {sha} from the repo root.
Work only in that separate directory. Stop if git rev-parse HEAD differs from {sha}.
Read {evidence.REPORT} (clean Windows installation) and {evidence.SERVER} there.
Return task_id, source_sha from HEAD, report_blob and server_blob from git rev-parse HEAD:path
for the two respective files, and files containing repo-relative path (forward slashes),
source_line (declaration in serve.py) and doc_lines (the four consecutive PowerShell lines
from the foreach reading serve.py through the relative path assignment). Use 1-based lines.
Report only the local files needed for the custom scene. No edits, PR, other sessions or services."""
    return {"prompt": prompt, "repos": ["rubicanjr/AGENT-OS"], "max_acu_limit": 1,
            "memory_enabled": False, "structured_output_schema": schema()}


def api(body=None, session=None):
    org = os.environ.get("DEVIN_ORG_ID", "")
    key = os.environ.get("DEVIN_API_KEY")
    if not re.fullmatch(r"org-[a-f0-9]{32}", org) or not key:
        raise PermissionError("api_unavailable")
    # Operational prerequisite: account operator confirmed provider-side overage block.
    if os.environ.get("AGENT_OS_PILOT_QUOTA_ONLY") != "confirmed":
        raise PermissionError("quota_unconfirmed")
    endpoint = f"/v3/organizations/{org}/sessions"
    if session:
        if not SESSION.fullmatch(session):
            raise ValueError("session")
        endpoint += "/" + session
    conn = http.client.HTTPSConnection("api.devin.ai", timeout=15)
    try:
        headers = {"Authorization": "Bearer " + key, "Content-Type": "application/json"}
        conn.request("GET" if session else "POST", endpoint, None if session else json.dumps(body), headers)
        response = conn.getresponse()
        if response.status != 200:
            raise OSError("api_error")
        data = json.loads(response.read(262145))
        if not isinstance(data, dict) or data.get("org_id") != org:
            raise ValueError("organization")
        return data
    finally:
        conn.close()


def events():
    path = journal()
    if not path.exists():
        return []
    items, error = stream.read_events_safe(str(path))
    if error or any(e.action == stream.SENT for e in items):
        raise ValueError("unreadable_journal")
    return items


def card_for(task):
    with LOCK:
        for event in reversed(events()):
            if event.task_id != task:
                continue
            if event.decision_id != DECISION or not event.action.startswith(stream.TRANS):
                raise ValueError("task_conflict")
            card = json.loads(event.detail)
            if card["task_id"] != task or event.action != stream.TRANS + card["state"]:
                raise ValueError("card_conflict")
            return card
    return None


def record(card, state, verdict, role="SYSTEM"):
    with LOCK:
        card.update(state=state, verification=verdict)
        result = stream.emit(DECISION, card["task_id"], role, stream.TRANS + state,
                             "OK", json.dumps(card, ensure_ascii=False), str(journal()))
        if result["status"] != "WRITTEN":
            raise OSError("journal_failed")


def collect(card, fetch, pause=time.sleep):
    try:
        for _ in range(120):
            data = fetch(session=card["session_id"])
            if data.get("session_id") != card["session_id"]:
                record(card, "ON_HOLD", "session_mismatch")
                return
            status, detail = data.get("status"), data.get("status_detail")
            if status == "running" and detail == "finished":
                output = data.get("structured_output")
                sha = card["source_sha"]
                if not isinstance(output, dict) or not evidence.blobs_match(sha, output):
                    record(card, "ON_HOLD", "source_blob_mismatch", "VERIFIER")
                    return
                verdict, card["files"] = evidence.verify(card["task_id"], sha, output)
                state = "WAITING_DECISION" if verdict == "verified" else "ON_HOLD"
                record(card, state, verdict, "VERIFIER")
                return
            if status not in ("new", "claimed", "running", "resuming") or detail not in (None, "working"):
                record(card, "ON_HOLD", "builder_stopped")
                return
            pause(5)
        record(card, "ON_HOLD", "result_timeout")
    except (OSError, http.client.HTTPException, subprocess.SubprocessError, ValueError,
            TypeError, KeyError, IndexError, SyntaxError, RecursionError):
        record(card, "ON_HOLD", "result_unavailable")


def submit(task, fetch=api):
    if not isinstance(task, str) or not TASK.fullmatch(task):
        raise ValueError("task_id")
    with LOCK:
        previous = card_for(task)
        if previous:
            return previous
        for other, state in stream.states(events()).items():
            if TASK.fullmatch(other) and state["decision_id"] == DECISION:
                if state["state"] in ("SCHEDULED", "IN_PROGRESS"):
                    raise BlockingIOError("pilot_busy")
        sha = evidence.source_sha()
        card = dict(task_id=task, source_sha=sha, session_id=None, files=[],
                    report=evidence.REPORT, server=evidence.SERVER)
        # Exclusive reservation survives a crash, timeout or lost HTTP response.
        claim = journal().parent / (task + ".claim")
        with claim.open("x", encoding="ascii") as reservation:
            reservation.write(sha + "\n")
            reservation.flush()
            os.fsync(reservation.fileno())
        record(card, "SCHEDULED", "pending")
    try:
        evidence.reference(sha)
        response = fetch(body=request_body(task, sha))
        sid = response.get("session_id")
        if not isinstance(sid, str) or not SESSION.fullmatch(sid):
            record(card, "ON_HOLD", "missing_session")
        else:
            card["session_id"] = sid
            record(card, "IN_PROGRESS", "pending", "BUILDER")
            threading.Thread(target=collect, args=(card.copy(), fetch), daemon=True).start()
    except PermissionError as exc:
        reason = str(exc) if str(exc) in ("api_unavailable", "quota_unconfirmed") else "access_denied"
        record(card, "ON_HOLD", reason)
    except (OSError, subprocess.SubprocessError, ValueError, http.client.HTTPException,
            TypeError, IndexError, RuntimeError, SyntaxError, AttributeError):
        record(card, "ON_HOLD", "submission_uncertain")
    return card
