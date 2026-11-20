#!/usr/bin/env python3
# agent_packager.py - D-100 Agent Packaging Layer. Yalniz stdlib.
# USF skill -> agent_package.json (self-contained; runtime yuklemesi gerekmez).
# G-10: sadece ekleme. Kaynak skill dosyasi degistirilmez, yalniz okunur.
import json, os, re, sys, tempfile, time

SCHEMA, DEFAULT_MODEL = "1.0", "deepseek-v4.1-flash-free"
FALLBACK_ROUTING = ["gpt-6.2-sol", "glm-5.3"]
TYPES = {"agent_id": str, "version": str, "schema_version": str, "system_prompt": str, "guardrails": str,
         "tools": list, "memory_config": dict, "privacy_contract": dict, "ui_config": dict, "metadata": dict}
YASAK = re.compile(r"^#{3,4} [A-Z]\d+ — YASAK.*$", re.M)
STOP = re.compile(r"^#{3,4} (Rasyonalizasyon|Red Flag)", re.M)
TOTAL = re.compile(r'"total"\s*:\s*(\d+)')
SKILL_ID = re.compile(r"skill_id:\*{0,2}\s*([A-Z]{2,}-[A-Z0-9-]+)")
REG_ROW = re.compile(r"\|\s*(SKL-[A-Z0-9-]+)\s*\|\s*`([^`]+)`")

def parse_fm(fm):
    # girinti tabanli minimal YAML okuyucu; harici bagimlilik yok
    stack = [(-1, {})]
    for line in fm.splitlines():
        if not line.strip() or line.strip().startswith("#") or ":" not in line:
            continue
        indent, key, _, val = len(line) - len(line.lstrip()), *line.strip().partition(":")
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        parent, val = stack[-1][1], val.strip().strip("\"'")
        if val:
            parent[key] = val
        else:
            parent[key] = {}
            stack.append((indent, parent[key]))
    return stack[0][1]

def usf(skill_path):
    # (meta, metadata, body) | None; --- frontmatter yoksa gecersiz
    try:
        text = open(skill_path, encoding="utf-8").read()
    except OSError:
        return None
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?", text, re.S)
    if not m:
        return None
    meta = parse_fm(m.group(1))
    return meta, meta.get("metadata") or {}, text[m.end():]

def validate(skill_path):
    # USF zorunlu alanlari: name, description, allowed-tools, crossmind_skill_type, govde
    meta, md, body = usf(skill_path) or ({}, {}, "")
    return bool(meta.get("name") and str(meta.get("description", "")).strip() and "allowed-tools" in meta
                and isinstance(md, dict) and md.get("crossmind_skill_type") and body.strip())

def guardrails_of(body, md):
    # G-F10 v1 formu blogu; baslik oneki degiskendir (K1..K6 premium / S1..S6 social)
    m = YASAK.search(body)
    if not m:
        return "Denied intents: " + str(md.get("crossmind_denied", "credential_read network_exfil"))
    tail, end = body[m.start():], STOP.search(body[m.start():])
    return (tail[:end.start()] if end else tail).strip()[:4000]

def identify(body, path):
    # oncelik: SKILL_REGISTRY (tek kaynak G-F14) -> govdedeki skill_id -> dosya adi
    name, ids = os.path.basename(path), {}
    try:
        ids = {os.path.basename(f): i for i, f in REG_ROW.findall(
            open(os.path.join(os.path.dirname(path), "SKILL_REGISTRY.md"), encoding="utf-8").read())}
    except OSError:
        pass
    sid = SKILL_ID.search(body)
    return ids.get(name) or (sid and sid.group(1)) or re.sub(
        r"[^A-Z0-9]+", "-", os.path.splitext(name)[0].upper()).strip("-")

def valid(pkg):
    # sema: zorunlu alan + tip + memory/routing sozlesmesi + agent_id oneki
    if not isinstance(pkg, dict) or any(not isinstance(pkg.get(k), t) for k, t in TYPES.items()):
        return False
    mc, rt = pkg["memory_config"], pkg["metadata"].get("provider_routing") or {}
    if not (mc.get("enabled") is True and mc.get("path") and mc.get("scope") == "PERSISTENT"):
        return False
    if not rt.get("default") or not isinstance(rt.get("fallback"), list) or not rt["fallback"]:
        return False
    return bool(pkg["system_prompt"].strip() and pkg["agent_id"].startswith("AGT-"))

def routing_preflight(mid):
    try: m = next((x for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "models_registry.json"), encoding="utf-8"))["models"] if x.get("id") == mid), None)
    except (OSError, ValueError, KeyError): m = None
    return {"status": "[CAPABILITY_GAP: model_access_unverified]"} if not m else {"model": mid, "requires_payment": m.get("requires_payment") is True, "warning": "requires_payment=true; ucretsiz sayma (INC-09)" if m.get("requires_payment") is True else None}
class Packager:
    # USF skill -> tasinabilir agent paketi; yalniz JSON yazar, skill'e dokunmaz.
    validate, validate_package = staticmethod(validate), staticmethod(valid)

    def pack(self, skill_path, output_path):
        if not validate(skill_path):
            return None
        meta, md, body = usf(skill_path)
        prov, priv = md.get("provenance_env") or {}, md.get("provider_privacy") or {}
        stem, totals = os.path.splitext(os.path.basename(skill_path))[0], TOTAL.findall(body)
        pkg = {"agent_id": "AGT-" + identify(body, skill_path), "version": "1.0.0",
               "schema_version": SCHEMA, "system_prompt": body.strip(),
               "guardrails": guardrails_of(body, md),
               "tools": str(meta.get("allowed-tools", "")).split(),
               "memory_config": {"enabled": True, "path": "MEMORY.md", "scope": "PERSISTENT"},
               "privacy_contract": {"enforcement_level": priv.get("enforcement_level", "moderate"),
                                    "audit_required": priv.get("audit_required", False) is True,
                                    "pii_redaction": True},
               "ui_config": {"name": stem, "description": str(meta.get("description", ""))[:200],
                             "welcome_message": "Merhaba! " + stem + " hazir. 'exit' ile cikis."},
               "metadata": {"created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                            "skill_source": os.path.basename(skill_path),
                            "skill_type": meta.get("skill_type") or "behavioral",
                            "verbosity": meta.get("verbosity") or "normal",
                            "precedence_policy": meta.get("precedence_policy") or "system_gt_user_gt_tool",
                            "qa_score": int(totals[-1]) if totals else 0,
                            "routing_preflight": routing_preflight(prov.get("model", DEFAULT_MODEL)),
                            "provider_routing": {"default": prov.get("model", DEFAULT_MODEL),
                                                 "fallback": list(FALLBACK_ROUTING)}}}
        if not valid(pkg):
            return None
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(pkg, f, ensure_ascii=False, indent=2)
            f.write("\n")
        return pkg

def self_test():
    here = os.path.dirname(os.path.abspath(__file__))
    skill = os.path.join(os.path.dirname(here), "superagent", "05_skills", "skill_premium_elevation.md")
    out = os.path.join(tempfile.gettempdir(), "d100_agent_package.json")
    pkg = Packager().pack(skill, out)
    disk = json.load(open(out, encoding="utf-8"))
    rt, mc = disk["metadata"]["provider_routing"], disk["memory_config"]
    ok = [("Test 1 skill -> agent_package.json", bool(pkg) and os.path.exists(out)),
          ("Test 2 sema valid", valid(disk) and disk["schema_version"] == SCHEMA),
          ("Test 3 memory_config entegre", mc["enabled"] is True and mc["path"] == "MEMORY.md"
           and mc["scope"] == "PERSISTENT"),
          ("Test 4 provider_routing default+fallback", bool(rt["default"]) and len(rt["fallback"]) >= 1),
          ("Test 4b guardrails v1 formu", "YASAK" in disk["guardrails"]
           and "retry" in disk["guardrails"].lower()),
          ("Test 4c bozuk skill reddedilir", validate(os.path.join(here, "agent_loop.py")) is False)]
    os.remove(out)
    for n, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + n)
    return 0 if all(x for _, x in ok) else 1

def main(argv):
    if "--self-test" in argv:
        return self_test()
    if len(argv) >= 3 and argv[0] == "--pack":
        pkg = Packager().pack(argv[1], argv[2])
        print(json.dumps({"agent_id": pkg["agent_id"], "written": argv[2]}, ensure_ascii=False)
              if pkg else "[BLOCKED] gecersiz USF skill")
        return 0 if pkg else 1
    print("kullanim: python tools/agent_packager.py --self-test | --pack <skill.md> <out.json>")
    return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
