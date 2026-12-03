#!/usr/bin/env python3
# review_prep.py - D-201 REVIEW_PREP: insan reviewer icin review hazirlama/dogrulama YARDIMCISI.
# Konum: bagimsiz reviewer/security authority DEGIL — mekanik hazirlik + dogrulama asistani.
# Kimlik dogrulamasi YAPAMAZ: kaydin gecerliligi, finalize'i insan revieweriin KENDISI nin
# calistirmasina ve commit'i insanin atmasina baglidir — arac bunu olcemez, beyan eder.
# Hukum yazmaz: INSAN_HUKUM_TODO dururken finalize FAIL. Commit/push YAPMAZ.
# stdlib-only; ag yok; LLM yok; token/gizli okumaz.
import hashlib, json, os, re, shlex, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BRIEFS, QAREP = "superagent/03_briefs/", "superagent/04_docs_memory_context/qa_reports/"
REGISTRY = "superagent/00_charter/REVIEWER_REGISTRY.json"
TODO_MARK = "INSAN_HUKUM_TODO"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
ACTOR_RE = re.compile(r"^[a-z0-9_-]+$")
BRANCH_RE = re.compile(r"^d-(\d{3})-[a-z0-9-]+$")
DIFFCHECK = "git diff --check origin/master...HEAD"
KANIT_RE = re.compile(r"^(git diff --check origin/master\.\.\.HEAD|python tools/[a-z0-9_]+\.py --self-test)$")
BOM = b"\xef\xbb\xbf"


def git(root, *args):
    p = subprocess.run(["git", "-C", root] + list(args), capture_output=True)
    return p.returncode, p.stdout.decode("utf-8", "replace").strip()


def load_json(path):
    try:
        with open(path, encoding="utf-8") as f: return json.load(f)
    except (OSError, ValueError): return None


def lf_bytes(path):
    with open(path, "rb") as f: return f.read().replace(b"\r\n", b"\n")


def blob_sha256(path):
    # git blob semantigi: .gitattributes eol=lf -> blob = LF baytlari; CI kapi aynisini hash'ler.
    return hashlib.sha256(lf_bytes(path)).hexdigest()


def atomic_write(path, data):
    # ayni dizinde temp + os.replace: yari-m yazim gozlemlenemez (tek dosya icin atomik).
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".rp_tmp_")
    try:
        with os.fdopen(fd, "wb") as f: f.write(data)
        os.replace(tmp, path)
    except OSError:
        try: os.unlink(tmp)
        except OSError: pass
        raise


class Lock:
    # paralel finalize/prepare ayni repoda yarismasin: O_EXCL kilit; alinamazsa fail-closed.
    def __init__(self, root):
        self.path = os.path.join(tempfile.gettempdir(), "review_prep_%s.lock" % hashlib.sha256(root.encode()).hexdigest()[:16])
    def __enter__(self):
        try:
            self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except OSError:
            print("FAIL: baska bir review_prep sureci calisiyor ya da onceki kilit yarim kaldi: " + self.path)
            print("  surec calismiyorsa kilidi elle sil ve tekrarla."); return False
        os.write(self.fd, str(os.getpid()).encode()); os.close(self.fd); return True
    def __exit__(self, *a):
        try: os.unlink(self.path)
        except OSError: pass


def registry(root):
    d = load_json(os.path.join(root, REGISTRY))
    if not isinstance(d, dict) or d.get("version") != 1 or not isinstance(d.get("reviewers"), list): return None
    return {r["kimlik"]: r for r in d["reviewers"] if isinstance(r, dict) and isinstance(r.get("kimlik"), str)}


def url_ok(tipi, url):
    if tipi == "bos_ya_da_https": return url == "" or (isinstance(url, str) and url.startswith("https://"))
    if tipi == "claude_session": return isinstance(url, str) and url.startswith("https://claude")
    if tipi == "devin_session": return isinstance(url, str) and url.startswith("https://")
    return False


def derive_kanit(root):
    # degisen tools/*.py -> self-test komutlari + her zaman diff --check. sirali, tekil.
    rc, out = git(root, "diff", "--name-only", "origin/master...HEAD")
    cmds = [DIFFCHECK]
    if rc == 0:
        for p in sorted(out.splitlines()):
            if re.fullmatch(r"tools/[a-z0-9_]+\.py", p):
                c = "python tools/%s --self-test" % os.path.basename(p)
                if c not in cmds: cmds.append(c)
    return cmds


def kanit_allowed(cmd):
    # yalniz bilinen guvenli sema kosabilir: diff --check sabiti ya da tools/*.py --self-test.
    return bool(KANIT_RE.match(cmd))


def run_kanit(cmds, root):
    # komutlar GERCEKTEN kosulur; exit kodu oldugu gibi kaydedilir. sema-disi komut exit=-2.
    out = []
    for c in cmds:
        if not kanit_allowed(c): out.append({"komut": c, "exit": -2}); continue
        try:
            p = subprocess.run(shlex.split(c, posix=False), cwd=root, capture_output=True, timeout=300)
            out.append({"komut": c, "exit": p.returncode})
        except (OSError, subprocess.TimeoutExpired): out.append({"komut": c, "exit": -1})
    return out


def validate_docs(md_text, rv, reg, decision):
    # saf dogrulama cekirdegi: git gerektirmez; kapi (ci_gate D-175) kurallarinin istemci aynasi.
    ok = []
    def chk(name, cond): ok.append((name, bool(cond)))
    chk("review md icerik olarak var", isinstance(md_text, str) and len(md_text) > 40)
    chk("insan hukmu yazilmis (TODO isareti yok)", isinstance(md_text, str) and TODO_MARK not in (md_text or ""))
    chk("json nesnesi", isinstance(rv, dict))
    if not isinstance(rv, dict): return ok
    chk("decision_id = %s" % decision, rv.get("decision_id") == decision)
    y = rv.get("yuksek")
    chk("yuksek int ve 0 (bool degil)", isinstance(y, int) and not isinstance(y, bool) and y == 0)
    who, bld = rv.get("reviewer"), rv.get("builder")
    ent = reg.get(who) if isinstance(who, str) and reg else None
    chk("reviewer defterde kayitli", ent is not None)
    chk("builder gecerli kimlik [a-z0-9_-]", isinstance(bld, str) and bool(ACTOR_RE.fullmatch(bld)))
    chk("reviewer != builder ve alt-kimlik degil", ent is not None and isinstance(bld, str)
        and bld != who and not bld.startswith((who or "") + "-"))
    chk("session_url url_tipi ile uyumlu", ent is not None and url_ok(ent.get("url_tipi"), rv.get("session_url") or ""))
    sha = rv.get("reviewed_sha")
    chk("reviewed_sha 40-hex", isinstance(sha, str) and bool(SHA_RE.match(sha)))
    chk("md reviewed_sha'yi metin iceriyor", isinstance(sha, str) and isinstance(md_text, str) and sha in md_text)
    bm, rm = rv.get("builder_model"), rv.get("reviewer_model")
    m_ok = lambda v: isinstance(v, str) and 0 < len(v) <= 120
    chk("builder_model/reviewer_model gecerli", m_ok(bm) and m_ok(rm))
    chk("modeller md'de metin olarak geciyor", isinstance(md_text, str) and m_ok(bm) and m_ok(rm)
        and bm in md_text and rm in md_text)
    kn = rv.get("kanit")
    k_ok = isinstance(kn, list) and len(kn) >= 3 and all(
        isinstance(e, dict) and isinstance(e.get("komut"), str) and 0 < len(e.get("komut")) <= 300
        and isinstance(e.get("exit"), int) and not isinstance(e.get("exit"), bool) for e in kn)
    chk("kanit >=3, komut<=300, exit int", k_ok)
    chk("her kanit komutu md'de geciyor", k_ok and isinstance(md_text, str)
        and all(e["komut"] in md_text for e in kn))
    chk("kanit exit'leri 0 (aksi halde YUKSEK=0 iddiasi tutarsiz)", k_ok and all(e["exit"] == 0 for e in kn))
    return ok


def validate_git(root, rv, decision):
    ok = []
    def chk(name, cond): ok.append((name, bool(cond)))
    rc, branch = git(root, "rev-parse", "--abbrev-ref", "HEAD")
    m = BRANCH_RE.match(branch or "")
    chk("dal d-NNN-ad biciminde ve kararla uyumlu (%s)" % branch, bool(m) and "D-" + m.group(1) == decision)
    sha = rv.get("reviewed_sha") if isinstance(rv, dict) else None
    if isinstance(sha, str) and SHA_RE.match(sha):
        rc2, head = git(root, "rev-parse", "HEAD")
        rc3, _ = git(root, "merge-base", "--is-ancestor", sha, "HEAD")
        chk("reviewed_sha HEAD'in atasi (bayatlik yok)", rc3 == 0)
        chk("reviewed_sha == HEAD (review sonrasi kod degismemis)", rc2 == 0 and head == sha)
    else: chk("reviewed_sha git dogrulamasi (sha gecersiz)", False)
    rc4, _ = git(root, "merge-base", "--is-ancestor", "origin/master", "HEAD")
    chk("dal guncel: origin/master HEAD'in atasi (kapi da bunu olcer, erken uyar)", rc4 == 0)
    return ok


def staged_differs(root, rel):
    # dosya staged ise ve staged icerik worktree'den farkliysa True: commit farkli icerigi goturur.
    rc, out = git(root, "ls-files", "--stage", "--", rel)
    if rc != 0 or not out.strip(): return False
    p = subprocess.run(["git", "-C", root, "cat-file", "blob", ":" + rel], capture_output=True)
    if p.returncode != 0: return None  # staged ama okunamadi -> belirsiz
    blob = p.stdout.replace(b"\r\n", b"\n")  # strip YOK: son newline anlamli
    try: work = lf_bytes(os.path.join(root, rel))
    except OSError: return None
    return blob != work


def scaffold(decision, sha, cmds):
    lst = "\n".join("- `%s`" % c for c in cmds)
    return ("# %s BAGIMSIZ REVIEW\n\nReviewer: human - Builder: devin-local\n"
            "builder_model: devin-local (UNVERIFIED)\nreviewer_model: human\n"
            "reviewed_sha: %s\nTarih: (tarihi yaz)\n\n## Ne inceledim\n\n%s\n"
            "(Bu bolumu kendi gozlemlerinle doldur: neye baktin, ne gordun.)\n\n"
            "## Kanit komutlari (review json ile birebir)\n\n%s\n\n"
            "## Bulgular\n\n%s\nYUKSEK: ?, ORTA: ?, DUSUK: ? — kararini yaz.\n\n"
            "## Hukum\n\n(merge edilebilir mi? kendi cumlenle.)\n" % (decision, sha, TODO_MARK, lst, TODO_MARK))


def cmd_prepare(decision, force=False):
    root = ROOT
    with Lock(root) as lk:
        if lk is False: return 1
        rc, branch = git(root, "rev-parse", "--abbrev-ref", "HEAD")
        m = BRANCH_RE.match(branch or "")
        if not m or "D-" + m.group(1) != decision:
            print("FAIL: dal '%s' karar %s ile uyumsuz — once dogru dala gec" % (branch, decision)); return 1
        rc, sha = git(root, "rev-parse", "HEAD")
        if rc != 0 or not SHA_RE.match(sha): print("FAIL: HEAD sha cozulemedi"); return 1
        md_path = os.path.join(root, BRIEFS + "%s_INDEPENDENT_REVIEW.md" % decision)
        if os.path.exists(md_path) and not force:
            print("FAIL: review md zaten var (insan editlemis olabilir) — uzerine yazmam; --force ya da once incele"); return 1
        cmds = derive_kanit(root)
        kanit = run_kanit(cmds, root)
        txt = scaffold(decision, sha, cmds)
        os.makedirs(os.path.dirname(md_path), exist_ok=True)
        atomic_write(md_path, txt.replace("\r\n", "\n").encode("utf-8"))
        print("hazirlandi: %s" % md_path)
        print("kanit exit'leri: " + ", ".join("%s=%s" % (k["komut"][:40], k["exit"]) for k in kanit))
        print("SIMDI INSAN: dosyayi ac, TODO bolumlerini kendi incelemenle doldur, kaydet. Sonra: --finalize")
        return 0


def cmd_finalize(decision, reviewer="human"):
    root = ROOT
    with Lock(root) as lk:
        if lk is False: return 1
        md_path = os.path.join(root, BRIEFS + "%s_INDEPENDENT_REVIEW.md" % decision)
        js_path = os.path.join(root, QAREP + "%s-review.json" % decision)
        rel_md = BRIEFS + "%s_INDEPENDENT_REVIEW.md" % decision
        if not os.path.exists(md_path): print("FAIL: review md yok — once --prepare + insan hukmu"); return 1
        raw = open(md_path, "rb").read()
        if raw.startswith(BOM):
            print("FAIL: dosya BOM'lu — repo standardi BOM'suz UTF-8; BOM'suz kaydet (notepad'de UTF-8 sec)"); return 1
        md_text = raw.replace(b"\r\n", b"\n").decode("utf-8", "replace")
        if b"\r\n" in raw: print("UYARI: CRLF var — git blob LF normalize eder; hash LF baytlari uzerinden")
        sd = staged_differs(root, rel_md)
        if sd is True:
            print("FAIL: md staged kopyasi calisma dizininden FARKLI — commit'e eski icerik gider; once git add ya da duzelt"); return 1
        rc, sha = git(root, "rev-parse", "HEAD")
        rv = {"decision_id": decision, "reviewed_sha": sha, "yuksek": 0, "orta": 0, "dusuk": 0,
              "reviewer": reviewer, "builder": "devin-local", "session_url": "",
              "report_sha256": blob_sha256(md_path), "builder_model": "devin-local (UNVERIFIED)",
              "reviewer_model": "human" if reviewer == "human" else reviewer, "kanit": run_kanit(derive_kanit(root), root)}
        reg = registry(root)
        fails = [n for n, c in validate_docs(md_text, rv, reg, decision) + validate_git(root, rv, decision) if not c]
        if fails:
            print("FAIL — finalize durdu (fail-closed). Gecmeyen kontroller:")
            for n in fails: print("  - " + n)
            print("review json YAZILMADI. Duzeltip tekrar --finalize kos."); return 1
        new = json.dumps(rv, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        if os.path.exists(js_path):
            old = load_json(js_path)
            if old is None:
                print("FAIL: mevcut review json BOZUK (yarim yazim?) — uzerine yazmam; incele, gerekirse --force-yerine-dosyayi-elle-tasi"); return 1
            if json.dumps(old, sort_keys=True, ensure_ascii=False) == json.dumps(rv, sort_keys=True, ensure_ascii=False):
                print("idempotent: json zaten ayni icerikte — yazma atlandi"); return 0
            print("FAIL: mevcut review json farkli icerikte — yetkisiz uzerine yazma YOK;")
            print("  bilincli degisiklikse dosyayi once elle incele/tasi. (delta review tasarimi gerektirir)"); return 1
        os.makedirs(os.path.dirname(js_path), exist_ok=True)
        atomic_write(js_path, new)
        print("yazildi: %s" % js_path)
        print("ONEMLI: bu kayit ancak finalize'i INSAN reviewer kendisi calistirdiysa gecerlidir — arac kimligi olcemez.")
        print("kalan insan isi: git add + commit + push (arac commit YAPMAZ); CI gate'i olcer.")
        return 0


def self_test():
    ok = []
    def chk(name, cond): ok.append((name, bool(cond)))
    reg = {"human": {"kimlik": "human", "url_tipi": "bos_ya_da_https", "kritik": True},
           "devin-separate-session": {"kimlik": "devin-separate-session", "url_tipi": "devin_session", "kritik": False}}
    sha = "a" * 40
    cmds = [DIFFCHECK, "python tools/x.py --self-test", "python tools/y.py --self-test"]
    md_good = ("human\nbuilder_model: devin-local (UNVERIFIED)\nreviewer_model: human\nreviewed_sha: " + sha + "\n"
               + "\n".join("`%s`" % c for c in cmds) + "\nhukum: merge edilebilir, kendi gozumle inceledim." + "x" * 50)
    rv_good = {"decision_id": "D-201", "reviewed_sha": sha, "yuksek": 0, "reviewer": "human",
               "builder": "devin-local", "session_url": "", "builder_model": "devin-local (UNVERIFIED)",
               "reviewer_model": "human", "kanit": [{"komut": c, "exit": 0} for c in cmds]}
    def fails(res): return {n for n, c in res if not c}
    chk("T1 pozitif: gecerli md+json tum saf kontrollerden gecer", fails(validate_docs(md_good, rv_good, reg, "D-201")) == set())
    chk("T2 negatif: TODO isareti duruyorsa FAIL",
        "insan hukmu yazilmis (TODO isareti yok)" in fails(validate_docs(md_good + TODO_MARK, rv_good, reg, "D-201")))
    bad = dict(rv_good); bad["decision_id"] = "D-999"
    chk("T3 negatif: yanlis decision_id FAIL", any("decision_id" in n for n in fails(validate_docs(md_good, bad, reg, "D-201"))))
    bad = dict(rv_good); bad["yuksek"] = 0.0
    chk("T4 negatif: yuksek float FAIL", any("yuksek" in n for n in fails(validate_docs(md_good, bad, reg, "D-201"))))
    bad = dict(rv_good); bad["reviewer"] = "sahte-ajan"
    chk("T5 negatif: defterde olmayan reviewer FAIL", any("defterde" in n for n in fails(validate_docs(md_good, bad, reg, "D-201"))))
    bad = dict(rv_good); bad["builder"] = "human-sub"
    chk("T6 negatif: builder reviewer alt-kimligi FAIL", any("alt-kimlik" in n for n in fails(validate_docs(md_good, bad, reg, "D-201"))))
    bad = dict(rv_good); del bad["builder_model"]
    chk("T7 negatif: eksik alan (builder_model) FAIL", len(fails(validate_docs(md_good, bad, reg, "D-201"))) >= 1)
    chk("T8 negatif: md sha icermiyorsa FAIL",
        any("metin iceriyor" in n for n in fails(validate_docs(md_good.replace(sha, ""), rv_good, reg, "D-201"))))
    bad = dict(rv_good); bad["kanit"] = rv_good["kanit"][:2]
    chk("T9 negatif: kanit <3 FAIL", any("kanit" in n for n in fails(validate_docs(md_good, bad, reg, "D-201"))))
    bad = dict(rv_good); bad["kanit"] = [dict(e) for e in rv_good["kanit"]]; bad["kanit"][0]["exit"] = 1
    chk("T10 negatif: kanit exit!=0 FAIL (test kirmiziysa review tutarsiz)",
        any("tutarsiz" in n for n in fails(validate_docs(md_good, bad, reg, "D-201"))))
    chk("T11 negatif: kanit komutu md'de yoksa FAIL",
        any("md'de geciyor" in n for n in fails(validate_docs(md_good.replace("`python tools/x.py --self-test`", ""), rv_good, reg, "D-201"))))
    base = tempfile.mkdtemp(dir=ROOT)
    try:
        p1, p2 = os.path.join(base, "a.md"), os.path.join(base, "b.md")
        open(p1, "wb").write(b"satir1\nsatir2\n")
        open(p2, "wb").write(b"satir1\r\nsatir2\r\n")
        chk("T12 CRLF/LF ayni icerik ayni blob hash (git semantigi)", blob_sha256(p1) == blob_sha256(p2))
        chk("T13 hash farkli icerikte farkli", blob_sha256(p1) != hashlib.sha256(b"farkli").hexdigest())
        g = lambda *a: subprocess.run(["git", "-C", base] + list(a), capture_output=True).returncode
        chk("T14 gecici repo kurulur", g("init", "-q") == 0 and g("config", "user.email", "t@t") == 0 and g("config", "user.name", "t") == 0)
        open(os.path.join(base, "f.txt"), "w").write("x")
        g("add", "."); g("commit", "-qm", "init")
        chk("T15 negatif: yanlis dal validate_git FAIL",
            any("uyumlu" in n for n in fails(validate_git(base, {"reviewed_sha": sha}, "D-201"))))
    finally: shutil.rmtree(base, ignore_errors=True)
    chk("T16 negatif: url_tipi ihlali FAIL",
        (lambda b: any("session_url" in n for n in fails(validate_docs(md_good, b, reg, "D-201"))))(dict(rv_good, session_url="http://x")))
    # D-201 delta: guvenilirlik guclendirmelerinin pozitif+negatif testleri
    base2 = tempfile.mkdtemp(dir=ROOT)
    try:
        tp = os.path.join(base2, "aw.txt")
        atomic_write(tp, b"atomik-icerik")
        chk("T17 pozitif: atomic_write icerik dogru + temp kalintisi yok",
            open(tp, "rb").read() == b"atomik-icerik" and not any(f.startswith(".rp_tmp_") for f in os.listdir(base2)))
        chk("T18 pozitif: kanit whitelist guvenli komutlari kabul", kanit_allowed(DIFFCHECK)
            and kanit_allowed("python tools/fleet.py --self-test"))
        chk("T19 negatif: kanit whitelist keyfi komutu ret",
            not kanit_allowed("rm -rf /") and not kanit_allowed("python tools/x.py") and not kanit_allowed("git push"))
        lk1 = Lock(base2); acquired = lk1.__enter__()
        lk2 = Lock(base2)
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): second = lk2.__enter__()
        chk("T20 negatif: kilit varken ikinci acquire FAIL (paralel finalize yarismasi)",
            acquired is True and second is False)
        lk1.__exit__()
        lk3 = Lock(base2)
        chk("T21 pozitif: kilit birakilinca yeniden alinabilir", lk3.__enter__() is True); lk3.__exit__()
    finally: shutil.rmtree(base2, ignore_errors=True)
    base3 = tempfile.mkdtemp(dir=ROOT)
    try:
        g3 = lambda *a: subprocess.run(["git", "-C", base3] + list(a), capture_output=True).returncode
        g3("init", "-q"); g3("config", "user.email", "t@t"); g3("config", "user.name", "t")
        rel = "m.md"
        open(os.path.join(base3, rel), "wb").write(b"v1\n")
        g3("add", ".")
        open(os.path.join(base3, rel), "wb").write(b"v2-degisti\n")
        chk("T22 negatif: staged!=worktree tespit edilir", staged_differs(base3, rel) is True)
        g3("add", rel)
        chk("T23 pozitif: staged==worktree fark yok", staged_differs(base3, rel) is False)
        chk("T24 pozitif: hic staged olmayan dosya False (normal akis)", staged_differs(base3, "yok.md") is False)
    finally: shutil.rmtree(base3, ignore_errors=True)
    chk("T25 BOM sabiti UTF-8 BOM baytlari", BOM == b"\xef\xbb\xbf")
    chk("T26 negatif: reviewer varsayilan degil, registry-disi isim validate_docs'ta FAIL",
        any("defterde" in n for n in fails(validate_docs(md_good, dict(rv_good, reviewer="x"), reg, "D-201"))))
    for name, passed in ok: print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(x for _, x in ok) else 1


def main(argv):
    if "--self-test" in argv: return self_test()
    dec, rev = None, "human"
    for a in argv:
        if re.fullmatch(r"D-\d{3}", a): dec = a
        if a.startswith("--reviewer="): rev = a.split("=", 1)[1]
    if "--prepare" in argv and dec: return cmd_prepare(dec, force="--force" in argv)
    if "--finalize" in argv and dec: return cmd_finalize(dec, reviewer=rev)
    print("kullanim: python tools/review_prep.py --self-test | --prepare D-NNN [--force] | --finalize D-NNN [--reviewer=human]")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
