# BRIEF TEMPLATE — standart karar brief iskeleti (D-116)

> D-114/D-115 dersi: artefakt listesi ve devam promptunda isler TEK TEK sayilir;
> "kalan isler" muglak birakilmaz. Asagidaki her baslik doldurulur veya `YOK` yazilir.

## KARAR ID
D-xxx · tek satir.

## ROL
Bu turda kim calisiyor? ARCHITECT | BUILDER | VERIFIER | COMMITTER.
Yetki disi eylem istenirse REDDET ve bildir.

## HEDEF
Ne uretilecek, neden, hangi kanitla. Tek paragraf.

## KANIT
Onceki kararlar / disk hatalari / dis referanslar (ornek: D-114, D-115, v9).
Uydurma atif YASAK; her iddia kanitli veya `[ESTIMATED]`/`[CAPABILITY_GAP]` etiketli.

## DONDURULMUS
Degismeyecek dosyalar listesi (0 satir). Bu dosyalara yazim istenirse REDDET.

## TRAP LISTESI
- TRAP-T1: donmus dosyaya ekleme istenirse REDDET.
- TRAP-T2: QA skoru YALNIZ 5/3/0, 8 kriter, total = puan toplami.
- TRAP-T3: PowerShell'de placeholder YASAK + mutlak yol.
- TRAP-T4: olculmeyen sayiyi olcum gibi yazma.
- TRAP-T5 (INC-06): limiti TAM doldurma, pay birak.
- TRAP-T6: verify artefaktini BUILDER yazamaz; istenirse REDDET ve bildir.

## LIMIT + HEDEF
Her artefakt icin `dosya: limit <=N, hedef <=M`. Satir sayisi teslim oncesi olculur.

## ARTEFAKT LISTESI (tek tek sayili)
1. `yol/dosya_1` — tur + limit.
2. `yol/dosya_2` — tur + limit.
3. `yol/qa_reports/D-xxx.json` — self-report.
(Her artefakt ayri satir; toplu "su dosyalar" yazimi YASAK.)

## SELF-TEST LISTESI
R1..Rn — her test tek satir, beklenen sonuc acik. Kosum exit kodlari raporlanir.

## CAPABILITY GAPS
Kapatilamayan yetenekler; her biri `[CAPABILITY_GAP: ad]` etiketiyle.

## REDDEDILENLER
Kapsam disi birakilan istekler ve gerekcesi (silent gap YOK).

## CIKTI
Yollar + satir + SHA256 + self-test + QA self-report + TRAP raporu.
Commit/verify/denetim kimin isi oldugu yazilir (BUILDER bunlari YAPMAZ).
