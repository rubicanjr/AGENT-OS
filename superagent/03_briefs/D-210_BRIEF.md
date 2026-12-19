# D-210 · Belirsiz pilot oluşturmasında ikinci görevi durdur

## KARAR ID
D-210 · FULL_SECURE · d-210-pilot-uncertain · 2026-12-15
Taban stable = master = 1f818426c0e1907c988c8595229ada0d32ea8f77 (git ls-remote, yerel HEAD ile aynı).
Faz A güncelleme sırası gerektiğinde git fetch origin, master üzerinde git pull --ff-only,
ardından git merge-base --is-ancestor origin/master HEAD. Son kontrol çıkış 0. Devin VM başlangıç ağacı temizdi.
Ön inceleyenin ayrı master kopyasında önceden iki ek runtime satırı vardı. Bu gözlem inceleme raporuna aittir.

## ROL
Devin ARCHITECT ve inceleme sonrası BUILDER. Önce başka bir göz tehditleri ve R1–R10'u inceler.
Operatör Rubi sağlayıcı sonucunu doğrular. CI ölçer. Adayı insan veya Claude inceler. Kapanış ve merge Rubi'de.

## HEDEF
D-209 kartları ve .claim biçimi korunur. Aynı yalıtılmış pilot günlüğünde yeni bir görev ayırmadan önce
çözülmemiş oluşturma olup olmadığını denetle. Aynı görev güncel kartını döndürür. Başka kimlik 409 pilot_busy alır.
Oturumun sonlandığını veya oluşmadığını sağlayıcıdan doğrulayan operatörün kalıcı kaydı kilidi kaldırır.
Kapanış tek başına iş başlatmaz. Kesin sonuçlar bugünkü akışını sürdürür.

## KANIT
- D-209 CLOSED_WITH_GAPS, superagent/00_charter/DECISION_LOG.md satır 285. Önceki inceleme ORTA-1, kurtarma eksikliği.
- tools/office_pilot.py:161 yalnız aktif durumları tarar. tools/office_pilot.py:190 belirsiz sonucu ON_HOLD yazar.
- tools/test_office_pilot.py:209 farklı kimliği zaman aşımından önce dener. 14 testten ağsız seçilen 11'i çıkış 0.
- Taban ölçümü, soket açılması engelli iki Python süreci, tek geçici pilot klasörü ve TimeoutError veren Mock.
  D205-A 1 çağrı, ON_HOLD/submission_uncertain. Yeni süreçte A +0 aynı kart. B +1 aynı durum, ikinci claim.
  B rezervasyonu oluşmamalı kontrolü çıkış 1. Ağ çağrısı 0. Önceki günlük baytları önek olarak korundu.
- Başlangıç satırları pilot 191, Control 545, pilot testi 282, konsol 408, harness 284, şablon 113.
- Scope Ladder 3. Mevcut durum taraması yetersiz. Python stdlib, D-208 eşleştirmesi ve mevcut konsol yeterli.

## Kapanış belirtimi

### K1 · D-209 ile uyumluluk (B2)
D-210 düzeltme, izin listesi, doğrulayıcı ve PR kararıdır. Çalışma zamanında DECISION, pilot isteği,
tüm eski ve yeni olaylar ile kapanışın decision_id değeri D-209 kalır. Görev kimliği mevcut TASK desenindedir.
Aynı kök altındaki .d209-* dizininde pilot.jsonl ve görev başına D205-*.claim kullanılır.
Taşıma, yeniden numaralandırma ve eski kartlara alan ekleme yoktur. Bu seçim eski kilitleri taramada tutar
ve Bridge'in D-209 gizlilik filtresini korur. Stream, Pairing, Bridge, Evidence ve .gitignore donmuş kalır.
İzin listesi aynı 14 yolu kapsar. Kilit için yeni dosya gerekmez. K6'daki teyit yalnız çalışma zamanı verisidir.

### K2 · Süreçler arası tek rezervasyon (B1)
1. Tek makinede aynı yerel günlük için Control ve pilot işlemleri önce süreç içi RLock'u,
   sonra pilot.jsonl üzerinde işletim sisteminin münhasır kilidini alır. İç çağrılar aynı açık tanıtıcıyı paylaşır.
   POSIX'te fcntl.flock(LOCK_EX), Windows'ta LockFileEx ile dosya sonunun ötesinde 2^62 konumunda bir bayt
   kilitlenir. Bu aralık Stream okuma ve ekleme alanının dışındadır. Kilit dosyayı uzatmaz.
2. İlk onay ve salt okuma dosya oluşturmaz. Günlük, claim ve teyit yoksa ilk onay boş geçmişi (seq 0) kaydeder.
   Yalnız onaylanmış başlatmada temiz başlangıç için eksik günlüğü kesmeden ve dışlayıcı oluştur.
   Eşzamanlı oluşturulduysa aynı dosyayı aç. Onay anındaki gözlem tek başına başlatma hakkı vermez.
   Açık dosyanın yol, kimlik ve tek bağlantı kontrollerini kilit altında yinele. Kilit desteği, kimlik veya
   okuma belirsizse 503 pilot_unavailable. Zaman aşımıyla sahiplik devri, kilit dosyası silme veya kilitsiz yol yok.
3. Kilit altında her defasında K3'ü baştan çalıştır. Geçerli mevcut görev için son kartı döndür.
   Yeni kimlikte 4. adımdaki onay anını da kontrol et. K4'te tek engel bile varsa 409 pilot_busy.
   Bütün kontroller geçerse yalnız kazanan claim'i open("x") ile
   oluşturur, SHA'yı yazıp flush ve fsync yapar. SCHEDULED olayını ekler, kalıcılaştırır ve yeniden doğrular.
   Yalnız bu adımları eksiksiz tamamlayan çağrı kilidi bıraktıktan sonra tek oluşturma isteği gönderebilir.
4. İkinci süreç taramayı ilk rezervasyon kalıcılaştıktan sonra yapar. Sağlayıcı beklenirken SCHEDULED engeller.
   Hızlı kesin sonuç yarışında da iki onay aynı boş dönemi kullanamaz. İlk onay isteğinde Control, yeni görev için
   günlük kimliğini, son pilot seq değerini ve pilotun boş olup olmadığını tek kullanımlık onayla bellekte tutar.
   Onay tüketilince bu bilgiyi rezervasyon kontrolüne iletir. Mevcut geçerli kart her zaman önce döner.
   Yeni kimlikte ilk anda bir engel varsa veya son pilot seq değiştiyse 409 pilot_busy verilir. Artık boşsa
   yeni bir onayla ilerlenebilir. Böylece sonuçtan sonra alınan yeni onay kesin akışı sürdürür.
5. Sonuç, collect ve kapanış yazıları da aynı kilit ve beklenen son olay kontrolünü kullanır. Geç kalan yanıt
   daha yeni kartı ezemez. Aynı günlükte Control üzerinden diğer emit yazıları da bu kilitle sıralanır.
6. Tanıtıcı finally içinde kapanır, süreç ölürse işletim sistemi kilidi bırakır. Diskteki iş engeli K3–K4 ile
   yeniden kurulur. Çökme sonrası otomatik gönderim veya yaşa göre açma yoktur. Eski sürüm bir yazarla eşzamanlı
   işletim ve dışarıdan elle günlük yazma desteklenmez. İki süreçli ölçüm R9'dadır.

### K3 · Geçmiş ve rezervasyon değişmezleri (B7)
- Geçerli yalıtılmış yolu kullan. Ham UTF-8 satırlarında son LF, tekil JSON anahtarları, zorunlu alanlar,
  pozitif tamsayı seq (bool hariç, tüm günlükte 1'den başlayıp birer artar), UTC ts ve Stream doğrulaması zorunlu.
  Eksik seq'i satır numarasıyla tamamlama. Pilot detail özeti mevcut stream.sha16(detail) ile aynı olmalı.
- D205- görevleri için karar D-209, status OK, action TRANSITION: + kart state, iç ve dış task_id aynı olmalı.
  Başka kararla aynı görev veya geçersiz pilot kimliği çelişkidir. İlgisiz geçerli olaylar sırayı korur.
- Dizinin doğrudan altındaki tüm *.claim dosyalarını tara. Görev kümesi ile birebir eşleşme, normal tek bağlantılı
  dosya, geçerli ad ve tam olarak karttaki 40 küçük hex source_sha ile tek LF veya CRLF zorunlu.
  Bağlantı, yetim dosya, kayıp claim, boş veya kayıp günlükle kalmış rezervasyon ya da teyit hatadır.
- Görev başına başlangıç tam bir SYSTEM SCHEDULED/pending, session_id null, files boş. Ardından ya doğrudan
  SYSTEM gönderim sonucu ya da tek BUILDER IN_PROGRESS/pending gelir. İkincisinde geçerli SESSION zorunludur.
  IN_PROGRESS ardından bir SYSTEM izleme hatası, SYSTEM submission_uncertain veya VERIFIER teslim sonucu gelebilir.
  SCHEDULED ve IN_PROGRESS tek başına geçerli bekleme noktalarıdır. Gönderim sırasında öğrenilmiş geçerli
  oturum kimliği submission_uncertain kartında bulunabilir. Diğer doğrudan gönderim sonuçlarında session_id null.
  Bilinen kimlik sonradan kaybolamaz veya değişemez. Aynı sağlayıcı oturumu iki göreve bağlanamaz.
- report, server, task_id ve source_sha sabittir. Kartın alanları D-209 tiplerini taşır. Doğrulanmış teslim 14 satır,
  bozuk teslim yalnız doğrulanmış alt küme, diğer kartlar boş files taşır. K4'teki durum, rol ve sonuçlar zorunlu.
  Yalnız açık belirsizlikten sonra bir K6 kapanışı gelebilir. İkinci başlangıç, ikinci sonuç, sonradan gelen
  DONE veya kapanışı örten olay geçersizdir. Farklı eski görevlerin geçerli belirsizlikleri ayrı ayrı korunur.
- Herhangi bir bozuklukta okuma, başlatma ve kapanış 503 pilot_unavailable verir. Oluşturma ve yeni yazı sıfırdır.
  Aynı ad için boşaltılmış günlükte önceki FileExistsError self-test sözleşmesi iç katmanda korunur,
  Control bu yetim kaydı 503'e çevirir. Yeni dizin, düzeltici satır, silme ve otomatik onarım kullanılmaz.

### K4 · Yeni görev kararı (B3, B5)
Tablo yalnız K3'ten geçen zincirin son kartına uygulanır. ON_HOLD satırlarında rol aksi belirtilmedikçe SYSTEM'dir.

| Durum ve aşama | verification | Başka kimlik | Operatör kapatabilir mi? |
|---|---|---|---|
| SCHEDULED veya IN_PROGRESS | pending | 409 pilot_busy | Hayır |
| ON_HOLD, gönderim | submission_uncertain, missing_session | 409 pilot_busy | Evet |
| ON_HOLD, gönderim | access_denied | 409 pilot_busy | Evet |
| ON_HOLD, izleme | result_timeout, result_unavailable, session_mismatch, builder_stopped | 409 pilot_busy | Evet |
| ON_HOLD, istek öncesi | api_unavailable, quota_unconfirmed | Serbest | Hayır |
| ON_HOLD, VERIFIER | source_blob_mismatch, task_or_sha_mismatch, file_count, invalid_row, unknown_or_duplicate_path, source_line_mismatch, document_line_mismatch | Serbest | Hayır |
| WAITING_DECISION, VERIFIER | verified | Serbest | Hayır |
| ON_HOLD, COMMITTER | closed_terminated, closed_not_created | K6 tutarlıysa serbest | Hayır |
| Diğer durum, rol veya sonuç | Tanımsız veya çelişkili | 503 pilot_unavailable | Hayır |

D-209'daki genel PermissionError (access_denied) isteğin hangi aşamada kesildiğini kanıtlamaz.
builder_stopped tanınmayan sağlayıcı yanıtlarını da kapsar. Bunlar için kapanış gerekir. Kesin erişim ve kota
önkoşulu hataları gönderimden önce kalır. Teslim hataları eşleşen oturumun bitmiş çıktısının denetimidir.
Konsol otomatik kimliği pending ve tablodaki yedi açık belirsizlikte tutar. Yalnız serbest satırlarda bırakır.
503'te son seçimi korur ve kapanış sunmaz. Serbestlik tüm görevlerin denetimine bağlıdır.

### K5 · Sağlayıcı kanıtı ve doğruluk tablosu (B5)
Rubi, sağlayıcının doğru kuruluşundaki özgün kaydı veya sağlayıcının yazılı teyidini inceleyip
D205 görevini, kaynak SHA'yı, gönderim zaman aralığını ve varsa oturum kimliğini tek denemeye eşler.
Kanıtın erişilebilir özgün referansını ve hangi olayı doğruladığını kontrol eder. Çakışan birden fazla aday,
çalışan veya bekleyen oturum, eksik kapsam, listede bulunamama ve zaman aşımı yeterli kanıt oluşturmaz.
- terminated için tekil eşleşen oturumun kesin sonlandığına dair sağlayıcı kaydı ve geçerli devin- kimliği gerekir.
  Kartta kimlik yoksa kanıt aynı denemeye ait kimliği açıkça göstermelidir. Bu kimlik yalnız closure içinde saklanır.
- not_created için sağlayıcı o denemenin oturum oluşturmadığını açıkça doğrulamalıdır. Oturum kimliği null olmalıdır.
- Her iki durumda evidence_ref sır içermeyen kalıcı vaka veya belge kimliğidir. Ham içerik veya bağlantı kaydedilmez.
  Sunucu biçimi, onayı ve yerel bağı denetler. Dış kaydın içeriğini operatör doğrular. Uygun kanıt elde edilemiyorsa bekle.

| Sonuç | Kartta oturum | Eşleşen kanıt ve referans mevcut | Referans yok veya doğrulanamadı |
|---|---|---|---|
| terminated | Biliniyor | Yalnız aynı kimlikle closed_terminated | Ret |
| terminated | Bilinmiyor | Yalnız kanıttan tekil kimlikle closed_terminated | Ret |
| not_created | Biliniyor | Çelişki, ret | Ret |
| not_created | Bilinmiyor | Yalnız açık oluşmama teyidi ve null kimlikle closed_not_created | Ret |

### K6 · Kapanış olayı ve ayrı teyit (B3, B4)
- journal_id, kanonik mutlak günlük yolunun normcase sonrası UTF-8 SHA256 özetidir. event_sha256, hedef
  belirsizlik satırının LF hariç ham baytlarının SHA256 özetidir. Bunları ve event_seq değerini sunucu hesaplar.
  Eşleşmiş /pilot yanıtında kartın yanında bu üç alan yer alır. Eski kartın JSON içeriği korunur.
- closure v1 tam alanları: v=1, journal_id, decision_id=D-209, task_id, source_sha, event_seq, event_sha256,
  outcome, provider_session_id, evidence_ref, provider_verified=true, operator=Rubi, confirmed_at (UTC onay zamanı).
  Operatör etiketi tek kullanıcılı D-208 eşleşmesinden türetilir. İstemci rol, operatör veya tarih seçemez.
- Teyit yolu token_dir() altında pilot-closures/{journal_id}/{task_id}-{event_seq}.json.
  token_dir() sırası AGENT_OS_TOKEN_DIR, yoksa LOCALAPPDATA altında agent_os, o da yoksa kullanıcı evinde agent_os.
  Yol repo dışında, aynı OS kullanıcısına özel ve sabit olmalıdır. Testlerde ayrı geçici kullanıcı dizini kullanılır.
  Reparse, sembolik veya çoklu bağlantı, yanlış sahip ya da izin denetimi başarısızsa 503. .gitignore girdisi gerekmez.
- Dosyanın tek içeriği closure nesnesinin sıralı anahtarlarla boşluksuz ASCII JSON temsilidir.
  Güven sınırı mevcut kullanıcı ve işletim sistemi izinleridir. Windows'ta _win_acl_write ve _win_acl_verify
  örüntüsüyle yalnız sahip FullControl, POSIX'te dizin 0700 ve dosya 0600. SHA256 olay bağını denetler.
  Yeniden başlayan Control'ün değişen eşleştirme anahtarı kalıcı teyit için kullanılmaz.
- K2 altında K3 ve K7'yi tekrar doğrula. Var olan teyidi asla ezme. CreateNew veya O_EXCL ile yaz, diske aktar,
  aynı kilitte izin ve tam içeriği tekrar oku. Eşleşmezse günlüğe hiçbir şey ekleme. Ardından tek D-209,
  COMMITTER, TRANSITION:ON_HOLD, OK olayı ekle. detail önceki tam kartın kopyasıdır. Yalnız verification
  K5 sonucuna dönüşür ve closure eklenir. Kalıcılaştırıp iki tarafı tekrar doğruladıktan sonra 200 dön.
- Her okumada aynı journal_id altındaki teyitler ile kapanışlar birebir eşleşmelidir. Beklenen ad, içerik,
  olay özeti ve önceki görev bağı yeniden doğrulanır. Tek taraflı veya yarım yazı 503 ile tüm başlangıçları durdurur.
  Her iki taraf da sağlamsa card_for son geçiş kartını döndürür. Kapanış görev başarısı sayılmaz.

### K7 · Yetkili niyet ve hata sözleşmesi (B6)
- Yalnız yalıtılmış Control'de POST /intent, kind=pilot. Mevcut başlatma gövdesi kind, decision_id ve task_id.
  Kapanışta bunlara tam olarak mode=close, journal_id, source_sha, event_seq, event_sha256, outcome,
  provider_session_id, evidence_ref ve provider_verified=true eklenir. İki şema karıştırılamaz.
  Kimlikler K1 ve K6 ile aynı, özetler küçük hex, seq pozitif tamsayı, outcome K5'teki iki değerden biridir.
  evidence_ref tam [A-Za-z0-9][A-Za-z0-9._-]{0,95}, oturum null veya mevcut SESSION desenindedir.
- İlk istek için aktif D-208 oturumu, geçerli Host ve Origin, seçili son olay ve açık operatör beyanı gerekir.
  Pairing.authorize tüm gövdeyi bağlar. 200 needs_confirm ile tek kullanımlık onay istenir. Konsol görev, SHA, olay,
  sonuç, oturum ve referansı gösterir. Seçim değişirse iptal eder. Aynı oturum 60 saniye içinde aynı gövdeye
  yalnız confirm=true ile approval ekler. Tek kullanımlık onay tüketilir. Yazmadan önce kilit altında yeniden eşleştir.
- Geçersiz oturum 401 unauthorized, yalnız token veya yalıtım yoksa 403 isolated_session_required, hatalı köken
  403 origin_denied, bozuk şema 400 bad_pilot, değişen veya eski onay 409 approval_expired, güncel olay veya
  kanıt çelişkisi 409 closure_conflict. K2'deki ilk onay bilgisi eksikse veya journal_id değişmişse 409 approval_expired.
  K3/K6 bozukluğu 503 pilot_unavailable. Genel emit bu görevlerde 400 reserved_pilot_task verir.
  Yetki ve doğrulama retlerinde karta, teyide veya claim'e yazılmaz. Kapanış yolu submit veya sağlayıcı çağırmaz.

### K8 · Bridge ve konsol sınırı (B8)
test_public_bridge_hides_card önce geçerli görevi tamamlar ve eşleşmiş kartı okur. İki ayrı geçerli kapanışı
da üretir. Ardından mevcut yalnız session_id ve verification içeren D205-OLD satırını Bridge okumasından önce
ekler. Son kart eşitliği kontrolü bu eklemeden önce yapılır. Eksik satırdan sonra K3 reddi ayrıca sınanır.
Normal T1, bekleyen görev, eski özel alanlar, ham günlük eşitliği ve beş rota kontrolü korunur.
Her iki kapanışın da bulunduğu /events ve /snapshot içinde D-209 olayları yalnız seq, ts, decision_id, task_id,
role, action, status taşır. /board, /waiting ve /health dahil tüm yanıtlarda özel değerler aranır.
Konsol harness'ı yerel Linux'ta Node.js 24, sahte DOM, Three ve fetch ile repo kökünde planlanır.
Komut `node --import ./scripts/_three_register.mjs scripts/office3d_harness.mjs`. Çıkış ve Node sürümü rapora girer.

## DONDURULMUS
İzin dışı tüm yollar, ana günlük, canlı Ofis, D-209 belgeleri, eşleştirme, Stream, Bridge ve CI kuralları.
R7 kökten tarama (pilot_busy, submission_uncertain, pilot.submit) 6 eşleşen dosya verdi.
tools/office_pilot.py, tools/office_control.py, tools/test_office_pilot.py, office3d/office3d_console.js,
scripts/office3d_harness.mjs ve superagent/03_briefs/D-209_INDEPENDENT_REVIEW.md.
Pilot runbook'u bulunmadığı için D-210 işletim belgesi açılır. Geçmiş incelemeye ek yapılmaz.

## TRAP LISTESI
T1–T6 izin, 5/3/0, mutlak yol, ölçüm, limit payı ve bağımsız CI. T7–T10 yalnız sunucu yazar, UI niyet
gönderir, regresyon ve iç kanıt korunur. T11–T16 PS ayrımı, lisans, yeni bağımlılık, tarayıcı depolaması,
keyfî komut ve sır sızıntısı kontrolleri. PITFALLS ve INC-01..10 incelendi.
Ön inceleme eksikse uygulama bekler. Açık bulgu, kapsam veya limit aşımı, sır gereksinimi ve üçüncü CI hatasında dur.

## LIMIT + HEDEF
Aşağıda satır sınırı / hedef. Son üç yol yalnız Faz C. Doğrulayıcı JSON listesini okur.
Ön inceleme revizyonunda yalnız brief sınırı 105'ten 290'a çıktı. K1–K8 ve ayrıntılı R1–R10 için
gereken bu değişikliği operatör Faz C karar satırında beyan eder. Ürün ve test limitleri ilk taslaktaki gibidir.

## ARTEFAKT LISTESI (tek tek sayili)
- superagent/03_briefs/D-210_BRIEF.md · Tehditler, sınırlar ve kabul testleri · 290 / 270
- superagent/03_briefs/D-210_allowlist.json · Kapsam ve ölçüm listesi · 80 / 70
- scripts/office_verifier_d210.ps1 · D-139 şablonu, yalnız karar kimliği ikamesi · 125 / 115
- tools/office_pilot.py · Kalıcı belirsizlik kontrolü, geçmiş ve rezervasyon tutarlılığı, kapanış kaydı · 410 / 370
- tools/office_control.py · İzole pilotta eşleşmiş operatörün göreve bağlı tek kullanımlık kapanış onayı · 610 / 580
- tools/test_office_pilot.py · Ağsız sahte sağlayıcı, yeniden başlatma, yetki, kayıt ve kesin akış regresyonları · 545 / 500
- office3d/office3d_console.js · Yalnız seçilen belirsiz kart için açık sağlayıcı sonucu ve operatör onayı · 480 / 450
- scripts/office3d_harness.mjs · Seçim ve kapanış onayının görevle eşleşmesi · 365 / 330
- superagent/10_operations_runbooks/D-210_PILOT.md · D-209 kurtarma adımları ve senaryo ölçümleri · 100 / 85
- superagent/03_briefs/D-210_REPORT.md · Ön inceleme, fark, ölçümler, özetler, açıklar ve B3/B4 limit payı · 100 / 85
- superagent/04_docs_memory_context/qa_reports/D-210.json · Builder öz değerlendirmesi · 30 / 23
- superagent/00_charter/DECISION_LOG.md · Yalnız operatörün sona eklediği D-210 kapanışı · 310 / 295
- superagent/03_briefs/D-210_INDEPENDENT_REVIEW.md · Yalnız bağımsız inceleyenin aday raporu · Builder 0
- superagent/04_docs_memory_context/qa_reports/D-210-review.json · Yalnız operatörün aday inceleme kaydı · Builder 0

## SELF-TEST LISTESI
Her alt vakada ayrı başlangıç, çağrı farkı ve toplamı, HTTP sonucu, kart durumu ve verification, claim ve günlük
önekleri raporlanır. +0 ve +1 sahte oluşturma farkıdır. R1–R9 soketsizdir. HTTP kodları Control işlevinden
ve başlık kontrollerinde bellek içi istek ve yanıtla çalışan Handler'dan okunur.
R10'da mevcut HTTP testleri yalnız geçici izole loopback sunucularında çalışır. Tüm sağlayıcılar sahtedir.

- **R1 · Belirsiz oluşturma.** Ayrı temiz dizinlerde A için TimeoutError ve session_id içermeyen {} yanıtını dene.
  Her birinde toplam 1, tek claim, ON_HOLD ve sırasıyla submission_uncertain veya missing_session bekle.
- **R2 · Tekrar.** K4'teki her engelleyici satırda A +0, 200 ve birebir aynı kart. B +0, 409 pilot_busy,
  kart ve claim yok. Beş eski ve iki ek belirsiz sonuçta konsolun aynı otomatik kimliği tuttuğunu doğrula.
- **R3 · Yeniden başlatma.** Eski biçimli D-209 olaylarını ve claim'i aynı dizinde bırak, ilk süreci sonlandır.
  Yeni süreç ve yeni eşleşmeyle R2'yi tekrarla. SCHEDULED ve IN_PROGRESS ayrı vakalar, kapanış denemesi de +0.
- **R4 · Yetki.** Eksik oturum, yalnız token, kötü köken, genel emit, fazla alan, eksik beyan, ilk adımda yazma,
  başka oturum, 60 saniye sınırı, görev veya kanıt değişimi ve onay tekrarı için K7 kodlarını doğrula.
  İlk onay isteği 200 needs_confirm, +0. Gövde alanlarını tek tek değiştir. Her ret +0, yeni olay veya teyit yok.
  Konsolda seçim değişimi ikinci isteği iptal eder. K2 anlık bilgisi kaybolursa yeni görev için yeniden onay gerekir.
- **R5 · Kanıt.** K5'in sekiz hücresini ayrı kur. Retlerde +0, A açık, B 409 ve kartsız. Başka görev/SHA/olay,
  farklı oturum, yinelenen aday, boş referans, geçersiz tip, yalnız zaman aşımı ve doğrulanmamış beyanı reddet.
  İnsan kontrolü gereken örnekte onay verilmez. Kabul edilen üç birleşimin kapanışı R7'de ölçülür.
- **R6 · Bozuk kayıt.** Yarım JSON, atlanan veya çift seq, bozuk özet, geçersiz sıra, oturum değişimi, eksik veya
  yetim claim, yanlış SHA, sahte son olay, kayıp veya tek taraflı teyit, yanlış izin ve yazma kesintisini ayrı dene.
  Hatalı durumdan sonraki A/B ve kapanış +0, 503, yeni kayıt yok. Kesinti öncesi önek ve rezervasyon korunur.
- **R7 · Onaylı kapanış.** Bilinen ve kanıttan eşlenen oturumla terminated, oturumsuz not_created için ayrı onay.
  Kapanış +0, 200, bir eş teyit ve tek ON_HOLD/closed_terminated veya ON_HOLD/closed_not_created.
  Tekrar A +0 aynı kart, ikinci onay yeni olay yazamaz. Her iki sonuçta konsol otomatik kimliği bırakır.
- **R8 · Kalıcılık.** Her kabulden sonra farklı süreç ve yeni eşleşmeyle aynı korumalı dizinden oku.
  A +0 kapalı kart, B +1 ve WAITING_DECISION/verified. A claim ve eski önek bayt bayt aynı.
  Teyit içeriği değiştirilmiş ayrı kopyada B +0, 503, kart yok.
- **R9 · Süreç yarışı.** multiprocessing spawn ile iki ayrı PID, aynı geçici günlük ve teyit kökü, farklı A/B.
  Her ikisinde soketi engelle. Her süreç kendi eşleşmesiyle aynı boş günlük için ilk onayı alsın. Bariyerle
  iki işçiyi aynı anda Control onay adımına bırak. Sahte sağlayıcı her girişte ortak kilitli sayacı artırır
  ve diğer işçinin sonucunu bekler. Ana süreç kaybedenin 409 pilot_busy yanıtını gördüğünde
  kazananı serbest bırakır. Kazanan TimeoutError ile ON_HOLD/submission_uncertain olur. Sonlu bekleme, çocuk
  çıkışları 0, iki ayrı PID, toplam 1 çağrı, tek claim ve tek görev zinciri, kaybedende kart yok. Kilitlenme hatadır.
  İkinci turda ilk yanıtı verified olarak tamamla, diğer hazır onayı sonra tüket. Toplam 1, ikinci görev 409.
  Üçüncü turda kazananı SCHEDULED sonrasında durdur, yeni süreç +0 ve 409. İki eski açık görevden biri kapanınca üçüncü +0.
- **R10 · Regresyon.** A/B birer çağrı ve WAITING_DECISION/verified. İstek öncesi iki kesin rette +0 ON_HOLD,
  sonraki görev +1. Her VERIFIER teslim hatasında da sonraki görev serbest. D-209'un 14 testinin kontrollerini koru.
  K8'de beş yanıtı tara. Pilot olaylarında detail, evidence_sha256 ve closure alanlarının tamamı gizli kalır.
  Yanıtların hiçbirinde özel referanslar, operatör, oturum ve olay özetleri, SHA veya closed_* değerleri görünmez.
  İki kapanış ve eksik eski kartın ortak alanları görünür. Normal T1 olayı tüm alanlarıyla aynıdır.
  Eksik kart sonrasında yeni görev +0, 503. Konsol harness'ı D-209 kimliği, onay gövdesi ve kart seçimini sınar.

## CAPABILITY GAPS
[CAPABILITY_GAP: independent_pre_review] B1–B8 için yeniden ön inceleme sonucu bekleniyor. Uygulama beklemede.
[CAPABILITY_GAP: provider_verification] Sağlayıcının kesin kanıt sunma yeteneği doğrulanmadı. Canlı pilot ON_HOLD.
[CAPABILITY_GAP: harness_ci] verify iş akışı konsol harness'ını çağırmıyor. Ubuntu'da JS sözdizimi kontrolü var.
Bu VM'de node PATH üzerinde bulunamadı. Bu turda harness veya ürün testi çalıştırılmadı.

## REDDEDILENLER
Gerçek Devin çağrısı, günlük veya claim sıfırlama, yeni klasörle kurtarma, otomatik yeniden gönderme, merge.

## CIKTI
Ayrı PR, aday SHA, fark, yol/satır/SHA256 raporu, TRAP, öz değerlendirme, runbook ve CI bağlantısı.
Korunan yol nedeniyle needs-independent-review etiketi ve aday için bağımsız inceleme gerekir.
