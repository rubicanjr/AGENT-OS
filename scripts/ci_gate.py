#!/usr/bin/env python3
"""D-139 PR karar kapisi (stdlib-only, fail-closed). CI'da AYRI `gate` job'unda BASE daldaki surumu kosar; yerelde de kosar.

  --root <dizin> olculecek repo (varsayilan: bu dosyanin reposu); CI kapi kodunu repo disina kopyalayip kosar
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
SESSION_RE = re.compile(r"^https://app\.devin\.ai/sessions/[0-9a-f]{32}$")
# Review kaydi (D-183): reviewer kimligi SERBEST DEGIL; kapi kimligi kurulda duran kayit defterinde arar (TRUST'tan, PR head'inden DEGIL).
# Kodda model/saglayici adi gecmez; deftere yeni kimlik eklemek veri degisikligidir ve kendi kapisindan (bagimsiz review) gecer.
REGISTRY = "superagent/00_charter/REVIEWER_REGISTRY.json"
# url_tipi bir ENUM'dur (regex DEGIL): her deger BURADA sabit bir desenle eslesir, veri dosyasindan ham regex okunmaz (ReDoS).
URL_TIPI = {"claude_session": re.compile(r"^https://claude\.ai/code/session_[A-Za-z0-9_-]+$"), "devin_session": SESSION_RE,
            "bos_ya_da_https": re.compile(r"^(https://\S+)?$"), "yok": re.compile(r"^$")}
ACTOR_RE = re.compile(r"^[a-z][a-z0-9_-]{0,39}$")
TRUST = "origin/master"  # kapi girdileri (korunan liste, regresyon tabani, verifier sablonu) once buradan okunur
WIN_BAD = re.compile(r'[\\:*?"<>|\x00-\x1f]|~[0-9]')
WIN_RES = re.compile(r"^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?$", re.I)
DOCS = ("superagent/", "external_refs/")  # kararsiz (docs-only) PR'in *.md degistirebilecegi dizinler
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


def tree(root, ref):
    """{yol: mod}; None = olculemedi."""
    rc, out = git(root, "ls-tree", "-r", "-z", ref)
    if rc != 0: return None
    d = {}
    for e in out.decode("utf-8", "replace").split("\0"):
        if e:
            meta, _, path = e.partition("\t")
            d[path] = meta.split()[0]
    return d


def prefixes(path):
    parts = path.split("/")
    return ["/".join(parts[:i]) for i in range(1, len(parts) + 1)]


def case_problems(base_tree, head_tree, changed):
    """Harf duyarsiz diskte (Windows) baska bir yolun ustune yazacak yollar."""
    out, seen, bfold = set(), {}, {}
    for p in head_tree:
        for x in prefixes(p):
            if seen.setdefault(x.casefold(), x) != x: out.add("head agacinda harf cakismasi: %s ~ %s" % (seen[x.casefold()], x))
    for p in base_tree:
        for x in prefixes(p): bfold.setdefault(x.casefold(), set()).add(x)
    for p in changed:
        if p not in head_tree: continue
        for x in prefixes(p):
            v = bfold.get(x.casefold())
            if v and x not in v: out.add("base'deki yolun harf varyanti: %s ~ %s" % (x, sorted(v)[0]))
    return sorted(out)


def trusted(root, base, path):
    """Kapi girdisi: once origin/master, yoksa PR'in base dali (None = ikisinde de yok -> cagiran bootstrap'e karar verir)."""
    for ref in (TRUST, base):
        raw = show(root, ref, path) if resolve(root, ref) else None
        if raw is not None: return raw
    return None


def registry(root):
    """Reviewer kayit defteri: TRUST'tan okunur. {kimlik: kayit}; None = defter yok/bozuk/version!=1 (fail-closed, eski demete DONULMEZ)."""
    if not resolve(root, TRUST): return None
    raw = show(root, TRUST, REGISTRY)
    if raw is None: return None
    try: data = json.loads(raw.decode("utf-8-sig"))
    except ValueError: return None
    ver = data.get("version") if isinstance(data, dict) else None
    if not isinstance(ver, int) or isinstance(ver, bool) or ver != 1: return None
    if not isinstance(data.get("reviewers"), list): return None
    out = {}
    for ent in data["reviewers"]:
        if not isinstance(ent, dict): continue
        k = ent.get("kimlik")
        if isinstance(k, str) and k and k not in out: out[k] = ent
    return out


def reg_url(ent):
    """Kaydin session_url deseni; url_tipi ENUM'da tanimsizsa None (kayit GECERSIZ, atlanmaz)."""
    t = ent.get("url_tipi")
    return URL_TIPI.get(t) if isinstance(t, str) else None


def unsafe_name(path):
    """Windows'ta baska bir dosyaya dusen / olusturulamayan yol bileseni (8.3 takma adi, sonu nokta-bosluk, ADS, ayrilmis ad)."""
    return any(WIN_BAD.search(c) or c.endswith((".", " ")) or WIN_RES.match(c) for c in path.split("/"))


def ignored(root, paths):
    """.gitignore desenine uyan yollar (None = olculemedi). Izlenen ama ignore'lu dosya, kullanicinin yerel dosyasinin ustune sessizce yazar."""
    if not paths: return []
    try:
        p = subprocess.run(["git", "-C", root, "-c", "core.quotepath=off", "check-ignore", "--no-index", "-z", "--stdin"],
                           input=("\0".join(paths) + "\0").encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError:
        return None
    if p.returncode not in (0, 1): return None
    return [x for x in p.stdout.decode("utf-8", "replace").split("\0") if x]


def is_protected(path, pats):
    """Korunan liste + kod kurali: kok dizindeki *.md OLMAYAN her dosya (baslatici, yapilandirma, journal)."""
    return pmatch(path, pats) or ("/" not in path and not path.casefold().endswith(".md"))


def is_doc(p):
    return p.endswith(".md") and (p.startswith(DOCS) or ("/" not in p and (bool(LOGBOOK_RE.match(p)) or p == "README.md")))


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
    """Korunan yol eslesmesi harf DUYARSIZ (kullanici diski harf duyarsiz); unfrozen olcumu harf duyarli kalir."""
    path = path.casefold()
    for p in pats:
        p = p.casefold()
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
        elif p.endswith("-review.json") and QA in p:
            if p != QA + "D-%s-review.json" % num: viol.append((p, "baska kararin review kaydi degistirilemez (D-236 G-1: gecmis review artefakti immutable)"))
        elif p.endswith("_INDEPENDENT_REVIEW.md"):
            if p != BRIEFS + "D-%s_INDEPENDENT_REVIEW.md" % num: viol.append((p, "baska kararin review raporu degistirilemez (D-236 G-1: gecmis review artefakti immutable)"))
        elif p not in uf:
            viol.append((p, "unfrozen listesinde yok"))
    return viol


def contributed(root, base, since, head, num):
    """since..head arasinda degisen, kapanis yolu OLMAYAN ve PR'in katkisi olan yollar (None = olculemedi)."""
    after = names(root, since + ".." + head)
    rc, mb = git(root, "merge-base", since, base)
    if after is None or rc != 0: return None
    mb, out = mb.decode().strip(), []
    for p in after:
        # Yalniz base'in ilerlemesinden gelen fark atlanir: PR bu yola `since` anina kadar HIC dokunmamis ve head = base.
        # PR'in incelenmis bir degisikligini sonradan geri almasi / yeni dosyayi silmesi de degisikliktir (delta review).
        if blob(root, since, p) == blob(root, mb, p) and blob(root, head, p) == blob(root, base, p): continue
        # DECISION_LOG yalniz EKLEME ise kapanis yoludur; eski satirin yeniden yazilmasi incelenmis sayilmaz.
        if is_closing(p, num) and (p != LOG or append_only(root, since, head, p)): continue
        out.append(p)
    return out


def gh_run(repo, run_id):
    """Run bilgisi + job sonuclari (info['jobs']); okunamazsa None."""
    try:
        out = []
        for path in ("repos/%s/actions/runs/%s" % (repo, run_id), "repos/%s/actions/runs/%s/jobs?per_page=100" % (repo, run_id)):
            p = subprocess.run(["gh", "api", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
            if p.returncode != 0: return None
            out.append(json.loads(p.stdout.decode("utf-8", "replace")))
        info = out[0]
        info["jobs"] = [{"name": j.get("name"), "conclusion": j.get("conclusion")} for j in out[1].get("jobs", [])]
        return info
    except (OSError, ValueError, AttributeError, TypeError, subprocess.SubprocessError):
        return None


def check_record(r, root, base, head, num, line, run_check, base_branch="", branch=""):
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
    bases = [str((x.get("base") or {}).get("ref")) for x in (info.get("pull_requests") or []) if isinstance(x, dict)]
    # pull_requests = sorgu aninda ayni dal adiyla ACIK PR'lar: TEK kayit sart (ayni daldan baska base'e acilmis ikinci PR -> FAIL)
    r.chk("run bir pull_request kosusu, dali '%s' ve bu dalin TEK acik PR'inin base'i '%s' (olculen olay=%s, dal=%s, base=%s)"
          % (branch, base_branch, info.get("event"), info.get("head_branch"), ",".join(bases)),
          info.get("event") == "pull_request" and bool(base_branch) and bases == [base_branch] and bool(branch) and info.get("head_branch") == branch)
    r.chk("run'in `gate` job'u success (karar kapisi o kosuda gecti)",
          any(isinstance(j, dict) and j.get("name") == "gate" and j.get("conclusion") == "success" for j in (info.get("jobs") or [])))


def check_review(r, root, base, head, num, critical=True):
    rp = QA + "D-%s-review.json" % num
    # D-235 G-8: review artefakti silme-tespiti — dal tarihinde (base..head) silinip head'de yoksa FAIL.
    # Degistirme/yeniden yazma serbest (kapanis akisi bunu yapar); silme yasak: silme, olumsuz kaydi
    # "hic olmamis" gibi gosterme atagidir ve mekanik zinciri kirar.
    silinen = []
    for art in (rp, BRIEFS + "D-%s_INDEPENDENT_REVIEW.md" % num):
        if show(root, head, art) is None:
            kod, cikti = git(root, "log", "--diff-filter=D", "--format=", "--name-only", "%s..%s" % (base, head), "--", art)
            if kod == 0 and art in cikti.decode("utf-8", "replace").split("\n"):
                silinen.append(art)
    for x in silinen: r.say("  dal icinde silinmis review artefakti: " + x)
    r.chk("review artefakti dal icinde silinmemis ya da geri getirilmis (D-235 G-8: silme-tespiti; silinen=%d)" % len(silinen), not silinen)
    raw = show(root, head, rp)
    if not r.chk("bagimsiz review kaydi var: %s (yoksa PR review BEKLIYOR)" % rp, raw is not None): return
    try: rv = json.loads(raw.decode("utf-8-sig"))
    except ValueError: rv = None
    if not r.chk("review kaydi JSON nesnesi", isinstance(rv, dict)): return
    r.chk("review decision_id=D-%s" % num, rv.get("decision_id") == "D-" + num)
    y = rv.get("yuksek")
    r.chk("review YUKSEK bulgu sayisi = 0 (olculen=%r)" % (y,), isinstance(y, int) and not isinstance(y, bool) and y == 0)
    who, bld = rv.get("reviewer"), rv.get("builder")
    reg = registry(root)
    if not r.chk("reviewer kayit defteri TRUST'tan (%s) okundu, version=1 (yok/bozuk -> fail-closed)" % REGISTRY, reg is not None):
        r.chk("review `reviewer` alani var ve defterde kayitli (olculen=%r)" % (who,), False)
        r.chk("review `builder` alani var ve gecerli kimlik: kucuk harf [a-z0-9_-] (olculen=%r)" % (bld,), isinstance(bld, str) and bool(ACTOR_RE.fullmatch(bld)))
        if critical: r.chk("guvenlik-kritik PR: reviewer yalniz defterde kritik=TAM True olan kimlik (defter okunamadi)", False)
        return
    ent = reg.get(who) if isinstance(who, str) else None
    tur = ent is not None
    r.chk("review `reviewer` alani var ve defterde kayitli: %s (olculen=%r)" % (" | ".join(sorted(reg)), who), tur)
    r.chk("review `builder` alani var ve gecerli kimlik: kucuk harf [a-z0-9_-] (olculen=%r)" % (bld,), isinstance(bld, str) and bool(ACTOR_RE.fullmatch(bld)))
    r.chk("review reviewer != builder (kendi isini inceleyen kayit gecersiz; builder reviewer'in alt kimligi de olamaz)",
          tur and isinstance(bld, str) and bld != who and not bld.startswith(who + "-"))
    if critical: r.chk("guvenlik-kritik PR: reviewer yalniz defterde kritik=TAM True olan kimlik (truthy degil) (olculen=%r, kritik=%r)"
                       % (who, (ent or {}).get("kritik")), tur and ent.get("kritik") is True)
    url = "" if rv.get("session_url") is None else rv.get("session_url")
    rurl = reg_url(ent or {})
    r.chk("review session_url kaydin url_tipi enum degeriyle uyusuyor (url_tipi=%r; tanimsiz -> gecersiz)"
          % ((ent or {}).get("url_tipi"),), tur and rurl is not None and isinstance(url, str) and bool(rurl.fullmatch(url)))
    rep = show(root, head, BRIEFS + "D-%s_INDEPENDENT_REVIEW.md" % num)
    r.chk("review raporu repoda ve report_sha256 uyusuyor (zorunlu, her reviewer turunde; rapor filtresiz)",
          rep is not None and hashlib.sha256(rep).hexdigest() == rv.get("report_sha256"))
    # D-236 G-2: verdict capraz dogrulamasi — govde `YUKSEK: n ORTA: n DUSUK: n` son eslesmesi json alanlariyla esit olmali
    # (kayit sahteciligi vakasi D-235/c649a05: govde YUKSEK 1 iken json 0 yazilmisti ve kapi yakalayamadi)
    # Turkce varyant toleransi (YUKSEK/DUSUK buyuk-kucuk harf, iki-nokta/bosluk esnek); uc etiket sirasi yapinin kendisi
    rmetin = rep.decode("utf-8", "replace") if rep is not None else ""
    vm = re.findall(r"Y[UÜ]KSEK\s*:?\s*(\d+)\s+ORTA\s*:?\s*(\d+)\s+D[UÜ]S[UÜ]K\s*:?\s*(\d+)", rmetin, re.IGNORECASE) if rep is not None else []
    # D-235 G-6: tam-bir-eslesme — birden fazla verdict satiri FAIL (sona sahte YUKSEK 0 satiri ekleme atagi; vm[-1] kacagi)
    vok = False
    if len(vm) == 1:
        gy, go, gd = (int(x) for x in vm[0])
        vok = (gy == rv.get("yuksek") and go == rv.get("orta") and gd == rv.get("dusuk"))
    elif len(vm) > 1:
        r.say("  verdict satiri birden fazla: %d eslesme" % len(vm))
    r.chk("rapor govdesi verdict satiri tek-eslesme ve json yuksek/orta/dusuk ile esit (D-236 G-2 + D-235 G-6)", vok)
    sha = rv.get("reviewed_sha")
    r.chk("review raporu reviewed_sha'yi metin olarak iceriyor", isinstance(sha, str) and rep is not None and sha.encode() in rep)
    bm, rm = rv.get("builder_model"), rv.get("reviewer_model")
    mok = lambda v: isinstance(v, str) and 0 < len(v) <= 120

    def enc(v):
        try: return v.encode("utf-8") if isinstance(v, str) else None
        except UnicodeEncodeError: return None  # yalniz vekil (lone surrogate): kapi cokmesin, kontrol FAIL versin
    eb, er = enc(bm), enc(rm)
    r.chk("review builder_model ve reviewer_model var, string, bos degil, <=120 karakter (D-175 K1)", mok(bm) and mok(rm))
    r.chk("builder_model ve reviewer_model review raporunda metin olarak geciyor (D-175 K2)",
          rep is not None and mok(bm) and mok(rm) and eb is not None and eb in rep and er is not None and er in rep)
    kn = rv.get("kanit")
    knok = isinstance(kn, list) and len(kn) >= 3 and all(isinstance(e, dict) and isinstance(e.get("komut"), str)
        and 0 < len(e.get("komut")) <= 300 and isinstance(e.get("exit"), int) and not isinstance(e.get("exit"), bool) for e in kn)
    r.chk("review kanit listesi >=3 kayit; kayit nesne, komut bos olmayan string <=300, exit int ve bool DEGIL (D-175 K3)", knok)
    r.chk("her kanit komutu review raporunda metin olarak geciyor (D-175 K4)",
          knok and rep is not None and all((lambda c: c is not None and c in rep)(enc(e["komut"])) for e in kn))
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
    bt, ht = tree(root, base), tree(root, head)
    if not r.chk("base ve head agaclari okundu", bt is not None and ht is not None): return r
    cp = case_problems(bt, ht, changed)
    for x in cp: r.say("  " + x)
    r.chk("harf varyanti / harf cakismasi olan yol yok (ihlal=%d)" % len(cp), not cp)
    # D-236 G-3: commit'lenmis merge conflict marker'i — her PR'da (docs-only dahil)
    # <<<<<<< / >>>>>>> markdown'da gecersiz, her zaman isaret. ======= / ||||||| ise yalniz <<<<<<< esliginde
    # conflict kalintisidir (aksi halde setext baslik altcizgisi gibi gecerli markdown yanlis-pozitif olur)
    logb = show(root, head, LOG) or b""
    lsatir = logb.split(b"\n")
    acik = any(l.startswith(b"<<<<<<<") for l in lsatir)
    mark = []
    # ||||||| gecerli markdown'da asla bulunmaz (tablo satiri tek | ile baslar) -> yarim-temizlenmis diff3 yakalansin
    for m in (b"<<<<<<<", b">>>>>>>", b"|||||||"):
        if any(l.startswith(m) for l in lsatir): mark.append(m)
    # ======= yalniz <<<<<<< esliginde conflict kalintisidir (aksi halde setext baslik altcizgisi yanlis-pozitif)
    if acik and any(l.startswith(b"=======") for l in lsatir):
        mark.append(b"=======")
    r.chk("DECISION_LOG'da commit'lenmis conflict marker yok (D-236 G-3; olculen=%r)" % (mark,), not mark)
    odd = [p for p in changed if p in ht and ht[p] not in ("100644", "100755")]
    for p in odd: r.say("  normal dosya degil (mod %s): %s" % (ht[p], p))
    r.chk("degisen yollar normal dosya (symlink/gitlink yok; ihlal=%d)" % len(odd), not odd)
    bad = [p for p in changed if p in ht and unsafe_name(p)]
    for p in bad: r.say("  Windows'ta guvensiz yol adi: %r" % p)
    r.chk("degisen yol adlari Windows'ta guvenli (8.3 takma adi, sonu nokta/bosluk, ADS, ayrilmis ad yok; ihlal=%d)" % len(bad), not bad)
    ign = ignored(root, [p for p in changed if p in ht and p not in bt])
    for p in ign or []: r.say("  .gitignore'lu yol izlenmeye alindi: " + p)
    r.chk("yeni eklenen yollar .gitignore desenine uymuyor (yerel dosyanin ustune yazma; ihlal=%s)" % ("?" if ign is None else len(ign)), ign == [])
    # Taban = origin/master VE PR'in base dalindaki listelerin birlesimi (modul basina en yuksek asgari): ikisinden biri zayiflatilamaz.
    breg, hreg = regression(show(root, base, REGRESSION)), regression(show(root, head, REGRESSION))
    for m, n in regression(show(root, TRUST, REGRESSION) if resolve(root, TRUST) else None).items(): breg[m] = max(n, breg.get(m, 0))
    weak = sorted(m for m in breg if m not in hreg or hreg[m] < breg[m])
    r.chk("regresyon listesi base'in ust kumesi, asgari OK sayilari dusmedi (zayiflayan=%s)" % ",".join(weak), not weak)

    num, al_raw, vs_raw = decision_of(root, head, branch)
    if num and al_raw is not None and vs_raw is not None:
        r.chk("D-%s base DECISION_LOG'da kayitli DEGIL (kapanmis karar yeniden kullanilamaz)" % num,
              ("| **D-%s** |" % num).encode() not in (show(root, base, LOG) or b"") + (trusted(root, base, LOG) or b""))
        r.chk("verifier -DryRun ve -BaseRef destekliyor (office_verifier_d%s.ps1)" % num, verifier_ok(vs_raw))
        r.chk("head DECISION_LOG'da D-%s satiri var (yoksa karar KAPANMAMIS; merge yok)" % num,
              ("| **D-%s** |" % num).encode() in (show(root, head, LOG) or b""))
        try:
            al = json.loads(al_raw.decode("utf-8-sig"))
            al_ok = isinstance(al, dict) and al.get("decision") == "D-" + num and isinstance(al.get("unfrozen"), list)
        except ValueError:
            al, al_ok = {}, False
        r.chk("allowlist JSON gecerli, decision=D-%s" % num, al_ok)
        viol = frozen_violations(root, base, head, changed, al.get("unfrozen", []) if al_ok else [], num)
        for p, why in viol: r.say("  allowlist disi degisiklik: %s (%s)" % (p, why))
        r.chk("frozen_src_m=0: degisen her yol unfrozen'da, harf duyarli (ihlal=%d)" % len(viol), al_ok and not viol)
        # D-236: allowlist tests modulleri regresyon tabaninda olmali (tabansiz test listesi bos-beyan uretebilir);
        # verifier ozel adlari (cors/journal_sha) modul degil — istisna (D-236 on-inceleme O-2: 35 mevcut allowlist kullaniyor)
        OZEL = ("cors_H18_H23", "journal_sha_unchanged")
        tlist = al.get("tests", []) if al_ok else []
        ttip = isinstance(tlist, list)
        if not ttip: r.say("  tests alani liste degil: %r" % (tlist,))
        tabansiz = sorted(x for x in (tlist if ttip else []) if isinstance(x, str) and x not in OZEL and x not in hreg) if al_ok else []
        for x in tabansiz: r.say("  tabansiz tests girisi: " + x)
        r.chk("allowlist tests alani liste (null/tip hatasi kapali; D-236 G-4)", ttip)
        tbos = ttip and len(tlist) == 0
        if tbos: r.say("  tests listesi bos: verifier sifir self-test olcer (olcum kapisi kapanir)")
        r.chk("allowlist tests listesi bos degil (sifir-olcum kapisi kapali; D-235 G-7)", ttip and not tbos)
        ozeldisi = [x for x in (tlist if ttip else []) if isinstance(x, str) and x not in OZEL]
        if ttip and tlist and not ozeldisi: r.say("  tests listesi yalniz OZEL girdilerden olusuyor: hicbir modul self-test kosmaz")
        r.chk("tests listesinde en az bir OZEL-disi modul var (sifir-olcum atlatmasi kapali; D-235 G-9)", ttip and bool(ozeldisi))
        r.chk("allowlist tests modulleri regresyon tabaninda (tabansiz=%d)" % len(tabansiz), al_ok and not tabansiz)
        vp = QA + "D-%s-verify.jsonl" % num
        if vp in changed and append_only(root, base, head, vp):
            new = (show(root, head, vp) or b"")[len(show(root, base, vp) or b""):]
            for ln in [x for x in new.decode("utf-8", "replace").splitlines() if x.strip()]:
                check_record(r, root, base, head, num, ln, run_check, base_ref.split("origin/", 1)[-1], branch)
    else:
        if num: r.say("  karar D-%s icin allowlist ya da verifier yok" % num)
        num = ""
        bad = [p for p in changed if not is_doc(p)]
        for p in bad: r.say("  karar/allowlist olmadan degisen kod-veri ya da dokuman dizini disi yol: " + p)
        r.chk("karar ID'li dal + allowlist + verifier yok -> yalniz dokuman dizinlerinde *.md degisebilir (docs-only); ihlal=%d" % len(bad), not bad)
        # D-236 G-5: docs-only PR review artefakti degistiremez (gecmis kararlarin kanitlari docs kapsami degildir)
        ra = [p for p in changed if p.endswith("_INDEPENDENT_REVIEW.md") or (p.endswith("-review.json") and QA in p)]
        for x in ra: r.say("  docs-only PR'da review artefakti: " + x)
        r.chk("docs-only PR review artefakti degistiremez (D-236 G-5; ihlal=%d)" % len(ra), not ra)

    praw = trusted(root, base, PROTECTED)
    if praw is None:
        praw = show(root, head, PROTECTED)
        r.say("[BOOTSTRAP] korunan yol listesi origin/master'da ve base'de yok; head'den okundu (yalniz listeyi ilk getiren PR icin)")
    pats = lines_of(praw)
    if not r.chk("korunan yol listesi okundu (%s, desen=%d)" % (PROTECTED, len(pats)), bool(pats)): return r
    tmpl = trusted(root, base, TEMPLATE) or show(root, head, TEMPLATE) or b""
    touched = []
    for p in changed:
        hit = is_protected(p, pats) or (p.endswith("_allowlist.json") and blob(root, base, p) is not None)
        if hit and p == LOG and append_only(root, base, head, p): hit = False
        if hit and num and p == "scripts/office_verifier_d%s.ps1" % num and blob(root, base, p) is None:
            if (show(root, head, p) or b"").replace(("D-" + num).encode(), b"D-NNN") == tmpl.replace(b"D-139", b"D-NNN"): hit = False
        if hit: touched.append(p)
    for p in touched: r.say("[KRITIK] korunan yol degisti: " + p)
    if not touched:
        r.chk("korunan yola dokunulmadi (bagimsiz review zorunlu degil)", True)
        if num and show(root, head, QA + "D-%s-review.json" % num) is not None:  # istege bagli kayit da olculur; devin-separate-session yalniz burada gecerli
            check_review(r, root, base, head, num, critical=False)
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
    ap.add_argument("--self-test", action="store_true"); ap.add_argument("--root", default="")
    a = ap.parse_args(argv)
    if a.self_test: return self_test()
    root = os.path.abspath(a.root) if a.root else ROOT
    if a.frozen_only: return frozen_only(root, a.allowlist, a.base)
    event, base, head, branch = a.event, a.base, a.head, a.branch
    if a.from_env:
        e = os.environ
        event, branch, head = e.get("CI_EVENT", ""), e.get("CI_HEAD_REF", ""), e.get("CI_HEAD_SHA", "")
        base = "origin/" + e.get("CI_BASE_REF", "") if e.get("CI_BASE_REF") else ""
    if event == "local" or (not event and not a.from_env):
        event, base, head, branch = "local", base or "origin/master", head or "HEAD", branch or current_branch(root)
    if a.decision:
        num, al, vs = decision_of(root, head or "HEAD", branch)
        print(num if (num and al is not None and verifier_ok(vs)) else "")
        return 0
    if a.emit_record: return emit_record(root, head or "HEAD", branch)
    if event == "push":
        print("[OK]   karar kapisi: push olayi; PR kapisi merge ONCESINDE olculur (dogrudan push'u yalniz branch protection engeller)")
        print("CI_GATE PASS"); return 0
    if event not in ("pull_request", "local"):
        print("[FAIL] karar kapisi: taninmayan olay '%s' (fail-closed)" % event); print("CI_GATE FAIL"); return 1
    r = gate(root, base, head, branch, run_check=("skip" if event == "local" else gh_run))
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
        self.g("init", "-q"); self.g("symbolic-ref", "HEAD", "refs/heads/master"); self.n = 0  # `init -b` git >=2.28 ister
        self.commit({LOG: self.LOG0, PROTECTED: "scripts/**\ntools/office_control.py\nsuperagent/00_charter/**\n*CLAUDE.md\n",
                     REGRESSION: "a 3\nb 2\n", TEMPLATE: self.VER.replace("D-NNN", "D-139"),
                     "scripts/office_verifier_d100.ps1": "$did = 'D-100'\n", BRIEFS + "D-100_allowlist.json": '{"decision":"D-100","unfrozen":["tools/x.py"]}',
                     QA + "D-100-verify.jsonl": '{"verdict":"FAIL"}\n{"verdict":"PASS"}\n', JOURNAL: '{"e":1}\n', "superagent/.gitignore": ".env\n*.token\n",
                     REGISTRY: json.dumps({"version": 1, "reviewers": [
                         {"kimlik": "claude", "url_tipi": "claude_session", "kritik": True},
                         {"kimlik": "human", "url_tipi": "bos_ya_da_https", "kritik": True},
                         {"kimlik": "devin-separate-session", "url_tipi": "devin_session", "kritik": False}]}),
                     "tools/x.py": "x = 1\n", "tools/office_control.py": "c = 1\n", "docs/readme.md": "# r\n"})
        self.g("update-ref", "refs/remotes/origin/master", "master")  # defter yalniz TRUST'tan okunur (fallback YOK); fixture da gercek gibi origin/master tasir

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

    def raw_commit(self, adds, dels=()):
        """Calisma agacina dokunmadan, yol adlarini BIREBIR (harf duyarsiz diskte de) ve istenen modla commit'ler."""
        idx = os.path.join(self.root, ".git", "raw_index")
        env = dict(os.environ, GIT_INDEX_FILE=idx)

        def gi(*a, inp=None):
            p = subprocess.run(["git", "-C", self.root, "-c", "core.ignorecase=false", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                                "-c", "commit.gpgsign=false"] + list(a), input=inp, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
            if p.returncode != 0: raise RuntimeError("git %s -> %d" % (" ".join(a), p.returncode))
            return p.stdout.decode().strip()
        gi("read-tree", "HEAD")
        for path, c in adds.items():
            mode, body = c if isinstance(c, tuple) else ("100644", c)
            gi("update-index", "--add", "--cacheinfo", "%s,%s,%s" % (mode, gi("hash-object", "-w", "--stdin", inp=body.encode("utf-8")), path))
        for path in dels: gi("update-index", "--force-remove", path)
        c = gi("commit-tree", gi("write-tree"), "-p", "HEAD", "-m", "raw")
        gi("update-ref", "HEAD", c); os.remove(idx)
        return c

    def branch(self, name): self.g("checkout", "-q", "-b", name, "master")

    def run(self, branch, run_check=None):
        return gate(self.root, "master", "HEAD", branch, run_check=run_check, r=R(quiet=True))

    LOG0 = "| ID | Karar |\n| **D-100** | eski | ICRA | CLOSED |\n"

    def decision(self, num, unfrozen, verifier=None):
        """allowlist + verifier + DECISION_LOG'a eklenen karar satiri (kapanis sarti)."""
        files = {BRIEFS + "D-%s_allowlist.json" % num: json.dumps({"decision": "D-" + num, "unfrozen": list(unfrozen) + [LOG], "tests": ["a"]}),
                 "scripts/office_verifier_d%s.ps1" % num: verifier or self.VER.replace("D-NNN", "D-" + num),
                 LOG: self.LOG0 + "| **D-%s** | yeni | ICRA | CLOSED |\n" % num}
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
        p = repo(); p.branch("devin/1-docs"); p.commit({BRIEFS + "not.md": "# n\n", "agentos22-23.11.md": "# g\n", "external_refs/NOTICE.md": "# n\n"})
        t("G01 karar ID'siz docs-only PR (dokuman dizinleri + kok gunluk) -> PASS", p.run("devin/1-docs").fail == 0)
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
        uf = [al, vs, "tools/office_control.py", "tools/x.py", "scripts/guard.ps1", rv, rep, BRIEFS + "D-200_REPORT.md"]
        SURL, CURL = "https://app.devin.ai/sessions/" + "a" * 32, "https://claude.ai/code/session_01AbCdEf"

        def reviewed(name, yuksek=0, extra=None, url=CURL, cite=True, mut=None, kritik=True, body_extra=""):
            """mut: kayit alanlarini ezer (None = alani sil). kritik=False: korunan yola dokunmayan kararli PR. body_extra: rapor govdesine eklenir (sahte-satir atagi testi)."""
            q = repo(); q.branch(name); f = q.decision("200", uf); f["tools/office_control.py" if kritik else "tools/x.py"] = "c = 2\n"; f.update(extra or {})
            x = q.commit(f)
            body = ("# review\nincelenen: %s\nbuilder_model: devin/test-builder-v1 reviewer_model: claude-test-v1\n"
                    "kanit komutlari:\npytest -x\ngit diff --stat\npython x.py --self-test\n"
                    "YUKSEK: %d ORTA: 0 DUSUK: 0\n" % (x if cite else "-", yuksek) + body_extra).encode()
            rec = {"decision_id": "D-200", "reviewed_sha": x, "yuksek": yuksek, "orta": 0, "dusuk": 0, "reviewer": "claude", "builder": "devin",
                   "session_url": url, "report_sha256": hashlib.sha256(body).hexdigest(), "builder_model": "devin/test-builder-v1",
                   "reviewer_model": "claude-test-v1",
                   "kanit": [{"komut": "pytest -x", "exit": 0}, {"komut": "git diff --stat", "exit": 0}, {"komut": "python x.py --self-test", "exit": 1}]}
            rec.update(mut or {})
            q.commit({rep: body, rv: json.dumps({a: b for a, b in rec.items() if b is not None})})
            return q
        p = repo(); p.branch("d-200-kritik"); f = p.decision("200", uf); f["tools/office_control.py"] = "c = 2\n"; p.commit(f)
        t("G13 korunan yol degisti, review kaydi yok -> FAIL (PR review BEKLIYOR)", failed(p.run("d-200-kritik"), "review kaydi var"))
        p = reviewed("d-200-review-ok")
        t("G14 korunan yol + gecerli review kaydi (YUKSEK=0, SHA bagli) -> PASS", p.run("d-200-review-ok").fail == 0)
        # --- D-175 T1..T9: kanit + model kimligi zorunlulugu (yalniz sikilastirma)
        KN = lambda *exits: [{"komut": c, "exit": e} for c, e in zip(["pytest -x", "git diff --stat", "python x.py --self-test"], exits)]
        p = reviewed("d-200-t1", mut={"builder_model": None})
        t("T1 builder_model yok -> FAIL", failed(p.run("d-200-t1"), "<=120 karakter"))
        p = reviewed("d-200-t2", mut={"reviewer_model": ""})
        t("T2 reviewer_model bos string -> FAIL", failed(p.run("d-200-t2"), "<=120 karakter"))
        p = reviewed("d-200-t3", mut={"builder_model": "devin/raporda-olmayan-model-9"})
        t("T3 model adi raporda gecmiyor -> FAIL", failed(p.run("d-200-t3"), "raporunda metin"))
        p = reviewed("d-200-t4", mut={"kanit": None})
        t("T4 kanit yok -> FAIL", failed(p.run("d-200-t4"), ">=3 kayit"))
        p = reviewed("d-200-t5", mut={"kanit": KN(0, 0)[:2]})
        t("T5 kanit 2 kayit (<3) -> FAIL", failed(p.run("d-200-t5"), ">=3"))
        p = reviewed("d-200-t6", mut={"kanit": KN(0, "0", 0)})
        t("T6 kanit[].exit string -> FAIL", failed(p.run("d-200-t6"), "exit int"))
        p = reviewed("d-200-t7", mut={"kanit": KN(0, True, 0)})
        t("T7 kanit[].exit True (bool) -> FAIL", failed(p.run("d-200-t7"), "exit int"))
        p = reviewed("d-200-t8", mut={"kanit": KN(0, 0, 0)[:2] + [{"komut": "raporda-olmayan-komut-zz", "exit": 0}]})
        t("T8 komut raporda gecmiyor -> FAIL", failed(p.run("d-200-t8"), "raporunda metin"))
        p = reviewed("d-200-t9")
        t("T9 yeni sema tam ve gecerli (model kimlikleri + 3 kanit, raporda metin) -> PASS", p.run("d-200-t9").fail == 0)
        p = reviewed("d-200-t10", mut={"builder_model": "devin/\ud800tek-vekil"})
        t("T10 model adi yalniz vekil iceriyor -> kapi cokmeden FAIL", failed(p.run("d-200-t10"), "<=120 karakter") or failed(p.run("d-200-t10"), "metin olarak"))
        p = reviewed("d-200-yuksek", yuksek=1)
        t("G15 review'da YUKSEK=1 -> FAIL", failed(p.run("d-200-yuksek"), "YUKSEK bulgu"))
        # --- D-236 G-1/G-2/G-3 negatif testleri
        p = reviewed("d-200-verdict-sapma", mut={"yuksek": 0})  # govde 0 ama json farkli senaryo icin ozel kurulum asagida
        qx = reviewed("d-200-verdict-x", yuksek=1)  # govdede YUKSEK 1
        # json'da yuksek 0'a cek (govdeyle uyusmazlik): mut yuksek'i ezemedigi icin commit sonrasi duzeltme yerine dogrudan mut ile:
        qx2 = reviewed("d-200-verdict-mismatch", yuksek=1, mut={"yuksek": 0})
        t("G80 govde verdict (yuksek 1) ile json (0) uyusmuyor -> FAIL (D-236 G-2)", failed(qx2.run("d-200-verdict-mismatch"), "verdict"))
        qb = reviewed("d-200-baska-review", extra={"superagent/04_docs_memory_context/qa_reports/D-199-review.json": "{}"})
        t("G81 baska kararin review kaydi degisti -> FAIL (D-236 G-1)", failed(qb.run("d-200-baska-review"), "frozen_src_m"))
        qr = reviewed("d-200-baska-rapor", extra={"superagent/03_briefs/D-199_INDEPENDENT_REVIEW.md": "x"})
        t("G82 baska kararin review raporu degisti -> FAIL (D-236 G-1)", failed(qr.run("d-200-baska-rapor"), "frozen_src_m"))
        qm = reviewed("d-200-marker", extra={LOG: "| ID | Karar |\n| **D-100** | eski | ICRA | CLOSED |\n<<<<<<< HEAD\n| **D-200** | yeni | ICRA | CLOSED |\n=======\n| **D-200** | diger |\n>>>>>>> master\n"})
        t("G83 DECISION_LOG'da conflict marker -> FAIL (D-236 G-3)", failed(qm.run("d-200-marker"), "conflict marker"))
        # G86: setext baslik altcizgisi (yalniz =======, <<<<<<< yok) gecerli markdown — PASS olmali
        qs = reviewed("d-200-setext", extra={LOG: "Bir Baslik\n=======\n| ID | Karar |\n| **D-200** | yeni | ICRA | CLOSED |\n"})
        t("G86 setext altcizgi yanlis-pozitif degil (D-236 G-3)", qs.run("d-200-setext").fail == 0)
        # G87: yarim-temizlenmis diff3 — ||||||| tek basina kaldi -> FAIL
        qy = reviewed("d-200-yarim", extra={LOG: "| ID | Karar |\n| **D-200** | yeni | ICRA | CLOSED |\n||||||| abc1234\n"})
        t("G87 yarim-temizlenmis diff3 ||||||| -> FAIL (D-236 G-3)", failed(qy.run("d-200-yarim"), "conflict marker"))
        # G88: sona sahte verdict satiri ekleme atagi -> FAIL (tek-eslesme kurali)
        qc = reviewed("d-200-cift", body_extra="YUKSEK: 0 ORTA: 0 DUSUK: 0\n")
        t("G88 cift verdict satiri (sahte son satir) -> FAIL (D-235 G-6)", failed(qc.run("d-200-cift"), "verdict"))
        # G89: tests bos liste -> FAIL (sifir-olcum kapisi)
        # G91: tests yalniz OZEL girdiler -> FAIL (D-235 G-9)
        qz = reviewed("d-200-ozel-atlatma")
        import json as _j3
        qz.commit({BRIEFS + "D-200_allowlist.json": _j3.dumps({"decision": "D-200", "unfrozen": uf, "tests": ["journal_sha_unchanged", "cors_H18_H23"]})})
        t("G91 tests yalniz OZEL girdiler -> FAIL (D-235 G-9)", failed(qz.run("d-200-ozel-atlatma"), "OZEL-disi"))
        # G90: review artefakti silme -> FAIL (D-235 G-8)
        qx = reviewed("d-200-artefakt-sil")
        qx.commit({rv: None})
        t("G90 review kaydi silme -> FAIL (D-235 G-8)", failed(qx.run("d-200-artefakt-sil"), "silme-tespiti"))
        qb = reviewed("d-200-tests-bos")
        import json as _j2
        alp2 = BRIEFS + "D-200_allowlist.json"
        qb.commit({alp2: _j2.dumps({"decision": "D-200", "unfrozen": uf, "tests": []})})
        t("G89 tests bos liste -> FAIL (D-235 G-7)", failed(qb.run("d-200-tests-bos"), "bos degil"))
        # D-236 G-4/G-5 negatif testleri
        qn = reviewed("d-200-tests-null")
        # allowlist'i tests:null ile yeniden yaz — decision() ilk commit'te duzgun yazmisti; simdi boz
        import json as _j
        alp = BRIEFS + "D-200_allowlist.json"
        bozuk = _j.dumps({"decision": "D-200", "unfrozen": uf, "tests": None})
        qn.commit({alp: bozuk})
        t("G84 tests:null kapiyi cokertmeden FAIL (D-236 G-4)", failed(qn.run("d-200-tests-null"), "tests alani liste"))
        qd = repo(); qd.branch("devin/9-docs"); qd.commit({"superagent/03_briefs/D-150_INDEPENDENT_REVIEW.md": "sahte temiz review\n"})
        t("G85 docs-only PR review artefakti degistiremez -> FAIL (D-236 G-5)", failed(qd.run("devin/9-docs"), "review artefakti"))
        p = reviewed("d-200-delta"); p.commit({"tools/office_control.py": "c = 3\n"})
        t("G16 review'dan sonra kod degisti -> FAIL (delta review gerekli)", failed(p.run("d-200-delta"), "DELTA REVIEW"))
        p = reviewed("d-200-kapanis"); p.commit({BRIEFS + "D-200_REPORT.md": "# rapor\n", LOG: p.LOG0 + "| **D-200** | yeni | ICRA | CLOSED |\n| **D-200b** | ek satir | ICRA | - |\n"})
        t("G17 review'dan sonra yalniz kapanis yollari (rapor + DECISION_LOG append) -> PASS", p.run("d-200-kapanis").fail == 0)
        p = repo(); p.branch("d-200-log"); f = p.decision("200", [al, vs]); f[LOG] = "| ID | Karar |\n| **D-100** | DEGISTI | ICRA | CLOSED |\n| **D-200** | yeni | ICRA | CLOSED |\n"; p.commit(f)
        t("G18 DECISION_LOG'da eski satir yeniden yazildi = korunan yol -> FAIL", failed(p.run("d-200-log"), "review kaydi var"))
        p = repo(); p.branch("d-200-geride"); f = p.decision("200", [al, vs, "tools/x.py"]); f["tools/x.py"] = "x = 2\n"; p.commit(f)
        p.g("checkout", "-q", "master"); p.commit({"docs/readme.md": "# ileri\n"}); p.g("checkout", "-q", "d-200-geride")
        t("G19 dal guncel degil (base ilerledi) -> FAIL", failed(p.run("d-200-geride"), "dal guncel"))
        p = repo(); p.branch("d-200-reg"); f = p.decision("200", [al, vs, REGRESSION]); f[REGRESSION] = "a 3\n"; p.commit(f)
        t("G20 regresyon listesinden modul cikarildi -> FAIL", failed(p.run("d-200-reg"), "regresyon listesi"))
        p = repo(); p.branch("d-200-reg2"); f = p.decision("200", [al, vs, REGRESSION]); f[REGRESSION] = "a 1\nb 2\n"; p.commit(f)
        t("G21 asgari self-test sayisi dusuruldu -> FAIL", failed(p.run("d-200-reg2"), "regresyon listesi"))

        def with_tests(name, tests):
            q = repo(); q.branch(name)
            alj = json.dumps({"decision": "D-200", "unfrozen": ["tools/x.py", LOG], "tests": tests})
            q.commit({BRIEFS + "D-200_allowlist.json": alj,
                      "scripts/office_verifier_d200.ps1": q.VER.replace("D-NNN", "D-200"),
                      LOG: q.LOG0 + "| **D-200** | yeni | ICRA | CLOSED |\n", "tools/x.py": "x = 2\n"})
            return q
        p = with_tests("d-200-taban", ["zzz_yok"])
        t("G69 tabansiz tests modulu -> FAIL (D-236)", failed(p.run("d-200-taban"), "tabaninda"))
        p = with_tests("d-200-taban2", ["a", "cors_H18_H23", "journal_sha_unchanged"])
        t("G70 tabandaki modul + ozel adlar (cors/journal_sha) -> taban kurali FAIL etmez (D-236)", not failed(p.run("d-200-taban2"), "tabaninda"))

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
        PRS, JOBS = [{"base": {"ref": "master"}}], [{"name": "gate", "conclusion": "success"}, {"name": "ubuntu", "conclusion": "success"}]

        def info(x, **kw):
            d = {"conclusion": "success", "head_sha": x, "path": WORKFLOW, "event": "pull_request", "pull_requests": PRS, "jobs": JOBS,
                 "head_branch": "d-200-kayit"}
            d.update(kw); return d
        good = lambda x, **kw: (lambda repo_, rid: info(x, **kw))
        p, x = recorded("d-200-kayit")
        t("G22 CI kanitli verify kaydi + run success/head_sha esit -> PASS", p.run("d-200-kayit", good(x)).fail == 0)
        t("G23 ayni kayit, run conclusion=failure -> FAIL",
          failed(p.run("d-200-kayit", good(x, conclusion="failure")), "conclusion=success"))
        t("G24 ayni kayit, run baska commit'e ait -> FAIL", failed(p.run("d-200-kayit", good("0" * 40)), "head_sha"))
        t("G25 run bilgisi okunamiyor (token/gh yok) -> FAIL (fail-closed)", failed(p.run("d-200-kayit", None), "run bilgisi"))
        p, x = recorded("d-200-sahte", mut=lambda rec: rec.update(tree_sha="1" * 40))
        r = p.run("d-200-sahte", good(x, head_branch="d-200-sahte"))
        t("G26 kayit govdesi degistirildi -> FAIL (record_sha256 + tree_sha)", failed(r, "record_sha256") and failed(r, "tree_sha"))
        p, x = recorded("d-200-aktor", actor="rubi-verifier")
        t("G27 PR'da CI kanitsiz PASS kaydi (baska verifier_actor) -> FAIL", failed(p.run("d-200-aktor", good(x, head_branch="d-200-aktor")), "yalniz CI kanitli"))
        p, x = recorded("d-200-failkayit", actor="rubi-verifier", verdict="FAIL")
        t("G28 FAIL kaydi eklemek serbest -> PASS", p.run("d-200-failkayit", good(x, head_branch="d-200-failkayit")).fail == 0)
        p, x = recorded("d-200-sonra"); p.commit({"tools/x.py": "x = 3\n"})
        t("G29 olcumden sonra kod degisti -> FAIL", failed(p.run("d-200-sonra", good(x, head_branch="d-200-sonra")), "olculen commit'ten sonra"))
        t("G30 pmatch: dizin deseni; korunan yol eslesmesi harf DUYARSIZ", pmatch("scripts/a/b.ps1", ["scripts/**"]) and pmatch("Scripts/a.ps1", ["scripts/**"])
          and pmatch("AGENTS.md", ["AGENTS.md"]) and pmatch("agents.MD", ["AGENTS.md"]) and not pmatch("tools/x.py", ["scripts/**", "AGENTS.md"]))
        t("G31 rec_hash record_sha256 alanindan bagimsiz", rec_hash({"a": 1}) == rec_hash({"a": 1, "record_sha256": "x"}))
        p, x = recorded("d-200-repo"); os.environ["GITHUB_REPOSITORY"] = "baska/repo"
        r = p.run("d-200-repo", good(x, head_branch="d-200-repo")); os.environ.pop("GITHUB_REPOSITORY", None)
        t("G34 run_url baska repoya ait -> FAIL", failed(r, "run_url bu repoya ait"))
        p = reviewed("d-200-logyaz"); p.commit({LOG: "| ID | Karar |\n| **D-100** | DEGISTI | ICRA | CLOSED |\n| **D-200** | yeni | ICRA | CLOSED |\n"})
        t("G35 review'dan sonra DECISION_LOG'da eski satir yeniden yazildi -> FAIL (delta review)", failed(p.run("d-200-logyaz"), "DELTA REVIEW"))
        # --- R2 (delta review 5ecc9cc): N-1, N-2, N-4, N-7, O-5, O-6
        p = repo(); p.branch("d-200-cakisma"); p.commit(p.decision("200", [al, vs, "Tools/office_control.py"])); p.raw_commit({"Tools/office_control.py": "EVIL = 1\n"})
        r = p.run("d-200-cakisma")
        t("G36 korunan dosyanin harf varyanti yeni yol olarak eklendi -> FAIL (cakisma) + korunan yol sayilir",
          failed(r, "harf varyanti") and any("[KRITIK]" in l and "Tools/office_control.py" in l for l in r.lines))
        p = repo(); p.branch("d-200-varyant"); p.commit(p.decision("200", [al, vs, "tools/X.py", "tools/x.py"])); p.raw_commit({"tools/X.py": "x = 9\n"}, dels=["tools/x.py"])
        t("G37 base'deki yol silinip harf varyanti eklendi (cakisma yok) -> FAIL", failed(p.run("d-200-varyant"), "harf varyanti"))
        p = repo(); p.branch("d-200-dizin"); p.commit(p.decision("200", [al, vs, "Tools/yeni.py"])); p.raw_commit({"Tools/yeni.py": "y = 1\n"})
        t("G38 var olan dizinin harf varyanti altina yeni dosya -> FAIL", failed(p.run("d-200-dizin"), "harf varyanti"))
        p = repo(); p.branch("d-200-symlink"); p.commit(p.decision("200", [al, vs, "docs/link.md"])); p.raw_commit({"docs/link.md": ("120000", "../tools/x.py")})
        t("G39 degisen yol symlink -> FAIL", failed(p.run("d-200-symlink"), "normal dosya"))
        p = repo(); p.branch("devin/3-md"); p.commit({"docs/readme.md": "# r2\n"})
        t("G40 karar ID'siz PR dokuman dizini DISINDA *.md degistirdi -> FAIL", failed(p.run("devin/3-md"), "docs-only"))
        p = repo(); p.branch("devin/4-talimat"); p.commit({"superagent/03_briefs/CLAUDE.md": "# talimat\n"})
        t("G41 karar ID'siz PR ajan talimat dosyasi (korunan desen) ekledi -> FAIL", failed(p.run("devin/4-talimat"), "korunan yol yalniz"))
        p = reviewed("d-200-gerial", extra={"tools/x.py": "x = 2\n"}); p.commit({"tools/x.py": "x = 1\n"})
        t("G42 review'dan sonra incelenmis degisiklik base'e GERI ALINDI -> FAIL (delta review)", failed(p.run("d-200-gerial"), "DELTA REVIEW"))
        p = reviewed("d-200-silme", extra={"scripts/guard.ps1": "exit 0\n"}); p.commit({"scripts/guard.ps1": None})
        t("G43 review'dan sonra incelenmis YENI dosya silindi -> FAIL (delta review)", failed(p.run("d-200-silme"), "DELTA REVIEW"))
        p = reviewed("d-200-baseileri"); p.g("checkout", "-q", "master"); p.commit({"tools/x.py": "x = 5\n"}); p.g("checkout", "-q", "d-200-baseileri")
        p.g("merge", "-q", "--no-edit", "master")
        t("G44 review'dan sonra yalniz base ilerledi ve dala merge edildi -> PASS (delta gerekmez)", p.run("d-200-baseileri").fail == 0)
        p = reviewed("d-200-url", url="https://example.invalid/s")
        t("G45 review session_url reviewer turunun deseninde degil -> FAIL", failed(p.run("d-200-url"), "session_url"))
        rf = lambda ad, needle, **kw: failed(reviewed(ad, **kw).run(ad), needle)
        t("G59 review kaydinda `reviewer` alani yok / enum disi -> FAIL",
          rf("d-200-rv1", "`reviewer` alani", mut={"reviewer": None}) and rf("d-200-rv2", "`reviewer` alani", mut={"reviewer": "gpt"})
          and rf("d-200-rv3", "`reviewer` alani", mut={"reviewer": "Claude"}))
        t("G60 review kaydinda `builder` alani yok / gecersiz -> FAIL",
          rf("d-200-bl1", "`builder` alani", mut={"builder": None}) and rf("d-200-bl2", "`builder` alani", mut={"builder": "Devin "})
          and rf("d-200-bl3", "`builder` alani", mut={"builder": "devin\n"}))
        t("G61 reviewer == builder -> FAIL (claude/claude, human/human)",
          rf("d-200-ayni1", "reviewer != builder", mut={"builder": "claude"})
          and rf("d-200-ayni2", "reviewer != builder", mut={"reviewer": "human", "builder": "human", "session_url": ""}))
        t("G62 builder reviewer'in alt kimligi (claude-code / claude) -> FAIL", rf("d-200-alt", "reviewer != builder", mut={"builder": "claude-code"}))
        p = reviewed("d-200-dss", url=SURL, mut={"reviewer": "devin-separate-session", "builder": "kilo"}); r = p.run("d-200-dss")
        t("G63 guvenlik-kritik PR'da reviewer = devin-separate-session (gecerli Devin URL'si, farkli builder) -> FAIL",
          failed(r, "guvenlik-kritik PR: reviewer yalniz") and r.fail == 1)
        t("G64 session_url baska turun deseninde (claude + Devin URL'si; claude + bos) -> FAIL",
          rf("d-200-url2", "session_url", url=SURL) and rf("d-200-url3", "session_url", mut={"session_url": None})
          and rf("d-200-url4", "session_url", url=CURL + "\n"))
        p = reviewed("d-200-insan", mut={"reviewer": "human", "session_url": None})
        t("G65 reviewer = human, session_url yok, report_sha256 gecerli -> PASS", p.run("d-200-insan").fail == 0)
        t("G66 reviewer = human ama report_sha256 yok / yanlis -> FAIL",
          rf("d-200-insan2", "report_sha256", mut={"reviewer": "human", "session_url": "", "report_sha256": None})
          and rf("d-200-insan3", "report_sha256", mut={"reviewer": "human", "session_url": "", "report_sha256": "0" * 64}))
        p = reviewed("d-200-ops", url=SURL, mut={"reviewer": "devin-separate-session"}, kritik=False); r = p.run("d-200-ops")
        t("G67 korunan yola dokunmayan kararli PR + devin-separate-session kaydi -> PASS (kayit yine de olculur)",
          r.fail == 0 and any("reviewer != builder" in l for l in r.lines) and not any("guvenlik-kritik PR" in l for l in r.lines))
        t("G68 korunan yola dokunmayan PR'daki istege bagli kayitta reviewer == builder / YUKSEK > 0 -> FAIL",
          rf("d-200-ops2", "reviewer != builder", mut={"builder": "claude"}, kritik=False) and rf("d-200-ops3", "YUKSEK", yuksek=1, kritik=False))
        # --- D-183 R01..R10: reviewer kayit defteri (yalniz TRUST'tan okunur; fallback YOK)
        REG0 = [{"kimlik": "claude", "url_tipi": "claude_session", "kritik": True}, {"kimlik": "human", "url_tipi": "bos_ya_da_https", "kritik": True}, {"kimlik": "devin-separate-session", "url_tipi": "devin_session", "kritik": False}]
        jreg = lambda reviewers, version=1: json.dumps({"version": version, "reviewers": reviewers})

        def regvar(name, icerik, **kw):
            """Defter varyasyonu: gecici daldan TRUST (origin/master) ilerletilir; master ve PR dali DEGISMEZ (defter TRUST'tan okunur)."""
            q = reviewed(name, **kw); q.g("checkout", "-q", "-b", "trust-tmp", "master")
            q.raw_commit({} if icerik is None else {REGISTRY: icerik}, (REGISTRY,) if icerik is None else ())
            q.g("update-ref", "refs/remotes/origin/master", "trust-tmp"); q.g("checkout", "-q", name); return q
        rvar = lambda ad, needle, icerik, **kw: failed(regvar(ad, icerik, **kw).run(ad), needle)
        t("R01 defter TRUST'ta yok -> FAIL (fail-closed; eski demete donulmez)", rvar("d-200-rk1", "kayit defteri", None))
        t("R02 defter bozuk JSON -> FAIL (fail-closed)", rvar("d-200-rk2", "kayit defteri", "{bozuk"))
        t("R03 defter version != 1 -> FAIL", rvar("d-200-rk3", "kayit defteri", jreg(REG0, version=2)))
        t("R04 kimlik defterde yok (claude kaydi silindi) -> FAIL", rvar("d-200-rk4", "defterde kayitli", jreg(REG0[1:])))
        t("R05 kritik alani eksik -> FAIL", rvar("d-200-rk5", "kritik=TAM True", jreg([{k: v for k, v in REG0[0].items() if k != "kritik"}] + REG0[1:])))
        t("R06 kritik truthy ama True degil ('evet') -> FAIL", rvar("d-200-rk6", "kritik=TAM True", jreg([dict(REG0[0], kritik="evet")] + REG0[1:])))
        t("R07 url_tipi enum disi ('hayir') -> FAIL", rvar("d-200-rk7", "url_tipi", jreg([dict(REG0[0], url_tipi="hayir")] + REG0[1:])))
        t("R08 url_tipi uyusmuyor (claude + devin_session) -> FAIL", rvar("d-200-rk8", "url_tipi", jreg([dict(REG0[0], url_tipi="devin_session")] + REG0[1:])))
        t("R09 kritik olmayan kimlik kritik PR'da -> FAIL", rvar("d-200-rk9", "guvenlik-kritik PR", jreg(REG0), url=SURL, mut={"reviewer": "devin-separate-session"}))
        t("R10 gecerli defter + human (bos URL) kritik PR -> PASS", regvar("d-200-rk10", jreg(REG0), mut={"reviewer": "human", "session_url": None}).run("d-200-rk10").fail == 0)
        p = reviewed("d-200-atif", cite=False)
        t("G46 review raporu reviewed_sha'yi icermiyor -> FAIL", failed(p.run("d-200-atif"), "metin olarak"))
        p, x = recorded("d-200-olay")
        ol = lambda **kw: good(x, **dict({"head_branch": "d-200-olay"}, **kw))
        t("G47 verify kaydindaki run push olayina ait -> FAIL", failed(p.run("d-200-olay", ol(event="push", pull_requests=[])), "pull_request kosusu"))
        t("G48 verify kaydindaki run baska base'e acilmis PR'a ait -> FAIL",
          failed(p.run("d-200-olay", ol(pull_requests=[{"base": {"ref": "baska"}}])), "pull_request kosusu"))
        t("G51 ayni daldan IKI acik PR (biri baska base'e) -> FAIL (tek kayit sarti)",
          failed(p.run("d-200-olay", ol(pull_requests=PRS + [{"base": {"ref": "baska"}}])), "pull_request kosusu"))
        t("G52 run baska dalin kosusu -> FAIL", failed(p.run("d-200-olay", ol(head_branch="baska-dal")), "pull_request kosusu"))
        t("G53 run'da gate job'u yok ya da success degil -> FAIL", failed(p.run("d-200-olay", ol(jobs=[{"name": "gate", "conclusion": "failure"}])), "`gate` job'u")
          and failed(p.run("d-200-olay", ol(jobs=[{"name": "ubuntu", "conclusion": "success"}])), "`gate` job'u") and p.run("d-200-olay", ol()).fail == 0)
        p = repo(); p.branch("d-200-ignore"); p.commit(p.decision("200", [al, vs, "superagent/.env", "superagent/x.token"]))
        p.raw_commit({"superagent/.env": "K=1\n", "superagent/x.token": "t\n"})
        r = p.run("d-200-ignore")
        t("G54 .gitignore'lu yol izlenmeye alindi (.env, *.token) -> FAIL", failed(r, ".gitignore desenine") and sum(".gitignore'lu yol" in l for l in r.lines) == 2)
        adlar = ["tools/OFFICE~1.PY", "tools/office_control.py.", "tools/x.py ", "tools/x.py::$DATA", "tools\\x.py", "docs/aux.md", "docs/a?.md"]
        t("G55 unsafe_name: 8.3 takma adi, sonu nokta/bosluk, ADS, ters bolu, ayrilmis ad, joker -> guvensiz; normal yollar guvenli",
          all(unsafe_name(a) for a in adlar) and not any(unsafe_name(a) for a in ["tools/office_control.py", "agentos22-23.11.md", ".github/CODEOWNERS", "a b/c-d_e.f.md"]))
        p = repo(); p.branch("d-200-takma"); p.commit(p.decision("200", [al, vs, "tools/OFFICE~1.PY"])); p.raw_commit({"tools/OFFICE~1.PY": "EVIL = 1\n"})
        t("G56 8.3 takma adli yol eklendi -> FAIL", failed(p.run("d-200-takma"), "Windows'ta guvenli"))
        p = repo(); p.branch("d-200-kok"); f = p.decision("200", [al, vs, "OFIS_AC.cmd"]); f["OFIS_AC.cmd"] = "@echo off\n"; p.commit(f)
        t("G57 kok dizinde *.md olmayan dosya = korunan yol (review kaydi ister)", failed(p.run("d-200-kok"), "review kaydi var"))
        p = repo(); p.g("checkout", "-q", "-b", "hedef", "master"); p.commit({REGRESSION: "a 3\nb 2\nc 4\n"}); p.g("update-ref", "refs/remotes/origin/master", "master")
        p.g("checkout", "-q", "-b", "d-200-alt", "hedef"); f = p.decision("200", [al, vs, REGRESSION]); f[REGRESSION] = "a 3\nb 2\n"; p.commit(f)
        r = gate(p.root, "hedef", "HEAD", "d-200-alt", r=R(quiet=True))
        t("G58 hedef dal (master degil) regresyon tabanini artirmis, PR onu dusurdu -> FAIL (taban = master ile base'in birlesimi)", failed(r, "regresyon listesi"))
        p = repo(); p.branch("d-200-logsuz"); f = p.decision("200", [al, vs, "tools/x.py"]); f["tools/x.py"] = "x = 2\n"; del f[LOG]; p.commit(f)
        t("G49 karar PR'inda DECISION_LOG satiri yok -> FAIL (karar kapanmamis)", failed(p.run("d-200-logsuz"), "KAPANMAMIS"))
        with open(os.path.join(ROOT, *PROTECTED.split("/")), "rb") as fh: real = lines_of(fh.read())
        must = [".github/workflows/verify.yml", ".github/CODEOWNERS", "AGENTS.md", "scripts/ci_gate.py", "scripts/ofis_ac.ps1", "scripts/ci_protected_paths.txt",
                "tools/office_control.py", "Tools/Office_Control.py", "tools/role_gate.py", "office3d/office3d_console.js", "office3d/index.html",
                "office3d/vendor/three.module.min.js", "office3d/serve.py", "superagent/00_charter/ROLE_SEPARATION.md", "superagent/05_skills/skill_x.md",
                "CLAUDE.md", "alt/dizin/CLAUDE.md", "superagent/03_briefs/SKILL.md", ".kilocode/rules/x.md", ".claude/settings.json", ".devin/skills/x.md", ".gitignore",
                ".mcp.json", ".vscode/tasks.json", "QWEN.md", ".qwen/settings.json", ".clinerules", ".kilocodemodes", ".windsurfrules", ".roo/rules/x.md", ".gitattributes",
                "scripts/x.cmd", "scripts/yeni.py", "scripts/office3d_harness.mjs", "tools/approvals.py", "tools/exec_policy.json", ".env"]
        free = ["superagent/03_briefs/D-200_BRIEF.md", "tools/memory.py", "external_refs/NOTICE.md", "agentos22-23.11.md"]
        t("G50 GERCEK korunan liste: kapi, kontrol duzlemi, viewer, skill ve ajan talimat yollari korunur; brief/rapor korunmaz",
          all(is_protected(x, real) for x in must) and is_protected("OFIS_AC.cmd", real) and not any(is_protected(x, real) for x in free))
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
