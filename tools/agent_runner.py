#!/usr/bin/env python3
# agent_runner.py - D-100 portable agent runner + D-106 gercek provider routing. Yalniz stdlib.
# Backend: mock|respan|deep; canli yalniz AGENT_OS_LIVE=1 (approvals.live_check deseni). G5: anahtar yalniz env.
import json, os, re, sys, time, urllib.error, urllib.request
try:
    from memory import MemoryLayer
    from redaction import has_email, has_secret, mask_email, mask_secrets, mask_strict
    from structured_output import error_message, issue, repair_decision, validate_response
except ImportError:  # paket olarak ice aktarimda
    from tools.memory import MemoryLayer
    from tools.redaction import has_email, has_secret, mask_email, mask_secrets, mask_strict
    from tools.structured_output import error_message, issue, repair_decision, validate_response
BANNED = ["İşte sonuç", "Iste sonuc", "Umarım yardımcı", "Umarim yardimci", "Bir yapay zeka modeli olarak",
          "Adım adım düşünelim", "Adim adim dusunelim", "Umarım bu yardımcı olur"]
REQUIRED = ("agent_id", "version", "schema_version", "system_prompt", "guardrails",
            "tools", "memory_config", "privacy_contract", "ui_config", "metadata")
EXIT, BACKENDS, LIVE_ENV, RETRY_CODES, RETRY_BACKOFF = {"exit", "quit", "cikis", "çıkış", "q"}, ("mock", "respan", "deep"), "AGENT_OS_LIVE", (429, 504), 1.0
ENV_KEY = {"respan": "RESPAN_API_KEY", "deep": "DEEP_API_KEY"}
ENV_BASE = {"respan": ("RESPAN_BASE", "https://gateway.respan.ai/v1"), "deep": ("DEEP_BASE", "https://api.deepseek.com/v1")}
ENV_MODEL = {"respan": ("RESPAN_MODEL", "gpt-6.2-sol:free"), "deep": ("DEEP_MODEL", "deepseek-chat")}


def guardrail_check(text, pkg=None):
    # G-F10 v1: yasak ifade + credential sizintisi + PII; ret nedeni listesi doner
    t, hits = str(text or ""), [b for b in BANNED if b.lower() in str(text or "").lower()]
    if has_secret(t):
        hits.append("credential_leak")
    if ((pkg or {}).get("privacy_contract") or {}).get("pii_redaction") and has_email(t):
        hits.append("pii_unredacted")
    return hits


def scrub(text):
    # G5: env anahtari ve 8 karakterlik dilimleri maskelenir (argv/yanit/row/log)
    s = str(text if text is not None else "")
    for k in [os.environ.get(n) or "" for n in ENV_KEY.values()]:
        if len(k) >= 8:
            s = re.sub("|".join(re.escape(k[i:i + 8]) for i in range(len(k) - 7)), "[ENV:REDACTED]", s)
    return mask_strict(s)  # dar: JSON yanitinin alan degerini bozmaz


def live_allowed():
    # approvals.live_check deseni: varsayilan KAPALI, ortuk canli yok
    return str(os.environ.get(LIVE_ENV, "")).strip().lower() in ("1", "true", "on", "yes")


def model_name(backend):
    return (os.environ.get(ENV_MODEL[backend][0]) or ENV_MODEL[backend][1]) if backend in ENV_MODEL else "mock"


def resolve_backend(requested):
    """(backend, gap): varsayilan mock; canli yalniz opt-in + credential env (fail-closed)."""
    req = str(requested or os.environ.get("AGENT_OS_BACKEND") or "mock").strip().lower()
    if req == "mock":
        return "mock", None
    if req not in BACKENDS:
        return "mock", "invalid_backend"
    if not live_allowed():
        return "mock", "live_not_opted_in"
    return (req, None) if len(os.environ.get(ENV_KEY[req]) or "") >= 8 else ("mock", "credential_missing")


class Runner:
    """Tasinabilir agent: paket + persistent memory + CLI dongusu. Durum yalniz bellekte."""

    def __init__(self, memory=None, provider="mock"):
        self.backend, self.memory, self.package = scrub(provider or "mock"), memory, None
        self.history, self.route_info, self.last_status = [], None, "NOT_RUN"

    def load(self, package_path):
        try:
            with open(package_path, encoding="utf-8") as f:
                pkg = json.load(f)
        except (OSError, ValueError):
            self.last_status = "LOAD_FAILED"
            return None
        if [k for k in REQUIRED if k not in pkg] or not str(pkg.get("agent_id", "")).startswith("AGT-"):
            self.last_status = "SCHEMA_INVALID"
            return None
        self.package, mp = pkg, (pkg["memory_config"] or {}).get("path")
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
        # D-106: row'a backend + model beyani; mock/canli-degil -> CAPABILITY_GAP
        rt = ((self.package or {}).get("metadata") or {}).get("provider_routing") or {}
        backend, gap = resolve_backend(self.backend)
        binding = ("[CAPABILITY_GAP: %s]" % gap if gap else
                   ("[CAPABILITY_GAP: provider_routing_runtime]" if backend == "mock" else backend + "_runtime"))
        return {"selected": rt.get("default", "unknown"), "fallback": list(rt.get("fallback") or []),
                "backend": backend, "model": model_name(backend), "binding": binding}

    def _outbound(self, text, genis=True):
        # D-261: giden metin maskelenir; sistem metni dar (sema ornegi bozulmaz); e-posta yalniz pii_redaction isterse
        s = mask_secrets(scrub(text)) if genis else scrub(text)
        return mask_email(s) if ((self.package or {}).get("privacy_contract") or {}).get("pii_redaction") else s

    def _call(self, backend, user_message):
        # G5: anahtar yalniz env; argv/log/trace/row'a yazilmaz
        key = os.environ.get(ENV_KEY[backend]) or ""
        if len(key) < 8:
            return {"ok": False, "error": "NO_CREDENTIAL"}
        env, default = ENV_BASE[backend]
        body = json.dumps({"model": model_name(backend), "messages": [
            {"role": "system", "content": self._outbound(self.context(), genis=False)}, {"role": "user", "content": self._outbound(user_message)}]}).encode("utf-8")
        for attempt in (0, 1):
            req = urllib.request.Request((os.environ.get(env) or default).rstrip("/") + "/chat/completions", data=body,
                                         headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                choice = data["choices"][0]
                return {"ok": True, "text": scrub(choice["message"]["content"]),
                        "finish_reason": choice.get("finish_reason")}
            except urllib.error.HTTPError as e:
                if e.code not in RETRY_CODES or attempt:  # bootcamp: yalniz 429/504, tek retry
                    return {"ok": False, "error": "HTTP_%d" % e.code}
                time.sleep(RETRY_BACKOFF)
            except Exception as e:  # timeout/URLError -> infra_fail (D-105 taxonomisi)
                return {"ok": False, "error": type(e).__name__}
        return {"ok": False, "error": "RETRY_EXHAUSTED"}

    def output_contract(self):
        # Anahtar yoksa eski davranis (geriye uyumlu); varsa yalniz schema objesi kabul, null dahil fail-closed.
        pkg = self.package or {}
        if "output_contract" not in pkg:
            return None
        return pkg["output_contract"] if isinstance(pkg["output_contract"], dict) else {"schema": None}

    def validate_output(self, res):
        c = self.output_contract()
        if c is None:
            return None
        if not isinstance(c.get("schema"), dict):
            return {"ok": False, "layer": 2, "action": "reject", "value": None,
                    "issues": [issue("$.output_contract", "schema_type", "output_contract.schema obje olmali")]}
        return validate_response(res.get("text"), c["schema"], finish_reason=res.get("finish_reason"))

    def _max_attempts(self):
        try:
            n = int((self.output_contract() or {}).get("max_attempts", 2))
        except (TypeError, ValueError):
            n = 2
        return max(1, min(2, n))

    def _validated_call(self, backend, user_message):
        # output_contract yoksa eski tek cagri; varsa en cok 1 onarim (brief R6), ham invalid cikti dondurulmez.
        res, validation, attempt = self._call(backend, user_message), None, 1
        if not res["ok"]:
            return res
        validation = res["validation"] = self.validate_output(res)
        if validation is None or validation["ok"]:
            return res
        while repair_decision(validation, attempt, self._max_attempts()) == "repair":
            prompt = (str(user_message) + "\n\nOnceki model ciktisi gecersiz. Yalniz sozlesmeye uyan JSON uret. Hatalar: "
                      + error_message(validation["issues"]))
            attempt += 1
            res = self._call(backend, prompt)
            if not res["ok"]:
                return res
            validation = res["validation"] = self.validate_output(res)
            if validation["ok"]:
                return res
        res["invalid_output"] = True
        return res

    def model_call(self, user_message):
        # mock deterministik; canli hata -> infra_fail + mock fallback (exit degismez)
        self.route_info = r = self.route()
        if r["backend"] == "mock":
            tools = ", ".join(self.package.get("tools") or []) or "yok"
            return {"ok": True, "fallback": False, "text": "[MOCK:%s] soru alindi. tools=[%s]. Kanit yok; iddia uretilmedi." % (r["selected"], tools)}
        res = self._validated_call(r["backend"], user_message)
        if res["ok"] and not res.get("invalid_output"):
            out = {"ok": True, "fallback": False, "text": res["text"]}
            if res.get("validation"):
                out["validation"] = res["validation"]
            return out
        if res["ok"]:
            v = dict(res.get("validation") or {}); v["value"] = None; res["validation"] = v
            return {"ok": True, "fallback": True, "invalid_output": True, "validation": v,
                    "text": "[FALLBACK:invalid_output] %s ciktisi sozlesmeyi saglamadi (%s). Kanit yok; iddia uretilmedi."
                            % (r["backend"], error_message(v.get("issues") or []))}
        return {"ok": True, "fallback": True, "infra_fail": res["error"],
                "text": "[FALLBACK:mock] %s infra_fail (%s). Kanit yok; iddia uretilmedi." % (r["backend"], res["error"])}

    def say(self, user_message):
        # tek tur: model yaniti -> guardrail -> (gerekirse) red -> gecmis + route row
        r = self.model_call(user_message)
        hits = guardrail_check(r["text"], self.package)
        if hits and r.get("validation"):
            v = dict(r["validation"])
            v["value"] = None
            r["validation"] = v
        out = r["text"] if not hits else "[GUARDRAIL_BLOCKED: %s] yanit gosterilmedi." % ",".join(hits)
        row = {"user": user_message, "assistant": out, "violations": hits,
               "route": self.route_info, "fallback": bool(r.get("fallback"))}
        for key in ("infra_fail", "validation", "invalid_output"):
            if key in r:
                row[key] = r[key]
        self.history.append(row)
        self.last_status = "BLOCKED" if hits else "ANSWERED"
        result = {"ok": True, "error": None, "text": out, "violations": hits,
                  "route": self.route_info, "fallback": bool(r.get("fallback"))}
        for key in ("infra_fail", "validation", "invalid_output"):
            if key in r:
                result[key] = r[key]
        return result

    def _msgs(self, initial, inputs):
        # sira: initial + inputs, tukenince stdin; exit/EOF'ta sessizce biter
        queue = ([initial] if initial else []) + list(inputs or [])
        while True:
            try:
                msg = queue.pop(0) if queue else input("Sen> ").strip()
            except (EOFError, KeyboardInterrupt, IndexError):
                return
            if msg.strip().lower() in EXIT:
                return
            if msg.strip():
                yield msg

    def run(self, package, initial_message=None, inputs=None):
        # conversation dondurur; inputs verilmezse stdin (exit'e kadar)
        if isinstance(package, dict):
            self.package, self.last_status = package, "LOADED"
        elif package is not None and self.load(package) is None:
            return {"ok": False, "error": self.last_status, "turns": [], "history": []}
        if self.package is None:
            return {"ok": False, "error": "NO_PACKAGE", "turns": [], "history": []}
        turns = []
        for msg in self._msgs(initial_message, inputs):
            turns.append(self.say(msg))
            print("Agent> " + turns[-1]["text"])
        return {"ok": bool(turns) and all(t["ok"] for t in turns), "error": None, "turns": turns, "history": self.history}


def main(argv):
    if "--self-test" in argv:  # testler ayri dosyada; komut ayni kalir
        try:
            from test_agent_runner import self_test
        except ImportError:
            from tools.test_agent_runner import self_test
        return self_test()
    if "--fleet-demo" in argv:  # D-109: tek task'li mock coordinator kosumu
        try:
            from fleet import fleet_demo
        except ImportError:
            from tools.fleet import fleet_demo
        print(json.dumps({"fleet_ozeti": fleet_demo()}, ensure_ascii=False))
        return 0
    args, backend = list(argv), None
    if "--backend" in args:
        i = args.index("--backend")
        if i + 1 >= len(args):
            print("[BLOCKED] --backend degeri yok")
            return 2
        backend = scrub(args[i + 1])  # argv scrub: anahtar ekrana basilmaz
        del args[i:i + 2]
    if len(args) >= 2 and args[0] == "--run":
        r = Runner(provider=backend or os.environ.get("AGENT_OS_BACKEND", "mock"))
        pkg = r.load(args[1])
        if pkg is None:
            print("[BLOCKED] " + r.last_status)
            return 1
        print("Agent: " + pkg["ui_config"].get("welcome_message", ""))
        print("Route: " + json.dumps(r.route(), ensure_ascii=False))
        res = r.run(pkg)
        print(json.dumps({"turns": len(res["turns"]), "ok": res["ok"]}, ensure_ascii=False))
        return 0 if res["ok"] else 1
    print("kullanim: python tools/agent_runner.py --self-test | --fleet-demo | [--backend mock|respan|deep] --run <agent_package.json>")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
