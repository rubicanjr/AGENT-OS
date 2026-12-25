# Madde 8 — ölçüler ve başarı eşiği taslağı

Durum: **TASLAK.** Taban: `master` `70faf989b827b9dfb93e0d6161211626c236ca47`, 2026-12-24. Yazan: Devin (BUILDER).
Bütün eşikler **ÖNERİ**'dir; operatör onaylayana kadar kabul ölçütü sayılmaz. Bu belge madde 8'i kapatmaz.

Ölçüt (`superagent/ROADMAP_EXECUTION_PLAN.md` satır 44, değişmedi): "Model yönlendirme ve kota aşımında davranış, gözlem ve denetim
kayıtları, sürüm geri alma ve kalite regresyonu ölçülür. İyileştirme önerileri bağımsız kabulden geçer."

## Özet

| Ölçü | Bugünkü değer | Eşik (ÖNERİ) |
|---|---|---|
| 1. Model yönlendirme kaydı | Veri yok | Görevlerin %100'ü |
| 2. Kota aşımında güvenli durma | Canlı veri yok | 1 canlı deneme, 0 ihlal |
| 3. Denetim zinciri | 20/20 satırda kaynak SHA var | Kartların %100'ü |
| 4. Geciken görevin görünmesi | Ölçülmedi | Gecikenlerin %100'ü |
| 5. Harcama kaydı | Görev başına kayıt yok | Görevlerin %100'ü |
| 6. Sürüm geri alma | Canlı veri yok | 1 tam gidiş-dönüş |
| 7. Test sayısı regresyonu | Liste 30 modül | 0 düşüş |
| 8. Görev sonucu kalitesi | 1 kabul edilmiş genel görev | 10 görevde en az 9 doğru |
| 9. İyileştirmelerin bağımsız kabulü | 64/64 kayıt biçimce geçerli | %100 |

**Ölçüm penceresi (ÖNERİ):** onaydan sonra verilen ardışık ilk 10 genel (GEN) görev. Görev seçilip atlanmaz; başarısız ve durdurulan
görev de paydada kalır. 10 sayısı ölçülmüş bir gereksinim değildir: maliyeti düşük tutan en küçük yuvarlak örnektir.

## 1. Model yönlendirme kaydı

- **Tanım:** Görevi hangi modelin yaptığının ve bu seçimin nedeninin görülebilmesi.
- **Veri kaynağı:** Bugün yok. Ofis görevinin istek gövdesinde model alanı yok (`tools/office_pilot.py:663-664`). `tools/agent_runner.py:96-103` seçim ve yedek listesi tutuyor, ama ofis görevleri bu modülü kullanmıyor.
- **Sayım:** Model adı ve seçim nedeni kayıtlı görev / penceredeki görev. Sağlayıcı adı vermiyorsa "bilinmiyor" yazılır ve geçmemiş sayılır.
- **Eşik (ÖNERİ):** %100.
- **Gerekçe:** Kayıt kural işidir, istatistik değildir; tek eksik kayıt o görevde yönlendirmeyi denetlenemez yapar.
- **Önce gereken karar:** Ofiste model seçimi olacak mı? Olmayacaksa ölçüt satırını operatör ayrı kararla değiştirmelidir; bu taslak ölçütü değiştirmez.

## 2. Kota aşımında güvenli durma

- **Tanım:** Kota dolduğunda görev ücretli kullanıma geçmez, ikinci oturum açmaz ve nedeni kartta görünür.
- **Veri kaynağı:** Kart satırları ve sağlayıcının oturum listesi. Bugün yalnız ön koşul var: kota onayı yoksa görev gönderilmez (`tools/office_pilot.py:77-79`). Gerçek kota aşımı kaydı yok; sağlayıcının bu durumda ne döndürdüğü resmî belgelerde bulunamadı.
- **Sayım:** Her ihlal ayrı sayılır: ücretli kullanım, ikinci oturum, nedensiz kart.
- **Eşik (ÖNERİ):** En az 1 canlı kota aşımında 0 ihlal. Sahte sağlayıcıyla yapılan test ayrı yazılır, canlı deneme yerine geçmez.
- **Gerekçe:** Tek ihlal bile harcama doğurur. Tek deneme yeterli tutuldu, çünkü kotayı bilerek doldurmak maliyetlidir.

## 3. Denetim zinciri

- **Tanım:** Her görevin baştan sona aynı görev kimliği ve kaynak SHA ile izlenebilmesi.
- **Veri kaynağı:** `pilot-state` dalındaki `pilot.jsonl` ve operatörün yerel günlüğü.
- **Sayım:** Başlangıç satırı, 40 haneli kaynak SHA'sı, sonuç satırı ve operatör kapanışı tam olan kart / penceredeki kart. Zincir doğrulaması hatasız olmalı.
- **Bugün:** `pilot-state` `5ac1589cb386df939e2e40c8b54eefda2db5f6e8` içinde 22 satır var. 20'si pilot görevi (6 kart) ve 20'sinde de kaynak SHA var. 4 kartta operatör kapanış satırı var; D205-A3 ve D205-A4 bu kopyada karar bekliyor. Bunlar eski pilot görevleridir, pencereye girmez.
- **Eşik (ÖNERİ):** %100.
- **Gerekçe:** Kabul kuralı SHA'lı kanıt istiyor; zinciri eksik görev kanıt olarak kullanılamaz.

## 4. Geciken görevin görünmesi

- **Tanım:** 30 dakikayı aşan görevin kartta uyarıyla görünmesi.
- **Veri kaynağı:** IN_PROGRESS satırı ile sonraki sonuç satırının zamanları; kart uyarısı için D-255 (henüz taslak).
- **Sayım:** Uyarısı görülen geciken görev / 30 dakikayı aşan görev. Hiç geciken yoksa sonuç "ölçülmedi" olur, "geçti" değil; o zaman bir geciken görev denemesi gerekir.
- **Bugün:** Kayıtlı dört sürenin üçü 68-76 saniye, biri 10 saat 4 dakika (D205-A4). Kartta böyle bir uyarı bugün yok.
- **Eşik (ÖNERİ):** %100. Görev süresine eşik önerilmiyor.
- **Gerekçe:** 30 dakika D-255 taslağındaki uyarı süresidir. Genel görevlerin süresi yeterince ölçülmediği için süre sınırı tahmin olurdu.

## 5. Harcama kaydı

- **Tanım:** Her görevin tükettiği ACU ve ek ödeme.
- **Veri kaynağı:** Sağlayıcının kullanım ekranı ya da API'si. `PILOT_D209_KABUL.md` satır 31'e göre API bu alanı boş döndürdü; kartta harcama alanı yok.
- **Sayım:** Harcaması kaynağıyla yazılmış görev / penceredeki görev; ek ödeme ayrı toplanır. Boş değer 0 sayılmaz, "bilinmiyor" yazılır.
- **Eşik (ÖNERİ):** Kayıt %100, ek ödeme 0 USD. Görev başına ACU için eşik yok: veri yok.
- **Gerekçe:** 0 USD madde 7'de zaten kabul edilmiş koşuldur. Koddaki üst sınır görev başına 3 ACU'dur (`tools/office_pilot.py:27`); bu bir sınırdır, ölçülmüş tüketim değildir.

## 6. Sürüm geri alma

- **Tanım:** Sorunlu güncellemeden önceki sürüme dönmek ve sonra güncel sürüme yeniden gelmek.
- **Veri kaynağı:** Güncelleme önceki sürümü `refs/ofis/onceki` altında saklıyor (`scripts/ofis_guncelle.py:137`). Geri döndüren bir komut ya da canlı kayıt bulunamadı.
- **Sayım:** Dört koşul: beklenen SHA'ya dönüldü; üç servis sağlıklı; görev günlüğünün SHA256 değeri değişmedi; güncel sürüme geri gelindi.
- **Eşik (ÖNERİ):** Windows'ta 1 tam gidiş-dönüşte 4/4. Süre kaydedilir, eşik konmaz: veri yok.
- **Gerekçe:** Bugün canlı kanıt sıfır; ilk eksik, yolun çalıştığını bir kez göstermektir.
- **Dikkat:** Açılış, ofisi yeniden `stable` sürümüne ilerletebilir. Denemede `agentos.guncelleme off` ayarı gerekir. Geri dönüş komutu ayrı bir kararla yazılmalıdır.

## 7. Test sayısı regresyonu

- **Tanım:** Yeni sürümde bir modülün geçen test sayısının düşmesi.
- **Veri kaynağı:** `scripts/ci_regression.txt` (30 modül ve asgari sayılar) ve aynı commit'in CI çıktısı.
- **Sayım:** Penceredeki her sürüm için iki sayı: asgarinin altına düşen modül ve bir önceki sürüme göre testi azalan modül.
- **Eşik (ÖNERİ):** İkisi de 0. Bilerek kaldırılan test, karar kaydıyla ayrıca yazılır.
- **Gerekçe:** Asgari sayılar gerçek sayının altında kalabiliyor: `office_health` 74/74 geçiyor, listede 65 yazıyor. Yalnız asgariye bakılırsa 9 testlik kayıp görünmez.
- **Sınır:** Test sayısı görev kalitesini göstermez; o 8. ölçüdür.

## 8. Görev sonucu kalitesi

- **Tanım:** Görev sonucunun, kaynak sürüme bakılarak doğru çıkması.
- **Veri kaynağı:** Kart sonucu, bağımsız incelemesi ve operatörün Kabul/Ret kararı.
- **Sayım:** Hem incelemede doğru bulunan hem operatörün kabul ettiği görev / 10. Belirsiz, durdurulan ve sonuçsuz görev doğru sayılmaz. Kabul edildikten sonra yanlış çıkan görev ayrıca sayılır.
- **Bugün:** `master`'da kabul edilmiş 1 genel görev var (GEN-01, `MVP_M2_M5_KABUL.md` satır 9-12). Bir görevden oran çıkarılmaz.
- **Eşik (ÖNERİ):** En az 9/10 doğru ve kabul edildikten sonra yanlış çıkan 0 görev.
- **Gerekçe:** Bir başarısızlığa yer bırakır, yanlış sonucun fark edilmeden kabul edilmesine bırakmaz. 10 görev az bir örnektir: 9/10 sonucu için %95 aralık yaklaşık %60-98'dir. Bu yüzden sonuç "başarı oranı %90" diye duyurulmaz.
- **Model değişirse:** `superagent/05_skills/eval/MEASUREMENT_PLAN.md` bölüm 6'daki hazır kurallar kullanılır. O set henüz hiç koşulmadı (`NOT_RUN`).

## 9. İyileştirmelerin bağımsız kabulü

- **Tanım:** Her iyileştirmenin, yazanından başka biri tarafından incelenmesi ve operatörce kabul edilmesi.
- **Veri kaynağı:** `superagent/04_docs_memory_context/qa_reports/*-review.json`, inceleme raporları ve merge kaydı.
- **Sayım:** İncelemesi (`reviewer` ile `builder` farklı, `yuksek=0`, SHA yazılı) ve operatör merge'i olan iyileştirme / merge edilen iyileştirme. Kaydı olmayan kod PR'ı da paydadadır.
- **Bugün:** 64 kaydın 64'ü bu alanlarda geçerli. Bu, kaydı olmayan PR'ları göstermez.
- **Eşik (ÖNERİ):** %100.
- **Gerekçe:** Ölçüt istisna tanımıyor.
- **Sınır:** Kapı, kaydın gerçekten ayrı bir inceleyiciden geldiğini kanıtlayamaz: `[CAPABILITY_GAP: review_provenance]`.

## Operatörün onaylayacağı noktalar

1. Ölçüm penceresi: ardışık ilk 10 genel görev.
2. Yukarıdaki dokuz eşik.
3. Ofiste model seçimi olup olmayacağı (ölçü 1).
4. Kota aşımının canlı denenip denenmeyeceği (ölçü 2).

## Sıra ve bağımlılık

| Ölçü | Önce gereken |
|---|---|
| 3, 7, 8, 9 | Eşik onayı; ölçüm yeni ürün kodu istemez |
| 4 | D-255'in merge'i |
| 1, 5, 6 | Yeni karar: model kaydı, harcama kaydı, geri dönüş komutu |
| 2 | Operatörün canlı deneme kararı |

Madde 8, dokuz ölçünün sonucu SHA ile yazılıp operatör kabul edince kapanır. Kısmi sonuç yüzdeye eklenmez.
