"""D-228: workflow action pin denetimi — tum dis `uses:` referanslari 40-hex SHA olmali.
Tag/branch pin'leri compile-time startup_failure uretir (repo actions politikasi) ve kayan referans
olduklari icin supply-chain yuzeyidir. Stdlib-only; --self-test exit 0/1."""
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USES = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)")
SHA = re.compile(r"[a-f0-9]{40}")


def violations(root):
    out = []
    wfdir = root / ".github" / "workflows"
    if not wfdir.is_dir():
        return out
    files = sorted(wfdir.glob("*.yml")) + sorted(wfdir.glob("*.yaml"))
    for f in files:
        for n, line in enumerate(f.read_text(encoding="utf8").splitlines(), 1):
            m = USES.match(line)
            if not m:
                continue
            ref = m.group(1)
            if ref.startswith("./"):
                continue  # yerel reusable workflow — repo-ici, pin kapsami disi
            if "@" not in ref:
                out.append("%s:%d refsiz uses: %s" % (f.name, n, ref))
                continue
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
        bad = violations(Path(td))
        assert len(bad) == 1 and "bad.yml" in bad[0], bad
        print("[OK] fixture: tag-pin yakalandi, SHA-pin ve yerel serbest")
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
