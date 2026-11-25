#!/usr/bin/env python3
"""D-172 yerel kapi (stdlib-only, SALT OKUR, ag YOK). Yerel ajan seridinin commit'ini pre-commit hook'undan denetler.

Depoyu DEGISTIRMEZ: hicbir dosya yazmaz, hicbir git durumu degistirmez; git'ten yalniz dal adi (rev-parse) ve indeks
(diff --cached) OKUNUR. Kurulum scripts/hook_kur.ps1'dir; bu arac commit aninda .git/hooks/pre-commit uzerinden kosar.
Kurallar (brief H1 SOZLESMESI): calisma dizini repo koku olmali (kokte .git yoksa exit 2, ust depoya TIRMANMAZ).
Dal adina gore kip:
  master / stable              -> RED: her zaman exit 1 (yerel ajan bu dallara commit etmez)
  ^d-NNN-[A-Za-z0-9._/-]+$     -> KARAR: staged her yol superagent/03_briefs/D-NNN_allowlist.json unfrozen listesinde
                                  harf duyarli TAM eslesme olmali; allowlist yok / bozuk JSON / decision alani farkli -> exit 2
  diger                        -> DOKUMAN: staged her yol `.md` ile bitmeli VE superagent/, external_refs/ altinda ya da
                                  repo kokunde olmali (kacis yolu yok: karar disi dalda kod commit'i engellenir)
Her kipte: office_events.jsonl staged ise exit 1 (journal PR'da degisemez; teslim_plan ATLAR, yerel_kapi REDDEDER -
teslim_plan calisma agacini planlar, yerel_kapi commit'i denetler). Staged yol kaynagi yalniz indekstir:
`git diff --cached --name-only --no-renames -z` (--no-renames: yeniden adlandirma silme+ekleme olarak gorunur;
aksi halde donmus bir dosyanin KAYNAK yolu ciktiya girmez ve silinmesi denetimden kacar - rapor §yorum).
Cikis: 0 temiz, 1 ihlal (her ihlal ayri satir, [IHLAL] oneki), 2 girdi/ortam hatasi. Cokme yok: beklenmeyen
durum exit 2 + acik mesaj (hook depoyu kilitlemez). Cikti ASCII-safe; son satir YEREL_KAPI PASS/FAIL.

  yerel_kapi.py          (hook'tan; argumansiz)   |   yerel_kapi.py --self-test
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRIEFS, JOURNAL = "superagent/03_briefs", "office_events.jsonl"
KARAR_RE = re.compile(r"^d-([0-9]{3})-[A-Za-z0-9._/-]+\Z")
RED = ("master", "stable")
DOC_KOK = ("superagent/", "external_refs/")


def say(s):
    print(str(s).encode("ascii", "backslashreplace").decode("ascii"), flush=True)  # ASCII-safe (PS 5.1 konsolu)


def git(cwd, args):
    """Kural yolundaki TEK git cagri noktasi; alt komutlar yalniz rev-parse ve diff (ikisi de salt-okur)."""
    try:
        p = subprocess.run(["git", "--no-optional-locks", "-C", cwd] + args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return 127, b""
    return p.returncode, p.stdout


def kapi(cwd, emit=say, gitfn=git):
    def end(code, msg):
        emit(msg); emit("YEREL_KAPI FAIL"); return code
    if not os.path.exists(os.path.join(cwd, ".git")): return end(2, "[GIRDI] repo koku degil (.git yok): " + os.path.abspath(cwd))
    rc, out = gitfn(cwd, ["symbolic-ref", "HEAD"])
    ref = out.decode("utf-8", "surrogateescape").strip() if rc == 0 else ""  # symbolic-ref: dogmamis dalda da kosar (ilk commit), ayrilmis HEAD'de hata
    if rc != 0 or not ref.startswith("refs/heads/"): return end(2, "[GIRDI] dal adi okunamadi ya da ayrilmis HEAD (exit=%d)" % rc)
    dal = ref[len("refs/heads/"):]
    if dal in RED: return end(1, "[IHLAL] yerel ajan '%s' dalina commit edemez (RED kip; AGENTS.md satir 25)" % dal)
    rc, out = gitfn(cwd, ["diff", "--cached", "--name-only", "--no-renames", "-z"])
    if rc != 0: return end(2, "[GIRDI] indeks okunamadi: git diff --cached exit=%d" % rc)
    if out.endswith(b"\0"): out = out[:-1]
    yollar = [p.decode("utf-8", "surrogateescape") for p in out.split(b"\0")] if out else []
    ih, kip = [], "DOKUMAN"
    m = KARAR_RE.match(dal)
    unf = None
    if m:
        kip = "KARAR"; did = "D-" + m.group(1)
        rel = "%s/%s_allowlist.json" % (BRIEFS, did)
        try:
            with open(os.path.join(cwd, *rel.split("/")), "rb") as f: al = json.loads(f.read().decode("utf-8-sig"))
        except (OSError, ValueError):
            return end(2, "[GIRDI] allowlist yok ya da bozuk JSON: " + rel)
        if not isinstance(al, dict) or al.get("decision") != did: return end(2, "[GIRDI] allowlist decision alani %s degil: %s" % (did, rel))
        unf = al.get("unfrozen")
        if not isinstance(unf, list) or not all(isinstance(u, str) for u in unf): return end(2, "[GIRDI] allowlist unfrozen alani metin listesi degil: " + rel)
    for p in yollar:
        if p == JOURNAL: ih.append("journal staged (office_events.jsonl PR'da degisemez): " + p)
        elif kip == "KARAR":
            if p not in unf: ih.append("unfrozen'da yok: " + p)
        elif not p.endswith(".md"): ih.append("DOKUMAN kipinde yalniz *.md: " + p)
        elif not (p.startswith(DOC_KOK) or "/" not in p): ih.append("DOKUMAN kipinde yol superagent/, external_refs/ ya da kokte olmali: " + p)
    for b in ih: emit("[IHLAL] " + b)
    if ih: return end(1, "[FAIL] kip=%s dal=%s: %d ihlal" % (kip, dal, len(ih)))
    emit("YEREL_KAPI PASS kip=%s dal=%s staged=%d" % (kip, dal, len(yollar)))
    return 0


def self_test():
    import shutil, tempfile
    tmp, res, k = tempfile.mkdtemp(prefix="_yerel_tmp_", dir=ROOT), [], [0]
    AL = {"decision": "D-900", "unfrozen": ["tools/a.py", "AGENTS.md"]}

    def fxgit(d, *args):
        """Self-test FIKSTURU: gecici depo kurmak icin yalniz init/add kosar; kural yolu (kapi) bunu KULLANMAZ."""
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        return subprocess.run(["git", "-C", d] + list(args), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)

    def fx(dal="d-900-x", files=(), al=AL, gitvar=True):
        """Gecici depo kurar (git init + HEAD dosyaya yazilir + git add), kapi() kosar -> (exit, satirlar)."""
        k[0] += 1; d = os.path.join(tmp, "r%d" % k[0])
        os.makedirs(os.path.join(d, *BRIEFS.split("/")))
        if gitvar:
            fxgit(d, "init", "-q")
            with open(os.path.join(d, ".git", "HEAD"), "w", newline="\n") as f: f.write("ref: refs/heads/%s\n" % dal)
        if al is not None:
            with open(os.path.join(d, *BRIEFS.split("/"), "D-900_allowlist.json"), "wb") as f:
                f.write(al if isinstance(al, bytes) else json.dumps(al).encode())
        for rel in files:
            p = os.path.join(d, *rel.split("/"))
            if os.path.dirname(p): os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w").close()
            if gitvar: fxgit(d, "add", "--", rel)
        out = []
        return kapi(d, out.append), out

    def sahte(dal, yollar, rc=0):
        """Gercek git kosmadan kip mantigini olcer: symbolic-ref/diff ciktilari enjekte edilir."""
        def g(cwd, args):
            if args[0] == "symbolic-ref":
                return (1, b"") if dal == "HEAD" else (rc, ("refs/heads/" + dal + "\n").encode())
            return 0, b"".join(p.encode() + b"\0" for p in yollar)
        out = []
        k[0] += 1; d = os.path.join(tmp, "r%d" % k[0]); os.makedirs(os.path.join(d, ".git"))
        os.makedirs(os.path.join(d, *BRIEFS.split("/")))
        with open(os.path.join(d, *BRIEFS.split("/"), "D-900_allowlist.json"), "wb") as f: f.write(json.dumps(AL).encode())
        return kapi(d, out.append, g), out

    def t(name, ok):
        res.append(bool(ok)); say(("[OK]   " if ok else "[FAIL] ") + name)
        if not ok: sys.stderr.write("[FAIL] " + name + "\n")
    pas = lambda o: o[-1] == "YEREL_KAPI PASS kip=%s" % "DOKUMAN" or any(l.startswith("YEREL_KAPI PASS") for l in o)
    npass = lambda o: not any(l.startswith("YEREL_KAPI PASS") for l in o) and o[-1] == "YEREL_KAPI FAIL"
    try:
        rc, o = fx(dal="master"); t("R1 master dalinda (staged bos) -> RED kip exit 1", rc == 1 and npass(o) and any("RED" in l for l in o))
        rc, o = fx(dal="stable"); t("R2 stable dalinda -> exit 1", rc == 1 and npass(o))
        rc, o = fx(files=["tools/a.py"]); t("R3 d-900-x, staged yol unfrozen'da -> exit 0 KARAR kipi", rc == 0 and "YEREL_KAPI PASS kip=KARAR dal=d-900-x staged=1" in o)
        rc, o = fx(files=["tools/x.py"]); t("R4 staged yol unfrozen'da degil -> exit 1, yol adiyla", rc == 1 and "[IHLAL] unfrozen'da yok: tools/x.py" in o and npass(o))
        rc, o = fx(files=["agents.md"]); t("R5 harf farki (agents.md staged, unfrozen'da AGENTS.md) -> exit 1", rc == 1 and npass(o))
        rc, o = fx(files=["tools/a.py"], al=None); t("R6 allowlist dosyasi yok -> exit 2", rc == 2 and npass(o))
        rc, o = fx(files=["tools/a.py"], al=b"{bozuk"); t("R7 allowlist bozuk JSON -> exit 2, traceback YOK", rc == 2 and npass(o))
        rc, o = fx(files=["tools/a.py"], al={"decision": "D-901", "unfrozen": ["tools/a.py"]}); t("R8 allowlist decision alani D-900 degil -> exit 2", rc == 2 and npass(o))
        rc, o = fx(files=[JOURNAL, "tools/a.py"], al={"decision": "D-900", "unfrozen": ["tools/a.py", JOURNAL]})
        t("R9 KARAR kipinde journal staged -> exit 1 (unfrozen'da yazili olsa da)", rc == 1 and any("journal staged" in l for l in o) and npass(o))
        rc, o = sahte("gelisiguzel-dal", ["superagent/x.md"]); t("R10 DOKUMAN kipi: superagent/x.md -> exit 0", rc == 0 and pas(o))
        rc, o = sahte("gelisiguzel-dal", ["tools/x.py"]); t("R11 DOKUMAN kipi: tools/x.py -> exit 1 (kacis yolu yok)", rc == 1 and npass(o))
        rc, o = sahte("gelisiguzel-dal", ["README.md"]); t("R12 DOKUMAN kipi: kok README.md -> exit 0", rc == 0 and pas(o))
        rc, o = sahte("gelisiguzel-dal", [JOURNAL]); t("R13 DOKUMAN kipi: journal staged -> exit 1", rc == 1 and npass(o))
        rc, o = fx(gitvar=False); t("R14 kokte .git yok -> exit 2, ust depoya TIRMANMAZ", rc == 2 and npass(o))
        rc, o = sahte("d-12-x", ["superagent/x.md"]); rc2, o2 = sahte("d-12-x", ["tools/x.py"])
        t("R15 dal d-12-x (uc hane degil) -> DOKUMAN kipi (KARAR DEGIL)", rc == 0 and pas(o) and rc2 == 1)
        rc, o = sahte("gelisiguzel-dal", ["superagent/dosya adi.md", "superagent/\u015f.md"])
        t("R16 bosluklu / ASCII-disi yol: kip kuralina gore degerlendirilir, cokmez (DOKUMAN'da .md gecerli)", rc == 0 and pas(o))
        with open(os.path.abspath(__file__), encoding="utf-8") as f: src = f.read()
        alt = set(re.findall(r'(?:gitfn\(cwd, \[|fxgit\(d, )"([a-z-]+)"', src))
        t("R17 kaynakta kabuk-kipi yok; git alt komutlari yalniz symbolic-ref/diff (kural yolu) + init/add/commit (fikstur)",
          "shell" + "=True" not in src and alt == {"symbolic-ref", "diff", "init", "add", "commit"} and src.count("subprocess.run(") == 3)
        rc19, o19 = fx()  # R19 fiksturu asagida kurulur (yer tutucu degil; gercek git ile ayri olcum)
        k[0] += 1; d = os.path.join(tmp, "r%d" % k[0]); os.makedirs(os.path.join(d, *BRIEFS.split("/")))
        fxgit(d, "init", "-q")
        with open(os.path.join(d, ".git", "HEAD"), "w", newline="\n") as f: f.write("ref: refs/heads/d-900-x\n")
        with open(os.path.join(d, *BRIEFS.split("/"), "D-900_allowlist.json"), "wb") as f: f.write(json.dumps(AL).encode())
        os.makedirs(os.path.join(d, "tools")); open(os.path.join(d, "tools", "eski.py"), "w").close()
        fxgit(d, "add", "--", "tools/eski.py"); fxgit(d, "commit", "-q", "-m", "x")
        os.remove(os.path.join(d, "tools", "eski.py")); fxgit(d, "add", "--", "tools/eski.py")
        open(os.path.join(d, "tools", "yeni.py"), "w").close(); fxgit(d, "add", "--", "tools/yeni.py")  # rename tespiti: ici bos iki dosya %100 benzer
        o19 = []; rc19 = kapi(d, o19.append)
        t("R19 yeniden adlandirma (gercek git): silinen KAYNAK yol unfrozen'da yok -> exit 1 (--no-renames sayesinde kaynak gorunur)", rc19 == 1 and "[IHLAL] unfrozen'da yok: tools/eski.py" in o19)
        rc, o = sahte("HEAD", [])
        t("R20 ayrilmis HEAD (detached) -> exit 2", rc == 2 and npass(o))
        rc, o = fx(files=[]); t("R21 KARAR kipinde staged bos -> exit 0 (ihlal yok)", rc == 0 and any("staged=0" in l for l in o))
        rc, o = sahte("gelisiguzel-dal", ["docs/x.md"])
        t("R22 DOKUMAN kipi: docs/x.md (superagent/external_refs/kok disi) -> exit 1", rc == 1 and npass(o))
    except Exception as e:
        t("self-test istisnasiz bitti (%s: %s)" % (type(e).__name__, e), False)
    finally:
        for dp, _, fs in os.walk(tmp):
            for f in fs: os.chmod(os.path.join(dp, f), 0o666)
        shutil.rmtree(tmp, ignore_errors=True)
    t("R18 gecici dizin silindi, kalinti yok", not os.path.exists(tmp) and not [x for x in os.listdir(ROOT) if x.startswith("_yerel_tmp_")])
    say("YEREL_KAPI SELFTEST %s (%d/%d)" % ("PASS" if all(res) else "FAIL", sum(res), len(res)))
    return 0 if all(res) else 1


def main(argv):
    if argv == ["--self-test"]: return self_test()
    if argv: say("[GIRDI] kullanim: yerel_kapi.py [--self-test]"); say("YEREL_KAPI FAIL"); return 2
    return kapi(os.getcwd())


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
