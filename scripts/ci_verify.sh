#!/usr/bin/env bash
# D-139 CI_VERIFIER (ubuntu): regresyon self-test + CORS + JS sozdizimi + journal SHA.
# Paket kurulumu YOK, secret YOK, ag YOK. Yerelde de kosar: bash scripts/ci_verify.sh
set -u
cd "$(dirname "$0")/.." || exit 2
PY="${PYTHON:-python3}"
fail=0
chk() { if [ "$2" -eq 0 ]; then echo "[OK]   $1"; else echo "[FAIL] $1 (exit=$2)"; fail=1; fi; }
sha() { sha256sum office_events.jsonl | cut -d' ' -f1; }

before="$(sha)"
while IFS= read -r m; do
  [ -n "$m" ] || continue
  case "$m" in *[!a-z0-9_]*) chk "selftest:$m gecersiz modul adi" 1; continue ;; esac
  "$PY" "tools/$m.py" --self-test > /dev/null 2>&1; chk "selftest:$m" $?
done < scripts/ci_regression.txt
"$PY" scripts/office_control_cors_test.py > /dev/null 2>&1; chk "cors_H18_H23" $?

# node --check yalniz ILK dosyayi denetler; her dosya AYRI kosulur.
n=0
for f in office3d/*.js; do
  node --check "$f" > /dev/null 2>&1; chk "node_check:$f" $?; n=$((n + 1))
done
[ "$n" -ge 4 ]; chk "node_check dosya sayisi >=4 (olculen=$n)" $?

sz="$(wc -c < AGENTS.md)"
[ "$sz" -lt 16384 ]; chk "AGENTS.md <16384 byte (olculen=$sz)" $?

after="$(sha)"
[ "$before" = "$after" ]; chk "journal_sha_unchanged ($before)" $?
dirty="$(git status --porcelain | wc -l)"
[ "$dirty" -eq 0 ]; chk "calisma agaci temiz (git status satir=$dirty)" $?

if [ "$fail" -ne 0 ]; then echo "CI_VERIFY FAIL"; exit 1; fi
echo "CI_VERIFY PASS"
