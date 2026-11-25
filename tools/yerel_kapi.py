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
GUNLUK_RE = re.compile(r"^agentos[0-9][0-9A-Za-z_.-]*\.md\Z")  # ci_gate.py is_doc ile ayni kural (kokte yalniz README.md ya da gunluk)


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
        rc, ham = gitfn(cwd, ["show", ":" + rel.replace(os.sep, "/")])  # yetki kaynagi INDEKS: commit'in kendisi; calisma agacindaki (stage edilmemis) degisiklik yetki olamaz
        if rc != 0: return end(2, "[GIRDI] allowlist indekste yok (stage edilmemis ya da hic yok): " + rel)
        try:
            al = json.loads(ham.decode("utf-8-sig"))
        except (UnicodeDecodeError, ValueError):
            return end(2, "[GIRDI] allowlist bozuk JSON: " + rel)
        if not isinstance(al, dict) or al.get("decision") != did: return end(2, "[GIRDI] allowlist decision alani %s degil: %s" % (did, rel))
        unf = al.get("unfrozen")
        if not isinstance(unf, list) or not all(isinstance(u, str) for u in unf): return end(2, "[GIRDI] allowlist unfrozen alani metin listesi degil: " + rel)
    for p in yollar:
        if p == JOURNAL: ih.append("journal staged (office_events.jsonl PR'da degisemez): " + p)
        elif kip == "KARAR":
            if p not in unf: ih.append("unfrozen'da yok: " + p)
        elif not p.endswith(".md"): ih.append("DOKUMAN kipinde yalniz *.md: " + p)
        elif not (p.startswith(DOC_KOK) or ("/" not in p and (p == "README.md" or GUNLUK_RE.match(p)))):
            ih.append("DOKUMAN kipinde yol superagent/, external_refs/, kok README.md ya da agentos gunlugu olmali: " + p)
    for b in ih: emit("[IHLAL] " + b)
    if ih: return end(1, "[FAIL] kip=%s dal=%s: %d ihlal" % (kip, dal, len(ih)))
    emit("YEREL_KAPI PASS kip=%s dal=%s staged=%d" % (kip, dal, len(yollar)))
    return 0


def self_test():
    import shutil, tempfile
    tmp, res, k = tempfile.mkdtemp(prefix="_yerel_tmp_", dir=ROOT), [], [0]
    AL = {"decision": "D-900", "unfrozen": ["tools/a.py", "AGENTS.md", "superagent/03_briefs/D-900_allowlist.json"]}

    def fxgit(d, *args):
        """Self-test FIKSTURU: gecici depo kurmak icin yalniz init/add kosar; kural yolu (kapi) bunu KULLANMAZ."""
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t", GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="commit.gpgsign", GIT_CONFIG_VALUE_0="false")
        return subprocess.run(["git", "-C", d] + list(args), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
    def kur(dal="d-900-x", al=AL, commit=False, gitvar=True):
        """Gercek gecici depo: init + HEAD dosyaya yazilir + allowlist (varsa) indekste; commit=True ise commit'lenir."""
        k[0] += 1; d = os.path.join(tmp, "r%d" % k[0]); os.makedirs(os.path.join(d, *BRIEFS.split("/")))
        if gitvar:
            fxgit(d, "init", "-q")
            with open(os.path.join(d, ".git", "HEAD"), "w", newline="\n") as f: f.write("ref: refs/heads/%s\n" % dal)
        if al is not None:
            with open(os.path.join(d, *BRIEFS.split("/"), "D-900_allowlist.json"), "wb") as f: f.write(al if isinstance(al, bytes) else json.dumps(al).encode())
            if gitvar: fxgit(d, "add", "--", BRIEFS + "/D-900_allowlist.json")
        if commit: fxgit(d, "commit", "-q", "-m", "x")
        return d
    def fx(dal="d-900-x", files=(), al=AL, gitvar=True):
        """kur() uzerine dosyalar indekslenir, kapi() kosar -> (exit, satirlar)."""
        d = kur(dal, al, gitvar=gitvar)
        for rel in files:
            p2 = os.path.join(d, *rel.split("/"))
            if os.path.dirname(p2): os.makedirs(os.path.dirname(p2), exist_ok=True)
            open(p2, "w").close()
            if gitvar: fxgit(d, "add", "--", rel)
        out = []
        return kapi(d, out.append), out
    def sahte(dal, yollar, rc=0):
        """Gercek git kosmadan kip mantigini olcer: symbolic-ref/diff/show ciktilari enjekte edilir."""
        def g(cwd, args):
            if args[0] == "symbolic-ref":
                return (1, b"") if dal == "HEAD" else (rc, ("refs/heads/" + dal + "\n").encode())
            if args[0] == "show": return 0, json.dumps(AL).encode()
            return 0, b"".join(p3.encode() + b"\0" for p3 in yollar)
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
        rc, o = fx(dal="master"); t("R1 master dalinda -> RED kip exit 1 (kip indeksi okumadan once keser)", rc == 1 and npass(o) and any("RED" in l for l in o))
        rc, o = fx(dal="stable"); t("R2 stable dalinda -> exit 1, RED kipi", rc == 1 and npass(o) and any("RED" in l for l in o))
        rc, o = fx(files=["tools/a.py"]); t("R3 d-900-x, staged yol unfrozen'da -> exit 0 KARAR kipi", rc == 0 and "YEREL_KAPI PASS kip=KARAR dal=d-900-x staged=2" in o)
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
        t("R17 kaynakta kabuk-kipi yok; git alt komutlari yalniz symbolic-ref/diff (kural yolu) + init/add/commit (fikstur); show indeksten okur",
          "shell" + "=True" not in src and alt == {"symbolic-ref", "diff", "show", "init", "add", "commit"} and src.count("subprocess.run(") == 3)
        d = kur(); os.makedirs(os.path.join(d, "tools")); open(os.path.join(d, "tools", "eski.py"), "w").close()
        fxgit(d, "add", "--", "tools/eski.py"); fxgit(d, "commit", "-q", "-m", "x")
        os.remove(os.path.join(d, "tools", "eski.py")); fxgit(d, "add", "--", "tools/eski.py")
        open(os.path.join(d, "tools", "yeni.py"), "w").close(); fxgit(d, "add", "--", "tools/yeni.py")  # rename tespiti: ici bos iki dosya %100 benzer
        o19 = []; rc19 = kapi(d, o19.append)
        t("R19 yeniden adlandirma (gercek git): silinen KAYNAK yol unfrozen'da yok -> exit 1 (--no-renames sayesinde kaynak gorunur)", rc19 == 1 and "[IHLAL] unfrozen'da yok: tools/eski.py" in o19)
        rc, o = sahte("HEAD", [])
        t("R20 ayrilmis HEAD (detached) -> exit 2", rc == 2 and npass(o))
        d = kur(commit=True)
        o21 = []; rc21 = kapi(d, o21.append)
        t("R21 KARAR kipinde staged bos (commit sonrasi indeks) -> exit 0, staged=0", rc21 == 0 and any("staged=0" in l for l in o21))
        rc, o = sahte("gelisiguzel-dal", ["docs/x.md"])
        t("R22 DOKUMAN kipi: docs/x.md (superagent/external_refs/kok disi) -> exit 1", rc == 1 and npass(o))
        hk = open(os.path.join(ROOT, "scripts", "hook_kur.ps1"), encoding="utf-8").read()
        t("R25 hook fail-closed: kapi dosyasi yoksa [DUR] mesaji + exit 1, python cagrisindan ONCE (fail-open YOK)", "[ ! -f tools/yerel_kapi.py ]" in hk and "[DUR] bu dalda D-172 yerel kapisi yok" in hk and "exit 1" in hk and hk.index("[ ! -f") < hk.index("python tools/yerel_kapi.py"))
        rc, o = sahte("gelisiguzel-dal", ["NOTES.md"]); rc2, o2 = sahte("gelisiguzel-dal", ["agentos2026-11_gunluk.md"])
        t("R23 DOKUMAN kok kurali ci_gate ile hizali: NOTES.md -> exit 1, agentos gunlugu -> exit 0", rc == 1 and rc2 == 0 and pas(o2))
        d = kur()  # indeks: SIKI allowlist
        with open(os.path.join(d, *BRIEFS.split("/"), "D-900_allowlist.json"), "wb") as f: f.write(json.dumps({"decision": "D-900", "unfrozen": ["tools/a.py", "AGENTS.md", "tools/x.py"]}).encode())  # calisma agaci: GEVSEK (stage edilmez)
        os.makedirs(os.path.join(d, "tools"), exist_ok=True); open(os.path.join(d, "tools", "x.py"), "w").close()
        fxgit(d, "add", "--", "tools/x.py")
        o24 = []; rc24 = kapi(d, o24.append)
        t("R24 calisma agacindaki GEVSEK allowlist (stage edilmemis) yetki olamaz: indeksteki siki surum uygulanir -> exit 1", rc24 == 1 and "[IHLAL] unfrozen'da yok: tools/x.py" in o24)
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
