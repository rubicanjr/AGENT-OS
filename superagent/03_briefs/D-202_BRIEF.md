# D-202 BRIEF — office_control POSIX/Linux adaptasyonu + token yazim guvenligi

## Hedef
Oracle Linux ARM64 hazirligini bozmadan Windows token yazimindaki ayni-handle DACL acigini kapatmak. Windows destegi BOZULMAYACAK; POSIX 0600 davranisi korunacak.
## Kapsam (unfreeze_scope)
- tools/office_control.py: platform guard/pwsh secimi + token temp dosyasinda guvenli yazim.
- Kanit/brief/rapor/regresyon dosyalari; bagimsiz review kaydi BUILDER tarafindan yazilmaz.
## Guncel davranis
- POSIX: tahmin-edilemez temp dosya O_EXCL+0600, fsync, mode dogrulama, atomik os.replace.
- Windows: temp dosya protected DACL ile CreateNew+FileShare.None acilir. Beklenen DACL, token baytlari yazilmadan ONCE yazmada kullanilan ayni acik `$fs` handle'i uzerinden `$fs.GetAccessControl()` ile dogrulanir; yazim yine ayni handle'dan yapilir ve Flush($true) ile kapatilir.
- Token PowerShell komutuna/script'e gomulmez; stdin'den aktarilir. Yazim veya ACL dogrulamasi basarisizsa temp silinir, mevcut gecerli token korunur, `_persist` False doner ve servis dinlemeye BASLAMAZ.
- Atomik replace sonrasi nihai `control.token` ayni protected-owner FullControl DACL tasir; rename ACL'yi temp ile birlikte tasir.
## Tarihsel not
- Onceki icacls/ayrik-path akisi TARIhSELDIR. Yazimdan once yol uzerinden dogrulama yapip baska bir handle ile yazma modeli bagimsiz review bulgusu olarak kapatildi.
## Test
- C22/C23 platform guard ve pwsh fallback; C24-C28 POSIX 0600, atomik yazim, symlink reddi, eski token korumasi.
- C29 persist-False davranissal: exit1 + port dinlenmiyor + servis BASLATILMADI.
- C30 ACL reddi fail-closed; C31 yazim-sonrasi ACL reddinde temp/token birakilmaz.
- C32 ayni-handle sozlesmesini statik olcer: GetAccessControl Write'dan once, token stdin'de, script'te yok.
- C33 gercek Windows'ta nihai DACL'i olcer; posix ortamda NOT_RUN (0600 olcumu C24'te). Regression tabani 31->33.
## Limit
office_control.py 360 -> 400 (supersession, DECISION_LOG'da beyanli). Olculen satir teslimde yazilir.
## Risk
PowerShell/.NET ACL davranisi yalniz gercek Windows job'unda olculur; Linux simulasyonu Windows PASS sayilmaz.
## Durma
Windows self-test'te ayni-handle veya nihai DACL dogrulamasi kirilirsa DUR.
