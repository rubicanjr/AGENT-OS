#!/usr/bin/env python3
"""D-167 A3 verifier kopya esitligi (stdlib-only, SALT OKUR, ag YOK, subprocess YOK).

Sablon-turevi her scripts/office_verifier_dNNN.ps1, sablon scripts/office_verifier_d139.ps1'in `D-139` -> `D-NNN` ciktisiyla
bayt bayt karsilastirilir (uretim yonu; ci_gate.py'nin D-NNN indirgemesinden SIKI: yer tutucusu kalmis kopya da FAIL). Ayrisan kopya FAIL.
Sablon-turevi = `[switch]$DryRun` VE `$TestDir` tasiyan dosya (harf duyarsiz, bosluk toleransli). Tasimayan eski desenler ADIYLA
"kapsam disi" listelenir, FAIL degildir. Sablon yok/okunamiyor/turev tanimina uymuyor -> FAIL (fail-closed).

  verifier_copy_check.py [--root <repo koku>]   |   verifier_copy_check.py --self-test
Cikti: [OK]/[FAIL] satirlari, son satir COPY_CHECK PASS|FAIL. Exit 0=PASS, 1=FAIL, 2=girdi hatasi (PASS DEGIL).
"""
import os, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_NUM = "139"
NAME_RE = re.compile(r"^office_verifier_d([0-9]{3})\.ps1$")
DRY_RE, TESTDIR_RE = re.compile(r"\[switch\]\s*\$DryRun\b", re.I), re.compile(r"\$TestDir\b", re.I)


def say(s):
    print(str(s).encode("ascii", "backslashreplace").decode("ascii"), flush=True)


def derived(raw):
    """PowerShell harf duyarsizdir ve tur ile ad arasinda bosluk kabul eder; yazim farki kopyayi kapsam DISINA cikaramaz."""
    s = raw.decode("utf-8-sig", "replace")
    return bool(DRY_RE.search(s) and TESTDIR_RE.search(s))


def expected(tmpl, num):
    """Kopya = sablonun `D-139` -> `D-<num>` ciktisi (uretim yonu). Ters yon (kopyayi D-NNN'e indirgemek) yer tutucusu kalmis kopyayi esit sayardi."""
    return tmpl.replace(("D-" + TEMPLATE_NUM).encode("ascii"), ("D-" + num).encode("ascii"))


def first_diff(a, b):
    la, lb = a.split(b"\n"), b.split(b"\n")
    for i in range(max(len(la), len(lb))):
        if i >= len(la) or i >= len(lb) or la[i] != lb[i]: return i + 1
    return 0


def check(root, emit=say):
    """0 = PASS, 1 = FAIL. Hicbir dosyaya yazmaz."""
    fail = [0]

    def chk(name, ok):
        emit(("[OK]   " if ok else "[FAIL] ") + name)
        if not ok: fail[0] = 1
        return ok
    sdir = os.path.join(root, "scripts")
    tname = "office_verifier_d%s.ps1" % TEMPLATE_NUM
    try:
        with open(os.path.join(sdir, tname), "rb") as f: tmpl = f.read()
    except OSError:
        tmpl = None
    try: names = sorted(os.listdir(sdir))
    except OSError: names = None
    if chk("sablon okundu: scripts/%s" % tname, tmpl is not None) and chk("scripts dizini listelendi", names is not None) \
            and chk("sablon turev tanimina uyuyor ([switch]$DryRun + $TestDir)", derived(tmpl)):
        same, out_of_scope = 0, []
        for n in names:
            m = NAME_RE.match(n)
            if not m or m.group(1) == TEMPLATE_NUM: continue
            try:
                with open(os.path.join(sdir, n), "rb") as f: raw = f.read()
            except OSError:
                chk("okundu: scripts/%s" % n, False); continue
            if not derived(raw): out_of_scope.append(n); continue
            want = expected(tmpl, m.group(1))
            if chk("sablonla bayt-esit (sablon D-%s -> D-%s): scripts/%s%s" % (TEMPLATE_NUM, m.group(1), n, "" if raw == want else
                   " | ilk farkli satir=%d, bayt %d/%d" % (first_diff(raw, want), len(raw), len(want))), raw == want): same += 1
        for n in out_of_scope: emit("[KAPSAM DISI] scripts/%s (-DryRun/-TestDir yok: sablon-turevi degil, karsilastirilmadi)" % n)
        emit("OZET sablon=%s esit_kopya=%d kapsam_disi=%d" % (tname, same, len(out_of_scope)))
    emit("COPY_CHECK FAIL" if fail[0] else "COPY_CHECK PASS")
    return fail[0]


def self_test():
    tmp, res = tempfile.mkdtemp(prefix="_copychk_tmp_", dir=ROOT), []

    def t(name, ok):
        res.append(bool(ok)); say(("[OK]   " if ok else "[FAIL] ") + name)
    T = b"# D-139 verifier\nparam([switch]$DryRun, [string]$BaseRef = '', [string]$TestDir = '')\n$did = 'D-139'\nexit 0\n"
    OLD = b"# D-129 verifier (eski desen)\n$did = 'D-129'\nexit 0\n"
    k = [0]

    def mk(files):
        k[0] += 1; r = os.path.join(tmp, "r%d" % k[0]); os.makedirs(os.path.join(r, "scripts"))
        for n, c in files.items():
            with open(os.path.join(r, "scripts", n), "wb") as f: f.write(c)
        return r

    def run(files):
        o = []; rc = check(mk(files), o.append); return rc, o
    cp = lambda num, src=T: src.replace(b"D-139", ("D-" + num).encode())
    five = {"office_verifier_d139.ps1": T}
    for n in ("145", "149", "151", "152", "161"): five["office_verifier_d%s.ps1" % n] = cp(n)
    try:
        rc, o = run(five)
        t("C01 sablon + bes esit kopya -> PASS", rc == 0 and o[-1] == "COPY_CHECK PASS" and any("esit_kopya=5" in l for l in o))
        bad = dict(five); bad["office_verifier_d151.ps1"] = cp("151").replace(b"exit 0", b"exit 1"); rc, o = run(bad)
        t("C02 bir kopyada tek bayt farki -> FAIL, dosya adiyla", rc == 1 and o[-1] == "COPY_CHECK FAIL"
          and sum(1 for l in o if l.startswith("[FAIL]")) == 1 and any(l.startswith("[FAIL]") and "office_verifier_d151.ps1" in l and "satir=4" in l for l in o))
        old = dict(five); old["office_verifier_d129.ps1"] = OLD; old["office_verifier_e2_test.ps1"] = b"x\n"; rc, o = run(old)
        t("C03 eski desen dosyasi adiyla kapsam disi listelenir, FAIL degil", rc == 0 and any(l.startswith("[KAPSAM DISI] scripts/office_verifier_d129.ps1") for l in o)
          and not any("e2_test" in l for l in o))
        rc, o = run({"office_verifier_d145.ps1": cp("145")})
        t("C04 sablon yok -> FAIL (fail-closed)", rc == 1 and o[-1] == "COPY_CHECK FAIL")
        r = mk({}); os.makedirs(os.path.join(r, "scripts", "office_verifier_d139.ps1")); o = []
        t("C05 sablon yolu dizin (okunamiyor) -> FAIL", check(r, o.append) == 1)
        rc, o = run({"office_verifier_d139.ps1": OLD.replace(b"D-129", b"D-139"), "office_verifier_d145.ps1": OLD.replace(b"D-129", b"D-145")})
        t("C06 sablon turev tanimina uymuyor -> FAIL (bos karsilastirma PASS sayilmaz)", rc == 1)
        stale = dict(five); stale["office_verifier_d149.ps1"] = cp("149").replace(b"# D-149 verifier", b"# D-139 verifier"); rc, o = run(stale)
        t("C07 kopyada degistirilmemis sablon kimligi (D-139) kalmis -> FAIL", rc == 1)
        o = []; t("C08 scripts dizini yok -> FAIL", check(os.path.join(tmp, "yok"), o.append) == 1 and o[-1] == "COPY_CHECK FAIL")
        crlf = dict(five); crlf["office_verifier_d152.ps1"] = cp("152").replace(b"\n", b"\r\n"); rc, o = run(crlf)
        t("C09 kopyada satir sonu farki (CRLF) -> FAIL (bayt esitligi)", rc == 1)
        ph = dict(five); ph["office_verifier_d145.ps1"] = T.replace(b"$did = 'D-139'", b"$did = 'D-NNN'").replace(b"# D-139", b"# D-145"); rc, o = run(ph)
        t("C12 kopyada kimlik yerine yer tutucu (D-NNN) kalmis -> FAIL", rc == 1 and any(l.startswith("[FAIL]") and "office_verifier_d145.ps1" in l and "satir=3" in l for l in o))
        sp = lambda old, new: dict(five, **{"office_verifier_d145.ps1": cp("145").replace(old, new)})
        t("C11 parametre yazimi degisti ([string] $TestDir / $testdir / [Switch] $dryrun) -> kapsam disi DEGIL, FAIL",
          all(run(sp(a, b))[0] == 1 for a, b in ((b"[string]$TestDir", b"[string] $TestDir"), (b"$TestDir", b"$testdir"), (b"[switch]$DryRun", b"[Switch] $dryrun"))))
    except Exception as e:  # self-test asla sessiz gecmez
        t("self-test istisnasi: %r" % (e,), False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    t("C10 gecici dizin silindi", not os.path.exists(tmp))
    ok = all(res)
    say("SELFTEST %s (%d/%d)" % ("PASS" if ok else "FAIL", sum(res), len(res)))
    return 0 if ok else 1


def main(argv):
    if argv == ["--self-test"]: return self_test()
    if argv and not (len(argv) == 2 and argv[0] == "--root"):
        say("[GIRDI] kullanim: verifier_copy_check.py [--root <repo koku>] | --self-test"); say("COPY_CHECK FAIL"); return 2
    return check(os.path.abspath(argv[1]) if argv else ROOT)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
