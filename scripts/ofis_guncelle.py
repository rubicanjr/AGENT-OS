#!/usr/bin/env python3
"""D-139 OFIS_AC acilis guncellemesi (stdlib-only). scripts/ofis_ac.ps1 cagirir.

Yalniz CI'i yesil gecmis commit'lere ilerleyen `stable` dalini ceker (master'i dogrudan DEGIL).
Gelen commit'leri ve degisen dosyalari EKRANA yazar; onceki surumu refs/ofis/onceki altinda saklar.
Veto: `git config --local agentos.guncelleme off` -> guncelleme yapilmaz.
Cikis: 0 = guncel / atlandi, 10 = guncellendi, 1 = guncellenemedi (ofis mevcut surumle acilir).
"""
import argparse, os, shutil, stat, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNTIME = "office_events.jsonl"
KOD = ("tools/", "scripts/", "office3d/")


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
    rc, _ = git(repo, "fetch", "--quiet", "--no-tags", remote, ref)
    if rc != 0:
        out("UYARI: '%s/%s' alinamadi (ag yok ya da dal henuz yok); mevcut surumle devam (%s)." % (remote, ref, once[:7])); return 1
    rc, yeni = git(repo, "rev-parse", "--verify", "--quiet", "FETCH_HEAD^{commit}")
    if rc != 0: return 1
    if yeni == once or git(repo, "merge-base", "--is-ancestor", yeni, once)[0] == 0:
        out("guncel (%s)." % once[:7]); return 0
    if git(repo, "merge-base", "--is-ancestor", once, yeni)[0] != 0:
        out("UYARI: yerel master '%s' ile ileri-sarilamaz (yerel commit var); guncelleme YAPILMADI." % ref); return 1
    _, log = git(repo, "log", "--oneline", "--no-decorate", "-n", "20", once + ".." + yeni)
    _, dosya = git(repo, "diff", "--name-status", "--no-renames", once, yeni)
    satir = [d for d in dosya.splitlines() if d.strip()]
    kod = [d for d in satir if d.split("\t")[-1].startswith(KOD)]
    out("GUNCELLEME (CI'i yesil gecmis '%s' dali): %s -> %s" % (ref, once[:7], yeni[:7]))
    for l in log.splitlines(): out("  commit " + l)
    for d in satir[:40]: out("  dosya  " + d.replace("\t", " "))
    if len(satir) > 40: out("  ... (+%d dosya)" % (len(satir) - 40))
    out("  calistirilabilir kod degisikligi: %d dosya (tools/, scripts/, office3d/)" % len(kod))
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
        subprocess.run(["git", "init", "-q", "--bare", "-b", "master", origin], check=True)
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
