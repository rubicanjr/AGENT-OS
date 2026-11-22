#!/usr/bin/env python3
# role_gate.py - D-116 ROLE_SEPARATION. Yalniz stdlib; ag/LLM yok. Fail-closed.
import json, os, re, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
QA = os.path.join(ROOT, "superagent", "04_docs_memory_context", "qa_reports")
ROLES = ("ARCHITECT", "BUILDER", "VERIFIER", "COMMITTER")
PERMISSIONS = {"ARCHITECT": ("write_brief",), "BUILDER": ("write_code", "run_selftest"),
               "VERIFIER": ("run_verify", "write_verify"), "COMMITTER": ("commit", "run_audit")}
VFIELDS = ("decision_id", "verdict", "frozen_violations", "builder_actor",
           "verifier_actor", "verified_at", "checks")
CFIELDS = ("name", "expected", "actual", "pass")
VERDICTS = ("PASS", "FAIL")
DID_RE = re.compile(r"^D-[0-9]{3}$")

def _now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def _read(p):
    try:
        with open(p, encoding="utf-8") as f: return f.read()
    except OSError: return ""

def _ident(a):
    return (str(a.get("id", "")), a.get("role")) if isinstance(a, dict) else (str(a or ""), None)

def _deny(r, **e): return {"allowed": False, "reason": r, "evidence": e}
def _allow(**e): return {"allowed": True, "reason": "allowed", "evidence": e}
def verify_path(did, qa=None):
    base = os.path.realpath(qa or QA); p = os.path.realpath(os.path.join(base, "%s-verify.jsonl" % did))
    if not DID_RE.match(str(did)) or os.path.dirname(p) != base: raise ValueError("bad_decision_id")
    return p

def validate_record(rec):
    if not isinstance(rec, dict): return False, "record_not_object"
    miss = [k for k in VFIELDS if k not in rec]
    if miss: return False, "missing_field:" + ",".join(miss)
    if rec["verdict"] not in VERDICTS: return False, "bad_verdict"
    if not isinstance(rec["frozen_violations"], int) or rec["frozen_violations"] < 0: return False, "bad_frozen_violations"
    if not isinstance(rec["checks"], list): return False, "bad_checks"
    for i, c in enumerate(rec["checks"]):
        if not isinstance(c, dict): return False, "check_not_object:%d" % i
        m = [k for k in CFIELDS if k not in c]
        if m: return False, "check_missing_field:%d:%s" % (i, ",".join(m))
        if not isinstance(c["pass"], bool): return False, "check_pass_not_bool:%d" % i
    return True, "ok"

def write_verify(rec, path=None):
    did = rec.get("decision_id", "") if isinstance(rec, dict) else ""
    ok, why = validate_record(rec)
    if not ok: return {"status": "BLOCKED", "reason": why, "path": path or verify_path(did)}
    p = path or verify_path(rec["decision_id"])
    with open(p, "a", encoding="utf-8") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return {"status": "WRITTEN", "reason": None, "path": p}

def _last(path):
    lines = [l for l in _read(path).splitlines() if l.strip()]
    if not lines: return None, "empty"
    try: return json.loads(lines[-1]), None
    except ValueError as e: return None, "bad_json:" + str(e)

def check(did, action, actor, qa=None):
    aid, role = _ident(actor)
    if role not in ROLES: return _deny("unknown_role", actor=aid, role=role)
    if action not in PERMISSIONS[role]: return _deny("action_not_permitted", actor=aid, role=role, action=action)
    if action != "commit": return _allow(actor=aid, role=role, action=action)
    p = verify_path(did, qa)
    if not os.path.exists(p): return _deny("verify_missing", path=p)
    rec, err = _last(p)
    if err: return _deny("verify_unreadable", path=p, error=err)
    ok, why = validate_record(rec)
    if not ok: return _deny("incomplete_record", path=p, error=why)
    if rec["decision_id"] != did: return _deny("decision_mismatch", expected=did, actual=rec["decision_id"])
    if rec["verdict"] != "PASS": return _deny("verdict_not_pass", verdict=rec["verdict"])
    if rec["frozen_violations"] != 0: return _deny("frozen_violations", count=rec["frozen_violations"])
    bad = [c["name"] for c in rec["checks"] if c["pass"] is not True]
    if bad: return _deny("checks_failed", failed=bad)
    if aid == rec["builder_actor"]: return _deny("actor_separation", committer=aid, builder=rec["builder_actor"])
    return _allow(actor=aid, role=role, verify=rec)

def emit_verify(did, actor):
    r, aid = check(did, "write_verify", actor), _ident(actor)[0]
    if not r["allowed"]: return {"status": "DENY", "reason": r["reason"]}
    return {"status": "TEMPLATE", "reason": "fill_and_verify", "record": {
        "decision_id": did, "verdict": "FAIL", "frozen_violations": 0, "builder_actor": "",
        "verifier_actor": aid, "verified_at": _now(),
        "checks": [{"name": "TEMPLATE", "expected": "", "actual": "", "pass": False}]}}

def _mk(did="D-116", verdict="PASS", frozen=0, builder="bob", checks=None):
    return {"decision_id": did, "verdict": verdict, "frozen_violations": frozen,
            "builder_actor": builder, "verifier_actor": "carol", "verified_at": _now(),
            "checks": checks if checks is not None else [{"name": "selftest", "expected": "exit0", "actual": "exit0", "pass": True}]}

def _rm(base):
    for root, dirs, files in os.walk(base, topdown=False):
        for f in files:
            try: os.remove(os.path.join(root, f))
            except OSError: pass
        for x in dirs:
            try: os.rmdir(os.path.join(root, x))
            except OSError: pass
    try: os.rmdir(base)
    except OSError: pass

def demo(verbose=True):
    base = tempfile.mkdtemp(prefix="d116_"); vp = verify_path("D-116", base)
    c = lambda a: {"id": a, "role": "COMMITTER"}
    s = [("BUILDER commit -> DENY", check("D-116", "commit", {"id": "bob", "role": "BUILDER"}, base)["reason"] == "action_not_permitted"),
         ("verify yok -> DENY", check("D-116", "commit", c("carol"), base)["reason"] == "verify_missing")]
    write_verify(_mk(verdict="FAIL"), vp)
    s.append(("FAIL verify -> DENY", check("D-116", "commit", c("carol"), base)["reason"] == "verdict_not_pass"))
    write_verify(_mk(verdict="PASS"), vp)
    s.append(("PASS+0+farkli actor -> ALLOW", check("D-116", "commit", c("carol"), base)["allowed"] is True))
    s.append(("ayni actor -> DENY", check("D-116", "commit", c("bob"), base)["reason"] == "actor_separation"))
    if verbose:
        for n, p in s: print(("[OK]  " if p else "[FAIL] ") + n)
    _rm(base)
    return 0 if all(p for _, p in s) else 1

def self_test():
    base, ok, n = tempfile.mkdtemp(prefix="d116t_"), [], [0]
    def d():
        n[0] += 1; p = os.path.join(base, "t%d" % n[0]); os.makedirs(p); return p
    C = {"id": "dan", "role": "COMMITTER"}
    ok.append(("R1 4 rol + bilinmeyen rol DENY", set(ROLES) == {"ARCHITECT", "BUILDER", "VERIFIER", "COMMITTER"}
               and check("D-116", "write_code", {"id": "x", "role": "GOD"}, base)["reason"] == "unknown_role"))
    ok.append(("R2 BUILDER commit DENY", check("D-116", "commit", {"id": "bob", "role": "BUILDER"}, base)["reason"] == "action_not_permitted"))
    ok.append(("R3 VERIFIER write_code DENY", check("D-116", "write_code", {"id": "c", "role": "VERIFIER"}, base)["reason"] == "action_not_permitted"))
    ok.append(("R4 COMMITTER write_code DENY", check("D-116", "write_code", {"id": "c", "role": "COMMITTER"}, base)["reason"] == "action_not_permitted"))
    p = d()
    ok.append(("R5 verify yok -> commit DENY", check("D-116", "commit", C, p)["reason"] == "verify_missing"))
    p = d(); write_verify(_mk(verdict="FAIL"), verify_path("D-116", p))
    ok.append(("R6 FAIL -> commit DENY", check("D-116", "commit", C, p)["reason"] == "verdict_not_pass"))
    p = d(); write_verify(_mk(frozen=2), verify_path("D-116", p))
    ok.append(("R7 frozen_violations>0 -> DENY", check("D-116", "commit", C, p)["reason"] == "frozen_violations"))
    p = d(); write_verify(_mk(builder="bob"), verify_path("D-116", p))
    ok.append(("R8 PASS+0+farkli actor -> ALLOW", check("D-116", "commit", {"id": "carol", "role": "COMMITTER"}, p)["allowed"] is True))
    p = d(); write_verify(_mk(builder="bob"), verify_path("D-116", p))
    ok.append(("R9 committer==builder -> DENY", check("D-116", "commit", {"id": "bob", "role": "COMMITTER"}, p)["reason"] == "actor_separation"))
    ok.append(("R10 ARCHITECT==VERIFIER actor serbest",
               check("D-116", "write_brief", {"id": "dave", "role": "ARCHITECT"}, base)["allowed"] is True
               and check("D-116", "write_verify", {"id": "dave", "role": "VERIFIER"}, base)["allowed"] is True))
    p = d(); vp = verify_path("D-116", p); write_verify(_mk(), vp); before = _read(vp); write_verify(_mk(verdict="FAIL"), vp); after = _read(vp)
    ok.append(("R11 append-only 2. kayit + 1. bayt-ayni", after.startswith(before) and after.count("\n") == 2))
    p = d(); vp = verify_path("D-116", p); write_verify(_mk(verdict="FAIL"), vp); write_verify(_mk(verdict="PASS"), vp)
    first = check("D-116", "commit", C, p)["allowed"] is True; write_verify(_mk(verdict="FAIL"), vp)
    ok.append(("R12 gate SON kaydi okur", first and check("D-116", "commit", C, p)["reason"] == "verdict_not_pass"))
    p = d(); blocked = write_verify(_mk(checks=[{"name": "x", "expected": "", "actual": ""}]), verify_path("D-116", p))["status"] == "BLOCKED"
    p2 = d(); write_verify(_mk(did="D-999"), verify_path("D-116", p2)); deny = check("D-116", "commit", C, p2)["reason"] == "decision_mismatch"
    ok.append(("R13 eksik checks -> BLOCKED + decision_id uyusmaz -> DENY", blocked and deny))
    ok.append(("R14 --demo exit 0", demo(verbose=False) == 0))
    def denied(x):
        try: verify_path(x, base); return False
        except ValueError: return True
    ok.append(("R15 traversal did reddedilir", denied("../../x") and denied("D-1/../x")))
    for name, passed in ok: print(("[OK]  " if passed else "[FAIL] ") + name)
    _rm(base)
    return 0 if all(p for _, p in ok) else 1

def main(argv):
    if "--self-test" in argv: return self_test()
    if "--demo" in argv: return demo()
    if argv[:1] == ["--emit-verify"]:
        res = emit_verify(argv[1] if len(argv) > 1 else "D-000",
                          {"id": argv[2] if len(argv) > 2 else "verifier", "role": "VERIFIER"})
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["status"] != "DENY" else 1
    if argv[:1] == ["--check"] and len(argv) >= 5:
        res = check(argv[1], argv[2], {"id": argv[4], "role": argv[3]})
        print(json.dumps(res, ensure_ascii=False)); return 0 if res["allowed"] else 1
    print("kullanim: python tools/role_gate.py --self-test | --demo | "
          "--emit-verify <decision> <actor> | --check <decision> <action> <role> <actor>")
    return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
# [CAPABILITY_GAP: actor_identity_unverified] actor self-declared string; kimlik dogrulama yok
# [CAPABILITY_GAP: no_cryptographic_signing] verify kaydi imzasiz
# [CAPABILITY_GAP: gate_advisory_not_sandbox] git commit fiziksel engellenmez; sozlesme kontrolu
# [CAPABILITY_GAP: session_isolation_manual] ayri oturum manuel disiplin
# [CAPABILITY_GAP: single_machine_trust] tek makine; coklu kullanici yok
