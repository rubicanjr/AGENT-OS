#!/usr/bin/env python3
# test_approvals.py - D-102 self-test (18 kontrol). approvals.py'den ayri tutulur (satir butcesi).
# Calistir: python tools/test_approvals.py  veya  python tools/approvals.py --self-test
import json, os, sys, time
try:
    from approvals import (ToolRegistry, ExecPolicy, prefix_rule, check_approval, split_calls,
                           permission_class, live_check, dump_state, load_state, reset_session,
                           run_tools_parallel, LIVE_ENV)
except ImportError:
    from tools.approvals import (ToolRegistry, ExecPolicy, prefix_rule, check_approval, split_calls,
                                 permission_class, live_check, dump_state, load_state, reset_session,
                                 run_tools_parallel, LIVE_ENV)


def _tool_msg(passed, failed=0):
    return [{"role": "tool", "tool_call_id": "c1",
             "content": json.dumps({"tests": {"passed": passed, "failed": failed}})}]


def _slow(tc):
    time.sleep(0.2)
    return {"ok": True, "text": tc.get("name"), "tokens": 0}


def self_test():
    reg, pol = ToolRegistry(), ExecPolicy()
    pol2 = ExecPolicy(rules=[prefix_rule("edit_file", "allow", "t", ["*.py"], ["*.lock"])])
    g, r = _tool_msg(True), _tool_msg(False, 2)
    ca = lambda t, m, **k: check_approval(t, m, registry=reg, **k)
    ro = [{"id": "r%d" % n, "name": "read_file", "args": {"p": str(n)}} for n in range(3)]
    wr = [{"id": "w%d" % n, "name": "edit_file", "args": {"p": str(n)}} for n in range(3)]
    t0 = time.perf_counter(); rp = run_tools_parallel(ro, _slow, reg); par = time.perf_counter() - t0
    t0 = time.perf_counter(); rs = run_tools_parallel(wr, _slow, reg); seq = time.perf_counter() - t0
    st = load_state(dump_state({"step": 2, "pending": ["open_pr"]}))
    reset_session(); seen = {"n": 0}

    def sess(n, m):
        seen["n"] += 1
        return "ApprovedForSession"
    s1 = check_approval("open_pr", g, approver=sess)
    s2 = check_approval("open_pr", g, approver=sess)
    reset_session()
    t9 = ca("open_pr", g, approver=lambda n, m: None)
    t10 = ca("open_pr", g, approver=lambda n, m: "Abort")
    t12 = ca("open_pr", g, approver=lambda n, m: False)
    a13 = check_approval("read_file", [], args={"p": "a.md"}, policy=pol)
    f14 = check_approval("network_fetch", g, args={"p": "x"}, policy=pol)
    p15 = check_approval("edit_file", g, args={"p": "a.md"}, policy=pol)
    t17 = split_calls([{"id": "a", "name": "read_file", "permissions": ["write"]}])
    os.environ.pop(LIVE_ENV, None); off = live_check("https://example.com/x")
    os.environ[LIVE_ENV] = "1"
    on = live_check("https://example.com/x", ("example.com",))
    http = live_check("http://example.com/x")
    os.environ.pop(LIVE_ENV, None)
    p2 = ca("open_pr", g)
    ok = [
        ("Test1 read_file PASS", ca("read_file", [])["status"] == "PASS"),
        ("Test2 open_pr PAUSED", p2["status"] == "PAUSED" and "pending" in p2["reason"]),
        ("Test3 open_pr BLOCKED", ca("open_pr", r)["status"] == "BLOCKED"),
        ("Test4 open_pr REJECTED", t12["status"] == "REJECTED"),
        ("Test5 paralel read_only ~tek sure", len(rp) == 3 and all(x["ok"] for x in rp) and par < 0.5),
        ("Test6 sirayla write ~toplam sure", len(rs) == 3 and all(x["ok"] for x in rs) and seq >= 0.55),
        ("Test7 bilinmeyen arac fail-safe", ca("yeni_arac", g)["status"] == "PAUSED"),
        ("Test8 state round-trip", st.get("step") == 2 and st.get("pending") == ["open_pr"]),
        ("Test9 TimedOut -> PAUSED", t9["status"] == "PAUSED" and t9["decision"] == "TimedOut"),
        ("Test10 Abort -> ABORTED", t10["status"] == "ABORTED" and t10["decision"] == "Abort"),
        ("Test11 ApprovedForSession tekrar sormaz",
         s1["status"] == "PASS" and s2["decision"] == "ApprovedForSession" and seen["n"] == 1),
        ("Test12 Denied -> REJECTED", t12["decision"] == "Denied"),
        ("Test13 exec_policy allow -> PASS", a13["status"] == "PASS" and a13["policy"]["exit"] == 0),
        ("Test14 exec_policy forbidden -> BLOCKED", f14["status"] == "BLOCKED" and f14["policy"]["exit"] == 2),
        ("Test15 exec_policy prompt -> PAUSED", p15["status"] == "PAUSED" and p15["policy"]["exit"] == 1),
        ("Test16 match/not_match inline test", pol2.check("edit_file", {"p": "b.py"})["exit"] == 0
         and pol2.check("edit_file", {"p": "a.lock"})["exit"] == 1),
        ("Test17 read+write -> write oncelikli",
         permission_class(["read_only", "write"]) == "write" and [c["name"] for c in t17[1]] == ["read_file"]),
        ("Test18 canli arac opt-in kapali",
         off["status"] == "DENIED" and on["status"] == "ALLOWED" and http["reason"] == "https_only"),
    ]
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1


if __name__ == "__main__":
    sys.exit(self_test())
