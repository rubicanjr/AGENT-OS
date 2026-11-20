# QA RAPORLARI — D-107 sözleşmesi

**Kural:** D-107'den itibaren her karar brief'i `qa_reports/D-xxx.json` üretir.
Dosya adı karar kimliğiyle birebir eşleşir (`D-107.json`).

## Neden

D-105'e kadar QA skorları yalnız sohbet içinde tutuldu; `tools/independent_audit.py`
(K7) için diskte doğrulanabilir kanıt kalmadı. Skor iddiası beyan düzeyinde kaldı.

## Kapsam

- **Geçerli:** D-107 ve sonrası. Her brief kendi `qa_reports/D-xxx.json`
  dosyasını üretir; K7 bu dosyayı diskten okur.
- **Retroaktif YOK:** D-96..D-106 kararları için rapor **taşınmaz** ve
  yeniden üretilmez. K7 bu kararlarda `BULGU: rapor diskte yok (retroactive
  degil)` verir; bu **doğru davranıştır**, hata değil.

## Şema

```json
{"decision": "D-107", "scores": {"Q1": 5, "Q2": 3}, "total": 8,
 "max": 40, "track": "STANDARD", "errata": []}
```

- `scores` değerleri **yalnızca 5/3/0** olabilir (D-105 format sapması
  tekrarlanmaz). `total` = puanların toplamı olmak zorundadır; K7 bunu
  programatik doğrular.
- `total` eşiğin altındaysa karar FAIL sayılır; eşik track'e göredir
  (STANDARD ≥32/40, FULL_SECURE ≥72/80).
