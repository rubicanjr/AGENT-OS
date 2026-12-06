# AI Engineer: matematik ve kodlama kıyası

**Durum: `NOT_RUN`.** Bir görevi bitirmek, başka bir sistemden iyi olmak ve bir topluluğun ilk %1’inde yer almak ayrı iddialardır. Bu belge üçünü nasıl ölçeceğimizi tarif eder; koşum veya eğitim kaydı değildir.

## Ön kayıt
- Karşılaştırma birimi sistem sürümüdür (model, istem, araç politikası, yürütücü); insanlar bu evrene dahil değildir. Rakip evrenini, örnekleme yöntemini, tarihi ve sürümleri sonuçları görmeden yaz.
- Matematikte sayısal sonuç, birim ve sınır durumlarını; kodda hata düzeltme, sağlam davranışı koruma ve gereksinim değişikliğini örnekle. Görev ailelerini, zorluğu, ağırlıkları, tekrar ve durma kuralını önceden sabitle.
- Aynı görevler, araç izinleri, başlangıç bağlamı, para/süre/çağrı ve yeniden deneme tavanları kullanılır. Farklı bütçede ham sonuçlar gösterilir, eşit bütçeli üstünlük ilan edilmez.
- Gizli sorular ve anahtar adaydan ve adayı ayarlayandan ayrı tutulur. Görev ailesinin yakın kopyaları da geliştirme setinden ayrılır. Sızıntıda set emekliye ayrılır; sonuç görüldükten sonra değişen ölçüt yeni set gerektirir.

## Kabul ve puanlama
| Alan | Geçmesi için gereken | Geçmeyen örnek |
|---|---|---|
| Matematik | Bağımsız cevap anahtarı; kesir/tamsayıda tam eşitlik, yaklaşık sonuçta önceden verilmiş tolerans ve birim. İstenen bütün alt koşullar doğru. | Değer doğru, birim yanlış; cevap yok; tolerans sonuç görüldükten sonra genişletilmiş. |
| Kodlama | Değişmez taban, izinli yollar, gerçek çıktı revizyonu, dış doğrulayıcının o çıktıda çalıştırdığı sabit kabul ve regresyon testleri. Hata düzeltmesinde aynı hedef test tabanda hatayı göstermeli. | İşçi “bitti” dedi, başka denemenin testi yeşil, dosya yok veya sağlam bir davranış bozuldu. |

Alan skoru = ilk denemede kabul edilen görev / planlanan görev. İki alan da ölçülmüşse birleşik skor iki oranın ortalamasıdır: matematikte 1/2, kodda 6/8 → %62,5. Birden çok assertion ya da yeniden deneme yeni görev değildir. Zaman aşımı ve aday hatası 0; eksik doğrulayıcı veya kesilmiş koşum `PARTIAL`, sıralama yok. Mock ve yedek sağlayıcı sonucu adayın ölçümü değildir.
Her kayıt: görev seti ve kimliği, deneme, sistem ve taban sürümü, çıktı ve doğrulayıcı özeti, değerlendirici, sonuç, maliyet ve süre. Kodda çıktı revizyonu ve değişen yollar; matematikte anahtar sürümü. Bilinmeyen maliyet sıfır değil `unknown` yazılır. Ofis dışındaki başarılı bir koşum ofisten teslim sayılmaz.

## “İlk %1” ne zaman söylenebilir?
`w/n` = kesin geçilen rakip sayısı / kıyastaki rakip sayısı (`n > 0`). Beraberlik paydada kalır: 97 galibiyet ve 3 beraberlik → 97/100. Seçilmiş bir liderlik tablosunda yalnız o tablo, tarih ve görev seti için konuşulur. Tek sistemin 300 ayarı, 300 bağımsız rakip değildir.
Sabit görev kümesinde, tanımlı evrenden bağımsız ve eş olasılıkla örneklenmiş rakipleri geçme olasılığı için önerilen eşik: **tek taraflı %95 kesin binom alt sınırı ≥ 0,99**. `w = 0` ise sınır 0; aksi halde `P[Binom(n, alt_sınır) ≥ w] = 0,05` çözülür. Tümü geçilirse sınır `0,05^(1/n)` olur: 298 rakipte `0,98999757` yetmez, 299 rakipte `0,99003085` yeter. Karşılaştırmadan önce yuvarlama.
Bu aralık yalnız rakip örneklemesinin belirsizliğidir. Yeni işlere genelleme için ayrı görev ailelerinde tekrar ve görev örneklemesine uygun belirsizlik analizi gerekir. Temsilî evren, bağımsızlık veya bütçe eşitliği yoksa dünya sıralaması **bilinmiyor**.

**Mevcut kanıtı okurken:** [D-149 seti](../05_skills/eval/README.md) açık görevleri ve gizli manifesti ayırır; gizli görev metni bu protokole girmez. Eski [ölçüm planındaki](../05_skills/eval/MEASUREMENT_PLAN.md) 5/3/0 rubriğini raporlarken azami toplamı *seçilen görev sayısı × 5* hesapla: 21 açık görev için 105; kayıtlı 33 görevin tamamı için 165. Bunlar azami rubrik puanlarıdır, ölçülmüş puan veya yüzdelik değildir. Buradaki ikili kabul hesabıyla karıştırma.
