#!/usr/bin/env python3
"""D-177 kanit matrisi dogrulayici (stdlib-only, salt-okur).

Matrisi degistirmez; yalniz okur ve bicim/referans tutarliligini raporlar.
  kanit_dogrula.py [matris.md] [--root <repo-koku>]  |  kanit_dogrula.py --self-test
Cikis: 0 tutarli, 1 referans/bicim/puan-sizintisi ihlali, 2 girdi/ortam hatasi.
"""
import os, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MATRIX = os.path.join("superagent", "04_docs_memory_context", "D1-D13_KANIT_MATRISI.md")
EXPECTED = (
    ("D1", "Mimari/orkestrasyon", "0,10"), ("D2", "Bellek/baglam", "0,07"),
    ("D3", "Tool/skill", "0,08"), ("D4", "Guvenilirlik", "0,13"),
    ("D5", "Guvenlik/izolasyon", "0,13"), ("D6", "Gozlemlenebilirlik", "0,09"),
    ("D7", "Eval/QA", "0,08"), ("D8", "Human control", "0,07"),
    ("D9", "Maliyet/perf", "0,06"), ("D10", "Tasinabilirlik", "0,06"),
    ("D11", "DX/operasyon", "0,05"), ("D12", "Yonetisim/uyum", "0,04"),
    ("D13", "Ekosistem/dayaniklilik", "0,04"))
HEAD_RE = re.compile(r"^## (D(?:[1-9]|1[0-3])) (.+?) \(agirlik (0,\d{2})\)\s*$")
REF_RE = re.compile(r"`([^`\s]+):(\d+)`")
CMD_RE = re.compile(r"^-\s+`komut:\s*([^`]*)`\s+—\s*\S")
BAD_REF_RE = re.compile(r"`([^`\s]+):([^`\s]*)`")
CMD_META_RE = re.compile(r"[;&|`$<>()\[\]{}*?~]")
EVIDENCE_RE = re.compile(r"^-\s+`?(?:test|ci):")
EVIDENCE_OK_RE = re.compile(r"^-\s+`?(?:test|ci):\s*[^`\s—]")
SAFE_CMD_RE = re.compile(r"^python3\s+(?:tools|scripts)/[A-Za-z0-9_./-]+\.py(?:\s+--self-test)?$")
SCORE_RES = (
    re.compile(r"\b[0-5](?:[.,]\d+)?\s*/\s*5\b", re.I),
    re.compile(r"\b(?:puan|skor|score)\b[^\n]{0,45}\b[0-5](?:[.,]\d+)?\b", re.I),
    re.compile(r"\b[0-5](?:[.,]\d+)?\b[^\n]{0,45}\b(?:puan|skor|score)\b", re.I),
    re.compile(r"\b(?:bence|not|notu|derece|derecesi|skor|skoru|puan|puani|puanı)\s+[0-5](?:[.,]\d+)?(?:\s+eder)?\b|\b[0-5](?:[.,]\d+)?\s+(?:eder|not|notu|derece|derecesi|skor|skoru|puan|puani|puanı)\b", re.I),
    re.compile(r"^-\s+`[^`]+`\s+—\s*(?:(?:(?:cok|çok|oldukca|oldukça)\s+)?(?:guclu|güçlü|zayif|zayıf|iyi|yeterli|mukemmel|mükemmel)|(?:bu\s+)?(?:boyut|sistem|matris|kanit|kapsam|destek|uygulama)\s+(?:(?:cok|çok|oldukca|oldukça)\s+)?(?:guclu|güçlü|zayif|zayıf|iyi|yeterli|mukemmel|mükemmel))\s*\.?\s*$", re.I))
USAGE = "kullanim: kanit_dogrula.py [matris.md] [--root <repo-koku>] | --self-test"


def say(s):
    print(str(s).encode("ascii", "backslashreplace").decode("ascii"), flush=True)


def read_text(path):
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            return f.read()
    except (OSError, UnicodeError) as e:
        raise ValueError("okunamadi: %s (%s)" % (path, e.__class__.__name__))


def parse_sections(text):
    sections, order, cur = [], [], None
    for ln, line in enumerate(text.splitlines(), 1):
        m = HEAD_RE.match(line)
        if m:
            cur = {"id": m.group(1), "name": m.group(2), "weight": m.group(3), "line": ln, "body": []}
            sections.append(cur)
            order.append(m.group(1))
        elif line.startswith("## D"):
            sections.append({"id": "MALFORMED:%d" % ln, "name": "", "weight": "", "line": ln, "body": []})
            cur = sections[-1]
        elif cur is not None:
            cur["body"].append(line)
    return sections, order


def subsection_counts(body):
    mode, counts = None, {"kanit": 0, "yok": 0, "kanit_heads": 0, "yok_heads": 0}
    for line in body:
        if line.strip() == "**Kanit:**":
            mode, counts["kanit_heads"] = "kanit", counts["kanit_heads"] + 1
        elif line.strip() == "**YOK:**":
            mode, counts["yok_heads"] = "yok", counts["yok_heads"] + 1
        elif mode and line.startswith("- ") and line[2:].strip():
            counts[mode] += 1
    return counts


def validate(matrix_path, root=ROOT, emit=say):
    try:
        text = read_text(matrix_path)
    except ValueError as e:
        emit("[GIRDI] " + str(e)); emit("KANIT_DOGRULA FAIL"); return 2, [str(e)]
    sections, order = parse_sections(text)
    errors = []
    if order != [x[0] for x in EXPECTED]:
        errors.append("bolum sirasi/kumesi beklenen D1..D13 degil: %s" % ",".join(order))
    by_id = {s["id"]: s for s in sections if not s["id"].startswith("MALFORMED")}
    if len(by_id) != len([s for s in sections if not s["id"].startswith("MALFORMED")]):
        errors.append("tekrar eden bolum kimligi var")
    for s in sections:
        if s["id"].startswith("MALFORMED"):
            errors.append("%s bozuk bolum basligi" % s["id"])
            continue
    for did, name, weight in EXPECTED:
        s = by_id.get(did)
        if not s:
            continue
        if s["name"] != name or s["weight"] != weight:
            errors.append("%s baslik/agirlik beklenenden farkli: %s (%s)" % (did, s["name"], s["weight"]))
        c = subsection_counts(s["body"])
        if c["kanit_heads"] != 1 or c["yok_heads"] != 1:
            errors.append("%s Kanit/YOK alt basliklari eksik veya tekrarli" % did)
        if c["kanit"] + c["yok"] < 1:
            errors.append("%s en az bir Kanit ya da YOK maddesi yok" % did)
        mode = None
        for item in s["body"]:
            if item.strip() == "**Kanit:**": mode = "kanit"
            elif item.strip() == "**YOK:**": mode = "yok"
            elif mode == "kanit" and item.startswith("- "):
                if EVIDENCE_RE.match(item) and not EVIDENCE_OK_RE.match(item):
                    errors.append("%s test/ci atfi kimliksiz: %s" % (did, item[:48]))
                elif not (REF_RE.search(item) or CMD_RE.match(item) or EVIDENCE_OK_RE.match(item)):
                    errors.append("%s kanit maddesi dogrulanabilir atif icermiyor: %s" % (did, item[:48]))
    lines = text.splitlines()
    for i, (path, num) in enumerate(REF_RE.findall(text), 1):
        rid = "R%03d" % i
        rel = path.replace("\\", "/")
        if path.startswith(("/", "~")) or ":" in path or ".." in rel.split("/") or not rel.strip("/."):
            errors.append("%s gecersiz repo-goreli yol: %s" % (rid, path)); continue
        full = os.path.join(root, *rel.split("/"))
        try:
            with open(full, "r", encoding="utf-8-sig") as f:
                n = len(f.read().splitlines())
        except (OSError, UnicodeError):
            errors.append("%s cozulmedi: %s:%s" % (rid, path, num)); continue
        if not (1 <= int(num) <= n):
            errors.append("%s satir yok: %s:%s (dosya_satir=%d)" % (rid, path, num, n))
    for i, (path, num) in enumerate(BAD_REF_RE.findall(text), 1):
        token = path + ":" + num
        if not num.isdigit() and not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://", token):
            errors.append("B%03d bozuk satir atfi: %s:%s" % (i, path, num))
    for ln, line in enumerate(lines, 1):
        if "komut:" not in line:
            continue
        m = CMD_RE.match(line)
        cmd = m.group(1).strip() if m else ""
        if not m or not cmd or len(cmd) > 300 or CMD_META_RE.search(cmd) or not SAFE_CMD_RE.match(cmd):
            errors.append("C%03d komut bicimi gecersiz (satir=%d)" % (ln, ln))
    for ln, line in enumerate(lines, 1):
        if any(r.search(line) for r in SCORE_RES):
            errors.append("P%03d puan-sizintisi adayi (satir=%d)" % (ln, ln))
    for e in errors:
        emit("[FAIL] " + e)
    if not errors:
        refs = len(REF_RE.findall(text))
        cmds = sum(1 for l in lines if "komut:" in l)
        emit("[OK]   bolum=13 referans=%d komut=%d" % (refs, cmds))
    emit("KANIT_DOGRULA FAIL" if errors else "KANIT_DOGRULA PASS")
    return (1 if errors else 0), errors


def fixture_matrix(with_items=True):
    rows = ["# D1-D13 KANIT MATRISI", ""]
    for did, name, weight in EXPECTED:
        rows += ["## %s %s (agirlik %s)" % (did, name, weight), "",
                 "**Rubrik tanimi:** Fixture tanimi.", "", "**Kanit:**"]
        if with_items:
            rows += ["- `a/b.txt:1` — fixture satiri", "- `komut: python3 tools/x.py --self-test` — exit 0"]
        rows += ["", "**YOK:**", "- yok maddesi", ""]
    return "\n".join(rows) + "\n"


def self_test():
    tmp = tempfile.mkdtemp(prefix="_kanit_tmp_", dir=ROOT)
    res = []
    def t(name, ok):
        res.append(bool(ok)); say(("[OK]   " if ok else "[FAIL] ") + name)
    try:
        os.makedirs(os.path.join(tmp, "a"))
        with open(os.path.join(tmp, "a", "b.txt"), "w", encoding="utf-8") as f:
            f.write("bir\niki\n")
        mp = os.path.join(tmp, "m.md")
        def run(body):
            with open(mp, "w", encoding="utf-8") as f:
                f.write(body)
            out = []
            rc, _ = validate(mp, tmp, out.append)
            return rc, out
        good = fixture_matrix()
        rc, out = run(good)
        t("T01 pozitif fikstur PASS", rc == 0 and out[-1] == "KANIT_DOGRULA PASS")
        rc, _ = run(good.replace("## D13 Ekosistem/dayaniklilik", "## D13X Ekosistem/dayaniklilik", 1))
        t("T02 negatif: eksik/bozuk 13. bolum yakalanir", rc == 1)
        rc, _ = run(good.replace("D2 Bellek/baglam (agirlik 0,07)", "D2 Bellek/baglam (agirlik 0,08)", 1))
        t("T03 negatif: yanlis agirlik yakalanir", rc == 1)
        rc, _ = run(good.replace("`a/b.txt:1`", "`a/yok.txt:1`", 1))
        t("T04 negatif: olmayan dosya referansi yakalanir", rc == 1)
        rc, _ = run(good.replace("`a/b.txt:1`", "`a/b.txt:99`", 1))
        t("T05 negatif: olmayan satir referansi yakalanir", rc == 1)
        rc, _ = run(good.replace("python3 tools/x.py --self-test", "", 1))
        t("T06 negatif: bos komut yakalanir", rc == 1)
        rc, _ = run(good.replace("python3 tools/x.py --self-test", "x" * 301, 1))
        t("T07 negatif: 300 karakter ustu komut yakalanir", rc == 1)
        rc, _ = run(good.replace("fixture satiri", "puan 4 olarak yazildi", 1))
        t("T08 negatif: puan sizintisi yakalanir", rc == 1)
        rc, _ = run(good.replace("fixture satiri", "4/5 olarak yazildi", 1))
        t("T08b negatif: kesirli derece sizintisi yakalanir", rc == 1)
        rc, _ = run(fixture_matrix(with_items=False).replace("- yok maddesi\n", "", 13))
        t("T09 negatif: Kanit/YOK maddesiz bolum yakalanir", rc == 1)
        rc, _ = run(good.replace("**Kanit:**", "", 1))
        t("T10 negatif: alt baslik kaybi yakalanir", rc == 1)
        rc, _ = run(good.replace("**YOK:**", "**Kanit:**", 1))
        t("T12 negatif: YOK basliginin Kanit yapilmasi yakalanir", rc == 1)
        rc, _ = run(good.replace("- `a/b.txt:1` — fixture satiri", "- kaynaksiz iddia", 1))
        t("T13 negatif: atifsiz kanit maddesi yakalanir", rc == 1)
        rc, _ = run(good.replace("`a/b.txt:1` — fixture satiri", "`a/b.txt:1` ve `a/b.txt:1a` — fixture satiri", 1))
        t("T14 negatif: bozuk satir numarasi yakalanir", rc == 1)
        rc, _ = run(good.replace("python3 tools/x.py --self-test", "python3 tools/x.py --self-test && echo ok", 1))
        t("T15 negatif: shell metakarakterli komut yakalanir", rc == 1)
        rc, _ = run(fixture_matrix(with_items=False))
        t("T16 pozitif: yalniz YOK iceren bolum PASS", rc == 0); rc, _ = run(fixture_matrix(with_items=False).replace("- yok maddesi", "- ", 1)); t("T24 negatif: bos YOK maddesi yakalanir", rc == 1)
        rc, _ = run(good.replace("fixture satiri", "`https://ornek.test/a` fixture satiri", 1))
        t("T17 pozitif: URL satir atfi sayilmaz", rc == 0)
        rc, _ = run(good.replace("- `komut: python3 tools/x.py --self-test` — exit 0", "- test: — kimliksiz", 1))
        t("T18 negatif: kimliksiz test atfi yakalanir", rc == 1)
        rc, _ = run(good.replace("python3 tools/x.py --self-test", "python3 -c print(1)", 1))
        t("T19 negatif: guvenli kalip disi komut yakalanir", rc == 1)
        b = good.split("## "); rc, _ = run(b[0] + "## " + "## ".join([b[2], b[1]] + b[3:])); t("T20 negatif: gecerli bolum sirasi degisimi yakalanir", rc == 1)
        rc, _ = run(good.replace("`a/b.txt:1`", "`../tools/kanit_dogrula.py:1`", 1)); t("T21 negatif: traversal referansi yakalanir", rc == 1)
        rc, _ = run(good.replace("fixture satiri", "bence 4 eder", 1)); t("T22 negatif: acik sayisal derece yakalanir", rc == 1)
        rc, _ = run(good.replace("fixture satiri", "guclu", 1)); t("T23 negatif: nitel derece yakalanir", rc == 1); rc, _ = run(good.replace("fixture satiri", "kisa plan yeterli", 1)); t("T25 pozitif: derece olmayan yeterli kullanimi PASS", rc == 0); rc, _ = run(good.replace("fixture satiri", "Bu boyut guclu.", 1)); t("T26 negatif: boyut nitel derecesi yakalanir", rc == 1); rc, _ = run(good.replace("fixture satiri", "cok guclu", 1)); t("T27 negatif: yogunluklu nitel derece yakalanir", rc == 1); rc, _ = run(good.replace("fixture satiri", "not 4", 1)); t("T28 negatif: not kalibi yakalanir", rc == 1); rc, _ = run(good.replace("fixture satiri", "derecesi 4", 1)); t("T29 negatif: derecesi kalibi yakalanir", rc == 1); rc, _ = run(good.replace("fixture satiri", "skoru 4", 1)); t("T30 negatif: skoru kalibi yakalanir", rc == 1); rc, _ = run(good.replace("fixture satiri", "puani 4", 1)); t("T31 negatif: puani kalibi yakalanir", rc == 1)
        src = read_text(os.path.join(ROOT, "tools", "kanit_dogrula.py"))
        banned = ["sub" + "process", "os." + "environ", "url" + "lib", "req" + "uests", "soc" + "ket"]
        t("T11 kaynak taramasi: yasakli erisim bicimi yok", not any(b in src for b in banned))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    say("KANIT_SELFTEST PASS %d/%d" % (sum(res), len(res)) if all(res) else "KANIT_SELFTEST FAIL %d/%d" % (sum(res), len(res)))
    return 0 if all(res) else 1


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    root, pos, i = ROOT, [], 0
    while i < len(argv):
        if argv[i] == "--root" and i + 1 < len(argv):
            root = os.path.abspath(argv[i + 1]); i += 2
        elif argv[i].startswith("-"):
            say("[GIRDI] " + USAGE); return 2
        else:
            pos.append(argv[i]); i += 1
    if len(pos) > 1:
        say("[GIRDI] " + USAGE); return 2
    matrix = pos[0] if pos else os.path.join(root, DEFAULT_MATRIX)
    rc, _ = validate(matrix, root)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
