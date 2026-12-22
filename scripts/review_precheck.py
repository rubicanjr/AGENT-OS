#!/usr/bin/env python3
"""D-167 A1 review on-kontrolu (stdlib-only, SALT OKUR, ag YOK). `git commit` SONRASI, `git push` ONCESI kosulur.

Kontrol mantigi burada YAZILMAZ: hukum, scripts/ci_gate.py'nin `--event local` kosusunun exit kodudur (CI `gate` job'u ile ayni kod).
Bu dosyanin ekledigi: girdi dogrulamasi (karar kimligi, dal, olculecek commit), kapi kodunun base ile esitligi ve FAIL
durumunda [TESHIS] satirlari (hukmu DEGISTIRMEZ). Dosya/commit/kayit degistirmez; subprocess yalniz `git` ve `python`.

  review_precheck.py D-NNN [--base origin/master] [--head HEAD] [--branch <dal>] [--root <repo koku>]
  review_precheck.py --self-test   (repo ICINDE gecici sahte git depolari; gercek dosyaya yazmaz)
Cikti: [OK]/[FAIL] satirlari, son satir PRECHECK PASS|FAIL. Exit 0=PASS, 1=FAIL, 2=girdi/ortam hatasi (PASS DEGIL).
Sinir: ag yok -> base, yereldeki origin/master kopyasidir (once `git fetch`); CI run sonucu yerelde olculmez.
"""
import hashlib, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GATE, GATE_REL = os.path.join(HERE, "ci_gate.py"), "scripts/ci_gate.py"
QA, BRIEFS = "superagent/04_docs_memory_context/qa_reports/", "superagent/03_briefs/"
DID_RE, HEX40 = re.compile(r"^D-([0-9]{3})$"), re.compile(r"^[0-9a-f]{40}$")
TRUST = "origin/master"  # ci_gate.TRUST ve verify.yml ile ayni: kapi kodu once buradan okunur
USAGE = "kullanim: review_precheck.py D-NNN [--base origin/master] [--head HEAD] [--branch <dal>] [--root <repo koku>]"


def say(s):
    print(str(s).encode("ascii", "backslashreplace").decode("ascii"), flush=True)  # ASCII-safe (PS 5.1 konsolu)


def git(root, *a):
    try:
        p = subprocess.run(["git", "-C", root, "-c", "core.quotepath=off"] + list(a), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError:
        return 127, b""
    return p.returncode, p.stdout


def show(root, ref, path):
    rc, out = git(root, "show", "%s:%s" % (ref, path))
    return out if rc == 0 else None


def diagnose(root, base, head, num, rv, emit):
    """FAIL nedenini okunur kilar; hukme KATILMAZ."""
    sha = rv.get("reviewed_sha")
    if not isinstance(sha, str):
        emit("[TESHIS] reviewed_sha metin degil: %r" % (sha,))
    else:
        hex40 = bool(HEX40.match(sha))
        known = hex40 and git(root, "cat-file", "-e", sha + "^{commit}")[0] == 0
        anc = known and git(root, "merge-base", "--is-ancestor", sha, head)[0] == 0
        emit("[TESHIS] reviewed_sha=%s uzunluk=%d hex40=%s repoda=%s head_atasi=%s" % (sha, len(sha), hex40, known, anc))
        if not anc:
            rc, out = git(root, "rev-list", "--max-count=2000", base + ".." + head)
            near = [c for c in out.decode("ascii", "replace").split()
                    if (len(sha) >= 7 and c[:7] == sha[:7]) or (len(sha) == 40 and sum(a != b for a, b in zip(c, sha)) <= 2)]
            for c in near[:3]: emit("[TESHIS] yakin commit (bu PR'da): %s" % c)
            if not near: emit("[TESHIS] PR commit'leri arasinda yakin SHA yok; `git rev-parse <commit>` ciktisini BIREBIR kopyalayin")
    rep = show(root, head, BRIEFS + "D-%s_INDEPENDENT_REVIEW.md" % num)
    want = hashlib.sha256(rep).hexdigest() if rep is not None else "RAPOR_YOK"
    if rv.get("report_sha256") != want:
        emit("[TESHIS] report_sha256 kayit=%r olculen=%s (%sD-%s_INDEPENDENT_REVIEW.md)" % (rv.get("report_sha256"), want, BRIEFS, num))


def precheck(argv, emit=say, gate_py=GATE):
    def bad(msg):
        emit("[GIRDI] " + msg); emit("PRECHECK FAIL"); return 2
    opts, pos, i = {"--base": "origin/master", "--head": "HEAD", "--branch": "", "--root": ROOT}, [], 0
    while i < len(argv):
        if argv[i] in opts and i + 1 < len(argv): opts[argv[i]] = argv[i + 1]; i += 2
        elif argv[i].startswith("-"): return bad("taninmayan ya da degersiz secenek: %s; %s" % (argv[i], USAGE))
        else: pos.append(argv[i]); i += 1
    m = DID_RE.match(pos[0]) if len(pos) == 1 else None
    if not m: return bad(USAGE)
    num, root = m.group(1), os.path.abspath(opts["--root"])
    rc, top = git(root, "rev-parse", "--show-toplevel")
    try: is_top = rc == 0 and os.path.samefile(top.decode("utf-8", "replace").strip(), root)
    except OSError: is_top = False
    if not is_top: return bad("git kosulamadi ya da --root bir git deposunun koku degil: %s" % root)

    def res(ref):
        if not ref or ref.startswith("-"): return None
        rc, out = git(root, "rev-parse", "--verify", "--quiet", ref + "^{commit}")
        return out.decode().strip() if rc == 0 else None
    base, head = res(opts["--base"]), res(opts["--head"])
    if not (base and head): return bad("base/head cozulemedi (%s, %s); ag YOK: once `git fetch` kosun" % (opts["--base"], opts["--head"]))
    branch = opts["--branch"]
    if not branch:
        rc, out = git(root, "rev-parse", "--abbrev-ref", "HEAD"); branch = out.decode("utf-8", "replace").strip() if rc == 0 else ""
    if not re.match(r"^d-%s-[a-z0-9-]+$" % num, branch):
        return bad("dal '%s' D-%s kararinin dali degil (beklenen d-%s-<ad>; yanlis dalda PASS anlamsizdir)" % (branch, num, num))
    rc, out = git(root, "rev-list", "--count", base + ".." + head)
    if rc != 0 or not out.strip().isdigit() or int(out) == 0:
        return bad("olculecek commit yok: %s..%s bos (head, base'in atasi)" % (opts["--base"], opts["--head"]))
    rvp = QA + "D-%s-review.json" % num
    rv_raw, rv = show(root, head, rvp), None
    if rv_raw is not None:
        try: rv = json.loads(rv_raw.decode("utf-8-sig"))
        except ValueError: rv = None
        if not isinstance(rv, dict): return bad("review kaydi JSON nesnesi degil (bozuk JSON): %s" % rvp)
    rc, out = git(root, "status", "--porcelain", "--untracked-files=all")
    if rc != 0: return bad("git status kosulamadi")
    dirty = [l[3:] for l in out.decode("utf-8", "replace").splitlines() if len(l) > 3]
    try:
        with open(gate_py, "rb") as f: mine = f.read()
    except OSError:
        return bad("kapi kodu okunamadi: %s" % gate_py)

    fail = [0]

    def chk(name, ok):
        emit(("[OK]   " if ok else "[FAIL] ") + name)
        if not ok: fail[0] = 1
    emit("[BILGI] karar=D-%s dal=%s base=%s head=%s" % (num, branch, base, head))
    if dirty: emit("[BILGI] commit'lenmemis %d yol OLCULMEDI (kapi yalniz commit'i olcer): %s" % (len(dirty), ", ".join(dirty[:5])))
    if rv is None: emit("[BILGI] review kaydi head'de yok: %s (gerekip gerekmedigine kapi karar verir)" % rvp)
    src = TRUST if res(TRUST) and show(root, TRUST, GATE_REL) is not None else opts["--base"]  # CI ile ayni sira: verify.yml gate adimi
    theirs = show(root, src, GATE_REL)
    chk("kapi kodu %s surumuyle ayni (%s; CI kapiyi once origin/master'dan, yoksa base'den kosar; farkliysa yerel hukum gecersiz)" % (src, GATE_REL),
        theirs is not None and mine.replace(b"\r\n", b"\n") == theirs.replace(b"\r\n", b"\n"))
    try:
        p = subprocess.run([sys.executable, gate_py, "--root", root, "--event", "local", "--base", opts["--base"], "--head", opts["--head"],
                            "--branch", branch], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
    except (OSError, subprocess.SubprocessError):
        return bad("kapi kosulamadi: %s" % gate_py)
    lines = p.stdout.decode("utf-8", "replace").splitlines()
    for l in lines: emit(l)
    last = lines[-1].strip() if lines else ""
    nfail = sum(1 for l in lines if l.startswith("[FAIL]"))
    gate_ok = p.returncode == 0 and last == "CI_GATE PASS" and nfail == 0
    if not gate_ok and not (p.returncode == 1 and last == "CI_GATE FAIL"):
        return bad("kapi beklenmeyen sekilde bitti (exit=%d, son satir=%r): hukum YOK" % (p.returncode, last))
    chk("karar kapisi (ci_gate --event local; exit=%d, FAIL satiri=%d; CI run sonucu yerelde OLCULMEZ)" % (p.returncode, nfail), gate_ok)
    if fail[0] and rv is not None: diagnose(root, base, head, num, rv, emit)
    emit("PRECHECK FAIL" if fail[0] else "PRECHECK PASS")
    return 1 if fail[0] else 0


def self_test():
    sys.path.insert(0, HERE)
    import ci_gate as G  # yalniz test iskelesi (_Repo, _rmtree) icin; kontrol mantigi import EDILMEZ
    tmp, res, k = tempfile.mkdtemp(prefix="_precheck_tmp_", dir=ROOT), [], [0]

    def t(name, ok):
        res.append(bool(ok)); say(("[OK]   " if ok else "[FAIL] ") + name)

    def has(o, a, b): return any(l.startswith(a) and b in l for l in o)
    with open(GATE, "rb") as f: gate_src = f.read()
    rvp, rep = QA + "D-200-review.json", BRIEFS + "D-200_INDEPENDENT_REVIEW.md"
    uf = [BRIEFS + "D-200_allowlist.json", "scripts/office_verifier_d200.ps1", "tools/office_control.py", rvp, rep]

    def mk(sha=None, rep_body=None, log=True, raw=None, gate=None):
        """Sahte repo: master (kapi kodu dahil) + yan dal + d-200-on dali (korunan yol degisikligi + review kaydi + rapor)."""
        k[0] += 1; q = G._Repo(tmp, "r%d" % k[0]); q.commit({GATE_REL: gate or gate_src})
        q.g("checkout", "-q", "-b", "yan", "master"); yan = q.commit({"docs/yan.md": "# y\n"})
        q.branch("d-200-on"); f = q.decision("200", uf); f["tools/office_control.py"] = "c = 2\n"
        if not log: del f[G.LOG]
        x = q.commit(f)
        body = ("# review\nincelenen: %s\nbuilder_model: devin/test-builder-v1 reviewer_model: claude-test-v1\n"
                "kanit komutlari:\npytest -x\ngit diff --stat\npython x.py --self-test\n"
                "YUKSEK: 0 ORTA: 0 DUSUK: 0\n" % x).encode()
        rec = {"decision_id": "D-200", "reviewed_sha": sha(x, yan) if sha else x, "yuksek": 0, "orta": 0, "dusuk": 0, "reviewer": "claude",
               "builder": "devin", "session_url": "https://claude.ai/code/session_01AbCdEf", "report_sha256": hashlib.sha256(body).hexdigest(),
               "builder_model": "devin/test-builder-v1", "reviewer_model": "claude-test-v1",
               "kanit": [{"komut": "pytest -x", "exit": 0}, {"komut": "git diff --stat", "exit": 0}, {"komut": "python x.py --self-test", "exit": 1}]}
        q.commit({rep: rep_body(body) if rep_body else body, rvp: raw if raw is not None else json.dumps(rec)})
        return q, x

    def run(q, *extra, did="D-200", gate_py=GATE):
        o = []; rc = precheck([did, "--base", "master", "--root", q.root] + list(extra), o.append, gate_py); return rc, o
    try:
        q, x = mk(); snap = lambda: (q.g("status", "--porcelain"), q.g("for-each-ref"), q.g("stash", "list")); once = snap()
        rc, o = run(q)
        t("P01 dogru kayit -> PRECHECK PASS, exit 0", rc == 0 and o[-1] == "PRECHECK PASS" and not has(o, "[FAIL]", ""))
        t("P02 salt-okur: kosudan sonra calisma agaci, ref'ler ve stash ayni", snap() == once and once[0] == "")
        rc2, o2 = run(q, "--head", "master", "--branch", "d-200-on")
        t("P03 olculecek commit yok (head = base) -> exit 2, PASS DEGIL", rc2 == 2 and o2[-1] == "PRECHECK FAIL")
        t("P04 karar kimligi dalla uyusmuyor (D-201, dal d-200-on) -> exit 2", run(q, did="D-201")[0] == 2)
        t("P05 kapi kodu okunamiyor -> exit 2", run(q, gate_py=os.path.join(tmp, "yok.py"))[0] == 2)
        fake = os.path.join(tmp, "sahte_kapi.py")
        with open(fake, "w") as f: f.write("import sys\nprint('CI_GATE PASS')\nsys.exit(1)\n")
        rc, o = run(q, gate_py=fake)
        t("P06 kapi ciktisi ile exit kodu celisiyor -> exit 2, PASS DEGIL", rc == 2 and o[-1] == "PRECHECK FAIL")
        with open(fake, "w") as f: f.write("print('bir sey')\n")
        t("P07 kapi sentinel basmadan exit 0 -> exit 2, PASS DEGIL", run(q, gate_py=fake)[0] == 2)
        q, x = mk(sha=lambda x, y: x[:6] + ("0" if x[6] != "0" else "8") + x[7:]); rc, o = run(q)
        t("P08 reviewed_sha 1 karakter farkli (O1: 5865bc8/5865bc0 deseni) -> FAIL, exit 1; TESHIS dogru SHA'yi gosterir",
          rc == 1 and o[-1] == "PRECHECK FAIL" and has(o, "[FAIL]", "reviewed_sha 40 hane") and has(o, "[TESHIS] yakin commit", x))
        q, x = mk(sha=lambda x, y: y); rc, o = run(q)
        t("P09 reviewed_sha repoda ama head'in atasi degil -> FAIL, exit 1", rc == 1 and has(o, "[FAIL]", "reviewed_sha 40 hane") and has(o, "[TESHIS]", "head_atasi=False"))
        q, x = mk(sha=lambda x, y: x[:39]); rc, o = run(q)
        t("P10 reviewed_sha 39 hane -> FAIL, exit 1", rc == 1 and has(o, "[FAIL]", "reviewed_sha 40 hane") and has(o, "[TESHIS]", "hex40=False"))
        q, x = mk(rep_body=lambda b: b + b"\n"); rc, o = run(q)
        t("P11 rapor 1 bayt farkli (report_sha256 uyusmuyor) -> FAIL, exit 1; TESHIS olculen ozeti basar",
          rc == 1 and has(o, "[FAIL]", "report_sha256") and has(o, "[TESHIS] report_sha256", "olculen="))
        q, x = mk(log=False); rc, o = run(q)
        t("P12 DECISION_LOG'da karar satiri yok (O2) -> FAIL, exit 1", rc == 1 and has(o, "[FAIL]", "KAPANMAMIS"))
        q, x = mk(raw="{bozuk"); rc, o = run(q)
        t("P13 review kaydi bozuk JSON -> exit 2, PASS DEGIL", rc == 2 and o[-1] == "PRECHECK FAIL")
        q, x = mk(gate=gate_src + b"# base'de farkli\n"); rc, o = run(q)
        t("P14 kapi kodu base'dekinden farkli -> FAIL, exit 1", rc == 1 and has(o, "[FAIL]", "kapi kodu master surumuyle ayni"))
        q, x = mk(); q.g("checkout", "-q", "-b", "hedef", "master"); q.commit({GATE_REL: gate_src + b"# hedef dalda farkli\n"}); q.g("checkout", "-q", "d-200-on")
        q.g("update-ref", "refs/remotes/origin/master", "master"); o = []; precheck(["D-200", "--base", "hedef", "--root", q.root], o.append)
        t("P19 origin/master varsa kapi kodu ONDAN dogrulanir (base farkli olsa da; CI sirasi) -> kapi kodu [OK]", has(o, "[OK]", "kapi kodu origin/master surumuyle ayni"))
        q, x = mk(); q.g("checkout", "-q", "yan"); q.commit({GATE_REL: gate_src + b"# master ilerledi\n"}); q.g("checkout", "-q", "d-200-on")
        q.g("update-ref", "refs/remotes/origin/master", "yan"); rc, o = run(q)
        t("P20 origin/master'daki kapi kodu yereldekinden farkli (base ayni olsa da) -> FAIL", rc == 1 and has(o, "[FAIL]", "kapi kodu origin/master surumuyle ayni"))
        o = []; t("P15 argumansiz / gecersiz kimlik / taninmayan secenek -> exit 2",
                  precheck([], o.append) == 2 and precheck(["D-20"], o.append) == 2 and precheck(["D-200", "--yok"], o.append) == 2
                  and precheck(["D-200", "D-201"], o.append) == 2 and all(l != "PRECHECK PASS" for l in o))
        bos = os.path.join(tmp, "bos"); os.makedirs(bos); o = []
        t("P16 --root git deposu koku degil -> exit 2", precheck(["D-200", "--root", bos], o.append) == 2)
        t("P17 cozulemeyen / secenek gibi baslayan ref -> exit 2", run(q, "--head", "yok-ref")[0] == 2 and run(q, "--head", "--output=x")[0] == 2)
    except Exception as e:  # self-test asla sessiz gecmez
        t("self-test istisnasi: %r" % (e,), False)
    finally:
        G._rmtree(tmp)
    t("P18 gecici dizin silindi", not os.path.exists(tmp))
    ok = all(res)
    say("SELFTEST %s (%d/%d)" % ("PASS" if ok else "FAIL", sum(res), len(res)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(self_test() if sys.argv[1:] == ["--self-test"] else precheck(sys.argv[1:]))
