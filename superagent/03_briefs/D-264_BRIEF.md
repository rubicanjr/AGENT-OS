# D-264 — Prova bulguları P-1, P-3, P-5: düğme kayması, durdurma izi, gönderim metni

Güncel taban: `master` `56b7d3e27b9519a1de73c9ff0e9003f9d807fc1c`; D-260 ve D-259 dalları gerekmez. İlk ölçümlerin tabanı: `490999822a6891c7494b512d8507463b4da7a525`. "Eski" satır numaraları bu tabana, "yeni" olanlar yamaya göredir.

## KARAR ID
D-264 · FULL_SECURE (korunan pilot ve kontrol yolları). P-2 ve P-4 (`ofis_guncelle.py`) bu kararda yoktur.

## ROL
ARCHITECT + BUILDER: Devin. Bağımsız inceleme zorunlu, uygulamadan önce YAPILMADI. Merge operatörün.

## HEDEF
- P-1: Kabul göründükten sonra yerine başka düğme gelmez.
- P-3: Yanıtı gelmemiş durdurma, ofis kapanıp açılınca kartta görünür; hiç durdurulmamış karta "durdurma istendi" yazılmaz.
- P-5: Ekran "gönderilmedi" sözünü yalnız kesinse söyler; belirsizse yeniden göndermeyi önermez.

## KANIT
- P-1: `office3d_console.js:389` (eski) sıra kapat, Durdur, İncelet, Kabul, Ret idi. Gerçek Chrome'da Kabul x943-993 iken 1,3-2,5 sn sonra aynı yere İncelet geldi.
- P-3: `office_pilot_durdur.py:23` (eski) sonucu yalnız bellekte tutar. Sağlayıcı "durduran kim" bilgisini vermez: `exit` ve `suspended` kendiliğinden de oluşur. Kalıcı kayıt olmadan ayrım yapılamaz.
- P-5: `office_control.py` (eski) her hatada aynı `503 pilot_unavailable` yanıtını verir.

## TASARIM
1. **P-1.** Sıra Kabul, Ret, İncelet, Durdur, kapat. Metnin sonuna satır sonu eklenir; düğmeler son metin satırının uzunluğundan etkilenmez.
2. **P-3.** `DELETE`'ten hemen önce `<token_dir>/pilot-durdur/<günlük kimliği>/<görev>` dosyası yazılır. Bellek boşsa dosyanın varlığı "istek gitmiş olabilir, bitiş bilinmiyor" demektir. Günlük, şema, eşitleme ve makbuzlar değişmez.
   - Dosyada yalnız zaman vardır; sağlayıcı kesin reddettiyse `red=yetki_yok` ya da `red=hiz_siniri` satırı da olur; oturum kimliği ve anahtar yoktur. İçerik yalnız ekrandaki nedeni seçer: boş, yarım ya da bozuk iz de "istek gitmiş olabilir" demektir ve kapanış kapısını değiştirmez. Belirsiz denemeden sonra gelen red kesin sayılmaz.
   - Yazılamazsa durdurma yine gider ve servis günlüğüne `iz_yazilamadi` düşer; ekran uyarır ve kart her okunduğunda iz yeniden yazılmaya çalışılır. Acil durdurma kayıttan önce gelir.
   - Kapanış kapısı (`engel`) izi de sayar; izli kartta beyansız kapanış 409 alır.
3. **P-5.** Sınır, `_gonder` içindeki rezervasyondur:

| Hatanın yeri | Sağlayıcıya istek | Ekran |
|---|---|---|
| Onaydan önce (kayıt okunamadı) | Bu istekte yok; öncesi bilinmez | "Bu istek gönderilmedi… daha önce gönderildi mi bilinmiyor" |
| `sha_al` (GitHub'a ulaşılamadı), rezervasyondan önce | Yok: kart ve claim yok, sağlayıcı çağrılmadı | "Gönderilmedi… yeniden gönderebilirsiniz" |
| Onaydan sonra kilit, eşitleme, sahipsiz claim | Bu istekte yok; öncesi bilinmez | "Gönderildi mi bilinmiyor. Yeniden göndermeyin" |
| Claim ya da ilk kart satırı yazılırken | Yok; ama görev kilitli kalır ve D-258 onu belirsiz sayar | Aynı |
| Sağlayıcı çağrısı kesildi | Belirsiz | Kart `submission_uncertain`; D-255 satırı bunu yazar |
| Sağlayıcı yanıtından sonra karta yazma | Gitti | "Gönderildi mi bilinmiyor…" |
| Tarayıcı yanıtı alamadı ya da metinsiz 5xx | Bilinmez | Aynı; ekran bu arada değişse de yazılır |

## P-3 SEÇENEKLERİ (durdurulmamış 6 kart durumunda, yeniden açılıştan sonra)

| Seçenek | Yanlış alarm | Yanıtsız durdurmayı gösterir mi |
|---|---|---|
| Bugün (`geçmişi bilinmiyor`, belirsiz kartlarda) | 3/6 | Çalışan ve sonucu gelmiş kartta hayır |
| Aynı metni bütün kartlarda göstermek | 6/6 | Ayırt etmez |
| Günlük dışında iz dosyası (seçilen) | Yeni metin 0/6; eski metin 3/6'da kalır | Evet |
| Günlüğe yeni kayıt türü | 0/6 | Evet; şema değişir, eski sürümün okuyamaması beklenir (ölçülmedi) |

Durumlar: çalışıyor, sonuç hazır, `suspended`, `exit` çıktısız, `exit` geçerli çıktılı, kota.

## DONDURULMUS
Allowlist dışındaki her dosya; özellikle `scripts/ofis_guncelle.py`, günlük şeması, izleyici, eşitleme, kilit aracı.

## TRAP LISTESI
T1-T16 geçerlidir. Özellikle T4, T5, T6, T9.

## LIMIT + HEDEF
Sınırlar allowlist'tedir. LIMIT SUPERSESSION: `office_pilot_durdur.py` 300->440, `office_control.py` 775->785, `office3d_console.js` 760->770; yeni `test_pilot_iz.py` 455. Neden: iz ve geçici okuma hatası, dört gönderim metni ve gelecek değişikliğe pay.

## ARTEFAKT LISTESI
Allowlist'teki `unfrozen` yolları.

## SELF-TEST LISTESI
`tools/test_pilot_iz.py`: I1-I21 (iz kalıcılığı, geçici hata, erken bitiş, inceleme, kesin red, sonradan yazma, dizin izni) ve G1-G7 (gönderim kesinliği/belirsizliği; G7 sahipsiz claim'in sha_al yolunu erişilmez kıldığının kanıtı).
`scripts/office3d_d264_test.mjs`: Q1-Q5 düğme sırası, B1-B8 metinler, C1-C2 inceleme belirsizliği, S1-S3 kaydedilemeyen durdurma uyarısı.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: windows]` İz klasörünün izin ayarı ilk durdurmada PowerShell çalıştırır; süresi ölçülmedi.
- `[CAPABILITY_GAP: baska_makine]` İz yalnız durdurmanın yapıldığı bilgisayardadır.
- `[CAPABILITY_GAP: iz_dizin_izni]` İz klasörünün izni, yeni klasörde de, `DELETE`'ten sonra kurulur ve süreç başına bir kez denetlenir. İstek gecikmez; durdurma yanıtı Windows'ta gecikebilir ve o ana kadar klasörde üst klasörün izni geçerlidir. Ortak `token_dir` iznine dokunulmaz.
- `[CAPABILITY_GAP: iz_ve_surec_birlikte_kaybi]` Disk hiç yazılamazken ofis kapanırsa durdurmanın denendiği yeniden açılışta görünmez; sonraki deneme reddedilirse ekran onu kesin gösterebilir. Kapanana kadar ekran uyarır.
- `[CAPABILITY_GAP: iz_temizligi]` İz dosyaları silinmez; durdurulan görev başına bir küçük dosya kalır.
- `[CAPABILITY_GAP: eski_surum]` D-264 öncesi durdurmaların izi yoktur; eski metin geçerli kalır.
- `[CAPABILITY_GAP: sonuc_kalici_degil]` Yalnız deneme kalıcıdır. Bitişi görülmüş durdurma da yeniden açılışta "belirsiz" görünür; Durdur'a basmak bitişi yeniden okur.
- `[CAPABILITY_GAP: durdur_kapat]` Durdurma bitince Durdur kaybolur ve kapat onun yerine gelir. Kapatma ayrıca iki bilgi ve iki onay ister.
- `[CAPABILITY_GAP: d205]` Eski D-205 gönderiminin 503 gövdesi değişmedi (`test_R6` tam eşitlik ister); konsol onaylanmış istekte her zaman "bilinmiyor" yazar.

## REDDEDILENLER
- İz yazılamazsa durdurmayı reddetmek: acil durdurmayı disk hatasına bağlar.
- Düğmeleri metnin üstüne taşımak: karar, özet okunmadan önde görünür.
- 503'ü metne göre konsolda ayırmak: konsol rezervasyonun yapılıp yapılmadığını bilemez.

## CIKTI
Yama ve `D-264_REPORT.md`. Commit, PR ve canlı deneme bu işin dışındadır.
