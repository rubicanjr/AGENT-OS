# D-149 olcum plani

**Bu plan uygulanmadi.** Kosucu, denetleyici kodu ve API anahtari yok; asagidakiler tasarimdir.

## 1. Soru

Ayni gorev setinde, ayni denetleyicilerle: (a) duz istemli dusuk maliyetli model, (b) ayni model + sistem
mekanizmalari (dis dogrulayici, hata iletisiyle yeniden deneme, sema kilidi), (c) referans model kac gorevde hangi
puani aliyor? Cikti gorev sinifi bazinda sayimdir; tek bir "esdegerlik" hukmu degildir.

## 2. Kollar

| Kol | Tanim |
|---|---|
| A | dusuk maliyetli model, yalniz gorev girdisi + baglam dosyalari |
| B | A ile ayni model + olculen mekanizma (skill / dogrulayici dongusu) |
| C | referans model, A ile ayni girdi |

Modelleri kullanici secer; adlar saglayici yanitindan kaydedilir. Bu dosyada model adi ONERILMEZ (guncel katalog
bu oturumda dogrulanmadi).

## 3. Metrikler

| Metrik | Tanim | Kaynak |
|---|---|---|
| Gorev puani | 5 / 3 / 0 (README rubrigi) | denetleyici |
| Toplam | puanlarin toplami / 150; sinif bazinda / 25 | hesap |
| pass@1 | ilk denemede 5 alan gorev sayisi / gorev sayisi | denetleyici |
| pass@k | k denemenin en az birinde 5 alan gorev sayisi / gorev sayisi | denetleyici |
| Bicim uyumu | gecen bicim olcutu (`json_*`, `regex`, `tablo_exact`) / toplam bicim olcutu | denetleyici |
| Halusinasyon orani | H sinifinda 0 alan gorev / 5 | denetleyici |
| Maliyet | kol basina USD | saglayici kullanim kaydi; yoksa `[ESTIMATED]` |
| Gecikme | istek basina duvar saati; p50, p95 | kosucu saati |
| Erisilebilirlik | 429 ve 5xx sayisi; tamamlanamayan gorev sayisi | kosucu |

## 4. Kosum kurallari

1. Her gorev, her kolda **k = 3** bagimsiz deneme; sicaklik ve azami cikti kollar arasinda ayni ve kayitli.
2. Sira: gorevler her kolda ayni sabit sirayla; kollar donusumlu (A, B, C, A, ...) ki saglayici yuk dalgalanmasi
   tek kola yigilmasin.
3. Zaman asimi gorev basina sabit (oneri: 120 s) -> 0 puan, ayrica sayilir.
4. 429 / 5xx: `retry_policy` ile en fazla 2 yeniden deneme; ikinci hatadan sonra gorev `TAMAMLANAMADI` (puanlanmaz,
   paydadan DUSULMEZ: toplamda 0 sayilir ve ayri raporlanir). Yeniden deneme firtinasi yok.
5. Butce tavani kosumdan ONCE yazilir (USD ve istek sayisi). Tavana ulasilinca kosum durur; yarim kosum
   `measurement_status = PARTIAL`.
6. Gizli gorevler yalniz son kosumda, istem / skill dondurulduktan (commit SHA) sonra kullanilir. Gizli sonuclara
   bakip istem degistirilirse gizli set tukenmis sayilir.
7. Ham cikti, denetleyici sonucu ve kullanim kaydi `SESSION` dizininde saklanir; yol + SHA256 karar kaydina yazilir.
8. Mock saglayici yalniz kosucunun kendi testidir; mock sonucu hicbir tabloya olcum olarak girmez.

## 5. Bu setle ne ayirt edilebilir (hesaplandi)

Orneklem kucuktur; asagidaki sayilar bu oturumda hesaplandi (Wilson %95 araligi, iki yonlu tam isaret testi).

| Gozlem | %95 aralik |
|---|---|
| 17 / 33 gorev | 0.35 - 0.67 |
| 26 / 33 gorev | 0.62 - 0.89 |
| 11 / 21 acik gorev | 0.32 - 0.72 |
| 6 / 12 gizli gorev | 0.25 - 0.75 |

| Farkli sonuclanan gorev cifti | p < 0.05 icin gereken tek yonlu sonuc |
|---|---|
| 5 | saglanamaz (5 / 5 -> p = 0.0625) |
| 6 | 6 / 6 (p = 0.031) |
| 8 | 8 / 8 (p = 0.008); 7 / 8 yetmez (p = 0.070) |
| 10 | 9 / 10 (p = 0.021) |

Sonuclar:
- Tek kolun orani yaklasik +-16 puan belirsizlikle bilinir (17 / 33 icin). Kollar arasi 10 puanlik fark bu setle
  ayirt EDILEMEZ.
- Acik sette sinif basina 3-4 gorev vardir (gizli setin sinif dagilimi bilinmiyor); sinif bazinda istatistiksel hukum verilemez, yalniz sayim raporlanir.
- Gizli alt set (12 gorev, toplamin %36'si) yalniz buyuk bir acik - gizli ucurumunu (asiri uyum isareti) gosterebilir.
- k = 3 deneme ayni gorevin tekraridir; bagimsiz gorev sayisini ARTIRMAZ.

## 6. Karar esikleri (onceden yazilir, sonuca gore degistirilmez)

| Hukum | Kosul |
|---|---|
| BENIMSE (B kolu) | B, A'ya karsi eslesmis isaret testinde p < 0.05 VE gizli sette B'nin puani A'dan dusuk degil VE H sinifinda B'nin 0 sayisi A'dan fazla degil |
| REDDET | B, A'dan dusuk toplam puan aldi ya da H sinifinda daha fazla 0 aldi |
| YETERSIZ_KANIT | digerleri (bu setin boyutuyla en olasi sonuc) |

C kolu yalniz referans sayimidir; A ya da B'nin C'ye "esit" oldugu hukmu bu setle verilemez (esitlik testi icin
orneklem yetersiz).

## 7. Gecerlilik tehditleri

- **Sizinti:** acik gorevler repodadir; ileride egitim verisine girebilir. Gizli set her gercek kosumdan sonra yenilenir.
- **Yazar yanliligi:** tum gorevleri tek bir ajan yazdi; gorevler o ajanin guclu oldugu bicimlere kayabilir.
- **Tavan / taban:** zorluk olculmedi; ilk kosumda tum kollarin ayni puani aldigi gorevler isaretlenir.
- **Denetleyici hatasi:** deterministik denetleyici dogru ama farkli bicimli yaniti 0 sayabilir. Her 0 puanin ham
  ciktisi ilk kosumda elle gozden gecirilir; denetleyici degisirse TUM kollar yeniden puanlanir.
- **Baglam farki:** `kaynak` dosyalari tum kollara ayni verilmezse karsilastirma gecersizdir.
- **Agac kaymasi:** gorevler `master @ a11c484`'e gore yazildi.

## 8. Yapilacaklar (bu PR'da YOK)

1. Kosucu + denetleyiciler (stdlib) + mock saglayici; kosucunun kendi self-test'i.
2. Girdi fixture'lari ve K gorevlerinin gizli birim testleri.
3. Anahtar: yalniz `.env`; deger log / rapor / journal'a yazilmaz.
4. Ilk kosum: yalniz acik 21 gorev, tek kol, denetleyici hatalarini ayiklamak icin; sonuc olcum sayilmaz.
