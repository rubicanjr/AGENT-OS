# D-233 REPORT — kalici pairing oturumlari

## YOLLAR + SATIR + SHA256
- tools/office_pairing.py — 236 satir (LIMIT SUPERSESSION: 230->245, review duzeltmeleri; DECISION_LOG beyanli), sha16 8d588612d494d4b0 — persist store, sliding+cap
- tools/test_pairing_store.py — 140 satir (limit 200, yeni), sha16 9fe61f08f10068d1 — R1-R11
- tools/office_control.py — 616 satir (LIMIT SUPERSESSION 610->640: master-merge D-231 GEN seridi +14 satir ekledi; D-233 katkisi yalniz +1), sha16 a6484f30998063dc — yalniz uyelik testi HMAC uyarlamasi (+1 satir)
- tools/test_office_pilot.py — 883 satir (limit 900), sha16 d1b07ff3ee37b52b — yalniz snapshot() muafiyeti (+4 satir)
- scripts/ci_regression.txt — 27 satir (limit 40), test_pairing_store 11
- superagent/03_briefs/D-233_BRIEF.md — 88 satir (limit 90), FULL_SECURE revizyonlari islendi

## REVIEW ZINCIRI DUZELTMELERI (r1 sonrasi)
- Y-1 REDDEDILDI (kanitli): office_control.py + test_office_pilot.py base'de zaten korunan (ci_protected_paths.txt:7,32
  origin/master'da) — bu PR korunan yola dokundugu icin review kaydi zaten mekanik zorunlu; kapi atlatma senaryosu bu PR
  icin gecerli degil. pairing satirlari gelecekteki PR'lar icin koruma ekler. Ayrica ci_protected_paths.txt'nin kendisi
  korunan yol — listeyi degistiren her PR zaten review tetikler.
- Y-2 kapatildi: FULL_SECURE on-inceleme artefakti superagent/03_briefs/D-233_PRE_REVIEW.md olarak repoda.
- O-1: _save asla exception firlatmaz; persist_error sayaci; throttle monotonic (D-4 kismi).
- O-2: non-ASCII session active/authorize'da 401/False (pre-auth exception yolu kapandi).
- O-3: _load ust sinir strict (min(created+CAP, now+IDLE)); R10 tamper testi eklendi.
- D-1: saat-geri-alma davranisi fail-closed olarak KABUL EDILDI + R11 testiyle sabitlendi (guvenlik lehine).
- D-2: allowlist frozen/unfrozen celiskisi giderildi. D-3: snapshot muafiyeti yol-bazli.
- D-4: fsync kilit altinda KABUL EDILDI (throttle 60sn + redeem sinirli; kilit tutma ~ms) — monotonic throttle alindi.
- D-5: R5 cross-platform (skip yok, taban 11 her platformda); R8 gercek throttle olcumu.

## SELF-TEST SAYIMLARI
- office_pairing --self-test: 24/24 [OK] exit 0 (regression asgari 24)
- test_pairing_store --self-test: 11/11 [OK] exit 0 (R1-R11)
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
- T6: INC-06 pay — pairing 236/245 (9), control 616/640 (24; master-merge D-231 +14 satir getirdi, supersession beyanli), brief 88/90 (2).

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

## CI-fix ek (2026-12-22)
test_pairing_store.py throttle-atlatma deseni uptime-bagimliydi (CI taze-boot monotonic<60, probe olcumu monotonic=58.17): `last_save = 0` -> `last_save -= SAVE_THROTTLE + 1` (R8 deseni). Uretim kodu degismedi; delta review final yuksek 0.
