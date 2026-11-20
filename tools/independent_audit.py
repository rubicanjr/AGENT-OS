#!/usr/bin/env python3
# independent_audit.py - D-107 bagimsiz denetim (G7 deterministik). Yalniz stdlib.
# K1 commit | K2 karar satiri | K3 self-test | K4 satir limiti | K5 donmus dosya
# K6 gap etiketi | K7 qa_report. DECISION_LOG salt-okur; LLM yargisi yok.
import argparse, json, os, re, subprocess, sys, tempfile
LOG = "superagent/00_charter/DECISION_LOG.md"
QA = "superagent/04_docs_memory_context/qa_reports"
FROZEN, SCORES = ("tools/compaction.py", "tools/tracing.py"), (5, 3, 0)
PASS, BULGU, SKIP, ERR = "PASS", "BULGU", "SKIP", "RUN_ERROR"

def sh(cmd, t=60):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=t)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as e:
        return -1, str(e)

def git(*a):
    return sh(["git"] + list(a), 30)

def read(p):
    try:
        return open(p, encoding="utf-8").read()
    except OSError:
        return None

def verdict(bad, note):
    return (BULGU, "; ".join(bad)) if bad else (PASS, note)

def k1(did, g=git):
    c, o = g("log", "--format=%H", "--grep", did)
    hs = o.split()
    if c:
        return ERR, "git log basarisiz: " + o.strip()[:80], None
    return (PASS, hs[0][:10], hs[0]) if hs else (BULGU, "commit yok: " + did, None)

def k2(did, log):
    if log is None:
        return ERR, "DECISION_LOG okunamadi"
    n = len(re.findall(r"^\|\s*\**" + re.escape(did) + r"\b", log, re.M))
    return (PASS, "1 karar satiri") if n == 1 else (BULGU, "karar satiri %d kez (tek olmali)" % n)

def k3(mods, fn=None):
    fn = fn or (lambda m: sh([sys.executable, m, "--self-test"]))
    bad = ["%s exit=%s" % (m, fn(m)[0]) for m in mods if fn(m)[0] != 0]
    return verdict(bad, "%d/%d self-test exit 0" % (len(mods), len(mods)))

def k4(lim):
    if not lim:
        return SKIP, "limit verilmedi"
    bad = [("%s diskte yok" % p) if (t := read(p)) is None else
           ("%s %d > %d" % (p, len(t.splitlines()), mx) if len(t.splitlines()) > mx else "")
           for p, mx in lim.items()]
    return verdict([b for b in bad if b], "%d dosya limit icinde" % len(lim))
def k5(commit, g=git):
    if not commit:
        return SKIP, "commit yok (K1)"
    c, o = g("show", "--stat", "--format=", commit)
    if c:
        return ERR, "git show basarisiz: " + o.strip()[:80]
    hit = [f for f in FROZEN if f in o]
    return verdict(["donmus dosya degisti: " + ", ".join(hit)] if hit else [], "donmus dosya diff'te yok")

def k6(mods):
    bad = ["%s diskte yok" % m if (t := read(m)) is None else
           ("" if "CAPABILITY_GAP" in t else "%s gap etiketi yok" % m) for m in mods]
    return verdict([b for b in bad if b], "%d modul gap beyanli" % len(mods))

def k7(did, rep=None):
    p = rep or os.path.join(QA, did + ".json")
    if (t := read(p)) is None:
        return BULGU, "rapor diskte yok (retroactive degil): " + p
    try:
        d = json.loads(t)
    except ValueError as e:
        return BULGU, "rapor JSON gecersiz: %s" % e
    s = d.get("scores")
    v = list(s.values()) if isinstance(s, dict) else [r.get("score") for r in (s or []) if isinstance(r, dict)]
    if not v:
        return BULGU, "raporda puan yok"
    if any(x not in SCORES for x in v):
        return BULGU, "skala ihlali (yalniz 5/3/0): %s" % v
    if d.get("total") != sum(v):
        return BULGU, "puan toplami != total (%s vs %s)" % (sum(v), d.get("total"))
    return PASS, "%d kriter, toplam %s" % (len(v), d.get("total"))
def audit(did, mods, lim=None, rep=None, deps=None):
    d, g = deps or {}, (deps or {}).get("git", git)
    st, note, commit = k1(did, g)
    rows = [("K1", st, note), ("K2",) + k2(did, d["log"] if "log" in d else read(LOG)),
            ("K3",) + k3(mods, d.get("st")), ("K4",) + k4(lim or {}), ("K5",) + k5(commit, g),
            ("K6",) + k6(mods), ("K7",) + k7(did, rep)]
    code = 2 if any(r[1] == ERR for r in rows) else (1 if any(r[1] == BULGU for r in rows) else 0)
    print("DENETIM %s -> %s" % (did, ("PASS", "BULGU", "RUN_ERROR")[code]))
    print("\n".join("  %-3s %-9s %s" % r for r in rows))
    return rows, code

def tmp(s, suf):
    f = tempfile.NamedTemporaryFile("w", suffix=suf, delete=False, encoding="utf-8")
    f.write(s); f.close()
    return f.name
def self_test():
    four, gap = tmp("a\nb\nc\nd\n", ".py"), tmp("# CAPABILITY_GAP: x\n", ".py")
    b4, gd = (tmp(json.dumps({"scores": {"Q1": a, "Q2": 3}, "total": a + 3}), ".json") for a in (4, 5))
    deps = {"git": lambda *a: (0, "abc1234\n" if "log" in a else " tools/agent_loop.py | 1"),
            "log": "| **D-900** | x |\n", "st": lambda m: (0, "ok")}
    docs, code = audit("D-900", [gap], {gap: 10}, gd, deps)
    ok = [("A1 K1 commit yok -> BULGU", k1("D-999", lambda *a: (0, ""))[0] == BULGU),
          ("A2 K2 satir cift -> BULGU", k2("D-1", "| **D-1** | a\n| **D-1** | b\n")[0] == BULGU),
          ("A3 K3 self-test FAIL -> BULGU", k3(["m.py"], lambda m: (1, "x"))[0] == BULGU),
          ("A4 K4 limit asimi -> BULGU", k4({four: 3})[0] == BULGU),
          ("A5 K5 donmus dosya -> BULGU", k5("abc", lambda *a: (0, " tools/compaction.py | 2"))[0] == BULGU),
          ("A6 K6 gap etiketi yok -> BULGU", k6([four])[0] == BULGU),
          ("A7 K7 rapor yok -> BULGU", k7("D-000", four + ".yok")[0] == BULGU),
          ("A8 K7 skala ihlali 4 -> BULGU", k7("D-001", b4)[0] == BULGU),
          ("A9 K7 tutarli rapor -> PASS", k7("D-002", gd)[0] == PASS),
          ("A10 temiz senaryo -> exit 0", code == 0 and all(r[1] == PASS for r in docs))]
    for p in (four, gap, b4, gd):
        try: os.unlink(p)
        except OSError: pass
    print("\n".join(("[OK]  " if p else "[FAIL] ") + n for n, p in ok))
    return 0 if all(p for _, p in ok) else 1

def main(argv):
    ap = argparse.ArgumentParser(add_help=False)
    for f, kw in (("--decision", {}), ("--report", {}), ("--self-test", {"action": "store_true"}),
                  ("--module", {"action": "append", "default": []}), ("--limit", {"action": "append", "default": []})):
        ap.add_argument(f, **kw)
    a = ap.parse_args(argv[1:])
    if a.self_test:
        return self_test()
    if (bad := [it for it in a.limit if not it.rpartition("=")[2].isdigit()]):
        print("FAIL: limit formati <path>=<max>: " + "; ".join(bad))
        return 2
    if not a.decision:
        print("kullanim: python tools/independent_audit.py --decision D-107 --module <path> --limit <path>=<max> [--report <json>]")
        return 2
    lim = {k: int(v) for k, _, v in (it.rpartition("=") for it in a.limit)}
    return audit(a.decision, a.module, lim, a.report)[1]
if __name__ == "__main__":
    sys.exit(main(sys.argv))
