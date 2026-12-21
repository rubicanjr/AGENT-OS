# D-228 — pilot_collect workflow checkout SHA-pin duzeltmesi

## Gercek Durum (kanita bagli)
Merge sonrasi ilk gozlemde pilot_collect.yml her tetiklemede `startup_failure` veriyor (run 50840616606,
50841207350 — is yok, log yok; compile asamasinda duruyor). Bisect olcumu (wf-test dalinda 6 varyant):
- minimal workflow (tetikleyici+permissions+tek echo): SUCCESS (run 50842070019)
- +concurrency+if: compile OK, skipped (50842294310); +env secrets: compile OK (50842440935)
- +`actions/checkout@v4` adimi: startup_failure (50842722179)
- `@v4` yerine SHA-pin (`08c6903c...`, verify.yml ile ayni): compile OK, skipped (50842916732)
Kok neden: repo actions politikasi tag-referansli action cozumlemesini engelliyor (verify.yml bu yuzden
SHA-pinli). D-227 review zinciri bunu yakalamadi cunku workflow hic compile edilmemisti (dal uzerinde
yalniz master merge'i sonrasi tetiklenir) — CAPABILITY_GAP: workflow compile ancak merge sonrasi olculebiliyor.

## Kapsam
Cekirdek duzeltme tek satir: `.github/workflows/pilot_collect.yml` checkout pin'i `@v4` -> SHA-pin.
Review bulgulari kapsami genisletti (tam dosya listesi allowlist ile birebir):
- tools/workflow_pin_check.py (yeni kalici statik kontrol, O-3 telafisi)
- scripts/ci_regression.txt (+1 satir, kalici CI baglantisi), scripts/ci_protected_paths.txt (+1 satir)
- scripts/office_verifier_d228.ps1 + brief/rapor/kayit dosyalari
Davranis degisikligi pilot_collect disinda YOK; kontrol eklemesi var.

## Riskler
- SHA-pin eski v4 minor'unda kalir; verify.yml ile ayni pin oldugundan repo-ici tutarli (yeni risk yok).
- cron hala secret'li environment'a bagli: secret'lar yazildi (aktivasyon tamam), master-branch policy aktif.

## Testler
- wf-test compile kaniti yukarida (skipped = compile basarili).
- actionlint temiz (yerel olcum, exit=0).
- Merge sonrasi gercek kanit: master'da workflow_dispatch YESIL + aktif kart yoksa saniyede cikis.
  Bu olcum aktivasyon gozlemi olarak yapilacak ve rapora islenecek.

## Durma kosulu
Bisect bulgusuyla celisen yeni kanit (startup_failure devam ederse) -> kullaniciya don.
