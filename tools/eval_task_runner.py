#!/usr/bin/env python3
"""D-174 eval_task_runner - gorev seti kosucusu iskeleti (yalniz `mock` kolu).

`superagent/05_skills/eval/tasks_public.json` SALT OKUNUR: sema dogrulanir, sinif bazinda sayim
uretilir, her gorev icin puan URETMEYEN bir mock kaydi basilir (`puan=null`, `durum=NOT_RUN`) ve
`olcum_tabani` SHA'si ile HEAD karsilastirilip STALE beyan edilir. Canli model cagrisi, ag
erisimi, anahtar okuma YOK; alt arac cagrilmaz (HEAD .git dosyalarindan okunur).
Dosyaya YAZMAZ; cikti stdout'a deterministik basilir.

  eval_task_runner.py --self-test | eval_task_runner.py
Cikis: 0 sema+mock gecti, 1 sema/determinizm ihlali, 2 girdi/ortam hatasi.
"""
import hashlib, json, os, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASKS = os.path.join(ROOT, "superagent", "05_skills", "eval", "tasks_public.json")
FIELDS = ("id", "sinif", "baslik", "girdi", "kaynak", "olcutler", "rubrik")
KOL = "mock"
SHA_RE = re.compile(r"[0-9a-f]{7,40}")


def say(s):
    print(str(s).encode("ascii", "backslashreplace").decode("ascii"), flush=True)


def load(path):
    """(veri, ham bayt, hata) dondurur; dosya yok/bozuk -> hata (exit 2)."""
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError as e:
        return None, b"", "okunamadi: %s" % e.__class__.__name__
    try:
        return json.loads(raw.decode("utf-8-sig")), raw, None
    except ValueError as e:
        return None, raw, "JSON bozuk: %s" % str(e)[:70]


def dolu(v):
    if isinstance(v, bool) or v is None:
        return False
    if isinstance(v, str):
        return bool(v.strip())
    if isinstance(v, (list, dict, tuple)):
        return bool(v)
    return isinstance(v, (int, float))


def tip_ok(f, v):
    """S2 (ARCHITECT errata): anahtar var + tip dogru. `kaynak` BOS olabilir; digerleri bos olamaz."""
    if f == "kaynak":
        return isinstance(v, list)
    if f == "olcutler":
        return isinstance(v, list) and len(v) > 0
    return isinstance(v, str) and bool(v.strip())


def rubrik_ihlal(g):
    """Rubrik puan ANAHTARLARI tam olarak {5,3,0}; degerler bos olmayan serbest metin."""
    r = g.get("rubrik")
    if not isinstance(r, dict):
        return ["rubrik nesne degil (puan -> aciklama eslemesi beklenir)"]
    out = []
    keys = set(str(k).strip() for k in r)
    if keys != {"5", "3", "0"}:
        out.append("puan anahtarlari %s (tam olarak 5/3/0 olmali)" % sorted(keys))
    for k in sorted(r, key=str):
        if not isinstance(r[k], str) or not r[k].strip():
            out.append("puan %r aciklamasi bos/metin degil" % (k,))
    return out


def sema(gorevler, siniflar):
    """Anahtar/tip, sinif tanimi, rubrik puani ve id tekilligi ihlalleri (bos liste = temiz)."""
    ih = {"nesne": [], "alan": [], "sinif": [], "rubrik": [], "id": []}
    gorulen = []
    for i, g in enumerate(gorevler, 1):
        if not isinstance(g, dict):
            ih["nesne"].append("#%d gorev nesnesi degil" % i)
            continue
        for f in FIELDS:
            if f == "rubrik":
                continue
            if f not in g or not tip_ok(f, g.get(f)):
                ih["alan"].append("#%d id=%s alan=%s eksik/yanlis tip" % (i, g.get("id"), f))
        s = g.get("sinif")
        if dolu(s) and s not in siniflar:
            ih["sinif"].append("#%d id=%s sinif=%s tanimsiz" % (i, g.get("id"), s))
        for x in rubrik_ihlal(g):
            ih["rubrik"].append("#%d id=%s %s" % (i, g.get("id"), x))
        if dolu(g.get("id")):
            if g.get("id") in gorulen:
                ih["id"].append("#%d id=%s tekrar" % (i, g.get("id")))
            else:
                gorulen.append(g.get("id"))
    return ih


def kaynak_sayim(gorevler):
    """(dolu, bos): `kaynak` listesinin dolu/bos gorev sayisi (bos = FAIL degil, beyan)."""
    dolu_ = sum(1 for g in gorevler if isinstance(g, dict) and isinstance(g.get("kaynak"), list) and g["kaynak"])
    bos = sum(1 for g in gorevler if isinstance(g, dict) and isinstance(g.get("kaynak"), list) and not g["kaynak"])
    return dolu_, bos


def sinif_sayimi(gorevler, siniflar):
    sayim = dict((str(k), 0) for k in sorted(siniflar, key=str))
    for g in gorevler:
        if isinstance(g, dict) and dolu(g.get("sinif")):
            k = str(g.get("sinif"))
            sayim[k] = sayim.get(k, 0) + 1
    return sayim


def mock_kolu(gorevler):
    """Her gorev icin tam bir kayit; PUAN URETILMEZ (puan daima None)."""
    rows = [{"id": g.get("id"), "sinif": g.get("sinif"), "kol": KOL, "durum": "NOT_RUN", "puan": None}
            for g in gorevler if isinstance(g, dict)]
    return sorted(rows, key=lambda r: str(r["id"]))


def status_of(rows):
    """eval_runner.status_of ile AYNI uclu: MEASURED / PARTIAL / NOT_RUN."""
    p = [r["puan"] for r in rows]
    if not p:
        return "NOT_RUN"
    if all(x is not None for x in p):
        return "MEASURED"
    return "PARTIAL" if any(x is not None for x in p) else "NOT_RUN"


def oku(p):
    """Kucuk yardimci: dosyayi bayt okuyup metne cevirir; yok/okunamaz -> None."""
    try:
        with open(p, "rb") as f:
            return f.read().decode("utf-8", "replace").strip()
    except OSError:
        return None


def head_sha(root=ROOT):
    """.git dosyalarindan HEAD SHA (alt arac YOK). Bulunamazsa None -> CAPABILITY_GAP."""
    base = os.path.join(root, ".git")
    gd, gf = base, (None if os.path.isdir(base) else oku(base))
    if gf is not None:
        if not gf.startswith("gitdir:"):
            return None
        gd = os.path.normpath(os.path.join(root, gf[7:].strip()))
    if not os.path.isdir(gd):
        return None
    h = oku(os.path.join(gd, "HEAD"))
    if h is None:
        return None
    if not h.startswith("ref:"):
        return h.lower() if len(h) == 40 else None
    ref = h[4:].strip()
    sha = oku(os.path.join(gd, *ref.split("/")))
    if sha:
        return sha.lower()
    for line in (oku(os.path.join(gd, "packed-refs")) or "").splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] == ref:
            return parts[0].strip().lower()
    return None


def sha_of(v):
    m = SHA_RE.findall(str(v or "").lower())
    return m[0] if m else ""


def analyse(path=TASKS):
    """(exit_kodu, satirlar). 0 = sema temiz + mock protokolu, 1 = ihlal, 2 = girdi hatasi."""
    data, raw, err = load(path)
    if err is not None:
        return 2, ["EVAL_TASK_RUNNER (D-174) kol=%s" % KOL, "GIRDI HATASI: " + err, "SONUC: NOT_RUN"]
    gorevler = data.get("gorevler") if isinstance(data, dict) else None
    siniflar = data.get("siniflar") if isinstance(data, dict) else None
    if not isinstance(gorevler, list) or not isinstance(siniflar, dict):
        return 2, ["EVAL_TASK_RUNNER (D-174) kol=%s" % KOL,
                   "GIRDI HATASI: `gorevler` liste ya da `siniflar` nesne degil", "SONUC: NOT_RUN"]
    ih, sayim = sema(gorevler, siniflar), sinif_sayimi(gorevler, siniflar)
    rows = mock_kolu(gorevler)
    durum, head = status_of(rows), head_sha()
    base = data.get("olcum_tabani")
    ms = data.get("measurement_status")
    L = ["EVAL_TASK_RUNNER (D-174) kol=%s" % KOL,
         "kaynak: superagent/05_skills/eval/tasks_public.json sha256=%s" % hashlib.sha256(raw).hexdigest(),
         "gorev_sayisi=%d" % len(gorevler),
         "measurement_status=%s" % (ms if isinstance(ms, str) else "YOK"),
         "olcum_tabani=%s" % (base,),
         "git_head=%s" % (head or "-")]
    if head is None:
        L.append("STALE: [CAPABILITY_GAP: git_yok] kontrol atlandi (exit etkilenmez)")
    elif sha_of(base) and head.startswith(sha_of(base)):
        L.append("STALE: HAYIR (olcum_tabani == git_head)")
    else:
        L.append("STALE: EVET (olcum_tabani=%s != git_head; beyan, FAIL degil)" % (base,))
    L.append("sinif_sayimi: " + ", ".join("%s=%d" % (k, sayim[k]) for k in sorted(sayim)) + " (toplam=%d)" % (sum(sayim.values()),))
    L.append("kaynak_dolu=%d kaynak_bos=%d (bos = FAIL degil, beyan)" % kaynak_sayim(gorevler))
    L.append("mock_kolu: kayit=%d/%d puan=null durum=%s" % (len(rows), len(gorevler), durum))
    n = sum(len(v) for v in ih.values())
    for k in ("nesne", "alan", "sinif", "rubrik", "id"):
        for x in ih[k]:
            L.append("SEMA IHLALI " + x)
    if n or sum(sayim.values()) != len(gorevler):
        L.append("SONUC: FAIL (sema ihlali=%d)" % n)
        return 1, L
    L.append("SONUC: NOT_RUN (puan uretilmedi; mock kol protokolu tasir, olcum kosmadi)")
    return 0, L


def self_source():
    with open(os.path.abspath(__file__), "rb") as f:
        return f.read().decode("utf-8", "replace")


def self_test():
    res = []

    def t(name, ok):
        res.append(bool(ok))
        say(("[OK]   " if ok else "[FAIL] ") + name)

    def gorevler_of(d):
        return d.get("gorevler") if isinstance(d, dict) and isinstance(d.get("gorevler"), list) else []

    def siniflar_of(d):
        return d.get("siniflar") if isinstance(d, dict) and isinstance(d.get("siniflar"), dict) else {}

    data, _raw, err = load(TASKS)
    gv, sn = gorevler_of(data), siniflar_of(data)
    tmp = None
    try:
        t("S1 gorev seti okundu, `gorevler` bos degil (gorev=%d, hata=%s)" % (len(gv), err or "-"),
          err is None and len(gv) > 0)
        ih = sema(gv, sn)
        kd, kb = kaynak_sayim(gv)
        t("S2 yedi anahtar var ve tipi dogru; kaynak bos olabilir (kaynak_dolu=%d kaynak_bos=%d, ihlal=%d)"
          % (kd, kb, len(ih["alan"])) + ("; ilk: " + ih["alan"][0] if ih["alan"] else ""), len(ih["alan"]) == 0)
        t("S3 her `sinif` `siniflar` anahtarlarinda (ihlal=%d)" % len(ih["sinif"])
          + ("; ilk: " + ih["sinif"][0] if ih["sinif"] else ""), len(ih["sinif"]) == 0)
        t("S4 rubrik anahtarlari tam olarak 5/3/0, degerler metin (ihlal=%d)" % len(ih["rubrik"])
          + ("; ilk: " + ih["rubrik"][0] if ih["rubrik"] else ""), len(ih["rubrik"]) == 0)
        t("S5 id degerleri benzersiz (tekrar=%d)" % len(ih["id"]), len(ih["id"]) == 0 and len(ih["nesne"]) == 0)
        sayim = sinif_sayimi(gv, sn)
        t("S6 sinif sayimi toplami = gorev sayisi (%d/%d)" % (sum(sayim.values()), len(gv)), sum(sayim.values()) == len(gv))
        rows = mock_kolu(gv)
        t("S7 mock kol gorev basina tam bir kayit, puan tamamen null (kayit=%d/%d)" % (len(rows), len(gv)),
          len(rows) == len(gv) and all(r["puan"] is None for r in rows))
        t("S8 mock kolun durumu NOT_RUN (olculen=%s, satir=%d)" % (status_of(rows), len(rows)),
          status_of(rows) == "NOT_RUN" and all(r["durum"] == "NOT_RUN" for r in rows))
        a1, a2 = analyse(), analyse()
        t("S9 ayni girdi iki kosuda bayt-esit rapor (exit=%d/%d, satir=%d)" % (a1[0], a2[0], len(a1[1])), a1 == a2)
        src = self_source()
        yasak = ("ur" + "llib", "ht" + "tp", "sock" + "et", "req" + "uests", "sub" + "process", "os.env" + "iron")
        bulunan = [w for w in yasak if w in src.lower()]
        t("S10 kaynak taramasi: ag/alt-arac/anahtar yolu YOK (bulunan=%s)" % (",".join(bulunan) or "0"), not bulunan)
        ms = data.get("measurement_status") if isinstance(data, dict) else None
        yazma = [i for i, line in enumerate(src.splitlines(), 1)
                 if "open(" in line and ("tasks_public" in line or "TASKS" in line)
                 and ('"w' in line or "'w" in line)]
        t("S11 measurement_status okunup raporlandi (%r), gorev setine yazma aciklamasi yok (ihlal=%d)" % (ms, len(yazma)),
          isinstance(ms, str) and bool(ms.strip()) and any(l == "measurement_status=%s" % ms for l in a1[1]) and not yazma)
        tmp = tempfile.mkdtemp(prefix="_d174_tmp_", dir=ROOT)

        def yaz(ad, obj):
            p = os.path.join(tmp, ad)
            with open(p, "wb") as f:
                f.write(json.dumps(obj).encode())
            return p

        rb, lb = analyse(yaz("bozuk.json", {"siniflar": {"F": "x"}, "measurement_status": "NOT_RUN",
                                            "gorevler": [{"id": "B1", "sinif": "F", "baslik": "b", "girdi": "g",
                                                          "kaynak": "k", "olcutler": ["o"]}]}))
        t("S12 bozuk girdi (rubrik yok, kaynak metin) -> exit 1, 'gecti' demez (exit=%d)" % rb,
          rb == 1 and not any("SONUC: NOT_RUN (puan uretilmedi" in l for l in lb) and any("SEMA IHLALI" in l for l in lb))
        ry, _ = analyse(os.path.join(tmp, "yok.json"))
        t("S13 okunamayan girdi -> exit 2 (exit=%d)" % ry, ry == 2)
        r0, l0 = analyse(yaz("bos.json", {"siniflar": {"F": "x"}, "measurement_status": "NOT_RUN",
                                          "olcum_tabani": "master @ abc1234",
                                          "gorevler": [{"id": "V1", "sinif": "F", "baslik": "b", "girdi": "g",
                                                        "kaynak": [], "olcutler": ["o"],
                                                        "rubrik": {"5": "a", "3": "b", "0": "c"}}]}))
        t("S15 bos `kaynak` FAIL degil: exit 0 + kaynak_bos=1 raporlanir (exit=%d)" % r0,
          r0 == 0 and any(l.startswith("kaynak_dolu=0 kaynak_bos=1") for l in l0))
    except Exception as e:  # self-test asla sessiz gecmez
        t("self-test istisnasi: %r" % (e,), False)
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    t("S14 gecici dizin silindi", tmp is None or not os.path.exists(tmp))
    ok = all(res)
    say("SELFTEST %s (%d/%d)" % ("PASS" if ok else "FAIL", sum(res), len(res)))
    return 0 if ok else 1


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    if argv:
        say("kullanim: eval_task_runner.py [--self-test]")
        say("SONUC: NOT_RUN")
        return 2
    rc, lines = analyse()
    for line in lines:
        say(line)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
