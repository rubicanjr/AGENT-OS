# D-228 RAPOR — checkout SHA-pin duzeltmesi

## Degisen dosyalar (olcum)
- .github/workflows/pilot_collect.yml (29->29 satir; tek satir degisti: checkout pin)
- scripts/office_verifier_d228.ps1 (yeni, d139 byte-kopyasi deseni, yalniz ID degisimi)
- superagent/03_briefs/D-228_BRIEF.md, D-228_REPORT.md, D-228_allowlist.json (yeni)

## Kanit
- Bisect zinciri (wf-test dali, 6 varyant, run id'leri brief'te): `@v4` tag -> startup_failure;
  SHA-pin -> compile OK. Kok neden: repo actions politikasi tag cozumlemesini engelliyor.
- actionlint exit=0 (yerel).
- Degisiklik tek satir: `git diff` olcumu rapor aninda birebir (yalniz pin + yorum).

## Olculemeyen (CAPABILITY_GAP)
- Workflow compile ancak merge sonrasi master uzerinde TAM dogrulanir (if master kosulu).
  Merge sonrasi ilk workflow_dispatch/cron gozlemi aktivasyon raporuna islenecek.
- powershell verifier yalniz CI windows job'unda parse+dry-run dogrulanir; masaustunde kosulmadi.

## Beyan
commit/verify/denetim yapilmadi. Bagimsiz review reviewbot (deepseek) ile kosuldu; kayit D-220 deseninde.
