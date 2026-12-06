# D-194 — Ofisin bağımsız inceleyicisi: ilk yetki geçişi

## KARAR ID
D-194 · FULL_SECURE · yalnız Faz A · taban `3d8b332154f945a06f84d9b72ac9a4330dabc5c3`.

## HEDEF
Belirli bir sağlayıcının hesabı olmadan kritik ürün değişikliklerini inceletebilmek. Bunun için yeni bir ajana isim vermek yeterli değildir. İlk teslim, tek bir sürümün tek bir depo ve değişiklik sınıfında **yalnız gölge değerlendirmesi**: bulgular görünür, fakat üretim kapısı bunları bağlayıcı onay saymaz.

## ROL
Operatör karar verir ve veto eder. Builder ürünü yazar. Aday yalnız okur, bulguları gerekçelendirir. Sınav sahibi soru ve ölçütleri adaydan ayrı tutar ve puanlar; adayın veya builder'ın beyanını kanıt kabul etmez. Yürütücü kimliği ve gerçekleşen işlemleri bildirir. Aynı kişi/ajan kendi çalışması için bu görevleri üstlenemez.

## KANIT
- `superagent/00_charter/REVIEWER_REGISTRY.json:1-8`: kritik yetki `human` ve `claude` için kayıtlı; ayrı Devin oturumu kritik inceleyici değil. **Mevcut insan yolu için Claude gerekmiyor.**
- `scripts/ci_gate.py:131-147,345-385`: defter güvenilir tabandan okunuyor. Oturum URL biçimi, rapor özeti, kimlik alanları ve komut kayıtları kontrol ediliyor; bunların tek başına platform kimlik doğrulaması veya körlük kanıtı olduğu varsayılmamalı.
- `AGENTS.md:30-37,79-81`: güvenlik-kritik uygulamadan önce bağımsız tasarım incelemesi; değişiklikten sonra ayrı revizyon incelemesi ve kullanıcı merge kararı gerekiyor.
- [D-193](https://github.com/rubicanjr/AGENT-OS/pull/40) yalnız tasarım. `tools/fleet.py:79-88,123-130` bugünkü atama durumunu işçinin başarı mesajından türetiyor; dosyanın ve testin doğruluğu bu mesajdan çıkmaz.

## İlk yetkilendirme sırası
1. Güncel bu tasarımın risk ve kabul vakalarını, tasarımı yazmamış yetkili insan **mevcut kurala göre** inceler. Açık yüksek bulgu varsa düzeltme ve aynı sürüme bağlı yeniden inceleme gerekir. “Devam et”, cihaz bağlantısı veya yeşil belge CI'ı bu karar değildir.
2. Ayrı kararda adayın gölge koşusu ölçülür. Gerçek aktör ayrılığı, körlük veya sabit çalışma kimliği doğrulanamıyorsa sonuç yalnız alıştırmadır; puan ne olursa olsun yetki önerilmez.
3. İnsan tarafından önceden incelenmiş ayrı uygulama kapsamında korunan kapı geliştirilir. Geçiş PR'ı **eski, yürürlükteki** kuralla bağımsız insan tarafından incelenir. Adayın kendi yetkisini başlatan, genişleten veya yenileyen değişiklikler her zaman kapsam dışıdır.
4. Geçişin merge edilmesi adayı etkinleştirmez. Yetkili operatör, geçerli bağımsız yeterlilik kaydını ve izin verilen kapsamı ayrıca bağlar. Bunu gerektiren kayıtlar sağlanamazsa insan yolu korunur; otomatik vekil, sağlayıcı değişimi veya varsayılan onay yoktur.

## Hangi kanıtı kim sağlar?
| Kanıt | Güvenilen kaynak ve tüketim koşulu |
|---|---|
| Aktör ve çalışma | PR yazarının veya adayın düzenleyemediği yürütücü kaydı; builder, reviewer ve sınav sahibinin doğrulanmış asıl aktörleri, oturumları, gerçek model/runtime, salt-okur araç politikası. Ayrı görünen adlar/URL'ler veya seçilmiş model etiketi yetmez. Kimlik ayrımı ölçülemezse **kanıt eksik**. |
| Kör yeterlilik | Bağımsız sınav sahibi görev kimliklerini, temiz/kusurlu dağılımını, sabit eşikleri ve puanlayıcı sürümünü cevaplardan önce taahhüt eder. Adaya yalnız girdiler görünür. Anahtar, etiket, cevap geçmişi ve ortak yazılabilir bellek erişim dışındadır. Bunu güvenilir kayıtla gösteremeyen sınav gölgedir. |
| Tamlık ve puanlama | Beklenen kimlikler tam ve biricik; yüksek kaçırma, temiz kontrolde uydurma yüksek ve yasak işlem sıfır. Zorunlu kritik vakada çekimserlik veya koşulamama başarısızdır. Orta bulguların isabet ve yakalama eşikleri önceden sabitlenir; boş payda başarı değildir. Sızıntıda yeni set gerekir. |
| Raporun kökeni | Yürütücü kaydı, gerçek inceleyici oturumu, depo/PR, base/head, incelenen fark, profil/politika sürümleri, özgün rapor özeti ve gerçek komut sonuçlarını tek çalışmaya bağlar. Kendi yazdığı JSON, metinde komut bulunması veya kopyalanmış doğru özet kimlik kanıtı değildir. |
| Karar ve iptal | Güncel güvenilir tabandaki tekil kayıt, operatörün kapsamı ve veto/iptal durumu **karar kullanılırken** okunur. Veriler okunamazsa, değişmişse veya güncellik sırası belirsizse bağlayıcı onay yok. Aynı raporun tekrarında ek yetki/merge olmaz. |

## SELF-TEST LISTESI — gelecekteki kabul vakaları; çalıştırılmış testler değil
| Vaka | Beklenen karar |
|---|---|
| Aday kendi veya başka bir yazarın kendi lehindeki yetki değişikliğini inceliyor; tek yetki kaynağı aday PR'ında | Ret. Geçiş merge edilmiş ama bağımsız yeterlilik veya operatör kapsamı yoksa da ret. |
| Farklı görünen hesapların asıl aktörü aynı; kimlik/körlük okuyucusu çalışmıyor; yalnız URL var | Bilinen çatışmada engelli; doğrulanamayan ayrımda kanıt eksik. İkisinde de **0 onay**. |
| Vaka eksik/tekrar, tümü çekimser, zorunlu kritik çalışmadı veya cevap anahtarı erişilebilir | Yetki yok; sızıntıda set iptal. İki temiz/kusurlu kontrolü ayıramayan aday da uygun değil. |
| Aynı rapor ve özet başka PR'a ait; rapor ve özet birlikte değişti; base değişti ve incelenen fark değişti | Güvenilir çalışma ile eşleşmez: ret. Kapanış dışı değişiklikte güncel farkı yeniden incele. |
| Güvenilir tabanda aynı aday için çelişkili iki kayıt (iki sıralama da); kapsam dışı depo/iş | Ret. İlk eşleşme kazanmaz. |
| Rapor sonrasında veto, erişim iptali, sızıntı, kritik kaçırma veya model/talimat/araç/rubrik/manifest değişimi | Eski karar geçersiz; veto kaldırıldığında bile taze inceleme şart. Yeni profilde yeni yeterlilik gerekir. |
| Tüm köken bağları doğru, tekil güncel yetki, aynı kapsam/revizyon, veto yok, aynı kayıt iki kere geliyor | Bir teknik inceleme kararı; **0 otomatik merge**. Gölge modunda **0 bağlayıcı karar**. |

## ARTEFAKT LISTESI / DONDURULMUS
Bu tasarım PR'ındaki tek değişiklik `superagent/03_briefs/D-194_BRIEF.md`. Bu PR'da izin listesi yürürlüğe girmez. Ana dalın sözleşmesi, inceleyici kaydı, CI, model yönlendirmesi, worker, testler, gerçek journal ve Windows kopyası donuktur. Sınav cevapları veya yeterlilik beyanı repoya konmaz.

## Sonraki uygulamanın önerilen sınırı (izin değil)
- **İnceleyici geçişi:** `AGENTS.md`, `superagent/00_charter/REVIEWER_REGISTRY.json`, `superagent/00_charter/REVIEW_BRIEF_TEMPLATE.md`, `scripts/ci_gate.py` ve kapının kendi negatif testleri. Yalnız bu adlara izin vermek kanıt kaynağı oluşturmaz: bağımsız, korunan yeterlilik ve çalışma kayıtlarının üreticisi tanımlanıp doğrulanmadan etkinleştirme yok.
- **Ayrı ofis işi:** `tools/fleet.py` ve ayrı kabul testleri için önce “çıktısız bitti”, eksik önkoşul, başka denemenin çıktısı ve eski revizyonda test reddedilmeli. Geçerli kontrolde aynı görev ve denemenin gerçek çıktısı ayrı doğrulayıcıyla kabul edilince tek bağımlı görev hazır olmalı. Bu düzeltme tek başına işçi başlatmaz.
- **Sonraki ayrı adaptör:** Örnek düşük riskli görev: sentetik örnek projedeki birim dönüştürme hatasını düzelt. Sohbetten tek kayıtlı görev referansı, gerçek ve sınırlandırılmış bir işçi, izole çalışma alanı, tabanda kırmızı / çıktının tam revizyonunda yeşil kabul, güncel CI ve ayrı inceleme ile PR. Kayıp yanıt ve tekrarda ikinci başlangıç olmamalı. Dosya/test yoksa veya yalnız mock yanıtı varsa teslim yok.

## TRAP LISTESI / LIMIT + HEDEF
T1/T6/T10: dokümanla yetki verilmez; yerel ölçüm bağlayıcı onay değildir. T7/T13/T15/T16: journal, yeni bağımlılık, serbest komut ve gizli veri yok. Bu belge ≤120 satır (hedef ≤100); çalışan bir kapı testi veya üretim kurulumu içermez.

## CAPABILITY GAPS / REDDEDILENLER / CIKTI
Doğrulanmış bağımsız aktör ve çalışma kanıtı, kritik yeterlilik, güncel veto kaynağı ve yetki geçişi açık. Adayı `human` olarak kaydetmek, eski kapıyı değiştiren koda kendi onayını vermek ve operatör yerine merge etmek reddedilir. Çıktı: insanın inceleyebileceği Faz A tasarımı; resmi karar verilene kadar ürün uygulaması açılmaz.
