#!/usr/bin/env python3
# review_prep.py - D-201 REVIEW_PREP: insan reviewer icin mekanik hazirlik/dogrulama yardimcisi; security authority DEGIL.
# Kimlik dogrulamasi yapmaz: kayit, insan reviewerin kendi finalize calistirmasina ve insan commit'ine baglidir.
# Hukum yazmaz; TODO varken finalize FAIL. Commit/push yok. stdlib-only; ag/LLM/token/gizli yok.
import contextlib, fnmatch, hashlib, io, json, os, re, shutil, signal, stat, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BRIEFS, QAREP = "superagent/03_briefs/", "superagent/04_docs_memory_context/qa_reports/"; REGISTRY, PROTECTED = "superagent/00_charter/REVIEWER_REGISTRY.json", "scripts/ci_protected_paths.txt"
TODO_MARK, DIFFCHECK = "INSAN_HUKUM_TODO", "git diff --check origin/master...HEAD"; SHA_RE = re.compile(r"^[0-9a-f]{40}$")
ACTOR_RE = re.compile(r"^[a-z0-9_-]+$"); BRANCH_RE = re.compile(r"^d-(\d{3})-[a-z0-9-]+$")
SELF_RE = re.compile(r"^python (tools/[a-z0-9_]+\.py) --self-test$"); BOM = b"\xef\xbb\xbf"
NOT_RUN, EXECUTION_DISABLED_REASON = -3, "untrusted_execution_disabled:no_verified_external_isolation"; MAX_EVIDENCE_BYTES = 65536
def _fixed_git():
    cands = ["C:/Program Files/Git/cmd/git.exe", "C:/Program Files/Git/bin/git.exe"] if os.name == "nt" else ["/usr/bin/git", "/bin/git", "/usr/local/bin/git"]
    return next((os.path.realpath(c) for c in cands if os.path.isfile(c) and os.access(c, os.X_OK)), None)
GIT_EXE = _fixed_git()
def utf8_ok(*vals):
    try: [(v or "").encode("utf-8") for v in vals]; return True
    except UnicodeEncodeError: return False
def child_env():
    # whitelist: credential/token/cookie ve PATH belirsizligi parent'ten tasinmaz.
    e = {"PATH": os.path.dirname(GIT_EXE or "") or os.defpath, "LC_ALL": "C", "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_SYSTEM": os.devnull, "GIT_CONFIG_GLOBAL": os.devnull}
    e.update({k: os.environ[k] for k in ("TMPDIR", "TEMP", "TMP", "SYSTEMROOT", "COMSPEC") if os.environ.get(k)}); return e
def _kill_proc(p):
    try: os.killpg(os.getpgid(p.pid), signal.SIGKILL) if os.name != "nt" else p.kill()
    except (OSError, ProcessLookupError): pass
def run_bounded(argv, cwd=None, timeout=30, env=None):
    # sabit argv, shell yok, scrubbed env, bounded wait; POSIX timeout'ta process-group oldurulur.
    if not argv or not all(isinstance(x, str) and x and "\x00" not in x for x in argv): return -2, b"bad_argv"
    if not os.path.isabs(argv[0]): return -2, b"executable_not_absolute"
    kw = {"stdout": subprocess.PIPE, "stderr": subprocess.PIPE, "cwd": cwd, "env": env or child_env()}
    if os.name != "nt": kw["start_new_session"] = True
    try: p = subprocess.Popen(argv, **kw)
    except OSError as e: return -1, str(e).encode()
    try: out, err = p.communicate(timeout=timeout); return p.returncode, out if p.returncode == 0 else out + err
    except subprocess.TimeoutExpired:
        _kill_proc(p)
        try: out, err = p.communicate(timeout=3)
        except subprocess.TimeoutExpired: out, err = b"", b"timeout_kill_incomplete"
        return -9, out + err + b" TIMEOUT"
def git_bytes(root, *args):
    if GIT_EXE is None: return -2, b"git_executable_unavailable"
    return run_bounded([GIT_EXE, "-C", root, "-c", "diff.external=", "-c", "core.hooksPath=" + ("NUL" if os.name == "nt" else os.devnull), "-c", "credential.helper=", "-c", "core.sshCommand=", "-c", "protocol.allow=never", "-c", "core.fsmonitor=false"] + list(args), timeout=30)
def git(root, *args):
    rc, raw = git_bytes(root, *args); return rc, raw.decode("utf-8", "replace").strip()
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
def lock_dir(root):
    base = (os.environ.get("LOCALAPPDATA") if os.name == "nt" else os.environ.get("XDG_RUNTIME_DIR")) or os.path.join(os.path.expanduser("~"), ".cache")
    d = os.path.join(base, "agent_os", "review_prep_locks"); os.makedirs(d, exist_ok=True)
    if os.name != "nt":
        try: os.chmod(d, 0o700)
        except OSError: pass
    return d
class Lock:
    # O_EXCL + token sahipligi. Stale lock otomatik SILINMEZ; acik BLOCKED + manuel insan karari.
    def __init__(self, root):
        key = hashlib.sha256(os.path.realpath(root).encode("utf-8")).hexdigest()[:16]
        try: self.path, self.dir_error = os.path.join(lock_dir(root), "review_prep_%s.lock" % key), None
        except OSError as e: self.path, self.dir_error = None, e
        self.token = json.dumps({"pid": os.getpid(), "nonce": hashlib.sha256(os.urandom(8)).hexdigest()[:16]}, sort_keys=True).encode(); self.owned, self.reason = False, None
    def __enter__(self):
        if self.path is None: self.reason = "lock_dir_unavailable"; print("BLOCKED: lock dizini olusturulamadi — kontrollu durma (otomatik kurtarma YOK): %s" % self.dir_error); return False
        try: fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except OSError:
            self.reason = "lock_exists_manual_recovery_required"; print("BLOCKED: baska bir review_prep sureci calisiyor ya da stale lock var; otomatik silme YOK: " + self.path); return False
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
            self.reason = "lock_write_failed"; return False
        self.owned = True; return True
    def __exit__(self, *a):
        if not self.owned: return
        try:
            fd = os.open(self.path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
            try: st, cur = os.fstat(fd), os.read(fd, len(self.token) + 16)
            finally: os.close(fd)
            if stat.S_ISREG(st.st_mode) and cur == self.token: os.unlink(self.path)
        except OSError: pass
def registry(root):
    # ci_gate ile ayni TRUST sozlesmesi: defter YALNIZ origin/master'dan okunur; worktree tahribi yansimaz, okunamazsa None (fail-closed).
    rc, raw = git_bytes(root, "show", "origin/master:" + REGISTRY)
    if rc != 0: return None
    try: d = json.loads(raw.decode("utf-8", "replace"))
    except ValueError: return None
    if not isinstance(d, dict) or d.get("version") != 1 or not isinstance(d.get("reviewers"), list): return None
    return {r["kimlik"]: r for r in d["reviewers"] if isinstance(r, dict) and isinstance(r.get("kimlik"), str)}
def url_ok(tipi, url):  # gate ile AYNI desenler (ci_gate.py:27-32) — istemci aynasi gevsek degil
    if tipi == "bos_ya_da_https": return url == "" or (isinstance(url, str) and bool(re.fullmatch(r"https://\S+", url)))
    if tipi == "claude_session": return isinstance(url, str) and bool(re.fullmatch(r"https://claude\.ai/code/session_[A-Za-z0-9_-]+", url))
    if tipi == "devin_session": return isinstance(url, str) and bool(re.fullmatch(r"https://app\.devin\.ai/sessions/[0-9a-f]{32}", url))
    return False
def is_critical_pr(root, decision):
    rc, raw = git_bytes(root, "show", "origin/master:" + PROTECTED)
    if rc != 0: return True
    pats = [l.strip() for l in raw.decode("utf-8", "replace").splitlines() if l.strip() and not l.strip().startswith("#")]
    rc2, out = git(root, "diff", "--name-only", "-z", "--no-renames", "origin/master...HEAD")
    if rc2 != 0: return True
    _, tmpl = git_bytes(root, "show", "origin/master:scripts/office_verifier_d139.ps1")
    num = decision.split("-", 1)[1] if "-" in decision else ""
    for p in [x for x in out.split("\0") if x]:
        if not (("/" not in p and not p.casefold().endswith(".md")) or any(fnmatch.fnmatch(p, pat) or (pat.endswith("/**") and p.startswith(pat[:-2])) for pat in pats)): continue
        if num and p == "scripts/office_verifier_d%s.ps1" % num and tmpl:
            rc3, cur = git_bytes(root, "show", "HEAD:" + p)
            if rc3 == 0 and cur.replace(decision.encode(), b"D-NNN") == tmpl.replace(b"D-139", b"D-NNN"): continue
        return True
    return False
def tool_imports(path, tools_dir=None):
    tdir = tools_dir or os.path.dirname(os.path.abspath(path))
    try: txt = open(path, encoding="utf-8").read()
    except OSError: return []
    mods = [p.strip().split()[0] for imp in re.findall(r"^\s*import\s+([^#\n]+)", txt, re.M) for p in imp.split(",")] + re.findall(r"^\s*from\s+([a-z0-9_]+)\s+import\s+", txt, re.M)
    return [m for m in mods if os.path.exists(os.path.join(tdir, m + ".py"))]
def derive_kanit(root, sha="HEAD", extra=None, base="origin/master"):
    rc, out = git(root, "diff", "--name-only", "-z", base + "..." + sha)
    rc_ls, ls_out = git(root, "ls-tree", "-r", "--name-only", "-z", sha)
    if rc != 0 or rc_ls != 0: return None
    cmds, mods = [DIFFCHECK], []; avail = {os.path.basename(p)[:-3] for p in ls_out.split("\0") if re.fullmatch(r"tools/[a-z0-9_]+\.py", p)}
    for p in sorted(out.split("\0")):
        if re.fullmatch(r"tools/[^/]+\.py", p) and not re.fullmatch(r"tools/[a-z0-9_]+\.py", p): return None
        if re.fullmatch(r"tools/[a-z0-9_]+\.py", p):
            m = os.path.basename(p)[:-3]
            if m not in mods: mods.append(m)
    seen, queue = set(mods), list(mods)
    while queue:
        m = queue.pop(0)
        rc_s, raw = git_bytes(root, "show", "%s:tools/%s.py" % (sha, m))
        if rc_s != 0: return None
        deps = [x for x in [p.strip().split()[0] for imp in re.findall(r"^\s*import\s+([^#\n]+)", raw.decode("utf-8", "replace"), re.M) for p in imp.split(",")] + re.findall(r"^\s*from\s+([a-z0-9_]+)\s+import\s+", raw.decode("utf-8", "replace"), re.M) if x in avail]
        for dep in deps:
            if dep not in seen: seen.add(dep); mods.append(dep); queue.append(dep)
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
def strict_obj(pairs):
    out = {}
    for k, v in pairs:
        if not isinstance(k, str) or k in out: raise ValueError("duplicate_or_bad_key")
        out[k] = v
    return out
def load_external_kanit(path):
    # Statik paket bicimi/commit baglantisini dogrular; kimlik veya kaynak dogrulamasi YAPMAZ.
    try:
        if os.path.islink(path): return None, "evidence_not_regular_file"
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode): os.close(fd); return None, "evidence_not_regular_file"
        with os.fdopen(fd, "rb") as f: raw = f.read(MAX_EVIDENCE_BYTES + 1)
        if len(raw) > MAX_EVIDENCE_BYTES: return None, "evidence_too_large"
        d = json.loads(raw.decode("utf-8"), object_pairs_hook=strict_obj)
    except (OSError, ValueError, UnicodeDecodeError): return None, "evidence_unreadable"
    req = {"version", "source", "provenance", "reviewed_sha", "base_sha", "run_id", "kanit_sha256", "entries"}
    if not isinstance(d, dict) or set(d) != req or not isinstance(d.get("version"), int) or isinstance(d.get("version"), bool) or d.get("version") != 1 or not isinstance(d.get("entries"), list): return None, "evidence_schema"
    src, prov, run = d.get("source"), d.get("provenance"), d.get("run_id")
    if not (isinstance(src, str) and 0 < len(src) <= 120 and isinstance(prov, str) and 0 < len(prov) <= 300): return None, "evidence_provenance"
    if not (isinstance(run, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/=-]{0,159}", run)): return None, "evidence_run_id"
    if re.fullmatch(r"[0-9]+", run or "") and ("/actions/runs/" + run) not in prov: return None, "evidence_run_binding"  # CI iddiasi: provenance run URL ile bagli olmali
    if not (isinstance(d.get("reviewed_sha"), str) and SHA_RE.match(d["reviewed_sha"]) and isinstance(d.get("base_sha"), str) and SHA_RE.match(d["base_sha"])): return None, "evidence_commit_binding_schema"
    try: canon = json.dumps({k: d[k] for k in ("source", "provenance", "reviewed_sha", "base_sha", "run_id", "entries")}, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    except UnicodeEncodeError: return None, "evidence_schema"
    if hashlib.sha256(canon).hexdigest() != d.get("kanit_sha256"): return None, "evidence_hash_mismatch"
    out = []
    for e in d["entries"]:
        if not isinstance(e, dict) or not set(e) in ({"komut", "exit"}, {"komut", "exit", "yurutme"}): return None, "evidence_entry_schema"
        if not isinstance(e.get("komut"), str) or not isinstance(e.get("exit"), int) or isinstance(e.get("exit"), bool): return None, "evidence_entry_schema"
        if "yurutme" in e and not isinstance(e["yurutme"], str): return None, "evidence_entry_schema"
        if not kanit_allowed(e["komut"]): return None, "evidence_command_not_allowed"
        if str(e.get("yurutme", "")).startswith("review_prep"): return None, "local_execution_claim_rejected"
        out.append({"komut": e["komut"], "exit": e["exit"], "durum": "EXTERNAL_STATIC_EVIDENCE", "dogrulama": "dogrulanmamis_harici_beyan", "kaynak": src, "run_id": run, "provenance": prov, "commit_binding": d["reviewed_sha"] + d["base_sha"]})
    return out, None
def external_kanit(path, expected, reviewed_sha, base_sha):
    if not path: return None, "execution_disabled_external_evidence_required"
    entries, err = load_external_kanit(path)
    if err: return None, err
    if not entries or entries[0].get("commit_binding") != reviewed_sha + base_sha: return None, "evidence_commit_mismatch"
    for x in entries: x.pop("commit_binding", None)
    return (entries, None) if sorted(x["komut"] for x in entries) == sorted(expected) else (None, "evidence_command_coverage_mismatch")
def run_kanit(cmds, cwd, timeout=300):
    # FAIL-CLOSED varsayilan: guvenilmeyen PR kodu hicbir CLI/env anahtariyla bu processte calistirilmaz.
    return [{"komut": c, "exit": -2, "durum": "REJECTED"} if kanit_argv(c) is None else
            {"komut": c, "exit": NOT_RUN, "durum": "NOT_RUN", "neden": EXECUTION_DISABLED_REASON} for c in cmds]
def validate_docs(md_text, rv, reg, decision, critical=True):
    ok = []
    def chk(name, cond): ok.append((name, bool(cond)))
    chk("review md icerik olarak var", isinstance(md_text, str) and len(md_text) > 40); chk("insan hukmu yazilmis (TODO isareti yok)", isinstance(md_text, str) and TODO_MARK not in (md_text or "")); chk("json nesnesi", isinstance(rv, dict))
    if not isinstance(rv, dict): return ok
    chk("decision_id = %s" % decision, rv.get("decision_id") == decision)
    y = rv.get("yuksek")
    chk("yuksek int ve 0 (bool degil)", isinstance(y, int) and not isinstance(y, bool) and y == 0)
    who, bld = rv.get("reviewer"), rv.get("builder")
    ent = reg.get(who) if isinstance(who, str) and reg else None
    chk("reviewer defterde kayitli", ent is not None)
    if critical:
        chk("korunan yol: reviewer defterde kritik=True", ent is not None and ent.get("kritik") is True)
    chk("builder gecerli kimlik [a-z0-9_-]", isinstance(bld, str) and bool(ACTOR_RE.fullmatch(bld))); chk("reviewer != builder ve alt-kimlik degil", ent is not None and isinstance(bld, str)
        and bld != who and not bld.startswith((who or "") + "-"))
    chk("session_url url_tipi ile uyumlu", ent is not None and url_ok(ent.get("url_tipi"), rv.get("session_url") or ""))
    sha = rv.get("reviewed_sha")
    chk("reviewed_sha 40-hex", isinstance(sha, str) and bool(SHA_RE.match(sha))); chk("md reviewed_sha'yi metin iceriyor", isinstance(sha, str) and isinstance(md_text, str) and sha in md_text)
    bm, rm = rv.get("builder_model"), rv.get("reviewer_model")
    m_ok = lambda v: isinstance(v, str) and 0 < len(v) <= 120
    chk("builder_model/reviewer_model gecerli", m_ok(bm) and m_ok(rm)); chk("modeller md'de metin olarak geciyor", isinstance(md_text, str) and m_ok(bm) and m_ok(rm) and bm in md_text and rm in md_text)
    kn = rv.get("kanit")
    k_ok = isinstance(kn, list) and len(kn) >= 3 and all(
        isinstance(e, dict) and isinstance(e.get("komut"), str) and 0 < len(e.get("komut")) <= 300
        and isinstance(e.get("exit"), int) and not isinstance(e.get("exit"), bool) for e in kn)
    chk("kanit >=3, komut<=300, exit int", k_ok); chk("her kanit komutu md'de geciyor", k_ok and isinstance(md_text, str) and all(e["komut"] in md_text for e in kn)); chk("kanit exit'leri 0 (aksi halde YUKSEK=0 iddiasi tutarsiz)", k_ok and all(e["exit"] == 0 for e in kn))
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
        chk("reviewed_sha HEAD'in atasi (bayatlik yok)", rc3 == 0); chk("reviewed_sha == HEAD (review sonrasi kod degismemis)", rc2 == 0 and head == sha)
    else: chk("reviewed_sha git dogrulamasi (sha gecersiz)", False)
    rc4, _ = git(root, "merge-base", "--is-ancestor", "origin/master", "HEAD")
    chk("dal guncel: origin/master HEAD'in atasi (kapi da bunu olcer, erken uyar)", rc4 == 0)
    return ok
def staged_differs(root, rel):
    rc, out = git(root, "ls-files", "--stage", "--", rel)
    if rc != 0: return None
    if not out.strip(): return False
    rc2, raw = git_bytes(root, "cat-file", "blob", ":" + rel)
    if rc2 != 0: return None
    try: work = lf_bytes(os.path.join(root, rel))
    except OSError: return None
    return raw.replace(b"\r\n", b"\n") != work
def scaffold(decision, sha, cmds, builder="devin-local", builder_model="devin-local (UNVERIFIED)"):
    lst = "\n".join("- `%s`" % c for c in cmds)
    return ("# %s BAGIMSIZ REVIEW\n\nReviewer: human - Builder: %s\nbuilder_model: %s\nreviewer_model: human\n"
            "reviewed_sha: %s\nTarih: (tarihi yaz)\n\nNOT: review_prep untrusted kodu CALISTIRMAZ; kanit exit kodlari bagimsiz reviewerin dogruladigi CI/manual gozlemdir.\n\n## Ne inceledim\n\n%s\n"
            "(Bu bolumu kendi gozlemlerinle doldur: neye baktin, ne gordun.)\n\n"
            "## Kanit komutlari (review json ile birebir)\n\n%s\n\n## Bulgular\n\n%s\n"
            "YUKSEK: ?\nORTA: ?\nDUSUK: ?\n\n## Hukum\n\n(merge edilebilir mi? kendi cumlenle.)\n"
            % (decision, builder, builder_model, sha, TODO_MARK, lst, TODO_MARK))
def cmd_prepare(decision, force=False, builder="devin-local", builder_model="devin-local (UNVERIFIED)", extra_kanit=None):
    root = ROOT
    if not utf8_ok(builder, builder_model): print("FAIL: builder/model kimliginde gecersiz unicode (surrogate) — kontrollu ret"); return 1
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
        rb, base_sha = git(root, "rev-parse", "origin/master")
        if rb != 0 or not SHA_RE.match(base_sha): print("BLOCKED: origin/master base_sha guvenilir cozulemedi"); return 1
        cmds = derive_kanit(root, sha=sha, extra=extra_kanit, base=base_sha)
        if cmds is None: print("BLOCKED: kanit kapsami git hatasi nedeniyle guvenilir belirlenemedi"); return 1
        os.makedirs(os.path.dirname(md_path), exist_ok=True)
        atomic_write(md_path, scaffold(decision, sha, cmds, builder, builder_model).replace("\r\n", "\n").encode("utf-8"))
        print("hazirlandi: %s\nSIMDI INSAN: TODO'lari doldur, YUKSEK/ORTA/DUSUK sayilarini yaz, sonra --finalize %s" % (md_path, decision))
        return 0
def cmd_finalize(decision, reviewer="human", builder="devin-local", builder_model="devin-local (UNVERIFIED)", extra_kanit=None, kanit_file=None):
    root = ROOT
    if not utf8_ok(reviewer, builder, builder_model): print("FAIL: reviewer/builder/model kimliginde gecersiz unicode (surrogate) — kontrollu ret"); return 1
    with Lock(root) as lk:
        if lk is False: return 1
        rel_md = BRIEFS + "%s_INDEPENDENT_REVIEW.md" % decision
        md_path, js_path = os.path.join(root, rel_md), os.path.join(root, QAREP + "%s-review.json" % decision)
        if not os.path.exists(md_path): print("FAIL: review md yok — once --prepare + insan hukmu"); return 1
        raw = open(md_path, "rb").read()
        if raw.startswith(BOM): print("FAIL: dosya BOM'lu — BOM'suz UTF-8 kaydet"); return 1
        lf_raw = raw.replace(b"\r\n", b"\n")
        md_text = lf_raw.decode("utf-8", "replace")
        if b"\r\n" in raw: print("FAIL: review raporu CRLF iceriyor — ci_gate bayt-hash ile uyum icin once LF olarak yeniden kaydet"); return 1
        if staged_differs(root, rel_md) is not False:
            print("FAIL: staged durumu belirsiz veya worktree'den farkli — fail-closed duruldu"); return 1
        fnd = parse_findings(md_text)
        if fnd is None: print("FAIL: 'YUKSEK: n', 'ORTA: n', 'DUSUK: n' satirlari her biri tam bir kez olmali"); return 1
        if fnd["yuksek"] > 0: print("FAIL: raporda YUKSEK=%d bulgu var — onay kaydi uretilmez" % fnd["yuksek"]); return 1
        rc, sha = git(root, "rev-parse", "HEAD")
        if rc != 0 or not SHA_RE.match(sha): print("FAIL: HEAD sha cozulemedi"); return 1
        rb, base_sha = git(root, "rev-parse", "origin/master")
        if rb != 0 or not SHA_RE.match(base_sha): print("BLOCKED: origin/master base_sha guvenilir cozulemedi"); return 1
        expected = derive_kanit(root, sha=sha, extra=extra_kanit, base=base_sha)
        if expected is None: print("BLOCKED: kanit kapsami git hatasi nedeniyle guvenilir belirlenemedi"); return 1
        kanit, why = external_kanit(kanit_file, expected, sha, base_sha)
        if kanit is None:
            print("FAIL/NOT_RUN: guvenilmeyen kod execution kapali (%s); statik kanit paketi gecersiz/yok: %s" % (EXECUTION_DISABLED_REASON, why)); return 1
        if len(kanit) < 3:
            print("FAIL: kanit komutu <3 — sahte komut uretmem; --kanit='python tools/<mod>.py --self-test' ekle. Mevcut: " + str([k["komut"] for k in kanit]))
            return 1
        rv = {"decision_id": decision, "reviewed_sha": sha, "yuksek": fnd["yuksek"], "orta": fnd["orta"], "dusuk": fnd["dusuk"], "reviewer": reviewer, "builder": builder, "session_url": "", "report_sha256": hashlib.sha256(raw).hexdigest(), "builder_model": builder_model, "reviewer_model": "human" if reviewer == "human" else reviewer, "kanit": kanit, "kanit_yurutme": EXECUTION_DISABLED_REASON}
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
        print("UYARI: kanit kayitlari dogrulanmamis harici beyandir — reviewer komutlarin sonucunu KENDI gozuyle dogrulamadan imza GECERSIZDIR")
        os.makedirs(os.path.dirname(js_path), exist_ok=True)
        atomic_write(js_path, new)
        print("yazildi: %s\nONEMLI: kayit yalniz INSAN reviewer calistirdiysa gecerlidir; git add+commit+push insanda." % js_path)
        return 0
def self_test():
    ok = []
    def chk(name, cond): ok.append((name, bool(cond)))
    reg = {"human": {"kimlik": "human", "url_tipi": "bos_ya_da_https", "kritik": True}, "devin-separate-session": {"kimlik": "devin-separate-session", "url_tipi": "devin_session", "kritik": False}}; sha = "a" * 40; base = "b" * 40
    cmds = [DIFFCHECK, "python tools/x.py --self-test", "python tools/y.py --self-test"]; md_good = ("human\nbuilder_model: devin-local (UNVERIFIED)\nreviewer_model: human\nreviewed_sha: " + sha + "\n"
               + "\n".join("`%s`" % c for c in cmds) + "\nhukum: merge edilebilir, kendi gozumle inceledim." + "x" * 50)
    rv_good = {"decision_id": "D-201", "reviewed_sha": sha, "yuksek": 0, "reviewer": "human", "builder": "devin-local", "session_url": "", "builder_model": "devin-local (UNVERIFIED)", "reviewer_model": "human", "kanit": [{"komut": c, "exit": 0} for c in cmds]}
    def fails(res): return {n for n, c in res if not c}
    chk("T1 pozitif: gecerli md+json tum saf kontrollerden gecer", fails(validate_docs(md_good, rv_good, reg, "D-201")) == set()); chk("T2 negatif: TODO isareti duruyorsa FAIL", "insan hukmu yazilmis (TODO isareti yok)" in fails(validate_docs(md_good + TODO_MARK, rv_good, reg, "D-201")))
    chk("T3 negatif: yanlis decision_id FAIL", any("decision_id" in n for n in fails(validate_docs(md_good, dict(rv_good, decision_id="D-999"), reg, "D-201")))); chk("T4 negatif: yuksek float FAIL", any("yuksek" in n for n in fails(validate_docs(md_good, dict(rv_good, yuksek=0.0), reg, "D-201"))))
    chk("T5 negatif: defterde olmayan reviewer FAIL", any("defterde" in n for n in fails(validate_docs(md_good, dict(rv_good, reviewer="sahte-ajan"), reg, "D-201")))); chk("T6 negatif: builder reviewer alt-kimligi FAIL", any("alt-kimlik" in n for n in fails(validate_docs(md_good, dict(rv_good, builder="human-sub"), reg, "D-201"))))
    bad = dict(rv_good); del bad["builder_model"]
    chk("T7 negatif: eksik alan (builder_model) FAIL", len(fails(validate_docs(md_good, bad, reg, "D-201"))) >= 1); chk("T8 negatif: md sha icermiyorsa FAIL", any("metin iceriyor" in n for n in fails(validate_docs(md_good.replace(sha, ""), rv_good, reg, "D-201"))))
    chk("T9 negatif: kanit <3 FAIL", any("kanit" in n for n in fails(validate_docs(md_good, dict(rv_good, kanit=rv_good["kanit"][:2]), reg, "D-201"))))
    bad_k = [dict(e) for e in rv_good["kanit"]]; bad_k[0]["exit"] = 1
    chk("T10 negatif: kanit exit!=0 FAIL (test kirmiziysa review tutarsiz)", any("tutarsiz" in n for n in fails(validate_docs(md_good, dict(rv_good, kanit=bad_k), reg, "D-201")))); chk("T11 negatif: kanit komutu md'de yoksa FAIL", any("md'de geciyor" in n for n in fails(validate_docs(md_good.replace("`python tools/x.py --self-test`", ""), rv_good, reg, "D-201"))))
    tmp = tempfile.mkdtemp(dir=ROOT)
    try:
        p1, p2 = os.path.join(tmp, "a.md"), os.path.join(tmp, "b.md"); open(p1, "wb").write(b"satir1\nsatir2\n"); open(p2, "wb").write(b"satir1\r\nsatir2\r\n")
        chk("T12 CRLF/LF ayni icerik ayni blob hash (git semantigi)", blob_sha256(p1) == blob_sha256(p2)); chk("T13 hash farkli icerikte farkli", blob_sha256(p1) != hashlib.sha256(b"farkli").hexdigest())
        r1 = os.path.join(tmp, "repo with space"); os.makedirs(os.path.join(r1, "tools"))
        g = lambda *a: git_bytes(r1, *a)[0]
        chk("T14 gecici repo kurulur", g("init", "-q") == 0 and g("config", "user.email", "t@t") == 0 and g("config", "user.name", "t") == 0)
        open(os.path.join(r1, "tools", "ok_mod.py"), "wb").write(b"import sys\nsys.exit(0)\n"); open(os.path.join(r1, "tools", "slow_mod.py"), "wb").write(b"import time\ntime.sleep(5)\n")
        os.makedirs(os.path.join(r1, "scripts")); os.makedirs(os.path.join(r1, os.path.dirname(REGISTRY)))
        open(os.path.join(r1, PROTECTED), "w").write("tools/**\n"); open(os.path.join(r1, REGISTRY), "w").write(json.dumps({"version": 1, "reviewers": [{"kimlik": "human", "url_tipi": "bos_ya_da_https", "kritik": True}]}))
        g("add", "."); g("commit", "-qm", "init"); g("update-ref", "refs/remotes/origin/master", "HEAD")
        chk("T15 negatif: yanlis dal validate_git FAIL", any("uyumlu" in n for n in fails(validate_git(r1, {"reviewed_sha": sha}, "D-201")))); chk("T16 negatif: url_tipi ihlali FAIL", any("session_url" in n for n in fails(validate_docs(md_good, dict(rv_good, session_url="http://x"), reg, "D-201"))))
        tp = os.path.join(tmp, "aw.txt"); atomic_write(tp, b"atomik-icerik")
        chk("T17 pozitif: atomic_write icerik dogru + temp kalintisi yok", open(tp, "rb").read() == b"atomik-icerik" and not any(f.startswith(".rp_tmp_") for f in os.listdir(tmp))); chk("T18 pozitif: kanit whitelist guvenli komutlari kabul", kanit_allowed(DIFFCHECK) and kanit_allowed("python tools/fleet.py --self-test"))
        chk("T19 negatif: kanit whitelist keyfi komutu ret", not kanit_allowed("rm -rf /") and not kanit_allowed("python tools/x.py") and not kanit_allowed("git push")); lk1, lk2 = Lock(tmp), Lock(tmp); acquired = lk1.__enter__()
        with contextlib.redirect_stdout(io.StringIO()): second = lk2.__enter__()
        chk("T20 negatif: kilit varken ikinci acquire FAIL (paralel finalize yarismasi)", acquired is True and second is False)
        lk1.__exit__(); lk3 = Lock(tmp); chk("T21 pozitif: kilit birakilinca yeniden alinabilir", lk3.__enter__() is True); lk3.__exit__()
        open(os.path.join(r1, "m.md"), "wb").write(b"v1\n"); g("add", "m.md"); open(os.path.join(r1, "m.md"), "wb").write(b"v2-degisti\n")
        chk("T22 negatif: staged!=worktree tespit edilir", staged_differs(r1, "m.md") is True)
        g("add", "m.md"); chk("T23 pozitif: staged==worktree fark yok", staged_differs(r1, "m.md") is False)
        chk("T24 pozitif: hic staged olmayan dosya False (normal akis)", staged_differs(r1, "yok.md") is False); chk("T25 BOM sabiti UTF-8 BOM baytlari", BOM == b"\xef\xbb\xbf"); chk("T26 negatif: reviewer varsayilan degil, registry-disi isim validate_docs'ta FAIL", any("defterde" in n for n in fails(validate_docs(md_good, dict(rv_good, reviewer="x"), reg, "D-201"))))
        lkA, lkB, lkC = Lock(r1), Lock(r1), Lock(r1); a = lkA.__enter__()
        with contextlib.redirect_stdout(io.StringIO()): b = lkB.__enter__()
        lkB.__exit__()
        with contextlib.redirect_stdout(io.StringIO()): c = lkC.__enter__()
        chk("T27 kilit sahipligi: basarisiz acquire sahibin kilidini SILMEZ, ucuncu de alamaz", a is True and b is False and c is False and os.path.exists(lkA.path))
        lkA.__exit__(); lkD = Lock(r1); chk("T28 sahip birakinca yeni acquire alabilir (yalniz sahip release eder)", lkD.__enter__() is True); lkD.__exit__()
        lkE = Lock(r1); lkE.__enter__(); open(lkE.path, "wb").write(b"baskasinin-tokeni"); lkE.__exit__()
        chk("T29 sahiplik degismisse eski surec yeni sahibin kilidini silemez", os.path.exists(lkE.path))
        try: os.unlink(lkE.path)
        except OSError: pass
        md_fnd = md_good + "\nYUKSEK: 0\nORTA: 1\nDUSUK: 2\n"; chk("T30 pozitif: bulgu sayilari rapordan parse edilir (hardcode sifir yok)", parse_findings(md_fnd) == {"yuksek": 0, "orta": 1, "dusuk": 2}); chk("T31 negatif: bulgu satiri eksik/duplike ise parse None (fail-closed)", parse_findings(md_good) is None and parse_findings(md_fnd + "YUKSEK: 0\n") is None)
        chk("T32 negatif: insan YUKSEK: 2 yazdiysa sifirlanamaz — parse gercegi korur", parse_findings(md_good + "\nYUKSEK: 2\nORTA: 0\nDUSUK: 0\n")["yuksek"] == 2)
        fx = os.path.join(tmp, "fixture_tools"); os.makedirs(fx); open(os.path.join(fx, "office_stream.py"), "w").write("# fixture\n"); open(os.path.join(fx, "office_stream_extra.py"), "w").write("# fixture\n"); open(os.path.join(fx, "office_bridge.py"), "w").write("import office_stream, office_stream_extra\n")
        chk("T33 pozitif: tool_imports sentetik fixture coklu-import bagimliligini bulur", all(x in tool_imports(os.path.join(fx, "office_bridge.py")) for x in ("office_stream", "office_stream_extra")))
        nr = run_kanit(["python tools/ok_mod.py --self-test"], r1)
        chk("T34 F01: execution kapali — guvenilir fixture bile calistirilmaz, NOT_RUN", nr == [{"komut": "python tools/ok_mod.py --self-test", "exit": NOT_RUN, "durum": "NOT_RUN", "neden": EXECUTION_DISABLED_REASON}])
        chk("T35 F02: whitelist disi --kanit reddedilir; execution kapali modda bile komut shape dogrulanir", run_kanit(["python tools/yok_mod.py --self-test", "python -c 1"], r1)[1] == {"komut": "python -c 1", "exit": -2, "durum": "REJECTED"})
        sc = scaffold("D-201", sha, cmds, builder="deepseek", builder_model="deepseek-r1")
        chk("T36 F03: scaffold '?' iken None, insan '0' yazinca round-trip gecer", parse_findings(sc) is None and parse_findings(sc.replace("?", "0")) == {"yuksek": 0, "orta": 0, "dusuk": 0})
        rv_nk = dict(rv_good, reviewer="devin-separate-session", reviewer_model="devin-separate-session", session_url="https://app.devin.ai/sessions/1")
        chk("T37 F04: korunan yolda kritik=False reviewer FAIL, kritik=False bayragiyla gecer", any("kritik=True" in n for n in fails(validate_docs(md_good.replace("human", "devin-separate-session"), rv_nk, reg, "D-201", critical=True))) and not any("kritik=True" in n for n in fails(validate_docs(md_good.replace("human", "devin-separate-session"), rv_nk, reg, "D-201", critical=False))))
        chk("T38 F04: scaffold ozel builder kimligini yansitir", "Builder: deepseek" in sc and "builder_model: deepseek-r1" in sc); chk("T39 F06: safe_rel path traversal reddeder", not safe_rel("../x.py") and not safe_rel("/etc/passwd") and not safe_rel("a\\b.py") and safe_rel("tools/x.py"))
        chk("T40 R09/R10: git index veya coverage komutu hatasi None/BLOCKED ayrimi", staged_differs(os.path.join(tmp, "not-a-repo"), "x") is None and derive_kanit(os.path.join(tmp, "not-a-repo"), sha) is None)
        canary_out = os.path.join(r1, "canary_executed"); open(os.path.join(r1, "tools", "canary_mod.py"), "w").write("open(r'%s','w').write('x')\n" % canary_out)
        run_kanit(["python tools/canary_mod.py --self-test"], r1)
        chk("T41 execution kapali: canary self-test dosyasi calistirilmaz (side-effect yok)", not os.path.exists(canary_out))
        os.environ["RP_CANARY_SECRET"] = "sentetik-canary"
        chk("T42 environment canary parent'ten child env'e tasinmaz", "RP_CANARY_SECRET" not in child_env() and "AWS_SECRET_ACCESS_KEY" not in child_env())
        os.environ.pop("RP_CANARY_SECRET", None)
        chk("T43 git executable sabit/absolutedir; PATH belirsizligi kullanilmaz", GIT_EXE is not None and os.path.isabs(GIT_EXE)); chk("T58 R11 git config isolation: HOME/global config aktarilmaz", "HOME" not in child_env() and child_env().get("GIT_CONFIG_GLOBAL") == os.devnull and child_env().get("GIT_CONFIG_SYSTEM") == os.devnull)
        lkS = Lock(r1); os.makedirs(os.path.dirname(lkS.path), exist_ok=True); open(lkS.path, "wb").write(b"stale-or-foreign")
        with contextlib.redirect_stdout(io.StringIO()): st_acq = lkS.__enter__()
        chk("T44 stale/foreign lock: acik BLOCKED, otomatik silme yok", st_acq is False and lkS.reason == "lock_exists_manual_recovery_required" and os.path.exists(lkS.path))
        try: os.unlink(lkS.path)
        except OSError: pass
        evp = os.path.join(tmp, "evidence.json")
        def evdoc(entries, reviewed=sha, bsha=base, runid="run-1", prov="reviewer inspected run logs"):
            d = {"version": 1, "source": "external-ci", "provenance": prov, "reviewed_sha": reviewed, "base_sha": bsha, "run_id": runid, "entries": entries}
            d["kanit_sha256"] = hashlib.sha256(json.dumps({k: d[k] for k in ("source", "provenance", "reviewed_sha", "base_sha", "run_id", "entries")}, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest(); return d
        def evwrite(d): atomic_write(evp, json.dumps(d).encode()); return external_kanit(evp, cmds, sha, base)
        ev_good = evdoc([{"komut": c, "exit": 0} for c in cmds]); ent, err = evwrite(ev_good); chk("T45 commit-bound external evidence exact coverage kabul", err is None and len(ent) == 3 and all(x["durum"] == "EXTERNAL_STATIC_EVIDENCE" for x in ent)); chk("T46 evidence dosyasi yoksa execution kapali finalize girdisi ret", external_kanit(None, cmds, sha, base)[1] == "execution_disabled_external_evidence_required"); chk("T47 evidence coverage eksikse ret", evwrite(evdoc(ev_good["entries"][:-1]))[1] == "evidence_command_coverage_mismatch")
        chk("T48 bilinmeyen executable/arguman evidence'da reddedilir", evwrite(evdoc(ev_good["entries"] + [{"komut": "python -c 1", "exit": 0}]))[1] == "evidence_command_not_allowed"); chk("T49 review_prep local execution iddiasi tasiyan evidence reddedilir", evwrite(evdoc([dict(x, yurutme="review_prep_local") for x in ev_good["entries"]]))[1] == "local_execution_claim_rejected")
        chk("T50 exit bool/gecersiz evidence schema ret", evwrite(evdoc([dict(ev_good["entries"][0], exit=True)] + ev_good["entries"][1:]))[1] == "evidence_entry_schema"); chk("T53/T54 version bool ve bilinmeyen top-level alan strict-schema ret", evwrite(dict(ev_good, version=True))[1] == "evidence_schema" and evwrite(dict(ev_good, bilinmeyen=1))[1] == "evidence_schema")
        chk("T59 bilinmeyen entry alani strict-schema ret", evwrite(evdoc([dict(ev_good["entries"][0], bilinmeyen=1)] + ev_good["entries"][1:]))[1] == "evidence_entry_schema"); dup = json.dumps(ev_good); atomic_write(evp, (dup[:1] + '"version":1,' + dup[1:]).encode()); chk("T55 duplicate JSON key reddedilir", load_external_kanit(evp)[1] in ("evidence_unreadable", "evidence_schema")); chk("T56/T57 evidence commit veya kanit hash uyuşmazsa ret", evwrite(evdoc(ev_good["entries"], reviewed="c" * 40))[1] == "evidence_commit_mismatch" and evwrite(dict(ev_good, kanit_sha256="0" * 64))[1] == "evidence_hash_mismatch")
        lp = os.path.join(tmp, "evidence_link.json"); fp = os.path.join(tmp, "evidence_fifo"); dev = "NUL" if os.name == "nt" else os.devnull
        try: os.symlink(evp, lp); link_err = load_external_kanit(lp)[1]
        except (OSError, NotImplementedError): link_err = "NOT_RUN"
        fifo_err = "NOT_RUN"
        if hasattr(os, "mkfifo"):
            try: os.mkfifo(fp); probe = "import sys;sys.path.insert(0,%r);import review_prep as rp;print(rp.load_external_kanit(%r)[1]);lk=rp.Lock(%r);lk.owned=True;lk.path=%r;rp.Lock.__exit__(lk);print(\"lock_exit_done\")" % (HERE, fp, tmp, fp); fifo_rc, fifo_out = run_bounded([sys.executable, "-c", probe], timeout=4); fifo_err = "evidence_not_regular_file" if b"evidence_not_regular_file" in fifo_out and b"lock_exit_done" in fifo_out else "FAIL"
            except (OSError, NotImplementedError): fifo_err = "FAIL"
        chk("T51 ozel dosya yolu fail-closed (os.name=%s; olculen aygit=%s link=%s fifo=%s; fifo POSIX yoksa NOT_RUN)" % (os.name, dev, link_err, fifo_err), load_external_kanit(dev)[1] == "evidence_not_regular_file" and link_err in ("evidence_not_regular_file", "NOT_RUN") and fifo_err in ("evidence_not_regular_file", "NOT_RUN")); chk("T52 lock kullaniciya ayrilmis state dizininde (paylasilan temp root degil)", "agent_os" in Lock(r1).path and "review_prep_locks" in Lock(r1).path)
        g("checkout", "-qb", "d-201-test"); g("reset", "-q"); root0 = is_critical_pr(r1, "D-201"); open(os.path.join(r1, "launcher"), "w").write("x\n"); g("add", "launcher"); g("commit", "-qm", "root-file"); root1 = is_critical_pr(r1, "D-201"); open(os.path.join(r1, "tools", "ok_mod.py"), "w").write("import slow_mod\n"); open(os.path.join(r1, "tools", "slow_mod.py"), "w").write("import canary_mod, extra_mod\n"); open(os.path.join(r1, "tools", "canary_mod.py"), "w").write("# c\n"); open(os.path.join(r1, "tools", "extra_mod.py"), "w").write("# e\n"); g("add", "tools/ok_mod.py", "tools/slow_mod.py", "tools/canary_mod.py", "tools/extra_mod.py"); g("commit", "-qm", "dep-chain"); trans_cmds = derive_kanit(r1); open(os.path.join(r1, "tools", "kévil.py"), "w").write("# x\n"); g("add", "tools/kévil.py"); g("commit", "-qm", "unicode-yol")
        chk("T60 R12: unicode yol korunan siniflandirmadan kacmaz (git -z parse)", is_critical_pr(r1, "D-201") is True); open(os.path.join(r1, REGISTRY), "w").write(json.dumps({"version": 1, "reviewers": [{"kimlik": "human", "kritik": False}]}))
        chk("T67 D1: kok-dizin non-md degisimi ci_gate root-rule parity ile kritik sayilir", root0 is False and root1 is True); chk("T68 D2: kanit bagimliliklari transitif+coklu-import kapanir (ok_mod->slow_mod->canary_mod/extra_mod)", bool(trans_cmds) and all("python tools/%s.py --self-test" % x in trans_cmds for x in ("ok_mod", "slow_mod", "canary_mod", "extra_mod"))); chk("T61 R13: registry TRUST/origin/master'dan okunur (worktree tahribi yansimaz)", registry(r1)["human"]["kritik"] is True)
        old_root = globals()["ROOT"]; globals()["ROOT"] = r1
        with contextlib.redirect_stdout(io.StringIO()):
            try: r62, exc62 = cmd_prepare("D-201", builder_model="m\udcffx"), False
            except UnicodeEncodeError: r62, exc62 = 1, True
            finally: globals()["ROOT"] = old_root
        chk("T62 R14: surrogate builder-model kontrollu ret (traceback/cokme yok)", r62 == 1 and not exc62)
        chk("T63 R15: unicode tools/*.py kanit kapsami sessiz atlanmaz — derive_kanit fail-closed None", derive_kanit(r1) is None)
        bad_sur = json.dumps(ev_good).replace('"komut": "git diff', '"komut": "\\udcffgit diff', 1); atomic_write(evp, bad_sur.encode())
        with contextlib.redirect_stdout(io.StringIO()):
            try: r64, exc64 = external_kanit(evp, cmds, sha, base), False
            except UnicodeEncodeError: r64, exc64 = (None, "crash"), True
        chk("T64 R16: evidence nested escaped surrogate kontrollu ret (canonical encode cokme yok)", exc64 is False and r64[0] is None and r64[1] == "evidence_schema"); bf69 = os.path.join(tmp, "dir-degil"); open(bf69, "w").write("x"); ev69 = {k: os.environ.get(k) for k in ("XDG_RUNTIME_DIR", "LOCALAPPDATA")}; os.environ.update({"XDG_RUNTIME_DIR": bf69, "LOCALAPPDATA": bf69})
        try:
            try: lk69 = Lock(r1); acq69, exc69 = lk69.__enter__(), False
            except OSError: lk69, acq69, exc69 = None, None, True
        finally: [os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v) for k, v in ev69.items()]
        chk("T69 B-4: lock_dir olusturma hatasi kontrollu durma — traceback yok, False + lock_dir_unavailable", not exc69 and acq69 is False and lk69.reason == "lock_dir_unavailable"); chk("T65/T66 Y1: numerik run_id provenance run-URL baglantisiz ret + kayitlar beyan/dogrulama ayrimi tasir", evwrite(evdoc(ev_good["entries"], runid="12345", prov="baglantisiz iddia"))[1] == "evidence_run_binding" and evwrite(evdoc(ev_good["entries"], runid="12345", prov="https://github.com/o/r/actions/runs/12345"))[1] is None and all(x.get("dogrulama") == "dogrulanmamis_harici_beyan" for x in ent))
    finally: shutil.rmtree(tmp, ignore_errors=True)
    for name, passed in ok: print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(x for _, x in ok) else 1
def main(argv):
    if "--self-test" in argv: return self_test()
    dec, rev, bld, bmod, extra, kfile = None, "human", "devin-local", "devin-local (UNVERIFIED)", [], None
    for a in argv:
        if re.fullmatch(r"D-\d{3}", a): dec = a
        elif a.startswith("--reviewer="): rev = a.split("=", 1)[1]
        elif a.startswith("--builder="): bld = a.split("=", 1)[1]
        elif a.startswith("--builder-model="): bmod = a.split("=", 1)[1]
        elif a.startswith("--kanit="): extra.append(a.split("=", 1)[1])
        elif a.startswith("--kanit-file="): kfile = a.split("=", 1)[1]
    if "--prepare" in argv and dec: return cmd_prepare(dec, force="--force" in argv, builder=bld, builder_model=bmod, extra_kanit=extra)
    if "--finalize" in argv and dec: return cmd_finalize(dec, reviewer=rev, builder=bld, builder_model=bmod, extra_kanit=extra, kanit_file=kfile)
    print("kullanim: python tools/review_prep.py --self-test | --prepare|--finalize D-NNN [--force] [--reviewer=human] [--builder=devin-local] [--builder-model=...] [--kanit='...'] [--kanit-file=external-evidence.json]")
    return 2
if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
