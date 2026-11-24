#!/usr/bin/env python3
"""D-170 teslim plani (stdlib-only, SALT OKUR, ag YOK). Bir kararin teslim edilecek yollarini hesaplar ve dogrular.

Depoyu DEGISTIRMEZ: indekse ekleme, kayit ve gonderme cagrisi YOK; git'ten yalniz `status` okunur. Yurutme (insan onayiyla)
scripts/teslim.ps1'dedir. Kural (brief TASARIM 1), sirayla:
  1) superagent/03_briefs/D-NNN_allowlist.json: yok / bozuk JSON / decision != D-NNN / unfrozen metin listesi degil -> exit 2
  2) git --no-optional-locks status --porcelain -z --untracked-files=all (indeks dahil hicbir sey yazilmaz); kokte .git yoksa
     ya da cikti okunamiyorsa exit 2
  3) degisen her yol: office_events.jsonl ATLANIR (plana girmez, ihlal sayilmaz); `unfrozen`da harf duyarli TAM eslesme -> plan;
     aksi IHLAL. Yeniden adlandirmada iki yol da olculur. Cakisma (unmerged), indekse eklenip calisma agacinda silinmis yol (AD:
     eklenirse indeks kaydi SILINIR, teslim edilecek icerik kalmaz) ve tek satira guvenle yazilamayan yol
     (ASCII disi, kontrol karakteri, cift tirnak, ters bolu, bas/son bosluk) IHLAL sayilir.
  4) ihlal varsa plan URETILMEZ, exit 1; plan bossa exit 1; aksi her satir TAM bir yol + son satir `TESLIM_PLAN PASS plan=<n>`, exit 0.
     Exit 0'da cikti = n yol satiri + ozet satiri; baska satir YOK (ayristirma: son satir haric her satir bir yol).

  teslim_plan.py D-NNN   |   teslim_plan.py --self-test   (repo ICINDE gecici dizin, sonunda silinir; depo kurmak icin yalniz `git init`)
Cikti ASCII; son satir TESLIM_PLAN PASS plan=<n> | TESLIM_PLAN FAIL. Exit 0=PASS, 1=FAIL, 2=girdi/ortam hatasi (PASS DEGIL).
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRIEFS, JOURNAL = "superagent/03_briefs", "office_events.jsonl"
DID_RE = re.compile(r"^D-[0-9]{3}\Z")
OK = r"\x21\x23-\x5b\x5d-\x7e"  # yazdirilabilir ASCII; cift tirnak (x22) ve ters bolu (x5c) haric
SAFE_RE = re.compile(r"^[%s]([\x20%s]*[%s])?\Z" % (OK, OK, OK))  # bas/son bosluk yok
UNMERGED = ("DD", "AU", "UD", "UA", "DU", "AA", "UU")
USAGE = "kullanim: teslim_plan.py D-NNN | --self-test"


def say(s):
    print(str(s).encode("ascii", "backslashreplace").decode("ascii"), flush=True)  # ASCII-safe (PS 5.1 konsolu)


def git_status(root):
    """Bu modulun kural yolundaki TEK git cagrisi; alt komut sabit (status), depo degismez."""
    try:
        p = subprocess.run(["git", "--no-optional-locks", "-C", root, "status", "--porcelain", "-z", "--untracked-files=all"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return 127, b""
    return p.returncode, p.stdout


def parse_status(raw):
    """porcelain v1 -z -> [(XY, yol)]. R/C kaydinin ikinci alani (eski yol) ayni XY ile ayri kayit olur. Bozuk cikti -> None."""
    if raw == b"": return []
    parts, out, i = raw.split(b"\0"), [], 0
    if parts.pop() != b"": return None  # son kayit NUL ile bitmeli
    while i < len(parts):
        e = parts[i]; i += 1
        if len(e) < 4 or e[2:3] != b" ": return None
        xy = e[:2].decode("ascii", "replace")
        out.append((xy, e[3:].decode("utf-8", "surrogateescape")))
        if "R" in xy or "C" in xy:
            if i >= len(parts) or parts[i] == b"": return None
            out.append((xy, parts[i].decode("utf-8", "surrogateescape"))); i += 1
    return out


def plan(did, root=ROOT, emit=say, status=git_status):
    def end(code, msg):
        emit(msg); emit("TESLIM_PLAN FAIL"); return code
    if not isinstance(did, str) or not DID_RE.match(did): return end(2, "[GIRDI] " + USAGE)
    rel = "%s/%s_allowlist.json" % (BRIEFS, did)
    try:
        with open(os.path.join(root, *rel.split("/")), "rb") as f: al = json.loads(f.read().decode("utf-8-sig"))
    except (OSError, ValueError):
        return end(2, "[GIRDI] allowlist yok ya da bozuk JSON: " + rel)
    if not isinstance(al, dict) or al.get("decision") != did: return end(2, "[GIRDI] allowlist decision alani %s degil: %s" % (did, rel))
    unf = al.get("unfrozen")
    if not isinstance(unf, list) or not all(isinstance(u, str) for u in unf): return end(2, "[GIRDI] allowlist unfrozen alani metin listesi degil: " + rel)
    if not os.path.exists(os.path.join(root, ".git")): return end(2, "[GIRDI] repo koku degil (.git yok): " + root)
    rc, raw = status(root)
    rows = parse_status(raw) if rc == 0 else None
    if rows is None: return end(2, "[GIRDI] git status okunamadi (exit=%d)" % rc)
    todo, bad = [], []
    for xy, path in rows:
        if path == JOURNAL: continue  # TRAP-D170-C: journal ne eklenir ne reddedilir
        if xy in UNMERGED: bad.append("cakisma (%s): %s" % (xy, path))
        elif xy == "AD": bad.append("indekse eklenmis ama calisma agacinda silinmis (AD; eklenirse indeks kaydi kaybolur): " + path)
        elif path not in unf: bad.append("unfrozen'da yok: " + path)
        elif not SAFE_RE.match(path): bad.append("tek satira guvenle yazilamayan yol: " + path)
        elif path not in todo: todo.append(path)
    for b in bad: emit("[IHLAL] " + b)
    if bad: return end(1, "[FAIL] %d ihlal; plan URETILMEDI" % len(bad))
    if not todo: return end(1, "[FAIL] teslim edilecek degisiklik yok")
    for p in todo: emit(p)
    emit("TESLIM_PLAN PASS plan=%d" % len(todo))
    return 0


def self_test():
    import shutil, tempfile
    tmp, res, k = tempfile.mkdtemp(prefix="_teslim_tmp_", dir=ROOT), [], [0]
    AL = {"decision": "D-900", "unfrozen": ["tools/a.py", "docs/b c.md", JOURNAL]}

    def fx(files=(), al=AL, did="D-900", init=True, raw=None, ps=False):
        """Gecici depo kurar (yalniz `git init`), plan() kosar -> (exit, satirlar, dizin)."""
        k[0] += 1; d = os.path.join(tmp, "r%d" % k[0])
        os.makedirs(os.path.join(d, *BRIEFS.split("/")))
        if init:
            subprocess.run(["git", "init", "-q", d], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            with open(os.path.join(d, ".git", "info", "exclude"), "w") as f: f.write("superagent/\n" + ("scripts/\ntools/teslim_plan.py\n" if ps else ""))
            if ps:  # W testleri icin dal adi: dogmamis dalin HEAD'i dosyaya yazilir (git komutu kosulmaz)
                with open(os.path.join(d, ".git", "HEAD"), "w", newline="\n") as f: f.write("ref: refs/heads/%s\n" % ps)
        if al is not None:
            with open(os.path.join(d, *BRIEFS.split("/"), "D-900_allowlist.json"), "wb") as f:
                f.write(al if isinstance(al, bytes) else json.dumps(al).encode())
        for rel in list(files) + (["scripts/teslim.ps1", "tools/teslim_plan.py"] if ps else []):
            p = os.path.join(d, *rel.split("/")); os.makedirs(os.path.dirname(p), exist_ok=True)
            if rel in files: open(p, "w").close()
            else: shutil.copyfile(os.path.join(ROOT, *rel.split("/")), p)
        out = []
        rc = plan(did, d, out.append, (lambda r: raw) if raw is not None else git_status)
        return rc, out, d

    def t(name, ok):
        res.append(bool(ok)); say(("[OK]   " if ok else "[FAIL] ") + name)
        if not ok: sys.stderr.write("[FAIL] " + name + "\n")
    npass = lambda o: not any(l.startswith("TESLIM_PLAN PASS") for l in o) and o[-1] == "TESLIM_PLAN FAIL" and all(l.startswith("[") for l in o[:-1])
    try:
        rc, o, _ = fx(al=None);                      t("R1 allowlist dosyasi yok -> exit 2, PASS yazmaz", rc == 2 and npass(o))
        rc, o, _ = fx(["tools/a.py"], al=b"{bozuk"); t("R2 allowlist bozuk JSON -> exit 2", rc == 2 and npass(o))
        rc, o, _ = fx(["tools/a.py"], al={"decision": "D-901", "unfrozen": ["tools/a.py"]})
        t("R3 allowlist decision istenen karar ile uyusmuyor -> exit 2", rc == 2 and npass(o))
        rc, o, _ = fx(["tools/a.py"]);               t("R4 degisen yol unfrozen icinde -> plana girer", rc == 0 and o == ["tools/a.py", "TESLIM_PLAN PASS plan=1"])
        rc, o, _ = fx(["tools/a.py", "tools/x.py"])
        t("R5 unfrozen disi yol -> exit 1, yol adiyla yazilir, plan uretilmez", rc == 1 and "[IHLAL] unfrozen'da yok: tools/x.py" in o and npass(o))
        rc, o, _ = fx([JOURNAL])
        t("R6 yalniz journal degismis -> plan bos, exit 1, ihlal sayilmaz", rc == 1 and npass(o) and not any("[IHLAL]" in l for l in o) and "[FAIL] teslim edilecek degisiklik yok" in o)
        rc, o, _ = fx([JOURNAL, "tools/a.py"])
        t("R7 journal + gecerli yol -> plan yalniz unfrozen yolu (journal unfrozen'da yazili olsa da girmez)", rc == 0 and o == ["tools/a.py", "TESLIM_PLAN PASS plan=1"])
        rc, o, _ = fx();                             t("R8 degisiklik yok -> exit 1, 'teslim edilecek degisiklik yok'", rc == 1 and o == ["[FAIL] teslim edilecek degisiklik yok", "TESLIM_PLAN FAIL"])
        rc, o, _ = fx(["tools/teslim_plan.py"], al={"decision": "D-900", "unfrozen": ["tools/Teslim_plan.py"]})
        t("R9 harf farki (unfrozen tools/Teslim_plan.py, degisen tools/teslim_plan.py) -> ihlal, exit 1", rc == 1 and "[IHLAL] unfrozen'da yok: tools/teslim_plan.py" in o and npass(o))
        rc, o, _ = fx(raw=(0, b" M tools/a.py\0?? tools/a.py\0"))
        t("R10 ayni yol statusta iki kez -> plana tek kez girer", rc == 0 and o == ["tools/a.py", "TESLIM_PLAN PASS plan=1"])
        rc, o, _ = fx(["tools/a.py", "docs/b c.md"])
        t("R11 her plan satiri tam bir yol (bosluklu yol dahil), ozet sayisi esit", rc == 0 and sorted(o[:-1]) == ["docs/b c.md", "tools/a.py"] and o[-1] == "TESLIM_PLAN PASS plan=2")
        with open(os.path.abspath(__file__), encoding="utf-8") as f: src = f.read()
        yasak = ["git " + w for w in ("ad" + "d", "com" + "mit", "pu" + "sh")]
        alt = set(re.findall(r'\[' + r'"git", (?:"--no-optional-locks", )?(?:"-C", \w+, )?"([^"]*)"', src))
        t("R12 kaynakta ekleme/kayit/gonderme komutu gecmez; git alt komutlari yalniz status ve (self-test) init", not any(y in src for y in yasak) and alt == {"status", "init"} and src.count("subprocess.run(") == 4)  # status, init, powershell (W) + bu satirdaki dizge
        rc, o, _ = fx(["tools/a.py"], al={"decision": "D-900", "unfrozen": "tools/a.py"}); t("R13 unfrozen liste degil -> exit 2", rc == 2 and npass(o))
        rc, o, _ = fx(raw=(0, b"R  tools/a.py\0tools/eski.py\0"))
        t("R14 yeniden adlandirma: eski yol unfrozen'da yok -> ihlal, exit 1", rc == 1 and "[IHLAL] unfrozen'da yok: tools/eski.py" in o and npass(o))
        rc, o, _ = fx(raw=(0, b"UU tools/a.py\0")); t("R15 cakisma (UU) -> ihlal, exit 1", rc == 1 and npass(o))
        rc, o, _ = fx(raw=(0, b"AD tools/a.py\0")); rc2, o2, _ = fx(raw=(0, b" D tools/a.py\0"))
        t("R20 indekse eklenip calisma agacinda silinmis yol (AD) -> ihlal, exit 1; izlenen dosyanin silinmesi ( D) plana girer", rc == 1 and npass(o) and any("(AD;" in l for l in o) and rc2 == 0 and o2[0] == "tools/a.py")
        r16 = [fx(raw=(0, b"?? " + u.encode() + b"\0"), al={"decision": "D-900", "unfrozen": [u]}) for u in ('tools/q".py', "tools/\u015f.py", "tools/a\\b.py", "tools/a.py ", "tools/a\nb.py")]
        t("R16 tek satira guvenle yazilamayan yol (cift tirnak, ASCII disi, ters bolu, son bosluk, satir sonu) -> ihlal, exit 1", all(rc == 1 and npass(o) for rc, o, _ in r16))
        rc, o, _ = fx(raw=(128, b"")); rc2, o2, _ = fx(raw=(0, b"?? tools/a.py")); rc3, o3, _ = fx(raw=(0, b"??tools/a.py\0"))
        t("R17 git status hata / bozuk cikti -> exit 2", (rc, rc2, rc3) == (2, 2, 2) and npass(o) and npass(o2) and npass(o3))
        rc, o, _ = fx(["tools/a.py"], init=False); t("R18 kokte .git yok -> exit 2 (ust depoya TIRMANMAZ)", rc == 2 and npass(o))
        rcs = [plan(x, tmp, lambda s: None) for x in ("D-17", "d-170", "D-1700", "../D-170", "D-170\n", None)]
        t("R19 gecersiz karar kimligi -> exit 2", rcs == [2] * 6)
        with open(os.path.join(ROOT, "scripts", "teslim.ps1"), encoding="utf-8") as f: kod = [l.strip() for l in f if not l.lstrip().startswith("#")]
        t("R21 scripts/teslim.ps1 gondermez, PR acmaz: yorum disi satirlarda gonderme / gh komutu KOSULMAZ (komut yalniz ekrana yazilir)",
          not any(re.search(r"(^|[;{(&|]\s*)(git\s+(\S+\s+)*pu" + r"sh\b|gh(\.exe)?\s)", l) for l in kod) and any(l.startswith("Write-Host ('git pu" + "sh origin ' + $dal)") for l in kod))
        if os.name == "nt":  # W1-W8: scripts/teslim.ps1 onaydan ONCE durur ve depoyu degistirmez (gecici depoda kopya; onay otomatik VERILEMEZ)
            def ps(d, args, inp=subprocess.DEVNULL):
                p = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(d, "scripts", "teslim.ps1")] + args,
                                   **({"stdin": inp} if inp is subprocess.DEVNULL else {"input": inp}), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
                return p.returncode, p.stdout.decode("ascii", "replace")
            _, _, d = fx(["tools/a.py"], ps="d-900-t"); _, _, d2 = fx(["tools/a.py", "tools/x.py"], ps="d-900-t"); _, _, d3 = fx(["tools/a.py"], ps="d-901-t"); _, _, d4 = fx(["tools/a.py"], ps="d-900-t;calc")
            ds = (d, d2, d3, d4); s0 = [git_status(x) for x in ds]
            w = [ps(d, []), ps(d, ["D-900", "mesaj", "-Force"]), ps(d2, ["D-900"]), ps(d, ["D-900"]), ps(d, ["D-900"], b"EVET\r\n"), ps(d3, ["D-900"]), ps(d4, ["D-900"])]
            for i, (ad, kod, iz) in enumerate([("W1 argumansiz -> exit 2", 2, "[DUR]"), ("W2 fazla parametre (-Force) -> exit 2", 2, "[DUR]"), ("W3 plan ihlali -> exit 1", 1, "[IHLAL] unfrozen'da yok: tools/x.py"),
                                               ("W4 girdi yonlendirilmis -> onay yok, exit 1", 1, "onay verilmedi"), ("W5 borudan EVET -> onay sayilmaz, exit 1", 1, "onay verilmedi"),
                                               ("W7 dal bu kararin dali degil (d-901-t, karar D-900) -> onaydan once exit 1", 1, "bu kararin dali degil"),
                                               ("W8 dal adinda komut ayiran karakter (d-900-t;calc) -> onaydan once exit 1, gonderme komutu YAZILMAZ", 1, "bu kararin dali degil")]):
                t(ad, w[i][0] == kod and iz in w[i][1] and "git pu" + "sh origin" not in w[i][1])
                if not res[-1]: sys.stderr.write("  exit=%d cikti=%r\n" % w[i])
            t("W6 tum kosulardan sonra dort gecici depo da degismedi (git status ayni, indeks dosyasi yok)", s0 == [git_status(x) for x in ds] and not any(os.path.exists(os.path.join(x, ".git", "index")) for x in ds))
        else: say("[BILGI] W1-W8 (scripts/teslim.ps1 onay oncesi durur) yalniz Windows'ta kosar; bu kosuda OLCULMEDI")
    except Exception as e:
        t("self-test istisnasiz bitti (%s: %s)" % (type(e).__name__, e), False)
    finally:
        for dp, _, fs in os.walk(tmp):
            for f in fs: os.chmod(os.path.join(dp, f), 0o666)
        shutil.rmtree(tmp, ignore_errors=True)
    t("gecici dizin silindi", not os.path.exists(tmp))
    say("TESLIM_PLAN SELFTEST %s (%d/%d)" % ("PASS" if all(res) else "FAIL", sum(res), len(res)))
    return 0 if all(res) else 1


def main(argv):
    if argv == ["--self-test"]: return self_test()
    if len(argv) != 1: say("[GIRDI] " + USAGE); say("TESLIM_PLAN FAIL"); return 2
    return plan(argv[0])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
