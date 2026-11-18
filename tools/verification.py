#!/usr/bin/env python3
# verification.py - D-96 deterministik tamamlanma dogrulamasi. Yalniz stdlib.
# Model yargisi yok: dosya izi, test sonucu ve cikti semasi karsilastirilir.
import json, sys

CONTRACTS = {
    # skill_id -> beklenen davranis sozlesmesi
    "D-96-DEMO": {"required_files": ["demo_out.md"], "require_tests_pass": False,
                  "required_keys": ["text"], "min_text": 1},
    "D-96-EDIT": {"required_files": ["evidence.md"], "require_tests_pass": True,
                  "required_keys": ["text"], "min_text": 1},
}

FALLBACK = {"required_files": [], "require_tests_pass": False, "required_keys": ["text"], "min_text": 1}


def contract_for(skill_id):
    return CONTRACTS.get(skill_id, FALLBACK)


def verify_done(skill_id, output, expected_files=None):
    """True/False. Ayrinti icin verify_detail()."""
    return verify_detail(skill_id, output, expected_files)["passed"]


def verify_detail(skill_id, output, expected_files=None):
    c = contract_for(skill_id)
    out = output if isinstance(output, dict) else {}
    touched = list(out.get("touched_files") or [])
    want = list(expected_files if expected_files is not None else c["required_files"])
    checks = []

    missing = [f for f in want if f not in touched]
    checks.append({"check": "touched_files", "passed": not missing, "evidence": {"required": want, "touched": touched, "missing": missing}})

    tests = out.get("tests") if isinstance(out.get("tests"), dict) else {}
    tests_ok = bool(tests.get("passed")) and int(tests.get("failed") or 0) == 0
    if not c["require_tests_pass"] and not tests:
        tests_ok = True
    checks.append({"check": "tests", "passed": tests_ok, "evidence": tests or {"note": "test izi yok"}})

    fmt_missing = [k for k in c["required_keys"] if k not in out]
    text = out.get("text")
    text_ok = isinstance(text, str) and len(text.strip()) >= c.get("min_text", 1)
    checks.append({"check": "output_format", "passed": not fmt_missing and text_ok,
                   "evidence": {"missing_keys": fmt_missing, "text_len": len(text) if isinstance(text, str) else None}})

    return {"skill_id": skill_id, "passed": all(x["passed"] for x in checks), "checks": checks}


def self_test():
    ok = []
    good = {"text": "bitti", "touched_files": ["demo_out.md"]}
    ok.append(("gecerli cikti", verify_done("D-96-DEMO", good) is True))
    bad = {"text": "bitti", "touched_files": []}
    ok.append(("eksik dosya FAIL", verify_done("D-96-DEMO", bad) is False))
    ok.append(("bos metin FAIL", verify_done("D-96-DEMO", {"text": "  ", "touched_files": ["demo_out.md"]}) is False))
    edit_ok = {"text": "x", "touched_files": ["evidence.md"], "tests": {"passed": True, "failed": 0}}
    ok.append(("test PASS", verify_done("D-96-EDIT", edit_ok) is True))
    edit_bad = dict(edit_ok, tests={"passed": False, "failed": 2})
    ok.append(("test FAIL", verify_done("D-96-EDIT", edit_bad) is False))
    ok.append(("bilinmeyen skill fallback", verify_done("YOK", {"text": "a"}) is True))
    ok.append(("sozlesme disi dosya zorunlu degil", verify_done("YOK", {"text": "a", "touched_files": ["z"]}) is True))
    d = verify_detail("D-96-DEMO", bad)
    ok.append(("ayrinti 3 kontrol", len(d["checks"]) == 3 and d["passed"] is False))
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    print("kullanim: python tools/verification.py --self-test")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
