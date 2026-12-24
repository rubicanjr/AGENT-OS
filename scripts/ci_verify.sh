#!/usr/bin/env bash
# D-139 CI_VERIFIER (ubuntu): regresyon self-test + CORS + JS sozdizimi + journal SHA + kapi self-test'leri.
# Paket kurulumu YOK, secret YOK; bu script aga CIKMAZ. Yerelde de kosar: bash scripts/ci_verify.sh (Windows Git Bash: PYTHON=python)
# PR karar kapisi (frozen, korunan yol, review, verify kaydi) CI'da AYRI `gate` job'udur (BASE'deki ci_gate.py, PR kodu kosmaz).
set -u
cd "$(dirname "$0")/.." || exit 2
PY="${PYTHON:-python3}"
fail=0
chk() { if [ "$2" -eq 0 ]; then echo "[OK]   $1"; else echo "[FAIL] $1 (exit=$2)"; fail=1; fi; }
sha() { sha256sum office_events.jsonl 2>/dev/null | cut -d' ' -f1; }
sub() { # sub <ad> <komut...> : alt self-test; son satiri (ozet) log'a yazar, FAIL ise ayrintiyi basar
  local ad="$1"; shift
  local out rc; out="$("$@" 2>&1)"; rc=$?
  chk "$ad ($(printf '%s\n' "$out" | tail -n 1))" "$rc"
  [ "$rc" -eq 0 ] || printf '%s\n' "$out" | grep -v '^\[OK\]'
}

"$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'; chk "python >=3.9 ($("$PY" --version 2>&1))" $?
nv="$(node --version 2>/dev/null)"; nmaj="${nv#v}"; nmaj="${nmaj%%.*}"
[ "${nmaj:-0}" -ge 18 ] 2>/dev/null; chk "node >=18 (olculen=${nv:-yok})" $?
[ -f office_events.jsonl ]; chk "journal mevcut (office_events.jsonl)" $?
before="$(sha)"

# scripts/ci_regression.txt: "modul asgari_OK". Son satir newline'siz olsa da okunur.
nm=0
while read -r m min _ || [ -n "${m:-}" ]; do
  min="${min%$'\r'}"; [ -n "${m:-}" ] || continue  # D-221: CRLF checkout (Windows) satir sonu
  case "$m" in \#*) continue ;; *[!a-z0-9_]*) chk "selftest:$m gecersiz modul adi" 1; continue ;; esac
  case "${min:-x}" in *[!0-9]*) chk "selftest:$m asgari OK sayisi yok/gecersiz" 1; continue ;; esac
  out="$("$PY" "tools/$m.py" --self-test 2>&1)"; rc=$?
  ok="$(printf '%s\n' "$out" | grep -c '\[OK\]')"
  [ "$rc" -eq 0 ] && [ "$ok" -ge "$min" ]; chk "selftest:$m (exit=$rc, OK=$ok, asgari=$min)" $?
  nm=$((nm + 1))
done < scripts/ci_regression.txt
[ "$nm" -ge 13 ]; chk "regresyon modul sayisi >=13 (olculen=$nm)" $?
"$PY" scripts/office_control_cors_test.py > /dev/null 2>&1; chk "cors_H18_H23" $?
sub "ci_gate --self-test" "$PY" scripts/ci_gate.py --self-test
sub "ofis_guncelle --self-test" "$PY" scripts/ofis_guncelle.py --self-test
sub "ofis_servis --self-test" "$PY" scripts/ofis_servis.py --self-test
# D-152: premium elevation v3 veri denetimi (decoy 0/N, reps >= min_reps, provenance, surum); model cagrisi YOK.
sub "premium_eval_check --self-test" "$PY" scripts/premium_eval_check.py --self-test
sub "premium_eval_check (repo)" "$PY" scripts/premium_eval_check.py
# D-151: UI baglama denetimi (self-test + repo olcumu) ve grid A* Node testi.
sub "office_binding_check --self-test" "$PY" scripts/office_binding_check.py --self-test
sub "office_binding_check (repo)" "$PY" scripts/office_binding_check.py
sub "office3d_astar_test" node scripts/office3d_astar_test.mjs
# D-223: bacak dongusu/klavye FK testleri (harness regresyonu bu kararda CIya bagladi)
sub "office3d_d223_test" node --import ./scripts/_three_register.mjs scripts/office3d_d223_test.mjs
# D-248: GLB iskeleti (sentetik mesh; gercek GLB Git disinda)
sub "office3d_d248_test" node scripts/office3d_d248_test.mjs
# D-257: gecici kopmada secili kart korunur, onay ve nonce gecersizlesir
sub "office3d_d257_test" node scripts/office3d_d257_test.mjs
sub "office3d_d256_test" node scripts/office3d_d256_test.mjs   # D-256: yazma pozunda kol kumasi
# D-254: Durdur dugmesi; ayni konsolu olcen D-213 testi de burada kosar
sub "office3d_d213_test" node scripts/office3d_d213_test.mjs
sub "office3d_d254_test" node scripts/office3d_d254_test.mjs
sub "office3d_d264_test" node scripts/office3d_d264_test.mjs   # D-264: dugme sirasi, belirsiz gonderim metni
sub "office3d_d267_test" node scripts/office3d_d267_test.mjs   # D-267: gizli deger reddinin ekrandaki metni
sub "office3d_d276_test" node scripts/office3d_d276_test.mjs   # D-276: maskeli ozet bildirimi, reddedilen degerin ekrandan silinmesi
sub "review_precheck --self-test" "$PY" scripts/review_precheck.py --self-test # D-167: surec onleyici araclar (salt okur)
sub "limit_scan --self-test" "$PY" scripts/limit_scan.py --self-test
sub "verifier_copy_check --self-test" "$PY" scripts/verifier_copy_check.py --self-test
sub "verifier_copy_check (repo)" "$PY" scripts/verifier_copy_check.py
sub "test_office_pilot --self-test (D-221: D-209/D-210 pilot unittest)" "$PY" tools/test_office_pilot.py --self-test
sub "test_pilot_genel --self-test (D-231: genel serit unittest)" "$PY" tools/test_pilot_genel.py --self-test

# node --check yalniz ILK dosyayi denetler; her dosya AYRI kosulur.
n=0
for f in office3d/*.js; do
  node --check "$f" > /dev/null 2>&1; chk "node_check:$f" $?; n=$((n + 1))
done
[ "$n" -ge 4 ]; chk "node_check dosya sayisi >=4 (olculen=$n)" $?

sz="$(wc -c < AGENTS.md)"
[ "$sz" -lt 16384 ]; chk "AGENTS.md <16384 byte (olculen=$sz)" $?

after="$(sha)"
[ -n "$before" ] && [ "$before" = "$after" ]; chk "journal_sha_unchanged ($before)" $?
if [ -z "${CI_EVENT:-}" ]; then
  "$PY" scripts/ci_gate.py --event local; chk "karar kapisi (yerel: origin/master...HEAD)" $?
else
  echo "[OK]   karar kapisi ayri gate job'unda kosar (olay=$CI_EVENT)"
fi
dirty="$(git status --porcelain | wc -l)"
[ "$dirty" -eq 0 ]; chk "calisma agaci temiz (git status satir=$dirty)" $?

if [ "$fail" -ne 0 ]; then echo "CI_VERIFY FAIL"; exit 1; fi
echo "CI_VERIFY PASS"
