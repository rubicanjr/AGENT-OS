#!/usr/bin/env python3
# approvals.py - D-98 approval gate + parallel read / sequential write tool execution.
# D-102 V2: 8 decision variants, exec-policy (hook exit 0/1/2), pause != cancel (checkpoint),
# idempotent resume, permission ordering, live tool opt-in. stdlib only; G-10 additive.
# [CAPABILITY_GAP: approval_timeout, network_mcp_policy_amendment] - sure yapilandirilamaz; amendment parkta.
import fnmatch, json, os, sys
from concurrent.futures import ThreadPoolExecutor
try:
    from redaction import mask_value
    from verification import verify_detail
except ImportError:  # paket olarak ice aktarimda
    from tools.redaction import mask_value
    from tools.verification import verify_detail
_RAW = {"read_file": (0, 1, 1), "edit_file": (0, 1, 0), "run_tests": (0, 1, 0),
        "web_search": (0, 1, 1), "web_extractor": (0, 1, 1), "open_pr": (1, 0, 0),
        "read": (0, 1, 1), "search": (0, 1, 1), "edit": (0, 1, 0)}  # harness plan adlari da bagli
DEFAULT_TOOLS = {k: dict(zip(("needs_approval", "reversible", "read_only"), v)) for k, v in _RAW.items()}
UNKNOWN = {"needs_approval": True, "reversible": False, "read_only": False}  # fail-safe
DECISIONS = ("Approved", "ApprovedForSession", "ApprovedExecpolicyAmendment", "ApprovedMcpPolicyAmendment",
             "NetworkPolicyAmendment", "Denied", "TimedOut", "Abort")  # codex ReviewDecision 8 varyant
PASS_DECISIONS, POLICY_RANK = DECISIONS[:5], {"allow": 1, "prompt": 2, "forbidden": 3}
EXIT = {"allow": 0, "prompt": 1, "forbidden": 2}  # hook exit kodu
WRITE_TOKENS = {"write", "edit", "delete", "exec", "network", "open_pr", "commit", "push"}
SESSION, LIVE_ENV, CHECKPOINT_NAME, _DEFAULT_POLICY = {}, "LIVE_TOOLS", "checkpoint.json", None
_ALIAS = {"session": "ApprovedForSession", "always": "ApprovedForSession", "abort": "Abort"}
_STATUS = {"Denied": "REJECTED", "Abort": "ABORTED"}

class ToolRegistry:
    """Arac -> {needs_approval, reversible, read_only}."""
    def __init__(self, tools=None):
        self.tools = {k: dict(v) for k, v in (tools or DEFAULT_TOOLS).items()}
    def get(self, name): return dict(self.tools.get(str(name), UNKNOWN))
    def needs_approval(self, name): return bool(self.get(name)["needs_approval"])
    def is_reversible(self, name): return bool(self.get(name)["reversible"])
    def is_read_only(self, name): return bool(self.get(name)["read_only"])

def _strings(v):
    if isinstance(v, dict): v = list(v.values())
    if isinstance(v, str): return [v]
    return [s for x in v for s in _strings(x)] if isinstance(v, (list, tuple)) else []

def _json_read(path):
    if os.path.islink(path):  # symlink reddi; bozuk/yok -> {}
        return {}
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}

def prefix_rule(pattern, decision="allow", justification="", match=None, not_match=None):
    """match/not_match yuklenme aninda kosulan inline birim testlerdir (glob derlenir)."""
    if not str(pattern or "").strip() or decision not in POLICY_RANK:
        raise ValueError("pattern/decision gecersiz")
    m, nm = [str(g) for g in (match or [])], [str(g) for g in (not_match or [])]
    bad = [g for g in m + nm if not fnmatch.fnmatch(g.replace("*", "x").replace("?", "x"), g)]
    if bad: raise ValueError("glob derlenemedi: " + bad[0])
    return {"pattern": str(pattern), "decision": decision, "justification": str(justification or ""),
            "match": m, "not_match": nm}

def _rule_hits(rule, tool, args):
    if not fnmatch.fnmatch(str(tool), rule["pattern"]):
        return False
    paths = _strings(args or {})
    if not paths:  # yol yok: yalniz tool-seviyesi kural (match bos) eslesir
        return not rule["match"]
    if any(fnmatch.fnmatch(p, g) for p in paths for g in rule["not_match"]):  # not_match kazanir
        return False
    return (not rule["match"]) or any(fnmatch.fnmatch(p, g) for p in paths for g in rule["match"])

class ExecPolicy:
    """Kural dosyasi -> deterministik exit kodu. forbidden > prompt > allow kazanir."""
    def __init__(self, path=None, rules=None):
        if rules is None:  # yok/bozuk dosya -> kural yok -> prompt (fail-closed)
            d = _json_read(path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "exec_policy.json"))
            rules = d.get("rules") if isinstance(d, dict) else None
        self.rules = [prefix_rule(**r) for r in (rules or [])]
    def check(self, tool_name, args):
        hits = [r for r in self.rules if _rule_hits(r, tool_name, args)]
        if not hits:  # kural yok -> insan onayi (asla ortuk PASS)
            return {"exit": 1, "decision": "prompt", "rule": None, "justification": ""}
        best = max(hits, key=lambda r: POLICY_RANK[r["decision"]])
        return {"exit": EXIT[best["decision"]], "decision": best["decision"], "rule": best,
                "justification": best["justification"]}

def default_policy():
    """tools/exec_policy.json tembel yuklenir; tek ornek paylasilir."""
    global _DEFAULT_POLICY
    if _DEFAULT_POLICY is None: _DEFAULT_POLICY = ExecPolicy()
    return _DEFAULT_POLICY

def checkpoint_path_default():
    return os.environ.get("CHECKPOINT_PATH") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), CHECKPOINT_NAME)

def _maskeli(state):
    # D-265: yalniz messages icindeki serbest metin; devam karari veren alanlar (step, completed_ids, rep, arm, touched_files) aynen
    def mesaj(m):
        if not isinstance(m, dict): return mask_value(m)
        out = {k: v if k in ("role", "name", "tool_call_id") else mask_value(v, k) for k, v in m.items() if k not in ("content", "tool_calls")}
        if "content" in m: out["content"] = mask_value(m["content"], keep=("touched_files",) if m.get("role") == "tool" else ())
        if "tool_calls" in m: out["tool_calls"] = [
            dict(mask_value(c), **{k: c[k] for k in ("id", "type") if k in c}) if isinstance(c, dict) else mask_value(c) for c in m["tool_calls"] or []]
        return out
    return dict(state, messages=[mesaj(m) for m in state["messages"]]) if isinstance(state, dict) and state.get("messages") else state

def save_checkpoint(path, state):
    """0600, symlink reddi, atomik replace. Maskelenemeyen durum yazilmaz (False)."""
    path = path or checkpoint_path_default()
    if os.path.islink(path):
        return False
    try:
        state = _maskeli(state)
        fd = os.open(path + ".tmp", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, sort_keys=True, default=str)
            f.flush(); os.fsync(f.fileno())
        os.replace(path + ".tmp", path); os.chmod(path, 0o600)
        return True
    except (OSError, TypeError, ValueError, RecursionError):
        return False

def load_checkpoint(path=None): return _json_read(path or checkpoint_path_default())

def clear_checkpoint(path=None):
    """Cancel: state silinir. Pause'tan tek farki budur."""
    path = path or checkpoint_path_default()
    try:
        if os.path.exists(path) and not os.path.islink(path): os.remove(path)
        return True
    except OSError:
        return False

def pause_checkpoint(messages, step_index, tool, rep=None, arm=None):
    """Pause aninda diske: messages + tamamlanmis tool_call_id'ler (idempotent resume).
    E1: step = son tamamlanan adim indeksi; completed_ids 1..step DAHIL yazilir."""
    return save_checkpoint(None, {"messages": messages, "step": int(step_index), "tool": tool,
                                  "rep": rep, "arm": arm,
                                  "completed_ids": ["c%d" % k for k in range(1, int(step_index) + 1)]})

def resume_existing(rep=None, arm=None):
    """Varsayilan KAPALI: yalniz CHECKPOINT_RESUME=1 -> (tamamlanmis adimlar, onceki iz).
    E1: completed_ids dolu ise otorite odur; bossa 1..step DAHIL atlanir (off-by-one kapali)."""
    if str(os.environ.get("CHECKPOINT_RESUME", "")).strip().lower() not in ("1", "true", "on", "yes"):
        return set(), None
    ck = load_checkpoint()
    if not ck or ck.get("rep") not in (None, rep) or ck.get("arm") not in (None, arm):
        return set(), None
    ids = [str(x) for x in (ck.get("completed_ids") or [])]
    if ids:
        steps = {int(s[1:]) for s in ids if s.startswith("c") and s[1:].isdigit()}
    else:
        steps = set(range(1, int(ck.get("step") or 0) + 1))
    out = output_from_messages(ck.get("messages") or [])
    return steps, {"tests": out["tests"], "touched_files": out["touched_files"]}

def live_check(url, allow_hosts=()):
    """orca: varsayilan KAPALI; https-only; host allowlist; credential argv/log'da tutulmaz."""
    if str(os.environ.get(LIVE_ENV, "")).strip().lower() not in ("1", "true", "on", "yes"):
        return {"status": "DENIED", "reason": "live_tools_opt_in_required"}
    u = str(url or "")
    if not u.startswith("https://"):
        return {"status": "DENIED", "reason": "https_only"}
    host = u.split("//", 1)[-1].split("/", 1)[0].split("@")[-1].split(":")[0]
    if allow_hosts and host not in allow_hosts:
        return {"status": "DENIED", "reason": "host_not_allowed"}
    return {"status": "ALLOWED", "host": host}

def output_from_messages(messages):
    """Tool mesajlarindan tests/touched_files/text izi cikar."""
    texts, touched, tests = [], [], None
    for m in messages or []:
        if not isinstance(m, dict): continue
        c = m.get("content")
        if isinstance(c, str): texts.append(c)
        d = c if isinstance(c, dict) else None
        if d is None:
            try: d = json.loads(c) if isinstance(c, str) else None
            except ValueError: d = None
        if isinstance(d, dict) and m.get("role") == "tool":  # D-168: test izi yalniz arac mesajindan
            tests = d.get("tests") or tests
            touched.extend(d.get("touched_files") or [])
    return {"text": "\n".join(texts), "touched_files": touched, "tests": tests}

def tests_status(messages, expected_files=None, skill_id="YOK", evidence=None):
    """Fail-closed: acik 'green' test izi yoksa False."""
    out = output_from_messages(messages)
    if isinstance(evidence, dict):
        out["tests"] = evidence.get("tests") or out.get("tests")
        out["touched_files"] = list(out["touched_files"]) + list(evidence.get("touched_files") or [])
    detail = verify_detail(skill_id, out, expected_files)
    tests = out.get("tests") if isinstance(out.get("tests"), dict) else {}
    return (bool(tests.get("passed")) and int(tests.get("failed") or 0) == 0), detail

def reset_session(): SESSION.clear()

def _verdict(v):
    """approver ciktisi -> (decision, reason). Taninmayan/None -> TimedOut."""
    if isinstance(v, dict):
        d = str(v.get("decision") or "")
        return (d if d in DECISIONS else "TimedOut"), str(v.get("rejection_reason") or "human approval pending")
    if isinstance(v, str):
        s = v.strip()
        if s in DECISIONS:
            return s, ("human approval pending" if s == "TimedOut" else "reviewer: " + s)
        return _ALIAS.get(s.lower(), "TimedOut"), "human approval pending"
    if v is None: return "TimedOut", "human approval pending"
    return ("Approved", "human approval granted") if v else ("Denied", "rejected by user")

def permission_class(tokens):
    """claw-code L38: onde gelen read-only token arkadaki destructive'i aklamaz."""
    names = [str(t).strip().lower() for t in (tokens or []) if str(t).strip()]
    return "write" if any(t in WRITE_TOKENS for t in names) else ("read" if names else "unknown")

def _blocked(tool_name, reason, pol, **extra):
    out = {"status": "BLOCKED", "tool": tool_name, "decision": "Denied", "reason": reason, "policy": pol}
    out.update(extra); return out

def check_approval(tool_name, messages, approver=None, registry=None, expected_files=None,
                   skill_id="YOK", evidence=None, args=None, policy=None, session=None):
    """PASS | BLOCKED | PAUSED | REJECTED | ABORTED. policy exit-2 bloklar, exit-1 onay ister."""
    reg = registry or ToolRegistry()
    pol = policy.check(tool_name, args) if policy is not None else None
    if pol and pol["exit"] == 2:
        return _blocked(tool_name, "exec_policy forbidden: " + (pol["justification"] or ""), pol)
    if not (reg.needs_approval(tool_name) or (pol and pol["exit"] == 1)):
        return {"status": "PASS", "tool": tool_name, "decision": "Approved",
                "reason": "approval not required", "policy": pol}
    cache = SESSION if session is None else session
    green, detail = tests_status(messages, expected_files, skill_id, evidence)
    if not green:  # D-168: test onkosulu HER cagride olculur; oturum onbellegi bunu atlamaz
        return _blocked(tool_name, "tests must pass first", pol,
                        tests=[c for c in detail["checks"] if c["check"] == "tests"])
    if tool_name in cache:  # ApprovedForSession tekrar sormaz (yalniz insan onayinin yerine gecer)
        return {"status": "PASS", "tool": tool_name, "decision": "ApprovedForSession",
                "reason": "session cache", "policy": pol}
    decision, reason = _verdict(approver(tool_name, messages) if callable(approver) else approver)
    out = {"tool": tool_name, "decision": decision, "reason": reason, "policy": pol}
    if decision in PASS_DECISIONS:
        out["status"] = "PASS"
        if decision == "ApprovedForSession": cache[tool_name] = decision
    else:
        out["status"] = _STATUS.get(decision, "PAUSED")
        if out["status"] == "PAUSED": out["reason"] = "human approval pending"
    return out

def policy_block(tool_name, args, index, messages, tracer=None):
    """D-102 hook exit-2: cagriyi bloklar, JSON hata icerigini modele bildirir (loop surer)."""
    pol = default_policy().check(tool_name, args or {})
    if pol["exit"] != 2:
        return None
    cid, text = "c%d" % index, json.dumps(
        {"status": "BLOCKED", "tool": tool_name, "decision": "Denied",
         "reason": "exec_policy forbidden: " + (pol["justification"] or "")}, ensure_ascii=False)
    messages.append({"role": "assistant", "content": "", "tool_calls": [
        {"id": cid, "type": "function", "function": {"name": tool_name}}]})
    messages.append({"role": "tool", "tool_call_id": cid, "name": tool_name, "content": text})
    if tracer is not None:
        tracer.tool(step=index, name=tool_name, blocked="POLICY_EXIT2")
    return text

def cli_approver(tool_name, messages):
    # [CAPABILITY_GAP] human_approval_ui: gercek UI yok; CLI input() ile basit onay.
    try:
        v = input("approve %s? [y/N/always] " % tool_name).strip().lower()
    except (EOFError, OSError):
        return None
    return {"y": "Approved", "yes": "Approved", "always": "ApprovedForSession"}.get(v, False)

def dump_state(state):
    # [CAPABILITY_GAP] state_serialization: JSON var; persistent storage yok.
    return json.dumps(state, ensure_ascii=False, sort_keys=True, default=str)

def load_state(blob):
    try: data = json.loads(blob)
    except (TypeError, ValueError): return {}
    return data if isinstance(data, dict) else {}

def _call_is_write(tc, reg):
    if permission_class([tc.get("name")] + list(tc.get("permissions") or [])) == "write": return True
    return not reg.is_read_only(tc.get("name"))  # read+write -> write oncelikli (ordering invariant)

def split_calls(tool_calls, registry=None):
    reg = registry or ToolRegistry()
    read_only, writes = [], []
    for tc in tool_calls or []:
        (writes if _call_is_write(tc, reg) else read_only).append(tc)
    return read_only, writes

def _safe(exec_fn, tc):
    try:
        r = exec_fn(tc)
        return r if isinstance(r, dict) else {"ok": False, "error": "BAD_RESULT", "text": "", "tokens": 0}
    except Exception as e:  # arac hatasi kosumu durdurmaz; kayit olarak doner
        return {"ok": False, "error": type(e).__name__, "text": "", "tokens": 0}

def run_tools_parallel(tool_calls, exec_fn, registry=None, max_workers=8):
    """read_only paralel, write sirayla. Sonuc girdi sirasiyla ayni."""
    calls = list(tool_calls or [])
    read_only, writes = split_calls(calls, registry)
    done = {}
    if read_only:  # race condition onleme
        pool = max(1, min(int(max_workers), len(read_only)))
        with ThreadPoolExecutor(max_workers=pool) as ex:
            for tc, r in zip(read_only, ex.map(lambda c: _safe(exec_fn, c), read_only)):
                done[id(tc)] = r
    for tc in writes:
        done[id(tc)] = _safe(exec_fn, tc)
    return [done[id(tc)] for tc in calls]

def main(argv):
    if "--self-test" in argv:  # testler ayri dosyada; komut ayni kalir
        try: from test_approvals import self_test
        except ImportError: from tools.test_approvals import self_test
        return self_test()
    print("kullanim: python tools/approvals.py --self-test")
    return 2

if __name__ == "__main__": sys.exit(main(sys.argv))
