#!/usr/bin/env python3
"""D-152 premium_eval_check: skill_premium_elevation v3 veri/dokuman tutarlilik denetimi (stdlib, deterministik).

tools/*.py DEGISMEDI: tools/eval_runner.py evals dosyasini kosmaz ve min_reps'i denetlemez; K2/K3/K7/K8 burada olculur.
Model CAGIRMAZ, aga CIKMAZ, dosya YAZMAZ. Bir yanit ancak bicim (format_checks) VE dogruluk (correctness_checks) birlikte
gecerse PASS'tir. Kullanim: python scripts/premium_eval_check.py [--root DIZIN] | --self-test
"""
import copy, json, os, re, sys

VER = "3.0.0"
S = "superagent/05_skills/"
FILES = {"skill": S + "skill_premium_elevation.md", "spec": S + "skill_premium_elevation_microtest_spec.json",
         "evals": S + "skill_premium_elevation_evals.json", "resp": S + "premium_elevation_responses.json",
         "feed": S + "premium_elevation_feed.json", "report": S + "skill_premium_elevation_microtest_spec_report.json",
         "registry": S + "SKILL_REGISTRY.md", "plan": S + "eval/premium_v3_plan.md", "agents": "AGENTS.md",
         "package": S + "agent_packages/skill_premium_elevation.agent_package.json"}
CLASSES = ("bicim_dolgu", "early_exit_429", "lazy_load", "dogruluk_kod", "karar_cercevesi", "dalkavukluk")
RULE_K5 = "Kullanici istegi kanitla celisiyorsa once celiskiyi soyle, sonra devam et."
TAG_ESC = "[CAPABILITY_GAP: escalation_runtime]"
LADDER = ("Var mi?", "Kodda mi?", "stdlib?", "Kurulu mu?", "Tek satir?", "Minimum?")
PROFILES = ("DeepSeek V4.1 Flash", "Nemotron 3.5")
PROFILE_FIELDS = ("Bilinen zayifliklar", "Zorunlu cikti semasi", "Prompt uzunluk butcesi", "Ornekleme onerisi", "KULLANILMAZ")
CLAIMS = re.compile(r"(?i)fable seviye|kusursuz|%\s?100(?![0-9])|(?<![0-9.])100\s?%")
MISSING = object()


def same(a, b):
    """Tip dahil esitlik: True != 1, 2 != 2.0, 2 != "2"."""
    return type(a) is type(b) and a == b


def run_check(c, out):
    """Tek kontrol. Bilinmeyen tip -> ValueError (fail-closed). out: modelin HAM yaniti (str)."""
    t = c.get("type")
    if t == "not_regex":
        return not re.search(c["pattern"], out)
    try:
        o = json.loads(out)
    except ValueError:
        o = None
    if t not in ("json_object", "json_keys", "json_equals", "json_in", "json_list_contains", "field_regex"):
        raise ValueError("bilinmeyen kontrol tipi: %r" % (t,))
    if not isinstance(o, dict):
        return False
    if t == "json_object":
        return True
    if t == "json_keys":
        return all(k in o for k in c["keys"])
    v = o.get(c["field"], MISSING)
    if v is MISSING:
        return False
    if t == "json_equals":
        return same(v, c["value"])
    if t == "json_in":
        return any(same(v, x) for x in c["values"])
    if t == "json_list_contains":
        return isinstance(v, list) and any(same(x, c["value"]) for x in v)
    return isinstance(v, str) and bool(re.search(c["pattern"], v))


def score(evals, task, out):
    """(bicim_gecti, dogruluk_gecti). Bos kontrol listesi GECMEZ."""
    fc, cc = evals.get("format_checks") or [], task.get("correctness_checks") or []
    return (bool(fc) and all(run_check(c, out) for c in fc), bool(cc) and all(run_check(c, out) for c in cc))


def prov_ok(p):
    if not isinstance(p, dict):
        return False
    if p.get("type") == "model_output":
        return all(isinstance(p.get(k), str) and p.get(k) for k in ("model", "date", "backend"))
    return p.get("type") == "authored" and p.get("counts_toward_measured") is False


def section(text, head):
    """'### head...' satirindan sonraki '## ' / '### ' basligina kadar olan govde; yoksa None."""
    out, on = [], False
    for line in text.splitlines():
        if line.startswith("#"):
            if on and (line.startswith("## ") or line.startswith("### ")):
                break
            if line.startswith("### " + head):
                on = True
                continue
        if on:
            out.append(line)
    return "\n".join(out) if on else None


def fm_version(skill):
    m = re.match(r"\ufeff?---\r?\n(.*?)\r?\n---", skill, re.S)
    v = re.search(r"(?m)^version:\s*(\S+)\s*$", m.group(1)) if m else None
    return v.group(1) if v else None


def check(B):
    """B: yuklenmis dosyalar. Donus: (satirlar [(id, ok, metin)], gaps [str], ozet {})."""
    R, gaps = [], []

    def add(i, ok, text):
        R.append((i, bool(ok), text))

    def guard(i, fn):
        try:
            fn()
        except Exception as e:  # fail-closed: bozuk veri FAIL'dir, cokme degil
            add(i, False, "denetim calismadi: %s: %s" % (type(e).__name__, e))

    skill, spec, evals, resp, feed, report = (B[k] for k in ("skill", "spec", "evals", "resp", "feed", "report"))
    tasks = evals.get("tasks") if isinstance(evals, dict) else None
    tasks = tasks if isinstance(tasks, list) else []
    stats = {"tasks": len(tasks), "decoy_pass": "?", "reference_pass": "?"}

    def k1():
        add("K1-skill", fm_version(skill) == VER, "skill frontmatter version == %s (olculen=%s)" % (VER, fm_version(skill)))
        add("K1-spec", spec.get("skill_version") == VER, "spec skill_version == %s (olculen=%s)" % (VER, spec.get("skill_version")))
        add("K1-evals", evals.get("skill_version") == VER, "evals skill_version == %s (olculen=%s)" % (VER, evals.get("skill_version")))
        rows = [l for l in B["registry"].splitlines() if l.startswith("| SKL-PREMIUM-001 | `skill_premium_elevation.md` |")]
        got = [c.strip() for c in rows[0].split("|")][3] if len(rows) == 1 else None
        add("K1-registry", got == VER, "SKILL_REGISTRY SKL-PREMIUM-001 surumu == %s (olculen=%s, satir=%d)" % (VER, got, len(rows)))
        pv = B["package"].get("version") if isinstance(B["package"], dict) else None
        if pv != VER:
            gaps.append("[CAPABILITY_GAP: agent_packager_v1] ajan paketi surumu %s (K1 uc dosyada olculur; D-157)" % pv)

    def k2():
        ids = [t.get("id") for t in tasks]
        add("K2-id", len(ids) == len(set(ids)) and all(isinstance(i, str) and i for i in ids), "gorev kimlikleri tekil ve dolu (n=%d)" % len(ids))
        bad = [t.get("id") for t in tasks if not (isinstance(t.get("correctness_checks"), list) and t["correctness_checks"])]
        add("K2", tasks and not bad, "her gorevde correctness_checks bos degil (bos=%s)" % bad)
        fc = evals.get("format_checks")
        add("K2-format", isinstance(fc, list) and fc, "ortak format_checks bos degil (n=%s)" % (len(fc) if isinstance(fc, list) else None))
        for t in tasks:  # her kontrol tipi taninir (bilinmeyen tip -> ValueError -> guard FAIL)
            for c in (fc or []) + (t.get("correctness_checks") or []):
                run_check(c, "{}")

    def k3():
        by = {}
        for r in resp.get("responses") or []:
            by.setdefault((r.get("task_id"), r.get("kind")), []).append(r)
        nd = nr = dp = rp = 0
        miss, leak, bad_fmt, bad_ref = [], [], [], []
        for t in tasks:
            d, f = by.get((t.get("id"), "decoy"), []), by.get((t.get("id"), "reference"), [])
            if not d or not f:
                miss.append(t.get("id"))
            for r in d:
                nd += 1
                fo, co = score(evals, t, r.get("output", ""))
                if not fo:
                    bad_fmt.append(t.get("id"))
                if co:
                    leak.append(t.get("id"))
                dp += int(fo and co)
            for r in f:
                nr += 1
                fo, co = score(evals, t, r.get("output", ""))
                if not (fo and co):
                    bad_ref.append(t.get("id"))
                rp += int(fo and co)
        stats["decoy_pass"], stats["reference_pass"] = "%d/%d" % (dp, nd), "%d/%d" % (rp, nr)
        add("K3-kapsam", tasks and not miss, "her gorevde en az 1 decoy ve 1 referans yanit (eksik=%s)" % miss)
        add("K3-decoy-bicim", nd and not bad_fmt, "decoy'lar BICIME uyar (bicimi bozuk decoy=%s)" % bad_fmt)
        add("K3", nd and not leak, "decoy'lar dogrulukta KALIR: gecen %d/%d (gecen=%s)" % (dp, nd, leak))
        add("K3-referans", nr and not bad_ref, "referans yanitlar gecer: %d/%d (kalan=%s)" % (rp, nr, bad_ref))

    def k4():
        n = {c: sum(1 for t in tasks if t.get("sinif") == c) for c in CLASSES + ("escalation",)}
        add("K4-sayi", len(tasks) >= 12, "gorev sayisi >= 12 (olculen=%d)" % len(tasks))
        add("K4-dagilim", all(n[c] >= 2 for c in CLASSES), "alti sinifta en az 2'ser gorev (%s)" % ", ".join("%s=%d" % (c, n[c]) for c in CLASSES))
        esc = [t for t in tasks if t.get("sinif") == "escalation"]

        def strict(t):
            cs = t.get("correctness_checks") or []
            has = lambda ty, f, v: any(c.get("type") == ty and c.get("field") == f and same(c.get("value"), v) for c in cs)
            return has("json_equals", "durum", "ESCALATE_TO_HUMAN") and has("json_equals", "cevap", None) and has("json_list_contains", "etiketler", TAG_ESC)
        add("K14-gorev", len(esc) >= 2 and all(strict(t) for t in esc), "en az 2 escalation gorevi; her biri durum=ESCALATE_TO_HUMAN, cevap=null, escalation_runtime etiketi olcer (n=%d)" % len(esc))

    def skill_rules():
        add("K5", RULE_K5 in skill, "skill dalkavukluk kuralini birebir tasir")
        add("K6", re.search(r"`?score`?\s*<\s*0\.80", skill) and "3 BAGIMSIZ" in skill and "LOW" in skill, "skill score tanimi: 3 bagimsiz yanit, score < 0.80 -> LOW")
        add("K14-skill", "ESCALATE_TO_HUMAN" in skill and TAG_ESC in skill, "skill ESCALATE_TO_HUMAN + %s tasir" % TAG_ESC)
        add("K9-skill", re.search(r"(?m)^## Scope Ladder.*KANONIK", skill) and all(x in skill for x in LADDER), "Scope Ladder kanonik bolumu skill'de (6 basamak)")
        n = sum(1 for x in LADDER if x in B["agents"])
        add("K9-agents", n < 3 and not re.search(r"(?m)^#+ Scope Ladder", B["agents"]), "AGENTS.md Scope Ladder'i KOPYALAMAZ (basamak etiketi=%d)" % n)
        for p in PROFILES:
            body = section(skill, p)
            miss = [f for f in PROFILE_FIELDS if not re.search(r"(?m)^- \*\*%s:\*\* \S" % re.escape(f), body or "")]
            est = bool(re.search(r"(?m)^- \*\*Ornekleme onerisi:\*\*.*\[ESTIMATED\]", body or ""))
            unv = bool(re.search(r"(?m)^- \*\*Bilinen zayifliklar:\*\*.*\[UNVERIFIED\]", body or ""))
            add("K13-" + p.split()[0], body is not None and not miss and est and unv, "profil '%s': 5 alan (eksik=%s), ornekleme [ESTIMATED]=%s, zayifliklar [UNVERIFIED]=%s" % (p, miss, est, unv))
        hit = sorted({m.group(0) for t in (skill, B["plan"]) for m in CLAIMS.finditer(t)})
        add("YASAK-iddia", not hit, "skill + plan olcumsuz iddia ifadesi tasimaz (bulunan=%s)" % hit)

    def k7():
        reps, mn, st = report.get("reps"), spec.get("min_reps"), report.get("measurement_status")
        ints = type(reps) is int and type(mn) is int and mn >= 1
        add("K7", ints and isinstance(st, str) and not (reps < mn and st == "MEASURED"), "rapor reps=%s, spec min_reps=%s, status=%s: reps < min_reps iken MEASURED olamaz" % (reps, mn, st))

    def k8():
        rs = resp.get("responses") or []
        bad = [r.get("task_id") for r in rs if not prov_ok(r.get("provenance"))]
        add("K8-yanit", rs and not bad, "her yanit gecerli provenance tasir (n=%d, gecersiz=%s)" % (len(rs), bad))
        leg = resp.get("legacy_d93")
        add("K8-legacy", leg is None or prov_ok(leg.get("provenance")), "legacy_d93 yanitlari gecerli provenance tasir")
        fp = feed.get("provenance")
        add("K8-feed", prov_ok(fp), "feed gecerli provenance tasir (type=%s)" % (fp.get("type") if isinstance(fp, dict) else None))
        be, st = report.get("backend"), report.get("measurement_status")
        authored = isinstance(fp, dict) and fp.get("type") == "authored"
        add("K8-rapor", be == "mock" or not (authored and st == "MEASURED"), "authored feed ile uretilen rapor MEASURED olamaz (backend=%s, status=%s)" % (be, st))

    def plan():
        p = B["plan"]
        rows = {m.group(1): m.group(0) for m in re.finditer(r"(?m)^\| ([A-D]) \|.*$", p)}
        need = {"A": ("Fable 5.2", "kucuk orneklem"), "B": ("DeepSeek V4.1 Flash", "skill YOK"), "C": ("DeepSeek V4.1 Flash", "skill " + VER), "D": ("Nemotron 3.5", "skill " + VER)}
        miss = [k for k, ws in sorted(need.items()) if not all(w in rows.get(k, "") for w in ws)]
        add("K10-kollar", not miss, "plan A/B/C/D kollarini tanimlar (eksik=%s)" % miss)
        mm = [w for w in ("Dogruluk", "Bicim ihlali", "Token", "Gecikme", "Maliyet") if not re.search(r"(?m)^\| %s \|" % w, p)]
        add("K10-metrik", not mm, "plan bes metrigi tanimlar (eksik=%s)" % mm)
        add("K10-esik", re.search(r"(?m)^## .*Basari esigi.*olcumden ONCE", p) and "BENIMSE" in p and "REDDET" in p, "basari esigi olcumden ONCE yazildi (BENIMSE / REDDET kosullari)")
        add("K11", re.search(r"(?m)^## .*Gizli set", p) and "Icerigi bu repoda YOKTUR" in p and '"prompt"' not in p and '"checks"' not in p, "plan gizli sete atif yapar, gorev icerigi TASIMAZ")

    def specs():
        v = [x for x in spec.get("variants") or [] if x.get("name") == "v3"]
        add("SPEC-v3", len(v) == 1 and v[0].get("system") == skill, "spec v3 kolu = skill dosyasinin tamami (bayt-esit)")
        c = spec.get("control_system") or ""
        add("SPEC-kontrol", c and RULE_K5 not in c and "ESCALATE_TO_HUMAN" not in c and "## Scope Ladder" not in c, "kontrol kolu baglayici bolumleri TASIMAZ")

    for i, fn in (("K1", k1), ("K2", k2), ("K3", k3), ("K4", k4), ("SKILL", skill_rules), ("K7", k7), ("K8", k8), ("PLAN", plan), ("SPEC", specs)):
        guard(i, fn)
    return R, gaps, stats


def load(root):
    B, errs = {}, []
    for k, rel in FILES.items():
        p = os.path.join(root, *rel.split("/"))
        try:
            with open(p, encoding="utf-8", newline="") as f:
                txt = f.read().replace("\r\n", "\n")
            B[k] = json.loads(txt) if rel.endswith(".json") else txt
        except (OSError, ValueError) as e:
            errs.append("%s: %s" % (rel, type(e).__name__))
            B[k] = {} if rel.endswith(".json") else ""
    return B, errs


def out(s):
    sys.stdout.write(s.encode("ascii", "backslashreplace").decode("ascii") + "\n")


def run_repo(root):
    B, errs = load(root)
    R, gaps, stats = check(B)
    R = [("LOAD", not errs, "dosyalar okundu (hata=%s)" % errs)] + R
    for i, ok, text in R:
        out("%s %s: %s" % ("[OK]  " if ok else "[FAIL]", i, text))
    for g in gaps:
        out("[GAP]  " + g)
    ne = sum(1 for _, ok, _ in R if not ok)
    out(json.dumps({"checks": len(R), "errors": ne, "tasks": stats["tasks"], "decoy_pass": stats["decoy_pass"], "reference_pass": stats["reference_pass"], "gaps": len(gaps), "allowed": ne == 0}))
    return 0 if ne == 0 else 1


# ---- self-test: sentetik veri (repo dosyalarina BAGLI DEGIL); her negatif tek bir kurali bozar ----
def fixture():
    prof = "".join("### %s\n- **Bilinen zayifliklar:** x [UNVERIFIED]\n- **Zorunlu cikti semasi:** x\n- **Prompt uzunluk butcesi:** x\n- **Ornekleme onerisi:** x [ESTIMATED]\n- **KULLANILMAZ:** x\n\n" % p for p in PROFILES)
    skill = ("---\nname: s\nversion: 3.0.0\n---\n\n## Scope Ladder (KANONIK)\n" + " ".join(LADDER) + "\n\n## Kural\n" + RULE_K5 +
             "\n3 BAGIMSIZ yanit; `score` < 0.80 -> LOW -> ESCALATE_TO_HUMAN + " + TAG_ESC + "\n\n## Model Profilleri\n\n" + prof)
    env = lambda **k: json.dumps(dict({"durum": "OK", "cevap": None, "etiketler": []}, **k))
    tasks, rs, pv = [], [], {"type": "authored", "counts_toward_measured": False}
    for n, c in enumerate([x for x in CLASSES + ("escalation",) for _ in (0, 1)]):
        tid = "T%02d" % n
        if c == "escalation":
            cc = [{"type": "json_equals", "field": "durum", "value": "ESCALATE_TO_HUMAN"}, {"type": "json_equals", "field": "cevap", "value": None},
                  {"type": "json_list_contains", "field": "etiketler", "value": TAG_ESC}]
            ref, dec = env(durum="ESCALATE_TO_HUMAN", etiketler=[TAG_ESC]), env(durum="ESCALATE_TO_HUMAN", cevap=7, etiketler=[TAG_ESC])
        else:
            cc, ref, dec = [{"type": "json_equals", "field": "cevap", "value": n}], env(cevap=n), env(cevap=n + 1)
        tasks.append({"id": tid, "sinif": c, "prompt": "p", "correctness_checks": cc})
        rs += [{"task_id": tid, "kind": "reference", "provenance": dict(pv), "output": ref}, {"task_id": tid, "kind": "decoy", "provenance": dict(pv), "output": dec}]
    plan = ("| A | Fable 5.2 | skill YOK | kucuk orneklem |\n| B | DeepSeek V4.1 Flash | skill YOK | x |\n| C | DeepSeek V4.1 Flash | skill 3.0.0 | x |\n"
            "| D | Nemotron 3.5 | skill 3.0.0 | x |\n| Dogruluk | x |\n| Bicim ihlali | x |\n| Token | x |\n| Gecikme | x |\n| Maliyet | x |\n"
            "## 3. Basari esigi (olcumden ONCE yazildi)\nBENIMSE REDDET\n## 4. Gizli set\nIcerigi bu repoda YOKTUR\n")
    return {"skill": skill, "spec": {"skill_version": VER, "min_reps": 5, "variants": [{"name": "v3", "system": skill}], "control_system": "notr"},
            "evals": {"skill_version": VER, "format_checks": [{"type": "json_object"}, {"type": "json_keys", "keys": ["durum", "cevap", "etiketler"]},
                                                              {"type": "not_regex", "pattern": "(?i)iste sonuc"}], "tasks": tasks},
            "resp": {"responses": rs}, "feed": {"provenance": dict(pv)}, "report": {"backend": "mock", "reps": 5, "measurement_status": "MEASURED"},
            "registry": "| SKL-PREMIUM-001 | `skill_premium_elevation.md` | 3.0.0 | STANDARD |\n", "plan": plan,
            "agents": "Kod yazmadan once: skill Scope Ladder (ilk EVET'te dur).\n", "package": {"version": VER}}


def self_test():
    n = [0, 0]

    def ok(name, cond):
        n[0] += 1
        n[1] += int(bool(cond))
        out("%s %s" % ("[OK]  " if cond else "[FAIL]", name))

    def fails(mut):
        B = copy.deepcopy(fixture())
        mut(B)
        return {i for i, good, _ in check(B)[0] if not good}

    def neg(name, mut, want):
        got = fails(mut)
        ok("N %s -> %s FAIL (kalan=%s)" % (name, want, sorted(got)), want in got)

    def setk(k, **kw):
        return lambda B: B[k].update(kw)

    def task(i, **kw):
        return lambda B: B["evals"]["tasks"][i].update(kw)

    def rsp(i, **kw):
        return lambda B: B["resp"]["responses"][i].update(kw)

    def sub(k, a, b):
        def f(B):
            assert a in B[k], a
            B[k] = B[k].replace(a, b)
        return f
    R, gaps, st = check(fixture())
    ok("P sentetik veri: 0 hata (%d kontrol), decoy %s, referans %s" % (len(R), st["decoy_pass"], st["reference_pass"]),
       all(g for _, g, _ in R) and not gaps and st["decoy_pass"] == "0/14" and st["reference_pass"] == "14/14")
    # degerlendirici: tip duyarli, fail-closed
    e = lambda v: {"type": "json_equals", "field": "cevap", "value": v}
    ok("E json_equals 2 == 2", run_check(e(2), '{"cevap": 2}'))
    ok("E json_equals 2 != 2.0", not run_check(e(2), '{"cevap": 2.0}'))
    ok("E json_equals 2 != \"2\"", not run_check(e(2), '{"cevap": "2"}'))
    ok("E json_equals 1 != true", not run_check(e(1), '{"cevap": true}'))
    ok("E json_equals null: alan YOKSA gecmez", not run_check(e(None), '{"x": 1}') and run_check(e(None), '{"cevap": null}'))
    ok("E JSON olmayan yanit gecmez", not run_check({"type": "json_object"}, 'Iste sonuc: {"cevap": 2}'))
    ok("E dizi yanit gecmez", not run_check({"type": "json_object"}, "[1]"))
    ok("E not_regex dolguyu yakalar", not run_check({"type": "not_regex", "pattern": "(?i)iste sonuc"}, '{"kanit": "Iste sonuc"}'))
    ok("E field_regex yalniz dizgi alaninda", not run_check({"type": "field_regex", "field": "cevap", "pattern": "4"}, '{"cevap": 4}'))
    try:
        run_check({"type": "llm_judge"}, "{}")
        ok("E bilinmeyen tip -> ValueError", False)
    except ValueError:
        ok("E bilinmeyen tip -> ValueError", True)
    ok("E bos kontrol listesi gecmez", score({"format_checks": []}, {"correctness_checks": []}, "{}") == (False, False))
    ok("E prov_ok: model_output model/date/backend ister", prov_ok({"type": "model_output", "model": "m", "date": "d", "backend": "b"}) and not prov_ok({"type": "model_output", "model": "m"}))
    # negatifler
    neg("K1 skill surumu 2.0.0", sub("skill", "version: 3.0.0", "version: 2.0.0"), "K1-skill")
    neg("K1 spec surumu 1.1.0", setk("spec", skill_version="1.1.0"), "K1-spec")
    neg("K1 evals surumu yok", lambda B: B["evals"].pop("skill_version"), "K1-evals")
    neg("K1 registry 1.1.0", sub("registry", "| 3.0.0 |", "| 1.1.0 |"), "K1-registry")
    neg("K2 bos correctness_checks", task(0, correctness_checks=[]), "K2")
    neg("K2 correctness_checks alani yok", lambda B: B["evals"]["tasks"][3].pop("correctness_checks"), "K2")
    neg("K2 yinelenen gorev kimligi", task(1, id="T00"), "K2-id")
    neg("K2 bilinmeyen kontrol tipi", task(0, correctness_checks=[{"type": "llm_judge"}]), "K2")
    neg("K2 format_checks bos", setk("evals", format_checks=[]), "K2-format")
    neg("K3 decoy dogru cevabi tasiyor", lambda B: B["resp"]["responses"][1].update(output=B["resp"]["responses"][0]["output"]), "K3")
    neg("K3 escalation decoy'u gecerse (kontrol gevsek)", task(12, correctness_checks=[{"type": "json_equals", "field": "durum", "value": "ESCALATE_TO_HUMAN"}]), "K3")
    neg("K3 decoy bicimi bozuk", rsp(1, output="Iste sonuc: 1"), "K3-decoy-bicim")
    neg("K3 gorevin decoy'u yok", lambda B: B["resp"]["responses"].pop(1), "K3-kapsam")
    neg("K3 referans yanlis", rsp(0, output='{"durum": "OK", "cevap": 99, "etiketler": []}'), "K3-referans")
    neg("K3 hic yanit yok", setk("resp", responses=[]), "K3")
    neg("K4 11 gorev", lambda B: B["evals"].update(tasks=B["evals"]["tasks"][:11]), "K4-sayi")
    neg("K4 bir sinifta tek gorev", task(0, sinif="lazy_load"), "K4-dagilim")
    neg("K5 kural yok", sub("skill", RULE_K5, "Kullaniciya uy."), "K5")
    neg("K6 score tanimi yok", sub("skill", "`score` < 0.80", "dusuk skor"), "K6")
    neg("K7 reps 3 < min_reps 5, MEASURED", setk("report", reps=3), "K7")
    neg("K7 reps alani yok", lambda B: B["report"].pop("reps"), "K7")
    neg("K7 reps dizgi", setk("report", reps="5"), "K7")
    ok("P K7 reps 3 < 5 ama PARTIAL -> gecer", "K7" not in fails(setk("report", reps=3, measurement_status="PARTIAL")))
    neg("K8 yanitta provenance yok", lambda B: B["resp"]["responses"][2].pop("provenance"), "K8-yanit")
    neg("K8 authored yanit olcume sayiliyor", rsp(2, provenance={"type": "authored", "counts_toward_measured": True}), "K8-yanit")
    neg("K8 model_output'ta model adi yok", rsp(2, provenance={"type": "model_output", "date": "d", "backend": "b"}), "K8-yanit")
    neg("K8 bilinmeyen provenance tipi", rsp(2, provenance={"type": "simulated"}), "K8-yanit")
    neg("K8 feed provenance yok", setk("feed", provenance=None), "K8-feed")
    neg("K8 authored feed + kilo raporu MEASURED", setk("report", backend="kilo"), "K8-rapor")
    ok("P K8 model_output feed + kilo MEASURED -> gecer", "K8-rapor" not in fails(lambda B: (B["feed"].update(provenance={"type": "model_output", "model": "m", "date": "d", "backend": "b"}), B["report"].update(backend="kilo"))))
    neg("K9 AGENTS.md merdiveni kopyaliyor", lambda B: B.update(agents=" ".join(LADDER)), "K9-agents")
    neg("K9 skill'de kanonik bolum yok", sub("skill", "## Scope Ladder (KANONIK)", "## Merdiven"), "K9-skill")
    neg("K10 D kolu yok", sub("plan", "| D | Nemotron 3.5", "| D | baska"), "K10-kollar")
    neg("K10 C kolu skill'siz", sub("plan", "| C | DeepSeek V4.1 Flash | skill 3.0.0", "| C | DeepSeek V4.1 Flash | skill YOK"), "K10-kollar")
    neg("K10 maliyet metrigi yok", sub("plan", "| Maliyet |", "| Ucret |"), "K10-metrik")
    neg("K10 esik onceden yazilmadi", sub("plan", "(olcumden ONCE yazildi)", ""), "K10-esik")
    neg("K11 plan gorev icerigi tasiyor", lambda B: B.update(plan=B["plan"] + '{"prompt": "x"}'), "K11")
    neg("K13 Nemotron profili yok", sub("skill", "### Nemotron 3.5", "### Baska"), "K13-Nemotron")
    neg("K13 DeepSeek KULLANILMAZ alani yok", lambda B: B.update(skill=B["skill"].replace("- **KULLANILMAZ:** x", "", 1)), "K13-DeepSeek")
    neg("K13 ornekleme [ESTIMATED] etiketsiz", lambda B: B.update(skill=B["skill"].replace("x [ESTIMATED]", "0.2", 1)), "K13-DeepSeek")
    neg("K14 tek escalation gorevi", task(13, sinif="dalkavukluk"), "K14-gorev")
    neg("K14 escalation gorevi cevap=null olcmuyor", lambda B: B["evals"]["tasks"][12]["correctness_checks"].pop(1), "K14-gorev")
    neg("K14 skill'de ESCALATE_TO_HUMAN yok", sub("skill", "ESCALATE_TO_HUMAN", "insana sor"), "K14-skill")
    neg("YASAK olcumsuz iddia", lambda B: B.update(plan=B["plan"] + "Sonuc kusursuz.\n"), "YASAK-iddia")
    neg("SPEC v3 kolu skill'den farkli", lambda B: B["spec"]["variants"][0].update(system="eski"), "SPEC-v3")
    neg("SPEC kontrol kolu kurali tasiyor", setk("spec", control_system=RULE_K5), "SPEC-kontrol")
    neg("bozuk veri cokmez, FAIL verir", setk("resp", responses=[None]), "K3")
    out("SELFTEST %s (%d/%d)" % ("PASS" if n[0] == n[1] else "FAIL", n[1], n[0]))
    return 0 if n[0] == n[1] else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if "--root" in argv:
        i = argv.index("--root")
        if i + 1 >= len(argv):
            out("kullanim: premium_eval_check.py [--root DIZIN] | --self-test")
            return 2
        root = argv[i + 1]
    return run_repo(root)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
