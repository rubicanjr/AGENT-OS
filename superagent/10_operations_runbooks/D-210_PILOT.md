# D-210 · D-209 pilotunda belirsiz oluşturma sonrası kurtarma

**Canlı pilot beklemede.** Bu prosedür tek makinede, yerel diskte ve aynı OS kullanıcısıyla
çalışan yalıtılmış Control içindir. Sağlayıcının kesin kanıt sağlayabildiği canlı ortamda doğrulanmadı.
Bu çalışma sırasında gerçek API çağrısı yapılmadı.

## Önce mevcut durumu koru

1. Yalnız mevcut D-209 pilot günlüğü ve aynı teyit deposuyla çalış. Eski sürüm yazarını
   aynı anda çalıştırma. Günlüğü, claim dosyalarını ve teyitleri olduğu yerde koru.
   Günlüğü boşaltmak, claim silmek, yeni dizine geçmek veya süreye göre kilit kaldırmak yasak.
2. Aynı işletim sistemi kullanıcısıyla D-208 üzerinden eşleş. D-209 kartını seç.
   Görev, kaynak SHA, oturum ve son durumu oku. Aynı kimlikte yeniden başlatma mevcut kartı getirir.
   Farklı kimlikte 409 pilot_busy alırsan açık görevlerin tümünü gözden geçir.
3. SCHEDULED veya IN_PROGRESS bekleme noktasıdır. Otomatik yeniden gönderim yoktur; bekleyen kart
   operatörce kapatılamaz. D-252'den itibaren açık servis bekleyen kartları tarar: oturumu bilinen
   IN_PROGRESS kart aynı oturumdan toplanır, 90 saniye ilerlemeyen SCHEDULED kart
   ON_HOLD/submission_uncertain olur. Ağ hatası kartı bitirmez. Bir işlemin sonlanması
   sağlayıcı oturumunun sonlandığını kanıtlamaz.

## Kurtarma uyarıları (D-252)

Uyarılar yalnız servis günlüğündedir (%LOCALAPPDATA%\agent_os\logs), konsolda görünmez.

1. **Belirsiz kart:** Oturum açılmış olabilir. Sağlayıcıda görev kimliğini aramadan not_created seçme.
   Kartta oturum kimliği varsa önce Durdur'u dene; yoksa oturumu sağlayıcıdan sonlandır. Sonra terminated
   ve oturum kimliğiyle kapat. Kartta kimlik yoksa ofis yazdığın oturumu kapatmadan önce sağlayıcıdan okur (D-270):
   oturum bitmemişse, kimlik bu göreve ait değilse ya da sağlayıcıya ulaşılamıyorsa kart açık kalır.
   not_created denetlenmez; yanlış seçilirse yeni görev çalışan oturumla birlikte çalışır.
   **Günlük kaydı yok** yanıtı gelirse kart terminated ile kapanmaz; tekrar tekrar deneme. Sırayla:
   (a) Sağlayıcıda oturumu bul ve bitir. (b) OFIS_KAPAT, sonra OFIS_AC çalıştır, kartı yeniden seç, bir kez daha dene.
   (c) Yanıt aynıysa dur: günlüğü elle düzenleme, not_created seçme. Görev kimliğini ve servis günlüğündeki
   "kapanis denetimi" satırını incelemeye ver. Bu durumda ofisten kapatma yolu yoktur.
2. **uzun_suruyor:** Sağlayıcıda görevi bul. Çalışıyorsa bekle, takıldıysa kartta Durdur'a bas; düğme çalışmazsa
   sağlayıcıdan sonlandır. Kart
   builder_stopped olunca kapat; operator_review olursa sonucun yarım kalmış olabileceğini bilerek incele.
3. **ayar_eksik:** Ayarı düzelt, OFIS_KAPAT, sonra OFIS_AC çalıştır. Yalnız OFIS_AC açık servisin
   ortamını yenilemez.
4. **OFIS_AC "ESKI kodla calisiyor" derse:** Yeni görev vermeden o süreci kapat.
5. **yetki_yok:** Anahtarın bitiş tarihini denetle. 24 saat içinde yenile, OFIS_KAPAT, sonra OFIS_AC çalıştır.
6. **cikti_kartta_degil:** Sonucu sağlayıcı ekranından oku, sonra kartı kapat.
7. **oturum_erken_bitmis_olabilir:** D205 kartı verified olsa bile yalnız teslim edilen satırlar
   doğrulanmıştır, görev tamamlanmış sayılmaz. Sağlayıcıda oturumun nasıl bittiğine bak.
8. **Aynı uyarı her gün geliyorsa:** Ağ veya ayar sorunu sürüyor. Kart kendiliğinden bitmez; sorunu
   düzelt ya da oturumu durdur (önce Durdur, olmazsa sağlayıcı ekranı).

## Çalışan oturumu durdur (D-254)

Durdurma geri alınamaz ve kartı kendiliğinden kapatmaz. OFIS_KAPAT bulut oturumunu durdurmaz.

1. Kartı seç, **Durdur**'a bas, görev ve oturum kimliğini karşılaştır, onayla. En çok 90 saniye kadar bekle.
   Kart ekrandan kaybolursa ikinci kez durdurma; kartı yeniden seç ve sonucu oku.
2. Kartın gösterdiği adımı izle:

| Ekranda | Yapılacak |
|---|---|
| Sağlayıcı kaydıyla kapat | terminated ve oturum kimliğiyle kapat; vaka numarası durdur-GÖREV |
| Kabul veya Ret | Çıktı yarım olabilir; tamamlanmış sayma, dikkatle incele |
| Yalnız teslim edilen satırlar doğrulandı | D205 kartı; görev tamamlanmış sayılmaz |
| Kart henüz güncellenmedi, bulutta güncellenecek | Bekle; kart güncellenince yeni adımı izle |
| Sağlayıcı ekranında bittiğini görmeden kapatmayın | Aşağıdaki 3. adım |
| Sonuç karta yazılamadı | Kart eski durumunda kalmış olabilir; servis günlüğüne bak, kart güncellenmeden kapatma |

3. Bitiş görülmediyse sağlayıcı ekranını aç. builder_stopped tek başına bitiş kanıtı değildir.
   Oturum bitmişse **Sağlayıcıda bittiğini gördüm, kapat**; vaka numarası durdur-beyan-GÖREV.
   Bitmemişse kapatma; yeniden Durdur'a bas veya sağlayıcı ekranından sonlandır.
   Kart kapanana kadar yeni görev gönderilemez. Kart IN_PROGRESS kalırsa ofisi yeniden açmak yardımcı olmaz.
   Vaka numarası durdur-beyan-GÖREV ile başlamazsa kapanış reddedilir. Kayıttaki provider_verified her kapanışta
   operatörün beyanıdır; durdur-beyan- öneki, bitişi ofisin göremediğini gösterir.
4. Durdurulan incelemenin (GEN-R-) kararını dayanak alma ve yeniden isteyemeyeceğini bil. Servis yeniden açılınca
   durdurmanın sonucu silinir, denendiği silinmez: kart "Durdurma isteğinin sonucu belirsiz" der (D-264; iz bu
   bilgisayardaki `agent_os/pilot-durdur` klasöründedir). İzi olmayan, açılıştan önce başlamış belirsiz kart da doğrudan kapanmaz: Durdur'a bas (oturum bitmişse yalnız okur) ya da 3. adımdaki beyanla kapat.
5. Ofis veya günlük açılmıyorsa ya da kartta oturum kimliği yoksa sağlayıcı ekranından sonlandır.

## Kartta "Çalışma durumu" (D-255)

Yalnız bilgi verir; kartı değiştirmez, düğmeleri açıp kapatmaz. Son okuma bilgisi servisle birlikte silinir.

| Ekranda | Yapılacak |
|---|---|
| Okuma gecikti | Bekle; ofis kendisi yeniden dener |
| Okuma durdu | "önce Durdurma satırına bakın" yazıyorsa onu uygula. Yoksa OFIS_KAPAT, sonra OFIS_AC. Kart aynı oturumdan toplanır, yeni oturum açılmaz |
| Anahtarın yetkisi yok, ayar eksik | Anahtarı veya ayarı düzelt, sonra OFIS_KAPAT ve OFIS_AC |
| Durdurma sürüyor; ofisi kapatmayın | En çok 90 saniye bekle, sonra Durdurma satırını izle |
| Beklenenden uzun sürüyor | Sağlayıcı ekranında görevi bul; takıldıysa Durdur |
| Oturum açılmış olabilir | Sağlayıcıda görev kimliğini aramadan kapatma |

## Hangi kart kapanabilir?

Yalnız ON_HOLD ile submission_uncertain, missing_session, access_denied, result_timeout,
result_unavailable, session_mismatch veya builder_stopped. Zaman aşımı, listede görünmeme,
eksik erişim veya çalışan bir oturumda **bekle**. Sağlayıcı kayıtlarında aynı kuruluş,
görev, kaynak SHA ve tekil oluşturma denemesini doğrula. İki olası sonuç vardır.

| Sağlayıcı kanıtı | Seçim | Gereken oturum |
|---|---|---|
| Bu denemenin oturumu kesin olarak sonlanmış | terminated | Karttaki kimlik veya kart boşsa kanıtın tekil olarak eşlediği devin- kimliği |
| Sağlayıcı bu denemenin oturum oluşturmadığını açıkça teyit etmiş | not_created | Kart ve kanıtta oturum yok |

Çelişkide dur. Dış kaydın gerçekliğini Rubi doğrular. Control gövdeyi ve yerel bağı denetler.
Başka denemeye ait bir kaydı kullanma. Ham belgeyi, URL'yi, anahtarı veya oturum sırrını yapıştırma.

## Kapanışı kaydet ve denetle

1. Eşleşmiş konsolda seçili kart yenilendiğinde **Sağlayıcı kaydıyla kapat** düğmesini kullan.
   Sonucu ve gerekirse oturum kimliğini gir. Kalıcı vaka kimliği 1–96 karakterdir.
   İlk karakter ASCII harf veya rakam, kalanı bunlara ek olarak nokta, alt çizgi ve tire olabilir.
2. Görev, SHA, olay sıra numarası ve özeti, sonuç, oturum ve referansı karşılaştır.
   Doğrulama beyanından sonra aynı seçimde 60 saniye içinde tek kullanımlık ikinci onayı ver.
   409 approval_expired veya closure_conflict durumunda güncel kartı ve kanıtı yeniden incele.
   401'de yeniden eşleş. 403'te yalıtımı, oturumu ve kökeni kontrol et. 400'de alanları düzelt.
3. Aynı görevi tekrar oku. 200 ve ON_HOLD/closed_terminated veya ON_HOLD/closed_not_created
   bekle. Bu sonuç önceki görevi başarılı saymaz. Kapanış için oluşturma çağrısı gerekmez.
   Yanıt kaybolursa önce aynı kartı oku. Diğer açık görevler varsa her birini ayrıca değerlendir.
4. Tüm engeller kalktığında yeni görev için seçimi temizle ve yeni onay al. Eski hazır onay
   pilot sırası değişmişse 409 verir. Normal doğrulanmış teslim WAITING_DECISION/verified olur.
   Kesin istek öncesi retler ve sonlanmış teslimin doğrulama hataları yeni görevi engellemez.

## 503 pilot_unavailable

Okuma veya teyit tutarsızsa **başlatmayı ve kapanışı durdur**. Günlük, rezervasyon ve teyitleri
değiştirmeden operatöre aktar. Yarım yazı veya tek taraflı teyit için elle olay ekleme.
Kayıt silme ve otomatik onarım uygulanmaz. Tutarsızlık çözümü ayrı inceleme gerektirir.

### Kilit teşhisi ve kaydı tamamlama (D-258)

Araç yalnız iki kilidi açar: günlük satırı olmayan rezervasyon ve satırı olmayan tam kapanış teyidi.
Dosya silmez, taşımaz, ağ kullanmaz, görev göndermez. Servis açıkken de çalışır; önce OFIS_KAPAT önerilir.

1. Repo kökünde `python tools/office_pilot_kilit.py` çalıştır. Hiçbir şey yazmaz; nedeni, eklenecek kaydı
   ve ONAY SHA değerini gösterir. Çıkış 0 kilit yok, 1 kurtarılabilir, 3 reddedildi.
2. Görev kimliği ve önerilen kayıt doğruysa `python tools/office_pilot_kilit.py --kurtar` komutunu
   ekrandaki ONAY SHA ile çalıştır. Durum değiştiyse yazmaz (onay_eski); 1. adıma dön.
3. Rezervasyon kartı ON_HOLD/submission_uncertain olur. **Oturum açılmış olabilir.** Sağlayıcıda görev
   kimliğini ara, sonra yukarıdaki kapanış kurallarıyla kapat. Teyitte karar aynen kayda geçer.
4. REDDEDILDI çıkarsa dosyalara dokunma, çıktıyı aktar. Yarım günlük satırı ve yarım teyit bu araçla
   açılmaz. Bulut eşitlemesi kullanılıyorsa aracı eşitleme ayarı olmayan pencerede çalıştırma.

- Pilot günlüğü repo kökü altında .d209-* dizinindeki pilot.jsonl, rezervasyon aynı dizinde görev.claim.
- Teyit yolu token_dir()/pilot-closures/{journal_id}/{task_id}-{event_seq}.json.
  AGENT_OS_TOKEN_DIR varsa onu, yoksa LOCALAPPDATA veya kullanıcı evindeki agent_os dizinini kullanır.
  Aynı mutlak repo dışı yolu koru. POSIX'te dizinler 0700 ve dosya 0600, Windows'ta
  teyit dizinleri ve dosyası yalnız sahip FullControl. Bağlantı ve izin hatalarında dur.
  Control yeni POSIX kullanıcı dizinini 0700 ile oluşturur. Eski 0755 veya 0775 dizin 503 verir.
  Operatör aynı yolun sahipliğini ve tek kullanıcıya ayrıldığını doğruladıktan sonra izinleri
  0700'e getirsin. Mevcut teyitleri koru ve aynı kartı yeniden sorgula.
- Yalnız eşleşmiş /pilot yanıtındaki journal_id, event_seq ve event_sha256 değerlerini kullan.
  Genel Bridge özel kanıtları göstermez.

## İzole ölçüm

Linux'ta python3 -B tools/test_office_pilot.py --self-test ile 20/20 kontrol tamamlandı.
R6'da 15 hata türü A, B ve kapanış için 503 verdi. Yeni çağrı ve yazı 0, baytlar ve mtime aynı.
R7–R8'de üç kabulde kapanış ve yeniden okuma +0, sonraki B +1 verified, önceki önek ve claim aynı.
R9'da iki PID toplam bir oluşturma ve bir claim üretti. Kesintiden sonra SCHEDULED korundu.
Kesin sonuç yarışında ikinci hazır onay da 409 verdi. Ayrıntılı matris D-210_REPORT.md içindedir.
