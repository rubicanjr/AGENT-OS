# D-235 RAPOR — GEN seridi repos'suz builder

## Degisen dosyalar
- tools/office_pilot.py (575 satir): request_body_genel "repos" anahtari kaldirildi; prompt anonim clone talimati tasiyor
- tools/test_pilot_genel.py (243 satir): 3 yeni test (R1 repos yok, R2 clone talimati, R3 D205 regression)
- scripts/ci_regression.txt: taban 16 -> 19 (guncel gercek sayim)
- scripts/office_verifier_d235.ps1: D-139 kopyasi bayt-esit (s/D-139/D-235/)

## Self-test sayimlari (yerel, CI olcer)
- test_pilot_genel: 23/23 OK (r2: sha-pin + fail-closed; r3: pin_mismatch + remote_sha fail-closed)
- test_office_pilot: exit 0
- DUZELTME (r1 O-1): office_pilot.py'nin self-test giris noktasi YOK — "exit 0" hicbir sey olcmuyordu
  (fail-open). tests listesinden cikarildi; modul davranisi test_office_pilot + test_pilot_genel ile kapli.
  verifier'da "bos cikti = FAIL" kontrolu gate-tasarim konusu — ayri karar [GAP: verifier_bos_test_failopen].

## Olcum dayanagi
repos'suz session yazma yetkisiz: 2026-12-22 olcum session'i 29487a0acd684f34a9df7a4a187f3a90
(gh unauthenticated, token env yok, anonim public read calisiyor). Sinir: child-of-session ile
olculdu; PAT/v3 yolu canli kabul olcumunde ayrica gozlenecek (ilk gercek GEN submit'inde).

## TRAP raporu
T6: yerel PASS ilani yok — CI olcer. Test gevsetilmedi; taban guncel sayima esitlendi (beyan).

## Gap'ler
- [CAPABILITY_GAP: pat_api_yolu_ayri_dogrulama] — ilk canli GEN submit'inde negatif yazma testi gozlenecek
- [GAP: role_separation_gorunurluk_kaydi_bayat] — repo public (olculdu), dokuman 2026-11-22'de kalmis
- [GAP: verifier_bos_test_failopen] — self-test girisi olmayan modul exit 0 ile yesil sayiliyor
- [GAP: gate_tests_tabansiz] — r2 Y-1, SISTEMIK, D-236 adayina devredildi (bu karar degil)
- [GAP: gate_verifier_sablon_pinsiz] — r2 Y-2, SISTEMIK, D-236 adayina devredildi
- Builder'in internet cikisi genel olarak acik (mevcut durumla ayni, bu karar disi)

## Beyan
commit/verify/denetim yapilmadi (builder disiplini); bagimsiz review zinciri isleyecek.

## r2 delta duzeltmeleri
- O-1: GEN prompt'a sha-pin (fetch+checkout), pinsiz submission fail-closed ValueError
- testler 19 -> 21, regression tabani guncel sayima esitlendi

## r3 delta duzeltmeleri
- O-1/O-4 pin kaynagi: yerel HEAD yerine `git ls-remote origin master` — builder'in fetch edebilecegi
  garantili tek nokta; claim yazimindan ONCE olculur (O-3: hata claim'siz fail-closed)
- O-2 mekanik pin denetimi: schema'ya head_sha eklendi, builder `git rev-parse HEAD` raporlar,
  genel_terminal esitligi olcer — mismatch ON_HOLD/pin_mismatch (VERIFIER). Sinir: builder prompt'taki
  sha'yi papagan gibi tekrarlayabilir — denetim durust-uyumsuzlugu yakalar, adversarial builder'i degil
  (terminal zaten operator_review, beyanli)
- D-1: bu rapor/allowlist tutarsizligi giderildi (tests listesi: test_pilot_genel + test_office_pilot)
- testler 21 -> 23, regression tabani guncel

## Durustluk notu (r3 sonrasi)
r3 commit'inde str.replace iki özdes blogu birden vurdu: D205 seridinin submit()'i de yanlislikla
remote_master_sha()ya cevrilmisti. test_office_pilot regresyonu yakaladi (5 FAIL) — D205 geri alindi,
yalniz GEN seridi remote-pin kullaniyor. Regression kapsaminin degeri kanitla olculdu.

## r5 delta duzeltmeleri
- Y-1: test_office_pilot.py allowlist unfrozen+limits'e eklendi (wrapper degisikligi kapsam ici)
- O-1 (taban-pin zayifligi): test-sayimi oyunu SISTEMIK — test_pilot_genel dahil tum regresyon
  sistemi ayni zayifligi tasir; test-adi hash'i ile pinleme D-236'ya devredildi (beyan)
- O-2 (taban tam-esit): regresyon tabaninin ISLEVI bu — test kaybi fail olmali; wrapper zaten
  skip/expectedFailure'da hic [OK] basmiyor (fail-closed), yani kismi dusus senaryosu gecersiz.
  INC-06 satir limitleri icindir, test tabanlari icin degil — gerekce beyanli
