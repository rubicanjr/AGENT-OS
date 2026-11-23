#!/usr/bin/env python3
"""D-167 A2 limit taramasi (stdlib-only, SALT OKUR, ag YOK, subprocess YOK).

Bir yolu `limits` alaninda limitleyen HER superagent/03_briefs/*_allowlist.json'u, limitini ve dosyanin guncel satir
sayisini listeler. Asim varsa FAIL. Limit artiran karar bu ciktiyi REPORT'a koyar (D-161 O3: ayni yolu limitleyen
diger allowlist'ler taranmadi). Satir sayimi verifier ile ayni: satir sonlari \\n, \\r\\n, \\r; son satir newline'siz olsa da sayilir.

  limit_scan.py <repo-goreli yol> [--yeni-limit N] [--root <repo koku>]   |   limit_scan.py --self-test
  --yeni-limit N: N'den KUCUK limit tasiyan her allowlist de FAIL sayilir (supersession beyani gerekir).
Cikti: [OK]/[FAIL] satirlari, son satir LIMIT_SCAN PASS|FAIL. Exit 0=PASS, 1=FAIL, 2=girdi hatasi (PASS DEGIL).
Okunamayan / bozuk allowlist FAIL sayilir (limiti bilinmiyor). Yol hicbir allowlist'te yoksa bilgi satiri + PASS.
"""
import json, os, posixpath, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRIEFS = "superagent/03_briefs"
USAGE = "kullanim: limit_scan.py <repo-goreli yol> [--yeni-limit N] [--root <repo koku>] | --self-test"


def say(s):
    print(str(s).encode("ascii", "backslashreplace").decode("ascii"), flush=True)


def scan(argv, emit=say):
    def bad(msg):
        emit("[GIRDI] " + msg); emit("LIMIT_SCAN FAIL"); return 2
    opts, pos, i = {"--yeni-limit": "", "--root": ROOT}, [], 0
    while i < len(argv):
        if argv[i] in opts and i + 1 < len(argv): opts[argv[i]] = argv[i + 1]; i += 2
        elif argv[i].startswith("-"): return bad("taninmayan ya da degersiz secenek: %s; %s" % (argv[i], USAGE))
        else: pos.append(argv[i]); i += 1
    if len(pos) != 1: return bad(USAGE)
    path, root, new = pos[0].replace("\\", "/"), os.path.abspath(opts["--root"]), None
    if path.startswith("/") or ":" in path or ".." in path.split("/") or not path.strip("/."): return bad("yol repo-goreli olmali: %r" % pos[0])
    path = posixpath.normpath(path)  # "./a//b" -> "a/b": allowlist anahtarlari bu yazimla tutulur (aksi halde asim gorulmez)
    if opts["--yeni-limit"]:
        if not opts["--yeni-limit"].isdigit(): return bad("--yeni-limit tam sayi olmali: %r" % opts["--yeni-limit"])
        new = int(opts["--yeni-limit"])
    bdir = os.path.join(root, *BRIEFS.split("/"))
    try: names = sorted(n for n in os.listdir(bdir) if n.endswith("_allowlist.json"))
    except OSError: return bad("allowlist dizini okunamadi: %s" % bdir)
    if not names: return bad("allowlist dosyasi yok: %s/*_allowlist.json" % BRIEFS)
    n, full = None, os.path.join(root, *path.split("/"))
    if os.path.isfile(full):
        try:
            with open(full, "rb") as f: n = len(f.read().splitlines())
        except OSError:
            return bad("dosya okunamadi: %s" % path)
    elif new is None: return bad("dosya yok: %s (yeni dosya planlaniyorsa --yeni-limit N verin)" % path)
    fail, hit = [0], 0

    def chk(name, ok):
        emit(("[OK]   " if ok else "[FAIL] ") + name)
        if not ok: fail[0] = 1
    emit("[BILGI] yol=%s guncel_satir=%s yeni_limit=%s taranan_allowlist=%d" % (path, "DOSYA_YOK" if n is None else n, "-" if new is None else new, len(names)))
    for name in names:
        try:
            with open(os.path.join(bdir, name), "r", encoding="utf-8-sig") as f: al = json.load(f)
            limits = al.get("limits", {}) if isinstance(al, dict) else None
        except (OSError, ValueError):
            limits = None
        if not isinstance(limits, dict):
            chk("%s okundu (JSON nesnesi + `limits` nesne; okunamayan allowlist'in limiti BILINMEZ)" % name, False); continue
        if path not in limits:
            low = [k for k in limits if isinstance(k, str) and posixpath.normpath(k.replace("\\", "/")).lower() == path.lower()]
            if low: chk("%s: yol anahtarla birebir ayni yazilmali (harf/yazim farki; anahtar=%r) -> limit OLCULEMEDI" % (name, low[0]), False)
            continue
        hit += 1; lim = limits[path]
        if not isinstance(lim, int) or isinstance(lim, bool):
            chk("%s limit tam sayi (olculen=%r)" % (name, lim), False); continue
        if n is not None: chk("%s limit=%d guncel=%d %s" % (name, lim, n, "pay=%d" % (lim - n) if n <= lim else "ASIM=%d" % (n - lim)), n <= lim)
        if new is not None: chk("%s limit=%d yeni_limit=%d %s" % (name, lim, new, "kapsiyor" if new <= lim else "SUPERSESSION beyani gerekli"), new <= lim)
    if hit == 0: emit("[BILGI] bu yolu limitleyen allowlist yok (asim olculemez; PASS)")
    emit("OZET limitleyen_allowlist=%d" % hit)
    emit("LIMIT_SCAN FAIL" if fail[0] else "LIMIT_SCAN PASS")
    return fail[0]


def self_test():
    tmp, res, k = tempfile.mkdtemp(prefix="_limitscan_tmp_", dir=ROOT), [], [0]
    P = "scripts/office_verifier_e2_test.ps1"

    def t(name, ok):
        res.append(bool(ok)); say(("[OK]   " if ok else "[FAIL] ") + name)

    def run(lists, body, *args, path=P):
        k[0] += 1; r = os.path.join(tmp, "r%d" % k[0]); os.makedirs(os.path.join(r, *BRIEFS.split("/"))); os.makedirs(os.path.join(r, "scripts"))
        for name, c in lists.items():
            with open(os.path.join(r, *BRIEFS.split("/"), name), "wb") as f: f.write(c if isinstance(c, bytes) else json.dumps(c).encode())
        if body is not None:
            with open(os.path.join(r, *P.split("/")), "wb") as f: f.write(body)
        o = []; rc = scan([path, "--root", r] + list(args), o.append); return rc, o
    A = lambda lim, p=P: {"decision": "D-000", "limits": {p: lim}}
    L96 = b"x\n" * 96
    try:
        rc, o = run({"D-161_allowlist.json": A(100)}, L96)
        t("L01 tek allowlist, asim yok (96/100) -> PASS", rc == 0 and o[-1] == "LIMIT_SCAN PASS" and any("pay=4" in l for l in o))
        rc, o = run({"D-139_allowlist.json": A(65), "D-161_allowlist.json": A(100)}, L96)
        t("L02 ikinci allowlist eski limitle asim (D-161 O3: 65 vs 96) -> FAIL, allowlist adiyla", rc == 1 and o[-1] == "LIMIT_SCAN FAIL"
          and any(l.startswith("[FAIL] D-139_allowlist.json limit=65 guncel=96 ASIM=31") for l in o) and any(l.startswith("[OK]   D-161_allowlist.json") for l in o))
        rc, o = run({"D-139_allowlist.json": A(65, "scripts/baska.ps1")}, L96)
        t("L03 yol hicbir allowlist'te yok -> bilgi, PASS", rc == 0 and any("limitleyen allowlist yok" in l for l in o) and any(l == "OZET limitleyen_allowlist=0" for l in o))
        rc, o = run({"D-139_allowlist.json": A(65), "D-161_allowlist.json": A(100)}, b"x\n" * 60, "--yeni-limit", "100")
        t("L04 --yeni-limit 100: guncel 60 satir asim yok ama 65 limitli allowlist supersession ister -> FAIL", rc == 1
          and any(l.startswith("[FAIL] D-139_allowlist.json limit=65 yeni_limit=100") for l in o) and any(l.startswith("[OK]   D-139_allowlist.json limit=65 guncel=60") for l in o))
        rc, o = run({"D-139_allowlist.json": b"{bozuk", "D-161_allowlist.json": A(100)}, L96)
        t("L05 bozuk allowlist JSON -> FAIL (limiti bilinmiyor)", rc == 1 and o[-1] == "LIMIT_SCAN FAIL")
        t("L06 limit tam sayi degil / `limits` nesne degil -> FAIL", run({"D-1_allowlist.json": A("65")}, L96)[0] == 1
          and run({"D-1_allowlist.json": {"limits": [P]}}, L96)[0] == 1 and run({"D-1_allowlist.json": A(True)}, L96)[0] == 1)
        rc, o = run({"D-161_allowlist.json": A(100)}, None)
        t("L07 dosya yok, --yeni-limit yok -> exit 2, PASS DEGIL", rc == 2 and o[-1] == "LIMIT_SCAN FAIL")
        t("L08 dosya yok + --yeni-limit 90 (limit 100) -> PASS", run({"D-161_allowlist.json": A(100)}, None, "--yeni-limit", "90")[0] == 0)
        o = []; t("L09 argumansiz / repo disi yol / gecersiz --yeni-limit / allowlist dizini yok -> exit 2",
                  scan([], o.append) == 2 and scan(["../x"], o.append) == 2 and scan(["/etc/passwd"], o.append) == 2 and scan([P, "--yeni-limit", "x"], o.append) == 2
                  and scan([P, "--root", os.path.join(tmp, "yok")], o.append) == 2 and all(l != "LIMIT_SCAN PASS" for l in o))
        rc, o = run({"D-161_allowlist.json": A(3)}, b"a\r\nb\rc\nd")
        t("L10 satir sayimi verifier ile ayni (CRLF, CR, son satir newline'siz = 4 satir; limit 3) -> FAIL", rc == 1 and any("guncel=4 ASIM=1" in l for l in o))
        t("L11 limit = guncel satir (sinir) -> PASS, pay=0", run({"D-161_allowlist.json": A(96)}, L96)[0] == 0)
        both = {"D-139_allowlist.json": A(65), "D-161_allowlist.json": A(100)}
        t("L13 ayni dosyanin farkli yazimi (./, //, ters bolu) asimi GIZLEYEMEZ -> FAIL", all(run(both, L96, path=v)[0] == 1 for v in
          ("./" + P, "scripts//office_verifier_e2_test.ps1", "scripts\\office_verifier_e2_test.ps1", "scripts/./office_verifier_e2_test.ps1")))
        rc, o = run({"D-139_allowlist.json": A(65, P.replace("scripts", "Scripts"))}, L96)
        t("L14 allowlist anahtari yalniz harf farkiyla eslesiyor -> FAIL (sessiz PASS yok)", rc == 1 and o[-1] == "LIMIT_SCAN FAIL")
    except Exception as e:  # self-test asla sessiz gecmez
        t("self-test istisnasi: %r" % (e,), False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    t("L12 gecici dizin silindi", not os.path.exists(tmp))
    ok = all(res)
    say("SELFTEST %s (%d/%d)" % ("PASS" if ok else "FAIL", sum(res), len(res)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(self_test() if sys.argv[1:] == ["--self-test"] else scan(sys.argv[1:]))
