#!/usr/bin/env python3
# memory.py - D-99 Memory Layer + D-101 provenance gate. Yalniz stdlib.
# load() her run basinda, save() append-only, clear() SESSION_ONLY siler.
# G5: PII/credential redaction. G9: UNVERIFIED ayri dosyaya, asla otomatik yuklenmez.
import os, shutil, sys, tempfile, time
try:
    from redaction import mask_email, mask_phone, mask_secrets
except ImportError:  # paket olarak ice aktarimda
    from tools.redaction import mask_email, mask_phone, mask_secrets

DEFAULT_PATH = os.environ.get("MEMORY_PATH", "MEMORY.md")
UNVERIFIED_NAME = "UNVERIFIED_CLAIMS.md"
BEGIN = "<!-- SESSION_ONLY:BEGIN -->"
END = "<!-- SESSION_ONLY:END -->"
SCOPES = ("persistent", "session_only")
TIERS = ("T1", "T2", "T3", "UNVERIFIED")
PROV_FIELDS = ("source_type", "source_id", "trust_tier", "verified")
MAX_LESSON = 500
MAX_INJECT = 6000  # [ESTIMATED] enjeksiyon tavani; asimda kirpilir ve isaretlenir
UNVERIFIED_HEADER = (
    "# UNVERIFIED_CLAIMS - Dogrulanmamis Iddialar\n"
    "Scope: UNVERIFIED_ONLY (otomatik YUKLENMEZ; insan incelemesine acik)\n"
    "Kural: MEMORY.md'ye terfi yalniz verified=True + trust_tier T1/T2 provenance ile.\n"
    "Format: append-only; her satir provenance tasir (source_type, source_id, trust_tier, verified).\n")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def redact(text):
    # G5: credential -> [ENV:REDACTED], PII -> [PII_REDACTED]; sozdizimsel tarama
    return mask_phone(mask_email(mask_secrets(text or "")))


def strip_session(body):
    while BEGIN in body and END in body:
        head, rest = body.split(BEGIN, 1)
        body = head + (rest.split(END, 1)[1] if END in rest else "")
    return body


def prov_ok(prov):
    # D-101: sema zorunlu; None/eksik/gecersiz alan -> False (BLOCKED, dosyaya yazilmaz)
    if not isinstance(prov, dict) or any(k not in prov for k in PROV_FIELDS):
        return False
    if not all(isinstance(prov[k], str) and prov[k].strip()
               for k in ("source_type", "source_id", "trust_tier")):
        return False
    return prov["trust_tier"] in TIERS and isinstance(prov["verified"], bool)


class MemoryLayer:
    """agents.md: human-readable markdown, append-only, run basinda yuklenir, scope ayrimli.
    D-101: provenance'siz save BLOCKED; verified=False/T3/UNVERIFIED ayri dosyaya gider."""

    def __init__(self, path=None):
        self.path = path or DEFAULT_PATH
        self.last_status = "NOT_RUN"

    def _read(self, path=None):
        try:
            with open(path or self.path, encoding="utf-8") as f:
                return f.read()
        except OSError:
            return ""

    def unverified_path(self):
        # env override yoksa MEMORY.md ile ayni dizinde UNVERIFIED_CLAIMS.md
        return os.environ.get("UNVERIFIED_PATH") or os.path.join(
            os.path.dirname(os.path.abspath(self.path)), UNVERIFIED_NAME)

    def load(self, include_session=False):
        body = self._read()
        if not include_session:
            body = strip_session(body)  # onceki oturumun SESSION_ONLY blogu enjekte edilmez
        body = body.strip()
        if len(body) > MAX_INJECT:
            body = body[:MAX_INJECT] + "\n[MEMORY_TRUNCATED]"
        self.last_status = "LOADED" if body else "EMPTY"
        return body

    def save(self, lesson, scope="persistent", tags=None, provenance=None):
        # D-101: provenance gate once; sessiz yazim yok
        if not prov_ok(provenance):
            self.last_status = "BLOCKED"
            return {"status": "BLOCKED", "reason": "provenance_missing", "path": None}
        if scope not in SCOPES:
            self.last_status = "BLOCKED_SCOPE"
            return {"status": "BLOCKED", "reason": "invalid_scope", "path": None}
        text = " ".join(redact(lesson).split())[:MAX_LESSON]
        if not text:
            self.last_status = "BLOCKED_EMPTY"
            return {"status": "BLOCKED", "reason": "empty_lesson", "path": None}
        prov = "provenance: source_type=%s source_id=%s trust_tier=%s verified=%s" % (
            redact(provenance["source_type"]), redact(provenance["source_id"]),
            provenance["trust_tier"], provenance["verified"])
        line = "- [%s] %s | %s%s\n" % (now(), text, prov,
                                       (" " + " ".join("#" + redact(t) for t in tags)) if tags else "")
        if provenance["verified"] is not True or provenance["trust_tier"] not in ("T1", "T2"):
            target = self.unverified_path()
            body = self._read(target)
            if not body.strip():
                body = UNVERIFIED_HEADER
            if not self._write(body.rstrip("\n") + "\n" + line, target):
                return {"status": "BLOCKED", "reason": "write_failed", "path": target}
            self.last_status = "UNVERIFIED"
            return {"status": "UNVERIFIED", "reason": None, "path": target}
        body = self._read()
        if scope == "session_only" and BEGIN in body and END in body:
            head, rest = body.split(BEGIN, 1)
            body = head + BEGIN + "\n" + rest.split(END, 1)[0].rstrip("\n") + "\n" + line + END + "\n" + rest.split(END, 1)[1]
        elif scope == "session_only":
            body = body.rstrip("\n") + "\n\n" + BEGIN + "\n" + line + END + "\n"
        else:
            body = body.rstrip("\n") + "\n" + line  # append-only: eski satirlar korunur
        if not self._write(body):
            return {"status": "BLOCKED", "reason": "write_failed", "path": self.path}
        self.last_status = "WRITTEN"
        return {"status": "WRITTEN", "reason": None, "path": self.path}

    def clear(self):
        body = self._read()
        if BEGIN not in body or END not in body:
            self.last_status = "EMPTY"
            return False
        head, rest = body.split(BEGIN, 1)
        ok = self._write(head + rest.split(END, 1)[1].lstrip("\n"))
        self.last_status = "CLEARED" if ok else "WRITE_FAILED"
        return ok

    def _write(self, body, path=None):
        path = path or self.path
        try:
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(body)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, path)
            return True
        except OSError:
            self.last_status = "WRITE_FAILED"
            return False


def self_test():
    import agent_loop
    base = tempfile.mkdtemp(prefix="d101_memory_")
    mem = os.path.join(base, "MEMORY.md")
    unv = os.path.join(base, UNVERIFIED_NAME)
    T2 = {"source_type": "USER", "source_id": "t2", "trust_tier": "T2", "verified": True}
    T3 = {"source_type": "SYSTEM_REFERENCE", "source_id": "t3", "trust_tier": "T3", "verified": False}
    with open(mem, "w", encoding="utf-8") as f:
        f.write("# MEMORY - test\n\n## PERSISTENT\n- eski ders\n")
    ok = []
    m = MemoryLayer(mem)
    ok.append(("T1 load dosyayi okur", "eski ders" in m.load() and m.last_status == "LOADED"))
    before_mem, before_unv = m._read(), m._read(unv)
    blocked = m.save("provenance yok ders")
    ok.append(("T9 provenance eksik -> BLOCKED, dosya degismedi",
               blocked["status"] == "BLOCKED" and blocked["reason"] == "provenance_missing"
               and m._read() == before_mem and m._read(unv) == before_unv))
    m.save("mail a@b.co token sk-ABCD1234EFGH dersi", provenance=T2)
    raw = m._read()
    ok.append(("T2 save PII/credential redaction", "[PII_REDACTED]" in raw and "[ENV:REDACTED]" in raw))
    m.save("db postgres://u:Uydurma%s@db.local/x api_key=Uydurma%s commit 7bfe484180dc70e21fae02f2e8855f0eb4243d63 GEN-20261224-0001" % ("P4r", "K3y"), tags=["x@y.co"], provenance=T2); raw = m._read()
    ok.append(("T2c D-261 baglanti cumlesi, atama ve etiket maskeli; SHA ve gorev kimligi aynen",
               not any(s in raw for s in ("UydurmaP4r", "UydurmaK3y", "x@y.co"))
               and "7bfe484180dc70e21fae02f2e8855f0eb4243d63 GEN-20261224-0001" in raw))
    ok.append(("T2b append-only eski satir korunur", "eski ders" in raw and raw.count("\n- [") >= 1))
    ok.append(("T3 session_only yazilir",
               m.save("gecici not", scope="session_only", provenance=T2)["status"] == "WRITTEN"
               and BEGIN in m._read()))
    ok.append(("T3b load session blok enjekte etmez", "gecici not" not in m.load()))
    ok.append(("T3c include_session getirir", "gecici not" in m.load(include_session=True)))
    ok.append(("T4 clear SESSION_ONLY siler",
               m.clear() and BEGIN not in m._read() and "eski ders" in m._read()))
    ok.append(("T5 gecersiz scope reddedilir",
               m.save("x", scope="global", provenance=T2)["reason"] == "invalid_scope"
               and m.last_status == "BLOCKED_SCOPE"))
    mem_before = m._read()
    u = m.save("dogrulanmamis iddia", provenance=T3)
    ok.append(("T10 verified=False -> UNVERIFIED yazildi, MEMORY ayni",
               u["status"] == "UNVERIFIED" and "dogrulanmamis iddia" in m._read(unv)
               and m._read() == mem_before))
    v = m.save("T2 dogrulanmis ders", provenance=dict(T2, source_id="t11"))
    ok.append(("T11 verified=True + T2 -> MEMORY yazildi",
               v["status"] == "WRITTEN" and "T2 dogrulanmis ders" in m._read()))
    ok.append(("T12 load() UNVERIFIED enjekte etmez", "dogrulanmamis iddia" not in m.load()))
    spec = {"spec_id": "D99-SELF", "control_system": "c", "user_message": "soru",
            "variants": [{"name": "v1", "system": "a"}], "memory_write": True}
    plan = [{"type": "model", "name": "answer"}]
    row = agent_loop.Harness(memory=MemoryLayer(mem)).run_once(spec, {"name": "v1", "system": "a"}, 1, plan, agent_loop.mock_exec)
    ok.append(("T6 harness memory yukler", row["memory_loaded"] is True and row["ok"] is True))
    ok.append(("T7 harness kosum notu UNVERIFIED'a duser",
               row["memory_written"] is True and "D99-SELF" in m._read(unv)))
    spec2 = dict(spec)
    spec2.pop("memory_write")
    row2 = agent_loop.Harness(memory=MemoryLayer(mem)).run_once(spec2, {"name": "v1", "system": "a"}, 1, plan, agent_loop.mock_exec)
    ok.append(("T8 memory_write=false yazmaz", row2["memory_written"] is False and row2["memory_loaded"] is True))
    shutil.rmtree(base, ignore_errors=True)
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
# [CAPABILITY_GAP: synth_llm_distill] sentez ozeti deterministik sablon; LLM distill yok
# [CAPABILITY_GAP: semantic_dedup] entry id hash-tabanli; semantik dup tespiti yok
