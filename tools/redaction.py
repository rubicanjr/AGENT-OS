#!/usr/bin/env python3
# redaction.py - D-261 ortak maskeleme kaliplari. Yalniz stdlib; ag, dosya, LLM yok.
# Yalniz BICIMI BELLI degerler. Kisi adi YOK: [CAPABILITY_GAP: kisi_adi_maskeleme]
import json, re, sys, time

_PEM = re.compile(r"-----BEGIN (?:[A-Z0-9]{1,12} ){0,3}PRIVATE KEY(?: BLOCK)?-----.*?"
                  r"(?:-----END (?:[A-Z0-9]{1,12} ){0,3}PRIVATE KEY(?: BLOCK)?-----|\Z)"  # yarim anahtar sona kadar kapanir
                  r"|-----BEGIN CERTIFICATE-----[A-Za-z0-9+/=\s\\]{0,20000}-----END CERTIFICATE-----", re.S)
_WEBHOOK = re.compile(
    r"(?i)https?://(?:hooks\.slack\.com/(?:services|workflows|triggers)/|(?:[a-z]{1,10}\.)?discord(?:app)?\.com/api/(?:v\d{1,2}/)?webhooks/"
    r"|[a-z0-9-]{1,63}\.webhook\.office\.com/|hooks\.zapier\.com/hooks/|api\.telegram\.org/(?:file/)?bot)[^\s\"'<>)]+")
_URL = re.compile(r"(?i)\b([a-z][a-z0-9+.-]{1,30}://)[^\s/?#@:\"'<>]*:[^\s/?#\"'<>]+@")
_TOKEN = re.compile(
    r"(?<![A-Za-z0-9])(?:sk-(?:(?:proj|ant|svcacct|admin)-[A-Za-z0-9_-]{8,}|[A-Za-z0-9]{8,}[A-Za-z0-9_-]*)"
    r"|github_pat_[A-Za-z0-9_]{10,}|gh[pousr]_[A-Za-z0-9]{8,}|xox[abeprs]-[A-Za-z0-9-]{8,}"
    r"|Bearer\s+[A-Za-z0-9._-]{8,}|AKIA[0-9A-Z]{12,})")
_KEY = (r"(?<![A-Za-z0-9_-])((?:\\?[\"'])?(?:[A-Za-z0-9]{1,20}[_-]){0,4}"
        r"(?:password|passwd|pwd|secret|token|api[_-]?key|apikey|secret[_-]?key|access[_-]?key|private[_-]?key|webhook[_-]?url|connection[_-]?string)(?:\\?[\"'])?")
# deger yerine referans, tip, cagri veya yol: maskelenmez
_REF = r"(?!\[|\$|<|\{|%|(?:None|null|true|false|str|bytes|int)\b|[\w.]{1,80}[(\[]|os\.environ|self\.|[~/]|[A-Za-z]:\\)"
_QUOTED = re.compile(r"(?i)" + _KEY + r"\s{0,4}[:=]\s{0,4})(\\?[\"'])" + _REF + r"((?:(?!\2)(?:\\.|[^\\\r\n])){4,2000})\2")
_ASSIGN = re.compile(r"(?i)" + _KEY + r"=)" + _REF + r"(?!\d{1,7}(?![\w.-]))[^\s;&\"'`|]{4,}")
# "password: gerekli" ve "token = parca + x" duz metin/kod: burada deger rakam icermelidir
_COLON = re.compile(r"(?i)" + _KEY + r"\s{0,4}[:=]\s{0,4})" + _REF + r"(?!\d{1,7}(?![\w.-]))(?=[^\s;&\"'`|]*\d)[^\s;&\"'`|]{6,}")
_EMAIL = re.compile(r"(?<![\w.+-])(?!git@[\w.-]+[:/])[\w.+-]{1,64}@(?:[\w-]{1,63}\.){1,5}[^\W\d_]{2,}")
# Ayracsiz rakam dizisi CI kosu kimligi olabilir: yalniz + ile ya da TR alan koduyla (05xx, 02xx, 5xx, 90...) baslarsa telefon sayilir
_PHONE = re.compile(r"(?<![\w./#=-])(?:(?:\+?\d{1,3}[ -]?)?(?:\(\d{3}\)[ -]?|\d{3}[ -])\d{3}[ -]?\d{2}[ -]?\d{2}"
                    r"|\+\d{10,14}|(?:90|0)[2-5]\d{9}|5\d{9})(?![\w-])")


def mask_secrets(text, mark="[ENV:REDACTED]"):
    """Credential, baglanti cumlesi, sertifika/ozel anahtar ve webhook adresi -> mark."""
    s = str(text if text is not None else "")
    for rx in (_PEM, _WEBHOOK):
        s = rx.sub(lambda m: mark, s)
    s = _URL.sub(lambda m: m.group(1) + mark + "@", s)
    s = _TOKEN.sub(lambda m: mark, s)
    s = _QUOTED.sub(lambda m: m.group(1) + m.group(2) + mark + m.group(2), s)
    return _COLON.sub(lambda m: m.group(1) + mark, _ASSIGN.sub(lambda m: m.group(1) + mark, s))


def has_secret(text):
    return mask_secrets(text) != str(text if text is not None else "")


def mask_email(text, mark="[PII_REDACTED]"):
    return _EMAIL.sub(lambda m: mark, str(text if text is not None else ""))


def has_email(text):
    return bool(_EMAIL.search(str(text if text is not None else "")))


def mask_phone(text, mark="[PII_REDACTED]"):
    return _PHONE.sub(lambda m: mark, str(text if text is not None else ""))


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
        ("S20 kacisli JSON", '{\\"secret\\": \\"%s\\"}' % d), ("S21 tirnak iceren", '{"secret": "a\\"b\'%s"}' % d))
    ok = [(n, d not in mask_secrets(t) and "Uydurmadeger" not in mask_secrets(t) and has_secret(t)) for n, t in acik]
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
              "task-abcdefghijk disk-usage12345", "ghcr.io/a/b@sha256:0011", "token_path=/x/control.token", "PWD=/home/u", "-----BEGIN %s----- satiri" % cert)
    kotu = [t for t in normal if mask_phone(mask_email(mask_secrets(t))) != t]
    ok.append(("N1 normal metin aynen" + (" " + repr(kotu) if kotu else ""), not kotu))
    ok.append(("P1 e-posta", mask_email("yaz a.b@example.com;") == "yaz [PII_REDACTED];" and has_email("a@b.co")))
    ok.append(("P2 telefon", all("[PII_REDACTED]" in mask_phone(t) and not re.search(r"\d{2}", mask_phone(t))
                                 for t in ("+90 532 000 11 22", "0532 000 1122", "(212) 555-0100", "5320001122", "05320001122", "+905320001122"))))
    ok.append(("B1 bos girdi", mask_secrets(None) == "" and not has_secret("") and mask_email(None) == ""))
    t0 = time.perf_counter()
    for t in ("a" * 100000, "a_" * 50000, "a://" * 25000, "a://:" * 20000, "-----BEGIN %s-----" % cert * 3000, "a@" * 50000, "1 " * 50000,
              "token" * 20000, "token: " * 15000, "\"token\":\"" * 10000, "a.b-" * 25000):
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
