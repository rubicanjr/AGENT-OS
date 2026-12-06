# D-195 — Ofiste kayıtlı bir görevi doğru işçiye iletme

## KARAR ID / HEDEF
D-195 · FULL_SECURE · yalnız Faz A · taban `3d8b332154f945a06f84d9b72ac9a4330dabc5c3`. Bir görev ne zaman sırada, ne zaman doğru işçinin elinde, ne zaman kabul edildi? Bunlar üç ayrı olaydır. İlk pilotta tek görev ve tek işçi kullanılır. Belge izin vermez, hiçbir iş başlatmaz; Claude veya Devin hesabı açılması önkoşul değildir.

## KANIT — eldeki parçaların gerçek sınırı
Taban kontrolü yalnız ayrı tasarım çalışma ağacında yapıldı: `git fetch origin master`, `git pull --ff-only origin master`, `git merge-base --is-ancestor origin/master HEAD`. Üçü de başarılı; HEAD ve origin/master yukarıdaki sürümdür.

| Parça | Ne yapar? | Ne yapmaz? |
|---|---|---|
| `superagent/05_skills/yordam/SKILL.md` (14–34) | İnceleyeni uygun yordam, ölçüm veya faz kılavuzuna yönlendirir. | Talimatı alan bir süreç başlatmaz. |
| `tools/office_chat.py` (9–21, 56–82) | Desteklenen komutları ayırır; tanınmayanı soruyla karşılar. | “Bunu AI Engineer ekibine ilet” isteğini kodlama görevi olarak atamaz. |
| `tools/fleet.py` (97–147) | Atamayı kaydeder; mesajı ortak gelen kutusuna koyar, sıra numarasıyla alındı işaretler. | Alıcıya teslimi ispatlamaz. RAM gözlemi: aynı görev/atama için farklı iki tekil alıcıya iki `question`; iki teslim numarası, kuyrukta alıcı alanı yok, süreç ve ağ çağrısı yok. |
| `tools/office_dispatch.py` (2–4, 50–88) | Hazırlanmış değişikliğin doğrulama ve kapanış adımlarını çağırır. | Builder başlatmaz; kodlama isteği bu komuta çevrilmemeli. |
| `tools/agent_runner.py` (49–58, 102–149) | Paketle sohbet eder. Canlı çağrı ve temsili yanıt ayrıdır. | Metin veya `ok=True` gerçek dosya değişikliği değildir. |
| `tools/teslim_plan.py` (2–17) | Değişen yolları izin listesiyle eşleyip teslim planı çıkarır. | İşçiye mesaj yollamaz ve kabul testi yerine geçmez. |

## ROL / ÖNERİLEN AKIŞ
1. **Önizleme:** Sohbet yalnız sunucuda tanımlı görevin referansını seçer. İstek gövdesi yol, komut, bütçe, işçi adresi veya prompt belirleyemez. Güvenilir katalog kaynağı ile operatörce verilmiş o görev yetkisi ayrı aranır. Dosya adı veya şema geçerliliği yetki değildir.
2. **Yönlendirme:** Koordinatör görev, deneme, taban, katalog sürümü, izinli işçi kimliği ve yetki sürümünü birlikte kaydeder. Yetkili alıcı çalışma kimliğiyle eşleşen onay gelince ancak **ulaştı** gösterir. Herkesçe okunabilen ortak FIFO veya koordinatörün kendi `ack` çağrısı bu onay değildir.
3. **Başlatma:** Dayanıklı tekil işlem anahtarı için önkoşulları, sahipliği, vetoyu ve bütçeyi atomik rezerve et. Alıcıdaki kabul/başlatma noktasında yetkiyi yeniden doğrula. Veto kabulden önceyse hiç başlatma; önce kabul edilmişse geçmişi silme, durdurma isteği ayrı izlenir. Sıra güvenilir biçimde kurulamıyorsa başlatma kapalıdır.
4. **Kesinti:** Gönderilmeden önce kalıcı gönderim niyeti yazılır. Eşzamanlı istek, süreç çökmesi veya kayıp yanıt sonrası aynı denemeye körlemesine tekrar gönderilmez. Yalnız aynı anahtara ve aktöre bağlı güvenilir durum sorgulanır. Boş liste, zaman aşımı, etiket eşleşmesi veya tek başına URL **başlamadı** kanıtı değildir. Sahiplik kanıtlanamıyorsa **belirsiz**, ikinci başlangıç sıfır.
5. **Gerçek yürütme:** Doğrulanmış işçi, yalnız izinli çalışma alanına yazabilir. Ağ, gizli değer, bağımlılık kurma, gerçek journal ve merge varsayılan olarak yasaktır. Bu sınır **işçinin dışında** uygulanır. Bir worktree yolu veya prompt ile izolasyon iddia edilmez. Teslime aktarım ayrı, dar yetkili bir adımdır.
6. **Kabul:** `worker_done` bir bildirimdir. İşçiden bağımsız doğrulayıcı görev/deneme + çıktı baytları + revizyon + sabit test sonucunu bağlamadan bağlı iş açılmaz. PR ve CI, işçi mesajından değil güvenilir Git sağlayıcısından doğrulanır: doğru depo, doğru taban ve head, beklenen izinli fark, son `verify` denemesindeki üç kontrol, geçerli bağımsız inceleme ve veto. En ileri durum **kullanıcının merge kararı bekleniyor**.

## Yerel yol ve isteğe bağlı dış yürütücü
Tercih yerel, kimliği ve izolasyonu doğrulanmış bir yürütücüdür. Bu tabanda böyle bir kodlama işçisinin ofisten çağrıldığı gösterilmedi. Mevcut kullanıcı yetkisi bir dış sağlayıcıya otomatik aktarılmaz. Yerel işçi yoksa “işçi bağlı değil” denir; dış modele veya mock'a geçilmez.

**Kabulün değişmezleri:** Yetki çözümlenmiş görev kartının tam özetine (iş, repo, taban, yollar, testler, bütçe, katalog ve politika sürümü) bağlıdır; kart değişirse eski onay kullanılamaz. Önceki başlangıç belirsizken yeni deneme, işçi veya revizyon aynı işi yeniden açamaz. Düzeltme için önceki deneme kesin kapanmış, bulgu çıktıya bağlı ve yeni kapsam yetkili olmalıdır. Çalışma kaydı kuruluş + yürütücü + görev/deneme + oturum + çıktı revizyonuna bağlanır. Durum ve iptal yalnız o kaydın hedefi için geçerlidir.

[Sağlayıcıdan bağımsızlık sözleşmesi](../02_ai_gateway/model_agnostic_portability_contract.md) gereği dış API yalnız değiştirilebilir adaptör olabilir. Örneğin [Devin oturum oluşturma](https://docs.devin.ai/api-reference/v3/sessions/post-organizations-sessions) ve [durum sorgulama](https://docs.devin.ai/api-reference/v3/sessions/get-organizations-session) uçları vardır. Bu, verinin aktarılabileceğini, başlatmanın atomik olduğunu veya ilgili profilin gerekli izolasyonu uyguladığını göstermez. Harici yol için ayrı veri kapsamı, sağlayıcı/kuruluş, maliyet tavanı, izinler ve geri alma onayı gerekir. Bunların hiçbirini bu karar vermez.

**Dış yol varsayılan kapalıdır.** Taşıyıcı yalnız önceden onaylı HTTPS hedef ve rotalarına, yetkilendirilmiş kimlikle erişebilir; kullanıcıdan veya yanıttan gelen URL, redirect ve yetkilendirilmemiş proxy kullanılmaz. Anahtar gövdeye, işçi ortamına, hata çıktısına, günlüğe veya UI'a taşınmaz. Gerçek anahtar kullanmadan sabit deneme işaretinin bu yüzeylerde bulunmadığı doğrulanmalı. İşçi tarafında miras alınan repo, ağ, secret ve yazma yetkileri ayrıca denetlenir; boş parametre listeleri izolasyon kanıtı değildir. Kesintide uzaktaki kabulü kesin çözümleme veya veto ile sıralama garantisi sağlanmıyorsa canlı başlangıç kapsam dışı kalır.

## ÖNERİLEN ÜRÜN VE TEST DOSYALARI (etkin izin listesi değil)
- İlk ayrı karar: mevcut `tools/fleet.py` ve iki yeni dosya önerisi (`tools/office_delivery_receipt.py`, `tools/test_office_delivery_receipt.py`) — güvenilir alıcı ve teslim makbuzu olmadan durum ilerlemez.
- Sonraki ayrı karar: mevcut `tools/office_chat.py`, `tools/office_control.py` ve iki yeni dosya önerisi (`tools/office_worker_adapter.py`, `tools/test_office_worker_adapter.py`) — tek katalog görevi için önizleme, başlatma, durum ve doğrulanmış iptal. Mevcut doğrulama/kapanış komutu değişmez.
- Görev verisi ve çalışma kayıtları kullanıcı veya aday dalından okunmaz. Üretici, depolama, kimlik kaynağı, salt-okur testler ve güvenilir CI entegrasyonu belirlenince gerçek allowlist tam yollarla ayrıca incelenir. Yürütücü veya izolasyon kanıtı yoksa pilot başlamaz.

## SELF-TEST LİSTESİ — ileriye dönük kabul koşulları, henüz koşulmadı
| Girdi | Beklenen |
|---|---|
| İki ayrı alıcıya mesaj; yanlış alıcıdan alındı veya eski denemeye ait makbuz | Yanlış alıcı kendi işi gibi alamaz; doğru alıcının eşleşen kabulü olmadan **ulaştı** yok. |
| Bilinmeyen görev/önkoşul; serbest metinle yol veya yetki değişikliği; önizleme | Geçersiz istek reddedilir; geçerli önizleme yan etkisizdir. Her iki durumda 0 başlangıç. |
| Aynı kayıt için iki süreç; göndermeden sonra çökme; yanıt kaybından sonra boş durum sorgusu | En çok 1 gönderim/kabul; durum belirsizse otomatik tekrar yok. |
| Veto rezervasyondan sonra ama işçi kabulünden önce; ayrıca kabulden sonra iptal | İlkinde 0 başlangıç. İkincide sonuç doğrulanana kadar “iptal istendi”; “durduruldu” değil. |
| Dış aktarım izni yok, yanlış yürütücü kimliği, doğrulanamayan izolasyon veya bütçe | İşçiye veri ve üretim yetkisi verilmez. Temsili yanıt başarı olmaz. |
| Çıktısız başarı, başka denemenin yeşil testi, yanlış depo/PR, güncel olmayan CI veya kullanıcı vetosu | Teslim kabul edilmez; bağlı işe 0 başlangıç. |
| Sentetik sıcaklık dönüşümü: yalnız `src/temperatures.py` değişir; 32→0, 212→100, −40→−40 | Hatalı tabanda ilgili test kırmızı; gerçek işçinin çıktı revizyonunda üçü yeşil. Bağımsız kabul ve güncel PR ile en çok 1 teslim, otomatik merge yok. |

## DONDURULMUŞ / DURMA / ÇIKTI
Bu turdaki tek yeni dosya `superagent/03_briefs/D-195_BRIEF.md` (hedef ≤80, limit 100 satır). Ürün, CI, yetki kayıtları, journal, Windows ve dış servisler değişmez. D-193 teslim engeli, bağımsız ön inceleme, gerçek uygulama izinleri, alıcı kimliği veya güvenilir kabul kanıtı açıkken Faz B başlamaz. Bu belgede gerçek oturum oluşturma, kayıtlı inceleyiciyi değiştirme veya worker kurulumu yoktur.
