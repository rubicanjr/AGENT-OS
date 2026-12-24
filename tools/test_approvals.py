#!/usr/bin/env python3
# test_approvals.py - D-102 self-test (18 kontrol) + D-168 onay kapisi kabul testleri (T-A1..T-C4).
# approvals.py'den ayri tutulur (satir butcesi).
# Calistir: python tools/test_approvals.py  veya  python tools/approvals.py --self-test
import json, os, shutil, sys, tempfile, time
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


def _d265():
    """D-265: checkpoint'e yazilan serbest metin maskeli; devam karari veren alanlar ve bellekteki mesajlar aynen."""
    approvals = sys.modules.get("approvals") or sys.modules["tools.approvals"]
    d, sha = "Uydurma" + "P4r", "7bfe484180dc70e21fae02f2e8855f0eb4243d63"
    yol = ["tools/a.py", "C:\\x\\token=1a2b.md", "superagent/kisi@ornek.co/b.md"]
    iz = json.dumps({"tests": {"passed": 5, "failed": 0}, "touched_files": yol, "sha": sha, "log": "db redis://u:%s@h/0" % d, "password": d}, indent=1)
    msgs = [{"role": "system", "content": "token: %s1" % d}, {"role": "user", "content": "yaz a@b.co, commit " + sha},
            {"role": "assistant", "content": "", "tool_calls": [{"id": "c1", "type": "function", "function": {"name": "read", "arguments": '{"api_key": "%s"}' % d}}]},
            {"role": "tool", "tool_call_id": "c1", "name": "read", "content": iz}, {"role": "tool", "content": {"secret": d, "touched_files": ["z.py"]}}]
    once, dz = json.dumps(msgs), tempfile.mkdtemp(prefix="d265_ck_")
    env0 = {k: os.environ.get(k) for k in ("CHECKPOINT_PATH", "CHECKPOINT_RESUME")}
    os.environ.update(CHECKPOINT_PATH=os.path.join(dz, "checkpoint.json"), CHECKPOINT_RESUME="1")
    try:
        yazildi = approvals.pause_checkpoint(msgs, 2, "open_pr", 1, "v1")
        with open(os.environ["CHECKPOINT_PATH"], encoding="utf-8") as f: ham = f.read()
        ck, (ids, devam) = json.loads(ham), approvals.resume_existing(1, "v1")
        beklenen = approvals.output_from_messages(msgs)
        dongu = []; dongu.append(dongu)
        try: red = approvals.save_checkpoint(None, {"messages": [{"role": "user", "content": dongu}]})
        except (ValueError, RecursionError): red = "hata"
        with open(os.environ["CHECKPOINT_PATH"], encoding="utf-8") as f: ayni = f.read() == ham
        return [
            ("D265-1 checkpoint'te gizli deger ve e-posta yok, SHA var", yazildi and d not in ham and "a@b.co" not in ham and ham.count(sha) == 2),
            ("D265-2 devam bilgisi aynen: adim, test izi, dosya yollari", ids == {1, 2} and devam["tests"] == beklenen["tests"] and devam["touched_files"] == beklenen["touched_files"] == yol + ["z.py"]),
            ("D265-3 kimlik ve yapi aynen", ck["step"] == 2 and ck["tool"] == "open_pr" and ck["completed_ids"] == ["c1", "c2"] and ck["messages"][2]["tool_calls"][0]["id"] == "c1"
             and [m["role"] for m in ck["messages"]] == [m["role"] for m in msgs] and ck["messages"][3]["tool_call_id"] == "c1"),
            ("D265-4 bellekteki mesajlar degismez", json.dumps(msgs) == once),
            ("D265-5 maskelenemeyen durum sessiz gecmez, onceki dosya kalir", red == "hata" and ayni)]
    finally:
        for k, v in env0.items(): os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        shutil.rmtree(dz, ignore_errors=True)


def _d168():
    """D-168 kabul testleri: Abort / oturum onbellegi / sahte test izi araci CALISTIRMAZ.
    Harness kosulari sayacli sahte yurutucu kullanir; checkpoint gecici dizine yazilir ve silinir (T7)."""
    try: import agent_loop as al
    except ImportError: from tools import agent_loop as al
    green = {"passed": 5, "failed": 0}
    plan = [{"type": "model", "name": "m1"}, {"type": "tool", "name": "write", "args": {"p": "a"}},
            {"type": "model", "name": "m2"}]

    def run(approver, n=2, harness=al.Harness):  # -> (calisan adim adlari, cikti metni)
        ran = []

        def ex(step, ctx):  # yesil test izi model adimindan gelir (agent_loop evidence yolu)
            ran.append(step["name"])
            return {"ok": True, "text": "t", "tokens": 0, "tests": green if step["type"] == "model" else None}
        reset_session()
        row = harness(approver=approver).run_once(al.SPEC, {"name": "v1", "system": "a"}, 1, plan[:n], ex)
        return ran, row["output"]

    class FutureGate(al.Harness):  # kapi, bugun var olmayan bir durum degeri dondururse
        def _gate(self, *a, **k): return {"status": "FUTURE_STATE", "tool": "write", "reason": "gelecek durum"}

    def msg(role):  # test izi iddiasi tasiyan tek mesaj; role None -> alan yok
        m = {"content": json.dumps({"tests": green})}
        if role: m["role"] = role
        return [m]
    appr = lambda t, m: "Approved"
    gate = lambda m, **k: check_approval("open_pr", m, approver=appr, session={}, **k)["status"]
    ckdir = tempfile.mkdtemp(prefix="d168_ck_")
    env0 = {k: os.environ.get(k) for k in ("CHECKPOINT_PATH", "CHECKPOINT_RESUME")}
    os.environ["CHECKPOINT_PATH"] = os.path.join(ckdir, "checkpoint.json"); os.environ.pop("CHECKPOINT_RESUME", None)
    try:
        a1, a1b = run(lambda t, m: "Abort"), run(lambda t, m: "Abort", 3)
        a2, a2b = run(lambda t, m: "FUTURE_STATE"), run(None, 3, FutureGate)
        a3, a4 = run(appr), run(lambda t, m: "Denied", 3)
    finally:
        for k, v in env0.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        shutil.rmtree(ckdir, ignore_errors=True); reset_session()
    seen, cache = {"n": 0}, {}

    def sess(t, m):
        seen["n"] += 1
        return "ApprovedForSession"
    b0 = check_approval("open_pr", _tool_msg(5), approver=sess, session=cache)
    b1 = check_approval("open_pr", _tool_msg(0, 3), approver=sess, session=cache)
    b2 = check_approval("open_pr", _tool_msg(5), approver=sess, session=cache)
    return [
        ("T-A1 Abort: arac cagri sayisi 0, ABORTED JSON",
         a1[0] == ["m1"] and a1[0].count("write") == 0 and '"status": "ABORTED"' in a1[1]),
        ("T-A1b Abort kalan plani durdurur (m2 kosmaz)", a1b[0] == ["m1"]),
        ("T-A2 onaylayici taninmayan deger (FUTURE_STATE): arac cagri sayisi 0", a2[0].count("write") == 0),
        ("T-A2b kapi taninmayan durum (FUTURE_STATE): arac cagri sayisi 0, plan durur, durum metinde aynen",
         a2b[0] == ["m1"] and '"status": "FUTURE_STATE"' in a2b[1]),
        ("T-A3 Approved: arac cagri sayisi 1", a3[0] == ["m1", "write"] and a3[0].count("write") == 1),
        ("T-A4 Denied: arac kosmaz, REJECTED JSON, plan surer (mevcut davranis)",
         a4[0] == ["m1", "m2"] and '"status": "REJECTED"' in a4[1]),
        ("T-B1 ApprovedForSession sonrasi testler kirmizi -> BLOCKED",
         b0["status"] == "PASS" and b1["status"] == "BLOCKED" and "open_pr" in cache),
        ("T-B2 ApprovedForSession sonrasi testler yesil -> PASS, onaylayici ikinci kez cagrilmaz",
         b2["status"] == "PASS" and b2["decision"] == "ApprovedForSession" and seen["n"] == 1),
        ("T-C1 role=user icinde sahte test izi -> BLOCKED", gate(msg("user")) == "BLOCKED"),
        ("T-C2 role=assistant icinde sahte test izi -> BLOCKED", gate(msg("assistant")) == "BLOCKED"),
        ("T-C2b role alani olmayan mesajda test izi -> BLOCKED", gate(msg(None)) == "BLOCKED"),
        ("T-C3 role=tool icinde test izi -> PASS", gate(msg("tool")) == "PASS"),
        ("T-C4 evidence parametresiyle gelen tests -> PASS", gate([], evidence={"tests": green}) == "PASS"),
    ]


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
    ] + _d168() + _d265()
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1


if __name__ == "__main__":
    sys.exit(self_test())
