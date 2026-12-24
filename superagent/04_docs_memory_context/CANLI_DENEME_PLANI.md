# Tek birleşik canlı deneme planı

> **TASLAK.** Taban: `master` `a0370d30db274c24d509c0ef4bef2a92e7332cbe`, 2026-12-24. Yazan: Devin (BUILDER). Bu belge fazı kapatmaz, kabul yerine geçmez ve uygulama izni vermez.

**Deneme yapılmadı.** Başlaması için operatörün ayrı onayı gerekir. Bu onay görev göndermeyi, bir oturumun durdurulmasını, geri almayı ve aşağıdaki ACU sınırını kapsar.

## Hangi maddeyi nasıl etkiler

| Madde | Bu denemeden çıkan kanıt | Sonuç |
|---|---|---|
| 7 | Tekrar sınırı ve geri alma canlı; PC kapalı müdahalesiz görev; durdurma ve devam | Bütün koşullar geçer ve operatör kabul ederse kapanır |
| 5 | BUILDER'ın bekleme, yürüme, oturma, yazma ve kalkma videosu | Kapanmaz: özel modelli diğer dört rol eksik |
| 8 | Geri alma ölçüsü (6) | Kapanmaz: diğer ölçüler ve eşik onayı eksik |
| 6 | Yok | Görevin kendi CI sonucu ve bağımsız incelemesi bu yolla üretilemez |
| 3 | Yok | Açılış görünümü önce operatör kararı ve kod ister |

Aynı deneme D-253, D-254 ve D-255'in canlı kabul adımlarının bir bölümünü de karşılar. O işlerin kalan adımları kendi brief'lerinde sayılır.

## Başlama koşulları (hepsi)
1. D-253, D-254, D-255 ve geri dönüş komutu merge edilmiş; son commit'in CI'ı yeşil. Bu tabanda dördü de yoktur.
2. Ofis bu commit'te çalışıyor. Geri dönülecek sürüm de D-252, D-253, D-254 ve D-255'i içeriyor; daha eski sürümde Durdur ve kapanış kapısı yoktur, ona dönülmez. Provada `7bfe484` D-254 günlüğünü Linux'ta okudu; D-253 günlüğü ve Windows `UNVERIFIED`. Gerekirse yalnız belge değiştiren bir sonraki sürüm beklenir.
3. `pilot-state` dalında silme ve force push engelli.
4. Günlük taşıma D-253 adımlarıyla yapılmış; yerel ve bulut günlüğünün SHA256 değeri aynı; açık kart yok.
5. Ücretli ek kullanım kapalı ve kota yeterli. Görülemiyorsa deneme başlamaz.
6. Deneme boyunca merge yapılmaz; `stable` ilerlerse güncele dönüş başka bir SHA'ya gider ve 10. adım ölçülemez.

## Bütçe
İki görev, her biri en çok 1 ACU: **2 ACU**. Görev 2 bilgisayar kapanmadan biterse yalnız o görev bir kez yinelenir. **Mutlak üst sınır 3 ACU, ek ödeme 0 USD.** İnceleme görevi açılmaz. Gerçek tüketim sağlayıcı ekranından okunur; okunamazsa "bilinmiyor" yazılır.

## Operatörün işi: 4 adım

| No | Adım | Yaklaşık süre [ESTIMATED] |
|---|---|---|
| O1 | Bu planı ve bütçeyi tek mesajla onayla | 2 dk |
| O2 | Ajan söyleyince Wi-Fi'ı kapat, 1 dakika sonra aç | 2 dk |
| O3 | "Bilgisayarı kapatabilirsiniz" görünce tam kapat; en az 15 dakika sonra aç ve `OFIS_AC`'a tıkla | 20 dk |
| O4 | Kanıt tablosunu ve videoyu görüp Kabul veya Ret yaz | 5 dk |

Diğer adımları, operatör makinesine erişim onayı alan ajan yürütür. Ajan erişemezse onları operatör yapar.

## Akış

| Adım | Yapılan | Kaydedilen kanıt | Geçme koşulu |
|---|---|---|---|
| 1 | Commit, iki günlük SHA256 değeri, saat ve açık kart sayısı yazılır | Komut çıktısı | Başlama koşulları tamam |
| 2 | Klasik görünümde ekran kaydı açılır; BUILDER 10 sn beklerken çekilir | Video | Anahtar veya oturum bağlantısı görünmez |
| 3 | Görev 1 gönderilir: uzun süren salt okunur sayım | Kart, sağlayıcı oturumu | 1 oturum; BUILDER yürür, oturur, yazar |
| 4 | Aynı görev kimliği aynı metinle yeniden gönderilir | Kart, oturum listesi | Var olan kart döner; oturum sayısı 1 kalır |
| 5 | O2: ağ kesilir. Kesikken başka kimlikle bir görev denenir. Ret açık karttan (`pilot_busy`) gelir, ağ davranışını göstermez | Ekran, oturum listesi | Yeni oturum 0; son okuma eski görünür |
| 6 | Ağ gelir; 2 dakika beklenir | Kart | Görev 1 aynı oturumdan okunur; ağsız denenen görev kendiliğinden gönderilmez |
| 7 | "Durdur" ile Görev 1 durdurulur; BUILDER'ın kalkışı çekilir. Yanıt gelene kadar (en çok 90 sn) `OFIS_KAPAT` çalıştırılmaz | Servis günlüğü, sağlayıcı ekranı, video | Yalnız bu oturum biter; okunan bitiş `exit` veya `error` |
| 8 | Kart ekranın istediği yolla kapatılır, video biter | Kart | Açık kart 0 |
| 9 | Açık kart 0 doğrulanır, `OFIS_KAPAT`; geri dönüş komutu çalışır, ofis eski sürümle açılır | İki SHA, doktor çıktısı, günlük SHA256 | Beklenen eski SHA; üç servis sağlıklı; günlük değişmedi |
| 10 | `OFIS_KAPAT`; güncel sürüme dönülür, ofis açılır | Aynı kayıtlar | 1. adımdaki SHA; üç servis sağlıklı; günlük değişmedi |
| 11 | Görev 2 gönderilir; O3 uygulanır | Kapanma ve açılma saati, bulut commit saati | Sonuç bilgisayar kapalıyken yazılır; elle tetikleme 0 |
| 12 | Ofis açılınca pano okunur; düğmeler görününce 5 sn beklenir, kart karara bağlanır. "1 ACU harcar" penceresi çıkarsa İptal | Kart, iki günlük SHA256 | 90 sn içinde görünür; tek oturum; günlükler eşit |
| 13 | O4 | Kabul satırı | Operatör kararı |

Görev 2, 7. adım yanlış sonuç verirse hiç gönderilmez; bu yüzden durdurma önce denenir.

**Görev metinleri:** Görev 1 ve 2, sabit kaynak commit'te `superagent/` altındaki her Markdown dosyasının satırlarını tek tek sayıp toplam vermeyi ister. Dosya değişmez, kişisel veri yoktur. Doğru cevap önceden komutla hesaplanır. Görevin bilgisayar kapanana kadar süreceği ölçülmedi: `UNVERIFIED`.

## Durma koşulları
Aşağıdakilerden biri olursa yeni görev gönderilmez, kanıt saklanır ve operatöre dönülür:

1. Bir görev için ikinci sağlayıcı oturumu açılır.
2. Başka bir oturum durur ya da durdurulan oturumun bittiği doğrulanamaz.
3. Toplam sınır 3 ACU'ya ulaşır, ek ödeme görünür ya da kota okunamaz.
4. Günlük SHA256 değeri beklenmedik biçimde değişir veya iki günlük ayrışır.
5. Geri dönüşten sonra bir servis sağlıklı açılmaz. Önce güncel sürüme dönülür.
6. Ekranda anahtar görünür. Kayıt paylaşılmaz, anahtar yenilenir.
7. Kart `submission_uncertain` olur. Görev yeniden gönderilmez; sağlayıcı kaydı aranır.
8. Açılıştan 30 dakika sonra Görev 2'nin sonucu yoktur. Elle tetiklenirse PC kapalı koşulu geçmemiş sayılır.

Zorla silme, günlük düzenleme ve `git reset --hard` hiçbir durumda kullanılmaz.

## Bu denemenin göstermeyeceği
- **Gönderme cevabı kaybolursa** ne olduğu canlı üretilmez; zamanı elle tutturulamaz. Bu yol yalnız sahte sağlayıcı testiyle kalır. Operatör, 4-6. adımları "tekrar sınırı" için yeterli saymazsa madde 7 kısmi kalır.
- Tek deneme uzun süreli güvenilirliği kanıtlamaz.
- Video yalnız BUILDER'ı kapsar. D-256'nın kabul edilen kusurları (koltuk altı, parmaklar, ellerin bir anda ayrılması) videoda görünebilir; operatör bunları bilerek karar verir.

## Madde 8 ile sırası
Bu deneme, madde 8'in önerilen 10 görevlik ölçüm penceresinden **önce** yapılmalıdır. Pencere içinde yapılırsa bilerek durdurulan görev başarısız sayılır.

## Kayıt
Sonuç `PILOT_MADDE7_KABUL.md` sonuna ek olarak yazılır; eski metin değişmez. Her satırda commit, saat, görev kimliği ve sonuç bulunur. Yüzde yalnız operatör kabulünden sonra değişir.

## Prova (2026-12-24, Linux, sahte sağlayıcı)
İkinci prova `d-268-jwt` `a8ea0a7` üzerinde yapıldı. 1-10. adımların ölçülebilen koşulları geçti: Görev 1 için tek oturum, tek gönderme ve tek durdurma isteği; geri ve ileri geçişte günlük SHA256 değeri değişmedi.

İlk provanın bulgularından P-1, P-2, P-3 ve P-5 kapandı. **P-4 kısmen açık:** `stable` ilerlerse güncele dönüş başka SHA'ya gider. Bu yüzden 1. adımdan önce `git config --local agentos.guncelleme off` çalıştırılır, deneme bitince eski değerine alınır.

Yeni bulgular 1 orta, 5 düşük. Orta olan: sağlayıcının özetinde gizli değer varsa ekranda açık görünür (Y-1); 6. durma koşulu geçerlidir. 9. adımda açık kart sayısı elle doğrulanır, çünkü geri dönüş komutu karar bekleyen kartı reddetmez.

11-12. adımlar (D-253), Windows, gerçek sağlayıcı, BUILDER'ın yazma ve kalkma hareketleri ölçülmedi.
