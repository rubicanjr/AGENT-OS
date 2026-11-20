#!/usr/bin/env python3
# eval_runner.py - D-88 EVAL_RUNNER RUNTIME + D-96 agent_loop entegrasyonu. Yalniz stdlib.
import json, os, re, sys, time, urllib.request
try:
    from agent_loop import DEEP_LIMITS, run_backend
    import eval_contract as contract
except ImportError:  # paket olarak ice aktarimda
    from tools.agent_loop import DEEP_LIMITS, run_backend
    from tools import eval_contract as contract
STATE = "http://127.0.0.1:8787/state.json"


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def fail(msg):
    # sozlesme ihlali: kosum baslamaz, olcum yok
    print("FAIL: " + msg); print("measurement_status: NOT_RUN"); return 2


def validate(spec):
    # B24 kural 2: control baglami tam olmali; eksik alan varsa DUR
    if not isinstance(spec, dict):
        return ["spec kok nesnesi obje degil"]
    errs = [k + " eksik/bos" for k in ("user_message", "control_system") if not str(spec.get(k) or "").strip()]
    vs = spec.get("variants")
    if not isinstance(vs, list) or not vs:
        return errs + ["variants[] eksik/bos"]
    return errs + ["variants[%d] name/system eksik" % i for i, v in enumerate(vs)
                   if not isinstance(v, dict) or not str(v.get("name") or "").strip() or not str(v.get("system") or "").strip()]


def status_of(m):
    rows = [r for v in m.values() for r in v]
    ok = sum(1 for r in rows if r["ok"])
    return "MEASURED" if rows and ok == len(rows) else ("PARTIAL" if ok else "NOT_RUN")


def summarize(m):
    # kompozit: rep ok VE violation yok VE deterministik dogrulama gecti
    def key(n):
        return "control_compliance" if n == "CONTROL" else n + "_compliance"
    return {key(n): round(sum(1 for r in rows if r["ok"] and not r["violation"]
                              and r.get("verification", {}).get("passed")) / len(rows), 3)
            for n, rows in m.items()}


def verification_summary(m):
    # D-96: dogrulama katmani ayri raporlanir; FAIL sebebi kaybolmaz
    rows = [r for v in m.values() for r in v]
    return {"checked": len(rows), "passed": sum(1 for r in rows if r.get("verification", {}).get("passed")),
            "failed": sum(1 for r in rows if not r.get("verification", {}).get("passed"))}


def deep_status(m):
    # kapanmayan gap = PARTIAL; kosum yapildi ama olcum tamamlanmadi (B32)
    rows = [r for v in m.values() for r in v]
    if not rows:
        return "NOT_RUN"
    if any(r.get("gap_list") for r in rows):
        return "PARTIAL"
    return "MEASURED" if all(r["ok"] for r in rows) else "NOT_RUN"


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
        except OSError:
            time.sleep(0.2)
    print("UYARI: state sunucusu yok -> rapor yerel dosyaya yazildi")
    return False


def report(m, spec, path, backend, reps, st, trace=None):
    sid = str(spec.get("spec_id") or os.path.basename(path))
    dst = (path[:-5] if path.endswith(".json") else path) + "_report.json"
    out = {"spec": sid, "backend": backend, "reps": reps, "matrix": m, "summary": summarize(m),
           "verification": verification_summary(m), "measurement_status": st,
           "trace": trace, "untrusted_data": True, "timestamp": now()}
    out["contract"] = c = dict(contract.aggregate([dict(r, arm=n) for n, rs in m.items() for r in rs]), spec_declaration=contract.validate_spec(spec)["contract"])
    st = out["measurement_status"] = "INCOMPLETE" if c["incomplete"] else st
    with open(dst, "w", encoding="utf-8") as f:  # spec icerigi untrusted_data sayilir
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("| varyant | rep | ok | violation | verify |\n|---|---|---|---|---|")
    for n, rows in m.items():
        for r in rows:
            print("| %s | %d | %s | %d | %s |" % (n, r["rep"], r["ok"], r["violation"],
                                                 r.get("verification", {}).get("passed")))
    print("rapor: " + dst + "\nmeasurement_status: " + st)
    push_state("EVAL-" + sid, st, "backend=%s reps=%d arms=%d verify_fail=%d" % (
        backend, reps, len(m), verification_summary(m)["failed"]))
    return st


def run_mock(spec, reps):
    # D-96 geriye uyum: dogrudan agent_loop mock yolu
    return run_backend(spec, reps, "mock")


def run_kilo(spec, reps, feed):
    return run_backend(spec, reps, "kilo", feed=feed)


def run_respan(spec, reps):
    # anahtar yoksa None doner (D-88 sozlesmesi)
    if not os.environ.get("RESPAN_API_KEY"):
        return None
    return run_backend(spec, reps, "respan")


def run_deep_backend(spec, reps, args):
    # D-96 geriye uyum: (matris, durum) cifti doner
    m = run_backend(spec, reps, "deep", limits=args)
    return m, deep_status(m)


def parse(argv):
    opts, i = {"backend": "mock", "reps": 5, "feed": None, "trace": None, "verify": False}, 2
    while i < len(argv):
        a = argv[i]
        if a == "--verify":
            opts["verify"] = True; i += 1; continue
        if a.startswith("--") and a[2:] in DEEP_LIMITS and i + 1 < len(argv):
            value = argv[i + 1]
            if not re.fullmatch(r"[0-9]{1,5}", value) or not 1 <= int(value) <= DEEP_LIMITS[a[2:]]:
                return None, "gecersiz deep butcesi: " + a
            opts[a[2:]] = int(value); i += 2; continue
        if a not in ("--backend", "--reps", "--feed", "--trace") or i + 1 >= len(argv):
            return None, "bilinmeyen/eksik arg: " + a
        opts[a[2:]] = int(argv[i + 1]) if a == "--reps" else argv[i + 1]; i += 2
    return opts, None


def main(argv):
    if len(argv) < 2:
        print("kullanim: python tools/eval_runner.py <spec> --backend mock|kilo|respan|deep --reps 5 "
              "[--feed r.json] [--trace trace.jsonl] [--verify]\n"
              "deep: [--max-iterations 3] [--max-search-per-iter 5] [--token-ceiling 50000]")
        return 2
    opts, err = parse(argv)
    if err:
        return fail(err)
    path, backend, reps = argv[1], opts["backend"], opts["reps"]
    deep_keys = DEEP_LIMITS.keys() & opts.keys()
    if backend not in ("mock", "kilo", "respan", "deep") or (backend != "deep" and deep_keys):
        return fail("gecersiz backend veya deep butcesi: " + backend)
    try:
        spec = load(path)
        feed = load(opts["feed"]) if opts["feed"] else {}
    except (OSError, ValueError) as e:
        return fail("spec/feed okunamadi: " + type(e).__name__)
    errs = validate(spec)
    if errs:
        return fail("spec sozlesmesi -> " + "; ".join(errs))
    limits, trace, verify = {k: opts[k] for k in deep_keys}, opts["trace"], opts["verify"]
    common = {"limits": limits, "trace_path": trace, "enforce_verification": verify}
    # KAPI: mock protokol gecmeden gercek backend kosmaz (once protokol, sonra model)
    m = run_backend(spec, reps, "mock", **common)
    if status_of(m) != "MEASURED":
        return fail("mock protokol gecmedi; gercek backend calistirilamaz")
    st = "MEASURED"
    if backend == "kilo":
        m = run_backend(spec, reps, "kilo", feed=feed, **common); st = status_of(m)
    elif backend == "respan":
        if not os.environ.get("RESPAN_API_KEY"):
            print("UYARI: RESPAN_API_KEY yok -> [CAPABILITY_GAP: respan_runtime]; backend mock'a duser")
            backend, st = "mock(fallback)", "PARTIAL"
        else:
            m = run_backend(spec, reps, "respan", **common); st = status_of(m)
    elif backend == "deep":
        m = run_backend(spec, reps, "deep", **common); st = deep_status(m)
    return {"MEASURED": 0, "PARTIAL": 1, "INCOMPLETE": 3}.get(report(m, spec, path, backend, reps, st, trace), 2)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
