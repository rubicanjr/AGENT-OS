#!/usr/bin/env python3
# memory.py - D-99 Memory Layer (agents.md pattern). Yalniz stdlib.
# load() her run basinda, save() append-only, clear() SESSION_ONLY siler. G5: PII/credential redaction.
import os, re, sys, tempfile, time

DEFAULT_PATH = os.environ.get("MEMORY_PATH", "MEMORY.md")
BEGIN = "<!-- SESSION_ONLY:BEGIN -->"
END = "<!-- SESSION_ONLY:END -->"
SCOPES = ("persistent", "session_only")
MAX_LESSON = 500
MAX_INJECT = 6000  # [ESTIMATED] enjeksiyon tavani; asimda kirpilir ve isaretlenir
CRED = re.compile(r"(sk-[A-Za-z0-9]{8,}|ghp_[A-Za-z0-9]{8,}|Bearer\s+[A-Za-z0-9._-]{8,}|AKIA[0-9A-Z]{12,})")
EML = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]{2,}")
PHONE = re.compile(r"(?<!\d)(?:\+?\d{1,3}[ -]?)?\(?\d{3}\)?[ -]?\d{3}[ -]?\d{2,4}(?!\d)")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def redact(text):
    # G5: credential -> [ENV:REDACTED], PII -> [PII_REDACTED]; sozdizimsel tarama
    text = CRED.sub("[ENV:REDACTED]", str(text or ""))
    text = EML.sub("[PII_REDACTED]", text)
    return PHONE.sub("[PII_REDACTED]", text)


def strip_session(body):
    while BEGIN in body and END in body:
        head, rest = body.split(BEGIN, 1)
        body = head + (rest.split(END, 1)[1] if END in rest else "")
    return body


class MemoryLayer:
    """agents.md: human-readable markdown, append-only, run basinda yuklenir, scope ayrimli."""

    def __init__(self, path=None):
        self.path = path or DEFAULT_PATH
        self.last_status = "NOT_RUN"

    def _read(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                return f.read()
        except OSError:
            return ""

    def load(self, include_session=False):
        body = self._read()
        if not include_session:
            body = strip_session(body)  # onceki oturumun SESSION_ONLY blogu enjekte edilmez
        body = body.strip()
        if len(body) > MAX_INJECT:
            body = body[:MAX_INJECT] + "\n[MEMORY_TRUNCATED]"
        self.last_status = "LOADED" if body else "EMPTY"
        return body

    def save(self, lesson, scope="persistent", tags=None):
        if scope not in SCOPES:
            self.last_status = "BLOCKED_SCOPE"
            return False
        text = " ".join(redact(lesson).split())[:MAX_LESSON]
        if not text:
            self.last_status = "BLOCKED_EMPTY"
            return False
        line = "- [%s] %s%s\n" % (now(), text, (" " + " ".join("#" + str(t) for t in tags)) if tags else "")
        body = self._read()
        if scope == "session_only" and BEGIN in body and END in body:
            head, rest = body.split(BEGIN, 1)
            body = head + BEGIN + "\n" + rest.split(END, 1)[0].rstrip("\n") + "\n" + line + END + "\n" + rest.split(END, 1)[1]
        elif scope == "session_only":
            body = body.rstrip("\n") + "\n\n" + BEGIN + "\n" + line + END + "\n"
        else:
            body = body.rstrip("\n") + "\n" + line  # append-only: eski satirlar korunur
        return self._write(body)

    def clear(self):
        body = self._read()
        if BEGIN not in body or END not in body:
            self.last_status = "EMPTY"
            return False
        head, rest = body.split(BEGIN, 1)
        ok = self._write(head + rest.split(END, 1)[1].lstrip("\n"))
        self.last_status = "CLEARED" if ok else "WRITE_FAILED"
        return ok

    def _write(self, body):
        try:
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(body)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.path)
            self.last_status = "SAVED"
            return True
        except OSError:
            self.last_status = "WRITE_FAILED"
            return False


def self_test():
    ok = []
    tmp = os.path.join(tempfile.gettempdir(), "d99_memory_selftest.md")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("# MEMORY - test\n\n## PERSISTENT\n- eski ders\n")
    m = MemoryLayer(tmp)
    ok.append(("T1 load dosyayi okur", "eski ders" in m.load() and m.last_status == "LOADED"))
    m.save("mail a@b.co token sk-ABCD1234EFGH dersi")
    raw = open(tmp, encoding="utf-8").read()
    ok.append(("T2 save PII/credential redaction", "[PII_REDACTED]" in raw and "[ENV:REDACTED]" in raw))
    ok.append(("T2b append-only eski satir korunur", "eski ders" in raw and raw.count("\n- [") >= 1))
    ok.append(("T3 session_only yazilir", m.save("gecici not", scope="session_only") and BEGIN in open(tmp, encoding="utf-8").read()))
    ok.append(("T3b load session blok enjekte etmez", "gecici not" not in m.load()))
    ok.append(("T3c include_session getirir", "gecici not" in m.load(include_session=True)))
    ok.append(("T4 clear SESSION_ONLY siler", m.clear() and BEGIN not in open(tmp, encoding="utf-8").read() and "eski ders" in open(tmp, encoding="utf-8").read()))
    ok.append(("T5 gecersiz scope reddedilir", m.save("x", scope="global") is False and m.last_status == "BLOCKED_SCOPE"))
    import agent_loop
    spec = {"spec_id": "D99-SELF", "control_system": "c", "user_message": "soru",
            "variants": [{"name": "v1", "system": "a"}], "memory_write": True}
    plan = [{"type": "model", "name": "answer"}]
    row = agent_loop.Harness(memory=MemoryLayer(tmp)).run_once(spec, {"name": "v1", "system": "a"}, 1, plan, agent_loop.mock_exec)
    ok.append(("T6 harness memory yukler", row["memory_loaded"] is True and row["ok"] is True))
    ok.append(("T7 harness memory yazar", row["memory_written"] is True and "D99-SELF" in open(tmp, encoding="utf-8").read()))
    spec2 = dict(spec)
    spec2.pop("memory_write")
    row2 = agent_loop.Harness(memory=MemoryLayer(tmp)).run_once(spec2, {"name": "v1", "system": "a"}, 1, plan, agent_loop.mock_exec)
    ok.append(("T8 memory_write=false yazmaz", row2["memory_written"] is False and row2["memory_loaded"] is True))
    os.remove(tmp)
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    print("kullanim: python tools/memory.py --self-test")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
