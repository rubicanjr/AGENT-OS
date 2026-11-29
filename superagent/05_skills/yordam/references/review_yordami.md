# REVIEW YORDAMI — D-178

Metin ARCHITECT ciktisidir (D-178 brief §4); yeniden yazilmadi, yapilandirildi.

## Girdi

`reviewed_sha` daima **dalin anlik HEAD'inden** alinir (`git rev-parse HEAD`), brief'ten ya da hafizadan degil.

## Kayit semasi (D-175 K1–K4, zorunlu)

`builder_model`, `reviewer_model` (string, bos degil, <=120 karakter), her ikisi de raporda metin olarak gecer; `kanit` >=3 kayit, her biri `{komut: <=300 string, exit: int ve bool DEGIL}`; her komut raporda metin olarak gecer.

**Bilinen bosluk:** K4 komut metnini arar, **cikis kodunu aramaz**. K5 onerisi acik backlog kalemidir.

## Mutasyon rutini (zorunlu)

En az **bes** bagimsiz mutasyon. Her biri icin:

1. Mutasyonu uygula
2. Testin **KIRMIZI** oldugunu gor ve cikis kodunu yaz
3. Geri al
4. Testin **YESIL** oldugunu gor ve cikis kodunu yaz

Yakalanmayan mutasyon **acik bulgudur**, dipnot degil. Rapora "MUT-n yakalanmadi" diye yazilir ve bir sonraki karara tasinir.

## Bulgu seviyeleri

- **YUKSEK** — merge engeli
- **ORTA** — kapatilmali, ya bu kararda ya acikca devredilerek
- **DUSUK** — beyan yeter

**Devredilen bulgu, hedef karar acilmadan kapanmis sayilmaz.** D-160'in dort bulgusu D-157/D-166/D-169'a devredildi; ucunun de karar satiri bugune kadar yazilmadi (OF-020).

## Bagimsizlik dereceleri — oldugu gibi beyan et

| Derece | Anlami |
|---|---|
| Ayni oturum | Bagimsiz DEGIL |
| Ayri oturum, ayni model | Oturum ayrimi var, baglam ayrimi belirsiz (kalici hafiza tasiyabilir) |
| Ayri model | Heterojen dogrulama |
| Ayri taraf + ayri model | En guclu |

Review kaydinda hangisinin gecerli oldugu **yazilir**. "Bagimsiz" kelimesi derece belirtmeden kullanilmaz.

## Kalici kusur (beyan edilmeli)

Brief'i yazan taraf ile review'u yapan taraf cogu kararda ayni. D-167 O-2, D-168, D-170, D-171, D-172 — **bes tekrar**. Faz A'yi olcen yerel arac YOK. Her review raporu bu durumu §0'da beyan eder.

## Kapi kurallari — D-183 §6 (kural + neden + dogdugu olay)

1. **Kural:** Her `kanit[].komut` degeri review raporunda BIREBIR metin olarak gecer (`ci_gate.py:383`).
   **Neden:** Kapi kanit ile rapor arasindaki baglantiyi metin eslesmesiyle olcer; raporda gecmeyen komut kanit degil, iddiadir.
   **Dogdugu olay:** D-182 EK — raporda gecmeyen bir kanit eklendi, kapi FAIL verdi.

2. **Kural:** `report_sha256`, `D-NNN_INDEPENDENT_REVIEW.md` dosyasinin sha256'sidir; rapor her degistiginde yeniden hesaplanir.
   **Neden:** Kayit raporun o anki icerigine baglanir; eski sha ile yeni rapor birbirini dogrulamaz.
   **Dogdugu olay:** D-182 EK.

3. **Kural:** `reviewed_sha` head'in ATASI olmali, esiti degil (`ci_gate.py:385`).
   **Neden:** Review'dan sonra kapanis yollari (rapor, DECISION_LOG) eklenebilir; esitlik sarti bu yasal akista bozulur, ata sarti bozulmaz.
   **Dogdugu olay:** Tek olay YOK (D-183 brief'te olay kaydi yok; kontrol kapida surekli olculur).

4. **Kural:** Squash merge bu zinciri kirar; dallar silinmez, her kapanan karar icin `review/D-NNN` etiketi atilir.
   **Neden:** Dal silinince review'in baglandigi commit erisilemez olur; kayit dosyada kalir ama kanit zinciri kopar.
   **Dogdugu olay:** 2026-11-26 prune'inda 18 kaydin hicbiri kaybolmamisti ama hepsi erisilemezdi (etiket push'u 129 nesne yazdi).

5. **Kural:** `reviewed_sha` gercekten incelenen commit olmali; bayat remote-tracking ref'ten okunmaz.
   **Neden:** `FETCH_HEAD` ya da remote-tracking ref bayat olabilir; olcum yanlis commit'e baglanirsa review hukmsuz kalir.
   **Dogdugu olay:** D-180 — `FETCH_HEAD` okundu ama sha bayat ref'ten alindi; kapi yakaladi.

6. **Kural:** Mutasyon testi karar govdesini olcer, girdi ayristirma katmanini olcmez; her arac en az bir hatali tip, bir eksik alan ve bir tuhaf noktalama ile kosturulmali.
   **Neden:** Kusurlarin buyuk bolumu ayristirma katmaninda cikar; orasi olculmeden mutasyon rutini yanlis guven verir.
   **Dogdugu olay:** D-182 — dort kusurun dordu de girdi katmanindaydi ve claude'un review'u hicbirini bulmadi.

7. **Kural:** Dogru yeri bulmak sonuc degildir; tespit edilen yol gercekten incelenir.
   **Neden:** Yonlendirme dogru olsa bile bakilmayan yolda kusur kalir; rapor metni gercek olcumle ayni olmak zorundadir.
   **Dogdugu olay:** Ayni review (D-182) "kacan uc mutasyonun ucu de arguman ayristirma yolunda" yazdi, sonra o yolun icine bakmadi; kusur tam oradaydi.

8. **Kural:** ARCHITECT'in yazdigi kayit dosyalari da (review JSON, DECISION_LOG satiri) olculmeden gonderilmez.
   **Neden:** Kayit dosyasinin kendisi kusurluysa kapi ya yanlis tarafi cezalandirir ya da gecersiz kaydi gecirir.
   **Dogdugu olay:** D-182 EK (madde 1 ile ayni kok).
