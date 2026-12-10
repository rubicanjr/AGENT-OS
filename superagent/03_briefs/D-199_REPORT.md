

## delta-7 (ONAY-05 — tek seferlik 7. iterasyon)

Kapsam: bagimsiz kabul bulgularinin hedefli kapatilmasi; yeni ozellik YOK.

- FIX-1/2: `_bilesen_dosya` sonsuz dongu riski kapatildi — sinir-64 + sabit-nokta kontrolu; olmayan-surucu/kok/UNC/derin yolda sinirli surede fail-closed. RED kaniti: eski mantik ntpath-semantigiyle Z: sabit-noktasinda 100000 turda sonlanmadi; GREEN: yeni fonksiyon 0.01ms'de sonlaniyor (evidence/redgreen_d7.log).
- QC-05: `msvcrt.open_osfhandle` O_BINARY eklendi — text-mode CRLF/0x1A cevirisi bayt butunlugunu bozardi. O20 testi iki platformda olcuyor.
- O19 (sonlanma sinirli-sure) + O20 (ham bayt butunlugu) testleri eklendi: stream self-test 20 -> 22, regression asgari 22. Hicbir test gevsetilmedi.
- CreateFileW mekanizmasi ve B24/B27 siniflandirmasi bayt-eşit korundu.
- QC-01/02/03/04: verify_windows_d199.ps1 v3 (pakette): param() ilk ifade, handle-olcum kaniti zorunlu, CI exit+kume dogrulamasi, Remove-Item yerine _to-delete tasima.
- QC-07: REVIEWER_HANDOFF.md guncel kaynakla senkronize edildi (280 limit, native CreateFileW).
- Satirlar: stream 278/280 (INC-06 payi 2 — SIINRDA; daha fazla ekleme icin yeni limit karari gerekir), bridge 269/270.
- Windows olcumleri: NOT_RUN (bu VM Linux); gercek olcum DSH v3 betigiyle.

