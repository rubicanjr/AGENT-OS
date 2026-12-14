# D-208 · FULL_SECURE · OFIS_AC yerel konsol eşleştirmesi

## KARAR ID
D-208 · master f52b435fa5ba2833ede80a464896925cbf0abb79 · D-207 hareket pilotu ayrı dalda.

## ROL
Devin ARCHITECT ve BUILDER. Uygulamadan önce ikinci göz tasarım incelemesi, ardından GitHub Actions ölçümü.
Korunan yollar için bağımsız inceleme kaydını ve birleştirmeyi operatör yönetir.

## HEDEF
OFIS_AC ile açılan konsolda otomatik bağlantı, seçili görevin karar kimliği ve boş kimlikle health/status.
Yazma niyeti yalnız operatör onayıyla ilerler. Mevcut gate, kuyruk ve sohbet onayları korunur.

## KANIT
Tabanda ofis_ac.ps1:61–73 --show-token çağırıyor. office_control.py:49–58 anahtarı panoya taşıyor.
office3d_chat.js:57–65 parola alanını okuyor. office3d_console.js:137–142 ve office_control.py:156–162 her niyette karar istiyor.
Bridge /board satırları durum, görev, karar, rol ve kayıt durumu içeriyor. Scope Ladder 3, stdlib ve tarayıcı API’leri yeterli.

## DONDURULMUS
İzin listesi dışındaki tüm yollar, CI, Bridge, rol kapısı, gerçek olay günlüğü ve GLB dosyaları.

## FULL_SECURE
- Sınır tek operatörün güvenilen Windows hesabı ve yerel OFIS_AC servisleri. Başlatıcı kayıt dışı viewer/control ile otomatik eşleşmez.
- Anahtar yalnız Control ve yerel yardımcı süreçte, mevcut kullanıcıya özel ACL altında. Tam değer veya önek loga, panoya, URL’ye, tarayıcıya yazılmaz.
- Yerel yardımcı 30 saniye geçerli, rastgele nonce ve zaman içeren alan ayrımlı HMAC-SHA256 eşleştirme bileti üretir.
- Tarayıcıya yalnız tek kullanımlık bilet URL parçasında gider. HTTP isteğine eklenmez. Sayfa parçayı hemen geçmişten siler.
- Bilet tüketimi yalnız sabit loopback Control adresine POST, tam viewer Origin, Host ve JSON ile. Yönlendirme ve yanıt önbelleği kapalı.
- Control imza ve süreyi denetler. Kilit altında nonce yalnız bir kez tüketilir. Dolulukta geçerli kayıtlar korunur ve yeni tüketim reddedilir.
- Ayrı rastgele oturum değeri yalnız JS modül belleğinde kalır. Control her /intents ve /intent isteğinde oturumu, Host ve Origin'i doğrular.
- Oturum 30 dakika sonra sona erer. Periyodik sorgular süreyi uzatmaz. Control yeniden başlatıldığında tüm oturumlar ve eski biletler düşer.
- Yanlış origin, süre, tekrar, bozuk bilet ve ağ hatasında konsol çevrimdışı kalır. Yalnız /intents başarılı yanıtı çevrimiçi yapar.
- Seçim eylem çalıştırmaz. Görev veya karar değişiminde eski gate sonucu düşer. Görev, karar veya işlem değişince yeniden onay gerekir.
- Yazmada geçerli karar kimliği, açık operatör onayı ve mevcut sunucu kontrolleri şarttır. Eşleşme yalnızca kimlik doğrular.
- Boş kimlik yalnız salt okumada kabul edilir. Hatalı dolu kimlik reddedilir. Uydurma karar kimliğiyle günlük oluşturulmaz.

## TRAP LISTESI
T1–T6 kapsam, 5/3/0 puan, gerçek yollar, ölçülmüş sonuç, limit payı ve rol ayrımı.
T7–T11 günlük yazımı sunucuda, test günlüğü ayrı, mevcut regresyonlar ve gerçek kısayol kanıtı.
T12–T16 mevcut varlıklar, stdlib, tarayıcı deposu yok, sabit niyetler, hassas değer içermeyen çıktı.

## LIMIT + HEDEF
Sırasıyla üst sınır ve hedef satır sayısı. Son üç kayıt operatör ve inceleyen için ayrılmıştır.

## ARTEFAKT LISTESI (tek tek sayili)
- superagent/03_briefs/D-208_BRIEF.md · 95 / 89 · FULL_SECURE kapsamı ve kabul planı
- superagent/03_briefs/D-208_allowlist.json · 100 / 94 · Yol ve ölçüm sınırları
- scripts/office_verifier_d208.ps1 · 125 / 117 · D-139 doğrulayıcısında karar numarası
- tools/office_pairing.py · 210 / 197 · Yerel eşleştirme, oturum ve yaşam süresi testleri
- tools/office_control.py · 510 / 479 · Eşleştirme uç noktası, yetki, onay ve salt okuma
- scripts/ofis_ac.ps1 · 95 / 89 · Güvenilen yerel servislerle eşleştirmeli açılış
- scripts/ofis_servis.py · 765 / 719 · S31 günlükte anahtar parçası dahi bulunmadığını ölçer
- scripts/ofis_bootstrap.ps1 · 85 / 78 · Kurulum denetimindeki eski pano çağrısını eşleştirme denetimiyle değiştir
- scripts/ofis_doktor.ps1 · 65 / 61 · Pano bağımlılığını kaldır ve eşleştirme teşhisini güncelle
- office3d/office3d_console.js · 385 / 361 · Bellek oturumu, görev seçimi, salt okuma ve yazma onayı
- office3d/office3d_chat.js · 150 / 141 · Konsol oturumuyla mevcut onay akışı
- office3d/office3d.js · 315 / 296 · Panodaki görev satırını konsola bağla
- office3d/index.html · 80 / 75 · Pano seçimi ve eşleştirme gizliliği
- scripts/office3d_harness.mjs · 225 / 211 · Konsol eşleştirme ve görev regresyonları
- superagent/03_briefs/D-208_REPORT.md · 100 / 94 · Ölçümler ve dosya özetleri
- superagent/04_docs_memory_context/qa_reports/D-208.json · 36 / 33 · BUILDER öz değerlendirmesi
- superagent/00_charter/DECISION_LOG.md · 320 / 300 · Yalnız operatörün D-208 kapanış satırını sona eklemesi
- superagent/03_briefs/D-208_INDEPENDENT_REVIEW.md · inceleyenin rapor kapsamı · Bağımsız inceleyene ayrıldı
- superagent/04_docs_memory_context/qa_reports/D-208-review.json · inceleyenin rapor kapsamı · Operatörün bağımsız inceleme kaydı

## SELF-TEST LISTESI
R1 Geçerli bilet bir oturum açar. Tekrar, eşzamanlı tüketim, süre aşımı ve bozuk imza kontrol edilir.
R2 HTTP kökeni, oturum süresi, yetkisiz çağrı ve hassas veri içermeyen yanıtlar ölçülür.
R3 Kimliksiz iki okuma başarılı, hatalı kimlik ve onaysız yazma reddedilir. Sohbet onayı ve gate korunur.
R4 İki farklı görev seçiminde doğru karar atanır. Seçim kendi başına yazma üretmez.
R5 Windows gerçek kısayoluyla soğuk ve sıcak açılış, konsol, Bridge, okuma ve yazma onayları ayrı günlükte doğrulanır.
R6 Oturum zaman aşımı, Control yeniden başlatma, görev değişimi ve gecikmiş gate yanıtında eski yetki geçersizdir.

## CAPABILITY GAPS
[CAPABILITY_GAP: cihaz] Aynı kullanıcı yetkisiyle çalışan süreçler ve ele geçirilmiş tarayıcı kapsam dışı.
Bilet tüketilene kadar kısa süreli bir sırdır. Yenilemede tekrar OFIS_AC gerekir.

## REDDEDILENLER
Kalıcı otomatik giriş ve anahtar dağıtan HTTP uç noktası.

## CIKTI
Ayrı PR, SHA256 envanteri, kabul sonuçları ve QA öz değerlendirmesi. CI ve bağımsız inceleme ayrı kaydedilir.
