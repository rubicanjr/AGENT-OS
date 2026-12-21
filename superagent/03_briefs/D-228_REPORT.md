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

## Review tur-1 bulgu kapanislari
- O-3 (olcmeyen kapi): tools/workflow_pin_check.py eklendi — tum dis uses: referanslari icin 40-hex SHA
  zorunlulugu; fixture negatif-testli, allowlist tests'e islendi, korunan listeye eklendi. Repoda ihlal 0.
- D-1 (surum yorumu): yorum v5.0.0 ile verify.yml'e hizalandi (SHA ayni, etiket tekbicim).
- O-1/O-2 (kayit+DECISION_LOG): kapanis commit'inde.
- D-2 (contents:write+secret yuzeyi): kapsam disi mevcut durum; ayri karar (D-227 N-2 ile ayni koken).
- D-3 (TestDir journal): bilinen desen limiti, davranis degisikligi yok — not edildi.

## Review tur-2 (delta) bulgu kapanislari
- O-1 (kontrol CI'a bagli degil): workflow_pin_check ci_regression.txt'e `workflow_pin_check 2` olarak islendi —
  regresyon dongusu her CI kosusunda calistirir; liste kuculme-korumali (gate base superset olcer), kaldirma
  review'suz mumkun degil. Modul [OK] satirlari uretir (fixture+repo = 2).
- O-2 (tests listesi PR kontrollu): bu karar icin telafi = regresyon baglantisi (kontrol artik allowlist'ten
  bagimsiz kosuyor). Genel yapisal gap (allowlist tests bosaltilabilir) [CAPABILITY_GAP: allowlist_tests_pr_controlled]
  olarak not edildi; mekanik telafi ayri karar konusu.
- O-3 (korunan liste kucultme mekanik kontrolsuz): gate listeyi BASE'den okur — PR'in liste degisikligi mevcut
  kapida etkisiz; kucultme ancak merge SONRASI etkili olur ve her degisiklik korunan yoldadir (review zorunlu).
  Ek mekanik superset-kontrolu icin ci_gate.py degisikligi gerekir — korunan, ayri karar: [CAPABILITY_GAP: protected_list_superset].

## Review tur-3 (delta) bulgu kapanislari
- N-1 (regex fail-open): tarayici genisletildi — flow-style `[{uses: ...}]` ve `uses :` bosluk varyantlari
  yakalaniyor; fixture'a 2 negatif vaka eklendi (3 ihlal olcum); self-test 3 [OK].
- N-2 (alt dizin/bos dizin): rglob taramasi + bos/silinmis dizin fail-closed (fixture kanitli).
- N-3 (brief kapsam celiskisi): brief allowlist ile hizalandi.
- N-4 (limitsiz unfrozen): ci_regression.txt ve ci_protected_paths.txt icin limit eklendi.
- regression min guncellendi: workflow_pin_check 3.

## Bisect kanitlari (D-4 — metin olarak)
Run URL'leri (wf-test dalinda, hepsi public repoda gorulebilir):
- 50842070019 minimal SUCCESS — https://github.com/rubicanjr/AGENT-OS/actions/runs/50842070019
- 50842294310 +concurrency+if skipped (compile OK) — https://github.com/rubicanjr/AGENT-OS/actions/runs/50842294310
- 50842440935 +env secrets skipped (compile OK) — https://github.com/rubicanjr/AGENT-OS/actions/runs/50842440935
- 50842722179 +checkout@v4 startup_failure — https://github.com/rubicanjr/AGENT-OS/actions/runs/50842722179
- 50842916732 SHA-pin skipped (compile OK) — https://github.com/rubicanjr/AGENT-OS/actions/runs/50842916732
Master'daki ilk failure'lar: 50840616606, 50841207350 (startup_failure).
actionlint ciktisi: `actionlint pilot_collect.yml` exit=0, cikti bos (lint temiz; arac surumu windows-2025'i
tanimiyor, verify.yml icin false-positive uretiyor — bu yuzden kanit degil, destek).

## Beyan
commit/verify/denetim yapilmadi. Bagimsiz review reviewbot (deepseek) ile kosuldu; kayit D-220 deseninde.
