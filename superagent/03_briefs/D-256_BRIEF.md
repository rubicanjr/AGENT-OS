# D-256 · BUILDER yazarken gömlek kolunun bozulması

## KARAR ID
D-256 · FULL_SECURE (korunan yol `office3d/**`) · taban `master` 70faf98. D-253, D-254 ve D-255 taslakları kendi konularına ayrılmıştır.

## ROL
Devin ARCHITECT ve BUILDER. PR'ı ayrı oturum açar, inceleme bağımsızdır, merge kullanıcıdadır.

## HEDEF
Operatör, canlı ofiste BUILDER yazarken dirseklerin kırık, gömlek kolunun yelpaze gibi açık göründüğünü bildirdi (2026-12-24).
Kol kumaşı yazma pozunda yırtılmadan ve ezilmeden bükülsün. Eller klavyede, ön kol masanın üstünde kalsın; diğer davranış değişmesin.

## KANIT
Taban kodda (`office3d/office3d_layout.js`) üç olası neden tek tek değiştirilip ölçüldü. Model sentetiktir: gövde ve kolları bitişik tek gömlek.
Her hücre: koldaki en büyük kenar uzaması / en küçük kesit oranı / gömlek kenarlarının %99,5'inin uzaması. İdeal 1 / 1 / 1.

| Değişiklik | Gerçeğe yakın | Bol kol | Dar açı |
|---|---|---|---|
| Taban | 4,77 / 0,53 / 4,12 | 14,50 / 1,22 / 10,32 | 4,55 / 0,54 / 4,66 |
| 1: yalnız `pole` aşağı | 4,53 / 0,75 / 3,63 | 14,04 / 1,22 / 9,79 | 4,34 / 0,72 / 3,84 |
| 2: yalnız avuç burulması kapalı | 4,66 / 1,02 / 3,46 | 14,04 / 1,36 / 10,14 | 4,50 / 1,00 / 3,60 |
| 3a: yalnız dirsek geçişi geniş | 4,77 / 0,50 / 4,10 | 14,50 / 1,22 / 10,32 | 4,55 / 0,49 / 4,66 |
| 3b: yalnız kol sınırı geniş | 2,12 / 0,57 / 5,22 | 2,54 / 0,58 / 5,12 | 2,20 / 0,58 / 6,70 |
| 3b + 2 | 1,73 / 0,90 / 3,01 | 1,88 / 0,92 / 2,96 | 1,61 / 0,95 / 4,32 |
| Bu karar | 1,63 / 0,90 / 1,93 | 1,83 / 0,90 / 1,88 | 1,55 / 0,92 / 2,12 |

Teşhis (sentetik modelde):
- **Yelpaze:** `weigh` kolun iç yüzünü sabit bir mesafeyle (`0.055 * h`) gövdeye bağlar. Kol öne gidince o köşeler gövdede kalır, kumaş uzar.
- **Kırık dirsek:** avuç yaklaşık 170 derece döner, bunun %60'ı dirsekte tek adımda verilir. Doğrusal kaplama kesiti yarıya indirir.
- `pole` ve `fore` genişliği ana neden değildir.

## TASARIM
1. `sleeveEdges`: omuzdan ele 24 yükseklik diliminde kol ile gövde arasındaki boşluğun ortası bulunur; kol sınırı oradan geçer.
   Boşluğun olmadığı koltuk altında en yakın sınır kullanılır, geçiş yukarı doğru kademeli genişler. Hiç boşluk yoksa eski sabit sınır sürer.
2. Kol başına iki yerine altı kemik: omuz, dirsek ve her birine bağlı iki dönme kemiği. Dönme kemikleri yalnız kol ekseninde döner.
3. Dirsek yalnız bükülür. Avuç dönüşü omuzdan bileğe beş eşit adımda dağılır ve başparmak yukarıdan geçer; iki kol aynı yönde açılır.
4. Klavye el hedefi 2 cm yükselir (`DESK_H + 0.04` -> `0.06`); ön kol kumaşı masaya girmesin diye.
5. Yazma pozu dışında dönme kemikleri sıfırdadır. Bacak, gövde, hedef seçimi ve diğer dört rolün yolu değişmez.

## DONDURULMUS
İzin listesi dışındaki her yol. Özellikle `office3d_anim.js`, `office3d.js`, `serve.py`, `scripts/office3d_d248_test.mjs` ve PR #109 (D-252) dosyaları.

## TRAP LISTESI
`superagent/00_charter/TRAP_LIST.md` T1-T16 geçerlidir. Tehditler:
- Yanlış boşluk seçimi: seyrek köşeli modelde gövde içindeki aralık boşluk sanılabilir. En az `0.01 * h` aralık aranır; gerçek modelde yazma pozunda görülmedi.
- Bozuk modelde sahnenin düşmesi: D-248'in rijit davranışa dönüşü aynen sürer (D-248 testi R7).
- Sahte kabul: sentetik sonuç gerçek model sonucu gibi yazılmaz.

## LIMIT + HEDEF
Sınırlar `D-256_allowlist.json` içindedir. `office3d_layout.js` limiti 310 -> 360 (supersession); teslimde 342 satır.

## ARTEFAKT LISTESI (tek tek sayili)
1. `office3d/office3d_layout.js` · kol sınırı, kol kemikleri, yazma pozu
2. `scripts/office3d_d256_test.mjs` · yeni test
3. `scripts/ci_verify.sh` · tek test satırı
4. `scripts/office_verifier_d256.ps1` · D-251 doğrulayıcısının (D-139 şablonu) kopyası
5. `superagent/03_briefs/D-256_BRIEF.md`
6. `superagent/03_briefs/D-256_allowlist.json`
7. `superagent/03_briefs/D-256_REPORT.md`
8. `superagent/04_docs_memory_context/qa_reports/D-256.json`

## SELF-TEST LISTESI
Üç sentetik gövdede ölçülür. Kemik düzenine değil, poz verilmiş köşelere bakar; bu yüzden taban kodda da koşar.
K1 Kol kumaşı en çok 2 kat uzar.
K2 Kol kesiti özgün boyunun en az %85'i.
K3 Gömlek kenarlarının %99,5'i 2,5 kattan az uzar.
K4 Ön kol kumaşı masaya 1 cm'den fazla girmez.
K5 El klavyede, sapma < 6 cm.
K6 İki kol simetrik.
K7 Tuş vuruşunda köşe karede 2 cm'den fazla atlamaz.
K8 Yürü, otur, yaz, kalk boyunca K1 sınırı korunur.
K9 Yürü, otur, yaz boyunca el karede 30 cm'den fazla atlamaz.
Regresyon: `office3d_d248_test.mjs` değişmeden 39/39.

## OPERATOR KABUL ADIMI (merge öncesi, kullanıcı PC'sindeki modelle)
BUILDER yazarken önden, yandan ve üstten bakılır: kolda yelpaze, dirsekte kırık, masaya giren ön kol olmamalı. Gerçek modelle bulutta görüntülendi (rapor); operatör onayı ve operatörün Windows'u `UNVERIFIED`.

## CAPABILITY GAPS
- [CAPABILITY_GAP: gercek_glb_ci_yok] Gerçek BUILDER modeli Git dışındadır, CI onu ölçemez. Testler sentetik modeldedir; gerçek model ölçümü raporda, tek pozdadır.
- [CAPABILITY_GAP: parmak_animasyonu_yok] D-248'den sürer; eller tek parça hareket eder.
- Kalkarken eller klavyeden tek karede ayrılır (yaklaşık 0,6 m). Tabanda da aynıdır, bu kararda değişmedi.

## REDDEDILENLER
- `pole` değerini indirmek: uzamayı çözmez, ön kolu masaya sokar (ölçülen en kötü boşluk -2,2 cm -> -5,2 cm). Dirsekler bu yüzden hafif açık kalır.
- Yalnız kol sınırını sabit bir değerle genişletmek: koltuk altındaki uzama kötüleşir (%99,5: 4,12 -> 5,22).
- Çift kuaterniyon kaplama: `vendor/three.module.min.js` gölgelendiricisini değiştirmek gerekir.
- GLB'yi yeniden iskeletlemek: varlık ve `serve.py` özetleri değişirdi.

## CIKTI
Yama, rapor, QA öz değerlendirmesi, önce/sonra görüntüler. Commit, verify kaydı ve denetim yapılmaz.
