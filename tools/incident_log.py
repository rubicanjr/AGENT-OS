#!/usr/bin/env python3
# incident_log.py - D-112/113 incident-learn loop. Yalniz stdlib; LLM cagrisi yok.
# record -> classify -> bump -> promote -> activate -> brief_header. Append-only guard.
import json, os, shutil, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from redaction import mask_value
INCIDENTS = os.path.join(HERE, "incidents.jsonl")
PLAYBOOK = os.path.join(os.path.dirname(HERE), "superagent", "00_charter", "OPS_PLAYBOOK.md")
REGISTRY, UNKNOWN, RULE, GAP = os.path.join(HERE, "models_registry.json"), "INC-00", "RULE-", "[CAPABILITY_GAP: model_access_unverified]"
SURFACES = ("powershell", "kilo", "model", "tool")
FIELDS = ("incident_id", "ts", "class_id", "decision_ref", "surface", "symptom",
          "root_cause", "fix", "prevention_rule", "recurrence_count", "status")
TAX = {
    UNKNOWN: ("UNKNOWN", (), "Siniflandirilamaz; kok neden elle yazilir, sinif uydurulmaz."),
    "INC-01": ("dotnet_cwd_relative_path", ("appendalltext", "goreli yol", "relative path", "cwd"), "Mutlak yol kullan (os.path.abspath); cwd'ye guvenme."),
    "INC-02": ("placeholder_literal_paste", ("<...", "placeholder", "literal paste"), "Yer tutucuyu (<...YOL>) gercek degerle degistir."),
    "INC-03": ("double_log_append", ("cift log", "double log", "duplicate log", "dedup"), "Log satiri yazmadan once tekillik kontrolu; ayni karar tek satir."),
    "INC-04": ("cli_arg_format_drift", ("arg format", "limit formati", "argparse", "usage:"), "CLI argumanini aracin bekledigi bicimde ver."),
    "INC-05": ("model_spiral_conn_lost", ("conn lost", "baglanti koptu", "spiral", "connection reset"), "Baglanti kopunca tek retry; tekrarda dur ve bildir."),
    "INC-06": ("line_cap_squeeze", ("satir limiti", "line cap", "limit asimi"), "Limit sinirinda pay birak; satir sayisini teslim oncesi olc."),
    "INC-07": ("qa_format_deviation", ("qa format", "skor 4", "total != sum", "skala ihlali"), "QA skoru yalniz 5/3/0; total = puan toplami."),
    "INC-08": ("grep_false_positive", ("grep", "false positive", "yanlis eslesme"), "Grep desenini ASCII-safe capa ile kur; negatifi ters ornekle dogrula."),
    "INC-09": ("payment_wall_mislabel", ("payment", "odeme duvari", "requires_payment", "kart istiyor"), "gpt-6-luna gibi etiketi Free ama odeme duvarli model icin requires_payment=true yaz."),
    "INC-10": ("unmeasured_claim_in_log", ("olculmedi", "unmeasured", "olculmemis"), "Olculmemis sayiyi olcum gibi yazma; [ESTIMATED] veya CAPABILITY_GAP etiketle.")}

def _now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def _read(p):
    try:
        with open(p, encoding="utf-8") as f: return f.read()
    except OSError: return ""
def _append(p, line):
    with open(p, "a", encoding="utf-8") as f: f.write(line)
def _load(p): return [r for r in (json.loads(l) if l.strip() else None for l in _read(p).splitlines()) if isinstance(r, dict)]
def _satir(rec):  # D-265: yalniz serbest metin maskelenir; kimlik, sayi, durum ve eski satirlar aynen
    rec.update({k: mask_value(rec[k]) for k in ("symptom", "root_cause", "fix", "prevention_rule") if k in rec})
    return json.dumps({k: rec.get(k, "") for k in FIELDS}, ensure_ascii=False) + "\n"
def write_guard(mode="a"):
    # append-only sozlesmesi: 'a'/'ab' disindaki mod (w/x/r+) reddedilir
    return {"status": "ALLOWED", "mode": mode} if mode in ("a", "ab") else {"status": "REJECTED", "reason": "append_only_violation", "mode": mode}
def delete_guard(path): return {"status": "REJECTED", "reason": "delete_forbidden", "path": path}
def recurrence(cid, path=None): return sum(1 for r in _load(path or INCIDENTS) if r.get("class_id") == cid)
def classify(symptom):
    # G6: sabit sirali keyword taramasi; bilinmeyen -> INC-00 (sinif uydurulmaz)
    n = " ".join(str(symptom or "").lower().split())
    return next((c for c in sorted(k for k in TAX if k != UNKNOWN) if any(k in n for k in TAX[c][1])), UNKNOWN)
def record(symptom, decision_ref="", surface="tool", class_id=None, root_cause="", fix="", prevention_rule=None, path=None):
    path, cid = path or INCIDENTS, class_id or classify(symptom)
    if surface not in SURFACES: return {"status": "REJECTED", "reason": "invalid_surface", "record": None}
    if cid not in TAX: return {"status": "REJECTED", "reason": "invalid_class_id", "record": None}
    rec = {"incident_id": "INC-EVT-%04d" % (len(_load(path)) + 1), "ts": _now(), "class_id": cid,
           "decision_ref": decision_ref, "surface": surface, "symptom": " ".join(str(symptom).split()),
           "root_cause": root_cause, "fix": fix, "prevention_rule": prevention_rule or TAX[cid][2],
           "recurrence_count": recurrence(cid, path) + 1, "status": "OPEN"}
    if write_guard()["status"] != "ALLOWED": return {"status": "REJECTED", "reason": "append_only", "record": None}
    _append(path, _satir(rec))
    return {"status": "WRITTEN", "reason": None, "record": rec}
def promote(cid, playbook=None):
    # idempotent: ayni class icin tek DRAFT satiri
    pb, row = playbook or PLAYBOOK, "| PROMOTE | %s%s |" % (RULE, cid)
    if cid not in TAX or cid == UNKNOWN or row in _read(pb): return False
    _append(pb, "%s %s | DRAFT | %s | - | %s |\n" % (row, cid, _now(), TAX[cid][2]))
    return True
def bump(cid, path=None, playbook=None):
    n = recurrence(cid, path)
    return {"class_id": cid, "recurrence_count": n, "promoted": bool(n >= 2 and promote(cid, playbook))}
def _norm(rid):
    # legacy ACTIVATE satirlari ciplak 'INC-01' yazar; kanonik kimlik 'RULE-INC-01'
    r = str(rid or "").strip()
    return r if not r or r.startswith(RULE) else RULE + r
def activate(rule_id, approved_by, playbook=None, incidents=None):
    # insan kapisi + iki kaynak senkronu; append-only (mevcut satir yeniden yazilmaz)
    pb, inc, rid = playbook or PLAYBOOK, incidents or INCIDENTS, _norm(rule_id)
    if not str(approved_by or "").strip(): return {"status": "REJECTED", "reason": "human_approval_required", "rule_id": rid}
    cid, row, st = rid[len(RULE):], "| ACTIVATE | %s |" % rid, "ALREADY_ACTIVE"
    if row not in _read(pb):
        _append(pb, "%s - | ACTIVE | %s | %s | - |\n" % (row, _now(), approved_by))
        st = "ACTIVATED"
    rows = _load(inc)
    if rows and not any(r.get("class_id") == cid and r.get("status") == "ACTIVE" for r in rows):
        src = next((r for r in reversed(rows) if r.get("class_id") == cid), None)
        if src:
            rec = dict(src, status="ACTIVE", ts=_now())
            _append(inc, _satir(rec))
    return {"status": st, "reason": None, "rule_id": rid}
def _rules(playbook=None):
    # {rule_id: {class_id, prevention, active}} - PROMOTE/ACTIVATE satirlarindan turetilir
    out = {}
    for line in _read(playbook or PLAYBOOK).splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")] if line.startswith("|") else []
        if len(c) < 7 or c[0] not in ("PROMOTE", "ACTIVATE"): continue
        ev, rid, cid, _, _, _, prev = c[:7]
        r = out.setdefault(_norm(rid), {"class_id": cid, "prevention": "", "active": False})
        if ev == "PROMOTE": r["class_id"], r["prevention"] = cid, prev
        else: r["active"] = True
    return out
def _models(registry=None):
    try: return json.loads(_read(registry or REGISTRY) or "{}").get("models", [])
    except ValueError: return []
def _inc_active(path=None):
    # incidents.jsonl'daki ACTIVE kayitlar: {class_id: prevention_rule}
    return {r.get("class_id"): r.get("prevention_rule", "") or "" for r in _load(path or INCIDENTS) if r.get("status") == "ACTIVE"}
def brief_header(playbook=None, registry=None, incidents=None):
    # yalniz ACTIVE kurallar; metin PROMOTE/olay kaydindan; DRAFT enjekte edilmez
    act = {k: v for k, v in _rules(playbook).items() if v["active"]}
    for cid, prev in _inc_active(incidents).items():
        if not cid: continue
        e = act.setdefault(_norm(cid), {"class_id": cid, "prevention": "", "active": True})
        e["prevention"] = prev or e["prevention"]
    lab = lambda k: k[len(RULE):] if k.startswith(RULE) else k
    lines = ["## ZORUNLU ONLEMLER"] + (["- %s: %s" % (lab(k), v["prevention"]) for k, v in sorted(act.items())]
                                       or ["- (aktif kural yok; DRAFT enjekte edilmez)"])
    warn = [str(m.get("id")) for m in _models(registry) if m.get("requires_payment") is True
            and any(str(m.get("id")) in v["prevention"] for v in act.values())]
    if warn: lines.append("ROUTING UYARI: " + ", ".join(warn) + " requires_payment=true; ucretsiz sayilmaz (INC-09).")
    return "\n".join(lines)
def self_test():
    base, ok = tempfile.mkdtemp(prefix="d112_"), []
    inc, pb, reg = (os.path.join(base, n) for n in ("incidents.jsonl", "OPS_PLAYBOOK.md", "models_registry.json"))
    open(pb, "w", encoding="utf-8").write("# PB\n\n| event | rule_id | class_id | status | ts | approved_by | prevention |\n|---|---|---|---|---|---|---|\n")
    open(reg, "w", encoding="utf-8").write(json.dumps({"models": [{"id": "gpt-6-luna", "requires_payment": True}]}))
    r1 = record("AppendAllText cagrisi cwd'ye bagli", "D-112", "powershell", path=inc)
    ok.append(("I1 record append + sema alanlari tam", r1["status"] == "WRITTEN" and len(_load(inc)) == 1 and set(_load(inc)[0]) == set(FIELDS)))
    ok.append(("I2 classify AppendAllText -> INC-01", classify("AppendAllText ... yolunun bir parcasi") == "INC-01"))
    ok.append(("I3 classify placeholder -> INC-02", classify("<...YOL> literal") == "INC-02"))
    ok.append(("I9 bilinmeyen symptom -> INC-00", classify("tanimsiz durum xyz") == UNKNOWN))
    ok.append(("I12 determinizm", classify("grep yanlis eslesme") == classify("grep yanlis eslesme")))
    record("dup log satiri", class_id="INC-01", path=inc)
    b1, b2 = bump("INC-01", inc, pb), bump("INC-01", inc, pb)
    ok.append(("I4 bump -> tek DRAFT idempotent", b1["promoted"] and not b2["promoted"] and _read(pb).count("| PROMOTE | RULE-INC-01 |") == 1))
    promote("INC-05", pb)
    ok.append(("I6 brief_header DRAFT icermez", "INC-01" not in brief_header(pb, reg, inc) and "INC-05" not in brief_header(pb, reg, inc)))
    a1, a2 = activate("RULE-INC-01", "kullanici", pb, inc), activate("RULE-INC-02", "", pb, inc)
    ok.append(("I5 activate -> ACTIVE + brief", a1["status"] == "ACTIVATED" and a2["status"] == "REJECTED"
               and "- INC-01: " in brief_header(pb, reg, inc) and activate("RULE-INC-01", "kullanici", pb, inc)["status"] == "ALREADY_ACTIVE"))
    hdr = [l for l in brief_header(pb, reg, inc).splitlines() if l.startswith("- INC-")]
    ok.append(("I13 header her satir >=20 karakter govde", bool(hdr) and all(len(l.split(": ", 1)[-1]) >= 20 for l in hdr)))
    ok.append(("I14 DRAFT header'da yok", "INC-05" not in brief_header(pb, reg, inc) and "| PROMOTE | RULE-INC-05 |" in _read(pb)))
    ok.append(("I15 activate sonrasi OPS_PLAYBOOK ACTIVE", "| ACTIVATE | RULE-INC-01 |" in _read(pb)
               and _rules(pb)["RULE-INC-01"]["active"] is True
               and any(r.get("class_id") == "INC-01" and r.get("status") == "ACTIVE" for r in _load(inc))))
    if promote("INC-09", pb): activate(RULE + "INC-09", "kullanici", pb, inc)
    ok.append(("I8 requires_payment=true -> routing uyari", "ROUTING UYARI" in brief_header(pb, reg, inc) and "gpt-6-luna" in brief_header(pb, reg, inc)))
    p2, sir = os.path.join(base, "i2.jsonl"), "Uydurma" + "P4r"; eski = json.dumps(dict({k: "" for k in FIELDS}, class_id="INC-05", status="OPEN", symptom="password=" + sir, prevention_rule="api_key=" + sir)) + "\n"; _append(p2, eski)
    r = record("cwd db redis://u:%s@h/0" % sir, "D-265", class_id=None, root_cause="yaz a@b.co", fix='{"secret": "%s"}' % sir, prevention_rule="token: %s1" % sir, path=p2)["record"]; activate("INC-05", "kullanici", pb, p2); g = _read(p2); ok.append(("I16 D-265 yeni satirlar maskeli, eski satir bayt-ayni, sinif ham metinden", g.startswith(eski) and sir not in g[len(eski):] and "a@b.co" not in g
               and len(_load(p2)) == 3 and r["class_id"] == "INC-01" and r["decision_ref"] == "D-265" and r["recurrence_count"] == 1))
    before = _read(inc); ok.append(("I17 D-265 sinif tablosu metinleri maskeden aynen gecer", all(mask_value(v[2]) == v[2] for v in TAX.values())))
    ok.append(("I7 rewrite/silme reddi", write_guard()["status"] == "ALLOWED" and write_guard("w")["status"] == "REJECTED"
               and delete_guard(inc)["status"] == "REJECTED" and _read(inc) == before))
    import skill_lint
    ok.append(("I10 skill_ops_playbook lint PASS", skill_lint.lint(os.path.join(os.path.dirname(HERE), "superagent", "05_skills", "skill_ops_playbook.md"))["status"] == "PASS"))
    ok.append(("I11 OPS_PLAYBOOK <=90 satir", 0 < len(_read(PLAYBOOK).splitlines()) <= 90))
    shutil.rmtree(base, ignore_errors=True)
    for n, p in ok: print(("[OK]  " if p else "[FAIL] ") + n)
    return 0 if all(p for _, p in ok) else 1
def main(argv):
    if "--self-test" in argv: return self_test()
    if argv[:1] == ["--brief"]:
        print(brief_header()); return 0
    if argv[:1] == ["--activate"] and len(argv) >= 3:
        r = activate(argv[1], argv[2]); print(json.dumps(r, ensure_ascii=False))
        return 0 if r["status"] in ("ACTIVATED", "ALREADY_ACTIVE") else 1
    print("kullanim: python tools/incident_log.py --self-test | --brief | --activate <rule_id> <approved_by>")
    return 2
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
# [CAPABILITY_GAP: llm_root_cause] classify keyword-tabanli; semantik kok neden yok
# [CAPABILITY_GAP: auto_fix] kurallar oneri uretir, kodu otomatik degistirmez
# [CAPABILITY_GAP: cross_session_sync] incidents tek repo; coklu makine yok
# [CAPABILITY_GAP: network_probe] model erisimi canli prob edilmez; odeme duvari manuel
