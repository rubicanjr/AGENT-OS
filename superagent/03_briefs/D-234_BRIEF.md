# D-234 BRIEF — GEN seridi sertlestirme (r3 review bulgulari)

## KARAR ID
D-234 · genel serit terminal guvenligi: readonly drift olcumu + ayirac injection reddi.

## ROL
ARCHITECT+BUILDER (otonom mod, §1b). office_pilot.py korunan yol — tam brief + bagimsiz review.

## HEDEF
D-233 r3 delta review'in master kodunda buldugu uc orta bulgu (GEN seridi, D-231 kapsami):
- O-1: teslimat kaynaga bagli degil — evaluate() zaten session_mismatch kontrolu icerir (kismen curutuldu,
  kanit office_pilot.py:evaluate ilk satir); kalan bosluk source_sha baglanti olcumu.
- O-2: read-only yalniz prompt beyani; files_changed builder beyani. Terminalde mekanik olcum yok.
- O-3: operator metni prompt injection yuzeyi; `---8<---` ayiraclari metin icinde reddedilmiyor.

## KANIT
- office_pilot.py:evaluate — session_id kontrolu mevcut (O-1 kismi zaten kapali).
- genel_terminal drift olcumu yoktu (pre-change `sed -n '404,413p'`, exit 0).
- submit_general validation ayirac kontrolu yoktu (pre-change `sed -n '497,502p'`, exit 0).

## DONDURULMUS
tools/office_control.py, tools/office_pilot_cloud.py, tools/office_pilot_sync.py, office3d/*, scripts/ci_gate.py

## TASARIM
1. genel_terminal: evidence.source_sha() yeniden olculur; card["source_sha"]'dan farkliysa
   ON_HOLD/readonly_violation (VERIFIER) — files_changed beyanina guvenilmez. Olcum hatasi fail-closed drift sayilir.
   KAPSAM SINIRI: olcum HEAD-commit seviyesinde (rev-parse) — working-tree kirliligi olculmez
   (journal/sync yazimlari false-positive uretirdi); commit'li degisiklikler yakalanir, beyanli gap.
2. transition(): GEN + VERIFIER + readonly_violation -> ON_HOLD kurali (DELIVERY set'e dokunulmaz —
   D205 sozlesme uzayi korunur).
3. submit_general: metin `---8<---`/`--->8---` iceriyorsa ValueError (prompt sinir bütünlügu).
4. O-4 (sirkuler kapanis/gate-tasarimi) KAPSAM DISI — ayri karar konusu.

## LIMIT + HEDEF
- tools/office_pilot.py: limit <=600, hedef <=590 (mevcut 570+10)
- tools/test_pilot_genel.py: limit <=280 (mevcut 225+32)
- scripts/ci_regression.txt: limit <=40
- bu brief <=70; rapor <=70; review json <=200

## ARTEFAKT LISTESI
1. tools/office_pilot.py — drift olcumu + transition + ayirac reddi.
2. tools/test_pilot_genel.py — test 17/18/19.
3. scripts/ci_regression.txt — taban 16->19.
4. brief/rapor/allowlist/verifier/review artefaktlari + DECISION_LOG.

## SELF-TEST LISTESI
R1: drift (farkli sha) -> ON_HOLD readonly_violation, operator_review yazilmaz.
R2: olcum hatasi -> fail-closed readonly_violation.
R3: ayirac injection uc varyant submit'te ValueError.
R4: mevcut 16 test regression (mutlu yol operator_review degismedi).

## CAPABILITY GAPS
- [CAPABILITY_GAP: working_tree_drift_olculmez] — HEAD-commit seviyesi olcum; commit'siz editler yakalanmaz.
- prompt injection'in dil-modeli duzleminde tam kalkani yok (mekanik sinir: yalniz ayirac butunlugu).

## REDDEDILENLER
- DELIVERY set'e ekleme: D205 seridi sozlesme uzayini degistirir; explicit transition kurali secildi.
- O-4 gate degisikligi: ayri karar.

## CIKTI
yollar + satir + SHA256 + self-test + QA + TRAP; verify/commit/denetim yapilmadi beyani.
