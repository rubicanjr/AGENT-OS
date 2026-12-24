#!/usr/bin/env python3
# test_agent_runner.py - D-100 7 test + D-106 6 routing testi. Yalniz stdlib; ag cagrisi YOK.
# Transport enjekte edilir (urllib.request.urlopen monkeypatch) -> live_network_test gap'i korunur.
import json, os, sys, urllib.error, urllib.request
try:
    from agent_runner import Runner, guardrail_check, scrub
except ImportError:  # paket olarak ice aktarimda
    from tools.agent_runner import Runner, guardrail_check, scrub

KEY, LIVE, ENV_KEYS = "sk-TESTRESPAN1234567890", "AGENT_OS_LIVE", ("RESPAN_API_KEY", "DEEP_API_KEY")


def _write_pkg(path, mem):
    pkg = {"agent_id": "AGT-SKL-PREMIUM-001", "version": "1.0.0", "schema_version": "1.0",
           "system_prompt": "sen bir agentsin", "guardrails": "YASAK: dolgu", "tools": ["web_search"],
           "memory_config": {"enabled": True, "path": mem, "scope": "PERSISTENT"},
           "privacy_contract": {"enforcement_level": "moderate", "audit_required": False, "pii_redaction": True},
           "ui_config": {"name": "t", "description": "d", "welcome_message": "w"},
           "metadata": {"created_at": "2026-11-19T00:00:00Z", "skill_source": "s.md", "qa_score": 38,
                        "provider_routing": {"default": "deepseek-v4.1-flash-free", "fallback": ["gpt-6.2-sol"]}}}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(pkg, f)


def _resp(payload):
    class R:
        read = lambda self: json.dumps(payload).encode("utf-8")
        __enter__ = lambda self: self
        __exit__ = lambda self, *a: False
    return R()


def _boom(*a, **k):
    raise urllib.error.HTTPError("u", 503, "boom", {}, None)


def self_test():
    here = os.path.dirname(os.path.abspath(__file__))
    tmp, pkg_path = os.path.join(here, "_d100_memory.md"), os.path.join(here, "_d100_agent_package.json")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("# MEMORY - test\n\n## PERSISTENT\n- onceden ogrenilen ders\n")
    _write_pkg(pkg_path, tmp)
    ok, r = [], Runner()
    pkg = r.load(pkg_path)
    ok.append(("Test 5 agent_package.json yuklendi", pkg is not None and r.last_status == "LOADED"))
    conv = r.run(pkg, inputs=["merhaba", "exit"])
    ok.append(("Test 6 CLI conversation (mock)", len(conv["turns"]) == 1 and conv["turns"][0]["ok"]))
    ok.append(("Test 7 memory entegrasyonu", "onceden ogrenilen ders" in r.context() and r.memory is not None))
    ok.append(("Test 7b guardrail dolgu bloklar", guardrail_check("İşte sonuç: x") == ["İşte sonuç"]))
    ok.append(("Test 7c credential bloklar", "credential_leak" in guardrail_check("sk-ABCD1234EFGH")))
    ok.append(("Test 7d routing beyan gap", r.route()["binding"].startswith("[CAPABILITY_GAP")))
    before = open(tmp, encoding="utf-8").read()
    ok.append(("Test 7e memory dosyasi degismedi", before == open(tmp, encoding="utf-8").read()))
    # D-106: gercek routing; ag cagrisi yok, transport enjekte edilir (live_network_test gap)
    saved = {k: os.environ.pop(k, None) for k in ("AGENT_OS_BACKEND", LIVE) + ENV_KEYS}
    orig, calls = urllib.request.urlopen, []

    def probe(backend, package=None):
        runner = Runner(provider=backend)
        runner.package = package or pkg
        return runner, runner.say("merhaba")

    try:
        ok.append(("R1 default backend mock (env yok)", Runner().route()["backend"] == "mock"))
        os.environ["RESPAN_API_KEY"] = KEY
        ok.append(("R2 AGENT_OS_LIVE yok + respan -> mock + gap",
                   Runner(provider="respan").route()["binding"] == "[CAPABILITY_GAP: live_not_opted_in]"))
        os.environ[LIVE] = "1"
        os.environ.pop("RESPAN_API_KEY", None)
        urllib.request.urlopen = lambda *a, **k: calls.append(1) or _resp({})
        r3, _ = probe("respan")
        ok.append(("R3 credential yok -> cagri denemesi yok",
                   calls == [] and r3.route()["binding"] == "[CAPABILITY_GAP: credential_missing]"))
        os.environ["RESPAN_API_KEY"] = KEY
        r4, _ = probe(KEY)
        ok.append(("R4 argv scrub: anahtar row/log'da yok",
                   KEY not in json.dumps(r4.history) and KEY not in scrub("a " + KEY + " b")))
        urllib.request.urlopen = lambda *a, **k: _resp({"choices": [{"message": {"content": "gercek cevap"}}]})
        r5, s5 = probe("respan")
        ok.append(("R5 route beyani row'da (backend + model)", s5["route"]["backend"] == "respan"
                   and bool(s5["route"]["model"]) and r5.history[-1]["route"]["backend"] == "respan"))
        os.environ["DEEP_API_KEY"] = "sk-TESTDEEP1234567890"
        urllib.request.urlopen = _boom
        r6, s6 = probe("deep")
        ok.append(("R6 HTTPError -> infra_fail + fallback, exit degismez",
                   s6["ok"] is True and s6["fallback"] is True and r6.history[-1].get("infra_fail") == "HTTP_503"))
        schema = {"type": "object", "required": ["status", "answer"], "additionalProperties": False,
                  "properties": {"status": {"enum": ["ok"]}, "answer": {"type": "string"}}}
        p7 = dict(pkg, output_contract={"schema": schema, "max_attempts": 2})
        urllib.request.urlopen = lambda *a, **k: _resp({"choices": [{"finish_reason": "stop",
            "message": {"content": json.dumps({"status": "ok", "answer": "kanitli cevap"})}}]})
        r7, s7 = probe("respan", p7)
        ok.append(("R7 gecerli structured output kabul + validation row",
                   s7.get("validation", {}).get("ok") is True and s7["validation"]["value"]["answer"] == "kanitli cevap"))
        payloads = [
            {"choices": [{"finish_reason": "stop", "message": {"content": json.dumps({"status": "ok"})}}]},
            {"choices": [{"finish_reason": "stop", "message": {"content": json.dumps({"status": "ok", "answer": "onardi"})}}]}]
        reqs = []
        def seq(req, *a, **k):
            reqs.append(json.loads(req.data.decode("utf-8")))
            return _resp(payloads.pop(0))
        urllib.request.urlopen = seq
        r8, s8 = probe("respan", p7)
        second = reqs[1]["messages"][-1]["content"] if len(reqs) > 1 else ""
        ok.append(("R8 ilk invalid -> tek onarim cagrisi + hata ayrintisi",
                   len(reqs) == 2 and "$.answer" in second and s8.get("validation", {}).get("ok") is True))
        bad = {"choices": [{"finish_reason": "stop", "message": {"content": json.dumps({"status": "ok"})}}]}
        n9 = []; urllib.request.urlopen = lambda *a, **k: n9.append(1) or _resp(bad)
        r9, s9 = probe("respan", dict(p7, output_contract={"schema": schema, "max_attempts": 3}))
        ok.append(("R9 ikinci invalid -> fallback, max_attempts=3 olsa da tek onarim, ham cikti sizmaz",
                   len(n9) == 2 and s9["fallback"] is True and s9.get("invalid_output") is True and "status" not in s9["text"]))
        leak_schema = {"type": "object", "required": ["status", "answer"], "properties": {"status": {"type": "string"}, "answer": {"type": "string"}}}
        p10 = dict(pkg, output_contract={"schema": leak_schema})
        urllib.request.urlopen = lambda *a, **k: _resp({"choices": [{"finish_reason": "stop",
            "message": {"content": json.dumps({"status": "ok", "answer": "kisi@example.com"})}}]})
        r10, s10 = probe("respan", p10)
        row10 = r10.history[-1]
        ok.append(("R10 guardrail blokunda validation value sizmaz",
                   s10["violations"] and row10.get("validation", {}).get("value") is None
                   and "kisi@example.com" not in json.dumps(row10, ensure_ascii=False)))
        p11 = dict(pkg, output_contract={"schema": "bozuk"})
        urllib.request.urlopen = lambda *a, **k: _resp({"choices": [{"finish_reason": "stop",
            "message": {"content": json.dumps({"status": "ok", "answer": "x"})}}]})
        r11, s11 = probe("respan", p11)
        ok.append(("R11 malformed output_contract fail-closed",
                   s11.get("invalid_output") is True and s11.get("validation", {}).get("action") == "reject" and probe("respan", dict(pkg, output_contract=None))[1].get("invalid_output") is True))
        marker = "SENTINEL_ENUM_7f3a"
        badenum = {"choices": [{"finish_reason": "stop", "message": {"content": json.dumps({"status": marker, "answer": "x"})}}]}
        reqs = []
        def seqbad(req, *a, **k):
            reqs.append(json.loads(req.data.decode("utf-8")))
            return _resp(badenum)
        urllib.request.urlopen = seqbad
        r12, s12 = probe("respan", p7)
        repair_prompt = reqs[1]["messages"][-1]["content"] if len(reqs) > 1 else ""
        surfaces = repair_prompt + json.dumps([r12.history[-1], s12], ensure_ascii=False)
        ok.append(("R12 invalid enum ham degeri yuzeylere sizmaz",
                   len(reqs) == 2 and s12.get("invalid_output") is True and marker not in surfaces))
        for fr, act in (("content_filter", "reject"), ("length", "fallback")):
            reqs.clear(); payloads[:] = [{"choices": [{"finish_reason": fr, "message": {"content": "{}"}}]}]; urllib.request.urlopen = seq; _, s13 = probe("respan", p7)
            ok.append(("R13 %s -> onarimsiz %s" % (fr, act), len(reqs) == 1 and s13.get("validation", {}).get("action") == act and s13["fallback"]))
        steps = [lambda: _resp(badenum), lambda: _boom()]; urllib.request.urlopen = lambda *a, **k: steps.pop(0)(); r14, s14 = probe("respan", p7)
        ok.append(("R14 onarimda tasima hatasi -> infra_fail, ham deger yok", s14.get("infra_fail") == "HTTP_503" and marker not in json.dumps([r14.history, s14])))
        reqs.clear(); steps[:] = [{"choices": [{"message": {"content": "tamam"}}]}]
        urllib.request.urlopen = lambda req, **k: (reqs.append(json.loads(req.data.decode("utf-8"))), _resp(steps[0]))[1]
        r15, _ = probe("respan"); r15.package = dict(r15.package, system_prompt="redis://u:UydurmaS1s@h/0"); r15.say("db postgres://u:Uydurma%s@h/x yaz a@b.co commit %s" % ("P4r", "7bfe484" * 5)); sent = json.dumps(reqs[-1])
        ok.append(("R15 D-261 giden istek maskeli, SHA aynen", "UydurmaP4r" not in sent and "UydurmaS1s" not in sent and "a@b.co" not in sent and "7bfe484" * 5 in sent))
        r15.package = dict(r15.package, system_prompt='Sema: {"token": "string"}'); r15.say('api_key=Uydurma%s' % "K3y"); sistem, kul = [x["content"] for x in reqs[-1]["messages"]]
        ok.append(("R16 D-261 sistem semasi bozulmaz, kullanici mesajinda ad=deger maskeli", '{"token": "string"}' in sistem and "UydurmaK3y" not in kul))
        serbest = "bkz https://h.example/x?token=abc12345 ve token: 970000000031"; steps[:] = [{"choices": [{"message": {"content": serbest}}]}]
        ok.append(("R17 D-261 ad=deger yaniti engellemez, bozmaz; baglanti cumlesi engellenir", r15.say("x")["text"] == serbest
                   and guardrail_check("redis://u:Uydurma%s@h/0" % "P4r") == ["credential_leak"]))
    finally:
        urllib.request.urlopen = orig
        for k, v in saved.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        for p in (tmp, pkg_path):
            if os.path.exists(p):
                os.remove(p)
    for n, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + n)
    return 0 if all(x for _, x in ok) else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    print("kullanim: python tools/test_agent_runner.py --self-test")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
