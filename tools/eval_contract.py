#!/usr/bin/env python3
# eval_contract.py - D-105 EVAL OLCUM SOZLESMESI (orca measurement contract). Yalniz stdlib.
# Kural: bagimsiz oracle beyani, hazirlik-gecerlilik muhasebesi, gorev hatasi != altyapi hatasi,
# medyan yalniz tamamlananlardan, incomplete -> exit 3, kayitli seed'den deterministik arm rotasyonu.
import random, re, statistics, sys

DEFAULTS = {
    "oracle_independent": False,
    "prep_validity_accounting": "exclude_and_mark_incomplete",
    "rotation_seed": 0,
    "observer_span": "whole_trial",
    "retry_after_ambiguous_mutation": False,
}

# Beyan: gercek kosum yok; alanlar sozlesme duzeyinde tutulur (bkz. 00_charter/EVAL_CONTRACT.md)
CAPABILITY_GAPS = ["oracle_runtime", "prep_reset_nonce", "observer_runtime", "variance_metric_store"]

INFRA = re.compile(r"timeout|timed out|connection|connreset|refused|unreachable|socket|dns|network"
                   r"|credential|api.?key|unauthor|\bauth\b|rate.?limit|429|http\s*5\d\d", re.I)
TASK = re.compile(r"assert|oracle|mismatch|expect|verification_failed|contract|incorrect|invalid_output", re.I)

def validate_spec(spec):
    """Opsiyonel sozlesme alanlari + default'lar; eski spec'ler gecerli kalir (B24 kural 2)."""
    errs = [] if isinstance(spec, dict) else ["spec kok nesnesi obje degil"]
    base = spec if isinstance(spec, dict) else {}
    merged = {}
    for k, dv in DEFAULTS.items():
        v = base.get(k, dv)
        if type(v) is not type(dv):
            errs.append("%s tipi %s olmali" % (k, type(dv).__name__))
            v = dv
        merged[k] = v
    return {"ok": not errs, "errors": errs, "contract": merged}

def classify_failure(result_or_exc):
    """timeout/connection/credential -> infra_fail; assertion/oracle mismatch -> task_fail."""
    if isinstance(result_or_exc, BaseException):
        text = type(result_or_exc).__name__ + " " + str(result_or_exc)
    elif isinstance(result_or_exc, dict):
        if result_or_exc.get("oracle_match") is False or result_or_exc.get("assertion_failed") is True:
            return "task_fail"
        text = " ".join(str(result_or_exc.get(k) or "") for k in ("error", "exception", "reason"))
    else:
        text = str(result_or_exc)
    if INFRA.search(text):
        return "infra_fail"
    if TASK.search(text):
        return "task_fail"
    return "infra_fail"  # belirsiz hata benchmark sonucu sayilmaz; retry yok

def _row(r):
    prep = bool(r.get("prep_valid", True))
    cls = classify_failure(r) if (r.get("error") or r.get("exception")) else (
        "task_fail" if r.get("ok") is False else None)
    score = float(r.get("score", r.get("value", 1.0 if r.get("ok", True) else 0.0)))
    return {"arm": str(r.get("arm") or "ALL"), "prep": prep, "cls": cls, "score": score}

def aggregate(results):
    """Medyan yalniz tamamlanan gorev sonuclarindan; invalid_prep paydaya girmez."""
    rows = [_row(r) for r in (results or [])]
    invalid = [r for r in rows if not r["prep"]]
    infra = [r for r in rows if r["prep"] and r["cls"] == "infra_fail"]
    done = [r for r in rows if r["prep"] and r["cls"] != "infra_fail"]
    per = {}
    for r in done:
        per.setdefault(r["arm"], []).append(r["score"])
    med = {a: round(statistics.median(v), 6) for a, v in per.items()}
    incomplete = bool(invalid or infra)
    return {"medians_over_completed": med,
            "overall_median": round(statistics.median([r["score"] for r in done]), 6) if done else None,
            "completed_count": len(done), "invalid_prep_count": len(invalid),
            "infra_fail_count": len(infra),
            "task_fail_count": sum(1 for r in done if r["cls"] == "task_fail"),
            "incomplete": incomplete, "exit_code": 3 if incomplete else 0}

def rotation_order(arms, seed=0):
    """Ayni seed -> ayni sira; arm rotasyonu kayitli seed'den turetilir."""
    order = [a.get("name") if isinstance(a, dict) else a for a in arms]
    random.Random(seed).shuffle(order)
    return order

def self_test():
    ok, old = [], {"spec_id": "MT-OLD", "user_message": "s", "control_system": "c",
                   "variants": [{"name": "v1", "system": "x"}]}
    v = validate_spec(old)
    ok.append(("E1 eski spec -> validate PASS + default'lar", v["ok"] and v["contract"]["rotation_seed"] == 0
               and v["contract"]["observer_span"] == "whole_trial"))
    ok.append(("E2 oracle_independent=False raporda beyan", v["contract"]["oracle_independent"] is False
               and v["contract"]["prep_validity_accounting"] == "exclude_and_mark_incomplete"))
    ok.append(("E3 timeout -> infra_fail", classify_failure({"error": "TimeoutError"}) == "infra_fail"))
    ok.append(("E4 oracle mismatch -> task_fail", classify_failure({"error": "oracle mismatch"}) == "task_fail"))
    a5 = aggregate([{"arm": "v1", "ok": True, "score": 1.0},
                    {"arm": "v1", "ok": True, "score": 0.0, "prep_valid": False}])
    ok.append(("E5 invalid_prep=1 -> incomplete + exit 3", a5["invalid_prep_count"] == 1 and a5["incomplete"]
               and a5["exit_code"] == 3))
    a6 = aggregate([{"arm": "v1", "score": s} for s in (0.0, 1.0, 0.5)])
    ok.append(("E6 tum completed -> medyan dogru + exit 0", a6["overall_median"] == 0.5
               and a6["exit_code"] == 0 and a6["completed_count"] == 3))
    a7 = aggregate([{"arm": "v1", "score": 1.0}, {"arm": "v1", "error": "connection reset"}])
    ok.append(("E7 infra_fail=1 -> incomplete + exit 3", a7["infra_fail_count"] == 1 and a7["exit_code"] == 3))
    ok.append(("E8 ayni seed -> ayni sira", rotation_order(["CONTROL", "v1", "v2"], 7)
               == rotation_order(["CONTROL", "v1", "v2"], 7)))
    ok.append(("E9 retry_after_ambiguous_mutation default False",
               validate_spec({})["contract"]["retry_after_ambiguous_mutation"] is False))
    ok.append(("E10 invalid_prep paydaya katilmaz", a5["completed_count"] == 1
               and a5["medians_over_completed"] == {"v1": 1.0}))
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1

def main(argv):
    if "--self-test" in argv:
        return self_test()
    print("kullanim: python tools/eval_contract.py --self-test")
    return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv))
