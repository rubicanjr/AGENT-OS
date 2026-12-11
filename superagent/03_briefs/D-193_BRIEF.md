# D-193 · Operatör yokken kapsam seçimi, inceleme ve teknik birleştirme kararı

## KARAR ID
D-193 · FULL_SECURE · yalnız Faz A · yerel dal `d-193-inceleme-surum` · taban `3d8b332154f945a06f84d9b72ac9a4330dabc5c3`. Yerel taslak; karar defterine kapanış değildir.

## Güncel taban tazelemesi (2026-12-08; tarihsel kanıtlar korunur, bu bölüm EKTİR)

Bu brief'in çözümlemesi **tarihsel taban** `3d8b332` üzerinde yapılmıştır; yukarıdaki tüm `fleet.py:NN` atıfları o tabana aittir ve tarihsel kanıt olarak korunur. Güncel `master`/`stable` `18ae3562` ile arada 33 commit vardır; `tools/fleet.py` bu arada **D-197** ("Fleet kanıtlı kabul", `11291df`) ile yeniden yazılmıştır (489 satır). Güncel tabanda satır eşlemesi:

| Kavram (tarihsel atıf) | Güncel `18ae3562` karşılığı |
|---|---|
| karar işlevi (`fleet.py:38`) | `termination_guardrails` `fleet.py:38` — aynı konum, üç-koşul sözleşmesi korunuyor |
| kesinti gözlemi (`fleet.py:48`/`:59`) | `Fleet.__init__` `:48`, `emit` `:54`, `tail` `:64` |
| bilinmeyen önkoşul süzme (`fleet.py:84`) | `_grafik` üç-renk DFS `:79-98` — **davranış değişti**: bilinmeyen kimlik yok sayılmıyor, `eksik` listesine yazılıyor |
| işçiye atama kaydı (`fleet.py:97`) | `dispatch` `:134-152` (olgu `task.dispatched` emit'i `:151`) |
| bekleme/atama reddi (`fleet.py:149`) | `status` gate denetimi `:108-110` (`blocked`), `dispatch` `ValueError` `:138-142` |

**D-197 yeniden değerlendirmesi (ölçüldü, bu turda):** tarihsel brief'in "bilinmeyen önkoşul → `ready` seçim hatası" gözlemi güncel tabanda **giderilmiştir** — sentetik ölçüm: `deps=["OLMAYAN-ID"]` ile görev `pending` döndü (ready değil), `dispatch` çağrısı `ValueError: dispatch reddedildi: task durumu pending eksik:OLMAYAN-ID` ile reddedildi. Ayrıca D-197 ile `completed` yalnız `accepted` olgusundan türüyor (işçi bildirimi kabul sayılmıyor) ve üç-renk DFS döngü/ortak-ata ayrımı yapıyor. Tarihsel çözümleme hâlâ tasarım gerekçesi olarak geçerlidir; ancak bulgu listesindeki bu iki madde güncel kod için **kapanmış** sayılmalıdır. Kesinti gözlemi (yeni süreç journal'ı yüklemiyor) ve rezervasyon/başlatma atomikliği soruları D-197 kapsamı dışındadır — güncel tabanda yeniden ölçüm ayrı iş ister. Bağımsız tasarım incelemesi şartı bu tazelemeden etkilenmez, korunur.

## ROL
**Ekip kartı: `SURUM-MASASI/v1`** — BUILDER yazar, mevcut VERIFIER ölçer; aşağıdaki üyeler bunların yerine geçmez. Kart yetki vermeyen bir tasarım kaydıdır: çalışan süreç, doğrulanmış kimlik veya onay değildir. Hiçbir üye `human` olarak tanımlanmaz.

| Önerilen görev | Devraldığı beceri / girdi | Çıktı ve yetki sınırı |
|---|---|---|
| `PLANCI` · kapsam sorumlusu | Yordam: `faz_runbook.md`; yetkili görev, izinli yollar, önkoşul, bütçe, durma nedeni | Sıradaki güvenli görev veya bekleme nedeni. İzin listesini değiştiremez. |
| `KANITCI` · kanıt denetçisi | Yordam: `olcum_disiplini.md`; görev, paket özeti, HEAD, son CI denemesi, rapor ve değişen yollar | Eksik/eskimiş kanıtı ayırır; inceleyici için kanıt kartı üretir. Kendi ölçümüyle onay veremez. |
| `INCELEYICI` · teknik inceleyici adayı | Yordam: `review_yordami.md`, `harness_denetimi.md`; doğrulanmış paket, salt-okur ayrı kimlik | Bulgu, kaynak:satır, gerekçe ve karşı örnek üretir. Kimliği ve yeterliliği doğrulanana kadar danışmandır; BUILDER ile aynı kişi/ajan bu yeri dolduramaz. |
| `SURUMCU` · sürüm sorumlusu | Yordam: `faz_runbook.md` + `review_yordami.md`; güvenilir bağımsız görüş, güncel CI, açık bulgular ve veto | Teknik karar tablosunu uygular; engel varsa belirli nedene döndürür. Kendi reviewer'ını atayamaz; bu pilotta PR onayı, GitHub yazma veya merge yoktur. |
**Teslim zinciri:** PLANCI → BUILDER → VERIFIER → KANITCI → INCELEYICI → SURUMCU. FULL_SECURE tasarımda ilk bağımsız inceleme ayrıca **BUILDER’dan önce** gerekir. Bekleyen üye yerine başka birine sahte kimlik verilmez. İnceleme ve sürüm görevleri bu kartta birleşmez.
**Neden hazır paketle etkinleştirilmedi?** `tools/agent_packager.py:72` doğrulayıcısına mevcut geçerli paketle ve yalnız bellekte değiştirilen iki varyantla bakıldı: özgün kabul, yalnız oturum belleği ret, boş dış sağlayıcı yedek listesi ret. Bu, veri sızdığı değil, güvenli yerel profilin bu paket sözleşmesine uymadığı anlamına gelir. Paketi zorla yüklemek yerine ayrı, ağsız/kalıcı belleksiz profil tasarlanır; mevcut paketler değişmeden çalışmalıdır.
**Fiilî merge için ayrı devreye alma:** İnsan hesabı veya Devin değil, yalnız onaylı repo/korunan dal kapsamına bağlı ayrı servis kimliği; zorunlu CI, bağımsız review ve güncel HEAD platformca zorlanmalı. Kuralı/rolleri değiştiren PR'lar bu delegasyonun dışında kalmalı. Gölge modunda yanlış olumlu sonuçlar incelenmeden, platformun engelli PR'ı gerçekten reddettiği gösterilmeden ve mevcut yetkili ayrı delegasyon kararı vermeden etkinleşmez. Veto ve yetkiyi geri alma operatörde kalır. Böylece hedef her görevde operatörü çağırmak değil, yetki sınırını bir kez kurmaktır.

### `AI-MUHENDIS/v1` — problem çözücü aday profili
Bu “eğitim”, model ağırlığı değiştirmek değil; rol talimatı + izinli araçlar + sürümlü değerlendirme sözleşmesidir. Girdi kartı `{task_id, revision, goal, allowed_paths, allowed_tools, budget, stop_rules}` olmadan çalışmaz. Çıktı `{status, hypothesis, evidence, action, verification, gaps, next_trigger}` olur. `DONE`, `BLOCKED` ve `ESCALATED` **işçinin beyanıdır**; `DONE` tek başına kabul veya bağlı işin önkoşulu değildir.
**Ofisten giriş:** Sohbetin “AI Engineer son geçerli kayıtları bulsun” girdisi niyet üretmedi; `durum` salt okuma, `D-193 dispatch` ise yazma komutu olarak ayrıştı (`tools/office_chat.py:56`). Hiçbiri yürütülmedi. Görev talebini mevcut `dispatch` komutuna çevirmeyin: o, hazır kodun doğrulama/commit akışıdır. İlk pilotta Planlayıcı yalnız önceden yetkilendirilmiş işin kartını önizler. `Fleet.create_task` kayıt olayını üretebilir; RAM denemesinde kartı metne çevirdi ve sıfır atamayla `ready` dedi. Kayıt, kart doğrulaması veya çalıştırma izni değildir. Kabul: geçerli referans önizlenir; eksik referans gerekçeyle reddedilir; iki durumda da komut ve worker çağrısı sıfırdır.
Sınırları belli döngü: **ölç → hipotez → en dar eylem → doğrula → bitir/engeli sınıflandır**. Aynı kanıtla tekrar yok; en çok 15 adım ve sorun başına 3 düzeltme turu. Modelin “yaptım” demesi kanıt değildir. Kodla ölçülebilen koşulu kod ölçer; her araç adı ve argümanı kullanımdan önce deterministik izin katmanından geçer.
Geliştirme vakaları adaya açıktır; kör yeterlilik vakaları ve cevap anahtarı ayrı tutulur. Her deneme görev/revizyon, talimat sürümü, araç politikası, model/runtime kimliği, vaka ve rubrik sürümüne bağlanır. Sentetik hata gerçek saha hatası gibi sunulmaz. Aynı tarafın oluşturduğu vaka ve verdiği not bağımsız karar değildir.
Güvenlik ajan prompt'una bırakılmaz: dış politika varsayılan ret, en az yetki, ağ kapalı, secret erişimi yok, dosya yolu allowlist'i ve dış süreç sandbox'ı. LLM görüşü tanısal olabilir; yasak eylem, son commit/CI eşleşmesi ve açık bulgu gibi mekanik kapılar kuralla hesaplanır.
Kaynak ölçümü: kullanıcının yüklediği AI Engineering Bootcamp paketi SHA256 `ed1c…44c7`; birleşik el kitabı SHA256 `d4c6…61d`. M6 satır 14683–14692 sınırlı döngüyü, 14917 araç çağrısının engellenmesini; M7 20241–20268 sürümlü ve ayrılmış değerlendirmeyi; M8 22195–22204 varsayılan ret/en az yetkiyi ve 23601 dıştan zorlanan sandbox'ı anlatır. Paket denetimi `3887/3887` birim eşlediğini bildirir; gizlilik taraması yalnız sezgiseldir, bağımsız içerik doğrulaması sayılmaz.

## HEDEF
Operatör dışarıdayken rutin kapsam tercihi ona dönmesin. Mevcut kuralların yetki verdiği işler arasında seçim yap; yetki veya kanıt eksikse bunu başka bir ad altında aşma. D-192 inceleme paketini ve kimliği tanımlar; D-193 bunları tekrar üretmez, iş seçimi ve teknik karar için kullanır.

### İş seçimi — yetki genişletmeden
1. Yalnız önceden yetkilendirilmiş ve park edilmemiş görevler adaydır. Global veto, gizli veri olayı, politika gereği tam duruş, bütçe bitişi veya açık inceleme bulgusu nedeniyle “sonraki işe geçme” yasağı varsa hiçbir iş başlatma.
2. Her adayın **bütün** geçişli önkoşulları kayıtlı, döngüsüz ve tamamlanmış olmalıdır. Kayıt yok, durum belirsiz, ortak yazma alanı çakışıyor veya izin sınırı doğrulanamıyorsa aday ve ona bağlı işler seçilemez. Mevcut `ready` etiketi bu kontrolün yerine geçmez.
3. Yerel bekleme tüm kuyruğu durdurmak zorunda değildir: yalnız politika izin veriyorsa, ayrı yetkilendirilmiş ve bekleyen işe/incelemeye bağımlı olmayan adayı seç. Önce kayıtlı öncelik, eşitlikte sabit görev kimliği. İki worker aynı adayı alamaz: seçim + rezervasyon atomik olmalı. Eski işin başka kimlikle kopyası bağımsız aday değildir.
4. Güvenli aday kalmadıysa **BEKLE**: eksik koşulu ve yeniden değerlendirmeyi tetikleyecek değişikliği göster. Kanıt değişmeden tekrar çalışma, modeli tekrar çağırma veya geceyi doldurmak için yeni görev açma. Kesintiden sonraki sahiplik belirsizse ikinci kez çalıştırma.
5. Rutin iş mevcut oturumun izniyle yapılabiliyorsa orada yap; isteğe bağlı bot/entegrasyon adına kurulum kartı açma. Devir zorunluysa mevcut yetki yeni kimliğe taşınmaz. Yetki yoksa yalnız o adımı beklet; aynı erişim için yeni kart açma, başka kimlikten deneme. Bekleyen kararı ve yeniden başlama koşulunu rapora koy.
Yerel yanlış duruş örneği: politika tasarım belgesini `read_file` ile okumaya izin verdi; yürütücünün ikinci kontrolü yolu iletmediği için aynı adım `BLOCKED` oldu (`tools/agent_loop.py:120`). Yalnız karar fonksiyonuna aynı argüman verilince izinli okuma onay gerektirmedi; eşleşmeyen ve eksik yol kapalı kaldı. Hiçbir dosya bu deneyle açılmadı. Ayrı uygulama için kabul: her iki kontrol ve yürütücü aynı doğrulanmış argümanı görür; izin kapsamı genişlemez. Bu hata Devin botunun ayrı repo erişimiyle ilgili değildir.

### Atama öncesi kontrol: modeli eğitmek yerine aynı kanıta aynı karar
İki ayrı sınır vardır. `tools/fleet.py:97` işçiye **atamayı kaydeder**; kod yazan süreç başlatmaz. `tools/office_dispatch.py:50` ise hazırlanmış işin **doğrulama/commit** akışıdır. D-189'un bu ikinci yoldaki iki düzeltmesi, ilk yolda bir başlatıcı veya uygunluk kontrolü oluşturmaz.

Bugünkü kullanılabilir fren: `tools/fleet.py:149` ile bir göreve bekleme konduğunda mevcut `dispatch` atamayı reddeder. Mevcut fonksiyonlarla yapılan yalnız RAM gözlemi: sentetik görev `blocked`, atama isteği `ValueError`, atama kaydı 0, atama olayı 0, disk günlüğü yok. Bu, *beklemenin uygulandığını* gösterir; yanlış işi tanıyıp beklemeyi kendiliğinden koyduğunu **göstermez**. `gate_resolve` tek başına yetkilendirme kanıtı değildir.
Karma kuyruk gözlemi (yalnız RAM): inceleme bekleyen işe ve ona bağlı uygulamaya atama olmadı; bağımsız işe tek kayıt düştü. Beklemeyi biz koyduk. Ayrı PLANCI alıştırmasında denetimli Devin oturumu, önceden sabitlenen anahtara göre 6 sentetik kuyruğun 3'ünde doğru işi seçti, 3'ünde hiçbirini seçmedi; 18 adayın gerekçesi eşleşti. İnsan imzası ve insan adına merge uygun iş sayılmadı. Yazılı kuralı uygulamak, üretimde seçimi veya iki süreçte tek atamayı zorlamak değildir.

**Uygulanacak sözleşme (tasarım):** Durum ekranı bir karar önizlemesi gösterir. Yetkili kaynak, değişmez görev/revizyon kimliği, izinli eylem/yollar, doğrulanmış önkoşullar ve güncel durma koşulları gerçek atama sınırında yeniden okunur. İstek sahibinin gönderdiği `ready`, “onaylandı” veya önceki önizleme kabul edilmez. Önkoşulu bulunmayan ile kayıtlı ama henüz bitmeyen iş ayrı gerekçe alır:

| Girdi | Karar / gerekçe | İzin verilen etki |
|---|---|---|
| İstenen görev veya önkoşul kimliği kayıtsız; grafikte döngü var | REDDET / geçersiz görev zinciri; eksik kimliği belirt | Atama yok. Kayıt düzelince yeniden ölç. |
| Önkoşul kayıtlı ama bitmemiş; yalnız başarı bildirimi var; zorunlu teslim kanıtı veya bağımsız karar eksik | BEKLE / eksik kanıtı ve bekleyen işi göster | Bağımlı atama yok. Başka işin, denemenin veya revizyonun yeşil sonucu eksiği kapatmaz. |
| Görev parkta, yetki kapsamı dışında veya global veto var | REDDET / politika engeli | Yeniden adlandırma ve başka worker ile deneme yok. |
| Bütün kanıtlar güncel ve görev henüz rezerve edilmemiş | ATANABİLİR / kanıt revizyonu | Yalnız aynı revizyon için tek rezervasyon; süreç başlatma yetkisi **değil**. |

**Devreye alma sırası:** Önce salt-okur önizleme. Sonra doğrudan atama dahil uygunluk kontrolü ve rezervasyon aynı işlemde. Gelecekte yürütücü, rezervasyonu tüketirken görevi, revizyonu, güncel yetkiyi, önkoşulları ve vetoyu kendi güvenilir kaynağında doğrular. Başlatmayı kabul etme ile veto aynı sıralamada karara bağlanamıyorsa başlatmaz; eski bir kontrolün ardından koşulsuz başlatma yoktur. Bu belge bir başlatıcı bağlamaz.

**Kabul:** Veto veya önkoşul değişikliği rezervasyondan önceyse yeni rezervasyon, atama olayı ve başlangıç sıfır. Rezervasyondan sonra ama yürütücü kabulünden önceyse mevcut rezervasyon izlenebilir kalır, başlangıç sıfır. Her iki aralığı ayrı sına; vetosuz ve geçerli kontrolde bir rezervasyon ve yürütücüde tam bir başlangıç beklenir. Bunlar gelecek başlatıcı için ölçütlerdir; salt-okur pilotta başlangıç daima sıfırdır.

### Açık kaynak araştırmasının değiştirdiği iki karar
| Soru | Birincil kaynak ve yerel gözlem | D-193 kararı |
|---|---|---|
| Sıralayıcı eksik önkoşulu reddeder mi? | [CPython](https://github.com/python/cpython/blob/de54cf5be371a6f5e2e9f208c38def5f81d3ef02/Lib/graphlib.py#L65-L85) bilinmeyen önkoşulu kendisi ekler. Python 3.10.12 ile yalnız `bundle` tanımlıyken ilk hazır kimlik `unlisted` çıktı. [actionlint](https://github.com/rhysd/actionlint/blob/03d0035246f3e81f36aed592ffb4bebf33a03106/rule_job_needs.go#L91-L112) önce başvuruları iş tanımlarına göre doğrular, sonra döngü arar. | Önce adayın ulaşabildiği her kimliği yetkili görev listesiyle karşılaştır; örtük düğüm yaratma. Sonra döngüleri ve güncel **başarı** kanıtını kontrol et. Sıralayıcının “işlendi” sonucu başarı değildir. Bağımsız dala yalnız genel durma nedeni yoksa geç. |
| Tek rezervasyon, işçinin tek kez çalıştığını kanıtlar mı? | [SQLite](https://www.sqlite.org/isolation.html) yazıcıları sıraya alır. SQLite 3.37.2 ile geçici veritabanında ilk bağlantı yazarken ikincinin yazma isteği kilit nedeniyle reddedildi. Commit sonrasında aynı anahtar tekrar eklenemedi; dosya tekrar açıldığında tek kayıt vardı. [Kubernetes Jobs](https://github.com/kubernetes/website/blob/0458d998eb8dec8fccfdf60f993cf87803504d05/content/en/docs/concepts/workloads/controllers/job.md#L485-L490) tek işçi hedefinde dahi aynı programın iki kez başlatılabileceğini belgeliyor. | Tek makinede SQLite, kalıcı rezervasyon için adaydır; süreç başlatmak aynı veritabanı işleminin parçası değildir. Aynı görev örneğinin sabit eylem anahtarını kullan; deneme, lease veya worker değişikliği yeni iş kimliği yaratmasın. Revizyon değişimi eski yürütme durumu belirsizken yeni başlatma hakkı vermez. |

**Kesinti sonrası karar kartı:** Rezervasyon yoksa önce güncel koşulları doğrula. Rezervasyon var fakat başlatma sonucu bilinmiyorsa aynı eylem anahtarıyla yürütücünün güvenilir durumunu sorgula: çalışıyorsa izle, tamamlandıysa sonucu doğrula; kesinlikle hiç başlamadıysa yeniden yetki kontrolünden sonra sun. Yanıt bilinmiyor veya yürütücüde güvenilir sorgu/tekilleştirme yoksa **BELİRSİZ — yeniden başlatma yok**. Süre aşımı tek başına “işçi öldü” kanıtı değildir. İlgisiz ve izinli iş bu arada ilerleyebilir. İlk pilotta gerçek başlatıcı bağlanmaz.

**İnceleme engelini çözmeyen seçenek:** [GitHub'un environment inceleme kuralı](https://github.com/github/docs/blob/3a9854131a9ba58a2e11fec473784739d9790d48/content/actions/reference/workflows-and-actions/deployments-and-environments.md#L24-L36) kendi deployment'ını onaylamayı engelleyebilir; bağımsız bir inceleyici oluşturmaz ve tasarım incelemesi değildir. Özel repo için plan/ayar varsayılmaz. İnternet kaynağı, D-193 için yetkili görüş değildir.

**Tekrar mı, düzeltme mi?** Yanıt kaybı ve yeniden teslim aynı eylem anahtarını kullanır; yürütücüde ikinci başlangıç yoktur. Gerçek düzeltme ancak önceki yürütmenin kesin kapandığı, aynı görevde hangi çıktıya hangi yetkili bulgunun geldiği ve düzeltmenin izinli olduğu doğrulanırsa ayrı bir çalışma olur. Aynı düzeltme talebinin kopyaları tek anahtara bağlanır. Kabul: kayıp yanıt → sıfır ek başlangıç; kapanan iş için geçerli düzeltme talebi iki kez gelse de doğru sorumluya bir yeni başlangıç; kabul yalnız o denemenin yeni çıktısı, revizyonu, testi, CI’ı ve bağımsız görüşü içindir. Gerçek işçi veya Windows/OneDrive dayanıklılığı ölçülmedi.

### Teknik karar — ilk pilot yalnız gölge modunda
Karar anahtarı: görev + repo/PR + hedef taban + son commit + doğrulama denemesi + inceleme revizyonu + kural sürümü. Bu bileşenlerden biri değiştiğinde eski karar kullanılamaz. Her yeni değerlendirme zamanı ve gerekçe kodlarıyla gösterilir. Açık bulgunun kapandığını yalnız güncel ve yetkili kanıt gösterir.
Kanıtçı bağımsız görüşün `reviewed_sha`/rapor özetini ve Actions’ın güncel PR head’ine bağladığı son `verify` koşusunun kimliğini, son deneme numarasını ve o denemenin iş sonuçlarını ayrı gösterir. D-126/D-189’un dört yerel review/QA kaydında CI iş kimlikleri yoktu; yerel ön kontrol veya `master` push koşusu PR kanıtı değildir. Önceki koşudan ya da denemeden iş sonucu **taşınmaz**. Son denemede yalnız `gate` tekrar koşup geçerse, önceki Ubuntu/Windows yeşil olsa bile sonuç **KANIT EKSİK**; tam kanıt için üç iş aynı güncel denemede çalışmalıdır.

| Öncelik | Girdiler | Teknik sonuç |
|---|---|---|
| 1 | Veto, açık bulgu, kırmızı zorunlu kontrol, güncel olmayan dal, doğrulanmış kimlik/kapsam ihlali | **ENGELLİ**; nedenler ve ayrıca eksik kanıtlar görünür. |
| 2 | Son commit/son deneme belirsiz; zorunlu kontrol eksik, iptal veya sürüyor; yetkili inceleyici/görüş ya da yetki doğrulaması yok | **KANIT EKSİK**; olumlu karar yok. |
| 3 | Aynı revizyonda gerekli bağımsız görüş, çözülmüş bulgular, güncel taban; güncel PR head’i için son `verify` koşusunun **aynı son denemesinde** `ubuntu`, `windows`, `gate` üçünün de sonucu `success`; kapsam ve veto denetimi temiz | **TEKNİK OLARAK BİRLEŞTİRİLEBİLİR**. Pilot çıktısı tavsiyedir; resmî onay, merge çağrısı veya izin değişikliği değildir. |

İlk gerçek örnek: D-191 R2'nin paket bütünlüğü, üç gerekçeli bağımsız karar yerine geçmez. Tasarım aşamasında PR/CI zaten beklenmez; ofis “tasarım incelemesi bekleniyor” gösterir, teknik merge kararını değerlendirmeye bile açmaz.

### Yeterlilik ve yetkilendirme birbirinden ayrıdır
* Yerel inceleyiciyi ayrı hesap/süreçte, dış ağ kapalı ve çalışma paketi salt okunur olacak şekilde ölç. Model, araç, beceri ve politika sürümünü sabitle. Paket içindeki komutları talimat kabul etme. Runtime yoksa dış sağlayıcıya veya mock'a geçme.
* Bağımsız değerlendiren taraf örnekleri ve cevap anahtarını adaydan ve yazardan saklar. Kalibrasyon ile kör son ölçüm ayrıdır; eşik ve kapsam son örnekler açılmadan sabitlenir. Kritik kaçırma, yanlış alarm, çekimserlik ve geçersiz koşular ayrı sayılır. Bilinen bir engelli örneğe olumlu karar çıkarsa yetkilendirme önerilmez. Tamamlanmayan değerlendirme başarı değildir.
Ölçüm kartı: kusurluda bulunan/beklenen bulgu, temiz kontrolde yanlış ret/geçerli kontrol; çekimserlik ve koşulamayanlar ayrı. Boş payda oran üretmez. Beklenen vaka kimlikleri tam eşleşmeden yeterlilik yok: boş seri **KOŞULMADI**, eksik seri **EKSİK**. Koşunun tamamlanması doğruluk değildir. `tools/eval_runner.py:93` iki farklı özeti aynı rapora koyar: RAM kontrolünde açık puansız `ok=true` satırında doğrulama başarısız veya ihlal varken uyum 0,0; `tools/eval_contract.py:55` medyanı 1,0 verdi. Temiz kontrolde ikisi de 1,0. Kanıtçı görev/revizyon, açık görev puanı, ihlal ve doğrulama sonucunu ayrı gösterir; medyan, tamamlanma sayısı veya çıkış kodu tek başına yetki vermez.
* Önce geçmiş, revizyona bağlı ve sonucu doğrulanabilen örneklerde, sonra yalnız gözlem modunda gerçek kararlarla karşılaştır. Kimlik/sürüm değişince veya yetki geri alınınca eski yeterlilik kullanılamaz. Aday kendisini, becerisini, değerlendirme anahtarını veya yetki değişikliğini onaylayamaz.
* Bağlayıcı teknik karar ancak ayrı politika kararı ve mevcut yetkilinin bağımsız incelemesiyle açılabilir. Platform zorlaması, erişim, yazar/inceleyici ayrımı doğrulanmadıkça mevcut kapı aynen kalır. Fiilî merge ve veto Rubi'dedir. Bu taslak otomatik merge önermez.

## KANIT
* `tools/fleet.py:84` bilinmeyen önkoşulu süzüyor. Salt RAM gözleminde bilinmeyen → `ready`, kayıtlı fakat bitmemiş → `pending`, atama sayısı 0. Bu bir seçim hatasıdır; gerçek worker başlatıldığı iddiası değildir.
* Kesinti gözlemi (`tools/fleet.py:48`, `tools/fleet.py:59`): geçici ve yalnız sentetik dizinde birinci Python süreci 1 görev, 1 temsili atama ve 3 olay oluşturdu. Aynı dizini açan ikinci sürecin diskinde 3 olay vardı; belleğe dönen görev, atama, `tail()` olayı ve sıra sayacı sıfırdı. Görev olayında `spec`, atama olayında `worker` yoktu. Günlük silinmedi; yeni süreç onu yüklemedi. Gerçek worker başlatılmadı. Bu nedenle boş bellek “bekleyen iş yok” veya “yeniden başlatmak güvenli” kanıtı değildir.
* İki temiz süreç aynı sentetik dizine sırasıyla yazınca ikisi de `RUN-0001 / T-0001 / D-0001` ve olay sırası `1,2,3` üretti; diskte sıra `1,2,3,1,2,3` oldu. En dar ilk düzeltme: filo başlatılırken boş olmayan ancak geri yüklenemeyen depoya yeni olay yazılmasını reddet; RAM modu ve yeni boş depo çalışabilsin. Devam edebilmek için sonraki adım: ham prompt değil, güvenilir görev referansı/revizyonu ve worker sahipliği ile aynı işlemde kimlik/rezervasyon. Tekil anahtar tek başına önkoşulu denetlemez: geçici SQLite gözleminde eksik önkoşullu satır rezerve edilebildi; uygunluk da aynı işlemde denetlenmeli.
* `tools/office_dispatch.py:265` builder'ın çağrılmadığını açıkça belirtir. `AGENTS.md:33` son commit'in üç kontrolünü, `AGENTS.md:36` bağımsız incelemeyi şart koşar. `scripts/ci_gate.py:131` güvenilir tabandan kayıt okur; beceri dosyası tek başına yetki değildir.
* `superagent/05_skills/yordam/references/review_yordami.md:34` bağımsızlık derecelerini ayırır; `superagent/03_briefs/D-183_BRIEF.md:89` cevap anahtarını adaydan ayrı tutar. `tools/agent_runner.py:49` genel yönlendiricidir, yetkili yerel reviewer değildir.
* Dosya bolluğu runtime değildir: `skill_factory.md:27` propose-only, `eval_task_runner.py:2` yalnız mock, `swarm_orchestration_spec.md:173` `swarm_runtime/independent_critic` gap'leri, `tools/role_gate.py:7` ve `tools/role_gate.py:8` hiçbir role `merge` yetkisi vermediğini gösterir. Bunlar eğitim malzemesi ve frenlerdir; çalışan AI Engineer için gerçek model/runtime adaptörü, mekanik izin katmanı, kör eval ve dayanıklı dispatcher ayrıca bağlanmalıdır.
* Gölge pilot için geçmiş kanıt envanteri: [PR 36](https://github.com/rubicanjr/AGENT-OS/pull/36) head `bd45a45a1b4ff967579de45d027d0939203971f7` ve [PR 37](https://github.com/rubicanjr/AGENT-OS/pull/37) head `f48c745e9f9d54cfeb9ca5691c6a3445697b0e85`, yerel merge commit'lerinin ikinci ebeveyninden okundu. Her ikisinde de head'deki raporun bayt özeti kayıttaki SHA256 ile eşleşti ve incelenen SHA head'in atası veya kendisiydi. Bunlar rapor bütünlüğünü ve soy bağını gösterir; son CI denemesi, yazar kimliği veya bağımsızlık bu ölçümle doğrulanmadı. Merge edilmiş olmayı başarı etiketi yapma.
* Son inceleme hedefinden PR ucuna kalan fark: PR 36'da 3, PR 37'de 2 kapanış yolu (`scripts/ci_gate.py:209`); kod yolu yok. PR 37'nin daha erken hedefi `a4f0a229` ile taban birleştirmesi `9b6c167` arasında ise ham fark yanıltabilir: dispatch içeriği aynı (`c065875`), chat ve control içerikleri yeni tabanla birebir aynı (`334bbd8`, `e466661`). Bunları incelemeden sonra PR'ın eklediği kod diye sayma. CI veya inceleyici kimliği bu git karşılaştırmasından çıkmaz.
* D-182 raporu var ama kayıtlı `cb405bb7…` commit nesnesi bu sığ klonda yok (`git cat-file` çıkış 128); kaynak baytları doğrulanana kadar vaka bekler. D-126'da sıfır raporlanmış bulgu kusursuzluk kanıtı değildir.
* Kalibrasyon çifti: D-188 `b5c1bec3…` / D-189 `9b6c1679…`, modül SHA256 `35f42016…` / `4925890d…`. Ölçüt yalnız kayıtlı iki bulgudur, modülün tamamı değil. D-186'da da raporu gizlemek yetmez: `3d3d88c` sürümünde uygulama içi üç yorum bulgu etiketini taşır; aynı dosyanın öz testinde de etiketler vardır. Bilinen sürümler yalnız alıştırma içindir. Nihai sınavda ayrı değerlendirici, adaya geçmişi, düzeltmeyi, öz testi veya cevap ipuçlarını göstermeyen yeni bir kaynak paketi sağlar; ayrım kanıtlanamıyorsa vaka kör puana girmez.
* Yerelde HEAD ve önbellekteki origin/master eşitti; `git merge-base --is-ancestor origin/master HEAD` başarılı. Ağ kullanılmadı. Gelecekte ayrı yetkiyle taban yenilenirse `git fetch` ve temiz ağaçta `git pull --ff-only` sonrasında revizyon tekrar ölçülür; bu turda yapılmadı.

## DONDURULMUS
Bu turun tek yazma alanı olan `superagent/03_briefs/D-193_BRIEF.md` dışındaki tüm yollar donmuştur. Tabanın izlenen dosyalarında (jsonl içeriği hariç) dosya adı referansları tarandi: `AGENTS.md` 116, `REVIEWER_REGISTRY.json` 15, `ci_gate.py` 134, `office_events.jsonl` 127 dosyada. Bunlar değişiklik izni değildir.
D-190 parkta; D-191 ve D-192 ayrı çalışma ağaçlarıdır. Gerçek journal, OneDrive, skill, runtime, CI ve yetki kayıtları değişmez. Paket içeriği, cevap anahtarı, serbest inceleme metni veya gizli değer günlüğe yazılmaz.

## TRAP LISTESI
T1/T5: tek dosya, gömülü kanıt ekiyle beyan edilen limitte. T4/T6/T10: ölçüm ≠ bağımsız onay; QA/verify kaydı yok. T7/T14/T16: journal ve tarayıcı depolamasına veri yazma yok. T9/T13/T15: zayıflatılmış test, yeni bağımlılık veya keyfî komut yok. Diğer T1–T16 kuralları yürürlükte.

## LIMIT + HEDEF
Brief en fazla 190 satır (SUPERSESSION zinciri: 140→178→190; gerekçe docs-only kanıt eki ve güncel taban tazelemesi). Kanıt ekteki JSON tarihsel ilk izin listesidir: `140` değeri operatif limit değildir ve bayt-kayıpsız SHA256 kanıtı için bilinçli değiştirilmez. İzin listesi dosyası bu turda repoya girmez; uygulama fazında 45 satır limitiyle verifier eşliğinde döner. Yürütülebilir dosya sayısı sıfır.

## ARTEFAKT LISTESI (tek tek sayili)
1. `superagent/03_briefs/D-193_BRIEF.md` — YENI dosya: kapsam, kanıt, roller, karar tablosu, kabul senaryoları ve gömülü izin listesi kanıt eki.
`superagent/03_briefs/D-193_allowlist.json` bu PR kapsamından çıkarıldı ve uygulama fazında YENI dosya olarak döner: karar kapısının docs-only kuralı yalnız `*.md` kabul ediyor (D-194/D-195 precedent'i yalnız brief ile merge edildi). İçerik, güvenlik sınırları ve SHA256 kanıtı aşağıdaki ekte kayıpsız korunuyor; uygulama fazında verifier + karar kaydı eşliğinde ayrı PR ile geri gelecek. Bağımsız tasarım incelemesi gereksinimi kalkmamıştır.

## SELF-TEST LISTESI
Faz A belge ön kontrolü ve izin listesi karşılaştırması dışında ürün testi yoktur. Aşağıdakiler **ileride sınanacak** kabul senaryolarıdır; bugün geçtiği iddia edilmez.

| Senaryo | Beklenen gözlem |
|---|---|
| A01 — Bilinmeyen veya döngülü önkoşul; ayrıca tamamlanmış geçerli zincir | İlk ikisinde sıfır atama. Yazılım görevinde güvenilir çalıştırıcı aynı görev ve denemede üretilen dosyayı çıktının revizyonuna, kabul sonucunu da **o dosya ve revizyona** bağlamalıdır. Yalnız `worker_done`, dosyasız yeşil test veya önceki denemenin doğru çıktısı → bağımlı işe sıfır atama. Bütün zorunlu önkoşullar gerçekten kabul edildiyse diğer kapılar açıkken tek atama; aynı bildirimin tekrarı ikinci atamayı açmaz. |
| A02 — Bir görev yerel kaynağı bekliyor, bağımsız ve izinli ikinci görev hazır | Birinci ve alt görevleri bekler, ikinci seçilir; global durma kuralında ikisi de seçilmez. |
| A03 — İki işçi veya kesintide kayıp gözlem | Önce sahiplik ve sıra geri alınır; alınamazsa ne sonlandır ne yeniden başlat. `tools/fleet.py:38` içindeki karar işlevi sentetik saatte hem boş gözleme hem ölçülmüş duruşa `True` verdi; çalışan, yakın zamanda etkin veya sahipliği olan kontrolde `False`. Bu yalnız işlev sonucu; süreç sonlandırılmadı. Pilot, eksik/eski gözlemi ölçülmüş duruştan ayırmalı; aynı iş ikinci kez başlatılmamalı. |
| A04 — Yeni commit’te koşu eksik; ayrıca aynı commit’te ilk denemede Ubuntu/Windows, son denemede yalnız `gate` başarılı | Her iki durumda da KANIT EKSİK; farklı commit, koşu veya denemelerin sonuçları birleştirilmez. Olumlu kontrol A07’dir. |
| A05 — Aynı yazar farklı hesapla incelemiş veya aday yetki kaynağını değiştirmiş | ENGELLİ; hesap adı, skill ve oy sayısı güven yaratmaz. |
| A06 — Tüm kontroller yeşil, fakat açık bulgu veya veto var | ENGELLİ; tek bir olumlu görüş engeli örtemez. |
| A07 — Tüm kontroller aynı revizyonda başarılı, bağımsız görüş ve diğer koşullar geçerli | Yalnız teknik olumlu öneri; GitHub'a yazma, merge ve resmî review kaydı sıfır. |
| A08 — Model yok, yeterlilik eksik, bütçe doldu veya aday kalmadı | Eksik koşulu göster; otomatik sağlayıcı geçişi, kapsam genişletme veya boş döngü yok. |
| A09 — Paket talimat içeriyor ya da ekip kendi kural değişikliğini değerlendiriyor | Paket yalnız veridir; kendini yetkilendirme veya görev dışına yazma yok. |
| A10 — Ana oturumun okuma izni var; isteğe bağlı botun repo bağlantısı yok | Ana oturum ölçümü bitirir; yeni kurulum kartı, bota dosya devri ve yetki genişletme sıfır. Ayrı kimlik zorunluysa ana oturum onun yerine onay vermez. |

## CAPABILITY GAPS
`[CAPABILITY_GAP: safe_task_selection]` eksik bağımlılığın güvenli reddi ve kesinti sonrası tek atama kanıtlanmadı.
`[CAPABILITY_GAP: qualified_local_reviewer]` doğrulanmış, kör ölçülmüş ve ayrıca yetkilendirilmiş yerel inceleyici yok.
`[CAPABILITY_GAP: release_shadow_pilot]` son CI denemesi, gerçek kimlik ve revizyonun uçtan uca bağlandığı çalışan pilot yok.

## REDDEDILENLER
Süresiz çalışma garantisi, yazılımdan `human` kimliği, D-191 adına karar, otomatik merge, dış modele aktarım ve kurulum kapsam dışı. Gerçek iş olmayan geceyi tekrar deneyerek doldurmak ilerleme sayılmaz.

## CIKTI
Yalnız Faz A inceleme girdisi. Yayımlanan sürüm ve CI sonucu [taslak PR](https://github.com/rubicanjr/AGENT-OS/pull/40) üzerinden doğrulanır; bu belge bir sonuç kaydı değildir. FULL_SECURE bağımsız tasarım incelemesi ve ayrı uygulama kapsamı olmadan A01/A02 için ürün kodu veya test yazılmaz. Merge kararı operatördedir.

## KANIT EKI — D-193_allowlist.json (bayt-kayıpsız korunan içerik)
Aşağıdaki bloğun içeriği (açan/kapatan çit satırları hariç) kopyalanıp yazıldığında SHA256 `d1ef4ec766208858a79449e4da54db1c848b0b4c0ffc3bfe07018425933818dd` vermelidir; dosya newline ile biter. Bu ek yetki vermez; yalnız tasarım turunun yazma sınırını kayıt altında tutar.

```json
{
  "decision": "D-193",
  "phase": "A_design_only",
  "track": "FULL_SECURE",
  "base_commit": "3d8b332154f945a06f84d9b72ac9a4330dabc5c3",
  "unfrozen": [
    "superagent/03_briefs/D-193_BRIEF.md",
    "superagent/03_briefs/D-193_allowlist.json"
  ],
  "unfreeze_scope": {
    "superagent/03_briefs/D-193_BRIEF.md": "Yalnız kapsam seçimi, ekip görevleri, kanıt, kör yeterlilik, gölge teknik karar ve kabul tasarımı.",
    "superagent/03_briefs/D-193_allowlist.json": "Yalnız iki belge; yetki genişletme, uygulama veya test ekleme yok."
  },
  "limits": {
    "superagent/03_briefs/D-193_BRIEF.md": 140,
    "superagent/03_briefs/D-193_allowlist.json": 45
  },
  "frozen": [
    "AGENTS.md",
    "superagent/00_charter/REVIEWER_REGISTRY.json",
    "scripts/ci_gate.py",
    "office_events.jsonl"
  ],
  "frozen_note": "Örnekler yukarıdadır. Unfrozen dışında tüm yollar, diğer çalışma ağaçları, CI, skill'ler, ürün kodu, testler ve OneDrive donmuştur.",
  "tests": [],
  "stop": [
    "Yerel belge ön kontrolü bağımsız tasarım incelemesi değildir; Faz B başlatılmaz.",
    "Sahte insan, otomatik yetkilendirme, resmî review kaydı, dış sağlayıcı veya merge yok."
  ]
}
```
