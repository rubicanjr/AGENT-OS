#!/usr/bin/env python3
# review_prep.py - D-201 REVIEW_PREP: insan reviewer icin review hazirlama/dogrulama YARDIMCISI.
# Konum: bagimsiz reviewer/security authority DEGIL — mekanik hazirlik + dogrulama asistani.
# Kimlik dogrulamasi YAPAMAZ: kaydin gecerliligi, finalize'i insan revieweriin KENDISInin
# calistirmasina ve commit'i insanin atmasina baglidir — arac bunu olcemez, beyan eder.
# Hukum yazmaz: INSAN_HUKUM_TODO dururken finalize FAIL. Commit/push YAPMAZ.
# stdlib-only; ag yok; LLM yok; token/gizli okumaz.
import contextlib, fnmatch, hashlib, io, json, os, re, shutil, stat, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BRIEFS, QAREP = "superagent/03_briefs/", "superagent/04_docs_memory_context/qa_reports/"
REGISTRY, PROTECTED = "superagent/00_charter/REVIEWER_REGISTRY.json", "scripts/ci_protected_paths.txt"
TODO_MARK, DIFFCHECK = "INSAN_HUKUM_TODO", "git diff --check origin/master...HEAD"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
ACTOR_RE = re.compile(r"^[a-z0-9_-]+$")
BRANCH_RE = re.compile(r"^d-(\d{3})-[a-z0-9-]+$")
SELF_RE = re.compile(r"^python (tools/[a-z0-9_]+\.py) --self-test$")
BOM = b"\xef\xbb\xbf"


def git_bytes(root, *args):
    p = subprocess.run(["git", "-C", root] + list(args), capture_output=True)
    return p.returncode, p.stdout

def git(root, *args):
    rc, raw = git_bytes(root, *args)
    return rc, raw.decode("utf-8", "replace").strip()

def load_json(path):
    try:
        with open(path, encoding="utf-8") as f: return json.load(f)
    except (OSError, ValueError): return None

def lf_bytes(path):
    with open(path, "rb") as f: return f.read().replace(b"\r\n", b"\n")

def blob_sha256(path): return hashlib.sha256(lf_bytes(path)).hexdigest()


def atomic_write(path, data):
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
    # O_EXCL kilit + token sahipligi + fd-guvenli yazim + O_NOFOLLOW/regular dogrulamali release.
    def __init__(self, root):
        key = hashlib.sha256(os.path.realpath(root).encode("utf-8")).hexdigest()[:16]
        self.path = os.path.join(tempfile.gettempdir(), "review_prep_%s.lock" % key)
        self.token = ("%d-%s" % (os.getpid(), hashlib.sha256(os.urandom(8)).hexdigest()[:8])).encode()
        self.owned = False
    def __enter__(self):
        try: fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except OSError:
            print("FAIL: baska bir review_prep sureci calisiyor ya da onceki kilit yarim kaldi: " + self.path)
            return False
        wrote = False
        try:
            os.write(fd, self.token); wrote = True
        except OSError: pass
        finally:
            try: os.close(fd)
            except OSError: pass
        if not wrote:
            try: os.unlink(self.path)
            except OSError: pass
            return False
        self.owned = True; return True
    def __exit__(self, *a):
        if not self.owned: return
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        try:
            fd = os.open(self.path, flags)
            try:
                st = os.fstat(fd)
                if not stat.S_ISREG(st.st_mode): return
                cur = os.read(fd, len(self.token) + 16)
            finally: os.close(fd)
            if cur == self.token: os.unlink(self.path)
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


def is_critical_pr(root, decision):
    # Korunan yol kontrolu: origin/master'daki listeyi okur (okunamazsa fail-closed True).
    rc, raw = git_bytes(root, "show", "origin/master:" + PROTECTED)
    if rc != 0: return True
    pats = [l.strip() for l in raw.decode("utf-8", "replace").splitlines() if l.strip() and not l.strip().startswith("#")]
    rc2, out = git(root, "diff", "--name-only", "--no-renames", "origin/master...HEAD")
    if rc2 != 0: return True
    _, tmpl = git_bytes(root, "show", "origin/master:scripts/office_verifier_d139.ps1")
    num = decision.split("-", 1)[1] if "-" in decision else ""
    for p in out.splitlines():
        if not any(fnmatch.fnmatch(p, pat) or (pat.endswith("/**") and p.startswith(pat[:-2])) for pat in pats): continue
        if num and p == "scripts/office_verifier_d%s.ps1" % num and tmpl:
            rc3, cur = git_bytes(root, "show", "HEAD:" + p)
            if rc3 == 0 and cur.replace(decision.encode(), b"D-NNN") == tmpl.replace(b"D-139", b"D-NNN"): continue
        return True
    return False


def tool_imports(path, tools_dir=None):
    # Verilen dosya yolunun tools-ici importlarini okur (tools_dir verilirse o agactan, yoksa path dizininden).
    tdir = tools_dir or os.path.dirname(os.path.abspath(path))
    try: txt = open(path, encoding="utf-8").read()
    except OSError: return []
    mods = re.findall(r"^\s*(?:import|from)\s+([a-z0-9_]+)", txt, re.M)
    return [m for m in mods if os.path.exists(os.path.join(tdir, m + ".py"))]


def derive_kanit(root, sha="HEAD", extra=None, tree=None):
    # Sabitlenmis commit agacindan (tree veya git show) degisen tools + bagimliliklarini cikarir; canli HERE okumaz.
    rc, out = git(root, "diff", "--name-only", "origin/master..." + sha)
    cmds, mods = [DIFFCHECK], []
    rc_ls, ls_out = git(root, "ls-tree", "-r", "--name-only", sha)
    avail = {os.path.basename(p)[:-3] for p in ls_out.splitlines() if re.fullmatch(r"tools/[a-z0-9_]+\.py", p)} if rc_ls == 0 else set()
    if rc == 0:
        for p in sorted(out.splitlines()):
            if re.fullmatch(r"tools/[a-z0-9_]+\.py", p):
                m = os.path.basename(p)[:-3]
                if m not in mods: mods.append(m)
        for m in list(mods):
            if tree:
                deps = tool_imports(os.path.join(tree, "tools", m + ".py"), os.path.join(tree, "tools"))
            else:
                rc_s, raw = git_bytes(root, "show", "%s:tools/%s.py" % (sha, m))
                deps = [x for x in re.findall(r"^\s*(?:import|from)\s+([a-z0-9_]+)", raw.decode("utf-8", "replace"), re.M) if x in avail] if rc_s == 0 else []
            for dep in deps:
                if dep not in mods: mods.append(dep)
    for m in sorted(mods):
        c = "python tools/%s.py --self-test" % m
        if c not in cmds: cmds.append(c)
    for c in (extra or []):
        if c not in cmds: cmds.append(c)
    return cmds


def parse_findings(md_text):
    out = {}
    for key in ("YUKSEK", "ORTA", "DUSUK"):
        hits = re.findall(r"^\s*%s\s*[:=]\s*(\d+)\s*$" % key, md_text, re.M)
        if len(hits) != 1: return None
        out[key.lower()] = int(hits[0])
    return out


def kanit_argv(cmd):
    if cmd == DIFFCHECK: return ["git", "diff", "--check", "origin/master...HEAD"]
    m = SELF_RE.match(cmd)
    return [sys.executable, m.group(1), "--self-test"] if m else None

def kanit_allowed(cmd): return kanit_argv(cmd) is not None

def safe_rel(rel):
    return bool(rel and "\x00" not in rel and not rel.startswith("/") and "\\" not in rel
                and all(p and p not in (".", "..") for p in rel.split("/")))


def export_tree(root, sha):
    # Yalniz normal dosya blob'larini (100644/100755) export eder; symlink (120000)/gitlink/traversal reddedilir.
    tmp = tempfile.mkdtemp(prefix="rp_tree_")
    real_tmp = os.path.realpath(tmp)
    rc, out = git(root, "ls-tree", "-r", sha)
    if rc != 0: shutil.rmtree(tmp, ignore_errors=True); return None
    for line in out.splitlines():
        if "\t" not in line: continue
        meta, rel = line.split("\t", 1)
        parts = meta.split()
        if len(parts) < 3 or parts[1] != "blob" or parts[0] not in ("100644", "100755"): continue
        if not rel.startswith(("tools/", "scripts/")) or not safe_rel(rel): continue
        rc2, raw = git_bytes(root, "show", "%s:%s" % (sha, rel))
        if rc2 != 0: continue
        dst = os.path.realpath(os.path.join(real_tmp, rel.replace("/", os.sep)))
        if not dst.startswith(real_tmp + os.sep): shutil.rmtree(tmp, ignore_errors=True); return None
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f: f.write(raw)
    return tmp


def run_kanit(cmds, cwd, timeout=300):
    out = []
    for c in cmds:
        argv = kanit_argv(c)
        if argv is None: out.append({"komut": c, "exit": -2}); continue
        if argv[0] == sys.executable and not os.path.isfile(os.path.join(cwd, argv[1])):
            out.append({"komut": c, "exit": -2}); continue
        try:
            p = subprocess.run(argv, cwd=cwd, capture_output=True, timeout=timeout)
            out.append({"komut": c, "exit": p.returncode})
        except (OSError, subprocess.TimeoutExpired): out.append({"komut": c, "exit": -1})
    return out


def validate_docs(md_text, rv, reg, decision, critical=True):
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
    if critical:
        chk("korunan yol: reviewer defterde kritik=True", ent is not None and ent.get("kritik") is True)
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
    chk("modeller md'de metin olarak geciyor", isinstance(md_text, str) and m_ok(bm) and m_ok(rm) and bm in md_text and rm in md_text)
    kn = rv.get("kanit")
    k_ok = isinstance(kn, list) and len(kn) >= 3 and all(
        isinstance(e, dict) and isinstance(e.get("komut"), str) and 0 < len(e.get("komut")) <= 300
        and isinstance(e.get("exit"), int) and not isinstance(e.get("exit"), bool) for e in kn)
    chk("kanit >=3, komut<=300, exit int", k_ok)
    chk("her kanit komutu md'de geciyor", k_ok and isinstance(md_text, str) and all(e["komut"] in md_text for e in kn))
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
    rc, out = git(root, "ls-files", "--stage", "--", rel)
    if rc != 0 or not out.strip(): return False
    rc2, raw = git_bytes(root, "cat-file", "blob", ":" + rel)
    if rc2 != 0: return None
    try: work = lf_bytes(os.path.join(root, rel))
    except OSError: return None
    return raw.replace(b"\r\n", b"\n") != work


def scaffold(decision, sha, cmds, builder="devin-local", builder_model="devin-local (UNVERIFIED)"):
    lst = "\n".join("- `%s`" % c for c in cmds)
    return ("# %s BAGIMSIZ REVIEW\n\nReviewer: human - Builder: %s\nbuilder_model: %s\nreviewer_model: human\n"
            "reviewed_sha: %s\nTarih: (tarihi yaz)\n\n## Ne inceledim\n\n%s\n"
            "(Bu bolumu kendi gozlemlerinle doldur: neye baktin, ne gordun.)\n\n"
            "## Kanit komutlari (review json ile birebir)\n\n%s\n\n## Bulgular\n\n%s\n"
            "YUKSEK: ?\nORTA: ?\nDUSUK: ?\n\n## Hukum\n\n(merge edilebilir mi? kendi cumlenle.)\n"
            % (decision, builder, builder_model, sha, TODO_MARK, lst, TODO_MARK))


def cmd_prepare(decision, force=False, builder="devin-local", builder_model="devin-local (UNVERIFIED)", extra_kanit=None):
    root = ROOT
    with Lock(root) as lk:
        if lk is False: return 1
        rc, branch = git(root, "rev-parse", "--abbrev-ref", "HEAD")
        m = BRANCH_RE.match(branch or "")
        if not m or "D-" + m.group(1) != decision:
            print("FAIL: dal '%s' karar %s ile uyumsuz — once dogru dala gec" % (branch, decision)); return 1
        rc, sha = git(root, "rev-parse", "HEAD")
        if rc != 0 or not SHA_RE.match(sha): print("FAIL: HEAD sha cozulemedi"); return 1
        for c in (extra_kanit or []):
            if not kanit_allowed(c): print("FAIL: gecersiz --kanit komutu: " + c); return 1
        md_path = os.path.join(root, BRIEFS + "%s_INDEPENDENT_REVIEW.md" % decision)
        if os.path.exists(md_path) and not force:
            print("FAIL: review md zaten var — uzerine yazmam (--force ile degistirilebilir)"); return 1
        cmds = derive_kanit(root, sha=sha, extra=extra_kanit)
        os.makedirs(os.path.dirname(md_path), exist_ok=True)
        atomic_write(md_path, scaffold(decision, sha, cmds, builder, builder_model).replace("\r\n", "\n").encode("utf-8"))
        print("hazirlandi: %s\nSIMDI INSAN: TODO'lari doldur, YUKSEK/ORTA/DUSUK sayilarini yaz, sonra --finalize %s" % (md_path, decision))
        return 0


def cmd_finalize(decision, reviewer="human", builder="devin-local", builder_model="devin-local (UNVERIFIED)", extra_kanit=None):
    root = ROOT
    with Lock(root) as lk:
        if lk is False: return 1
        rel_md = BRIEFS + "%s_INDEPENDENT_REVIEW.md" % decision
        md_path, js_path = os.path.join(root, rel_md), os.path.join(root, QAREP + "%s-review.json" % decision)
        if not os.path.exists(md_path): print("FAIL: review md yok — once --prepare + insan hukmu"); return 1
        raw = open(md_path, "rb").read()
        if raw.startswith(BOM): print("FAIL: dosya BOM'lu — BOM'suz UTF-8 kaydet"); return 1
        lf_raw = raw.replace(b"\r\n", b"\n")
        md_text = lf_raw.decode("utf-8", "replace")
        if b"\r\n" in raw: print("UYARI: CRLF var — hash LF baytlari uzerinden")
        if staged_differs(root, rel_md) is not False:
            print("FAIL: staged durumu belirsiz veya worktree'den farkli — fail-closed duruldu"); return 1
        fnd = parse_findings(md_text)
        if fnd is None: print("FAIL: 'YUKSEK: n', 'ORTA: n', 'DUSUK: n' satirlari her biri tam bir kez olmali"); return 1
        if fnd["yuksek"] > 0: print("FAIL: raporda YUKSEK=%d bulgu var — onay kaydi uretilmez" % fnd["yuksek"]); return 1
        rc, sha = git(root, "rev-parse", "HEAD")
        if rc != 0 or not SHA_RE.match(sha): print("FAIL: HEAD sha cozulemedi"); return 1
        tree = export_tree(root, sha)
        if tree is None: print("FAIL: commit agaci export edilemedi"); return 1
        kanit = []
        try:
            for c in derive_kanit(root, sha=sha, extra=extra_kanit, tree=tree):
                kanit += run_kanit([c], root if c == DIFFCHECK else tree)
        finally: shutil.rmtree(tree, ignore_errors=True)
        if len(kanit) < 3:
            print("FAIL: kanit komutu <3 — sahte komut uretmem; --kanit='python tools/<mod>.py --self-test' ekle. Mevcut: " + str([k["komut"] for k in kanit]))
            return 1
        rv = {"decision_id": decision, "reviewed_sha": sha, "yuksek": fnd["yuksek"], "orta": fnd["orta"],
              "dusuk": fnd["dusuk"], "reviewer": reviewer, "builder": builder, "session_url": "",
              "report_sha256": hashlib.sha256(lf_raw).hexdigest(), "builder_model": builder_model,
              "reviewer_model": "human" if reviewer == "human" else reviewer, "kanit": kanit}
        crit = is_critical_pr(root, decision)
        fails = [n for n, c in validate_docs(md_text, rv, registry(root), decision, critical=crit) + validate_git(root, rv, decision) if not c]
        if fails:
            print("FAIL — finalize durdu (fail-closed):\n" + "\n".join("  - " + n for n in fails)); return 1
        new = json.dumps(rv, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        if os.path.exists(js_path):
            old = load_json(js_path)
            if old is None: print("FAIL: mevcut review json BOZUK — uzerine yazmam"); return 1
            if json.dumps(old, sort_keys=True, ensure_ascii=False) == json.dumps(rv, sort_keys=True, ensure_ascii=False):
                print("idempotent: json zaten ayni icerikte — yazma atlandi"); return 0
            print("FAIL: mevcut review json farkli icerikte — yetkisiz uzerine yazma YOK"); return 1
        os.makedirs(os.path.dirname(js_path), exist_ok=True)
        atomic_write(js_path, new)
        print("yazildi: %s\nONEMLI: kayit yalniz INSAN reviewer calistirdiysa gecerlidir; git add+commit+push insanda." % js_path)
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
    chk("T2 negatif: TODO isareti duruyorsa FAIL", "insan hukmu yazilmis (TODO isareti yok)" in fails(validate_docs(md_good + TODO_MARK, rv_good, reg, "D-201")))
    chk("T3 negatif: yanlis decision_id FAIL", any("decision_id" in n for n in fails(validate_docs(md_good, dict(rv_good, decision_id="D-999"), reg, "D-201"))))
    chk("T4 negatif: yuksek float FAIL", any("yuksek" in n for n in fails(validate_docs(md_good, dict(rv_good, yuksek=0.0), reg, "D-201"))))
    chk("T5 negatif: defterde olmayan reviewer FAIL", any("defterde" in n for n in fails(validate_docs(md_good, dict(rv_good, reviewer="sahte-ajan"), reg, "D-201"))))
    chk("T6 negatif: builder reviewer alt-kimligi FAIL", any("alt-kimlik" in n for n in fails(validate_docs(md_good, dict(rv_good, builder="human-sub"), reg, "D-201"))))
    bad = dict(rv_good); del bad["builder_model"]
    chk("T7 negatif: eksik alan (builder_model) FAIL", len(fails(validate_docs(md_good, bad, reg, "D-201"))) >= 1)
    chk("T8 negatif: md sha icermiyorsa FAIL", any("metin iceriyor" in n for n in fails(validate_docs(md_good.replace(sha, ""), rv_good, reg, "D-201"))))
    chk("T9 negatif: kanit <3 FAIL", any("kanit" in n for n in fails(validate_docs(md_good, dict(rv_good, kanit=rv_good["kanit"][:2]), reg, "D-201"))))
    bad_k = [dict(e) for e in rv_good["kanit"]]; bad_k[0]["exit"] = 1
    chk("T10 negatif: kanit exit!=0 FAIL (test kirmiziysa review tutarsiz)", any("tutarsiz" in n for n in fails(validate_docs(md_good, dict(rv_good, kanit=bad_k), reg, "D-201"))))
    chk("T11 negatif: kanit komutu md'de yoksa FAIL", any("md'de geciyor" in n for n in fails(validate_docs(md_good.replace("`python tools/x.py --self-test`", ""), rv_good, reg, "D-201"))))
    tmp = tempfile.mkdtemp(dir=ROOT)
    try:
        p1, p2 = os.path.join(tmp, "a.md"), os.path.join(tmp, "b.md")
        open(p1, "wb").write(b"satir1\nsatir2\n"); open(p2, "wb").write(b"satir1\r\nsatir2\r\n")
        chk("T12 CRLF/LF ayni icerik ayni blob hash (git semantigi)", blob_sha256(p1) == blob_sha256(p2))
        chk("T13 hash farkli icerikte farkli", blob_sha256(p1) != hashlib.sha256(b"farkli").hexdigest())
        r1 = os.path.join(tmp, "repo with space")
        os.makedirs(os.path.join(r1, "tools"))
        g = lambda *a: subprocess.run(["git", "-C", r1] + list(a), capture_output=True).returncode
        chk("T14 gecici repo kurulur", g("init", "-q") == 0 and g("config", "user.email", "t@t") == 0 and g("config", "user.name", "t") == 0)
        open(os.path.join(r1, "tools", "ok_mod.py"), "wb").write(b"import sys\nsys.exit(0)\n")
        open(os.path.join(r1, "tools", "slow_mod.py"), "wb").write(b"import time\ntime.sleep(5)\n")
        g("add", "."); g("commit", "-qm", "init")
        chk("T15 negatif: yanlis dal validate_git FAIL", any("uyumlu" in n for n in fails(validate_git(r1, {"reviewed_sha": sha}, "D-201"))))
        chk("T16 negatif: url_tipi ihlali FAIL", any("session_url" in n for n in fails(validate_docs(md_good, dict(rv_good, session_url="http://x"), reg, "D-201"))))
        tp = os.path.join(tmp, "aw.txt"); atomic_write(tp, b"atomik-icerik")
        chk("T17 pozitif: atomic_write icerik dogru + temp kalintisi yok", open(tp, "rb").read() == b"atomik-icerik" and not any(f.startswith(".rp_tmp_") for f in os.listdir(tmp)))
        chk("T18 pozitif: kanit whitelist guvenli komutlari kabul", kanit_allowed(DIFFCHECK) and kanit_allowed("python tools/fleet.py --self-test"))
        chk("T19 negatif: kanit whitelist keyfi komutu ret", not kanit_allowed("rm -rf /") and not kanit_allowed("python tools/x.py") and not kanit_allowed("git push"))
        lk1, lk2 = Lock(tmp), Lock(tmp)
        acquired = lk1.__enter__()
        with contextlib.redirect_stdout(io.StringIO()): second = lk2.__enter__()
        chk("T20 negatif: kilit varken ikinci acquire FAIL (paralel finalize yarismasi)", acquired is True and second is False)
        lk1.__exit__()
        lk3 = Lock(tmp); chk("T21 pozitif: kilit birakilinca yeniden alinabilir", lk3.__enter__() is True); lk3.__exit__()
        open(os.path.join(r1, "m.md"), "wb").write(b"v1\n"); g("add", "m.md")
        open(os.path.join(r1, "m.md"), "wb").write(b"v2-degisti\n")
        chk("T22 negatif: staged!=worktree tespit edilir", staged_differs(r1, "m.md") is True)
        g("add", "m.md"); chk("T23 pozitif: staged==worktree fark yok", staged_differs(r1, "m.md") is False)
        chk("T24 pozitif: hic staged olmayan dosya False (normal akis)", staged_differs(r1, "yok.md") is False)
        chk("T25 BOM sabiti UTF-8 BOM baytlari", BOM == b"\xef\xbb\xbf")
        chk("T26 negatif: reviewer varsayilan degil, registry-disi isim validate_docs'ta FAIL", any("defterde" in n for n in fails(validate_docs(md_good, dict(rv_good, reviewer="x"), reg, "D-201"))))
        lkA, lkB, lkC = Lock(r1), Lock(r1), Lock(r1)
        a = lkA.__enter__()
        with contextlib.redirect_stdout(io.StringIO()): b = lkB.__enter__()
        lkB.__exit__()
        with contextlib.redirect_stdout(io.StringIO()): c = lkC.__enter__()
        chk("T27 kilit sahipligi: basarisiz acquire sahibin kilidini SILMEZ, ucuncu de alamaz", a is True and b is False and c is False and os.path.exists(lkA.path))
        lkA.__exit__()
        lkD = Lock(r1); chk("T28 sahip birakinca yeni acquire alabilir (yalniz sahip release eder)", lkD.__enter__() is True); lkD.__exit__()
        lkE = Lock(r1); lkE.__enter__(); open(lkE.path, "wb").write(b"baskasinin-tokeni"); lkE.__exit__()
        chk("T29 sahiplik degismisse eski surec yeni sahibin kilidini silemez", os.path.exists(lkE.path))
        try: os.unlink(lkE.path)
        except OSError: pass
        md_fnd = md_good + "\nYUKSEK: 0\nORTA: 1\nDUSUK: 2\n"
        chk("T30 pozitif: bulgu sayilari rapordan parse edilir (hardcode sifir yok)", parse_findings(md_fnd) == {"yuksek": 0, "orta": 1, "dusuk": 2})
        chk("T31 negatif: bulgu satiri eksik/duplike ise parse None (fail-closed)", parse_findings(md_good) is None and parse_findings(md_fnd + "YUKSEK: 0\n") is None)
        chk("T32 negatif: insan YUKSEK: 2 yazdiysa sifirlanamaz — parse gercegi korur", parse_findings(md_good + "\nYUKSEK: 2\nORTA: 0\nDUSUK: 0\n")["yuksek"] == 2)
        chk("T33 pozitif: tool_imports gercek tools bagimliligini bulur", "office_stream" in tool_imports(os.path.join(HERE, "office_bridge.py")))
        # F01-F06 red-green regresyonlari
        chk("T34 F01: bosluklu dizinde sys.executable ile self-test kosar ve timeout yakalanir",
            run_kanit(["python tools/ok_mod.py --self-test"], r1) == [{"komut": "python tools/ok_mod.py --self-test", "exit": 0}]
            and run_kanit(["python tools/slow_mod.py --self-test"], r1, timeout=1)[0]["exit"] == -1)
        chk("T35 F02: olmayan modul exit=-2; whitelist disi --kanit reddedilir",
            run_kanit(["python tools/yok_mod.py --self-test", "python -c 1"], r1) == [
                {"komut": "python tools/yok_mod.py --self-test", "exit": -2}, {"komut": "python -c 1", "exit": -2}])
        sc = scaffold("D-201", sha, cmds, builder="deepseek", builder_model="deepseek-r1")
        chk("T36 F03: scaffold '?' iken None, insan '0' yazinca round-trip gecer",
            parse_findings(sc) is None and parse_findings(sc.replace("?", "0")) == {"yuksek": 0, "orta": 0, "dusuk": 0})
        rv_nk = dict(rv_good, reviewer="devin-separate-session", reviewer_model="devin-separate-session", session_url="https://app.devin.ai/sessions/1")
        chk("T37 F04: korunan yolda kritik=False reviewer FAIL, kritik=False bayragiyla gecer",
            any("kritik=True" in n for n in fails(validate_docs(md_good.replace("human", "devin-separate-session"), rv_nk, reg, "D-201", critical=True)))
            and not any("kritik=True" in n for n in fails(validate_docs(md_good.replace("human", "devin-separate-session"), rv_nk, reg, "D-201", critical=False))))
        chk("T38 F04: scaffold ozel builder kimligini yansitir", "Builder: deepseek" in sc and "builder_model: deepseek-r1" in sc)
        chk("T39 F06: safe_rel path traversal reddeder", not safe_rel("../x.py") and not safe_rel("/etc/passwd") and not safe_rel("a\\b.py") and safe_rel("tools/x.py"))
        _, r1_sha = git(r1, "rev-parse", "HEAD")
        open(os.path.join(r1, "tools", "uncommitted.py"), "wb").write(b"raise SystemExit(1)\n")
        exp = export_tree(r1, r1_sha)
        try:
            chk("T40 F06: export_tree yalniz commitli blob'lari acar, commit'siz dosya sizmaz",
                exp is not None and os.path.isfile(os.path.join(exp, "tools", "ok_mod.py"))
                and not os.path.exists(os.path.join(exp, "tools", "uncommitted.py")))
        finally:
            if exp: shutil.rmtree(exp, ignore_errors=True)
    finally: shutil.rmtree(tmp, ignore_errors=True)
    for name, passed in ok: print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(x for _, x in ok) else 1


def main(argv):
    if "--self-test" in argv: return self_test()
    dec, rev, bld, bmod, extra = None, "human", "devin-local", "devin-local (UNVERIFIED)", []
    for a in argv:
        if re.fullmatch(r"D-\d{3}", a): dec = a
        elif a.startswith("--reviewer="): rev = a.split("=", 1)[1]
        elif a.startswith("--builder="): bld = a.split("=", 1)[1]
        elif a.startswith("--builder-model="): bmod = a.split("=", 1)[1]
        elif a.startswith("--kanit="): extra.append(a.split("=", 1)[1])
    if "--prepare" in argv and dec: return cmd_prepare(dec, force="--force" in argv, builder=bld, builder_model=bmod, extra_kanit=extra)
    if "--finalize" in argv and dec: return cmd_finalize(dec, reviewer=rev, builder=bld, builder_model=bmod, extra_kanit=extra)
    print("kullanim: python tools/review_prep.py --self-test | --prepare|--finalize D-NNN [--force] [--reviewer=human] [--builder=devin-local] [--builder-model=...] [--kanit='...']")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
