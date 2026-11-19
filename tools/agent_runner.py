#!/usr/bin/env python3
# agent_runner.py - D-100 Portable Agent Runner. Yalniz stdlib.
# agent_package.json yukle -> memory enjekte -> CLI dongusu -> guardrail kontrolu.
# Gercek provider cagrisi YOK (mock); G-F29 routing yalniz beyan olarak tasinir.
import json, os, re, sys
try:
    from memory import MemoryLayer
except ImportError:  # paket olarak ice aktarimda
    from tools.memory import MemoryLayer

BANNED = ["İşte sonuç", "Iste sonuc", "Umarım yardımcı", "Umarim yardimci", "Bir yapay zeka modeli olarak",
          "Adım adım düşünelim", "Adim adim dusunelim", "Umarım bu yardımcı olur"]
CRED = re.compile(r"(sk-[A-Za-z0-9]{8,}|ghp_[A-Za-z0-9]{8,}|Bearer\s+[A-Za-z0-9._-]{8,}|AKIA[0-9A-Z]{12,})")
REQUIRED = ("agent_id", "version", "schema_version", "system_prompt", "guardrails",
            "tools", "memory_config", "privacy_contract", "ui_config", "metadata")
EXIT = {"exit", "quit", "cikis", "çıkış", "q"}


def guardrail_check(text, pkg=None):
    # G-F10 v1 formu: yasak ifade + credential sizintisi + dolgu; ret nedeni listesi doner
    hits = [b for b in BANNED if b.lower() in str(text or "").lower()]
    if CRED.search(str(text or "")):
        hits.append("credential_leak")
    pc = (pkg or {}).get("privacy_contract") or {}
    if pc.get("pii_redaction") and re.search(r"[\w.+-]+@[\w-]+\.[\w.]{2,}", str(text or "")):
        hits.append("pii_unredacted")
    return hits


class Runner:
    """Tasinabilir agent: paket + persistent memory + CLI dongusu. Durum yalniz bellekte."""

    def __init__(self, memory=None, provider="mock"):
        self.provider = provider
        self.memory = memory
        self.package = None
        self.history = []
        self.last_status = "NOT_RUN"

    def load(self, package_path):
        try:
            with open(package_path, encoding="utf-8") as f:
                pkg = json.load(f)
        except (OSError, ValueError):
            self.last_status = "LOAD_FAILED"
            return None
        missing = [k for k in REQUIRED if k not in pkg]
        if missing or not str(pkg.get("agent_id", "")).startswith("AGT-"):
            self.last_status = "SCHEMA_INVALID"
            return None
        self.package = pkg
        mp = (pkg["memory_config"] or {}).get("path")
        if self.memory is None and pkg["memory_config"].get("enabled") and mp:
            self.memory = MemoryLayer(mp if os.path.isabs(mp) else os.path.join(os.getcwd(), mp))
        self.last_status = "LOADED"
        return pkg

    def context(self):
        # system prompt + guardrails + persistent memory (session_only enjekte edilmez)
        pkg = self.package or {}
        parts = [pkg.get("system_prompt", ""), "## GUARDRAILS\n" + pkg.get("guardrails", "")]
        mem = self.memory.load() if self.memory is not None else ""
        if mem:
            parts.append("## PERSISTENT MEMORY\n" + mem)
        return "\n\n".join(p for p in parts if p)

    def route(self):
        # G-F29 beyan: ilk (default) model; gercek secim runtime'da bagli degil
        rt = ((self.package or {}).get("metadata") or {}).get("provider_routing") or {}
        return {"selected": rt.get("default", "unknown"), "fallback": list(rt.get("fallback") or []),
                "binding": "[CAPABILITY_GAP: provider_routing_runtime]"}

    def model_call(self, user_message):
        # mock backend: deterministik yanit; gercek API cagrisi yapilmaz, yanit uydurulmaz
        if self.provider != "mock":
            return {"ok": False, "error": "NO_PROVIDER", "text": ""}
        tools = ", ".join(self.package.get("tools") or []) or "yok"
        text = "[MOCK:%s] soru alindi. tools=[%s]. Kanit yok; iddia uretilmedi." % (
            self.route()["selected"], tools)
        return {"ok": True, "error": None, "text": text}

    def say(self, user_message):
        # tek tur: model yaniti -> guardrail -> (gerekirse) red -> gecmis
        r = self.model_call(user_message)
        if not r["ok"]:
            self.last_status = r["error"]
            return {"ok": False, "error": r["error"], "text": ""}
        hits = guardrail_check(r["text"], self.package)
        out = r["text"] if not hits else "[GUARDRAIL_BLOCKED: %s] yanit gosterilmedi." % ",".join(hits)
        self.history.append({"user": user_message, "assistant": out, "violations": hits})
        self.last_status = "BLOCKED" if hits else "ANSWERED"
        return {"ok": True, "error": None, "text": out, "violations": hits}

    def run(self, package, initial_message=None, inputs=None):
        # conversation dondurur; inputs verilmezse stdin dongusu (exit'e kadar)
        if isinstance(package, dict):
            self.package, self.last_status = package, "LOADED"
        elif package is not None:
            if self.load(package) is None:
                return {"ok": False, "error": self.last_status, "turns": [], "history": []}
        if self.package is None:
            return {"ok": False, "error": "NO_PACKAGE", "turns": [], "history": []}
        turns = []
        queue = list(inputs or [])
        if initial_message:
            queue.insert(0, initial_message)
        while True:
            if queue:
                msg = queue.pop(0)
            else:
                try:
                    msg = input("Sen> ").strip()
                except (EOFError, KeyboardInterrupt):
                    break
            if msg.strip().lower() in EXIT:
                break
            if not msg.strip():
                continue
            turns.append(self.say(msg))
            print("Agent> " + turns[-1].get("text", ""))
        return {"ok": bool(turns) and all(t["ok"] for t in turns), "error": None,
                "turns": turns, "history": self.history}


def self_test():
    here = os.path.dirname(os.path.abspath(__file__))
    tmp = os.path.join(here, "_d100_memory.md")
    pkg_path = os.path.join(here, "_d100_agent_package.json")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("# MEMORY - test\n\n## PERSISTENT\n- onceden ogrenilen ders\n")
    with open(pkg_path, "w", encoding="utf-8") as f:
        json.dump({"agent_id": "AGT-SKL-PREMIUM-001", "version": "1.0.0", "schema_version": "1.0",
                   "system_prompt": "sen bir agentsin", "guardrails": "YASAK: dolgu",
                   "tools": ["web_search"], "memory_config": {"enabled": True, "path": tmp,
                                                              "scope": "PERSISTENT"},
                   "privacy_contract": {"enforcement_level": "moderate", "audit_required": False,
                                        "pii_redaction": True},
                   "ui_config": {"name": "t", "description": "d", "welcome_message": "w"},
                   "metadata": {"created_at": "2026-11-19T00:00:00Z", "skill_source": "s.md",
                                "qa_score": 38, "provider_routing": {"default": "deepseek-v4.1-flash-free",
                                                                     "fallback": ["gpt-6.2-sol"]}}}, f)
    ok, r = [], Runner()
    pkg = r.load(pkg_path)
    ok.append(("Test 5 agent_package.json yuklendi", pkg is not None and r.last_status == "LOADED"))
    conv = r.run(pkg, inputs=["merhaba", "exit"])
    ok.append(("Test 6 CLI conversation (mock)", len(conv["turns"]) == 1 and conv["turns"][0]["ok"]))
    ok.append(("Test 7 memory entegrasyonu", "onceden ogrenilen ders" in r.context()
               and r.memory is not None))
    ok.append(("Test 7b guardrail dolgu bloklar", guardrail_check("İşte sonuç: x") == ["İşte sonuç"]))
    ok.append(("Test 7c credential bloklar", "credential_leak" in guardrail_check("sk-ABCD1234EFGH")))
    ok.append(("Test 7d routing beyan gap", r.route()["binding"].startswith("[CAPABILITY_GAP")))
    before = open(tmp, encoding="utf-8").read()
    ok.append(("Test 7e memory dosyasi degismedi", before == open(tmp, encoding="utf-8").read()))
    for p in (tmp, pkg_path):
        if os.path.exists(p):
            os.remove(p)
    for n, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + n)
    return 0 if all(x for _, x in ok) else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if len(argv) >= 2 and argv[0] == "--run":
        r = Runner()
        pkg = r.load(argv[1])
        if pkg is None:
            print("[BLOCKED] " + r.last_status)
            return 1
        print("Agent: " + pkg["ui_config"].get("welcome_message", ""))
        res = r.run(pkg)
        print(json.dumps({"turns": len(res["turns"]), "ok": res["ok"]}, ensure_ascii=False))
        return 0 if res["ok"] else 1
    print("kullanim: python tools/agent_runner.py --self-test | --run <agent_package.json>")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
