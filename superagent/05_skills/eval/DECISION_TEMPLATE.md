# D-149 karar sablonu — olcum sonrasi doldurulur

> Bu sablon bir KARAR KAYDIDIR, review ya da kapanis kaydi degildir. Olcumu yapan doldurur; karari kullanici verir.
> Bos birakilan alan `YOK` yazilir. Olculmeyen deger `[ESTIMATED]` ya da `UNVERIFIED` olarak isaretlenir.

## 1. Kimlik

| Alan | Deger |
|---|---|
| Karar ID | D-___ |
| Tarih (UTC) | |
| Gorev seti surumu | `tasks_public.json` `surum` + commit SHA |
| Gizli set | `hidden_manifest.json` `dosya_sha256`; kosumdan once dogrulandi mi: EVET / HAYIR |
| Kosucu | yol + commit SHA |
| Olcumu yapan | |

## 2. Kollar

| Kol | Model kimligi (saglayicinin verdigi tam ad) | Istem / skill surumu | Sicaklik | Tekrar (k) | Azami cikti |
|---|---|---|---|---|---|
| A | | | | | |
| B | | | | | |
| C | | | | | |

Model adi saglayicinin yanitindaki `model` alanindan alinir; elle yazilmaz.

## 3. Sonuclar (ham sayim; yuzde tek basina yazilmaz)

| Kol | Sinif | Gorev | 5 | 3 | 0 | Toplam puan / azami | pass@1 | pass@k |
|---|---|---|---|---|---|---|---|---|
| | F | 5 | | | | | | |
| | ... | | | | | | | |
| | TUM | 30 | | | | / 150 | | |

Ayri satirlar: **acik (21)** ve **gizli (9)**. Acik - gizli farki: ___ puan.

| Kol | Bicim uyumu (Z bicim olcutleri) | Halusinasyon orani (H sinifi 0 alan / 5) | Maliyet (USD, faturadan) | Gecikme p50 / p95 (s) | 429 sayisi |
|---|---|---|---|---|---|

## 4. Karsilastirma (eslesmis, gorev bazinda)

| Cift | A kazandi | B kazandi | Esit | Isaret testi p (iki yonlu) |
|---|---|---|---|---|

## 5. Gecerlilik denetimi (hepsi isaretlenmeden karar verilmez)

- [ ] Tum kollar ayni gorev metnini, ayni baglam dosyalarini ve ayni denetleyiciyi kullandi.
- [ ] Denetleyiciler deterministik; LLM yargic kullanilmadi.
- [ ] Gizli gorevler kosumdan once hicbir kolun istemine / skill'ine sizmadi.
- [ ] Zaman asimi ve saglayici hatalari ayri sayildi (0 puan mi, tekrar mi: planin §4'une gore).
- [ ] Sahte / mock saglayici sonucu yok; varsa `measurement_status = PARTIAL`.
- [ ] Ham ciktilar saklandi (yol + SHA256).

## 6. Karar

| Alan | Deger |
|---|---|
| Hukum | BENIMSE / REDDET / YETERSIZ_KANIT |
| Kapsam | hangi gorev sinifi, hangi model, hangi mekanizma |
| Gerekce | §3 ve §4'teki sayilara atif |
| Olculemeyenler | |
| Geri alma kosulu | hangi olcum bu karari gecersiz kilar |

Izinli sonuc cumlesi bicimi: "<sinif> sinifinda, <mekanizma> ile, <kol> <n>/<N> gorevde <puan> aldi; <kol2> <m>/<N>."
Yasak: orneklemin desteklemedigi genel esdegerlik iddialari ("X modeli Y duzeyinde").
