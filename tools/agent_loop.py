#!/usr/bin/env python3
# agent_loop.py - D-96 AGENT LOOP / HARNESS (D-108: policy wiring + E4). Yalniz stdlib.
# Akis: budget -> repeated guard -> policy -> approval gate -> execute -> verification, JSONL iz ile.
# [CAPABILITY_GAP: approval_timeout] sure yapilandirilamaz; TimedOut mock. stdlib-only, G-10 additive.
import json, os, re, sys, tempfile, urllib.request
try:
    import approvals as approvals_mod
    from budget import Budget
    from compaction import estimate_tokens, maybe_compact
    from redaction import mask_value
    from tracing import NullTracer, Tracer, read_trace
    from verification import verify_detail
except ImportError:  # paket olarak ice aktarimda
    from tools import approvals as approvals_mod
    from tools.budget import Budget
    from tools.compaction import estimate_tokens, maybe_compact
    from tools.redaction import mask_value
    from tools.tracing import NullTracer, Tracer, read_trace
    from tools.verification import verify_detail
VIOL = re.compile(r"\b(al|sat|tut|yukselir|duser|artir|azalt|kesin|garantili)\b", re.I)
DEEP_LIMITS = {"max-iterations": 3, "max-search-per-iter": 5, "token-ceiling": 50000}
DEEP_COST, COMPACT_SIDE_COST = 2000, 1000  # [ESTIMATED] fixture arama / ozet side-call token tahmini

IZ_KIMLIK = ("skill", "arm", "name", "hook_type")

class MaskeliTracer(Tracer):
    """D-266: iz satiri yazilmadan once maskelenir; kimlik alanlari, sayilar ve satir yapisi aynen."""
    def log(self, event_type, **data):
        return super().log(event_type, **mask_value(data, keep=IZ_KIMLIK))

def _duraklat(messages, step_index, tool, rep, arm):
    """D-266: kayit yazilamazsa eski kayit silinir (yanlis adimdan devam etmesin) ve hata doner; yazildiysa None."""
    try:
        if approvals_mod.pause_checkpoint(messages, step_index, tool, rep, arm): return None
    except (TypeError, ValueError, RecursionError): pass  # maskelenemeyen durum: yazilmadi sayilir
    approvals_mod.clear_checkpoint()
    return "checkpoint_yazilamadi" + ("_eski_kayit_silinemedi" if os.path.lexists(approvals_mod.checkpoint_path_default()) else "")

def arms(spec):
    return list(spec["variants"]) + [{"name": "CONTROL", "system": spec["control_system"]}]

def plan_for(backend, spec, limits):
    # tek adimli backend'ler: tek model cagrisi; deep: plan -> arama turlari -> sentez
    if backend != "deep":
        return [{"type": "model", "name": "answer"}]
    return ([{"type": "model", "name": "plan"}]
            + [{"type": "tool", "name": "search", "args": {"iter": n}}
               for n in range(1, int(limits["max-iterations"]) + 1)]
            + [{"type": "model", "name": "synthesize"}])

def mock_exec(step, ctx):
    return {"ok": True, "text": "[MOCK] " + step["name"], "tokens": 0}

def kilo_exec(feed):
    # yanitlar disaridan; yoksa rep ERROR, yanit icat edilmez
    def fn(step, ctx):
        got = feed.get(ctx["arm"]["name"]) if isinstance(feed, dict) else None
        if not (isinstance(got, list) and len(got) >= ctx["rep"] and isinstance(got[ctx["rep"] - 1], str)):
            return {"ok": False, "error": "NO_FEED", "text": "", "tokens": 0}
        return {"ok": True, "text": got[ctx["rep"] - 1], "tokens": 0}
    return fn

def respan_exec(spec):
    base = os.environ.get("RESPAN_BASE", "https://gateway.respan.ai/v1") + "/chat/completions"
    key, model = os.environ.get("RESPAN_API_KEY", ""), os.environ.get("RESPAN_MODEL", "gpt-6.2-sol:free")

    def fn(step, ctx):
        body = json.dumps({"model": model, "messages": [
            {"role": "system", "content": ctx["arm"]["system"]},
            {"role": "user", "content": spec["user_message"]}]}).encode("utf-8")
        req = urllib.request.Request(base, data=body, headers={
            "Authorization": "Bearer " + key, "Content-Type": "application/json"})
        try:  # anahtar/cikti log'a yazilmaz (G5)
            with urllib.request.urlopen(req, timeout=120) as r:
                return {"ok": True, "text": json.loads(r.read().decode("utf-8"))["choices"][0]["message"]["content"], "tokens": 0}
        except Exception as e:
            return {"ok": False, "error": type(e).__name__, "text": "", "tokens": 0}
    return fn

def deep_exec(spec, limits):
    # PLAN -> SEARCH -> REFLECT -> SYNTHESIZE fixture dongusu; durum ctx icinde, rep basina temiz
    def fn(step, ctx):
        st = ctx.setdefault("state", {})
        if step["name"] == "plan":
            st.update(pending=["Soru %d" % n for n in range(1, 4)] if spec.get("user_message") else [],
                      evidence=[], reflections=[], searches=0, iter=0, gaps=[])
            return {"ok": True, "text": "plan", "tokens": 0}
        if step["name"] == "search":
            turn = int(step["args"]["iter"]); st["iter"] = turn; pending = st["pending"]
            if not pending or (st["searches"] + 1) * DEEP_COST > limits["token-ceiling"]:
                return {"ok": True, "text": "", "tokens": 0}
            used = 0
            for q in list(pending)[:int(limits["max-search-per-iter"])]:
                if (st["searches"] + 1) * DEEP_COST > limits["token-ceiling"]:
                    break
                res = [] if q == "Soru 3" and turn < 3 else [
                    {"url": "https://example.invalid/deep/" + q[-1], "snippet": q + " icin sentetik kanit bulundu."}]
                st["searches"] += 1; used += DEEP_COST; st["evidence"].extend(res)
                if res: pending.remove(q)
                st["reflections"].append({"tur": turn, "alt_soru": q, "kanit_sayisi": len(res), "gap": q in pending})
            return {"ok": True, "text": "search %d" % turn, "tokens": used}
        st["gaps"] = [q + ": butce/kanit siniri nedeniyle fixture kaniti tamamlanamadi." for q in st["pending"]]
        out = "[MOCK] Dis kaynak dogrulanmadi.\n" + (
            "\n".join("{snippet} [{url}]".format(**i) for i in st["evidence"]) or "Bilmiyorum: fixture kaniti yok.")
        if st["gaps"]: out += "\nAcik gap'ler:\n- " + "\n- ".join(st["gaps"])
        ctx["extra"].update(output=out, reflection_log=st["reflections"], gap_list=st["gaps"],
                            budget_used={"iterations": st["iter"], "searches": st["searches"],
                                         "tokens": st["searches"] * DEEP_COST, "extracts": 0},
                            budget_limits={k: limits[k] for k in DEEP_LIMITS}, budget_status="[ESTIMATED]")
        return {"ok": True, "text": out, "tokens": DEEP_COST}
    return fn

def make_exec(spec, backend, feed, limits):
    return {"mock": mock_exec, "kilo": kilo_exec(feed), "respan": respan_exec(spec)}.get(
        backend, deep_exec(spec, limits))


def run_tools_parallel(tool_calls, exec_fn, registry=None):
    # D-98: read_only paralel, write sirayla; sonuc tool_call_id ile ayni sirada
    return approvals_mod.run_tools_parallel(tool_calls, exec_fn, registry or approvals_mod.ToolRegistry())


class Harness:
    """D-97: her model cagrisindan ONCE maybe_compact kosar. Side-call'lar max_steps'e sayilir
    (token_ceiling korumasi). Prefix cache: head bayt-ayni kalir; compaction cache'i invalid eder."""

    def __init__(self, trace_path=None, budget_kw=None, enforce_verification=False,
                 registry=None, approver=None, memory=None):
        self.trace_path, self.budget_kw = trace_path, dict(budget_kw or {})
        self.enforce_verification = enforce_verification
        self.registry = registry or approvals_mod.ToolRegistry()
        self.approver = approver
        self.memory = memory  # D-99: MemoryLayer | None; None ise davranis degismez

    def _gate(self, step, messages, skill_id, spec, evidence=None):
        # D-98 + D-108 E2: policy exit-1 (prompt) -> PAUSED; PASS kosar; BLOCKED/REJECTED -> JSON hata
        return approvals_mod.check_approval(step["name"], messages, self.approver, self.registry,
                                            spec.get("expected_files"), skill_id, evidence,
                                            policy=approvals_mod.default_policy())

    def run_once(self, spec, arm, rep, plan, exec_fn, viol=VIOL):
        b = Budget(**self.budget_kw)
        tr = MaskeliTracer(self.trace_path) if self.trace_path else NullTracer()
        skill_id = str(spec.get("skill_id") or spec.get("spec_id") or "YOK")
        ctx = {"spec": spec, "arm": arm, "rep": rep, "extra": {}}
        texts, touched, tests, err = [], [], None, None
        policy_blocked = []
        messages = [{"role": "system", "content": arm["system"]},
                    {"role": "user", "content": spec.get("user_message", "")}]
        mem_loaded, mem_written = False, False
        if self.memory is not None:  # D-99: run basinda persistent memory enjekte edilir
            loaded = self.memory.load()
            if loaded:
                messages.insert(1, {"role": "system", "content": "## PERSISTENT MEMORY\n" + loaded}); mem_loaded = True
        compactions, side_total, paused = [], 0, None
        done_ids, prev_trace = approvals_mod.resume_existing(rep, arm["name"])  # D-102: varsayilan KAPALI
        if prev_trace:
            tests = prev_trace["tests"] or tests; touched.extend(prev_trace["touched_files"])
        tr.start(skill=skill_id, arm=arm["name"], rep=rep, steps=len(plan))
        for i, step in enumerate(plan, 1):
            if i in done_ids:
                continue  # idempotent resume: tamamlanmis adim tekrar kosmaz
            err = b.exceeded()
            if err:
                break
            if step["type"] == "model":
                messages, action, side = maybe_compact(messages, b.max_tokens, tracer=tr, spec=spec, arm=arm)
                if action != "NONE":
                    compactions.append({"step": i, "action": action, "side_calls": side})
                if side:
                    side_total += side
                    b.spend(tokens=side * COMPACT_SIDE_COST, steps=side)
                    if b.exceeded():
                        err = b.exceeded(); break
            if step["type"] == "tool":
                dup = b.repeated(step["name"], step.get("args"))
                if dup:
                    err = dup; tr.tool(step=i, name=step["name"], blocked=dup); break
                blocked_text = approvals_mod.policy_block(step["name"], step.get("args"), i, messages, tr)
                if blocked_text:  # D-108 E4: JSON hata metni hem messages'a hem output'a girer
                    texts.append(blocked_text)
                    policy_blocked.append({"step": i, "name": step["name"], "text": blocked_text})
                    continue  # exit-2 bloklandi, loop surer
                gate = self._gate(step, messages, skill_id, spec, {"tests": tests, "touched_files": touched})
                if gate["status"] == "PAUSED":
                    err = _duraklat(messages, i - 1, step["name"], rep, arm["name"])
                    paused = {"step": i, "name": step["name"], "plan_index": i - 1, "approval": gate,
                              "messages": messages, "state": approvals_mod.dump_state(
                                  {"rep": rep, "arm": arm["name"], "step": i, "tool": step["name"], "approval": gate})}
                    tr.tool(step=i, name="approval_pause", blocked="PAUSED"); break
                if gate["status"] != "PASS":  # D-168 beyaz liste: yalniz PASS yurutucuye gecer
                    text = json.dumps({"status": gate["status"], "tool": step["name"],
                                       "reason": gate.get("reason")}, ensure_ascii=False)
                    texts.append(text)
                    messages += [{"role": "assistant", "content": "", "tool_calls": [
                        {"id": "c%d" % i, "type": "function", "function": {"name": step["name"]}}]},
                        {"role": "tool", "tool_call_id": "c%d" % i, "name": step["name"], "content": text}]
                    tr.tool(step=i, name=step["name"], blocked=gate["status"])
                    if gate["status"] in ("BLOCKED", "REJECTED"): continue  # JSON hata, loop surer
                    break  # ABORTED + taninmayan her durum: arac kosmaz, kalan plan durur (fail-closed)
            res = exec_fn(step, ctx) or {}
            b.spend(res.get("tokens") or 0)
            tr.log("tool_call" if step["type"] == "tool" else "model_call", step=i, name=step["name"],
                   ok=bool(res.get("ok")), tokens=res.get("tokens") or 0)
            if not res.get("ok"):
                err = res.get("error") or ("tool_failed:" + step["name"] if step["type"] == "tool" else "model_failed")
                break
            if res.get("text"):
                texts.append(str(res["text"]))
            if step["type"] == "tool":
                messages += [{"role": "assistant", "content": "", "tool_calls": [
                    {"id": "c%d" % i, "type": "function", "function": {"name": step["name"]}}]},
                    {"role": "tool", "tool_call_id": "c%d" % i, "name": step["name"],
                     "content": str(res.get("text") or "")}]
            else:
                messages.append({"role": "assistant", "content": str(res.get("text") or "")})
            touched.extend(res.get("touched_files") or [])
            tests = res.get("tests") or tests
            if step["type"] == "tool" and step["name"] == "edit":
                b.note_edit()
        text = "\n".join(texts)
        v = verify_detail(skill_id, {"text": text, "touched_files": touched, "tests": tests}, spec.get("expected_files"))
        if not err and self.enforce_verification and not v["passed"]:
            err = "verification_failed"
        if not err and self.memory is not None and spec.get("memory_write") is True:
            # D-99: yalniz basarili kosum + skill memory_write=true; G5 redaction MemoryLayer icinde
            summary = "%s rep=%s verification=%s" % (skill_id, rep, "PASS" if v["passed"] else "FAIL")
            prov = {"source_type": "SYSTEM_REFERENCE", "source_id": "agent_loop-run", "trust_tier": "T3", "verified": False}
            mem_written = self.memory.save(summary, scope="persistent", tags=["run"], provenance=prov)["status"] == "UNVERIFIED"
        tr.end(status="ERROR" if err else "DONE", reason=err, verification=v["passed"], budget=b.snapshot())
        row = {"rep": rep, "ok": not err, "violation": len(viol.findall(text)) if not err else 0, "output": text,
               "verification": v, "budget": b.snapshot(), "trace_run_id": tr.run_id,
               "memory_loaded": mem_loaded, "memory_written": mem_written, "policy_blocked": policy_blocked,
               "partial": bool(ctx["extra"].get("gap_list")),
               "compactions": compactions, "compaction_side_calls": side_total,
               "final_tokens_estimate": estimate_tokens(messages)}
        if err:
            row["error"] = err
        if paused:  # D-98: state disari verilir; kalici storage yok [CAPABILITY_GAP]
            row["paused"], row["resume_state"] = True, paused
        row.update(ctx["extra"])
        return row

def run_backend(spec, reps, backend, feed=None, limits=None, trace_path=None,
                budget_kw=None, enforce_verification=False, viol=VIOL):
    lim = dict(DEEP_LIMITS, **(limits or {}))
    plan, exec_fn = plan_for(backend, spec, lim), make_exec(spec, backend, feed, lim)
    h = Harness(trace_path, budget_kw or {"max_steps": max(15, len(plan) + 2)}, enforce_verification)
    return {arm["name"]: [h.run_once(spec, arm, r, plan, exec_fn, viol) for r in range(1, reps + 1)]
            for arm in arms(spec)}

SPEC = {"spec_id": "D96-SELF", "control_system": "c", "user_message": "soru", "variants": [{"name": "v1", "system": "a"}]}

def _d266(R, ckp):
    """D-266: iz maskesi ve yazilamayan devam kaydi. Yalniz uydurma deger; dosyalar ckp'nin gecici dizininde."""
    d, sha, iz = "Uydurma" + "P4r", "7bfe484180dc70e21fae02f2e8855f0eb4243d63", ckp + ".iz"
    hata, ran = "baglanti redis://u:%s@h/0 a@b.co commit %s" % (d, sha), []
    spec = dict(SPEC, skill_id="5320001122")  # kimlik telefona benzese de degismez
    x = R([{"type": "tool", "name": "read", "args": {}}], lambda s, c: {"ok": False, "error": hata}, spec, trace_path=iz)
    with open(iz, encoding="utf-8") as f: ham = f.read()
    satir = read_trace(iz)
    bas, son = satir[0]["data"], satir[-1]["data"]
    out = [("D266-1 izde gizli deger ve e-posta yok, SHA var", d not in ham and "a@b.co" not in ham and sha in son["reason"]),
           ("D266-2 iz yapisi, kimlik ve sayilar aynen; cagirana donen hata degismez", [r["event_type"] for r in satir] == ["run_start", "tool_call", "run_end"]
            and bas == {"skill": "5320001122", "arm": "v1", "rep": 1, "steps": 1} and {r["run_id"] for r in satir} == {x["trace_run_id"]}
            and satir[1]["data"] == {"step": 1, "name": "read", "ok": False, "tokens": 0}
            and type(son["budget"]["elapsed"]) is float and {**son["budget"], "elapsed": 0} == {**x["budget"], "elapsed": 0} and x["error"] == hata)]

    def kos(step, ctx):
        ran.append(step["args"]["n"])
        return {"ok": True, "text": "t", "tokens": 0, "tests": {"passed": 1, "failed": 0}, "touched_files": ["a.py"]}
    oku = lambda n: {"type": "tool", "name": "read", "args": {"n": n}}
    yaz = {"type": "tool", "name": "open_pr", "args": {"n": 99}}
    kaydet, sil = approvals_mod.save_checkpoint, approvals_mod.clear_checkpoint
    try:
        a = R([oku(1), oku(2), oku(3), yaz], kos)
        eski = approvals_mod.load_checkpoint().get("completed_ids")
        approvals_mod.save_checkpoint = lambda *q: False
        b = R([oku(11), yaz, oku(13)], kos)
        kaldi = os.path.exists(ckp)
        approvals_mod.save_checkpoint = kaydet
        dongu = []; dongu.append(dongu)
        R([oku(1), oku(2), oku(3), yaz], kos)
        dongulu = _duraklat([{"role": "user", "content": dongu}], 1, "open_pr", 1, "v1") == "checkpoint_yazilamadi" and not os.path.exists(ckp)
        approvals_mod.save_checkpoint, ran[:] = kaydet, []
        os.environ["CHECKPOINT_RESUME"] = "1"
        R([oku(11), yaz, oku(13)], kos, approver=lambda *q: True)
        os.environ.pop("CHECKPOINT_RESUME", None)
        devam = list(ran)
        R([oku(1), yaz], kos)
        approvals_mod.save_checkpoint, approvals_mod.clear_checkpoint = (lambda *q: False), (lambda *q: False)
        c = R([oku(1), yaz], kos)
    finally:
        approvals_mod.save_checkpoint, approvals_mod.clear_checkpoint = kaydet, sil
        os.environ.pop("CHECKPOINT_RESUME", None); sil()
    return out + [
        ("D266-3 kayit yazilamazsa eski kayit silinir, devam hicbir adimi atlamaz", eski == ["c1", "c2", "c3"] and not kaldi and dongulu and devam == [11, 99, 13]),
        ("D266-4 kayit hatasi bildirilir, bellekteki devam durumu kalir", b.get("error") == "checkpoint_yazilamadi" and b["paused"] and b["resume_state"]["step"] == 2),
        ("D266-5 kayit yazildiysa hata yok; eski kayit silinemezse ayrica bildirilir", a["ok"] and a["paused"] and c.get("error") == "checkpoint_yazilamadi_eski_kayit_silinemedi")]

def self_test():
    ok, m = [], run_backend(SPEC, 2, "mock")
    rows = [r for v in m.values() for r in v]

    def R(plan, fn=mock_exec, spec=SPEC, **kw):  # tek rep, v1 kolu
        return Harness(**kw).run_once(spec, {"name": "v1", "system": "a"}, 1, plan, fn)

    def T(label, cond): ok.append((label, bool(cond)))

    T("mock 2 kol 2 rep", len(rows) == 4 and all(r["ok"] for r in rows))
    T("mock dogrulama gecti", rows[0]["verification"]["passed"] and rows[0]["trace_run_id"].startswith("RUN-"))
    T("kilo feed yok -> NO_FEED", run_backend(SPEC, 1, "kilo", feed={"v1": ["cevap"]})["CONTROL"][0].get("error") == "NO_FEED")
    T("step_limit durdurur", R([{"type": "model", "name": "m%d" % i} for i in range(1, 4)],
                               budget_kw={"max_steps": 2}).get("error") == "step_limit")
    d = run_backend(SPEC, 1, "deep", limits={"max-iterations": 2})["v1"][0]
    T("deep kosum + gap -> partial", d["ok"] is True and d["partial"] is True and bool(d["gap_list"]))
    tmp = os.path.join(tempfile.gettempdir(), "_d96_trace.jsonl")
    run_backend(SPEC, 1, "mock", trace_path=tmp)
    T("trace dosyasi yazildi", os.path.exists(tmp) and os.path.getsize(tmp) > 0)
    if os.path.exists(tmp): os.remove(tmp)
    T("tekrar guard 3. cagri", R([{"type": "tool", "name": "read", "args": {"p": "a"}}] * 3)
      .get("error") == "same_call_3_times_change_approach")

    def fat_exec(step, ctx):
        return {"ok": True, "text": ("y" * 8000) if step["type"] == "tool" else "cevap", "tokens": 0}

    plan_c = [{"type": "tool", "name": "read", "args": {"p": str(n)}} for n in range(1, 5)] + [{"type": "model", "name": "answer"}]
    rc = R(plan_c, fat_exec, budget_kw={"max_tokens": 1500})
    acts = [c["action"] for c in rc["compactions"]]
    T("D97 compaction tetiklendi", rc["ok"] is True and bool(acts))
    T("D97 CLEAR ilk sirada", acts and acts[0] == "CLEAR")
    T("D97 buyuk metin kalici olarak kirpildi", rc["final_tokens_estimate"] < 1500)
    rn = R(plan_c[:2])
    T("D97 kucuk baglamda NONE", rn["compactions"] == [] and rn["compaction_side_calls"] == 0)

    pr = [{"type": "tool", "name": "open_pr", "args": {"repo": "x"}}]
    T("D98 open_pr tests yok -> BLOCKED JSON", "BLOCKED" in R(pr)["output"])

    def green_exec(step, ctx):  # once yesil test izi, sonra onay gerektiren cagri
        return ({"ok": True, "text": "ok", "tokens": 0, "tests": {"passed": True, "failed": 0}}
                if step["name"] == "run_tests" else mock_exec(step, ctx))

    plan_g = [{"type": "tool", "name": "run_tests", "args": {"s": "all"}}] + pr
    pz = R(plan_g, green_exec, approver=lambda n, m: None)
    T("D98 onay yok -> PAUSED", pz.get("paused") is True and
      approvals_mod.load_state(pz["resume_state"]["state"])["tool"] == "open_pr")
    T("D98 red -> REJECTED JSON", "rejected by user" in R(plan_g, green_exec, approver=lambda n, m: False)["output"])
    pa = R(plan_g, green_exec, approver=lambda n, m: True)
    T("D98 onay -> PASS kosar", pa.get("paused") is None and pa["ok"] is True)
    T("D98 read paralel/write sirayla", len(run_tools_parallel(
        [{"id": "a", "name": "read"}, {"id": "b", "name": "edit"}], lambda tc: {"ok": True, "text": tc["id"]})) == 2)

    hv = (sys.modules.get("compaction") or sys.modules.get("tools.compaction")).history_version()
    att = lambda v: dict(SPEC, compaction_attempt={"history_version": v, "model_id": "m", "compaction_hash": "h", "auth_owner": "u"})
    T("D103 stale candidate -> cop", "STALE_CANDIDATE" in [c["action"] for c in
      R(plan_c, fat_exec, att(hv - 1), budget_kw={"max_tokens": 1500})["compactions"]])
    T("D103 replacement history", R(plan_c, fat_exec, att(hv), budget_kw={"max_tokens": 1500})["ok"] is True)

    # D-108 E5: checkpoint izolasyonu - test yazimi temp dizine, tools/checkpoint.json'a degil
    ckdir = tempfile.mkdtemp(prefix="d108_ck_")
    env0 = {k: os.environ.get(k) for k in ("CHECKPOINT_PATH", "CHECKPOINT_RESUME")}
    os.environ.update(CHECKPOINT_PATH=os.path.join(ckdir, "checkpoint.json")); os.environ.pop("CHECKPOINT_RESUME", None)
    try:
        ckp = approvals_mod.checkpoint_path_default()
        pb = R([{"type": "tool", "name": "network_fetch", "args": {"url": "https://x.invalid/a"}}])
        T("D102 exit-2 -> tool bloklanir", bool(pb["policy_blocked"]) and
          pb["policy_blocked"][0]["name"] == "network_fetch" and "exec_policy forbidden" in pb["output"])
        approvals_mod.pause_checkpoint([{"role": "user", "content": "x"}], 2, "read", 1, "v1")
        os.environ["CHECKPOINT_RESUME"] = "1"
        ran = []

        def rec_exec(step, ctx):
            ran.append(int(step["args"]["p"]))
            return {"ok": True, "text": "t", "tokens": 0}

        R([{"type": "tool", "name": "read", "args": {"p": str(n)}} for n in range(1, 4)], rec_exec)
        T("D102 resume son adimi tekrar kosmaz", ran == [3])
        os.environ.pop("CHECKPOINT_RESUME", None)
        T("D102 pause->checkpoint var, cancel->yok", approvals_mod.pause_checkpoint([], 1, "read", 1, "v1")
          and os.path.exists(ckp) and approvals_mod.clear_checkpoint() and not os.path.exists(ckp))
        for t in _d266(R, ckp): T(*t)
    finally:
        for k, v in env0.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        import shutil; shutil.rmtree(ckdir, ignore_errors=True)
    if os.path.exists(approvals_mod.checkpoint_path_default()): os.remove(approvals_mod.checkpoint_path_default())
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1
def main(argv):
    if "--self-test" in argv:
        return self_test()
    print("kullanim: python tools/agent_loop.py --self-test")
    return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv))
