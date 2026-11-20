#!/usr/bin/env python3
# skill_lint.py - D-104 sablon v2 lint + evals iskeleti. Yalniz stdlib; LLM cagrisi YASAK.
import json, os, re, sys, tempfile
REQ = ("name", "description", "version", "license", "skill_type")
TYPES, SECS = ("reference", "behavioral"), ("when to use", "verification", "deliverables")
PREC, MAXDESC, MAXFM = "system_gt_user_gt_tool", 280, 1024
TRIG = re.compile(r"should be used when|kullanılır", re.I)
FIELD = re.compile(r'^\s*(?:[-*]\s+\*{0,2}[A-Za-z_][\w /-]{0,40}\*{0,2}\s*:|"[\w-]+"\s*:|\{)', re.M)
SID = re.compile(r"skill_id:\*{0,2}\s*([A-Z]{2,}-[A-Z0-9-]+)")
FM = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n?", re.S)
def parse_fm(fm):
    # girinti tabanli minimal YAML okuyucu; harici bagimlilik yok
    st = [(-1, {})]
    for line in [l for l in fm.splitlines() if l.strip() and not l.strip().startswith("#") and ":" in l]:
        i, k, _, v = len(line) - len(line.lstrip()), *line.strip().partition(":")
        while len(st) > 1 and i <= st[-1][0]:
            st.pop()
        p, v = st[-1][1], v.strip().strip("\"'")
        p[k] = v or {}
        if not v:
            st.append((i, p[k]))
    return st[0][1]
def load(path):
    # (frontmatter metni, govde); frontmatter yoksa (None, dosya)
    t = open(path, encoding="utf-8").read()
    m = FM.match(t)
    return (m.group(1) if m else None), (t[m.end():] if m else t)
def sects(body):
    # "## " baslikli bolumler: {kucuk baslik: govde}
    out, cur = {}, None
    for line in body.splitlines():
        if line.startswith("## "):
            cur, out[cur if cur else ""] = line[3:].strip().lower(), ""
        elif cur:
            out[cur] += line + "\n"
    return {k: v for k, v in out.items() if k}
def lint(path):
    try:
        fm, body = load(path)
    except OSError as ex:
        return {"status": "FAIL", "errors": ["read: " + str(ex)], "warnings": []}
    if fm is None:
        return {"status": "FAIL", "errors": ["template_version=v1: frontmatter yok"], "warnings": []}
    meta, sec, e, w = parse_fm(fm), sects(body), [], []
    md = meta.get("metadata") if isinstance(meta.get("metadata"), dict) else {}
    if "skill_type" not in meta and any(str(k).startswith("crossmind_") for k in md):
        return {"status": "FAIL", "warnings": [], "errors": [
            "template_version=v1: legacy v1 skill (skill_type yok); migration ZORUNLU DEGIL"]}
    st, desc, nb = str(meta.get("skill_type", "")).strip(), str(meta.get("description", "")), len(fm.encode("utf-8"))
    e += ["missing frontmatter field: " + k for k in REQ if not str(meta.get(k, "")).strip()]
    e += ["skill_type enum disi: " + st] if st and st not in TYPES else []
    e += ["description %d > %d (sema butcesi)" % (len(desc), MAXDESC)] if len(desc) > MAXDESC else []
    e += ["frontmatter %d bayt > %d (sema butcesi)" % (nb, MAXFM)] if nb > MAXFM else []
    e += ["description tetikleme kalibi yok: 'should be used when' veya 'kullanılır'"] if st == "reference" and not TRIG.search(desc) else []
    p = str(meta.get("precedence_policy", "")).strip()
    e += ["precedence_policy gecersiz: " + p] if p and p != PREC else []
    w += ["precedence_policy yok: default " + PREC] if not p else []
    e += ["missing section: " + s.title() for s in SECS if s not in sec]
    e += ["deliverables: zorunlu alan semasi yok"] if "deliverables" in sec and not FIELD.search(sec["deliverables"]) else []
    return {"status": "FAIL" if e else "PASS", "errors": e, "warnings": w}
def _fields(block):
    # Deliverables blogundan zorunlu alan adlari (bullet / tablo / JSON anahtari)
    out = []
    for t in [l.strip().lstrip("-* ").strip().strip('"') for l in block.splitlines()]:
        k = t.split(":")[0].strip().strip('" ')
        if ":" in t and not t.startswith(("```", "#", "|", "{")) and re.match(r"^[A-Za-z_][\w /-]{0,40}$", k):
            out.append(k)
    return out
def evals_stub(path):
    # yalniz iskelet: kosum eval_runner'a aittir, burada cagrilmaz
    fm, body = load(path)
    meta, sec, sid, c = parse_fm(fm or ""), sects(body), SID.search(body), []
    c += [{"id": "D%d" % (i + 1), "source_section": "Deliverables", "assertion": "deliverable alani mevcut: " + f}
          for i, f in enumerate(_fields(sec.get("deliverables", "")))]
    for line in sec.get("verification", "").splitlines():
        t = re.sub(r"^\s*[-*]\s*(\[[ xX]\]\s*)?", "", line).strip()
        if t and not t.startswith("```"):
            c.append({"id": "V%d" % (len(c) + 1), "assertion": t, "source_section": "Verification"})
    return {"skill_id": sid.group(1) if sid else str(meta.get("name") or os.path.splitext(os.path.basename(path))[0]),
            "checks": c, "source_sections": ["Deliverables", "Verification"],
            "note": "iskelet; kosum yok (LLM cagrisi YASAK)"}
SCH = '```json\n{\n  "REQUIRED": {\n    "summary": "string"\n  }\n}\n```'
BODY = '\n# T\n\n## When to Use\nx\n\n## Deliverables\n' + SCH + '\n\n## Verification\n- [ ] v1\n'
LEGACY = '---\nname: legacy_skill\ndescription: "x"\nmetadata:\n  crossmind_skill_type: technique\n---\n\n# L\n'
TT = "This skill should be used when the user asks to audit a brief."
def mk(description=TT, body=BODY, **kw):
    # v2 fixture: kw alan override (None = alani yaz)
    m = dict({"name": "test_skill", "version": "1.0.0", "license": "internal", "skill_type": "reference",
              "precedence_policy": PREC, "verbosity": "concise"}, **kw)
    m["description"] = description
    return "---\n" + "".join('%s: "%s"\n' % (k, v) for k, v in m.items() if v is not None) + "---\n" + body
def self_test():
    tmp = tempfile.mkdtemp(prefix="skill_lint_")
    def run(text, n):
        p = os.path.join(tmp, n + ".md"); open(p, "w", encoding="utf-8").write(text); return p
    E = lambda t, n: " | ".join(lint(run(t, n))["errors"])
    P = lambda t, n: lint(run(t, n))["status"] == "PASS"
    R = [("L1 v2 reference -> PASS", P(mk(), "l1")),
         ("L2 v2 behavioral -> PASS", P(mk("Kisa yargi rehberi.", skill_type="behavioral"), "l2")),
         ("L3 tetikleme kalibi yok -> FAIL", "tetikleme" in E(mk("Audit a brief."), "l3")),
         ("L4 skill_type bozuk -> FAIL", "enum disi" in E(mk(skill_type="bogus"), "l4")),
         ("L5 When to Use eksik -> FAIL", "When To Use" in E(mk(body=BODY.replace("## When to Use\nx\n\n", "")), "l5")),
         ("L6 description 280+ -> FAIL", "description" in E(mk("x" * 300), "l6")),
         ("L7 frontmatter 1024+ -> FAIL", "frontmatter" in E(mk(platforms="y" * 1100), "l7")),
         ("L8 Deliverables semasiz -> FAIL", "deliverables" in E(mk(body=BODY.replace(SCH, "Yalniz metin.")), "l8")),
         ("L9 precedence_policy yanlis -> FAIL", "precedence_policy" in E(mk(precedence_policy="user_gt_system"), "l9")),
         ("L10 license eksik -> FAIL", "license" in E(mk(license=None), "l10")),
         ("L11 --evals-stub checks dolu", len(evals_stub(run(mk(), "l11"))["checks"]) > 0),
         ("L12 legacy v1 -> template_version=v1", "template_version=v1" in E(LEGACY, "l12"))]
    for n, p in R:
        print(("[OK]  " if p else "[FAIL] ") + n)
    return 0 if all(x for _, x in R) else 1
def main(argv):
    # stdout utf-8: Win cp1254 sema butcesi karakterlerini kodlayamaz
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not argv:
        print("kullanim: python tools/skill_lint.py <skill.md> | --evals-stub <skill.md> | --self-test")
        return 2
    if argv[0] == "--self-test":
        return self_test()
    if argv[0] == "--evals-stub" and len(argv) > 1:
        print(json.dumps(evals_stub(argv[1]), ensure_ascii=False, indent=2))
        return 0
    r = lint(argv[0])
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0 if r["status"] == "PASS" else 1
if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
# [CAPABILITY_GAP: skill_migration_runtime] legacy v1 skill'ler otomatik gocmez; manuel
