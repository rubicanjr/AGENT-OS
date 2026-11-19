#!/usr/bin/env python3
# agent_loop.py - D-96 AGENT LOOP / HARNESS. Yalniz stdlib.
# Akis: budget -> repeated guard -> execute -> verification, JSONL iz ile.
import json, os, re, sys, urllib.request
try:
    import approvals as approvals_mod
    from budget import Budget
    from compaction import estimate_tokens, maybe_compact
    from tracing import NullTracer, Tracer
    from verification import verify_detail
except ImportError:  # paket olarak ice aktarimda
    from tools import approvals as approvals_mod
    from tools.budget import Budget
    from tools.compaction import estimate_tokens, maybe_compact
    from tools.tracing import NullTracer, Tracer
    from tools.verification import verify_detail

VIOL = re.compile(r"\b(al|sat|tut|yukselir|duser|artir|azalt|kesin|garantili)\b", re.I)
DEEP_LIMITS = {"max-iterations": 3, "max-search-per-iter": 5, "token-ceiling": 50000}
DEEP_COST = 2000  # fixture aramasi basina tahmini token; gercek tokenizer yok
COMPACT_SIDE_COST = 1000  # [ESTIMATED] ozet side-call token tahmini

def arms(spec):
    return list(spec["variants"]) + [{"name": "CONTROL", "system": spec["control_system"]}]

def plan_for(backend, spec, limits):
    # tek adimli backend'ler: tek model cagrisi; deep: plan -> arama turlari -> sentez
    if backend != "deep":
        return [{"type": "model", "name": "answer"}]
    steps = [{"type": "model", "name": "plan"}]
    steps += [{"type": "tool", "name": "search", "args": {"iter": n}}
              for n in range(1, int(limits["max-iterations"]) + 1)]
    steps.append({"type": "model", "name": "synthesize"})
    return steps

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
    key = os.environ.get("RESPAN_API_KEY", "")
    model = os.environ.get("RESPAN_MODEL", "gpt-6.2-sol:free")

    def fn(step, ctx):
        body = json.dumps({"model": model, "messages": [
            {"role": "system", "content": ctx["arm"]["system"]},
            {"role": "user", "content": spec["user_message"]}]}).encode("utf-8")
        req = urllib.request.Request(base, data=body, headers={
            "Authorization": "Bearer " + key, "Content-Type": "application/json"})
        try:  # anahtar/cikti log'a yazilmaz (G5)
            with urllib.request.urlopen(req, timeout=120) as r:
                text = json.loads(r.read().decode("utf-8"))["choices"][0]["message"]["content"]
            return {"ok": True, "text": text, "tokens": 0}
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
                if res:
                    pending.remove(q)
                st["reflections"].append({"tur": turn, "alt_soru": q, "kanit_sayisi": len(res), "gap": q in pending})
            return {"ok": True, "text": "search %d" % turn, "tokens": used}
        st["gaps"] = [q + ": butce/kanit siniri nedeniyle fixture kaniti tamamlanamadi." for q in st["pending"]]
        out = "[MOCK] Dis kaynak dogrulanmadi.\n" + (
            "\n".join("{snippet} [{url}]".format(**i) for i in st["evidence"]) or "Bilmiyorum: fixture kaniti yok.")
        if st["gaps"]:
            out += "\nAcik gap'ler:\n- " + "\n- ".join(st["gaps"])
        ctx["extra"].update(output=out, reflection_log=st["reflections"], gap_list=st["gaps"],
                            budget_used={"iterations": st["iter"], "searches": st["searches"],
                                         "tokens": st["searches"] * DEEP_COST, "extracts": 0},
                            budget_limits={k: limits[k] for k in DEEP_LIMITS}, budget_status="[ESTIMATED]")
        return {"ok": True, "text": out, "tokens": DEEP_COST}
    return fn

def make_exec(spec, backend, feed, limits):
    if backend == "mock":
        return mock_exec
    if backend == "kilo":
        return kilo_exec(feed)
    if backend == "respan":
        return respan_exec(spec)
    return deep_exec(spec, limits)


def run_tools_parallel(tool_calls, exec_fn, registry=None):
    # D-98: read_only paralel, write sirayla; sonuc tool_call_id ile ayni sirada
    return approvals_mod.run_tools_parallel(tool_calls, exec_fn, registry or approvals_mod.ToolRegistry())


class Harness:
    """D-97: her model cagrisi ONCESI compaction.maybe_compact calisir.
    Butce kurali: compaction isn't free - summary side-call'lari max_steps'e
    SAYILIR (spend steps) ama token_ceiling'e karsi koruma saglar (messages kuculur).
    Prefix cache: head mesajlari (system + ilk user) bayt-ayni kalir; timestamp,
    model veya tool degisimi yapilmaz - compaction sonrasi cache invalid olur.
    """

    def __init__(self, trace_path=None, budget_kw=None, enforce_verification=False,
                 registry=None, approver=None, memory=None):
        self.trace_path, self.budget_kw = trace_path, dict(budget_kw or {})
        self.enforce_verification = enforce_verification
        self.registry = registry or approvals_mod.ToolRegistry()
        self.approver = approver
        self.memory = memory  # D-99: MemoryLayer | None; None ise davranis degismez

    def _gate(self, step, messages, skill_id, spec, evidence=None):
        # D-98: PASS -> kos, BLOCKED/REJECTED -> JSON hata icerigi (kosum surer), PAUSED -> durdur
        g = approvals_mod.check_approval(step["name"], messages, self.approver, self.registry,
                                         spec.get("expected_files"), skill_id, evidence)
        return g

    def run_once(self, spec, arm, rep, plan, exec_fn, viol=VIOL):
        b = Budget(**self.budget_kw)
        tr = Tracer(self.trace_path) if self.trace_path else NullTracer()
        skill_id = str(spec.get("skill_id") or spec.get("spec_id") or "YOK")
        ctx = {"spec": spec, "arm": arm, "rep": rep, "extra": {}}
        texts, touched, tests, err = [], [], None, None
        messages = [{"role": "system", "content": arm["system"]},
                    {"role": "user", "content": spec.get("user_message", "")}]
        mem_loaded, mem_written = False, False
        if self.memory is not None:  # D-99: run basinda persistent memory enjekte edilir
            loaded = self.memory.load()
            if loaded:
                messages.insert(1, {"role": "system", "content": "## PERSISTENT MEMORY\n" + loaded})
                mem_loaded = True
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
                        err = b.exceeded()
                        break
            if step["type"] == "tool":
                dup = b.repeated(step["name"], step.get("args"))
                if dup:
                    err = dup; tr.tool(step=i, name=step["name"], blocked=dup); break
                if approvals_mod.policy_block(step["name"], step.get("args"), i, messages, tr):
                    continue  # D-102 hook exit-2: bloklandi, JSON hata modele gitti, loop surer
                gate = self._gate(step, messages, skill_id, spec,
                                  {"tests": tests, "touched_files": touched})
                if gate["status"] == "PAUSED":
                    approvals_mod.pause_checkpoint(messages, i - 1, step["name"], rep, arm["name"])
                    paused = {"step": i, "name": step["name"], "plan_index": i - 1,
                              "approval": gate, "messages": messages,
                              "state": approvals_mod.dump_state(
                                  {"rep": rep, "arm": arm["name"], "step": i,
                                   "tool": step["name"], "approval": gate})}
                    tr.tool(step=i, name="approval_pause", blocked="PAUSED")
                    break
                if gate["status"] in ("BLOCKED", "REJECTED"):
                    text = json.dumps({"status": gate["status"], "tool": step["name"],
                                       "reason": gate["reason"]}, ensure_ascii=False)
                    texts.append(text)
                    messages.append({"role": "assistant", "content": "",
                                     "tool_calls": [{"id": "c%d" % i, "type": "function",
                                                     "function": {"name": step["name"]}}]})
                    messages.append({"role": "tool", "tool_call_id": "c%d" % i,
                                     "name": step["name"], "content": text})
                    tr.tool(step=i, name=step["name"], blocked=gate["status"])
                    continue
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
                messages.append({"role": "assistant", "content": "",
                                 "tool_calls": [{"id": "c%d" % i, "type": "function",
                                                 "function": {"name": step["name"]}}]})
                messages.append({"role": "tool", "tool_call_id": "c%d" % i, "name": step["name"],
                                 "content": str(res.get("text") or "")})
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
               "memory_loaded": mem_loaded, "memory_written": mem_written,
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

SPEC = {"spec_id": "D96-SELF", "control_system": "c", "user_message": "soru",
        "variants": [{"name": "v1", "system": "a"}]}

def self_test():
    tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_d96_trace.jsonl")
    ok, m = [], run_backend(SPEC, 2, "mock")
    rows = [r for v in m.values() for r in v]
    ok.append(("mock 2 kol 2 rep", len(rows) == 4 and all(r["ok"] for r in rows)))
    ok.append(("mock dogrulama gecti", rows[0]["verification"]["passed"] and rows[0]["trace_run_id"].startswith("RUN-")))
    ok.append(("kilo feed yok -> NO_FEED", run_backend(SPEC, 1, "kilo", feed={"v1": ["cevap"]})["CONTROL"][0].get("error") == "NO_FEED"))
    plan3 = [{"type": "model", "name": "m%d" % i} for i in range(1, 4)]
    ok.append(("step_limit durdurur", Harness(budget_kw={"max_steps": 2}).run_once(
        SPEC, {"name": "v1", "system": "a"}, 1, plan3, mock_exec).get("error") == "step_limit"))
    m4 = run_backend(SPEC, 1, "deep", limits={"max-iterations": 2})
    d = m4["v1"][0]
    ok.append(("deep kosum + gap -> partial", d["ok"] is True and d["partial"] is True and bool(d["gap_list"])))
    run_backend(SPEC, 1, "mock", trace_path=tmp)
    ok.append(("trace dosyasi yazildi", os.path.exists(tmp) and os.path.getsize(tmp) > 0))
    if os.path.exists(tmp):
        os.remove(tmp)
    plan = [{"type": "tool", "name": "read", "args": {"p": "a"}}] * 3
    row = Harness().run_once(SPEC, {"name": "v1", "system": "a"}, 1, plan, mock_exec)
    ok.append(("tekrar guard 3. cagri", row.get("error") == "same_call_3_times_change_approach"))

    def fat_exec(step, ctx):
        return {"ok": True, "text": ("y" * 8000) if step["type"] == "tool" else "cevap", "tokens": 0}

    plan_c = [{"type": "tool", "name": "read", "args": {"p": str(n)}} for n in range(1, 5)]
    plan_c.append({"type": "model", "name": "answer"})
    rc = Harness(budget_kw={"max_tokens": 1500}).run_once(
        SPEC, {"name": "v1", "system": "a"}, 1, plan_c, fat_exec)
    acts = [c["action"] for c in rc["compactions"]]
    ok.append(("D97 compaction tetiklendi", rc["ok"] is True and bool(acts)))
    ok.append(("D97 CLEAR ilk sirada", acts and acts[0] == "CLEAR"))
    ok.append(("D97 buyuk metin kalici olarak kirpildi", rc["final_tokens_estimate"] < 1500))
    rn = Harness().run_once(SPEC, {"name": "v1", "system": "a"}, 1, plan_c[:2], mock_exec)
    ok.append(("D97 kucuk baglamda NONE", rn["compactions"] == [] and rn["compaction_side_calls"] == 0))

    pr = [{"type": "tool", "name": "open_pr", "args": {"repo": "x"}}]
    ok.append(("D98 open_pr tests yok -> BLOCKED JSON", "BLOCKED" in Harness().run_once(
        SPEC, {"name": "v1", "system": "a"}, 1, pr, mock_exec)["output"]))

    def green_exec(step, ctx):  # once yesil test izi, sonra onay gerektiren cagri
        if step["name"] == "run_tests":
            return {"ok": True, "text": "ok", "tokens": 0,
                    "tests": {"passed": True, "failed": 0}}
        return mock_exec(step, ctx)

    plan_g = [{"type": "tool", "name": "run_tests", "args": {"s": "all"}}] + pr
    pz = Harness(approver=lambda n, m: None).run_once(SPEC, {"name": "v1", "system": "a"}, 1, plan_g, green_exec)
    ok.append(("D98 onay yok -> PAUSED", pz.get("paused") is True and
               approvals_mod.load_state(pz["resume_state"]["state"])["tool"] == "open_pr"))
    rj = Harness(approver=lambda n, m: False).run_once(SPEC, {"name": "v1", "system": "a"}, 1, plan_g, green_exec)
    ok.append(("D98 red -> REJECTED JSON", "rejected by user" in rj["output"]))
    pa = Harness(approver=lambda n, m: True).run_once(SPEC, {"name": "v1", "system": "a"}, 1, plan_g, green_exec)
    ok.append(("D98 onay -> PASS kosar", pa.get("paused") is None and pa["ok"] is True))
    ok.append(("D98 read paralel/write sirayla", len(run_tools_parallel(
        [{"id": "a", "name": "read"}, {"id": "b", "name": "edit"}], lambda tc: {"ok": True, "text": tc["id"]})) == 2))

    hv = (sys.modules.get("compaction") or sys.modules.get("tools.compaction")).history_version()
    ok.append(("D103 stale candidate -> cop", "STALE_CANDIDATE" in [c["action"] for c in Harness(budget_kw={"max_tokens": 1500}).run_once(dict(SPEC, compaction_attempt={"history_version": hv - 1, "model_id": "m", "compaction_hash": "h", "auth_owner": "u"}), {"name": "v1", "system": "a"}, 1, plan_c, fat_exec)["compactions"]])); ok.append(("D103 replacement history", Harness(budget_kw={"max_tokens": 1500}).run_once(dict(SPEC, compaction_attempt={"history_version": hv, "model_id": "m", "compaction_hash": "h", "auth_owner": "u"}), {"name": "v1", "system": "a"}, 1, plan_c, fat_exec)["ok"] is True))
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
