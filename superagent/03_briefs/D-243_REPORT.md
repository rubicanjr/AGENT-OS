# D-243 REPORT — pilot sorgu regresyon sağlamlaştırma

## Degisen dosyalar
- tools/office_control.py: 699 -> 695 satir (limit 700, pay 5) · sha256:1799df2b018dc661
  - bicim-only sikistirma: 12 satir birlestirme; sikistirma adimi tek basinayken AST-dump BIREBIR esdeger olculdu (mekanik kanit). Final dosyada self_test disi govde AST-esdeger; tam-dosya ASTsi C63 eklemesiyle farklidir (beklenen — yeni test)
  - C63 gercek-kart testi: izole journal'a submit_general ile schema-valid GEN- kart (hermetic:
    remote_master_sha monkeypatch + fetch PermissionError stub; sync.push enabled!=1 oldugunda erken return — network YOK)
    ardindan /pilot 200+dolu kart (task_id, serit markeri, sha256 rapor) ve bilinmeyen GEN- icin 404 olculuyor
  - sbase .resolve() (r5 D-5): ikinci 8.3 kisa-ad yuzeyi kapatildi
  - C62 enstrumantasyon mesaji korundu (teshis degeri kalici)
- scripts/ci_regression.txt: office_control 42 -> 43 (precedent: chk basina +1)
- scripts/office_verifier_d243.ps1: d242 kopyasi (bayt-esit desen)

## Self-test olcumu
62/62 OK exit=0 (once: 61/61) — C63 ilk kosuda yesil

## Durustluk notlari
- C63 chk mesaji ilk halinde "metin journal'da yok" iddiasi tasiyordu ancak bu kosul test edilmiyordu —
  mesaj duzeltildi; gizlilik konusu test_pilot_genel'de zaten ayrica olculuyor (test_submit_metin_journalda_yok)
- FULL_SECURE sira sapmasi D-242 ile ayni sinif: brief tam, ancak uygulama review oncesi yazildi (sonra zincir butunuyle inceliyor)

## TRAP raporu
T2: AST diff mekanik. D-3 beyani: C63 state/source_sha olcmuyor — durum bu yolda zaten ON_HOLD (api yok); gizlilik test_pilot_genel kapsaminda. T6: PASS yalniz CI yesil ile ilan edilecek. Yapilmadiysa yazilmadi.

## gaps
- regression tabani gercek OK sayiminin (62) altinda (43) — tarihsel konservatif precedent korundu; tabanin tam sayima
  yukseltilmesi platform-farki riski tasir, ayri karar konusu olabilir
- commit/verify/denetim bu asamada yapilmadi beyani: CI bekleniyor

## r2 duzeltmesi (Devin Review SEC-0002)
- tools/office_control.py: 695 -> 697 satir (pay 3 — hedef 5'in altinda, guvenlik duzeltmesi zorunluluguyla kabul; beyan)
- C62/C63 test blogu boyunca AGENT_OS_PILOT_SYNC gecici olarak kaldiriliyor; finally'de geri yukleniyor.
  Olcum: sync=1 iken (yerel bare-origin, gercek uzak dokunulmadan) duzeltme oncesi bos-uzak senaryoda deneme karti
  uzak pilot-state dalina yaziliyordu; duzeltme sonrasi bos ve seeded senaryolarin ikisinde de uzak dal degismiyor, 62/62 OK.
  seeded senaryoda duzeltme oncesi self-test ValueError pilot_unavailable ile kiriliyordu (uzak receipt zinciri — fail-closed),
  duzeltme sonrasi yesil. r1 review kaydinin kapsamadigi kod oldugundan delta review gerektirir.
