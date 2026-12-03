# D-203 REPORT — ofis_servis bayat-kayit kilidi fix

## Canli kanit (olay)
Bridge oldu; Windows PID'i WUDFHost sistem surecine verdi. ofis_servis --baslat: pid erisim-reddi + port KAPALI olmasina ragmen servis hic baslatilmadi — kullanici terminal acmadan kurtulamiyordu. Elle arsivleme sonrasi bridge basladi (sistem su an CANLI: 8765/8767/8899 up).
## Fix
scripts/ofis_servis.py _baslat: ERISIM + port ACIK -> eski temkin aynen (cift-baslatma yok). ERISIM + port KAPALI -> kayit ofis_pids_stale.jsonl'e arsivlenir, servis baslatilir. KAPATMA tarafi DEGISMEDI (S24 yabanci surece dokunmama korumasi canli dogrulandi: WUDFHost hayatta kaldi).
## Testler
- S27 orijinali KORUNDU (senaryosu zaten port-acikmis — yabanci p3'u tutuyor, bu oturumda kesfedildi).
- S33 yeni: ERISIM+port ACIK cift-baslatma yok. - S34 yeni: ERISIM+port KAPALI gercek olay senaryosu.
- RED-GREEN: fix oncesi S34-senaryosu FAIL (servis baslatilmadi), fix sonrasi PASS.
- SELFTEST 34/34 PASS exit=0 (Windows).
## Test tuzaklari (ders)
1) global surec_zamani=ERISIM patch'i yeni servisin canlilik kontrolunu zehirliyor — secici patch sart. 2) yabanci test sureci p3 portunu TUM suıte boyunca acik tutuyor — port-kapali senaryo icin taze port gerekir. 3) dizin/port isim cakismasi FileExistsError.
## Gaps
Gercek Linux kosusu yapilmadi (ARM64 deployment'ta). KAPATMA tarafindaki erisim-reddi kilidi bilincli korunuyor: yabanci surec asla olmez ama bayat kayitli servis ancak OFIS_AC ile temizlenir — kabul edilen tradeoff. commit/verify/denetim yapilmadi; BUILDER_SELF_TEST.
## CI duzeltme (delta-2)
- Windows CI FAIL kok-neden: sablon verifier yalniz tools/ modullerini cozer; ofis_servis scripts/ altinda -> MISSING. Red: CI 47130447568 + yerel repro. Delta-2 scripts/ fallback denemesi D-167 verifier_copy_check'e takildi (sablon-turevi bayt-esitlik zorunlu, sapma mekanizmasi YOK) -> geri alindi. Kalici cozum (delta-3): verifier byte-esit sablon + allowlist tests=[]; ofis_servis self-test kaniti zaten CI'in dedicated `ofis_servis --self-test` adiminda ubuntu+windows'ta zorlaniyor (ci_verify.sh:39 / ci_verify.ps1) -> zayiflama YOK, duplikasyon kaldirildi. Green: copy_check PASS + dry-run PASS checks=9.
- DERS: scripts/ modulleri verifier tests listesine GIREMEZ (sablon sozlesmesi); kanit CI dedicated adimindan gelir. Sablona scripts/ destegi eklemek ayri karar gerektirir (korunan yol).
