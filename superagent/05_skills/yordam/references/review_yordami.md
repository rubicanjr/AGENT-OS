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
