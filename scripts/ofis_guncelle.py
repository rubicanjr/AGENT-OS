#!/usr/bin/env python3
"""D-139 OFIS_AC acilis guncellemesi (stdlib-only). scripts/ofis_ac.ps1 cagirir.

Yalniz CI'i yesil gecmis commit'lere ilerleyen `stable` dalini ceker (master'i dogrudan DEGIL).
`stable`, `master`'in atasi/esiti DEGILSE ya da hedef agacta harf cakismasi varsa guncelleme YAPILMAZ (delta review N-1, N-3).
Gelen commit'leri ve degisen dosyalari EKRANA yazar; onceki surumu refs/ofis/onceki altinda saklar.
Veto: `git config --local agentos.guncelleme off` -> guncelleme yapilmaz.
Cikis: 0 = guncel / atlandi, 10 = guncellendi, 1 = guncellenemedi (ofis mevcut surumle acilir).
D-259: --geri onceki surume, --guncele-don guncel surume gecer (0 = tamam / zaten orada, 1 = gecilmedi). Kilit silmez, onarmaz.
--geri, acik ya da okunamayan gorev karti varken gecmez; --guncele-don kartlara bakmaz (eski surumde takilip kalinmasin).
"""
import argparse, json, os, re, shutil, socket, stat, subprocess, sys, tempfile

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


def yarim_durum(repo):
    """Yarida kalmis ya da suren git islemi varsa nedeni, yoksa None. Olculemeyen durum da nedendir (fail-closed)."""
    rc, gd = git(repo, "rev-parse", "--git-common-dir")
    rc2, gd2 = git(repo, "rev-parse", "--git-dir")
    if rc != 0 or rc2 != 0: return "git calismadi ya da burasi bir repo degil"
    for d in {os.path.realpath(os.path.join(repo, x)) for x in (gd, gd2)}:
        kilit = [os.path.join(d, x) for x in os.listdir(d) if x.endswith(".lock")]
        kilit += [os.path.join(k, x) for k, _, ds in os.walk(os.path.join(d, "refs")) for x in ds if x.endswith(".lock")]
        if kilit: return "git kilidi duruyor (%s)" % ", ".join(sorted(os.path.relpath(k, d).replace(os.sep, "/") for k in kilit))
        for x in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "BISECT_LOG", "sequencer", "rebase-merge", "rebase-apply"):
            if os.path.lexists(os.path.join(d, x)): return "bitmemis git islemi var (%s)" % x
    rc, fark = git(repo, "diff", "--cached", "--name-only", "--no-renames", "-z", "HEAD")
    fark = [x for x in fark.split("\0") if x]
    if rc != 0: return "hazirlanan dosyalar okunamadi"
    return "%d dosya kayitli surumle ayni degil (ornek: %s)" % (len(fark), temiz(fark[0])) if fark else None


KART_OKU = """import sys
sys.path.insert(0, sys.argv[1])
import office_stream
office_stream.ROOT = sys.argv[2]
import office_pilot as p
with p.locked() as (_, (kartlar, _, _)):
    print(" ".join(sorted(k for k, c in kartlar.items() if c["verification"] in p.UNCERTAIN | {"pending"})))
"""


def acik_kart(repo):
    """Bitisi dogrulanmamis kart varsa ya da kartlar okunamiyorsa nedeni, yoksa None. Gunluge yazmaz.
    Ayri surec: gunluk kilidi takilirsa sure dolar ve gecis yapilmaz."""
    repo = os.path.abspath(repo)
    rc, ayar = git(repo, "config", "--local", "--list", "-z")
    if rc != 0: return "gorev gunlugu ayari okunamadi"
    pilot = [x.partition("\n")[2].strip() for x in ayar.split("\0") if x.partition("\n")[0] == "agentos.pilot"][-1:]
    if pilot and not re.fullmatch(r"\.d209-[a-z0-9_-]+", pilot[0]): return "gorev gunlugu ayari gecersiz (agentos.pilot)"
    # klasor hic yoksa kart da yoktur (yeni kurulum); klasor var, gunluk yoksa karari office_pilot verir
    yollar = [os.path.join(repo, x, "pilot.jsonl") for x in pilot if os.path.lexists(os.path.join(repo, x))]
    if os.environ.get("AGENT_OS_OFFICE_STREAM"): yollar.append(os.environ["AGENT_OS_OFFICE_STREAM"])
    for yol in yollar:
        env = {k: v for k, v in os.environ.items() if k != "AGENT_OS_PILOT_SYNC"}  # esitleme gunluge yazar
        try:
            p = subprocess.run([sys.executable, "-B", "-c", KART_OKU, os.path.join(ROOT, "tools"), repo], stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, env=dict(env, AGENT_OS_OFFICE_STREAM=yol), timeout=120)
        except (OSError, subprocess.SubprocessError):
            p = None
        if p is None or p.returncode != 0: return "gorev kartlarinin durumu okunamadi (%s)" % temiz("/".join(os.path.normpath(yol).split(os.sep)[-2:]))
        acik = p.stdout.decode("ascii", "replace").split()
        if acik:
            return ("bitisi dogrulanmamis gorev karti var (%s); onceki surum bu karti dogrulamadan kapatabilir. "
                    "OFIS_AC ile acin, gorevi dogrulayip karti kapatin, OFIS_KAPAT'tan sonra yeniden deneyin" % ", ".join(acik))
    return None


def gecis(repo, geri, portlar=None, out=print):
    """D-259: ayrik HEAD ile onceki surume gecer ya da master'a doner. master oynamaz; her engelde hicbir sey degismez, cikis 1."""
    def dur(neden):
        out("DURDU: %s. Hicbir sey degistirilmedi." % neden); return 1
    neden = yarim_durum(repo)
    if neden: return dur("onceki guncelleme yarida kalmis ya da su anda suruyor olabilir: %s. Kilit silinmedi, onarim yapilmadi; once bu durum incelenmeli" % neden)
    if portlar is None:
        from ofis_servis import SERVISLER
        portlar = [s[1] for s in SERVISLER]
    from ofis_servis import port_acik
    def ofis_acik():
        acik = [str(p) for p in portlar if port_acik(p)]
        return "ofis acik (port %s). Once OFIS_KAPAT calistirin" % ", ".join(acik) if acik else None
    neden = ofis_acik()
    if neden: return dur(neden)
    def surum():
        return [git(repo, "rev-parse", "--verify", "--quiet", x + "^{commit}") for x in ("HEAD", "refs/heads/master", "refs/ofis/onceki")]
    ilk = surum()
    (r1, simdi), (r2, ana), (r3, onceki) = ilk
    rc, dal = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    if r1 or r2 or rc: return dur("surum bilgisi okunamadi")
    if r3 or onceki == ana or git(repo, "merge-base", "--is-ancestor", onceki, ana)[0] != 0:
        if geri or dal != "master": return dur("kayitli gecerli bir onceki surum yok")
    hedef = onceki if geri else ana
    if (dal, simdi) == (("HEAD", onceki) if geri else ("master", ana)):
        out("zaten bu surumde (%s)." % simdi[:7]); return 0
    if (dal, simdi) != (("master", ana) if geri else ("HEAD", onceki)):
        return dur("depo beklenen surumde degil (%s, %s)" % (temiz(dal), simdi[:7]))
    rc, st = git(repo, "--no-optional-locks", "status", "--porcelain", "--untracked-files=no", "--no-renames", "-z")
    kirli = [x[3:] for x in st.split("\0") if len(x) > 3 and x[3:] != RUNTIME and not x[3:].endswith("-verify.jsonl")]
    if rc or kirli: return dur("kaydedilmemis dosya degisikligi var (%s)" % (temiz(kirli[0]) if kirli else "okunamadi"))
    rc, agac = git(repo, "ls-tree", "-r", "--name-only", "-z", hedef)
    yollar = [x for x in agac.split("\0") if x]
    if rc or harf_cakismasi(yollar) or any(guvensiz_ad(y) for y in yollar): return dur("hedef surumde bu diske yazilamayacak dosya adi var")
    rc, ek = git(repo, "diff", "--name-only", "--no-renames", "--diff-filter=A", "-z", simdi, hedef)
    cak = yerel_cakisma(repo, simdi, [y for y in ek.split("\0") if y]) if rc == 0 else "?"
    if cak: return dur("yerel bir dosyanin ustune yazilacakti (%s)" % temiz(cak))
    neden = acik_kart(repo) if geri else None
    # kart denetimi 120 sn surebilir: o arada ofis acilmis ya da guncelleme calismis olabilir
    neden = neden or ofis_acik() or yarim_durum(repo) or (surum() != ilk and "denetim surerken surum degisti; yeniden deneyin")
    if neden: return dur(neden)
    rc, _ = git(repo, *(["switch", "--quiet", "--detach", hedef] if geri else ["switch", "--quiet", "master"]), timeout=900)
    neden = yarim_durum(repo)
    son = git(repo, "rev-parse", "HEAD")[1]
    if neden or (rc == 0 and son != hedef):
        out("HATA: gecis YARIDA KALDI (%s). Ofisi acmayin; komutu yinelemeyin, once bu durum incelenmeli." % (neden or "beklenen surume ulasilmadi")); return 1
    if rc and son == simdi: return dur("git gecisi kabul etmedi")
    if rc: out("HATA: gecis sonucu belirsiz (simdiki surum %s). Ofisi acmayin, once bu durum incelenmeli." % son[:7]); return 1
    out("tamam: %s -> %s. Simdi OFIS_AC calistirin." % (simdi[:7], hedef[:7]))
    if geri:
        var = "--guncele-don" in git(repo, "show", hedef + ":scripts/ofis_guncelle.py")[1]
        out("Bu surumde guncelleme kapali. Guncele donmek icin once OFIS_KAPAT, sonra: " + ("python scripts\\ofis_guncelle.py --guncele-don" if var else "git switch master"))
    else:
        out("Not: guncelleme aciksa OFIS_AC acilista daha yeni surum varsa ona gecer; o zaman --geri %s surumune doner. Bu surumde kalmak icin OFIS_AC'tan once: git config --local agentos.guncelleme off" % hedef[:7])
    return 0


def _rm_ro(func, path, _exc):
    os.chmod(path, stat.S_IWRITE); func(path)


def _rmtree(path):
    if sys.version_info >= (3, 12): shutil.rmtree(path, onexc=_rm_ro)
    else: shutil.rmtree(path, onerror=_rm_ro)


def self_test():
    tmp = tempfile.mkdtemp(prefix="_guncelle_tmp_", dir=ROOT)
    res = []
    eski = {k: os.environ.pop(k, None) for k in ("AGENT_OS_OFFICE_STREAM", "AGENT_OS_TOKEN_DIR", "AGENT_OS_PILOT_SYNC")}
    os.environ["AGENT_OS_TOKEN_DIR"] = os.path.join(tmp, "jeton")  # gercek kapanis kayitlarina bakilmaz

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
        g(work, "config", "maintenance.auto", "false"); g(work, "config", "gc.auto", "0")  # arka plan bakiminin gecici kilidi iz() olcusunu bozar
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
        def d259(ad, onceki=True):
            """master'i iki commit'li depo: `once` (kayitli onceki) -> `yeni`; komutlar ofis portlarina bakmadan kosar."""
            up, w = kur(ad); once = g(w, "rev-parse", "HEAD"); yeni = ilerlet(up); guncelle(w, out=lambda *_: None)
            if not onceki: g(w, "update-ref", "-d", "refs/ofis/onceki")
            return w, once, yeni
        def iz(w):
            """HEAD, dal, kilit dosyalari, index ve izlenen dosyalarin durumu: 'hicbir sey degismedi' olcusu."""
            gd = os.path.join(w, ".git"); x = lambda *p: open(os.path.join(w, *p), "rb").read()
            return (x(".git", "HEAD"), g(w, "rev-parse", "refs/heads/master"), x(".git", "index"), x("tools", "a.py"), x("office_events.jsonl"),
                    sorted(os.path.join(k, f) for k, _, fs in os.walk(gd) for f in fs if f.endswith(".lock")))
        def ret(w, geri, sozcuk, **kw):
            log = []; a = iz(w); rc = gecis(w, geri, kw.get("portlar", []), log.append)
            return rc == 1 and iz(w) == a and "Hicbir sey degistirilmedi" in log[-1] and sozcuk in log[-1]
        w, once, yeni = d259("g1"); yaz(w, RUNTIME, '{"e":2}\n'); log = []; sus = lambda *_: None
        t("R1 --geri: HEAD onceki surum, master yerinde, eski surumde komut yoksa git switch master yazar", gecis(w, True, [], log.append) == 0
          and g(w, "rev-parse", "HEAD") == once and g(w, "rev-parse", "master") == yeni and iz(w)[3].replace(b"\r\n", b"\n") == b"a = 1\n" and "git switch master" in log[-1])
        t("R2 geri donusten sonra acilis guncellemesi yapilmaz", guncelle(w, out=sus) == 0 and g(w, "rev-parse", "HEAD") == once)
        a = iz(w); t("R9a --geri ikinci kez: degisiklik yok", gecis(w, True, [], sus) == 0 and iz(w) == a)
        gun = iz(w)[4]; t("R3 --guncele-don: master, ayni SHA", gecis(w, False, [], sus) == 0 and g(w, "rev-parse", "--abbrev-ref", "HEAD") == "master"
          and g(w, "rev-parse", "HEAD") == yeni and iz(w)[3].replace(b"\r\n", b"\n") == b"a = 2\n")
        t("R4 yerel gorev gunlugu iki yonde ayni", gun == iz(w)[4] == b'{"e":2}\n')
        a = iz(w); t("R9b --guncele-don ikinci kez: degisiklik yok", gecis(w, False, [], sus) == 0 and iz(w) == a)
        yaz(w, "docs/x.md", "yerel\n"); t("R5 izlenen dosya kirli -> cikis 1", ret(w, True, "docs/x.md"))
        w, once, yeni = d259("g2", onceki=False); r6 = ret(w, True, "onceki surum yok")
        g(w, "update-ref", "refs/ofis/onceki", g(w, "commit-tree", "HEAD^{tree}", "-m", "yabanci")); t("R6 onceki yok / master'in atasi degil -> cikis 1", r6 and ret(w, True, "onceki surum yok"))
        up, w = kur("g3"); g(up, "rm", "-q", "docs/x.md"); ilerlet(up); guncelle(w, out=sus); yaz(w, "docs/x.md", "benim\n")
        t("R7 izlenmeyen yerel dosya ezilecekti -> cikis 1, dosya ayni", ret(w, True, "docs/x.md") and open(os.path.join(w, "docs", "x.md")).read() == "benim\n")
        w, once, yeni = d259("g4")
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0)); s.listen(1); t("R8 ofis portu acik -> cikis 1", ret(w, True, "OFIS_KAPAT", portlar=[s.getsockname()[1]]))
        gercek, log = globals()["git"], []
        def takildi(repo, *args, **kw):
            r = gercek(repo, *args, **kw); return (1, "") if args[0] == "switch" else r
        globals()["git"] = takildi
        try: rc = gecis(w, True, [], log.append)
        finally: globals()["git"] = gercek
        t("R11 gecis bitti ama git hata dondurdu: sessiz kalmaz, cikis 1", rc == 1 and len(log) == 1 and "belirsiz" in log[0] and once[:7] in log[0])
        gecis(w, False, [], sus)
        r17, asil = [], globals()["acik_kart"]
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0)); kapi = s.getsockname()[1]
            kilit = os.path.join(w, ".git", "index.lock")
            for olay, sozcuk in ((lambda _: g(w, "update-ref", "refs/ofis/onceki", yeni) and None, "surum degisti"),
                                 (lambda _: open(kilit, "w").close(), "index.lock"), (lambda _: s.listen(1), "OFIS_KAPAT")):
                bas = g(w, "rev-parse", "HEAD"); log = []; globals()["acik_kart"] = olay
                try: rc = gecis(w, True, [kapi], log.append)
                finally: globals()["acik_kart"] = asil
                r17.append(rc == 1 and sozcuk in log[-1] and "Hicbir sey degistirilmedi" in log[-1] and g(w, "rev-parse", "HEAD") == bas == yeni)
                g(w, "update-ref", "refs/ofis/onceki", once)
                if sozcuk == "index.lock": os.remove(kilit)
        t("R17 kart denetimi surerken surum degisir / kilit olusur / ofis acilir -> cikis 1, gecis yok", r17 == [True] * 3)
        r10 = []
        for geri in (True, False):
            for kilit in ("HEAD.lock", "refs/heads/master.lock", "index.lock"):
                tam = os.path.join(w, ".git", *kilit.split("/")); open(tam, "w").close(); r10.append(ret(w, geri, kilit)); os.remove(tam)
            g(w, "read-tree", once if geri else yeni); r10.append(ret(w, geri, "ayni degil")); g(w, "read-tree", "HEAD")
            gecis(w, True, [], sus)  # ikinci tur eski surumde kosar
        t("R10 yarim guncelleme: HEAD / master / index kilidi ya da index HEAD'den farkli -> iki komut da cikis 1, hicbir sey degismez, kilit durur", r10 == [True] * 8)
        def gorev(w, *adimlar):
            """Sahte GEN karti: gunluk satirlarini urunun append_card'i yazar; ag yok."""
            g(w, "config", "--local", "agentos.pilot", ".d209-pilot"); d = os.path.join(w, ".d209-pilot"); os.makedirs(d, exist_ok=True)
            kod = KART_OKU.split("with ")[0] + """
import json
with p.locked(create=True) as (h, _):
    sha = "a" * 40; (p.journal().parent / "GEN-01.claim").write_bytes(sha.encode() + b"\\n")
    for rol, durum, sonuc in json.loads(sys.argv[3]):
        sid = None if durum == "SCHEDULED" else "devin-" + "0" * 32
        p.append_card(h, dict(task_id="GEN-01", source_sha=sha, session_id=sid, files=[], report="b" * 64, server=p.GENEL_SERIT, state=durum, verification=sonuc), rol)
"""
            yol = os.path.join(d, "pilot.jsonl")
            subprocess.run([sys.executable, "-B", "-c", kod, os.path.join(ROOT, "tools"), w, json.dumps(adimlar)], check=True, env=dict(os.environ, AGENT_OS_OFFICE_STREAM=yol))
            return yol
        bas = [("SYSTEM", "SCHEDULED", "pending"), ("BUILDER", "IN_PROGRESS", "pending")]
        def oku(yol):
            with open(yol, "rb") as f: return f.read()
        r12 = []
        for i, adim in enumerate((bas[:1], bas, bas + [("SYSTEM", "ON_HOLD", "builder_stopped")])):
            w, once, yeni = d259("k%d" % i); yol = gorev(w, *adim); a = oku(yol); r12.append(ret(w, True, "GEN-01") and oku(yol) == a)
        t("R12 acik kart (gonderiliyor / calisiyor / bitisi belirsiz) -> --geri cikis 1, gunluk ayni", r12 == [True] * 3)
        kos, ortam = subprocess.run, []
        def izle(c, **kw):
            if KART_OKU in c: ortam.append(kw["env"])
            return kos(c, **kw)
        os.environ["AGENT_OS_PILOT_SYNC"] = "1"; subprocess.run = izle
        try: r18 = ret(w, True, "GEN-01") and oku(yol) == a
        finally: subprocess.run = kos; os.environ.pop("AGENT_OS_PILOT_SYNC")
        t("R18 esitleme acikken de kart denetimi esitleme kosmaz, gunluk ayni", r18 and len(ortam) == 1 and "AGENT_OS_PILOT_SYNC" not in ortam[0])
        yaz(w, ".d209-pilot/pilot.jsonl", a.decode() + '{"seq": 9'); r13 = [ret(w, True, "okunamadi")]
        os.remove(yol); r13.append(ret(w, True, "okunamadi") and not os.path.exists(yol))
        g(w, "config", "--local", "agentos.pilot", "../x"); r13.append(ret(w, True, "gecersiz"))
        t("R13 bozuk gunluk / gunluk silinmis ama gorev kaydi duruyor / gecersiz ayar -> --geri cikis 1", r13 == [True] * 3)
        w, once, yeni = d259("k3"); g(w, "config", "--local", "agentos.pilot", ".d209-pilot"); d = os.path.join(w, ".d209-pilot")
        r14 = [gecis(w, True, [], sus) == 0 and not os.path.exists(d)]; gecis(w, False, [], sus); os.makedirs(d)
        t("R14 gunluk hic yok (klasorsuz / bos klasor) -> --geri gecer, dosya olusturmaz", r14 + [gecis(w, True, [], sus) == 0 and os.listdir(d) == []] == [True] * 2)
        w, once, yeni = d259("k4"); gorev(w, *(bas + [("VERIFIER", "WAITING_DECISION", "operator_review")]))
        r15 = [gecis(w, True, [], sus) == 0 and g(w, "rev-parse", "HEAD") == once]; _rmtree(os.path.join(w, ".d209-pilot")); yol = gorev(w, *bas); a = oku(yol)
        r15.append(gecis(w, False, [], sus) == 0 and g(w, "rev-parse", "HEAD") == yeni and oku(yol) == a)
        t("R15 sonucu gelmis kart --geri'yi, acik kart --guncele-don'u engellemez", r15 == [True] * 2)
        up, w = kur("k5"); ilk = ilerlet(up); guncelle(w, out=sus); gecis(w, True, [], sus); yaz(up, "tools/a.py", "a = 3\n"); g(up, "add", "-A"); g(up, "commit", "-q", "-m", "ucuncu")
        g(up, "push", "-q", "origin", "HEAD:master", "HEAD:stable"); log = []; rc = gecis(w, False, [], log.append)
        t("R16 geri donusteyken stable ilerledi: --guncele-don bunu onceden soyler, acilis yeni surume gecer, onceki surum degisir", rc == 0 and g(w, "rev-parse", "HEAD") == ilk
          and "agentos.guncelleme off" in log[-1] and guncelle(w, out=sus) == 10 and g(w, "rev-parse", "HEAD") == g(up, "rev-parse", "HEAD") and g(w, "rev-parse", "refs/ofis/onceki") == ilk)
    except Exception as e:
        t("self-test istisnasi: %r" % (e,), False)
    finally:
        os.environ.pop("AGENT_OS_TOKEN_DIR"); os.environ.update({k: v for k, v in eski.items() if v is not None})
        _rmtree(tmp)
    t("U12 gecici dizin silindi", not os.path.exists(tmp))
    ok = all(res)
    print("SELFTEST %s (%d/%d)" % ("PASS" if ok else "FAIL", sum(res), len(res)))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="OFIS_AC acilis guncellemesi")
    ap.add_argument("--repo", default=ROOT); ap.add_argument("--remote", default="origin"); ap.add_argument("--ref", default="stable")
    ap.add_argument("--self-test", action="store_true")
    yon = ap.add_mutually_exclusive_group(); yon.add_argument("--geri", action="store_true"); yon.add_argument("--guncele-don", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test: return self_test()
    if a.geri or a.guncele_don:
        try:
            return gecis(a.repo, a.geri)
        except Exception as e:
            print("HATA: gecis denetimi calismadi (%s). Ofisi acmadan once durumu inceleyin." % type(e).__name__); return 1
    try:
        return guncelle(a.repo, a.remote, a.ref)
    except Exception as e:  # guncelleme hatasi ofisi DURDURMAZ
        print("UYARI: guncelleme denetimi hata verdi: %s" % e); return 1


if __name__ == "__main__":
    sys.exit(main())
