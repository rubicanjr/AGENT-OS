#!/usr/bin/env python3
# approvals.py - D-98 approval gate + parallel read / sequential write tool execution.
# Yalniz stdlib. G-10: sadece ekleme.
# Ayirma olcutu: registry["read_only"]. Spec taslagindaki "not reversible" ayrimi
# open_pr gibi irreversible YAZMA cagrilarini paralel kovaya attigi icin kullanilmadi (E2).
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
try:
    from verification import verify_detail
except ImportError:  # paket olarak ice aktarimda
    from tools.verification import verify_detail

# needs_approval / reversible spec'te zorunlu; read_only paralel kosum icin eklendi
DEFAULT_TOOLS = {
    "read_file": {"needs_approval": False, "reversible": True, "read_only": True},
    "edit_file": {"needs_approval": False, "reversible": True, "read_only": False},  # git undo
    "run_tests": {"needs_approval": False, "reversible": True, "read_only": False},
    "web_search": {"needs_approval": False, "reversible": True, "read_only": True},
    "web_extractor": {"needs_approval": False, "reversible": True, "read_only": True},
    "open_pr": {"needs_approval": True, "reversible": False, "read_only": False},
    # harness plan adlari (agent_loop fixture'lari) ayni sozlesmeye baglanir
    "read": {"needs_approval": False, "reversible": True, "read_only": True},
    "search": {"needs_approval": False, "reversible": True, "read_only": True},
    "edit": {"needs_approval": False, "reversible": True, "read_only": False},
}
UNKNOWN = {"needs_approval": True, "reversible": False, "read_only": False}  # fail-safe

class ToolRegistry:
    """Arac -> {needs_approval, reversible, read_only}."""
    def __init__(self, tools=None):
        self.tools = {k: dict(v) for k, v in (tools or DEFAULT_TOOLS).items()}

    def get(self, name):
        return dict(self.tools.get(str(name), UNKNOWN))

    def needs_approval(self, name):
        return bool(self.get(name)["needs_approval"])

    def is_reversible(self, name):
        return bool(self.get(name)["reversible"])

    def is_read_only(self, name):
        return bool(self.get(name).get("read_only", False))

def _payload(m):
    c = m.get("content")
    if isinstance(c, dict):
        return c
    try:
        d = json.loads(c) if isinstance(c, str) else None
    except ValueError:
        return None
    return d if isinstance(d, dict) else None

def output_from_messages(messages):
    """Tool mesajlarindan tests/touched_files/text izi cikar."""
    texts, touched, tests = [], [], None
    for m in messages or []:
        if not isinstance(m, dict):
            continue
        if isinstance(m.get("content"), str):
            texts.append(m["content"])
        d = _payload(m)
        if d:
            tests = d.get("tests") or tests
            touched.extend(d.get("touched_files") or [])
    return {"text": "\n".join(texts), "touched_files": touched, "tests": tests}

def tests_status(messages, expected_files=None, skill_id="YOK", evidence=None):
    """Onay kosulu fail-closed: acik 'green' test izi yoksa False.
    evidence: harness'in tool sonuclarindan biriktirdigi tests/touched_files izi,
    cunku tool mesaji yalniz metin tasir. verification.verify_detail ayrinti icin."""
    out = output_from_messages(messages)
    if isinstance(evidence, dict):
        out["tests"] = evidence.get("tests") or out.get("tests")
        out["touched_files"] = list(out["touched_files"]) + list(evidence.get("touched_files") or [])
    detail = verify_detail(skill_id, out, expected_files)
    tests = out.get("tests") if isinstance(out.get("tests"), dict) else {}
    green = bool(tests.get("passed")) and int(tests.get("failed") or 0) == 0
    return green, detail

def check_approval(tool_name, messages, approver=None, registry=None,
                   expected_files=None, skill_id="YOK", evidence=None):
    """PASS | BLOCKED (tests must pass first) | PAUSED (human bekliyor) | REJECTED."""
    reg = registry or ToolRegistry()
    if not reg.needs_approval(tool_name):
        return {"status": "PASS", "tool": tool_name, "reason": "approval not required"}
    green, detail = tests_status(messages, expected_files, skill_id, evidence)
    if not green:
        return {"status": "BLOCKED", "tool": tool_name, "reason": "tests must pass first",
                "tests": [c for c in detail["checks"] if c["check"] == "tests"]}
    verdict = approver(tool_name, messages) if callable(approver) else approver
    if verdict is None:
        return {"status": "PAUSED", "tool": tool_name, "reason": "human approval pending"}
    if verdict:
        return {"status": "PASS", "tool": tool_name, "reason": "human approval granted"}
    return {"status": "REJECTED", "tool": tool_name, "reason": "rejected by user"}

def cli_approver(tool_name, messages):
    """[CAPABILITY_GAP] gercek approval UI yok; CLI input() ile basit onay."""
    try:
        return input("approve %s? [y/N] " % tool_name).strip().lower() in ("y", "yes")
    except (EOFError, OSError):
        return None

def dump_state(state):
    """[CAPABILITY_GAP] pause/resume JSON serialization var; persistent storage yok."""
    return json.dumps(state, ensure_ascii=False, sort_keys=True, default=str)

def load_state(blob):
    try:
        data = json.loads(blob)
    except (TypeError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}

def split_calls(tool_calls, registry=None):
    reg = registry or ToolRegistry()
    read_only, writes = [], []
    for tc in tool_calls or []:
        (read_only if reg.is_read_only(tc.get("name")) else writes).append(tc)
    return read_only, writes

def _safe(exec_fn, tc):
    try:
        r = exec_fn(tc)
        return r if isinstance(r, dict) else {"ok": False, "error": "BAD_RESULT", "text": "", "tokens": 0}
    except Exception as e:  # arac hatasi kosumu durdurmaz; kayit olarak doner
        return {"ok": False, "error": type(e).__name__, "text": "", "tokens": 0}

def run_tools_parallel(tool_calls, exec_fn, registry=None, max_workers=8):
    """read_only paralel (ThreadPoolExecutor), write sirayla. Sonuc sira korunur."""
    calls = list(tool_calls or [])
    read_only, writes = split_calls(calls, registry)
    done = {}
    if read_only:
        pool = max(1, min(int(max_workers), len(read_only)))
        with ThreadPoolExecutor(max_workers=pool) as ex:
            for tc, r in zip(read_only, ex.map(lambda c: _safe(exec_fn, c), read_only)):
                done[id(tc)] = r
    for tc in writes:  # race condition onleme
        done[id(tc)] = _safe(exec_fn, tc)
    return [done[id(tc)] for tc in calls]

def self_test():
    ok, reg = [], ToolRegistry()
    green = [{"role": "tool", "tool_call_id": "c1",
              "content": json.dumps({"tests": {"passed": True, "failed": 0}})}]
    red = [{"role": "tool", "tool_call_id": "c1",
            "content": json.dumps({"tests": {"passed": False, "failed": 2}})}]
    ok.append(("Test1 read_file PASS", check_approval("read_file", [], registry=reg)["status"] == "PASS"))
    p = check_approval("open_pr", green, registry=reg)
    ok.append(("Test2 open_pr PAUSED", p["status"] == "PAUSED" and "pending" in p["reason"]))
    ok.append(("Test3 open_pr BLOCKED", check_approval("open_pr", red, registry=reg)["status"] == "BLOCKED"))
    ok.append(("Test4 open_pr REJECTED", check_approval(
        "open_pr", green, approver=lambda n, m: False, registry=reg)["status"] == "REJECTED"))

    def slow(sec):
        def fn(tc):
            time.sleep(sec)
            return {"ok": True, "text": tc.get("name"), "tokens": 0}
        return fn

    ro = [{"id": "r%d" % n, "name": "read_file", "args": {"p": str(n)}} for n in range(3)]
    t0 = time.perf_counter()
    rp = run_tools_parallel(ro, slow(0.2), reg)
    par = time.perf_counter() - t0
    ok.append(("Test5 paralel read_only ~tek sure", len(rp) == 3 and all(r["ok"] for r in rp) and par < 0.5))
    wr = [{"id": "w%d" % n, "name": "edit_file", "args": {"p": str(n)}} for n in range(3)]
    t0 = time.perf_counter()
    rs = run_tools_parallel(wr, slow(0.2), reg)
    seq = time.perf_counter() - t0
    ok.append(("Test6 sirayla write ~toplam sure", len(rs) == 3 and all(r["ok"] for r in rs) and seq >= 0.55))
    ok.append(("Test7 bilinmeyen arac fail-safe", check_approval("yeni_arac", green, registry=reg)["status"] == "PAUSED"))
    state = load_state(dump_state({"step": 2, "pending": ["open_pr"]}))
    ok.append(("Test8 state round-trip", state.get("step") == 2 and state.get("pending") == ["open_pr"]))
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1

def main(argv):
    if "--self-test" in argv:
        return self_test()
    print("kullanim: python tools/approvals.py --self-test")
    return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv))
