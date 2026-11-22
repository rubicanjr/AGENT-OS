#!/usr/bin/env python3
"""D-139 PR karar kapisi (stdlib-only, fail-closed). ubuntu + windows CI job'larinda ve yerelde kosar.

  --from-env     CI_EVENT / CI_BASE_REF / CI_HEAD_SHA / CI_HEAD_REF ortam degiskenlerinden olcer (CI adimi)
  --event local  yerel olcum: origin/master...HEAD, dal = gecerli dal, run kontrolu atlanir
  --decision     PR'in karar numarasini (NNN) basar: dal d-NNN-ad + allowlist + -DryRun/-BaseRef destekli verifier varsa
  --frozen-only  verifier'in frozen olcumu: --allowlist <dosya> [--base <ref>] -> FROZEN_VIOLATIONS=<n>
  --emit-record  CI kanitli verify kaydi satirini log'a basar (repoya YAZMAZ)
  --self-test    repo icinde gecici git repolariyla negatif/pozitif vakalar
"""
import argparse, datetime, fnmatch, hashlib, json, os, re, shutil, stat, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH_RE = re.compile(r"^d-([0-9]{3})-[a-z0-9-]+$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
RUN_RE = re.compile(r"^https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/actions/runs/([0-9]+)$")
LOGBOOK_RE = re.compile(r"^agentos[0-9][0-9A-Za-z_.-]*\.md$")
BRIEFS = "superagent/03_briefs/"
QA = "superagent/04_docs_memory_context/qa_reports/"
LOG = "superagent/00_charter/DECISION_LOG.md"
JOURNAL = "office_events.jsonl"
PROTECTED = "scripts/ci_protected_paths.txt"
REGRESSION = "scripts/ci_regression.txt"
TEMPLATE = "scripts/office_verifier_d139.ps1"
WORKFLOW = ".github/workflows/verify.yml"
VFIELDS = ("decision_id", "verdict", "frozen_violations", "builder_actor", "verifier_actor", "verified_at", "checks")


class R:
    def __init__(self, quiet=False):
        self.fail, self.lines, self.quiet = 0, [], quiet

    def say(self, line):
        self.lines.append(line)
        if not self.quiet: print(line, flush=True)

    def chk(self, name, ok):
        self.say(("[OK]   " if ok else "[FAIL] ") + name)
        if not ok: self.fail = 1
        return bool(ok)


def git(root, *a):
    p = subprocess.run(["git", "-C", root, "-c", "core.quotepath=off"] + list(a),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout


def show(root, ref, path):
    rc, out = git(root, "show", "%s:%s" % (ref, path))
    return out if rc == 0 else None


def blob(root, ref, path):
    rc, out = git(root, "rev-parse", "--verify", "--quiet", "%s:%s" % (ref, path))
    return out.decode().strip() if rc == 0 else None


def resolve(root, ref):
    if not ref or ref.startswith("-"): return None
    rc, out = git(root, "rev-parse", "--verify", "--quiet", ref + "^{commit}")
    return out.decode().strip() if rc == 0 else None


def names(root, spec):
    rc, out = git(root, "diff", "--name-only", "--no-renames", "-z", spec, "--")
    if rc != 0: return None
    return [x for x in out.decode("utf-8", "replace").split("\0") if x]


def worktree_names(root):
    rc, out = git(root, "status", "--porcelain", "--untracked-files=all", "--no-renames", "-z")
    if rc != 0: return None
    return [x[3:] for x in out.decode("utf-8", "replace").split("\0") if len(x) > 3]


def is_ancestor(root, a, b): return git(root, "merge-base", "--is-ancestor", a, b)[0] == 0


def append_only(root, base, head, path):
    b, h = show(root, base, path), show(root, head, path)
    if h is None: return False
    return b is None or h.startswith(b)


def lines_of(raw):
    out = []
    for ln in (raw or b"").decode("utf-8-sig", "replace").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#"): out.append(ln)
    return out


def pmatch(path, pats):
    for p in pats:
        if p.endswith("/**"):
            if path.startswith(p[:-2]): return True
        elif fnmatch.fnmatchcase(path, p): return True
    return False


def closing(num):
    d = "D-%s" % num
    return {BRIEFS + d + "_REPORT.md", BRIEFS + d + "_INDEPENDENT_REVIEW.md", QA + d + ".json",
            QA + d + "-verify.jsonl", QA + d + "-review.json", LOG}


def is_closing(path, num): return path in closing(num) or bool(LOGBOOK_RE.match(path))


def rec_hash(rec):
    body = {k: v for k, v in rec.items() if k != "record_sha256"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def regression(raw):
    """'modul [asgari_OK]' satirlari -> {modul: asgari}"""
    out = {}
    for ln in lines_of(raw):
        parts = ln.split()
        out[parts[0]] = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
    return out


def decision_of(root, head, branch):
    """(num, allowlist_raw, verifier_raw); karar yoksa num=''."""
    m = BRANCH_RE.match(branch or "")
    if not m: return "", None, None
    num = m.group(1)
    return num, show(root, head, BRIEFS + "D-%s_allowlist.json" % num), show(root, head, "scripts/office_verifier_d%s.ps1" % num)


def verifier_ok(raw):
    s = (raw or b"").decode("utf-8-sig", "replace")
    return "[switch]$DryRun" in s and "$BaseRef" in s


def frozen_violations(root, base, head, changed, unfrozen, num, worktree=False):
    uf = set(x for x in unfrozen if isinstance(x, str))
    own = QA + "D-%s-verify.jsonl" % num
    viol = []
    for p in changed:
        if p == JOURNAL:
            if not worktree: viol.append((p, "journal PR icinde degisemez"))
        elif p.endswith("-verify.jsonl"):
            if p != own: viol.append((p, "baska kararin ya da dizinin verify kaydi"))
            elif not worktree and not append_only(root, base, head, p): viol.append((p, "verify kaydi append-only degil"))
        elif p not in uf:
            viol.append((p, "unfrozen listesinde yok"))
    return viol


def contributed(root, base, since, head, num):
    """since..head arasinda degisen, kapanis yolu OLMAYAN ve PR'in katkisi olan yollar (None = olculemedi)."""
    after = names(root, since + ".." + head)
    if after is None: return None
    out = []
    for p in after:
        if blob(root, head, p) == blob(root, base, p): continue
        # DECISION_LOG yalniz EKLEME ise kapanis yoludur; eski satirin yeniden yazilmasi incelenmis sayilmaz.
        if is_closing(p, num) and (p != LOG or append_only(root, since, head, p)): continue
        out.append(p)
    return out


def gh_run(repo, run_id):
    try:
        p = subprocess.run(["gh", "api", "repos/%s/actions/runs/%s" % (repo, run_id)],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        if p.returncode != 0: return None
        return json.loads(p.stdout.decode("utf-8", "replace"))
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def check_record(r, root, base, head, num, line, run_check):
    try: rec = json.loads(line)
    except ValueError: rec = None
    if not r.chk("verify kaydi JSON nesnesi", isinstance(rec, dict)): return
    miss = [k for k in VFIELDS if k not in rec]
    if not r.chk("verify kaydi alanlari tam (eksik=%s)" % ",".join(miss), not miss): return
    r.chk("verify kaydi decision_id=D-%s" % num, rec["decision_id"] == "D-" + num)
    if rec["verdict"] != "PASS":
        r.say("[OK]   verify kaydi verdict=%s (PASS disi kayit her zaman eklenebilir; gate'i kapatir)" % rec["verdict"])
        return
    if not r.chk("PR icinde PASS kaydi yalniz CI kanitli olabilir (verifier_actor=github-actions)",
                 rec["verifier_actor"] == "github-actions"): return
    sha, tree, url = rec.get("commit_sha"), rec.get("tree_sha"), rec.get("run_url")
    ok = (isinstance(rec.get("written_by"), str) and rec.get("written_by") and isinstance(sha, str) and SHA_RE.match(sha)
          and isinstance(tree, str) and SHA_RE.match(tree) and isinstance(url, str) and RUN_RE.match(url))
    if not r.chk("CI kaydi kanit alanlari (written_by, commit_sha, tree_sha, run_url)", ok): return
    r.chk("record_sha256 kayit govdesiyle uyusuyor", rec.get("record_sha256") == rec_hash(rec))
    known = resolve(root, sha)
    if not r.chk("commit_sha repoda ve head'in atasi (%s)" % sha[:12], known == sha and is_ancestor(root, sha, head)): return
    rc, out = git(root, "rev-parse", "--verify", "--quiet", sha + "^{tree}")
    r.chk("tree_sha olculen commit'in agaci", rc == 0 and out.decode().strip() == tree)
    extra = contributed(root, base, sha, head, num)
    for p in extra or []: r.say("  olcumden sonra degisen (kapanis yolu degil): " + p)
    r.chk("olculen commit'ten sonra yalniz kapanis yollari degisti (ihlal=%s)" % ("?" if extra is None else len(extra)), extra == [])
    repo, run_id = RUN_RE.match(url).groups()
    want = os.environ.get("GITHUB_REPOSITORY", "")
    r.chk("run_url bu repoya ait (%s)" % repo, not want or repo == want)
    if run_check == "skip":
        r.say("[YEREL] run sonucu olculmedi (yalniz CI'da gh api ile olculur): " + url)
        return
    info = run_check(repo, run_id) if callable(run_check) else None
    if not r.chk("run bilgisi okundu (gh api; GH_TOKEN gerekli)", isinstance(info, dict)): return
    r.chk("run conclusion=success (olculen=%s)" % info.get("conclusion"), info.get("conclusion") == "success")
    r.chk("run head_sha = commit_sha", info.get("head_sha") == sha)
    r.chk("run workflow'u %s (olculen=%s)" % (WORKFLOW, info.get("path")), str(info.get("path", "")).split("@")[0] == WORKFLOW)


def check_review(r, root, base, head, num):
    rp = QA + "D-%s-review.json" % num
    raw = show(root, head, rp)
    if not r.chk("bagimsiz review kaydi var: %s (yoksa PR review BEKLIYOR)" % rp, raw is not None): return
    try: rv = json.loads(raw.decode("utf-8-sig"))
    except ValueError: rv = None
    if not r.chk("review kaydi JSON nesnesi", isinstance(rv, dict)): return
    r.chk("review decision_id=D-%s" % num, rv.get("decision_id") == "D-" + num)
    y = rv.get("yuksek")
    r.chk("review YUKSEK bulgu sayisi = 0 (olculen=%r)" % (y,), isinstance(y, int) and not isinstance(y, bool) and y == 0)
    r.chk("review session_url var", isinstance(rv.get("session_url"), str) and rv.get("session_url", "").startswith("https://"))
    rep = show(root, head, BRIEFS + "D-%s_INDEPENDENT_REVIEW.md" % num)
    r.chk("review raporu repoda ve report_sha256 uyusuyor (rapor filtresiz)",
          rep is not None and hashlib.sha256(rep).hexdigest() == rv.get("report_sha256"))
    sha = rv.get("reviewed_sha")
    if not r.chk("reviewed_sha 40 hane, repoda ve head'in atasi",
                 isinstance(sha, str) and bool(SHA_RE.match(sha)) and resolve(root, sha) == sha and is_ancestor(root, sha, head)): return
    extra = contributed(root, base, sha, head, num)
    for p in extra or []: r.say("  review'dan sonra degisen (kapanis yolu degil): " + p)
    r.chk("review'dan sonra yalniz kapanis yollari degisti; aksi halde DELTA REVIEW gerekli (ihlal=%s)"
          % ("?" if extra is None else len(extra)), extra == [])


def gate(root, base_ref, head_ref, branch, run_check=None, r=None):
    r = r or R()
    base, head = resolve(root, base_ref), resolve(root, head_ref)
    if not r.chk("base ve head cozuldu (%s, %s)" % (base_ref, head_ref), bool(base and head)): return r
    changed = names(root, base + "..." + head)
    if not r.chk("degisen dosyalar olculdu (--no-renames, n=%s)" % ("?" if changed is None else len(changed)), changed is not None): return r
    r.chk("dal guncel: base ucu head'in atasi (%s)" % base[:12], is_ancestor(root, base, head))
    breg, hreg = regression(show(root, base, REGRESSION)), regression(show(root, head, REGRESSION))
    weak = sorted(m for m in breg if m not in hreg or hreg[m] < breg[m])
    r.chk("regresyon listesi base'in ust kumesi, asgari OK sayilari dusmedi (zayiflayan=%s)" % ",".join(weak), not weak)

    num, al_raw, vs_raw = decision_of(root, head, branch)
    if num and al_raw is not None and vs_raw is not None:
        r.chk("D-%s base DECISION_LOG'da kayitli DEGIL (kapanmis karar yeniden kullanilamaz)" % num,
              ("| **D-%s** |" % num).encode() not in (show(root, base, LOG) or b""))
        r.chk("verifier -DryRun ve -BaseRef destekliyor (office_verifier_d%s.ps1)" % num, verifier_ok(vs_raw))
        try:
            al = json.loads(al_raw.decode("utf-8-sig"))
            al_ok = isinstance(al, dict) and al.get("decision") == "D-" + num and isinstance(al.get("unfrozen"), list)
        except ValueError:
            al, al_ok = {}, False
        r.chk("allowlist JSON gecerli, decision=D-%s" % num, al_ok)
        viol = frozen_violations(root, base, head, changed, al.get("unfrozen", []) if al_ok else [], num)
        for p, why in viol: r.say("  allowlist disi degisiklik: %s (%s)" % (p, why))
        r.chk("frozen_src_m=0: degisen her yol unfrozen'da, harf duyarli (ihlal=%d)" % len(viol), al_ok and not viol)
        vp = QA + "D-%s-verify.jsonl" % num
        if vp in changed and append_only(root, base, head, vp):
            new = (show(root, head, vp) or b"")[len(show(root, base, vp) or b""):]
            for ln in [x for x in new.decode("utf-8", "replace").splitlines() if x.strip()]:
                check_record(r, root, base, head, num, ln, run_check)
    else:
        if num: r.say("  karar D-%s icin allowlist ya da verifier yok" % num)
        num = ""
        bad = [p for p in changed if not p.endswith(".md")]
        for p in bad: r.say("  karar/allowlist olmadan degisen kod-veri: " + p)
        r.chk("karar ID'li dal + allowlist + verifier yok -> yalniz *.md degisebilir (docs-only); ihlal=%d" % len(bad), not bad)

    praw = show(root, base, PROTECTED)
    if praw is None:
        praw = show(root, head, PROTECTED)
        r.say("[BOOTSTRAP] korunan yol listesi base'de yok; head'den okundu (yalniz listeyi ilk getiren PR icin)")
    pats = lines_of(praw)
    if not r.chk("korunan yol listesi okundu (%s, desen=%d)" % (PROTECTED, len(pats)), bool(pats)): return r
    tmpl = show(root, base, TEMPLATE) or show(root, head, TEMPLATE) or b""
    touched = []
    for p in changed:
        hit = pmatch(p, pats) or (p.endswith("_allowlist.json") and blob(root, base, p) is not None)
        if hit and p == LOG and append_only(root, base, head, p): hit = False
        if hit and num and p == "scripts/office_verifier_d%s.ps1" % num and blob(root, base, p) is None:
            if (show(root, head, p) or b"").replace(("D-" + num).encode(), b"D-NNN") == tmpl.replace(b"D-139", b"D-NNN"): hit = False
        if hit: touched.append(p)
    for p in touched: r.say("[KRITIK] korunan yol degisti: " + p)
    if not touched: r.chk("korunan yola dokunulmadi (bagimsiz review zorunlu degil)", True)
    elif not num: r.chk("korunan yol yalniz karar ID'li dal + allowlist + verifier ile degisebilir", False)
    else: check_review(r, root, base, head, num)
    return r


def emit_record(root, head_ref, branch):
    head = resolve(root, head_ref)
    num, al, vs = decision_of(root, head, branch) if head else ("", None, None)
    if not (num and al is not None and verifier_ok(vs)):
        print("EMIT atlandi: karar ID'li dal + allowlist + verifier yok"); return 0
    rc, tree = git(root, "rev-parse", "--verify", "--quiet", head + "^{tree}")
    e = os.environ
    url = "%s/%s/actions/runs/%s" % (e.get("GITHUB_SERVER_URL", ""), e.get("GITHUB_REPOSITORY", ""), e.get("GITHUB_RUN_ID", ""))
    if rc != 0 or not RUN_RE.match(url):
        print("EMIT atlandi: CI ortami degil (run URL kurulamadi)"); return 0
    rec = {"decision_id": "D-" + num, "verdict": "PASS", "frozen_violations": 0, "builder_actor": "devin",
           "verifier_actor": "github-actions",
           "verified_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "checks": [{"name": "ci_job:" + e.get("GITHUB_JOB", "?"), "expected": "CI_VERIFY PASS", "actual": "CI_VERIFY PASS", "pass": True},
                      {"name": "ci_run", "expected": "conclusion=success (kayit repoya girdiginde ci_gate gh api ile olcer)", "actual": url, "pass": True}],
           "commit_sha": head, "tree_sha": tree.decode().strip(), "run_url": url,
           "written_by": "ci_gate.py --emit-record (CI log'undan kopya; repoya ekleyen BUILDER)"}
    rec["record_sha256"] = rec_hash(rec)
    print("VERIFY_RECORD_BEGIN")
    print(json.dumps(rec, ensure_ascii=False))
    print("VERIFY_RECORD_END")
    return 0


def frozen_only(root, allowlist, base_ref):
    try:
        with open(allowlist, "r", encoding="utf-8-sig") as f: al = json.load(f)
        num = re.match(r"^D-([0-9]{3})$", str(al.get("decision", ""))).group(1)
        unfrozen = al["unfrozen"]
    except (OSError, ValueError, AttributeError, KeyError, TypeError):
        print("FROZEN_ERROR allowlist okunamadi"); return 2
    if base_ref:
        base = resolve(root, base_ref)
        changed = names(root, base + "...HEAD") if base else None
        viol = frozen_violations(root, base, "HEAD", changed, unfrozen, num) if changed is not None else None
    else:
        changed = worktree_names(root)
        viol = frozen_violations(root, None, None, changed, unfrozen, num, worktree=True) if changed is not None else None
    if viol is None:
        print("FROZEN_ERROR git olcumu basarisiz"); return 2
    for p, why in viol: print("allowlist disi degisiklik: %s (%s)" % (p, why))
    print("FROZEN_VIOLATIONS=%d" % len(viol))
    return 0


def current_branch(root):
    rc, out = git(root, "rev-parse", "--abbrev-ref", "HEAD")
    return out.decode().strip() if rc == 0 else ""


def main(argv=None):
    ap = argparse.ArgumentParser(description="D-139 PR karar kapisi")
    ap.add_argument("--from-env", action="store_true"); ap.add_argument("--event", default="")
    ap.add_argument("--base", default=""); ap.add_argument("--head", default=""); ap.add_argument("--branch", default="")
    ap.add_argument("--decision", action="store_true"); ap.add_argument("--emit-record", action="store_true")
    ap.add_argument("--frozen-only", action="store_true"); ap.add_argument("--allowlist", default="")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test: return self_test()
    if a.frozen_only: return frozen_only(ROOT, a.allowlist, a.base)
    event, base, head, branch = a.event, a.base, a.head, a.branch
    if a.from_env:
        e = os.environ
        event, branch, head = e.get("CI_EVENT", ""), e.get("CI_HEAD_REF", ""), e.get("CI_HEAD_SHA", "")
        base = "origin/" + e.get("CI_BASE_REF", "") if e.get("CI_BASE_REF") else ""
    if event == "local" or (not event and not a.from_env):
        event, base, head, branch = "local", base or "origin/master", head or "HEAD", branch or current_branch(ROOT)
    if a.decision:
        num, al, vs = decision_of(ROOT, head or "HEAD", branch)
        print(num if (num and al is not None and verifier_ok(vs)) else "")
        return 0
    if a.emit_record: return emit_record(ROOT, head or "HEAD", branch)
    if event == "push":
        print("[OK]   karar kapisi: push olayi; PR kapisi merge ONCESINDE olculur (dogrudan push'u yalniz branch protection engeller)")
        print("CI_GATE PASS"); return 0
    if event not in ("pull_request", "local"):
        print("[FAIL] karar kapisi: taninmayan olay '%s' (fail-closed)" % event); print("CI_GATE FAIL"); return 1
    r = gate(ROOT, base, head, branch, run_check=("skip" if event == "local" else gh_run))
    print("CI_GATE FAIL" if r.fail else "CI_GATE PASS")
    return 1 if r.fail else 0


# ---------------------------------------------------------------- self-test
def _rm_ro(func, path, _exc):
    os.chmod(path, stat.S_IWRITE); func(path)


def _rmtree(path):
    if sys.version_info >= (3, 12): shutil.rmtree(path, onexc=_rm_ro)
    else: shutil.rmtree(path, onerror=_rm_ro)


class _Repo:
    """Repo ICINDE gecici git reposu; base commit = master."""
    VER = "param([switch]$DryRun, [string]$BaseRef = '')\n$did = 'D-NNN'\n"

    def __init__(self, tmp, name):
        self.root = os.path.join(tmp, name); os.makedirs(self.root)
        self.g("init", "-q", "-b", "master"); self.n = 0
        self.commit({LOG: "| ID | Karar |\n| **D-100** | eski | ICRA | CLOSED |\n", PROTECTED: "scripts/**\ntools/office_control.py\nsuperagent/00_charter/**\n",
                     REGRESSION: "a 3\nb 2\n", TEMPLATE: self.VER.replace("D-NNN", "D-139"),
                     "scripts/office_verifier_d100.ps1": "$did = 'D-100'\n", BRIEFS + "D-100_allowlist.json": '{"decision":"D-100","unfrozen":["tools/x.py"]}',
                     QA + "D-100-verify.jsonl": '{"verdict":"FAIL"}\n{"verdict":"PASS"}\n', JOURNAL: '{"e":1}\n',
                     "tools/x.py": "x = 1\n", "tools/office_control.py": "c = 1\n", "docs/readme.md": "# r\n"})

    def g(self, *a):
        rc, out = git(self.root, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false", *a)
        if rc != 0: raise RuntimeError("git %s -> %d" % (" ".join(a), rc))
        return out.decode().strip()

    def commit(self, files):
        for p, c in files.items():
            full = os.path.join(self.root, *p.split("/"))
            if c is None: os.remove(full); continue
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "wb") as f: f.write(c if isinstance(c, bytes) else c.encode("utf-8"))
        self.g("add", "-A"); self.n += 1; self.g("commit", "-q", "-m", "c%d" % self.n)
        return self.g("rev-parse", "HEAD")

    def branch(self, name): self.g("checkout", "-q", "-b", name, "master")

    def run(self, branch, run_check=None):
        return gate(self.root, "master", "HEAD", branch, run_check=run_check, r=R(quiet=True))

    def decision(self, num, unfrozen, verifier=None):
        files = {BRIEFS + "D-%s_allowlist.json" % num: json.dumps({"decision": "D-" + num, "unfrozen": unfrozen}),
                 "scripts/office_verifier_d%s.ps1" % num: verifier or self.VER.replace("D-NNN", "D-" + num)}
        return files


def self_test():
    tmp = tempfile.mkdtemp(prefix="_gate_tmp_", dir=ROOT)
    res = []
    ci_repo = os.environ.pop("GITHUB_REPOSITORY", None)  # test kayitlari o/r reposunu gosterir; CI ortami sonucu etkilemesin

    def t(name, ok):
        res.append(bool(ok)); print(("[OK]   " if ok else "[FAIL] ") + name, flush=True)

    def failed(r, needle): return any(l.startswith("[FAIL]") and needle in l for l in r.lines)
    al, vs = BRIEFS + "D-200_allowlist.json", "scripts/office_verifier_d200.ps1"
    try:
        k = [0]

        def repo():
            k[0] += 1; return _Repo(tmp, "r%d" % k[0])
        p = repo(); p.branch("devin/1-docs"); p.commit({"docs/readme.md": "# r2\n"})
        t("G01 karar ID'siz docs-only PR -> PASS", p.run("devin/1-docs").fail == 0)
        p = repo(); p.branch("devin/2-kod"); p.commit({"tools/x.py": "x = 2\n"})
        t("G02 karar ID'siz dal + kod degisikligi -> FAIL (SKIP yesil yok)", failed(p.run("devin/2-kod"), "docs-only"))
        p = repo(); p.branch("d-300-allowlist-yok"); p.commit({"tools/x.py": "x = 2\n"})
        t("G03 d-NNN dali ama allowlist/verifier yok + kod -> FAIL", failed(p.run("d-300-allowlist-yok"), "docs-only"))
        p = repo(); p.branch("d-100-eski"); p.commit({"tools/x.py": "x = 2\n"})
        r = p.run("d-100-eski")
        t("G04 kapanmis karar ID'si (D-100) -> FAIL", failed(r, "kayitli DEGIL"))
        t("G05 -DryRun/-BaseRef tanimayan eski verifier -> FAIL (sahte PASS yok)", failed(r, "-DryRun ve -BaseRef"))
        p = repo(); p.branch("d-200-ok"); f = p.decision("200", [al, vs, "tools/x.py"]); f["tools/x.py"] = "x = 2\n"; p.commit(f)
        t("G06 karar + allowlist + sablon verifier + unfrozen kod -> PASS", p.run("d-200-ok").fail == 0)
        p = repo(); p.branch("d-200-disi"); f = p.decision("200", [al, vs]); f["tools/x.py"] = "x = 2\n"; p.commit(f)
        t("G07 unfrozen disi dosya -> FAIL", failed(p.run("d-200-disi"), "frozen_src_m"))
        p = repo(); p.branch("d-200-rename"); f = p.decision("200", [al, vs, "docs/yeni.md"]); f["docs/readme.md"] = None; f["docs/yeni.md"] = "# r\n"; p.commit(f)
        t("G08 donmus dosya rename ile silindi -> FAIL (--no-renames)", failed(p.run("d-200-rename"), "frozen_src_m"))
        p = repo(); p.branch("d-200-harf"); f = p.decision("200", [al, vs, "tools/y.py"]); f["tools/Y.py"] = "y = 1\n"; p.commit(f)
        t("G09 yalniz harf farki olan yol unfrozen sayilmaz -> FAIL", failed(p.run("d-200-harf"), "frozen_src_m"))
        p = repo(); p.branch("d-200-journal"); f = p.decision("200", [al, vs, JOURNAL]); f[JOURNAL] = '{"e":2}\n'; p.commit(f)
        t("G10 journal PR icinde degisti (unfrozen'da yazsa bile) -> FAIL", failed(p.run("d-200-journal"), "frozen_src_m"))
        p = repo(); p.branch("d-200-eskikayit"); f = p.decision("200", [al, vs]); f[QA + "D-100-verify.jsonl"] = '{"verdict":"PASS"}\n'; p.commit(f)
        t("G11 baska kararin verify kaydindan FAIL satiri silindi -> FAIL", failed(p.run("d-200-eskikayit"), "frozen_src_m"))
        p = repo(); p.branch("d-200-ozel"); p.commit(p.decision("200", [al, vs], verifier="param([switch]$DryRun, [string]$BaseRef = '')\nexit 0\n"))
        t("G12 sablondan sapan verifier = korunan yol, review kaydi yok -> FAIL", failed(p.run("d-200-ozel"), "review kaydi var"))

        rv, rep = QA + "D-200-review.json", BRIEFS + "D-200_INDEPENDENT_REVIEW.md"
        uf = [al, vs, "tools/office_control.py", rv, rep, BRIEFS + "D-200_REPORT.md", LOG]

        def reviewed(name, yuksek=0):
            q = repo(); q.branch(name); f = q.decision("200", uf); f["tools/office_control.py"] = "c = 2\n"; x = q.commit(f)
            body = b"# review\n"
            q.commit({rep: body, rv: json.dumps({"decision_id": "D-200", "reviewed_sha": x, "yuksek": yuksek, "orta": 0, "dusuk": 0,
                                                 "session_url": "https://example.invalid/s", "report_sha256": hashlib.sha256(body).hexdigest()})})
            return q
        p = repo(); p.branch("d-200-kritik"); f = p.decision("200", uf); f["tools/office_control.py"] = "c = 2\n"; p.commit(f)
        t("G13 korunan yol degisti, review kaydi yok -> FAIL (PR review BEKLIYOR)", failed(p.run("d-200-kritik"), "review kaydi var"))
        p = reviewed("d-200-review-ok")
        t("G14 korunan yol + gecerli review kaydi (YUKSEK=0, SHA bagli) -> PASS", p.run("d-200-review-ok").fail == 0)
        p = reviewed("d-200-yuksek", yuksek=1)
        t("G15 review'da YUKSEK=1 -> FAIL", failed(p.run("d-200-yuksek"), "YUKSEK bulgu"))
        p = reviewed("d-200-delta"); p.commit({"tools/office_control.py": "c = 3\n"})
        t("G16 review'dan sonra kod degisti -> FAIL (delta review gerekli)", failed(p.run("d-200-delta"), "DELTA REVIEW"))
        p = reviewed("d-200-kapanis"); p.commit({BRIEFS + "D-200_REPORT.md": "# rapor\n", LOG: "| ID | Karar |\n| **D-100** | eski | ICRA | CLOSED |\n| **D-200** | yeni | ICRA | CLOSED |\n"})
        t("G17 review'dan sonra yalniz kapanis yollari (rapor + DECISION_LOG append) -> PASS", p.run("d-200-kapanis").fail == 0)
        p = repo(); p.branch("d-200-log"); f = p.decision("200", [al, vs, LOG]); f[LOG] = "| ID | Karar |\n| **D-100** | DEGISTI | ICRA | CLOSED |\n"; p.commit(f)
        t("G18 DECISION_LOG'da eski satir yeniden yazildi = korunan yol -> FAIL", failed(p.run("d-200-log"), "review kaydi var"))
        p = repo(); p.branch("d-200-geride"); f = p.decision("200", [al, vs, "tools/x.py"]); f["tools/x.py"] = "x = 2\n"; p.commit(f)
        p.g("checkout", "-q", "master"); p.commit({"docs/readme.md": "# ileri\n"}); p.g("checkout", "-q", "d-200-geride")
        t("G19 dal guncel degil (base ilerledi) -> FAIL", failed(p.run("d-200-geride"), "dal guncel"))
        p = repo(); p.branch("d-200-reg"); f = p.decision("200", [al, vs, REGRESSION]); f[REGRESSION] = "a 3\n"; p.commit(f)
        t("G20 regresyon listesinden modul cikarildi -> FAIL", failed(p.run("d-200-reg"), "regresyon listesi"))
        p = repo(); p.branch("d-200-reg2"); f = p.decision("200", [al, vs, REGRESSION]); f[REGRESSION] = "a 1\nb 2\n"; p.commit(f)
        t("G21 asgari self-test sayisi dusuruldu -> FAIL", failed(p.run("d-200-reg2"), "regresyon listesi"))

        vp = QA + "D-200-verify.jsonl"

        def recorded(name, mut=None, actor="github-actions", verdict="PASS"):
            q = repo(); q.branch(name); f = q.decision("200", [al, vs, "tools/x.py"]); f["tools/x.py"] = "x = 2\n"; x = q.commit(f)
            rec = {"decision_id": "D-200", "verdict": verdict, "frozen_violations": 0, "builder_actor": "devin", "verifier_actor": actor,
                   "verified_at": "2026-01-01T00:00:00Z", "checks": [], "commit_sha": x, "tree_sha": q.g("rev-parse", x + "^{tree}"),
                   "run_url": "https://github.com/o/r/actions/runs/42", "written_by": "test"}
            rec["record_sha256"] = rec_hash(rec)
            if mut: mut(rec)
            q.commit({vp: json.dumps(rec) + "\n"})
            return q, x
        good = lambda x: (lambda repo_, rid: {"conclusion": "success", "head_sha": x, "path": WORKFLOW})
        p, x = recorded("d-200-kayit")
        t("G22 CI kanitli verify kaydi + run success/head_sha esit -> PASS", p.run("d-200-kayit", good(x)).fail == 0)
        t("G23 ayni kayit, run conclusion=failure -> FAIL",
          failed(p.run("d-200-kayit", lambda a, b: {"conclusion": "failure", "head_sha": x, "path": WORKFLOW}), "conclusion=success"))
        t("G24 ayni kayit, run baska commit'e ait -> FAIL", failed(p.run("d-200-kayit", good("0" * 40)), "head_sha"))
        t("G25 run bilgisi okunamiyor (token/gh yok) -> FAIL (fail-closed)", failed(p.run("d-200-kayit", None), "run bilgisi"))
        p, x = recorded("d-200-sahte", mut=lambda rec: rec.update(tree_sha="1" * 40))
        r = p.run("d-200-sahte", good(x))
        t("G26 kayit govdesi degistirildi -> FAIL (record_sha256 + tree_sha)", failed(r, "record_sha256") and failed(r, "tree_sha"))
        p, x = recorded("d-200-aktor", actor="rubi-verifier")
        t("G27 PR'da CI kanitsiz PASS kaydi (baska verifier_actor) -> FAIL", failed(p.run("d-200-aktor", good(x)), "yalniz CI kanitli"))
        p, x = recorded("d-200-failkayit", actor="rubi-verifier", verdict="FAIL")
        t("G28 FAIL kaydi eklemek serbest -> PASS", p.run("d-200-failkayit", good(x)).fail == 0)
        p, x = recorded("d-200-sonra"); p.commit({"tools/x.py": "x = 3\n"})
        t("G29 olcumden sonra kod degisti -> FAIL", failed(p.run("d-200-sonra", good(x)), "olculen commit'ten sonra"))
        t("G30 pmatch: dizin deseni ve harf duyarliligi", pmatch("scripts/a/b.ps1", ["scripts/**"]) and not pmatch("Scripts/a.ps1", ["scripts/**"]) and pmatch("AGENTS.md", ["AGENTS.md"]))
        t("G31 rec_hash record_sha256 alanindan bagimsiz", rec_hash({"a": 1}) == rec_hash({"a": 1, "record_sha256": "x"}))
        p, x = recorded("d-200-repo"); os.environ["GITHUB_REPOSITORY"] = "baska/repo"
        r = p.run("d-200-repo", good(x)); os.environ.pop("GITHUB_REPOSITORY", None)
        t("G34 run_url baska repoya ait -> FAIL", failed(r, "run_url bu repoya ait"))
        p = reviewed("d-200-logyaz"); p.commit({LOG: "| ID | Karar |\n| **D-100** | DEGISTI | ICRA | CLOSED |\n| **D-200** | yeni | ICRA | CLOSED |\n"})
        t("G35 review'dan sonra DECISION_LOG'da eski satir yeniden yazildi -> FAIL (delta review)", failed(p.run("d-200-logyaz"), "DELTA REVIEW"))
        t("G32 secenek gibi baslayan ya da cozulemeyen ref reddedilir", resolve(p.root, "--output=x") is None and resolve(p.root, "yok") is None
          and resolve(p.root, "HEAD") is not None)
    except Exception as e:  # self-test asla sessiz gecmez
        t("self-test istisnasi: %r" % (e,), False)
    finally:
        _rmtree(tmp)
        if ci_repo is not None: os.environ["GITHUB_REPOSITORY"] = ci_repo
    t("G33 gecici dizin silindi", not os.path.exists(tmp))
    ok = all(res)
    print("SELFTEST %s (%d/%d)" % ("PASS" if ok else "FAIL", sum(res), len(res)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
