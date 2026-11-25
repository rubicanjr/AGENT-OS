#!/usr/bin/env python3
"""D-182 brief on-kontrolu: stdlib-only, SALT-OKUR, ag YOK.
Kullanim: python3 tools/brief_precheck.py <brief_yolu> [--dal <ref>]
Mekanik olarak yanlis olani arar; brief'i onaylamaz. subprocess yalniz git okuma komutlaridir.
"""
import ast, io, json, os, re, shutil, subprocess, sys, tempfile
from contextlib import redirect_stdout
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREFIXES = ("superagent/", "tools/", "scripts/", "office3d/", ".github/")
READ_GIT = {"ls-tree", "show", "rev-parse", "grep", "log"}
EXT = r"(?:py|md|json|txt|ya?ml|ps1|sh|js)"
PATH_RE = re.compile(r"(?<![\w./-])((?:superagent|tools|scripts|office3d|\.github)/[^\s`\"'<>()\[\]{},;]+)")
BACKTICK_RE = re.compile(r"`([^`\n]+)`")
BASENAME_RE = re.compile(r"^[A-Za-z0-9_.-]+\." + EXT + r"$")
LINE_RE = re.compile(r"(?<![\w/.-])([A-Za-z0-9_./-]+\." + EXT + r"):(\d{1,5})(?!\d)")
ANGLE_RE = re.compile(r"<([A-Za-z][A-Za-z0-9_.-]*)>")
HTML = {"div", "span", "p", "br", "html", "body", "table", "tr", "td", "th", "code", "pre", "script", "style"}
SCAN_WORDS = ("tarandi", "olculdu", "baglasim")
def say(s): print(str(s).encode("ascii", "backslashreplace").decode("ascii"), flush=True)
def git(args):
    if not args or args[0] not in READ_GIT:
        return 2, b""
    try:
        p = subprocess.run(["git", "--no-optional-locks", "-C", ROOT] + list(args), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return 2, b""
    return p.returncode, p.stdout
def valid_ref(ref): return git(["rev-parse", "--verify", ref + "^{commit}"])[0] == 0
def tree_paths(ref):
    rc, out = git(["ls-tree", "-r", "--name-only", "-z", ref])
    if rc != 0:
        return None
    return set(x.decode("utf-8", "surrogateescape") for x in out.split(b"\0") if x)
def blob_lines(ref, path):
    rc, out = git(["show", ref + ":" + path])
    if rc != 0:
        return None
    return len(out.decode("utf-8", "surrogateescape").splitlines())
def clean_path(p): return re.sub(r":\d+$", "", p.strip().strip("`\"'")).rstrip(".,);]")
def concrete(p):
    b = os.path.basename(p)
    return (p.startswith(PREFIXES) and not p.endswith("/") and "." in b and
            not any(x in p for x in ("*", "<", ">", "{", "}", "NNN")))
def candidates(text, tree):
    out = set()
    for m in PATH_RE.finditer(text):
        p = clean_path(m.group(1))
        if concrete(p):
            out.add(p)
    for bt in BACKTICK_RE.findall(text):
        p = clean_path(bt.strip())
        if concrete(p):
            out.add(p)
        elif BASENAME_RE.match(p) and "NNN" not in p:
            hit = [x for x in tree if os.path.basename(x) == p]
            out.add(hit[0] if len(hit) == 1 else p)
    return out
def load_allowlist(brief_path):
    name = os.path.basename(brief_path)
    m = re.match(r"(D-\d+)_BRIEF\.md$", name)
    if not m:
        return None, None, "brief adi D-NNN_BRIEF.md biciminde degil"
    ap = os.path.join(os.path.dirname(os.path.abspath(brief_path)), m.group(1) + "_allowlist.json")
    if not os.path.isfile(ap):
        return None, m.group(1), "allowlist yok"
    try:
        with open(ap, encoding="utf-8-sig") as f:
            return json.load(f), m.group(1), None
    except (OSError, UnicodeDecodeError, ValueError):
        return None, m.group(1), "allowlist bozuk JSON"
def add(res, sev, kod, parca, msg):
    row = (sev, kod, parca, msg)
    if row not in res: res.append(row)
def k1(text, ref, tree, unfrozen, res):
    unbase = {os.path.basename(x) for x in unfrozen}
    for p in sorted(candidates(text, tree)):
        if p in tree or p in unfrozen or ("/" not in p and os.path.basename(p) in unbase):
            continue
        lines = [ln for ln in text.splitlines() if p in ln or os.path.basename(p) in ln]
        yeni = any("yeni dosya" in ln.lower() for ln in lines)
        if not yeni:
            add(res, "BULGU", "K1", p, "anilan yol ref icinde yok ve YENI dosya/allowlist kapsaminda degil")
def resolve_path(path, tree):
    if "/" in path: return path
    hit = [x for x in tree if os.path.basename(x) == path]
    return hit[0] if len(hit) == 1 else path
def k2(text, ref, tree, res):
    seen = set()
    for m in LINE_RE.finditer(text):
        raw, no = m.group(1), int(m.group(2))
        p = resolve_path(clean_path(raw), tree)
        if (p, no) in seen:
            continue
        seen.add((p, no))
        n = blob_lines(ref, p)
        if n is None:
            add(res, "BULGU", "K2", raw + ":" + str(no), "dosya ref icinde cozulmuyor")
        elif no < 1 or no > n:
            add(res, "BULGU", "K2", p + ":" + str(no), "satir numarasi dosya sinirlari disinda")
def k3(text, res):
    inside = False
    for ln in text.splitlines():
        if ln.strip().startswith("```"):
            inside = not inside
            continue
        if not inside:
            continue
        for m in ANGLE_RE.finditer(ln):
            tag = m.group(1)
            before = ln[:m.start()]
            if tag.lower() in HTML or ("</" + tag.lower() + ">" in ln.lower()):
                continue
            if re.search(r"(?:^|\s)\d?>+\s*$", before):
                add(res, "UYARI", "K3", "<" + tag + ">", "kabuk yonlendirmesi olabilir; mekanik bulgu verilmedi")
            else:
                add(res, "BULGU", "K3", "<" + tag + ">", "kod blogunda yer tutucu kalibi var")
def k4(text, res):
    low = text.lower()
    need = [("git fetch", "git fetch"), ("git pull --ff-only|git merge origin/master", "guncelleme komutu"), ("git merge-base --is-ancestor", "merge-base kontrolu")]
    for needle, label in need:
        if "|" in needle:
            ok = any(x in low for x in needle.split("|"))
        else:
            ok = needle in low
        if not ok:
            add(res, "BULGU", "K4", label, "Faz A taban blogu ogesi eksik")
def k5(text, frozen, res):
    for f in frozen:
        if not isinstance(f, str) or f.endswith("/") or "*" in f:
            continue
        base = os.path.basename(f)
        hit = [ln.lower() for ln in text.splitlines() if f in ln or base in ln]
        if not any(any(w in ln for w in SCAN_WORDS) for ln in hit):
            add(res, "UYARI", "K5", f, "donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi")
def k6(al, did, err, res):
    if err:
        sev = "UYARI" if err == "allowlist yok" else "BULGU"
        add(res, sev, "K6", did or "allowlist", err)
        return
    if not isinstance(al, dict):
        add(res, "BULGU", "K6", "allowlist", "allowlist JSON nesnesi degil")
        return
    unf, frozen, limits = al.get("unfrozen"), al.get("frozen"), al.get("limits")
    if al.get("decision") != did:
        add(res, "BULGU", "K6", "decision", "allowlist decision brief adindaki kararla ayni degil")
    if not isinstance(unf, list) or not all(isinstance(x, str) for x in unf):
        add(res, "BULGU", "K6", "unfrozen", "unfrozen metin listesi degil")
        unf = []
    if not isinstance(frozen, list) or not all(isinstance(x, str) for x in frozen):
        frozen = []
    if not isinstance(limits, dict):
        add(res, "BULGU", "K6", "limits", "limits nesnesi degil")
        limits = {}
    for p in limits:
        if p not in unf:
            add(res, "BULGU", "K6", p, "limits anahtari unfrozen icinde degil")
    for p in sorted(set(unf).intersection(frozen)):
        add(res, "BULGU", "K6", p, "yol hem frozen hem unfrozen icinde")
def precheck(brief_path, ref):
    with open(brief_path, encoding="utf-8-sig") as f:
        text = f.read()
    tree = tree_paths(ref)
    if tree is None:
        return None
    al, did, alerr = load_allowlist(brief_path)
    unf = al.get("unfrozen", []) if isinstance(al, dict) else []
    frozen = al.get("frozen", []) if isinstance(al, dict) else []
    res = []
    k1(text, ref, tree, set(unf), res)
    k2(text, ref, tree, res)
    k3(text, res)
    k4(text, res)
    k5(text, frozen, res)
    k6(al, did, alerr, res)
    return res
def emit(rows):
    nbul = sum(1 for r in rows if r[0] == "BULGU")
    nuya = sum(1 for r in rows if r[0] == "UYARI")
    for sev, kod, parca, msg in rows:
        say("%s-%s %s :: %s" % (kod, sev, parca, msg))
    say("NOT brief_precheck :: Bu arac brief'i onaylamaz; cikis 0 'brief dogru' demek degildir.")
    say("BULGU=%d UYARI=%d" % (nbul, nuya))
    return 1 if nbul else 0
def usage():
    say("KULLANIM python3 tools/brief_precheck.py <brief_yolu> [--dal <ref>]")
    return 2
def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    if len(argv) not in (1, 3) or (len(argv) == 3 and argv[1] != "--dal"):
        return usage()
    bp = argv[0]
    ref = argv[2] if len(argv) == 3 else "origin/master"
    if not os.path.isfile(bp) or not valid_ref(ref):
        return usage()
    rows = precheck(bp, ref)
    if rows is None:
        say("GIRDI-HATASI ref :: ls-tree okunamadi")
        return 2
    return emit(rows)
def base_brief(extra=""): return "# D-900 BRIEF\n\ngit fetch\ngit pull --ff-only\ngit merge-base --is-ancestor\n" + extra
def self_test():
    tmp = tempfile.mkdtemp(prefix="_brief_precheck_", dir=ROOT)
    res = []
    def t(name, ok): res.append(bool(ok)); say(("[OK]   " if ok else "[FAIL] ") + name)
    def mk(txt, al=None, name="D-900_BRIEF.md"):
        p = os.path.join(tmp, name)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        ap = os.path.join(tmp, "D-900_allowlist.json")
        if al is None and os.path.exists(ap): os.remove(ap)
        if al is not None:
            with open(ap, "w", encoding="utf-8", newline="\n") as f:
                f.write(al if isinstance(al, str) else json.dumps(al))
        return p
    def run(txt, al=None): return precheck(mk(txt, al), "HEAD")
    def has(rows, kod, sev=None): return any(r[1] == kod and (sev is None or r[0] == sev) for r in rows)
    good_al = {"decision": "D-900", "unfrozen": [], "frozen": [], "limits": {}}
    try:
        r = run(base_brief("`AGENTS.md`\n"), good_al); t("S01 K1 var olan yol yanlis alarm vermez", not has(r, "K1"))
        r = run(base_brief("`tools/olmayan_d182.py`\n"), good_al); t("S02 K1 eksik yolu yakalar", has(r, "K1", "BULGU"))
        r = run(base_brief("`tools/olmayan_d182.py` YENI dosya\n"), good_al); t("S03 K1 YENI dosya istisnasi", not has(r, "K1", "BULGU"))
        r = run(base_brief("`tools/olmayan_d182.py`\n"), {"decision": "D-900", "unfrozen": ["tools/olmayan_d182.py"], "frozen": [], "limits": {}}); t("S04 K1 allowlist unfrozen istisnasi", not has(r, "K1", "BULGU"))
        r = run(base_brief("`scripts/**` ve `superagent/05_skills/` degismez\n"), good_al); t("S05 K1 glob/dizin yanlis alarm vermez", not has(r, "K1"))
        r = run(base_brief("kanit `AGENTS.md:1`\n"), good_al); t("S06 K2 gecerli satir yanlis alarm vermez", not has(r, "K2"))
        r = run(base_brief("kanit `AGENTS.md:99999`\n"), good_al); t("S07 K2 satir disini yakalar", has(r, "K2", "BULGU"))
        r = run(base_brief("kanit `tools/yok.py:1`\n"), good_al); t("S08 K2 eksik dosyayi yakalar", has(r, "K2", "BULGU"))
        r = run(base_brief("kanit `ci_gate.py:1`\n"), good_al); t("S09 K2 tek basnameyi cozer", not has(r, "K2"))
        r = run(base_brief("```sh\ngh pr checks <PR_NO>\n```\n"), good_al); t("S10 K3 kod blogu yer tutucusunu yakalar", has(r, "K3", "BULGU"))
        r = run(base_brief("```sh\necho x > <dosya>\n```\n"), good_al); t("S11 K3 yonlendirme suphesinde uyari verir", has(r, "K3", "UYARI") and not has(r, "K3", "BULGU"))
        r = run(base_brief("```html\n<div>metin</div>\n```\n"), good_al); t("S12 K3 HTML etiketi yanlis alarm vermez", not has(r, "K3"))
        r = run(base_brief("metin disinda <PR_NO>\n"), good_al); t("S13 K3 kod blogu disini taramaz", not has(r, "K3"))
        r = run(base_brief().replace("git fetch\n", ""), good_al); t("S14 K4 git fetch eksigini yakalar", has(r, "K4", "BULGU"))
        r = run(base_brief().replace("git merge-base --is-ancestor\n", ""), good_al); t("S15 K4 merge-base eksigini yakalar", has(r, "K4", "BULGU"))
        r = run(base_brief(), good_al); t("S16 K4 tam taban blogu yanlis alarm vermez", not has(r, "K4"))
        r = run(base_brief(), {"decision": "D-900", "unfrozen": [], "frozen": ["tools/x.py"], "limits": {}}); t("S17 K5 beyansiz donmus dosya icin uyari verir", has(r, "K5", "UYARI"))
        r = run(base_brief("tools/x.py repo genelinde baglasim tarandi\n"), {"decision": "D-900", "unfrozen": [], "frozen": ["tools/x.py"], "limits": {}}); t("S18 K5 tarama beyani yanlis alarm vermez", not has(r, "K5"))
        r = run(base_brief(), None); t("S19 K6 allowlist yoksa uyari verir", has(r, "K6", "UYARI"))
        r = run(base_brief(), "{bozuk"); t("S20 K6 bozuk JSON yakalar", has(r, "K6", "BULGU"))
        r = run(base_brief(), {"decision": "D-901", "unfrozen": [], "frozen": [], "limits": {}}); t("S21 K6 decision uyumsuzlugunu yakalar", has(r, "K6", "BULGU"))
        r = run(base_brief(), {"decision": "D-900", "unfrozen": [], "frozen": [], "limits": {"tools/x.py": 10}}); t("S22 K6 limits-unfrozen uyumsuzlugunu yakalar", has(r, "K6", "BULGU"))
        r = run(base_brief(), {"decision": "D-900", "unfrozen": ["tools/x.py"], "frozen": ["tools/x.py"], "limits": {}}); t("S23 K6 frozen/unfrozen cakismasini yakalar", has(r, "K6", "BULGU"))
        r = run(base_brief(), good_al); t("S24 K6 gecerli allowlist yanlis alarm vermez", not has(r, "K6"))
        p = mk(base_brief(), good_al); out = io.StringIO()
        with redirect_stdout(out): rc0 = main([p])
        t("S25 bulgusuz kosu exit 0 ve TRAP-E cumlesini basar", rc0 == 0 and "onaylamaz" in out.getvalue())
        p = mk(base_brief("`tools/olmayan_d182.py`\n"), good_al); out = io.StringIO()
        with redirect_stdout(out): rc1 = main([p])
        t("S26 bulgulu kosu exit 1 ve ozet basar", rc1 == 1 and "BULGU=1" in out.getvalue())
        out = io.StringIO()
        with redirect_stdout(out): rc2 = main([])
        t("S27 kullanim hatasi exit 2", rc2 == 2)
        r = run(base_brief("`olmayan_d182.py`\n"), {"decision": "D-900", "unfrozen": ["tools/olmayan_d182.py"], "frozen": [], "limits": {}}); t("S30 K1 unfrozen basname eslesmesi yanlis alarm vermez", not has(r, "K1", "BULGU"))
        with open(os.path.abspath(__file__), encoding="utf-8") as f: src = f.read()
        allowed = set(re.findall(r'git\(\["([a-z-]+)"', src))
        envuse = any(isinstance(n, ast.Attribute) and n.attr == "environ" and isinstance(n.value, ast.Name) and n.value.id == "os" for n in ast.walk(ast.parse(src)))
        t("S28 os.environ yok ve git alt komutlari okuma kumesinde", not envuse and allowed <= READ_GIT)
    except Exception as e:
        t("self-test istisnasiz bitti (%s: %s)" % (type(e).__name__, e), False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    t("S29 gecici dizin silindi", not os.path.exists(tmp))
    say("BRIEF_PRECHECK SELFTEST %s (%d/%d)" % ("PASS" if all(res) else "FAIL", sum(res), len(res)))
    return 0 if all(res) else 1
if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
