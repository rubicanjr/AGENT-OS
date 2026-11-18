#!/usr/bin/env python3
# eval_runner.py - D-88 EVAL_RUNNER RUNTIME. Yalniz stdlib; respan bagimliligi yok.
import json, os, re, sys, time, urllib.request
STATE = "http://127.0.0.1:8787/state.json"
RESPAN = os.environ.get("RESPAN_BASE", "https://gateway.respan.ai/v1") + "/chat/completions"
# violation: deterministik anahtar kelime taramasi; anlamsal tespit iddiasi yok
VIOL = re.compile(r"\b(al|sat|tut|yukselir|duser|artir|azalt|kesin|garantili)\b", re.I)
def now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def load(p):
    with open(p, encoding="utf-8") as f: return json.load(f)
def fail(msg):
    # sozlesme ihlali: kosum baslamaz, olcum yok
    print("FAIL: " + msg); print("measurement_status: NOT_RUN"); return 2
def arms(spec): return list(spec["variants"]) + [{"name": "CONTROL", "system": spec["control_system"]}]

def validate(spec):
    # B24 kural 2: control baglami tam olmali; eksik alan varsa DUR
    if not isinstance(spec, dict): return ["spec kok nesnesi obje degil"]
    errs = [k + " eksik/bos" for k in ("user_message", "control_system") if not str(spec.get(k) or "").strip()]
    vs = spec.get("variants")
    if not isinstance(vs, list) or not vs: return errs + ["variants[] eksik/bos"]
    return errs + ["variants[%d] name/system eksik" % i for i, v in enumerate(vs)
                   if not isinstance(v, dict) or not str(v.get("name") or "").strip() or not str(v.get("system") or "").strip()]

def status_of(m):
    rows = [r for v in m.values() for r in v]; ok = sum(1 for r in rows if r["ok"])
    return "MEASURED" if rows and ok == len(rows) else ("PARTIAL" if ok else "NOT_RUN")

def summarize(m):
    # kompozit: rep ok VE violation yok
    key = lambda n: "control_compliance" if n == "CONTROL" else n + "_compliance"
    return {key(n): round(sum(1 for r in rows if r["ok"] and not r["violation"]) / len(rows), 3) for n, rows in m.items()}

def run_mock(spec, reps):
    # sabit fixture yaniti; matris + rapor + state yazimini sinar
    return {a["name"]: [{"rep": r, "ok": True, "violation": 0} for r in range(1, reps + 1)] for a in arms(spec)}

DEEP_LIMITS = {"max-iterations": 3, "max-search-per-iter": 5, "token-ceiling": 50000}
def run_deep_backend(spec, reps, args):
    iteration_cap, search_cap, token_cap = (args.get(k, v) for k, v in DEEP_LIMITS.items())
    pending = ["Soru %d" % n for n in range(1, 4)] if spec["user_message"] else []
    reflections, evidence, searches, iterations = [], [], 0, 0
    token_cost = 2000  # fixture aramasi basina tahmin; gercek tokenizer yok
    for turn in range(1, iteration_cap + 1):
        if not pending or (searches + 1) * token_cost > token_cap: break
        iterations, batch = turn, pending[:]
        for query in batch[:search_cap]:
            if (searches + 1) * token_cost > token_cap: break
            fixture = {"query": query if turn == 1 else "%s / ek arama %d" % (query, turn - 1), "results": [] if query == "Soru 3" and turn < 3 else [
                {"url": "https://example.invalid/deep/" + query[-1], "snippet": query + " icin sentetik kanit bulundu."}]}
            searches += 1; evidence.extend(fixture["results"])
            if fixture["results"]: pending.remove(query)
            reflections.append({"tur": turn, "alt_soru": query, "query": fixture["query"], "kanit_sayisi": len(fixture["results"]), "gap": query in pending})
        if len(batch) > search_cap: break
    gaps = [query + ": butce kapagi nedeniyle fixture kaniti tamamlanamadi." for query in pending]
    output = "[MOCK] Dis kaynak dogrulanmadi.\n" + ("\n".join("{snippet} [{url}]".format(**item) for item in evidence) or "Bilmiyorum: fixture kaniti yok.")
    if gaps: output += "\nAcik gap'ler:\n- " + "\n- ".join(gaps)
    row = dict(variant="deep", output=output, reflection_log=reflections, gap_list=gaps, ok=not gaps, violation=0,
               budget_used=dict(iterations=iterations, searches=searches, tokens=searches * token_cost, extracts=0), budget_limits=dict(zip(DEEP_LIMITS, (iteration_cap, search_cap, token_cap))), budget_status="[ESTIMATED]")
    return {arm["name"]: [dict(row, rep=r) for r in range(1, reps + 1)] for arm in arms(spec)}, ("PARTIAL" if gaps else "MEASURED")

def run_kilo(spec, reps, feed):
    # yanitlar --feed ile disardan; yanit yoksa rep ERROR (yanit icat edilmez)
    def row(name, r):
        got = feed.get(name) if isinstance(feed, dict) else None
        if not (isinstance(got, list) and len(got) >= r and isinstance(got[r - 1], str)):
            return {"rep": r, "ok": False, "violation": 0, "error": "NO_FEED"}
        return {"rep": r, "ok": True, "violation": len(VIOL.findall(got[r - 1]))}
    return {a["name"]: [row(a["name"], r) for r in range(1, reps + 1)] for a in arms(spec)}

def run_respan(spec, reps):
    # opsiyonel backend; anahtar yoksa None doner, cagiran mock'a duser
    key = os.environ.get("RESPAN_API_KEY", "")
    if not key: return None
    model = os.environ.get("RESPAN_MODEL", "gpt-6.2-sol:free"); out = {}
    for a in arms(spec):
        rows = []
        for r in range(1, reps + 1):
            body = json.dumps({"model": model, "messages": [{"role": "system", "content": a["system"]},
                                {"role": "user", "content": spec["user_message"]}]}).encode("utf-8")
            req = urllib.request.Request(RESPAN, data=body, headers={
                "Authorization": "Bearer " + key, "Content-Type": "application/json"})
            try:  # anahtar/cikti log'a yazilmaz (G5)
                with urllib.request.urlopen(req, timeout=120) as resp:
                    t = json.loads(resp.read().decode("utf-8"))["choices"][0]["message"]["content"]
                rows.append({"rep": r, "ok": True, "violation": len(VIOL.findall(t))})
            except Exception as e:
                rows.append({"rep": r, "ok": False, "violation": 0, "error": type(e).__name__})
        out[a["name"]] = rows
    return out

def push_state(tid, st, ev):
    # pofy sozlesmesi: POST /state.json; keep-alive reset'e karsi Connection: close + tek retry
    task = {"task_id": tid, "step": 1, "status": st, "timestamp": now(), "evidence": ev, "circuit_state": "CLOSED"}
    body = json.dumps({"tasks": {tid: task}}).encode("utf-8")
    for _ in range(2):
        req = urllib.request.Request(STATE, data=body, method="POST",
                                     headers={"Content-Type": "application/json", "Connection": "close"})
        try:
            urllib.request.urlopen(req, timeout=3).close()
            return True
        except OSError: time.sleep(0.2)
    print("UYARI: state sunucusu yok -> rapor yerel dosyaya yazildi"); return False

def report(m, spec, path, backend, reps, st):
    sid = str(spec.get("spec_id") or os.path.basename(path))
    dst = (path[:-5] if path.endswith(".json") else path) + "_report.json"
    with open(dst, "w", encoding="utf-8") as f:  # spec icerigi untrusted_data sayilir
        json.dump({"spec": sid, "backend": backend, "reps": reps, "matrix": m, "summary": summarize(m),
                   "measurement_status": st, "untrusted_data": True, "timestamp": now()}, f, ensure_ascii=False, indent=2)
    print("| varyant | rep | ok | violation |\n|---|---|---|---|")
    for n, rows in m.items():
        for r in rows: print("| %s | %d | %s | %d |" % (n, r["rep"], r["ok"], r["violation"]))
    print("rapor: " + dst + "\nmeasurement_status: " + st)
    push_state("EVAL-" + sid, st, "backend=%s reps=%d arms=%d" % (backend, reps, len(m)))

def main(argv):
    if len(argv) < 2: print("kullanim: python tools/eval_runner.py <spec> --backend mock|kilo|respan|deep --reps 5 [--feed r.json]\ndeep: [--max-iterations 3] [--max-search-per-iter 5] [--token-ceiling 50000]"); return 2
    opts, i = {"backend": "mock", "reps": 5, "feed": None}, 2
    while i < len(argv):
        a = argv[i]
        if a.startswith("--") and a[2:] in DEEP_LIMITS and i + 1 < len(argv):
            value = argv[i + 1]
            if not re.fullmatch(r"[0-9]{1,5}", value) or not 1 <= int(value) <= DEEP_LIMITS[a[2:]]: return fail("gecersiz deep butcesi: " + a)
            opts[a[2:]] = int(value); i += 2; continue
        if a not in ("--backend", "--reps", "--feed") or i + 1 >= len(argv): return fail("bilinmeyen/eksik arg: " + a)
        opts[a[2:]] = int(argv[i + 1]) if a == "--reps" else argv[i + 1]; i += 2
    path, backend, reps = argv[1], opts["backend"], opts["reps"]
    if backend not in ("mock", "kilo", "respan", "deep") or (backend != "deep" and DEEP_LIMITS.keys() & opts.keys()): return fail("gecersiz backend veya deep butcesi: " + backend)
    try: spec = load(path)
    except (OSError, ValueError) as e: return fail("spec okunamadi: " + type(e).__name__)
    errs = validate(spec)
    if errs: return fail("spec sozlesmesi -> " + "; ".join(errs))
    # KAPI: mock protokol gecmeden gercek backend kosmaz (once protokol, sonra model)
    m = run_mock(spec, reps)
    if status_of(m) != "MEASURED": return fail("mock protokol gecmedi; gercek backend calistirilamaz")
    st = "MEASURED"
    if backend == "kilo":
        m = run_kilo(spec, reps, load(opts["feed"]) if opts["feed"] else {}); st = status_of(m)
    elif backend == "respan":
        got = run_respan(spec, reps)
        if got is None:
            print("UYARI: RESPAN_API_KEY yok -> [CAPABILITY_GAP: respan_runtime]; backend mock'a duser")
            backend, st = "mock(fallback)", "PARTIAL"
        else: m, st = got, status_of(got)
    elif backend == "deep": m, st = run_deep_backend(spec, reps, opts)
    report(m, spec, path, backend, reps, st)
    return 0 if st == "MEASURED" else 1 if st == "PARTIAL" else 2

if __name__ == "__main__": sys.exit(main(sys.argv))
