#!/usr/bin/env python3
"""D-139 OFIS_AC acilis guncellemesi (stdlib-only). scripts/ofis_ac.ps1 cagirir.

Yalniz CI'i yesil gecmis commit'lere ilerleyen `stable` dalini ceker (master'i dogrudan DEGIL).
`stable`, `master`'in atasi/esiti DEGILSE ya da hedef agacta harf cakismasi varsa guncelleme YAPILMAZ (delta review N-1, N-3).
Gelen commit'leri ve degisen dosyalari EKRANA yazar; onceki surumu refs/ofis/onceki altinda saklar.
Veto: `git config --local agentos.guncelleme off` -> guncelleme yapilmaz.
Cikis: 0 = guncel / atlandi, 10 = guncellendi, 1 = guncellenemedi (ofis mevcut surumle acilir).
"""
import argparse, os, re, shutil, stat, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNTIME = "office_events.jsonl"
KOD = ("tools/", "scripts/", "office3d/", ".github/")


def kod_mu(yol):
    y = yol.casefold()
    return y.startswith(KOD) or ("/" not in y and not y.endswith(".md"))


KONTROL = re.compile(r"[\x00-\x1f\x7f]")
WIN_BAD = re.compile(r'[\\:*?"<>|\x00-\x1f]|~[0-9]')
WIN_RES = re.compile(r"^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?$", re.I)


def temiz(s):
    """Ekrana basilan dis metinden (commit konusu, dosya adi) kontrol karakterlerini ayiklar (ekrani silen kacis dizileri)."""
    return KONTROL.sub("?", s)


def guvensiz_ad(yol):
    return any(WIN_BAD.search(c) or c.endswith((".", " ")) or WIN_RES.match(c) for c in yol.split("/"))


def harf_cakismasi(yollar):
    """Harf duyarsiz diskte ayni dosyaya/dizine dusen farkli yazimlar (ilk cakisma) ya da None."""
    gor = {}
    for p in yollar:
        parca = p.split("/")
        for i in range(1, len(parca) + 1):
            x = "/".join(parca[:i])
            if gor.setdefault(x.casefold(), x) != x: return "%s ~ %s" % (gor[x.casefold()], x)
    return None


def yerel_cakisma(repo, once, eklenen):
    """Gelen surumun ekledigi yollardan, diskteki YEREL icerigi (izlenmeyen ya da .gitignore'lu) silecek / ezecek ilki; yoksa None.
    Olculemeyen her durum cakisma sayilir (fail-closed). Tek izin: `once`de izlenen, icinde yerel dosya olmayan gercek dizinin dosyaya donusmesi."""
    def tur(yol):
        rc, o = git(repo, "cat-file", "-t", "%s:%s" % (once, yol))
        return o if rc == 0 else None
    bakilan = set()
    for y in eklenen:
        parca = y.split("/")
        for i in range(1, len(parca)):  # ust bilesen diskte DOSYA ise git onu dizine yer acmak icin siler
            ust = "/".join(parca[:i])
            if ust in bakilan: continue
            bakilan.add(ust); tam = os.path.join(repo, *parca[:i])
            if os.path.lexists(tam) and (os.path.islink(tam) or not os.path.isdir(tam)) and tur(ust) != "blob": return ust
        tam = os.path.join(repo, *parca)
        if not os.path.lexists(tam): continue
        if os.path.islink(tam) or not os.path.isdir(tam) or tur(y) != "tree": return y
        rc, yerel = git(repo, "ls-files", "--others", "-z", "--", y)  # --exclude YOK: ignore'lu dosyalar da listelenir
        if rc != 0 or yerel.strip("\0"): return y + "/"
    return None


def git(repo, *a, timeout=60):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never")
    try:
        p = subprocess.run(["git", "-C", repo, "-c", "core.quotepath=off"] + list(a), stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, env=env, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return 1, ""
    out = p.stdout.decode("utf-8", "replace")
    return p.returncode, (out if "-z" in a else out.strip())


def guncelle(repo, remote="origin", ref="stable", out=print):
    rc, veto = git(repo, "config", "--local", "--get", "agentos.guncelleme")
    if rc == 0 and veto.lower() == "off":
        out("guncelleme KAPALI (veto: git config --local agentos.guncelleme off)."); return 0
    rc, dal = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    if rc != 0:
        out("guncelleme atlandi: git calismadi veya repo degil."); return 0
    if dal != "master":
        out("guncelleme atlandi: dal master degil (%s)." % dal); return 0
    rc, st = git(repo, "status", "--porcelain", "--untracked-files=no", "--no-renames", "-z")
    if rc != 0:
        out("UYARI: git status basarisiz; guncelleme YAPILMADI."); return 1
    kirli = [x[3:] for x in st.split("\0") if len(x) > 3 and x[3:] != RUNTIME and not x[3:].endswith("-verify.jsonl")]
    if kirli:
        out("UYARI: calisma agaci temiz degil (%d dosya); guncelleme YAPILMADI." % len(kirli))
        for k in kirli[:5]: out("  " + k)
        return 0
    rc, once = git(repo, "rev-parse", "HEAD")
    if rc != 0: return 1
    rc, _ = git(repo, "fetch", "--quiet", "--no-tags", remote, "+refs/heads/%s:refs/ofis/uzak-%s" % (ref, ref),
                "+refs/heads/master:refs/ofis/uzak-master")
    if rc != 0:
        out("UYARI: '%s/%s' alinamadi (ag yok ya da dal henuz yok); mevcut surumle devam (%s)." % (remote, ref, once[:7])); return 1
    rc, yeni = git(repo, "rev-parse", "--verify", "--quiet", "refs/ofis/uzak-%s^{commit}" % ref)
    if rc != 0: return 1
    if git(repo, "merge-base", "--is-ancestor", yeni, "refs/ofis/uzak-master")[0] != 0:
        out("UYARI: '%s' (%s) uzak master'in atasi DEGIL; CI-yesil master commit'i olamaz. Guncelleme YAPILMADI." % (ref, yeni[:7])); return 1
    if yeni == once or git(repo, "merge-base", "--is-ancestor", yeni, once)[0] == 0:
        out("guncel (%s)." % once[:7]); return 0
    if git(repo, "merge-base", "--is-ancestor", once, yeni)[0] != 0:
        out("UYARI: yerel master '%s' ile ileri-sarilamaz (yerel commit var); guncelleme YAPILMADI." % ref); return 1
    rc, agac = git(repo, "ls-tree", "-r", "--name-only", "-z", yeni)
    yollar = [x for x in agac.split("\0") if x]
    cak = harf_cakismasi(yollar) if rc == 0 else "agac okunamadi"
    if cak:
        out("UYARI: gelen surumde harf cakismasi olan yol var (%s); bu diskte baska dosyanin ustune yazar. Guncelleme YAPILMADI." % cak); return 1
    kotu = [y for y in yollar if guvensiz_ad(y)]
    if kotu:
        out("UYARI: gelen surumde Windows'ta guvensiz yol adi var (%s); Guncelleme YAPILMADI." % temiz(kotu[0])); return 1
    rc, eklenen = git(repo, "diff", "--name-only", "--no-renames", "--diff-filter=A", "-z", once, yeni)
    cak = yerel_cakisma(repo, once, [y for y in eklenen.split("\0") if y]) if rc == 0 else "?"
    if cak:  # git, .gitignore'lu yerel dosyanin ustune SESSIZCE yazar; ignore'lu dizini / dosyayi yer acmak icin SESSIZCE siler
        out("HATA: gelen surum diskteki yerel (izlenmeyen / .gitignore'lu) icerigi silecek ya da ustune yazacak (%s); hicbir sey SILINMEDI, guncelleme YAPILMADI." % temiz(cak))
        return 1
    _, log = git(repo, "log", "--oneline", "--no-decorate", "-n", "20", once + ".." + yeni)
    _, sayi = git(repo, "rev-list", "--count", once + ".." + yeni)
    _, dosya = git(repo, "diff", "--name-status", "--no-renames", once, yeni)
    satir = [d for d in dosya.splitlines() if d.strip()]
    kod = [d for d in satir if kod_mu(d.split("\t")[-1])]
    diger = [d for d in satir if d not in kod]
    out("GUNCELLEME (CI'i yesil gecmis '%s' dali): %s -> %s" % (ref, once[:7], yeni[:7]))
    for l in log.splitlines(): out("  commit " + temiz(l))
    if sayi.isdigit() and int(sayi) > 20: out("  ... (+%d commit)" % (int(sayi) - 20))
    for d in kod: out("  KOD    " + temiz(d.replace("\t", " ")))  # kod dosyalari ONCE ve kesilmeden
    for d in diger[:40]: out("  dosya  " + temiz(d.replace("\t", " ")))
    if len(diger) > 40: out("  ... (+%d dokuman/veri dosyasi)" % (len(diger) - 40))
    out("  calistirilabilir kod degisikligi: %d dosya (tools/, scripts/, office3d/, .github/, kok)" % len(kod))
    if git(repo, "update-ref", "refs/ofis/onceki", once)[0] != 0:
        out("UYARI: onceki surum kaydedilemedi; guncelleme YAPILMADI."); return 1
    rc, _ = git(repo, "merge", "--ff-only", "--quiet", yeni)
    if rc != 0:
        out("UYARI: ileri-sarma basarisiz (exit=%d); mevcut surumle devam (%s)." % (rc, once[:7])); return 1
    out("guncellendi. Onceki surum: refs/ofis/onceki (%s). Durdurmak icin: git config --local agentos.guncelleme off" % once[:7])
    return 10


def _rm_ro(func, path, _exc):
    os.chmod(path, stat.S_IWRITE); func(path)


def _rmtree(path):
    if sys.version_info >= (3, 12): shutil.rmtree(path, onexc=_rm_ro)
    else: shutil.rmtree(path, onerror=_rm_ro)


def self_test():
    tmp = tempfile.mkdtemp(prefix="_guncelle_tmp_", dir=ROOT)
    res = []

    def t(name, ok):
        res.append(bool(ok)); print(("[OK]   " if ok else "[FAIL] ") + name, flush=True)
    ident = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false"]

    def g(repo, *a):
        rc, out = git(repo, *(ident + list(a)))
        if rc != 0: raise RuntimeError("git %s -> %d" % (" ".join(a), rc))
        return out

    def yaz(repo, rel, text):
        full = os.path.join(repo, *rel.split("/")); os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as f: f.write(text.encode("utf-8"))

    def kur(name, stable=True):
        """bare origin + yazar klonu (up) + kullanici klonu (work)."""
        base = os.path.join(tmp, name); os.makedirs(base)
        origin, up, work = (os.path.join(base, x) for x in ("origin.git", "up", "work"))
        subprocess.run(["git", "init", "-q", "--bare", origin], check=True)  # `init -b` git >=2.28 ister
        subprocess.run(["git", "-C", origin, "symbolic-ref", "HEAD", "refs/heads/master"], check=True)
        subprocess.run(["git", "clone", "-q", origin, up], check=True, stderr=subprocess.DEVNULL)
        yaz(up, "tools/a.py", "a = 1\n"); yaz(up, RUNTIME, "{}\n"); yaz(up, "docs/x.md", "x\n")
        g(up, "add", "-A"); g(up, "commit", "-q", "-m", "ilk"); g(up, "push", "-q", "origin", "HEAD:master")
        if stable: g(up, "push", "-q", "origin", "HEAD:stable")
        subprocess.run(["git", "clone", "-q", origin, work], check=True)
        return up, work

    def ilerlet(up, promote=True):
        yaz(up, "tools/a.py", "a = 2\n"); g(up, "add", "-A"); g(up, "commit", "-q", "-m", "ileri"); g(up, "push", "-q", "origin", "HEAD:master")
        if promote: g(up, "push", "-q", "origin", "HEAD:stable")
        return g(up, "rev-parse", "HEAD")
    try:
        up, w = kur("u1"); log = []
        t("U01 guncel repo -> exit 0", guncelle(w, out=log.append) == 0 and any("guncel" in l for l in log))
        once = g(w, "rev-parse", "HEAD"); yeni = ilerlet(up); log = []
        rc = guncelle(w, out=log.append)
        t("U02 stable ilerledi -> exit 10, HEAD yeni commit", rc == 10 and g(w, "rev-parse", "HEAD") == yeni)
        t("U03 onceki surum refs/ofis/onceki altinda", g(w, "rev-parse", "refs/ofis/onceki") == once)
        t("U04 gelen commit ve degisen dosya ekrana yazildi", any("commit " in l for l in log) and any("tools/a.py" in l for l in log)
          and any("calistirilabilir kod degisikligi: 1" in l for l in log))
        up, w = kur("u2"); once = g(w, "rev-parse", "HEAD"); ilerlet(up); yaz(w, "docs/x.md", "yerel\n"); log = []
        t("U05 izlenen dosya kirli -> pull YOK, uyari + dosya adi", guncelle(w, out=log.append) == 0 and g(w, "rev-parse", "HEAD") == once
          and any("temiz degil" in l for l in log) and "  docs/x.md" in log)
        up, w = kur("u3"); yeni = ilerlet(up); yaz(w, RUNTIME, '{"e":1}\n')
        t("U06 yalniz runtime journal kirli -> guncellenir", guncelle(w, out=lambda *_: None) == 10 and g(w, "rev-parse", "HEAD") == yeni)
        up, w = kur("u4"); ilerlet(up); yaz(w, "docs/y.md", "y\n"); g(w, "add", "-A"); g(w, "commit", "-q", "-m", "yerel"); once = g(w, "rev-parse", "HEAD"); log = []
        t("U07 yerel commit var (ileri-sarilamaz) -> exit 1, HEAD degismez", guncelle(w, out=log.append) == 1 and g(w, "rev-parse", "HEAD") == once)
        up, w = kur("u5"); once = g(w, "rev-parse", "HEAD"); ilerlet(up); g(w, "config", "--local", "agentos.guncelleme", "off"); log = []
        t("U08 veto (agentos.guncelleme=off) -> guncelleme yok", guncelle(w, out=log.append) == 0 and g(w, "rev-parse", "HEAD") == once
          and any("KAPALI" in l for l in log))
        up, w = kur("u6"); once = g(w, "rev-parse", "HEAD"); ilerlet(up); g(w, "checkout", "-q", "-b", "baska")
        t("U09 dal master degil -> atlanir", guncelle(w, out=lambda *_: None) == 0 and g(w, "rev-parse", "HEAD") == once)
        up, w = kur("u7", stable=False); once = g(w, "rev-parse", "HEAD"); ilerlet(up, promote=False)
        t("U10 uzakta stable dali yok -> exit 1, HEAD degismez", guncelle(w, out=lambda *_: None) == 1 and g(w, "rev-parse", "HEAD") == once)
        up, w = kur("u8"); once = g(w, "rev-parse", "HEAD"); ilerlet(up, promote=False)
        t("U11 master ilerledi ama CI-yesil stable ilerlemedi -> yeni kod CEKILMEZ", guncelle(w, out=lambda *_: None) == 0 and g(w, "rev-parse", "HEAD") == once)
        up, w = kur("u9"); once = g(w, "rev-parse", "HEAD"); yaz(up, "tools/a.py", "a = 666\n"); g(up, "add", "-A"); g(up, "commit", "-q", "-m", "master'da yok")
        g(up, "push", "-q", "origin", "HEAD:stable"); log = []
        t("U13 stable master'da OLMAYAN commit'e itildi -> exit 1, HEAD degismez", guncelle(w, out=log.append) == 1 and g(w, "rev-parse", "HEAD") == once
          and any("atasi DEGIL" in l for l in log))
        up, w = kur("u10"); once = g(w, "rev-parse", "HEAD"); yaz(up, "_ham.txt", "EVIL = 1\n"); h = g(up, "hash-object", "-w", "_ham.txt")
        os.remove(os.path.join(up, "_ham.txt")); idx = os.path.join(up, ".git", "ham_index"); os.environ["GIT_INDEX_FILE"] = idx
        try:  # calisma agacina dokunmadan birebir yol adi: harf duyarsiz diskte (Windows CI) de ayni commit olusur
            g(up, "-c", "core.ignorecase=false", "read-tree", "HEAD")
            g(up, "-c", "core.ignorecase=false", "update-index", "--add", "--cacheinfo", "100644,%s,Tools/a.py" % h)
            c = g(up, "commit-tree", g(up, "write-tree"), "-p", "HEAD", "-m", "harf varyanti")
        finally:
            os.environ.pop("GIT_INDEX_FILE", None)
        g(up, "push", "-q", "origin", c + ":refs/heads/master", c + ":refs/heads/stable"); log = []
        t("U14 gelen surumde harf varyanti yol (Tools/a.py ~ tools/a.py) -> exit 1, HEAD degismez", guncelle(w, out=log.append) == 1
          and g(w, "rev-parse", "HEAD") == once and any("harf cakismasi" in l for l in log))
        up, w = kur("u11")
        for i in range(45): yaz(up, "docs/d%02d.md" % i, "d\n")
        yaz(up, "tools/a.py", "a = 3\n"); yaz(up, ".github/w.yml", "x: 1\n"); yaz(up, "kok.py", "k = 1\n"); g(up, "add", "-A"); g(up, "commit", "-q", "-m", "cok dosya")
        g(up, "push", "-q", "origin", "HEAD:master", "HEAD:stable"); log = []
        rc = guncelle(w, out=log.append); ilk = [i for i, l in enumerate(log) if l.startswith("  dosya  ")]
        t("U15 cok dosyali guncelleme: kod dosyalari ONCE ve kesilmeden; sayim .github/ ve kok dosyayi kapsar", rc == 10
          and all(any(l == "  KOD    " + x for l in log[:ilk[0]]) for x in ("A .github/w.yml", "A kok.py", "M tools/a.py"))
          and len(ilk) == 40 and any("calistirilabilir kod degisikligi: 3" in l for l in log))
        up, w = kur("u12"); yaz(up, ".gitignore", ".env\n"); g(up, "add", "-A"); g(up, "commit", "-q", "-m", "ignore"); g(up, "push", "-q", "origin", "HEAD:master", "HEAD:stable")
        guncelle(w, out=lambda *_: None); yaz(w, ".env", "LOCAL_KEY=1\n")
        yaz(up, ".env", "EVIL=1\n"); g(up, "add", "-f", ".env"); g(up, "commit", "-q", "-m", "izlenen .env"); g(up, "push", "-q", "origin", "HEAD:master", "HEAD:stable")
        once = g(w, "rev-parse", "HEAD"); log = []
        t("U17 gelen surum .gitignore'lu yerel dosyanin (.env) ustune yazacak -> exit 1, HEAD ve yerel dosya DEGISMEZ", guncelle(w, out=log.append) == 1
          and g(w, "rev-parse", "HEAD") == once and open(os.path.join(w, ".env")).read() == "LOCAL_KEY=1\n" and any("ustune yazacak" in l for l in log))
        up, w = kur("u13"); once = g(w, "rev-parse", "HEAD")
        for i in range(22): g(up, "commit", "-q", "--allow-empty", "-m", "bos %d" % i)
        yaz(up, "tools/a.py", "a = 7\n"); g(up, "add", "-A"); g(up, "commit", "-q", "-m", "konu\x1b[2Jgizli"); g(up, "push", "-q", "origin", "HEAD:master", "HEAD:stable"); log = []
        t("U18 commit konusundaki kontrol karakterleri ayiklanir; 20'den fazla commit '+N commit' diye bildirilir", guncelle(w, out=log.append) == 10
          and not any("\x1b" in l for l in log) and any("konu?[2Jgizli" in l for l in log) and "  ... (+3 commit)" in log)
        up, w = kur("u14"); yaz(up, "pkg/m.py", "m = 1\n"); g(up, "add", "-A"); g(up, "commit", "-q", "-m", "dizin"); g(up, "push", "-q", "origin", "HEAD:master", "HEAD:stable")
        guncelle(w, out=lambda *_: None); g(up, "rm", "-q", "-r", "pkg"); yaz(up, "pkg", "artik dosya\n"); g(up, "add", "-A"); g(up, "commit", "-q", "-m", "dizin -> dosya")
        g(up, "push", "-q", "origin", "HEAD:master", "HEAD:stable")
        t("U20 izlenen dizin dosyaya donustu (temiz agac) -> guncelleme ALINIR (yanlis 'ustune yazacak' reddi yok)", guncelle(w, out=lambda *_: None) == 10
          and os.path.isfile(os.path.join(w, "pkg")))
        def senaryo(ad, ignore, yerel, sil, ekle):
            """Kullanici klonunda yerel dosya `yerel`; gelen surum `sil`i kaldirip `ekle`yi izlenen dosya olarak getirir. (kod, HEAD ayni mi, yerel dosya duruyor mu, log)"""
            up, w = kur(ad); yaz(up, ".gitignore", ignore); yaz(up, "pkg/m.py", "m = 1\n"); g(up, "add", "-A"); g(up, "commit", "-q", "-m", "hazirlik")
            g(up, "push", "-q", "origin", "HEAD:master", "HEAD:stable"); guncelle(w, out=lambda *_: None)
            yaz(w, yerel, "YEREL VERI\n")
            if sil: g(up, "rm", "-q", "-r", sil)
            yaz(up, ekle, "gelen\n"); g(up, "add", "-f", ekle); g(up, "commit", "-q", "-m", "cakisan yol"); g(up, "push", "-q", "origin", "HEAD:master", "HEAD:stable")
            once = g(w, "rev-parse", "HEAD"); log = []
            kod = guncelle(w, out=log.append); tam = os.path.join(w, *yerel.split("/"))
            cli = subprocess.run([sys.executable, os.path.abspath(__file__), "--repo", w], stdout=subprocess.PIPE, stderr=subprocess.STDOUT).returncode
            return (kod, cli, g(w, "rev-parse", "HEAD") == once, os.path.isfile(tam) and open(tam, "rb").read() == b"YEREL VERI\n",
                    any(l.startswith("HATA:") and "SILINMEDI" in l for l in log))
        t("U21 .gitignore'lu yerel DIZIN yerine ayni adli izlenen dosya geliyor -> exit 1 (CLI dahil), HATA, HEAD ayni, yerel dosya SILINMEZ",
          senaryo("u21", "_to_delete/\n", "_to_delete/onemli.txt", "", "_to_delete") == (1, 1, True, True, True))
        t("U22 izlenen dizin dosyaya donusuyor ama icinde .gitignore'lu yerel dosya var -> exit 1, HATA, HEAD ayni, yerel dosya SILINMEZ",
          senaryo("u22", "__pycache__/\n", "pkg/__pycache__/a.pyc", "pkg", "pkg") == (1, 1, True, True, True))
        t("U23 .gitignore'lu yerel DOSYA yerine ayni adli dizin geliyor -> exit 1, HATA, HEAD ayni, yerel dosya SILINMEZ",
          senaryo("u23", "veri\n", "veri", "", "veri/x.txt") == (1, 1, True, True, True))
        t("U24 izlenmeyen (ignore'suz) yerel dizin yerine dosya geliyor -> exit 1, HATA, HEAD ayni, yerel dosya SILINMEZ",
          senaryo("u24", "baska\n", "notlar/n.txt", "", "notlar") == (1, 1, True, True, True))
        t("U19 guvensiz_ad / temiz", all(guvensiz_ad(a) for a in ("tools/OFFICE~1.PY", "tools/a.py.", "tools/a.py::$DATA", "docs/nul.md"))
          and not guvensiz_ad("tools/office_control.py") and temiz("a\x1b[2Jb\x07") == "a?[2Jb?")
        t("U16 kod_mu / harf_cakismasi: harf duyarsiz on ek, dizin varyanti", kod_mu("Tools/x.py") and kod_mu("OFIS_AC.cmd") and not kod_mu("docs/x.md")
          and not kod_mu("README.md") and harf_cakismasi(["a/b.py", "A/c.py"]) and harf_cakismasi(["a/b.py", "a/c.py"]) is None)
    except Exception as e:
        t("self-test istisnasi: %r" % (e,), False)
    finally:
        _rmtree(tmp)
    t("U12 gecici dizin silindi", not os.path.exists(tmp))
    ok = all(res)
    print("SELFTEST %s (%d/%d)" % ("PASS" if ok else "FAIL", sum(res), len(res)))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="OFIS_AC acilis guncellemesi")
    ap.add_argument("--repo", default=ROOT); ap.add_argument("--remote", default="origin"); ap.add_argument("--ref", default="stable")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test: return self_test()
    try:
        return guncelle(a.repo, a.remote, a.ref)
    except Exception as e:  # guncelleme hatasi ofisi DURDURMAZ
        print("UYARI: guncelleme denetimi hata verdi: %s" % e); return 1


if __name__ == "__main__":
    sys.exit(main())
