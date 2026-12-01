#!/usr/bin/env python3
# office_dispatch.py - D-118 OFFICE_DISPATCHER: VERIFIER -> COMMITTER otomatik zinciri.
# BUILDER otomatik CAGRILMAZ (Kilo Code oturumu manuel; gap builder_manual).
# stdlib-only; ag/LLM yok. D-116 role_gate + D-117 office_stream SALT-OKUNUR (import).
import io, json, os, re, shutil, subprocess, sys, tempfile
from contextlib import redirect_stdout
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import office_stream as stream, role_gate
SCRIPTS = os.path.join(ROOT, "scripts")
QA = os.path.join(ROOT, "superagent", "04_docs_memory_context", "qa_reports")
LOG = os.path.join(ROOT, "superagent", "00_charter", "DECISION_LOG.md")
TRANS, GATE, PASS, FAIL, ALLOW, DENY = "TRANSITION:", "gate_exit=", "PASS", "FAIL", "ALLOW", "DENY"
DID_RE = re.compile(r"^D-[0-9]{3}$")

def _slug(did): return did.replace("-", "").lower()
def verifier_script(did):
    b = os.path.realpath(SCRIPTS); p = os.path.realpath(os.path.join(b, "office_verifier_%s.ps1" % _slug(did)))
    if not DID_RE.match(str(did)) or os.path.dirname(p) != b: raise ValueError("bad_decision_id")
    return p
def stage_paths(did, log=None, extra=(), allowdir=None):
    try:
        with open(os.path.join(allowdir or os.path.join(ROOT, "superagent", "03_briefs"), did + "_allowlist.json"), encoding="utf-8") as f: spec = json.load(f)
    except (OSError, ValueError): spec = {}
    cand = [log or LOG] + list(extra) + [os.path.join(ROOT, str(x).replace("/", os.sep)) for x in spec.get("unfrozen", [])]
    return list(dict.fromkeys(p for p in cand if p and os.path.exists(p)))
def pwsh(s): return ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", s]

def _sh(cmd, t=900):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=t)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as e: return -1, str(e)

def parse_gate(out):
    # fail-closed: gate satiri yoksa DENY; coklu satirda SON satir gecerli
    hits = [l.split(GATE, 1)[1].strip() for l in str(out).splitlines() if GATE in l]
    if not hits: return DENY, "gate_exit_missing"
    return (ALLOW, GATE + "0") if hits[-1] == "0" else (DENY, GATE + hits[-1])

def ensure_log(did, path):
    # varsa skip (idempotent), yoksa tek satir append; uzerine yazma YOK
    try: t = open(path, encoding="utf-8").read()
    except OSError: t = ""
    if any(l.lstrip().startswith("| **" + did + "**") for l in t.splitlines()): return "skipped"
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write("| **%s** | OFFICE_DISPATCHER | VERIFIER+COMMITTER otomatik | dispatched |\n" % did)
    return "appended"

def run_dispatch(did, deps=None):
    d = deps or {}; run = d.get("run", _sh); path = d.get("stream")
    sc = d.get("script", verifier_script); script = sc(did) if callable(sc) else sc
    steps = []
    def ev(action, status="OK", detail="", role="SYSTEM"):
        r = stream.emit(did, did, role, action, status, detail, path); steps.append(action + ":" + r["status"])
        return r["status"] == "WRITTEN"
    def hold(why, status="RED"):
        # O-1: ON_HOLD kaydinin status'u KAYIT durumudur (D-117); is sonucu detail'dedir ki states()/viewer gecisi uygulayabilsin.
        ev(TRANS + "ON_HOLD", "OK", status + " " + why, "SYSTEM"); return {"verdict": FAIL, "steps": steps, "reason": why}
    def jblocked(): return {"verdict": FAIL, "steps": steps, "reason": "journal_write_failed:" + steps[-1]}
    if not ev("dispatch_start", detail="dispatcher", role="SYSTEM"): return jblocked()   # O-2: yan etki ONCESI abort
    if not script or not os.path.exists(script): return hold("verifier_script_missing", "BLOCKED")
    _, out = run(pwsh(script)); gate, why = parse_gate(out)
    if not ev(TRANS + "IN_PROGRESS", detail="verifier gate=" + str(gate), role="VERIFIER"): return jblocked()
    if gate != ALLOW: return hold(why)
    chk = d.get("interlock", role_gate.check)
    ic = chk(did, "commit", {"id": d.get("actor", "rubi-committer"), "role": "COMMITTER"}, d.get("qa", QA))
    if not ev(TRANS + "IN_PROGRESS", detail="commit_auth " + (ALLOW if ic["allowed"] else DENY), role="COMMITTER"): return jblocked()
    if not ic["allowed"]: return hold("interlock:" + ic["reason"])
    steps.append("gate:" + ALLOW); steps.append("log:" + ensure_log(did, d.get("log", LOG)))
    rc, br = run(["git", "rev-parse", "--abbrev-ref", "HEAD"])
    if rc != 0: return hold("branch_read_failed")
    br = br.strip()
    if br == "HEAD": return hold("branch_detached")
    if br == "master":
        if not ev(TRANS + "IN_PROGRESS", detail="commit_skipped: master branch (COMMITTER=kullanici, AGENTS.md S1)", role="COMMITTER"): return jblocked()
    else:
        stage = ["git", "add", "--"] + stage_paths(did, d.get("log", LOG), d.get("files") or (), d.get("allowdir"))
        for cmd in (stage, ["git", "commit", "-m", did + ": office dispatch"]):
            rc, o = run(cmd); steps.append("git_%s:%d" % (cmd[1], rc))
            if rc != 0 and "nothing to commit" not in o: return hold("git_%s_failed" % cmd[1])
            if not ev(TRANS + "IN_PROGRESS", detail="git_" + cmd[1] + " exit=%d" % rc, role="COMMITTER"): return jblocked()
    rc, _ = run([sys.executable, os.path.join(HERE, "independent_audit.py"), "--decision", did])
    steps.append("audit:%d" % rc)
    if rc != 0: return hold("audit_exit=%d" % rc)
    if not ev(TRANS + "IN_PROGRESS", detail="audit_result exit=%d" % rc, role="VERIFIER"): return jblocked()
    if not ev(TRANS + "DONE", detail="audit_pass", role="COMMITTER"): return jblocked()  # O-2: DONE yazilamazsa PASS YOK
    return {"verdict": PASS, "steps": steps, "reason": None}

def run_batch(ids, deps=None):
    # FAIL-stop: ilk FAIL'de dur, kalan kosulmaz
    res = []
    for did in ids:
        r = run_dispatch(did, deps); res.append({"decision": did, "verdict": r["verdict"], "reason": r["reason"]})
        if r["verdict"] != PASS: break
    return res

def _status(path=None):
    p = path or stream.stream_path()
    print(stream.board(path=p) + "\nWAITING_DECISION: " + (", ".join(stream.waiting(p)) or "(yok)"))

def _rm(base):
    def one(func, p, exc):
        try: os.chmod(p, 0o700); func(p)
        except OSError: pass
    shutil.rmtree(base, onerror=one)

def _fake(gate="0", audit=0, git=0, branch="ok"):
    calls = []
    def run(cmd):
        cmd = list(cmd); calls.append(cmd)
        if cmd and str(cmd[0]).lower().endswith("powershell"): return 0, GATE + gate + "\n"
        if "--decision" in cmd: return audit, "audit"
        if len(cmd) > 1 and cmd[1] == "rev-parse": return 0, branch + "\n"
        if len(cmd) > 1 and cmd[1] == "commit": return git, ("nothing to commit" if git else "ok")
        return 0, "ok"
    return run, calls

def self_test():
    base, ok = tempfile.mkdtemp(prefix="d118_", dir=ROOT), []
    scr = os.path.join(base, "office_verifier_d116.ps1")
    open(scr, "w", encoding="utf-8").write("# fake verifier (yalniz varlik testi)\n")
    sp, lg = os.path.join(base, "e.jsonl"), os.path.join(base, "log.md")
    def D(did, script=scr, ic=None, **kw):
        run, calls = _fake(**kw)
        return run_dispatch(did, {"run": run, "stream": sp, "log": lg, "qa": QA, "script": script,
                                  "interlock": ic or role_gate.check}), calls
    def deps(name, script=scr):
        return {"run": _fake()[0], "stream": os.path.join(base, name), "log": lg, "qa": QA, "script": script}
    def chk(n, c): ok.append((n, bool(c)))
    r1, _ = D("D-116")
    chk("D1 D-116 dispatch -> PASS (gate ALLOW + audit 0)", r1["verdict"] == PASS and "gate:ALLOW" in r1["steps"])
    r2, _ = D("D-117"); chk("D2 D-117 dispatch -> PASS", r2["verdict"] == PASS)
    r3, _ = D("D-999", script="")
    chk("D3 D-999 script yok -> FAIL", r3["verdict"] == FAIL and r3["reason"] == "verifier_script_missing")
    buf = io.StringIO()
    with redirect_stdout(buf): _status(os.path.join(base, "empty.jsonl"))
    chk("D4 --status bos dosyada crash yok", "STATE" in buf.getvalue() and "WAITING_DECISION" in buf.getvalue())
    r5 = run_batch(["D-116", "D-117"], deps("b5.jsonl"))
    chk("D5 --batch D-116,D-117 -> ikisi de PASS", [x["verdict"] for x in r5] == [PASS, PASS])
    r6 = run_batch(["D-116", "D-999"], deps("b6.jsonl", lambda x: scr if x != "D-999" else ""))
    chk("D6 batch FAIL-stop: D-116 PASS, D-999 FAIL, durur",
        [(x["decision"], x["verdict"]) for x in r6] == [("D-116", PASS), ("D-999", FAIL)])
    acts = [e.action for e in stream.read_events(sp)]
    chk("D7 olay zinciri dispatch_start -> DONE / ON_HOLD",
        "dispatch_start" in acts and TRANS + "DONE" in acts and TRANS + "ON_HOLD" in acts)
    r8, _ = D("D-888", script=""); h8 = [e for e in stream.read_events(sp) if e.task_id == "D-888"]
    chk("D8 script yok -> ON_HOLD yazilir (status=OK kayit, detail=BLOCKED), crash yok",
        r8["verdict"] == FAIL and h8 and h8[-1].action == TRANS + "ON_HOLD" and h8[-1].status == "OK" and h8[-1].detail.startswith("BLOCKED"))
    r9, _ = D("D-777", audit=1, ic=lambda *a: {"allowed": True, "reason": "allowed"})
    h9 = [e for e in stream.read_events(sp) if e.task_id == "D-777"]
    chk("D9 audit exit !=0 -> ON_HOLD + FAIL",
        r9["verdict"] == FAIL and r9["reason"] == "audit_exit=1" and h9[-1].action == TRANS + "ON_HOLD")
    lg2 = os.path.join(base, "log2.md")
    open(lg2, "w", encoding="utf-8").write("| **D-116** | eski kayit |\n")
    a10, b10 = ensure_log("D-116", lg2), ensure_log("D-117", lg2)
    chk("D10 DECISION_LOG: varsa skip, yoksa tek satir ekle",
        a10 == "skipped" and b10 == "appended" and open(lg2, encoding="utf-8").read().count("D-117") == 1)
    _, cd = D("D-116", gate="1"); _, ca = D("D-116")
    chk("D11 git commit yalniz ALLOW'da",
        not [c for c in cd if len(c) > 1 and c[1] == "commit"]
        and len([c for c in ca if len(c) > 1 and c[1] == "commit"]) == 1)
    os.environ[stream.ENV] = os.path.join(base, "cli.jsonl")
    with redirect_stdout(io.StringIO()): c12u, c12d = main([]), main(["--decision", "D-999"])
    os.environ.pop(stream.ENV, None)
    chk("D12 CLI: kullanim exit 2 + bilinmeyen karar exit 1", c12u == 2 and c12d == 1)
    def raises(f):
        try: f(); return False
        except ValueError: return True
    chk("D13 verifier_script traversal reddedilir", raises(lambda: verifier_script("../../x")) and raises(lambda: verifier_script("D-1/../x")))
    repo = os.path.join(base, "repo"); os.makedirs(repo)
    g = lambda c: subprocess.run(c, cwd=repo, capture_output=True, text=True).stdout
    g(["git", "init", "-q"]); g(["git", "config", "user.email", "d@l"]); g(["git", "config", "user.name", "d"])
    for n in ("keep.txt", "noise.txt", "DECISION_LOG.md"): open(os.path.join(repo, n), "w").write(n + "\n")
    add = ["git", "add", "--"] + stage_paths("D-116", os.path.join(repo, "DECISION_LOG.md"), [os.path.join(repo, "keep.txt")], os.path.join(base, "noallow"))
    g(add); staged = sorted(g(["git", "diff", "--cached", "--name-only"]).split())
    chk("D14 git add yalniz izinli yollar (noise disarida)", add[:3] == ["git", "add", "--"] and "-A" not in add and staged == ["DECISION_LOG.md", "keep.txt"])
    # R15-R20 (D-186): viewer'in tukettigi TRANSITION olaylari + rol etiketleri
    _r, _ = D("D-700", ic=lambda *a: {"allowed": True, "reason": "ok"})
    hv = [e for e in stream.read_events(sp) if e.task_id == "D-700"]
    td = lambda pre: [e.role for e in hv if e.action == TRANS + "IN_PROGRESS" and str(e.detail).startswith(pre)]
    lt = lambda r: [e for e in hv if e.role == r][-1]
    chk("R15 dispatch_start -> SYSTEM", [e.role for e in hv if e.action == "dispatch_start"] == ["SYSTEM"])
    chk("R16 verifier -> VERIFIER TRANSITION:IN_PROGRESS", td("verifier") == ["VERIFIER"])
    chk("R17 commit_auth + git_* -> COMMITTER TRANSITION:IN_PROGRESS", td("commit_auth") == ["COMMITTER"] and td("git_") == ["COMMITTER", "COMMITTER"])
    chk("R18 audit_result -> VERIFIER TRANSITION:IN_PROGRESS", td("audit_result") == ["VERIFIER"])
    chk("R19 DONE -> COMMITTER", [e.role for e in hv if e.action == TRANS + "DONE"] == ["COMMITTER"])
    chk("R20 viewer: VERIFIER/COMMITTER son olayi TRANSITION + status OK",
        all(lt(r).action.startswith(TRANS) and lt(r).status == "OK" for r in ("VERIFIER", "COMMITTER")))
    _f, _ = D("D-701", gate="1"); hh = [e for e in stream.read_events(sp) if e.task_id == "D-701"]
    mx = os.path.join(base, "mix.jsonl"); open(mx, "w").write(open(sp, encoding="utf-8").read().replace('"role": "VERIFIER"', '"role": "SYSTEM"'))
    chk("R21 FAIL akisi ON_HOLD -> SYSTEM + karisik journal okunur", [e.role for e in hh if e.action == TRANS + "ON_HOLD"] == ["SYSTEM"] and len(stream.read_events(mx)) > 0)
    st = stream.states(sp)
    chk("R22 O-1: FAIL akisinda durum ON_HOLD (IN_PROGRESS'te kalmaz) + neden detail'de",
        st.get("D-701", {}).get("state") == "ON_HOLD" and str([e for e in hh if e.action == TRANS + "ON_HOLD"][-1].detail).startswith("RED"))
    os.environ[stream.ENV] = os.path.join(os.path.dirname(ROOT), "d186_outside.jsonl")
    rj = run_dispatch("D-702", {"run": _fake()[0], "log": lg, "qa": QA, "script": scr, "interlock": lambda *a: {"allowed": True, "reason": "ok"}})
    os.environ.pop(stream.ENV, None)
    chk("R23 O-2: journal BLOCKED -> verdict FAIL journal_write_failed, git yan etkisi YOK",
        rj["verdict"] == FAIL and "journal_write_failed" in str(rj["reason"]) and not [s for s in rj["steps"] if s.startswith("git_")])
    js = open(os.path.join(ROOT, "office3d", "office3d.js"), encoding="utf-8").read()
    an = open(os.path.join(ROOT, "office3d", "office3d_anim.js"), encoding="utf-8").read()
    chk("R24 O-3: viewer kurali gercek kaynakta (TRANS sabiti + OK sarti + STATES'te ON_HOLD/IN_PROGRESS)",
        'const TRANS = "TRANSITION:"' in js and 'ev.status === "OK"' in js and "const STATES = A.STATES" in js
        and '"ON_HOLD"' in an and '"IN_PROGRESS"' in an)
    # R25-R27 (D-188): dispatch DONE semantics
    rm_, calls = _fake(branch="master")
    # master-dal senaryosu: run_dispatch'i master'da kos (zaten master'dayiz) -> commit cagrilmamali
    r25 = run_dispatch("D-800", {"run": rm_, "stream": os.path.join(base, "r25.jsonl"), "log": lg, "qa": QA,
                                 "script": scr, "interlock": lambda *a: {"allowed": True, "reason": "ok"}})
    master_called = [c for c in calls if len(c) > 1 and c[1] in ("add", "commit")]
    sk = [e for e in stream.read_events(os.path.join(base, "r25.jsonl")) if e.detail.startswith("commit_skipped")]
    chk("R25 master dalinda git_add/git_commit CAGRILMAZ + commit_skipped olayi + DONE + PASS",
        r25["verdict"] == PASS and not master_called and sk and sk[0].role == "COMMITTER"
        and any(e.action == TRANS + "DONE" for e in stream.read_events(os.path.join(base, "r25.jsonl"))))
    # R26 feature dalinda davranis degismez (add/commit cagrilir, staged-bos DONE, PASS)
    rm2, calls2 = _fake(branch="feature/x")
    r26 = run_dispatch("D-801", {"run": rm2, "stream": os.path.join(base, "r26.jsonl"), "log": lg, "qa": QA,
                                 "script": scr, "interlock": lambda *a: {"allowed": True, "reason": "ok"}})
    feature_called = [c for c in calls2 if len(c) > 1 and c[1] in ("add", "commit")]
    sk2 = [e for e in stream.read_events(os.path.join(base, "r26.jsonl")) if e.detail.startswith("commit_skipped")]
    chk("R26 feature dalinda add/commit cagrilir + staged-bos DONE + PASS",
        r26["verdict"] == PASS and feature_called and not sk2
        and any(e.action == TRANS + "DONE" for e in stream.read_events(os.path.join(base, "r26.jsonl"))))
    # R27: staged-bos commit -> rc=1 + 'nothing to commit' ciktisi -> DONE
    fn = os.path.join(base, "frepo"); os.makedirs(fn, exist_ok=True)
    g2 = lambda c: subprocess.run(c, cwd=fn, capture_output=True, text=True)
    g2(["git", "init", "-q"]); g2(["git", "config", "user.email", "d@l"]); g2(["git", "config", "user.name", "d"])
    cp2 = g2(["git", "commit", "-m", "bos"])
    rc2, o2 = cp2.returncode, cp2.stdout + cp2.stderr
    chk("R27 staged-bos commit rc!=0 + 'nothing to commit' -> istisna yolunda (DONE'a gider)",
        rc2 != 0 and "nothing to commit" in o2)
    # R28 (D-189): detached HEAD -> fail-closed hold, add/commit CAGRILMAZ
    rm3, calls3 = _fake(branch="HEAD")
    r28 = run_dispatch("D-802", {"run": rm3, "stream": os.path.join(base, "r28.jsonl"), "log": lg, "qa": QA,
                                 "script": scr, "interlock": lambda *a: {"allowed": True, "reason": "ok"}})
    det_called = [c for c in calls3 if len(c) > 1 and c[1] in ("add", "commit")]
    chk("R28 detached HEAD -> FAIL branch_detached + add/commit CAGRILMAZ",
        r28["verdict"] == FAIL and "branch_detached" in str(r28["reason"]) and not det_called)
    # R29 (D-189): commit_skipped ev() yazilamazsa journal BLOCKED -> PASS YOK
    os.environ[stream.ENV] = os.path.join(os.path.dirname(ROOT), "d189_outside.jsonl")
    r29 = run_dispatch("D-803", {"run": _fake(branch="master")[0], "log": lg, "qa": QA, "script": scr, "interlock": lambda *a: {"allowed": True, "reason": "ok"}})
    os.environ.pop(stream.ENV, None)
    chk("R29 master'da journal BLOCKED -> FAIL journal_write_failed (commit_skipped ev fail-closed)",
        r29["verdict"] == FAIL and "journal_write_failed" in str(r29["reason"]))
    for name, passed in ok: print(("[OK]  " if passed else "[FAIL] ") + name)
    _rm(base)
    return 0 if all(p for _, p in ok) else 1

def main(argv):
    if "--self-test" in argv: return self_test()
    if argv[:1] == ["--status"]: _status(); return 0
    if argv[:1] == ["--decision"] and len(argv) > 1:
        r = run_dispatch(argv[1]); print(json.dumps(r, ensure_ascii=False))
        return 0 if r["verdict"] == PASS else 1
    if argv[:1] == ["--batch"] and len(argv) > 1:
        ids = [x.strip() for x in argv[1].split(",") if x.strip()]
        res = run_batch(ids); print(json.dumps(res, ensure_ascii=False))
        return 0 if len(res) == len(ids) and all(x["verdict"] == PASS for x in res) else 1
    print("kullanim: python tools/office_dispatch.py --self-test | --status | "
          "--decision <id> | --batch <id1,id2,...>")
    return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
# [CAPABILITY_GAP: builder_manual] BUILDER cagrilmaz (Kilo Code API yok); yalniz VERIFIER+COMMITTER
# [CAPABILITY_GAP: verifier_script_required] her karar icin office_verifier_dNNN.ps1 onceden kurulmali
# [CAPABILITY_GAP: no_rollback] git commit geri alma yok (D-119)
# [CAPABILITY_GAP: single_machine] tek makine; distributed dispatch yok
