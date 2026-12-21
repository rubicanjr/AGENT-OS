"""D-228: workflow action pin denetimi — tum dis `uses:` referanslari 40-hex SHA olmali.
Tag/branch pin'leri compile-time startup_failure uretir (repo actions politikasi) ve kayan referans
olduklari icin supply-chain yuzeyidir. Stdlib-only; --self-test exit 0/1."""
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USES = re.compile(r"uses\s*:\s*([\w./-]+@[^\s},#]+)")
SHA = re.compile(r"[a-f0-9]{40}")


def violations(root):
    out = []
    wfdir = root / ".github" / "workflows"
    if not wfdir.is_dir():
        return ["<dizin yok> .github/workflows silinmis ya da yeniden adlandirilmis"]
    files = sorted(wfdir.rglob("*.yml")) + sorted(wfdir.rglob("*.yaml"))
    if not files:
        return ["<bos dizin> .github/workflows icinde workflow yok"]
    for f in files:
        for n, line in enumerate(f.read_text(encoding="utf8").splitlines(), 1):
            for m in USES.finditer(line):
                ref = m.group(1)
                if ref.startswith("./"):
                    continue  # yerel reusable workflow — repo-ici, pin kapsami disi
                _, _, pin = ref.partition("@")
                if not SHA.fullmatch(pin):
                    out.append("%s:%d SHA-pin degil: %s" % (f.name, n, ref))
    return out


def main():
    bad = violations(ROOT)
    for x in bad:
        print("[FAIL]", x)
    if bad:
        return 1
    print("[OK] workflow uses referanslari SHA-pinli")
    return 0


def selftest():
    with tempfile.TemporaryDirectory() as td:
        wf = Path(td) / ".github" / "workflows"
        wf.mkdir(parents=True)
        (wf / "good.yml").write_text("steps:\n  - uses: actions/checkout@" + "a" * 40 + "\n", encoding="utf8")
        (wf / "bad.yml").write_text("steps:\n  - uses: actions/checkout@v4\n", encoding="utf8")
        (wf / "local.yml").write_text("steps:\n  - uses: ./.github/workflows/x.yml\n", encoding="utf8")
        (wf / "flow.yml").write_text("steps: [{uses: actions/checkout@v4}]", encoding="utf8")
        (wf / "space.yml").write_text("steps:\n  - uses : actions/setup-node@v3\n", encoding="utf8")
        bad = violations(Path(td))
        assert len(bad) == 3 and any("bad.yml" in x for x in bad), bad
        assert any("flow.yml" in x for x in bad) and any("space.yml" in x for x in bad), bad
        print("[OK] fixture: tag-pin flow-style ve bosluk varyantlari yakalandi")
    with tempfile.TemporaryDirectory() as td2:
        (Path(td2) / ".github" / "workflows").mkdir(parents=True)
        bad2 = violations(Path(td2))
        assert len(bad2) == 1 and "bos dizin" in bad2[0], bad2
        print("[OK] fixture: bos dizin fail-closed")
    bad = violations(ROOT)
    if bad:
        for x in bad:
            print("[FAIL] repo:", x)
        return 1
    print("[OK] repo taramasi: ihlal yok")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        raise SystemExit(selftest())
    raise SystemExit(main())
