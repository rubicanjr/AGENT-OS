# D-233 REPORT — kalici pairing oturumlari

## YOLLAR + SATIR + SHA256
- tools/office_pairing.py — 222 satir (limit 230), sha16 99d96a5cd46bd3f4 — persist store, sliding+cap
- tools/test_pairing_store.py — 115 satir (limit 200, yeni), sha16 510189820922a67f
- tools/office_control.py — 602 satir (limit 610), sha16 eabf9245ee137102 — yalniz uyelik testi HMAC uyarlamasi (+1 satir)
- tools/test_office_pilot.py — 882 satir (limit 900), sha16 f979b43d59fa719a — yalniz snapshot() store-haric (+3 satir)
- scripts/ci_regression.txt — 27 satir (limit 40), test_pairing_store 9
- superagent/03_briefs/D-233_BRIEF.md — 88 satir (limit 90), FULL_SECURE revizyonlari islendi

## SELF-TEST SAYIMLARI
- office_pairing --self-test: 24/24 [OK] exit 0 (regression asgari 24)
- test_pairing_store --self-test: 9/9 [OK] exit 0 (R1-R9)
- test_office_pilot --self-test: 42/42 OK exit 0
- office_control --self-test: C14 tum testler gecti exit 0
- bash scripts/ci_verify.sh: D-233 DECISION_LOG satiri haric tum adimlar [OK] (satir bu raporla birlikte yazildi)

## DAVRANIS DEGISIKLIGI BEYANI
- SESSION_SECONDS=1800 (sabit, monotonic, bellek) -> IDLE_SECONDS=28800 sliding (wall-clock) + CAP_SECONDS=7 gun mutlak ust sinir.
- Konsol acikken 5 sn poll oturumu CAP'e kadar canli tutar; konsol kapaliyken oturum 8 saat sonra olur.
- Servis restart'i oturumu OLDURMEZ (kararin amaci); toplu iptal = store dosyasini silmek.
- At-rest yalniz HMAC(token, "office/pair/store/v1:"+session) -> [created, expiry]; ham session id diske yazilmaz.

## TRAP RAPORU
- T1 (at-rest theft): HMAC-index — store calinirsa ham id geri getiremez; brute-force 256-bit id uzayinda.
- T3 (log sizintisi): store icerigi hicbir log'a yazilmaz; corrupt yukleme icerik basmaz.
- T4 (corrupt): fail-closed bos baslat; schema+entry dogrulamasi strict.
- T5 (monotonic reboot): wall-clock expiry.
- T6: INC-06 pay — pairing 222/230 (8), control 602/610 (8), brief 88/90 (2).

## TEST GEVSETME/DEGISIM BEYANI
- test_office_pilot.py snapshot() pairing_sessions.store'u haric tutar — gerekce: redeem/sliding yazimlari
  journal-butunlugu invariant'iyla ilgisiz yeni kalici artefakt; store sozlesmesi test_pairing_store R1-R9'da olculur.
  invariant'in journal/proof kapsami AYNEN korunur. Gevsetme degil kapsam netlestirme: onceki invariant store
  dosyasini zaten olcmuyordu cunku dosya yoktu.

## GAPS
- [CAPABILITY_GAP: sayfa_yenileme_kapsam_disi] — sessionStorage turevi operator karari bekliyor.
- Windows ACL (icacls) store'a uygulanmadi; posix 0600 zorunlu, windows'ta kullanici-profili devralmasi + HMAC-at-rest
  tasarimiyla risk smrlandirildi (store'da ham credential yok). Gerekirse ayri karar.
- ci_verify.ps1 parse/dry-run yalniz CI windows job'unda dogrulanir; gercek masaustu dogrulamasi merge sonrasi.

## FULL_SECURE
Bagimsiz on-inceleme uygulamadan ONCE kosuldu (deepseek, fb62806): yuksek 0, orta 3, dusuk 3.
O-3 (sabit-expiry riski) tasarimi sliding+cap'e revize ettirdi; O-1/D-3 brief revizyonuyla kapandi;
O-2 genel gate konusu olarak kapsam disi birakildi (ayri karar). D-1/D-2 verifier-sablon bulgusu pre-existing, kapsam disi.

## BEYAN
commit/verify/denetim bu rapor aninda yapilmadi; CI yesil kaniti PR uzerinde olculur (ROLE_SEPARATION).
