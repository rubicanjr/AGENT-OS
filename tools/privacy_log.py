#!/usr/bin/env python3
# privacy_log.py - D-92 SESSION_ONLY privacy log. Yalniz stdlib; gercek PII/credential islemez.
# Sentetik placeholder ile sinanir. Kalici log YOK; purge() oturum sonunda siler.
import json, os, sys, time, uuid
try:
    from redaction import has_email, has_secret, mask_email, mask_secrets
except ImportError:  # paket olarak ice aktarimda
    from tools.redaction import has_email, has_secret, mask_email, mask_secrets

PATH = os.environ.get("PRIVACY_LOG_PATH", "privacy_log.json")
MAX_ENTRIES = 50



def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def session_id():
    return os.environ.get("PRIVACY_SESSION_ID") or "S-" + uuid.uuid4().hex[:8]


def detect(text):
    # sozdizimsel tarama; anlamsal/NER tespiti iddiasi YOK (D-92.4 gap)
    return has_email(text or ""), has_secret(text or "")


def redact(text):
    # G5: PII -> placeholder, credential -> [ENV:REDACTED]
    return mask_email(mask_secrets(text or ""))


def enforce(text, level="moderate", synthetic=True):
    """Return (status, text, pii, cred). status: PASS|REDACTED|BLOCKED."""
    pii, cred = detect(text)
    if level not in ("strict", "moderate", "relaxed"):
        return "BLOCKED", text, pii, cred
    if level == "strict" and (pii or cred):
        return "BLOCKED", text, pii, cred
    if level == "relaxed" and pii and not synthetic:
        return "BLOCKED", text, pii, cred
    temiz = redact(text)  # D-261: ad=deger ret nedeni degildir ama maskesiz de gecmez
    if pii or cred or temiz != (text or ""):
        return "REDACTED", temiz, pii, cred
    return "PASS", text, pii, cred


def _load():
    try:
        with open(PATH, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            return []
    except (OSError, ValueError):
        return []
    return data


def _save(rows):
    tmp = PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:  # yalniz bayrak + kod; ham veri yok (G5)
        json.dump(rows, f, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, PATH)


def log_event(provider, pii_detected, credential_detected, action, session=None):
    """6 alanli giris yazar. Tavan 50; asimda en eski duser + LOG_TRUNCATED."""
    rows = _load()
    row = {
        "timestamp": now(),
        "provider": str(provider)[:64],
        "pii_detected": bool(pii_detected),
        "credential_detected": bool(credential_detected),
        "action": str(action)[:64],
        "session_id": session or session_id(),
    }
    rows.append(row)
    truncated = len(rows) > MAX_ENTRIES
    if truncated:
        rows = rows[-MAX_ENTRIES:]
        rows[-1]["action"] = (rows[-1]["action"] + "+LOG_TRUNCATED")[:80]
    try:
        _save(rows)
        return True
    except OSError:
        return False  # cagiran measurement_status=PARTIAL yazar (D-92.2)


def purge():
    """SESSION_ONLY: oturum kapanisi / G11.1 abort sonrasi cagrilir."""
    removed = False
    for p in (PATH, PATH + ".tmp"):
        if os.path.exists(p):
            try:
                os.remove(p)
                removed = True
            except OSError:
                pass
    return removed


def self_test():
    # sentetik fixture; gercek PII/credential kullanilmaz
    ok = []
    st, txt, pii, _ = enforce("ilgili kisi a@b.co adresinde", "moderate")
    ok.append(("P-05 moderate redaction", st == "REDACTED" and pii and "[PII_REDACTED]" in txt))
    st2, _, _, _ = enforce("token sk-ABCD1234EFGH", "strict")
    ok.append(("P-04 strict block", st2 == "BLOCKED"))
    ok.append(("P-07 unknown level", enforce("x", "paranoid")[0] == "BLOCKED"))
    ok.append(("P-06 relaxed real PII", enforce("a@b.co", "relaxed", synthetic=False)[0] == "BLOCKED"))
    ok.append(("P-06b relaxed synthetic", enforce("a@b.co", "relaxed", synthetic=True)[0] == "REDACTED"))
    hook = "https://hooks.slack" + ".com/services/T0/B0/Uydurma"
    ok.append(("D-261 webhook taninir ve maskelenir", enforce(hook, "strict")[0] == "BLOCKED" and "Uydurma" not in enforce(hook)[1]))
    r3 = enforce("https://h.example/x?token=abc12345", "strict")
    ok.append(("D-261 ad=deger engellenmez, maskeli gecer", r3[0] == "REDACTED" and "abc12345" not in r3[1]))
    # tavan testi: 51 giris
    tmp_path = PATH
    try:
        globals()["PATH"] = "_selftest_privacy_log.json"
        purge()
        for i in range(51):
            log_event("mock", False, False, "PASS")
        rows = _load()
        ok.append(("P-08 cap 50", len(rows) == MAX_ENTRIES))
        ok.append(("P-08 truncate flag", rows[-1]["action"].endswith("LOG_TRUNCATED")))
        ok.append(("schema 6 alan", sorted(rows[0]) == sorted(
            ["timestamp", "provider", "pii_detected", "credential_detected", "action", "session_id"])))
        purge()
    finally:
        globals()["PATH"] = tmp_path
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if "--purge" in argv:
        print("purged" if purge() else "nothing to purge")
        return 0
    print("kullanim: python tools/privacy_log.py --self-test | --purge")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
