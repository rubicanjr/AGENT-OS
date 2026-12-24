#!/usr/bin/env python3
# redaction.py - D-261 ortak maskeleme kaliplari. Yalniz stdlib; ag, dosya, LLM yok.
# Yalniz BICIMI BELLI degerler. Kisi adi YOK: [CAPABILITY_GAP: kisi_adi_maskeleme]
import json, random, re, sys, time

_PEM = re.compile(r"-----BEGIN (?:[A-Z0-9]{1,12} ){0,3}PRIVATE KEY(?: BLOCK)?-----.*?"
                  r"(?:-----END (?:[A-Z0-9]{1,12} ){0,3}PRIVATE KEY(?: BLOCK)?-----|\Z)"  # yarim anahtar sona kadar kapanir
                  r"|-----BEGIN CERTIFICATE-----[A-Za-z0-9+/=\s\\]{0,20000}-----END CERTIFICATE-----", re.S)
_WEBHOOK = re.compile(
    r"(?i)https?://(?:hooks\.slack\.com/(?:services|workflows|triggers)/|(?:[a-z]{1,10}\.)?discord(?:app)?\.com/api/(?:v\d{1,2}/)?webhooks/"
    r"|[a-z0-9-]{1,63}\.webhook\.office\.com/|hooks\.zapier\.com/hooks/|api\.telegram\.org/(?:file/)?bot)[^\s\"'<>)]+")
_URL = re.compile(r"(?i)\b([a-z][a-z0-9+.-]{1,30}://)[^\s/?#@:\"'<>]*:[^\s/?#\"'<>]+@")
# D-261 inceleme O-4: eski dort anahtar bicimi onunde harf olsa da yakalanir (mysk-..., xBearer ...).
# Tek istisna: bilinen sozcuk + kucuk harf/rakam ya da tek sozcuk ("disk-usage12345", "task-1a2b3c4d5e", "Task-Specific").
_SOZCUK = "".join(r"(?<!(?<![A-Za-z0-9])%s)" % k for k in ("[Dd]e", "[Dd]i", "[Dd]u", "[Mm]a", "[Rr]i", "[Tt]a", "[Kk]io", "[Ss]ubta", "[Aa]steri"))
_TOKEN = re.compile(
    r"(?:" + _SOZCUK + r"|(?!sk-(?:[a-z0-9]{8,}|[A-Z][a-z]{7,})(?![A-Za-z0-9])))sk-(?:(?:proj|ant|svcacct|admin)-[A-Za-z0-9_-]{8,}|[A-Za-z0-9]{8,}[A-Za-z0-9_-]*)|ghp_[A-Za-z0-9]{8,}|Bearer\s+[A-Za-z0-9._-]{8,}|AKIA[0-9A-Z]{12,}"
    r"|(?<![A-Za-z0-9])(?:github_pat_[A-Za-z0-9_]{10,}|gh[ousr]_[A-Za-z0-9]{8,}|xox[abeprs]-[A-Za-z0-9-]{8,})")
# Baglanti cumlesi: ad=deger dizisi, sunucu alani ve parola birlikte
_ODBC = re.compile(r"(?i)(\b(?:server|data source|host|driver)\s?=[^;\r\n]{1,100};(?:[^;\r\n]{0,100};){0,6}?\s?(?:password|pwd)\s?=\s?)(?![\[$<{%])[^;\s\"']{4,}")
_KEY = (r"(?<![A-Za-z0-9_-])((?:\\?[\"'])?(?:[A-Za-z0-9]{1,20}[_-]){0,4}"
        r"(?:pass[_-]?word|passwd|pwd|secret|token|api[_-]?key|apikey|secret[_-]?key|access[_-]?key|private[_-]?key|webhook[_-]?url|connection[_-]?string)(?:\\?[\"'])?")
# deger yerine referans, tip, cagri veya yol: maskelenmez
_REF = r"(?!\[|\$|<|\{|%|(?:None|null|true|false|str|bytes|int)\b|[\w.]{1,80}[(\[]|os\.environ|self\.|[~/]|[A-Za-z]:\\)"
_QUOTED = re.compile(r"(?i)" + _KEY + r"\s{0,4}[:=]\s{0,4})(\\?[\"'])" + _REF + r"((?:(?!\2)(?:\\.|[^\\\r\n])){4,2000})\2")
_ASSIGN = re.compile(r"(?i)" + _KEY + r"=)" + _REF + r"(?!\d{1,7}(?![\w.-]))[^\s;&\"'`|]{4,}")
# "password: gerekli" ve "token = parca + x" duz metin/kod: burada deger rakam icermelidir
_COLON = re.compile(r"(?i)" + _KEY + r"\s{0,4}[:=]\s{0,4})" + _REF + r"(?!\d{1,7}(?![\w.-]))(?=[^\s;&\"'`|]*\d)[^\s;&\"'`|]{6,}")
# D-261 inceleme O-1: eski kalibin tamami. Iki istisna: git@host:yol / ssh://git@host/ ve paket surumu (three@0.169.0, cache@v5.0)
_EMAIL = re.compile(r"(?<![\w.+-])(?!git@[\w.-]+(?::[\w~./-]|/))(?![\w.+-]+@v?\d+\.\d+(?:\.\d+)?(?![\w-]|\.[\w.]))"
                    r"[\w.+-]+@[\w-]+\.[\w.]{2,}(?:[+-][\w.+-]*@[\w-]+\.[\w.]{2,})*")  # bitisik adresler tek eslesme: dogrusal sure
# Ayracsiz rakam dizisi CI kosu kimligi olabilir: yalniz + ile ya da TR alan koduyla (05xx, 02xx, 5xx, 90...) baslarsa telefon sayilir
_PHONE = re.compile(r"(?<!\w)(?<!\d[.-])(?:(?:\+?\d{1,3}[ -]?)?(?:\(\d{3}\)[ -]?|\d{3}[ -])\d{3}[ -]?\d{2}[ -]?\d{2}"
                    r"|\+\d{10,14}|(?<![./#-])(?:(?:90|0)[2-5]\d{9}|5\d{9}))(?![\w-])")


def mask_strict(text, mark="[ENV:REDACTED]"):
    """Dar: yalniz kendi bicimi belli deger (anahtar, ozel anahtar/sertifika, webhook, baglanti cumlesi). ad=deger YOK."""
    s = str(text if text is not None else "")
    for rx in (_PEM, _WEBHOOK):
        s = rx.sub(lambda m: mark, s)
    s = _URL.sub(lambda m: m.group(1) + mark + "@", s)
    return _TOKEN.sub(lambda m: mark, _ODBC.sub(lambda m: m.group(1) + mark, s))


def has_secret(text):
    """Reddetme karari: dar kume. ad=deger benzerligi (?token=..., token: 123) tek basina ret nedeni degildir."""
    return mask_strict(text) != str(text if text is not None else "")


def mask_secrets(text, mark="[ENV:REDACTED]"):
    """Genis: dar kume + adi parola/anahtar/token olan alanlar. Yazma yollari ve kullanici mesaji icin."""
    s = _QUOTED.sub(lambda m: m.group(1) + m.group(2) + mark + m.group(2), mask_strict(text, mark))
    return _COLON.sub(lambda m: m.group(1) + mark, _ASSIGN.sub(lambda m: m.group(1) + mark, s))


def mask_email(text, mark="[PII_REDACTED]"):
    return _EMAIL.sub(lambda m: mark, str(text if text is not None else ""))


def has_email(text):
    return bool(_EMAIL.search(str(text if text is not None else "")))


def mask_phone(text, mark="[PII_REDACTED]"):
    return _PHONE.sub(lambda m: mark, str(text if text is not None else ""))


_KEYNAME = re.compile(r"(?i)" + _KEY + r")\Z")
_REFVAL = re.compile(r"(?i)" + _REF + r"[\s\S]")


def mask_value(v, key="", keep=()):
    """D-265: diske yazilacak deger. Yalniz metin maskelenir; sayi, bool, None ve yapi aynen. Metin JSON ise icine girilir.
    keep: yalniz EN DIS sozlukte dokunulmayan alanlar (geri okunan yol listesi gibi). Girdi degismez."""
    if v is None or isinstance(v, (bool, int, float)): return v
    if isinstance(v, dict): return {k if isinstance(k, (int, float, bool, type(None))) else mask_email(mask_strict(k)): x if k in keep else mask_value(x, str(k)) for k, x in v.items()}
    if isinstance(v, (list, tuple)): return [mask_value(x, key) for x in v]
    s = str(v)
    if _KEYNAME.match(key) and len(s) >= 4 and _REFVAL.match(s): return "[ENV:REDACTED]"
    if s.lstrip()[:1] in ("{", "["):
        try:
            d = json.loads(s)
            m = mask_value(d, key, keep)
            return s if m == d else json.dumps(m, ensure_ascii=False)
        except (ValueError, RecursionError): pass  # JSON degil ya da cok derin: duz metin gibi maskelenir
    return mask_phone(mask_email(mask_secrets(s)))


# D-261 oncesi alti modulun kaliplari (7bfe484), SABIT: yeni kalip bunlardan dar olamaz.
ESKI_CRED = re.compile(r"(sk-[A-Za-z0-9]{8,}|ghp_[A-Za-z0-9]{8,}|Bearer\s+[A-Za-z0-9._-]{8,}|AKIA[0-9A-Z]{12,})")
ESKI_CRED2 = re.compile(r"(?i)\b(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*\S+")
ESKI_EML = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]{2,}")
ESKI_PHONE = re.compile(r"(?<!\d)(?:\+?\d{1,3}[ -]?)?\(?\d{3}\)?[ -]?\d{3}[ -]?\d{2,4}(?!\d)")


def eski_acik(eski, yeni, metin):
    """Eski kalibin yakaladigi, yeni ciktida acik kalan degerler (onundeki 7 karakterle)."""
    out = yeni(metin)
    return [x.string[max(0, x.start() - 7):x.end()] for x in eski.finditer(out)] + [
        x.group(0) for x in eski.finditer(metin) if x.group(0) in out and not eski.search(out)]


def beyanli(t):
    """Bilerek birakilan uc bicim; baska her fark testi dusurur."""
    return bool(re.search(r"(?<![A-Za-z0-9])(?:[Dd][eiu]|[MmTt]a|[Rr]i|[Kk]io|[Ss]ubta|[Aa]steri)sk-(?:[a-z0-9]{8,}|[A-Z][a-z]{7,})\Z", t) or re.search(r"(?<![\w.+-])git@[\w.-]+\Z", t)
                or re.search(r"@v?\d+\.\d+(?:\.\d+)?\.?\Z", t))


def _eski_karsilastirma():
    rnd, ok = random.Random(261), []
    har, sec = "abcXYZ019", lambda *x: rnd.choice(x)
    kel = lambda a, b, al=har: "".join(rnd.choice(al) for _ in range(rnd.randint(a, b)))
    on, son = ("", " ", "my", "x", "9", "_", "-", ".", "/", "=", ":", "(", '"', "di", "ta", "ş", "\n"), ("", " ", ".", ",", ";", "/", ":", ":x", '"', ")", "-", "_", "\n", "ş")
    cred = lambda: sec("sk-", "ghp_", "Bearer ", "Bearer\t ", "AKIA") + kel(6, 20, sec(har, "ABC019", "abc019")) + sec("", "-", ".a", "_b") + kel(0, 6)
    ep = lambda: kel(1, 70 if rnd.random() < .1 else 8, har + "._+-ş") + "@" + ".".join(kel(1, 6, har + "_-") for _ in range(rnd.randint(1, 9))) + sec("", ".com", ".c0m", ".1", ".co_m", "..x")
    for ad, eski, yeni, uret in (("anahtar", ESKI_CRED, mask_strict, cred), ("e-posta", ESKI_EML, mask_email, ep)):
        say, fark = 0, []
        for _ in range(20000):
            t = sec(*on) + uret() + sec(*son) + (uret() if rnd.random() < .3 else "")
            say += bool(eski.search(t))
            fark += [x for x in eski_acik(eski, yeni, t) if not beyanli(x)]
        ok.append(("E1 eski yakaliyorsa yeni de: %s (%d metin)%s" % (ad, say, " " + repr(fark[:3]) if fark else ""), say > 9000 and not fark))
    tel, say = [], 0
    for _ in range(5000):
        t = sec("", "+90 ", "0", "90 ", "+1-") + sec("532", "(212)", "212") + sec(" ", "-") + kel(3, 3, "0123456789") + sec("", " ", "-") + kel(4, 4, "0123456789")
        t = sec("tel=", "tel:", " ", "(", "") + t; say += bool(ESKI_PHONE.search(t)); tel += [t] if eski_acik(ESKI_PHONE, mask_phone, t) else []
    ok.append(("E2 ayracli telefon: eski yakaliyorsa yeni de (%d metin)%s" % (say, " " + repr(tel[:3]) if tel else ""), say > 4000 and not tel))
    tek = ("user@a.b.c.d.e.f.com", "a@b.c0m", "mysk-ABCD1234EFGH", "xBearer ABCDEFGH12", "disk-ABCD1234EFGH", "u@10.0.0.1", "git@firma.com", "git@firma.com: selam", "a" * 90 + "@b.co")
    if __package__: from tools import agent_runner as ar, compaction_policy as cp, fleet, memory, memory_recall as mr, privacy_log as pl
    else: import agent_runner as ar, compaction_policy as cp, fleet, memory, memory_recall as mr, privacy_log as pl
    yazan = (("memory", memory.redact, (ESKI_CRED, ESKI_EML)), ("memory_recall", mr.redact, (ESKI_CRED,)), ("privacy_log", pl.redact, (ESKI_CRED, ESKI_EML)),
             ("fleet", fleet.scrub, (ESKI_CRED,)), ("agent_runner", ar.scrub, (ESKI_CRED,)))
    fark = []
    for _ in range(6000):
        deger, ay = kel(1, 9), sec("=", ":", " = ", ": ", "\t:")
        t = sec(*on) + cred() + sec(*son) + ep() + sec(" ", ";", "\n") + sec("password", "Token", "api-key", "SECRET") + ay + "'" + deger + "~"
        fark += [(ad, x) for ad, f, ks in yazan for k in ks for x in eski_acik(k, f, t) if not beyanli(x)]
        fark += [("memory_recall alan", t) for x in ESKI_CRED2.finditer(t) if "'" + deger + "~" in mr.redact(t)]
        c, e = [m.string[max(0, m.start() - 7):m.end()] for m in ESKI_CRED.finditer(t)], [m.string[max(0, m.start() - 7):m.end()] for m in ESKI_EML.finditer(t)]
        g = ar.guardrail_check(t, {"privacy_contract": {"pii_redaction": True}})
        if any(not beyanli(x) for x in c) and not (cp.has_secret(t) and "credential_leak" in g): fark.append(("ret karari", t))
        if any(not beyanli(x) for x in e) and "pii_unredacted" not in g: fark.append(("ret e-posta", t))
    ok.append(("E4 alti modul: eski yakaliyorsa yeni de" + (" %d %r" % (len(fark), fark[:3]) if fark else ""), not fark))
    ok.append(("E3 inceleme ornekleri kapali", all(mask_email(mask_strict(t)) != t for t in tek)))
    return ok


def self_test():
    # Uydurma degerler parcali yazilir; dosyada butun bir anahtar bicimi durmaz.
    d, pk, cert = "Uydurma" + "D3ger00", "PRIVATE" + " KEY", "CERTI" + "FICATE"
    acik = (
        ("S1 URL parolasi", "postgres://ornek:%s@localhost:5432/x" % d), ("S2 parolada @ ve :", "amqp://u:%s@a:b@h/x" % d),
        ("S3 ODBC", "Server=db;Uid=u;Pwd=%s;" % d), ("S4 PEM", "-----BEGIN %s-----\n%s\nQQ==\n-----END %s-----" % (pk, d, pk)),
        ("S5 yarim PEM", "-----BEGIN RSA %s-----\n%s" % (pk, d)),
        ("S6 JSON icinde PEM", "-----BEGIN %s-----\\n%s\\n-----END %s-----" % (pk, d, pk)),
        ("S7 sertifika", "-----BEGIN %s-----\n%s\n-----END %s-----" % (cert, d, cert)),
        ("S8 Slack", "https://hooks.slack" + ".com/services/T0/B0/" + d), ("S9 Discord", "https://ptb.discord" + ".com/api/webhooks/12/" + d),
        ("S10 Teams", "https://x.webhook.office" + ".com/webhookb2/" + d), ("S11 Telegram", "https://api.telegram" + ".org/bot12:%s/getMe" % d),
        ("S12 onekli atama", "DEVIN_API_KEY=" + d), ("S12b rakamsiz atama", "SLACK_TOKEN=Uydurmadeger"), ("S13 JSON", '{"client_secret": "%s"}' % d), ("S14 YAML", "password: " + d),
        ("S15 sorgu", "https://h.example/x?token=%s&a=1" % d), ("S16 sk-proj", "sk-" + "proj-" + d), ("S17 github_pat", "github" + "_pat_" + d),
        ("S18 eski bicimler", "Bearer " + d), ("S19 bosluklu parola", '"password": "iki %s kelime"' % d),
        ("S20 kacisli JSON", '{\\"secret\\": \\"%s\\"}' % d), ("S21 tirnak iceren", '{"secret": "a\\"b\'%s"}' % d),
        ("S24 pass_word", "DB_PASS_WORD=" + d))
    ok = [(n, d not in mask_secrets(t) and "Uydurmadeger" not in mask_secrets(t) ) for n, t in acik]
    dar = {n for n, t in acik if has_secret(t)}
    ok.append(("K1 ret karari: yalniz dar kume", dar == {n for n, _ in acik} - {"S12 onekli atama", "S12b rakamsiz atama", "S13 JSON", "S14 YAML", "S15 sorgu",
                                                                       "S19 bosluklu parola", "S20 kacisli JSON", "S21 tirnak iceren", "S24 pass_word"}))
    serbest = ("https://h.example/x?token=abc12345", "token: 123456789012", '{"token": "string"}', '{"token": 123456789012}', "password=" + d)
    ok.append(("K2 ad=deger tek basina ret nedeni degil, dar maske dokunmaz", not any(has_secret(t) or mask_strict(t) != t for t in serbest)))
    ok.append(("S22 ikinci gecis degistirmez", all(mask_secrets(mask_secrets(t)) == mask_secrets(t) for _, t in acik)))
    j = '{"secret": "a\\"b%s", "n": "postgres://u:%s@h/x", "k": 1}' % (d, d)
    ok.append(("S23 maskeli JSON gecerli kalir", json.loads(mask_secrets(j))["k"] == 1 and d not in mask_secrets(j)))
    sha = "7bfe484180dc70e21fae02f2e8855f0eb4243d63"
    normal = (sha, "sha256 " + "9e90d16c" * 8, "C:\\Users\\ornek\\Projects\\A\\tools\\memory.py", "/home/u/x.py:318", "tools/a.py:12",
              "GEN-20261224-0001", "D205-ABC123", "D-261", "devin-d8d88778f24b447ba108a006b9c01c93", "https://github.com/o/r/pull/113",
              "https://github.com/o/r/commit/" + sha, "http://127.0.0.1:8767/chat?x=1#y", "https://docs.example.com/en/webhooks/about",
              "ssh://git@github.com/o/r", "https://github.com/o/r/actions/runs/19881234567", "run 19881234567", "1797858617", "#5550001122",
              "https://unpkg.com/three@0.169.0/build/x.js", "actions/cache@v5.0.1", "TOKEN = sys.executable", "make(token=self.key)", "100 200 30", "git@github.com:o/r.git", "2026-12-24T17:13:00Z", "2026-12-24", "token sayisi: 1200", "token=1200",
              "max_tokens=150000", "token=secrets.token_urlsafe(24)", "TOKEN = os.environ.get('X')", "api_key=$API_KEY", "password: gerekli degil",
              "task-abcdefghijk disk-usage12345", "subtask-1a2b3c4d5e", "Task-Specific", "bypass_words=abcd", "pass: word1234", "ghcr.io/a/b@sha256:0011", "token_path=/x/control.token", "PWD=/home/u", "-----BEGIN %s----- satiri" % cert)
    kotu = [t for t in normal if mask_phone(mask_email(mask_secrets(t))) != t]
    ok.append(("N1 normal metin aynen" + (" " + repr(kotu) if kotu else ""), not kotu))
    ok.append(("P1 e-posta", mask_email("yaz a.b@example.com;") == "yaz [PII_REDACTED];" and has_email("a@b.co")))
    ok.append(("P2 telefon", all("[PII_REDACTED]" in mask_phone(t) and not re.search(r"\d{2}", mask_phone(t))
                                 for t in ("+90 532 000 11 22", "0532 000 1122", "(212) 555-0100", "5320001122", "05320001122", "+905320001122"))))
    ok.append(("B1 bos girdi", mask_secrets(None) == "" and not has_secret("") and mask_email(None) == ""))
    ham = {"password": d, "api_key": "$API_KEY", "n": 5320001122, "ok": True, "x": None, "l": ["a@b.co", 1.5], "yol": ["a@b.co"], "ic": {"yol": ["a@b.co"]}}
    m1, m2 = mask_value(ham, keep=("yol",)), json.loads(mask_value(json.dumps(ham), keep=("yol",)))
    ok.append(("V1 yapi: alan adi, sayi, keep; JSON metni ayni sonuc; girdi degismez", m1 == m2 == dict(ham, password="[ENV:REDACTED]", l=["[PII_REDACTED]", 1.5], ic={"yol": ["[PII_REDACTED]"]})
               and ham["password"] == d))
    duz = '{ "tests": {"passed": 5},  "sha": "%s", "id": "GEN-20261224-0001" }' % sha
    ok.append(("V2 gizli deger yoksa metin bayt-ayni; ikinci gecis degistirmez", mask_value(duz) == duz and mask_value(m1, keep=("yol",)) == m1))
    derin = [mask_value("[" * n + '"api_key=%s"' % d + "]" * n) for n in (3, 600, 900, 5000)]
    ok.append(("V3 cok derin JSON metni hata vermez, yine maskelenir", all(d not in x and "REDACTED" in x for x in derin)))
    ok += _eski_karsilastirma()
    t0 = time.perf_counter()
    for t in ("a" * 100000, "a_" * 50000, "a://" * 25000, "a://:" * 20000, "-----BEGIN %s-----" % cert * 3000, "a@" * 50000, "1 " * 50000,
              "token" * 20000, "token: " * 15000, "\"token\":\"" * 10000, "a.b-" * 25000, "a.git@b." * 12000,
              "a@1.2." * 16000, "server=a;" * 11000, "task-" * 20000, "xsk-" * 25000, "Bearer " * 14000):
        mask_phone(mask_email(mask_secrets(t)))
    sure = time.perf_counter() - t0
    ok.append(("B2 100 KB zorlayici girdiler 15 sn altinda (%.1f)" % sure, sure < 15))
    for n, p in ok: print(("[OK]  " if p else "[FAIL] ") + n)
    return 0 if all(p for _, p in ok) else 1


def main(argv):
    if "--self-test" in argv: return self_test()
    print("kullanim: python tools/redaction.py --self-test")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
