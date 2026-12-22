# D-236 — gate sertlestirme (D-235 r2/r5/r6 sistemik bulgularinin kapanisi)

## Gerekce
D-235 review zinciri gate mimarisinde uc sistemik acik olctu (zincir notlari, DECISION_LOG D-235):
1. allowlist `tests` listesi tabansiz — ci_gate.py bu anahtari hic olcmuyor; PR kendi test listesini
   bosaltabilir (verifier hic test kosmaz, verdict PASS)
2. verifier sablonu pinlenmemis — PR kendi olcum betigini yazar; bayt-esitlik disiplini yalniz beyan
3. verifier bos-cikti fail-open — self-test girisi olmayan modul exit 0 ile PASS (D-235 r1 O-1 canli kanit)

## TASARIM
1. ci_gate.py: allowlist `tests` her elemani HEAD'deki ci_regression.txt'de bulunmali — yoksa FAIL.
   (tests listesi bos olabilir — docs-only kararlar icin; ama listelenen test tabansiz olamaz)
2. ci_gate.py: diff'deki her `scripts/office_verifier_d<NNN>.ps1` icin: BASE'deki d139 sablonu
   `D-139`->`D-NNN` substitutioni ile byte-esit olmali — degilse FAIL. Substitution disindaki
   her fark kirmizi. (d139'un kendisi degisiyorsa bu kural ayni kararda sablon degisikligini de
   kapsar: yeni sablon BASE'den farkliysa tek basina FAIL degil — sablon degisikligi bu kararin
   konusu, tum dNNN turevleri YENI sablondan olcmek icin once sablonun merge'i gerekir; kural:
   bu kararda yalniz sablon degisir, turev kontrolu sablon degismiyorsa uygulanir)
3. Sablon (office_verifier_d139.ps1): self-test ciktisi yakalanir; bos cikti + exit 0 = FAIL
   (fail-open kapanir). [OK] deseni aranmaz — bosluk kontrolu yeterli, modul bazli desen dayatmaz.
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
R3: sablondan sapan verifier -> gate FAIL
R4: bayt-esit verifier (yalniz substitution) -> PASS
R5: bos-cikti ureten self-test -> verifier FAIL (sablon davranisi, statik analiz + PS parse)
R6: mevcut regression testleri gecmeye devam (negatif testler dahil)

## ARTEFAKT LISTESI
1. scripts/ci_gate.py (degisiklik)
2. scripts/office_verifier_d139.ps1 (sablon degisikligi)
3. tools/test_ci_gate.py ya da scripts/ altinda negatif test harness'i (varsa mevcut doku)
4. superagent/03_briefs/D-236_PRE_REVIEW.md (FULL_SECURE)
5. superagent/03_briefs/D-236_REPORT.md
6. DECISION_LOG.md satiri + review kaydi

## TRAP raporu: T1-T16 okundu; ilgili: T6 (yerel PASS ilani yok), T13 (negatif testler sart — gate degisikligi)
