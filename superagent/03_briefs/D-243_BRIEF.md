# D-243 BRIEF — pilot sorgu regresyon sağlamlaştırma: C63 gerçek-kart testi + bicim-only sıkıştırma

## HEDEF
1. **C63 gerçek-kart regresyon testi**: izole journal'a schema-valid GEN- kart yazılıp (hermetic — remote_master_sha
   monkeypatch + fetch stub, network YOK) `/pilot` sorgusunun 200 + dolu kart döndüğü ölçülür. Gerekçe: D-242 beyanlı
   gap 2026-12-23 prova ölçümüyle kapatıldı ancak regresyon koruması yok; aktivasyon-kritik yüzey.
2. **Bicim-only sıkıştırma**: self-test bölgesinde AST-eşdeğer satir birlestirmeleri (noktali virgul) — C63'e yer acar,
   INC-06 PAY BIRAK ilkesine net pay geri kazandirir (hedef: teslimde pay >= 5).
3. **sbase .resolve()** (r5 D-5): 8.3 kisa-ad tuzaginin ikinci yuzeyi kapatilir.

## KAPSAM DISI
Uretim kodu davranisi degisimi YOK — yalniz self-test bolgesi + bicim. ERROR_GUIDANCE, endpoint mantigi, pairing dokunulmaz.

## OLCUM / KABUL TESTLERI
- AST-eşdeğerlik: `ast.dump(ast.parse(...))` sikistirma oncesi/sonrasi BIREBIR ayni (bicim degisimi semantik tasimaz — mekanik kanit)
- self-test OK sayisi sikistirma oncesiyle ayni veya fazla (C63 eklenir), exit=0 ubuntu + windows CI
- C63: 200 + card task_id/server/report-sha256 + bilinmeyen GEN- icin 404 + journal'da duz metin yok
- hermetic: network erisimi olmadan test gecer (fetch stub + sha monkeypatch)

## RISKLER
- Sikistirmada semantik kayma -> AST kaniti + self-test sayimi ile fail-closed yakalanir
- satir limiti: bicim-only elzem degilse DUR (INC-06)

## TRAP / onlemler
T2 (yetenek uydurma): AST diff mekanik. T6: PASS yalniz CI ile. FULL_SECURE: korunan yol — bagimsiz review zinciri.
