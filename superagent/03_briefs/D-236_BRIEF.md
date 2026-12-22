# D-236 — gate sertlestirme (D-235 r2/r5/r6 sistemik bulgularinin kapanisi)

## Gerekce
D-235 review zinciri gate mimarisinde uc sistemik acik olctu (zincir notlari, DECISION_LOG D-235):
1. allowlist `tests` listesi tabansiz — ci_gate.py bu anahtari hic olcmuyor; PR kendi test listesini
   bosaltabilir (verifier hic test kosmaz, verdict PASS)
2. verifier sablonu pinlenmemis — PR kendi olcum betigini yazar; bayt-esitlik disiplini yalniz beyan
3. verifier bos-cikti fail-open — self-test girisi olmayan modul exit 0 ile PASS (D-235 r1 O-1 canli kanit)

## TASARIM (FULL_SECURE sonrasi revize — on-inceleme artefakti D-236_PRE_REVIEW.md)
0. OLcum duzeltmesi: sablon-pini mekanizmasi ZATEN VAR (ci_gate.py:457-459 — bayt-esit verifier
   protected sayilmiyor, sapan verifier protected-path sayilip review zorunluluguna dusuyor).
   r5/r6 review'lari ve bu brief'in ilk surumu bunu kacirmisti. Kalan gercek is maddeleri:
1. ci_gate.py: allowlist `tests` her modul elemani HEAD'deki ci_regression.txt'de bulunmali — yoksa FAIL.
   ISTISNA (on-inceleme O-2): verifier ozel adlari `cors_H18_H23` ve `journal_sha_unchanged` taban disi —
   35 mevcut allowlist bunlari kullaniyor; naif kural CORS olcumunu sessizce oldururdu.
   (tests listesi bos olabilir — docs-only kararlar icin; ama listelenen modul tabansiz olamaz)
2. Sablon (office_verifier_d139.ps1): self-test ciktisi yakalanir; bos cikti + exit 0 = FAIL
   (fail-open kapanir — D-235 r1 O-1'in canli kanitladigi delik). [OK] deseni aranmaz.
3. Negatif testler ci_gate.py'nin GOMULU --self-test harness'ina eklenir (88/88 mevcut altyapi;
   on-inceleme O-1: ayri test dosyasi YOK — artifact listesi duzeltildi). ci_gate --self-test
   ci_verify.sh:37'de her PR'da bagimsiz kosuyor (on-inceleme Y-1'in yapisal kor nokta teshisi
   dogru ama etki sinirli: self-test PR-kontrollu, telafi kontrol bagimsiz review + operator merge —
   bu sinif tum sistemde ayni, beyanli gap olarak kalir).
4. ci_regression.txt degismez; harness-JSON-runner (r6 Y-2 derin cozum) D-237 adayina devredildi.

## SINIRLAR
- Gate BASE surumuyle kosar: bu kontroller merge edilene kadar hicbir PR'da aktif degil —
  merge sonrasi ilk PR'dan itibaren uygulanir (bilinen gecikme, beyanli)
- tests-in-regression kurali regression tabanina YENI modul eklenmesini zorunlu kilar mi? Hayir —
  kural yalniz "listeledigin test tabanda olmali"; tabana eklemek ayri beyan
- FULL_SECURE: bu brief uygulamadan once bagimsiz on-inceleme kosulacak (D-236_PRE_REVIEW.md)

## SELF-TEST LISTESI
R1: tests listesinde tabansiz modul iceren allowlist -> gate FAIL
R2: tests listesi bos/tabanda olan allowlist -> bu kural PASS
R3: ozel adlar (cors_H18_H23, journal_sha_unchanged) tests listesinde -> kural bunlari FAIL etmez
R4: bos-cikti kontrolu sablon metninde mevcut (statik olcum) + windows CI parse/dry-run
R5: mevcut 88/88 gate self-test gecmeye devam (regression)

## ARTEFAKT LISTESI
1. scripts/ci_gate.py (degisiklik + gomulu self-test negatif vakalari)
2. scripts/office_verifier_d139.ps1 (sablon degisikligi)
3. superagent/03_briefs/D-236_PRE_REVIEW.md (FULL_SECURE — kosuldu, bulgular revizyona islendi)
4. superagent/03_briefs/D-236_REPORT.md
5. DECISION_LOG.md satiri + review kaydi

## TRAP raporu: T1-T16 okundu; ilgili: T6 (yerel PASS ilani yok), T13 (negatif testler sart — gate degisikligi)

## KAPSAM GENISLEMESI (2026-12-22 gece, drill zinciri sirasinda — beyanli supersession)
D-235/D-240 review zincirleri kayit-butunlugu sinifinda iki YUKSEK uretti; kapanis mekanik kontrol gerektiriyor:
5. G-1: gecmis kararin review artefakti (D-NNN-review.json / D-NNN_INDEPENDENT_REVIEW.md) baska PR'da degistirilemez
   — frozen_violations genisletildi (verify.jsonl ile ayni kural). Kayit sahteciligi yolu mekanik kapanir.
   Sonuc: D-240 tasarimi (restore+repin) bu kural altinda imkansiz — dogru model forward-disclosure; D-240 iptal.
6. G-2: verdict capraz dogrulama — rapor govdesi `YUKSEK: n ORTA: n DUSUK: n` son eslesmesi json alanlariyla esit olmali
   (D-235/c649a05 vakasi: govde yuksek 1 iken json 0 yazilmisti, kapi yakalayamadi).
7. G-3: DECISION_LOG conflict-marker taramasi (diff3 dahil) — commit'lenmis marker kalintisi vakasi tekrarlanamaz.
Negatif testler G80-G83 harness'e eklendi; self-test 94/94 PASS.
