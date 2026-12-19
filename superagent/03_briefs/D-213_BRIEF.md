# D-213 · Günlük Ofis görünüm seçimi

## KARAR ID
D-213 · FULL_SECURE · 16 Aralık 2026

## ROL
Devin ARCHITECT ve BUILDER. GitHub Actions VERIFIER. Rubi operatör ve COMMITTER.
Rubi’nin kod öncesi tasarım kararı PASS (16.03 ve 16.06 TSİ).
İncelenen v1 paketinin SHA-256 değeri e04035ff2e1228a36f53ed22226a65c790f33ad4c6f84d8fe1ede7ae36558aab.
Operatör 17 uygulama ve üç kapanış yolunu onayladı. Aday incelemesi ayrıca gereklidir.

## HEDEF
OFIS_AC Klasik başlar. Tek sayfa ve oturumda İzometrik seçimi D-212 yerleşimini getirir.
Özgün MODELS tablosu ve gerçek Bridge geçişleri karakteri panoya, Konsol’a ve Chat’e bağlar.
Kullanıcı birden çok görevden birini seçer. Çelişkide bağ durur, devirde yeniden seçim gerekir.
Kopuşta Klasik düğmesi yerel çalışır. Uyarı ve görev işlem engeli sağlıklı okumaya dek sürer.

## KANIT
Taban 1f818426c0e1907c988c8595229ada0d32ea8f77. D-212 a5e90ba149accbd902901ab3c55cba12ccab8876.
D-210 e65ef020026dc733d1e36812656133101179aa3d ayrı. Tabana girerse ortak Konsol ve harness
limitleri ve pilot kontrolleri yeniden incelenir. Görsel referans üç cam oda, 24 çalışma yeri,
43 sandalye, dört kanepe, 25 bitki, yatay 44,1°, yükseliş 35° ve yakınlaştırma 1.
Taban ölçümü A* 33/33, Konsol 58/58, HTTP iki başarılı ve yerel model testi atlandı.
Bridge tools/office_bridge.py 38–47 ve tools/office_stream.py 134–154 tek okumayı destekliyor.
Scope Ladder 1–2 kısmi. 3 ve 4 için stdlib, JS ve mevcut Three.js yeterli.

## DONDURULMUS
İzin dışındaki yollar, başlatıcı, servisler, araçlar, günlük, CI, D-212 ve asıl özel varlıklar.
Son üç yol yalnız operatör içindir. Karar defterinde yalnız sona ekleme.

## TRAP LISTESI
T1–T6 kapsam, QA 5/3/0, mutlak yollar, kanıt, limit payı ve CI rol ayrımı.
T7–T11 izole günlük, mevcut Control yetkisi, tam regresyon, iç kanıt ve ayrı betikler.
T12–T16 yeni varlık lisansı, paket, CDN, kalıcı oturum, serbest komut veya sır çıktısı yok.

## LIMIT + HEDEF
D-213_allowlist.json içindeki limits üst sınırdır. Aşağıdaki hedefler kod öncesi tahmindir.
Ortak iki dosyanın limitleri 430 ve 285. #63 tabana girerse iki sınırı Rubi tekrar inceler.

## ARTEFAKT LISTESI
| Yol | Mevcut | Hedef / sınır | İzin verilen değişiklik |
|---|---:|---:|---|
| `office3d/index.html` | 61 | 76 / 80 | Klasik ve İzometrik düğmeleri, rol listesi ve durum alanı. |
| `office3d/office3d.js` | 292 | 305 / 315 | Klasik açılış, ortak pano, görünüm geçişi, tek çizim ve giriş olayları. |
| `office3d/office3d_console.js` | 408 | 420 / 430 | Ortak veri ve seçim, tek kuyruk, eski onayların iptali. Pilot mantığı kapsam dışı. |
| `office3d/office3d_chat.js` | 124 | 142 / 150 | Seçili kimlik ve durumun gösterimi, seçim değiştiğinde eski yanıtın ayrılması. |
| `office3d/serve.py` | 125 | 133 / 160 | Sabit VIEWER listesine yalnız üç yeni JS modülünü ekle. |
| `office3d/office3d_interior.js` | yeni | 470 / 520 | D-212 iç mekân geometrisi, sabit mobilya konumları ve doğrulanmış GLB yerleşimi. |
| `office3d/office3d_isometric.js` | yeni | 300 / 360 | D-212 kamera, rol işaretleri, görünür nesne seçimi, yükleme ve kaynak bırakma. |
| `office3d/office3d_tasks.js` | yeni | 210 / 260 | Ortak snapshot okuması, görev/karar doğrulaması ve çoklu seçim. |
| `scripts/office3d_d205_test.py` | 135 | 160 / 200 | Sabit HTTP kaynakları ve Klasik regresyonu. Yerel model kontrolünü koru. |
| `scripts/office3d_harness.mjs` | 284 | 284 / 285 | Mevcut sahte Bridge yanıtını snapshot sözleşmesine uyarla. Mevcut kontrollerin tümünü koru. Yeni testler ayrı modülde. |
| `scripts/office3d_d213_test.mjs` | yeni | 260 / 320 | Görev devri, çoklu seçim, kesinti, geç yanıt, görünüm ve onay regresyonları. |
| `scripts/office3d_d213_assets.py` | yeni | 175 / 230 | Yalnız izole test klonunda sabit kaynak envanteri ve geri alınabilir test hazırlığı. |
| `superagent/03_briefs/D-213_BRIEF.md` | yeni | 165 / 200 | Karar, tasarım, tehditler ve test tanımı. |
| `superagent/03_briefs/D-213_allowlist.json` | yeni | 112 / 140 | Yazma kapsamı, sınırlar, dondurulmuş yollar ve testler. |
| `scripts/office_verifier_d213.ps1` | yeni | 113 / 135 | D-139 şablonu, yalnız karar kimliği değişir. |
| `superagent/03_briefs/D-213_REPORT.md` | yeni | 145 / 185 | Fark, komutlar, çıkış kodları, özetler, test ve boşluk kaydı. |
| `superagent/04_docs_memory_context/qa_reports/D-213.json` | yeni | 22 / 32 | Builder öz değerlendirmesi. |

**Operatör kapanışı · üç ek yol.** CI, PR boyunca değişen bütün yolları unfrozen listesinde arar.
Builder kapsamı unfrozen listesinden operator_only çıkarılınca kalan 17 yoldur.
Üç kapanış dosyasını yalnız operatör ekler. CI bu rol ayrımını dosya yazarı düzeyinde uygulamaz.

| Yol | Yetki |
|---|---|
| `superagent/03_briefs/D-213_INDEPENDENT_REVIEW.md` | Operatör, bağımsız aday raporunun özgün baytlarını ekler. |
| `superagent/04_docs_memory_context/qa_reports/D-213-review.json` | Operatör, gerçek inceleyici, aday SHA ve rapor özetiyle doldurur. |
| `superagent/00_charter/DECISION_LOG.md` | Operatör yalnız sona D-213 satırı ekler. Ölçülen 285 satır, hedef 286, önerilen sınır 320. #64 de bu dosyaya ekleme yapar. |

## İzole kaynak hazırlığı

Test dalındaki scripts/office3d_d213_assets.py varsayılan olarak yalnız denetler.
--source parametresiyle 11 GLB ve üç modülü içeren aynı arşiv kökünü belirt.
Varsayılan sıra test kopyası, profil altındaki Projects/AGENT-OS-Arsiv ve
bu arşivin 2026-12-13_2004/temiz yedeğidir. --prepare yalnız izole test dalında,
yazılacak yolları kontrol ettikten sonra eksik dosyaları tek doğrulanmış kökten aktarır.
Kaynak ve hedef özetleri JSON çıktısındadır. Farklı hedef veya eksik kaynakta çıkış 1.
Model hazırlığı test kopyasında Git dışı girdiler üretir. Bunlar PR kapsamına girmez.

## Kod öncesi tehdit ve kabul matrisi

| Risk | Tasarım önlemi | Kanıt |
|---|---|---|
| Yanlış repo, kısayol veya gerçek günlüğe yazım | Ayrı Windows profili, yalnız test klonu, sabit portlar boş, tüm alt süreçlerde aynı geçici günlük. Başlatmadan önce hedef ve ortamı doğrula. | W01, W02, W15 |
| Oturum veya yetkinin sahneye taşınması | Tek sayfa ve tek eşleştirme, bellek içi oturum. Görünüm bileşenleri bilet almaz. Raporlar, URL ve kalıcı tarayıcı depolarında hassas değer bulunmaz. | W01, W02, W13 |
| Yanlış veya eksik model, kısmi kopya | Sabit 14 yol, tek kök, iki aşamalı özet kontrolü. Bağlantılı/yönlendirilmiş yolları reddet. Test klonundaki uyumsuz hedefte dur. Yalnız bu denemeye ait geçici çıktıları geri al. | W03–W06 |
| Eksik modül veya geciken yükleme Klasik’i kilitliyor | Klasik önce başlar. İzometrik modüller seçimde yüklenir. Geçiş sürümü ve bağımsız Klasik düğmesi geç gelen sonucu iptal eder. | W04, W05, W12, W14 |
| Kart başka role veya karara kayıyor | Başarılı geçişi aynı anlık görüntünün satırıyla doğrula. Görev kimliği çatışmasını görünür tut. Tek aktör birden fazla görev taşıyabilir. | W07–W11 |
| Eski görev seçimiyle bekleyen işlem çalışıyor | Seçim, bağlam veya görünüm değişiminde önceki onayı düşür. Yenileme, model seçimi ve görünüm düğmesi komut çalıştırmaz. | W10, W12, W13 |
| Veri yokluğu boş görev listesi sayılıyor | Geçerli boş günlük, okuma hatası ve kopuk bağlantı farklı durumlardır. Eski görüntüyü işaretle. Panel işlemlerini yeni veriyle yeniden doğrula. | W11, W12 |
| Görev metni veya model adı sayfa davranışını değiştiriyor | Görünen alanları metin olarak oluştur. Sabit kaynak eşlemesini kullan. Yalnız görev için gereken alanları panellere aktar. | W07, W11, W13 |
| Çift sorgu, hayalet seçim veya çizim sızıntısı | Tek görev yenilemesi, tek çizim döngüsü. Görünmeyen karakteri seçme. Geçişte önceki olay dinleyicilerini ve yalnız sahneye ait kaynakları bırak. | W06, W14 |

## SELF-TEST LISTESI

**Durum** — Tüm satırlar planlandı. Henüz ölçüm yapılmadı. D-212 çevrimdışı tarayıcı kaydı yalnız karşılaştırma referansıdır.

**Ortam** — İzole Windows 11, PowerShell 5.1 ve WebGL 2 destekli Chrome veya Edge. Aday SHA’da ayrı test klonu, ayrı Windows profili, test kısayolu `OFIS_AC_TEST.lnk`, ayrı LOCALAPPDATA, PID ve log dizini kullan. Test kısayolu ayrı dalda sabitlenmiş adaya işaret eder. Canlı kısayol veya kurulum betiği çalıştırılmaz. Test klonu altında geçici `AGENT_OS_OFFICE_STREAM` tanımla. İlk olaydan önce Bridge ve Control’ün aynı test günlüğünü kullandığını doğrula. D-209 pilotunu HOLD durumunda tut. Gerçek sağlayıcı çağrısı 0 olmalı.

**İzolasyon** — Tercih edilen prova, ayrı sanal makinede boş 8765/8767/8899 portlarıyla adayın gerçek başlatıcısını çalıştırır. Port doluysa dur. Günlük Ofis süreçlerini durdurma. D-208’deki değiştirilmiş portlarla yapılan prova yardımcı kanıttır. Gerçek port ve kısayol testi eksikse bunu BLOCKED kaydet. Test başlangıcı ve sonunda HEAD, ana günlük varsa SHA-256 ve değişiklik zamanı, mevcut kısayol hedefi ve servis kayıtlarını karşılaştır. [D-208 Windows yöntemi](https://github.com/rubicanjr/AGENT-OS/blob/a5e90ba149accbd902901ab3c55cba12ccab8876/superagent/03_briefs/D-208_REPORT.md#L32-L53)

**Veri** — Test günlüğüne mevcut olay üreticisi üzerinden beş rol için beş farklı görev yaz. BUILDER için `WIN-B17`, VERIFIER için `WIN-V41` kullan. İkisine farklı karar kimlikleri ver. Başlangıçta BUILDER çalışıyor, VERIFIER karar bekliyor olsun. Sonraki senaryolarda olayları yalnız test günlüğüne ekle. Tarayıcıdaki karakter ve kartları doğrudan değiştirerek geçiş üretme.

| Test | İşlem | PASS koşulu ve kanıt |
|---|---|---|
| W01 · Soğuk açılış | Servisler kapalıyken test kısayoluna çift tıkla. | Başlatıcı çıkışı 0. Üç servis birer kez açılır. Klasik görünüm, pano, Chat ve Konsol hazır. Eşleştirme otomatik tamamlanır. URL’de bilet kalmaz. |
| W02 · Sıcak açılış | Aynı kısayolu tekrar aç. İkinci sayfanın da Klasik başladığını doğrula. İzometrik seç. | Üç PID aynı. Yeni sayfa kendi eşleştirmesini tamamlar. Görünüm değişikliği sırasında ek eşleştirme ve servis başlangıcı 0. |
| W03 · Kaynak bulma | Tam yerel küme, yalnız arşiv kökü ve yalnız tarihli yedek bulunan üç ayrı test kopyası kullan. | Üçünde doğru kök ve 14/14 özet. Dosya bazında karşılaştırma ve hedefte ikinci ölçüm. Doğru mevcut dosyada yeniden yazma 0. D-205 HTTP testi 3/3, atlanan 0. |
| W04 · Eksik veya bozuk kaynak | Başka tam kök yokken her girdiyi sırayla eksilt ve tek bayt değiştir. İki yarım küme ve farklı hedef dosya da dene. | 14 eksik ve 14 bozuk denemenin tamamı özel görünümü durdurur. Hata göreli yolu gösterir. Karışık küme kabul edilmez, farklı hedef korunur. Klasik ve pano çalışır. |
| W05 · Kesinti ve yeniden deneme | Test kopyasına aktarımı ortada kes. Sonra tam kümeyle yeniden dene. Yükleme sürerken Klasik seç. | İlk denemenin yarım çıktısı etkinleşmez. Önceden bulunan dosyaların özeti korunur. Tekrar 14/14 olur. Geç gelen sonuç Klasik seçimini değiştirmez. |
| W06 · Kadraj ve modeller | İzometrik seç, kamerayı döndür ve sıfırla. 2592 × 1736 referans görüntüsü ve 1920 × 1080 masaüstü görüntüsü al. | Referans açısı ve KANIT sayıları tutar. 11 farklı GLB ve üç modül yüklenir. Ön köşe kadrajdadır. Beş rol görünür ve seçilebilir. Misafir kart açmaz. Opak bölme arkasına tıklama yanlış seçim üretmez. |
| W07 · Beş rol | Beş karakteri tek tek seç. Ardından aynı beş görevi panodan seç. | 5/5 karakter ve 5/5 pano seçiminde dosya, rol, görev ve karar eşleşir. SYSTEM seçilebilir. Sadece test günlüğünün görevleri görünür. |
| W08 · Gerçek veri akışı | `WIN-B17` için geçerli `IN_PROGRESS → WAITING_DECISION` olayı ekle. Chat’te “durum”, Konsol’da “Status” iste. | En geç iki başarılı yenilemede erkek analistin halkası maviden sarıya döner ve soru işareti görünür. Kart, pano, bekleyenler ve iki panelde aynı görev ve durum. `WIN-V41` ve diğer üç rol sabit. Önce/sonra görüntüsü, olay sırası ve iki panel yanıtını kaydet. |
| W09 · Beş durum | Ayrı görevde sırasıyla SCHEDULED, IN_PROGRESS, WAITING_DECISION, ON_HOLD ve DONE üret. | Beş durumun tamamında kart ve halka eşleşir. Karar balonu ve bekleyenler kaydı yalnız WAITING_DECISION sırasında görünür. |
| W10 · Çoklu görev ve devir | BUILDER’a WIN-B29 ekle. Karakterden WIN-B29’u, panodan WIN-B17’yi seç. Liste sırası değişince seçimi kontrol et. WIN-B17’yi VERIFIER’a devret. | Kendiliğinden görev seçilmez. Her iki seçimde rol, kimlik, karar, halka ve iki panel seçilen satırla aynı. Sıralama değişince WIN-B17 seçili kalır. Devirde eski bağ kalkar, tek güncel karaktere bağlanır. Diğer görev BUILDER’da kalır. |
| W11 · Çelişki | Sohbet ve denetim olayı, RED/BLOCKED geçişi, bozuk olay, aynı görev için çelişkili karar ve rol verilerini ayrı dene. Özel karakter içeren bir görüntüleme etiketini de sınayarak düz metin gösterimini doğrula. | Başarısız olay durum değiştirmez. Sohbet başka görevi devralmaz. Doğrulanamayan kimlikte otomatik seçim ve o bağa dayalı işlem 0. Çelişki görünür. |
| W12 · Bağlantı ve eski yanıt | İzometrik açıkken test Bridge’ini geçici kes. Kesinti sürerken Klasik’e dön. Ayrı denemede Control bağlantısını keserek Klasik dönüşünü ve çevrimdışı rozeti doğrula. Günlük okuma hatasını ve gecikmiş yanıtı ayrıca dene. Yeniden bağla. Sonra geçerli boş günlük döndür. | Kesintide tek tıkla Klasik açılır ve “Güncel değil” görünür. Ağ yanıtı ve yeniden eşleştirme beklenmez. Gecikmiş yanıt yeni seçimi ezmez. Kurtarmada doğru bağlar geri gelir. Sağlıklı boş günlükte eski seçimler ve balonlar temizlenir. |
| W13 · Seçim ve yetki | Bir görev seçiliyken bekleyen onay oluştur, onaylamadan diğer görevi seç. Görünümü değiştir. | Eski onay geçersizleşir. Yeni görev ve karar her iki panelde aynı. Aynı görevi tutup yalnız görünümü değiştirerek de önceki onayın düştüğünü doğrula. Otomatik yazma, gerçek pilot ve sağlayıcı çağrısı 0. Oturum bilgisi depolama veya rapora taşınmaz. |
| W14 · Klasik dönüş | Aynı oturumda 10 kez İzometrik → Klasik yap. İzometrik yükleme sırasında test kopyasında model çözümleme hatası oluştur. Klasik’e dön ve tekrar görev seç. Sonra sekmeyi kapat ve kısayoldan aç. | Tek tıkla Klasik ve geçerli görev seçimi geri gelir. Çift tıklama işleyicisi, çoğalan sorgu veya çizim döngüsü yok. Yükleme hatasında Klasik etkin kalır veya tek tıkla geri gelir. Geçerli görev panodan seçilebilir. Yeni açılış Klasik başlar. |
| W15 · Temizlik | Yalnız test ortamını kapat. Başlangıç kaydını son ölçümle karşılaştır. | Test süreçleri ve portları serbest. Aday SHA sabit, normal günlük ve kısayolun başlangıç kaydı aynı. İzole VM’de canlı kopya yoksa yokluğu kayda geçer. Kanıtlar yalnız test çalıştırmasına ait. |


R1 — A* ve mevcut sahne/Konsol takımı eksiksiz geçer.
R2 — D-213 görev, seçim ve eşzamanlılık regresyonları geçer.
R3 — HTTP, D-205 kaynakları, JS sözdizimi, akış, Bridge ve Control doğrulanır.

## CAPABILITY GAPS
[CAPABILITY_GAP: windows] Gerçek Windows masaüstü ve Git dışı kaynaklar ayrıca ölçülür.

## REDDEDILENLER
Canlı hazırlık, gerçek pilot, operatör kapanışı ve merge kapsam dışı.

## CIKTI
Rapor, öz değerlendirme, CI sonuçları, test kanıtları, aday SHA ve PR. Adayda bağımsız
insan veya Claude incelemesi ve operatör kaydı gerekir. Yerel testler Builder ölçümüdür.

## 19 Aralık 2026 · Satır sınırı güncellemesi

Operatör, D-210 ve D-212 birleşmiş tabanında Konsol sınırını 430 → 490, regresyon test düzeneği sınırını 285 → 335 olarak güncellemeyi onayladı. Eski tabandaki hedefler yukarıda tarihsel kayıt olarak durur. D-210'un pilot kapanışına ait testleri koru ve güncel olmayan veya çelişkili panoda kapanış eylemini engelle. Aday incelemesi ve W01–W15 kabulü açıktır.
