#!/usr/bin/env python3
# agent_packager.py - D-100 Agent Packaging Layer. Yalniz stdlib.
# USF skill -> agent_package.json (self-contained; runtime yuklemesi gerekmez).
# G-10: sadece ekleme. Kaynak skill dosyasi degistirilmez, yalniz okunur.
import hashlib, json, os, re, sys, tempfile, textwrap, time
from pathlib import Path

if __package__:
    from . import skill_lint
else:
    import skill_lint

SCHEMA, DEFAULT_MODEL = "1.0", "deepseek-v4.1-flash-free"
FALLBACK_ROUTING = ["gpt-6.2-sol", "glm-5.3"]
TYPES = {"agent_id": str, "version": str, "schema_version": str, "system_prompt": str, "guardrails": str,
         "tools": list, "memory_config": dict, "privacy_contract": dict, "ui_config": dict, "metadata": dict}
YASAK = re.compile(r"^#{3,4} [A-Z]\d+ — YASAK.*$", re.M)
STOP = re.compile(r"^#{3,4} (Rasyonalizasyon|Red Flag)", re.M)
TOTAL = re.compile(r'"total"\s*:\s*(\d+)')
SKILL_ID = re.compile(r"skill_id:\*{0,2}\s*([A-Z]{2,}-[A-Z0-9-]+)")
REG_ROW = re.compile(r"\|\s*(SKL-[A-Z0-9-]+)\s*\|\s*`([^`]+)`")

parse_fm = skill_lint.parse_fm

def parse_source(skill_path):
    # read_text normalizes CRLF so the source digest also works on Windows.
    try:
        text = Path(skill_path).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return None
    match = skill_lint.FM.match(text)
    if not match:
        return None
    frontmatter = textwrap.dedent("\n".join(
        line for line in match.group(1).splitlines() if not line.lstrip().startswith("#")))
    meta = parse_fm(frontmatter)
    if "skill_type" in meta and "version" in meta:
        versions = re.findall(r"^version:[ \t]*(.*)$", frontmatter, re.M)
        if len(versions) != 1:
            return None
        # Version is a single scalar. Strip only comments outside quotes.
        version = re.fullmatch(r"""(['"]?)([^\s#'"]+)\1(?:[ \t]+#.*)?""", versions[0].strip())
        if not version:
            return None
        meta["version"] = version.group(2)
    # The minimal parser maps both "" and unsupported block lists to {}.
    if "allowed-tools" in meta:
        # Girintili/ic ice ikinci bildirim de sayilir: tek ve ust duzey bildirim sart (D-216 inceleme O-2).
        declarations = re.findall(r"^([ \t]*)allowed-tools:[ \t]*(.*)$", frontmatter, re.M)
        if len(declarations) != 1 or declarations[0][0] or not declarations[0][1].strip():
            return None
        if declarations[0][1].strip() in ('""', "''", "[]"):
            meta["allowed-tools"] = ""
    md = meta.get("metadata", {})
    body = text[match.end():]
    return meta, md, body, hashlib.sha256(text.encode("utf-8")).hexdigest()

def usf(skill_path):
    source = parse_source(skill_path)
    return source[:3] if source else None

def read_skill(skill_path):
    source = parse_source(skill_path)
    if not source:
        return None
    meta, md, body, digest = source
    if not isinstance(md, dict) or not body.strip():
        return None
    if any(not isinstance(md.get(k, {}), dict) for k in ("provenance_env", "provider_privacy")):
        return None
    if "skill_type" in meta:
        if skill_lint.lint(skill_path)["status"] != "PASS":
            return None
        required = skill_lint.REQ
    else:
        legacy_type = md.get("crossmind_skill_type")
        if "allowed-tools" not in meta or not isinstance(legacy_type, str) or not legacy_type.strip():
            return None
        required = ("name", "description")
    if any(not isinstance(meta.get(k), str) or not meta[k].strip() for k in required):
        return None
    tools = meta.get("allowed-tools", "")
    if not isinstance(tools, str) or any(not re.fullmatch(r"[\w.-]+", t) for t in tools.split()):
        return None
    meta["allowed-tools"] = tools
    return meta, md, body, digest

def validate(skill_path):
    return read_skill(skill_path) is not None

def guardrails_of(body, md):
    # G-F10 v1 formu blogu; baslik oneki degiskendir (K1..K6 premium / S1..S6 social)
    m = YASAK.search(body)
    if not m:
        denied = "Denied intents: " + str(md.get("crossmind_denied", "credential_read network_exfil"))
        sections = skill_lint.sects(body)
        rules = [sections[k].strip() for k in ("5 mekanizma", "never-cut", "never-cut listesi")
                 if k in sections]
        return "\n\n".join([denied] + rules)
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
    if not isinstance(rt, dict) or not rt.get("default") or not isinstance(rt.get("fallback"), list) or not rt["fallback"]:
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
        skill = read_skill(skill_path)
        target = Path(output_path)
        if not skill or target.resolve() == Path(skill_path).resolve():
            return None
        meta, md, body, digest = skill
        prov, priv = md.get("provenance_env") or {}, md.get("provider_privacy") or {}
        stem, totals = os.path.splitext(os.path.basename(skill_path))[0], TOTAL.findall(body)
        version = meta["version"] if "skill_type" in meta else "1.0.0"
        pkg = {"agent_id": "AGT-" + identify(body, skill_path), "version": version,
               "schema_version": SCHEMA, "system_prompt": body.strip(),
               "guardrails": guardrails_of(body, md),
               "tools": meta["allowed-tools"].split(),
               "memory_config": {"enabled": True, "path": "MEMORY.md", "scope": "PERSISTENT"},
               "privacy_contract": {"enforcement_level": priv.get("enforcement_level", "moderate"),
                                    "audit_required": priv.get("audit_required", False) is True,
                                    "pii_redaction": True},
               "ui_config": {"name": stem, "description": str(meta.get("description", ""))[:200],
                             "welcome_message": "Merhaba! " + stem + " hazir. 'exit' ile cikis."},
               "metadata": {"created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                            "skill_source": os.path.basename(skill_path),
                            "source_sha256": digest,
                            "skill_type": meta.get("skill_type") or "behavioral",
                            "verbosity": meta.get("verbosity") or "normal",
                            "precedence_policy": meta.get("precedence_policy") or "system_gt_user_gt_tool",
                            "qa_score": int(totals[-1]) if totals else 0,
                            "routing_preflight": routing_preflight(prov.get("model", DEFAULT_MODEL)),
                            "provider_routing": {"default": prov.get("model", DEFAULT_MODEL),
                                                 "fallback": list(FALLBACK_ROUTING)}}}
        if not valid(pkg):
            return None
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as directory:
            staged = Path(directory) / "package.json"
            staged.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            staged.replace(target)
        return pkg

def matches_release(path, generated):
    try:
        release = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if not isinstance(release, dict) or not isinstance(release.get("metadata"), dict):
        return False
    stamp = release["metadata"].get("created_at")
    if not isinstance(stamp, str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", stamp):
        return False
    release["metadata"]["created_at"] = generated["metadata"]["created_at"]
    return json.dumps(release, sort_keys=True) == json.dumps(generated, sort_keys=True)

def self_test():
    with tempfile.TemporaryDirectory() as directory:
        return package_checks(Path(directory))

def package_checks(tmp):
    here = Path(__file__).resolve().parent
    skill = here.parent / "superagent/05_skills/skill_premium_elevation.md"
    release = skill.parent / "agent_packages" / (skill.stem + ".agent_package.json")
    out = tmp / "package.json"
    packager = Packager()
    pkg = packager.pack(skill, out)
    if not pkg or not out.is_file():
        print("[FAIL] skill -> agent_package.json")
        return 1
    disk = json.loads(out.read_text(encoding="utf-8"))
    current = skill.read_text(encoding="utf-8")
    rt, mc = disk["metadata"]["provider_routing"], disk["memory_config"]
    ok = [("Test 1 skill -> agent_package.json", bool(pkg) and os.path.exists(out)),
          ("Test 2 sema valid", valid(disk) and disk["schema_version"] == SCHEMA),
          ("Test 3 memory_config entegre", mc["enabled"] is True and mc["path"] == "MEMORY.md"
           and mc["scope"] == "PERSISTENT"),
          ("Test 4 provider_routing default+fallback", bool(rt["default"]) and len(rt["fallback"]) >= 1),
          ("Test 4b guardrails YASAK + retry", "YASAK" in disk["guardrails"]
           and "retry" in disk["guardrails"].lower()),
          ("Test 4c bozuk skill reddedilir", not validate(here / "agent_loop.py")),
          ("source body", disk["system_prompt"] == usf(skill)[2].strip()),
          ("source version", disk["version"] == usf(skill)[0]["version"]),
          ("source SHA256", disk["metadata"]["source_sha256"] == hashlib.sha256(current.encode("utf-8")).hexdigest()),
          ("no implicit tools", disk["tools"] == []),
          ("published package matches source", matches_release(release, disk)),
          ("stale package rejected", not matches_release(out, dict(disk, tools=["web_search"])))]
    legacy = tmp / "legacy.md"
    sample = ('---\nname: demo\ndescription: demo\nallowed-tools: "web_search web_extractor"\n'
              'metadata:\n  crossmind_skill_type: technique\n---\n'
              '### K1 — YASAK\nretry\n### Red Flag\nexample\n')
    legacy.write_text(sample, encoding="utf-8")
    old = packager.pack(legacy, out)
    ok.append(("legacy tools", old and old["tools"] == ["web_search", "web_extractor"]))
    ok.append(("legacy guardrails", old and old["guardrails"] == "### K1 — YASAK\nretry"))
    indented = textwrap.indent(sample.split("---")[1], "  ")
    legacy.write_text("---" + indented + "---\nexample", encoding="utf-8")
    aligned = packager.pack(legacy, out)
    ok.append(("indented tools", aligned and aligned["tools"] == ["web_search", "web_extractor"]))
    legacy.write_text(sample.replace("web_search web_extractor", ""), encoding="utf-8")
    empty = packager.pack(legacy, out)
    ok.append(("legacy empty tools", empty and empty["tools"] == []))
    legacy.write_text(sample.replace('"web_search web_extractor"', '\n  - web_search'), encoding="utf-8")
    ok.append(("unsupported block tools rejected", packager.pack(legacy, out) is None))
    legacy.write_text(sample.replace("metadata:", '  allowed-tools: "deploy_prod"\nmetadata:'), encoding="utf-8")
    ok.append(("hidden nested tools rejected", packager.pack(legacy, out) is None))
    previous = out.read_bytes()
    for field in ("allowed-tools", "crossmind_skill_type"):
        legacy.write_text(sample.replace(field, "missing"), encoding="utf-8")
        ok.append(("legacy requires " + field, packager.pack(legacy, out) is None))
    legacy.write_text(sample.replace("name:", "skill_type: unknown\nname:"), encoding="utf-8")
    ok.append(("invalid current type blocked", packager.pack(legacy, out) is None))
    ok.append(("failed pack preserves prior file", previous == out.read_bytes()))
    legacy.write_text(current.replace("\nlicense:", "\nmissing:", 1), encoding="utf-8")
    ok.append(("current requires license", not validate(legacy)))
    annotated = re.sub(r"^version:.*$", 'version: "3.1.0-rc.1" # semver', current, count=1, flags=re.M)
    legacy.write_text(annotated, encoding="utf-8")
    versioned = packager.pack(legacy, out)
    ok.append(("version without comment", versioned and versioned["version"] == "3.1.0-rc.1"))
    rules = guardrails_of("## Never-Cut Listesi\nretain this rule\n## Next\nexample", {})
    ok.append(("Never-Cut Listesi", "retain this rule" in rules and "example" not in rules))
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
