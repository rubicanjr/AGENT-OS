# D-252 BRIEF — kesintide yarım kalan pilot kartının güvenle toplanması ve kurtarılması

> **5. sürüm · bağımsız ön inceleme (yüksek 0, orta 5, düşük 4) işlendi.** Taban: `master` @ `70faf989b827b9dfb93e0d6161211626c236ca47` (PR #108 merge). İşlev adları esastır; kod henüz ürüne girmedi, iki yama olarak duruyor. **S** ile başlayan kayıtlar resmî belge bilgisidir, bizim hesapta ölçülmedi (`AGENT-OS_KAYNAK_DOSYASI.md`).
>
> **Taban farkı (ölçüldü):** `git diff --stat ab24b94 70faf98` boş. `git diff --stat d7a290b 70faf98 -- tools scripts office3d .github` yalnız `tools/test_pilot_inceleme.py` dosyasında bir test satırı gösterir. Bu yüzden aşağıdaki satır numaraları `70faf98` için de geçerlidir.

## KARAR ID
D-252 · Kontrol servisi kapanıp açılınca `pending` kalan pilot kartı ya toplanmaya devam eder ya da kapatılabilir hale gelir; servis açıkken yaşanan geçici ağ hatası veya 10 dakikayı aşan görev de kartı bitirmez. Hiçbir durumda yeniden gönderim yapılmaz.

**Plan kararları (ana oturum, 2026-12-24):** D-251 sözleşmesi değişmez; servis açıkken tekrarlı tarama var; hata sınıfları ayrı; çalışan göreve süre sınırı yok. `evaluate` donukluğu yalnız §4'teki tek kural için kalkar. Kota kısmı ayrı yamadır ve tek başına çıkarılabilir.

**Kapsam kararı:** Operatör 2026-12-24'te servis açıkken yaşanan ağ hatasını ve 10 dakika sınırını D-252'ye ekledi (Devin oturumunda "Evet" yanıtı).

## ROL
ARCHITECT: bu taslak (Devin). BUILDER: D-251 sonrası Devin. VERIFIER: GitHub Actions. COMMITTER: kullanıcı; merge ona aittir.

## HEDEF
Servis yeniden başladığında bekleyen her pilot kartını (D205, GEN ve D-251'in `GEN-R-<x>` kartları) güvenle sonuca taşımak. Oturumu bilinen `IN_PROGRESS` kart aynı oturumdan toplanır. Oturumu bilinmeyen `SCHEDULED` kart `ON_HOLD/submission_uncertain` olur ve mevcut D-209 töreniyle kapatılabilir. Yeni gönderilen kartların toplayıcısı da aynı dayanıklı döngüyü kullanır. Kurtarma sağlayıcıya oluşturma (POST) çağrısı yapmaz, günlük şeması değişmez. Kanıt: aşağıdaki testler CI'da yeşil ve operatör makinesinde canlı yeniden başlatma ve ağ kesintisi denemeleri.

## KANIT

| # | Bulgu | Kaynak (`70faf98`) |
|---|---|---|
| K-1 | Toplayıcı yalnız gönderim anında başlar. Servis açılışında bekleyen kart taranmaz. | `tools/office_pilot.py` `_gonder` :756-757, `submit` :793-795; `tools/office_control.py` `main` :735-748 |
| K-2 | Bekleyen kart yeni görevi engeller. | `office_pilot.py` `scan` :366, `_gonder` :736-737 |
| K-3 | Bekleyen kart kapatılamaz; kapanış yalnız `UNCERTAIN` ister ve `pending` bu kümede değildir. | `office_pilot.py` `UNCERTAIN` :101, `matches` :168-175 |
| K-4 | Gereken iki geçiş zaten tanımlı: `SCHEDULED→ON_HOLD/submission_uncertain` ve `IN_PROGRESS→` terminal. | `office_pilot.py` `transition` :282-297 |
| K-5 | Durum yazımı kilit altında önceki durumu denetler; geç kalan yazar reddedilir. | `office_pilot.py` `record` :427-436, `locked` :369-394 |
| K-6 | Güncelleme gelince `OFIS_AC` servisleri kapatıp yeniden başlatır. Yani kesinti olağan kullanımda da oluşur. | `scripts/ofis_ac.ps1` :17-27 |
| K-7 | Canlı toplayıcı 120 turdan sonra `result_timeout` yazar. Turlar arası 5 sn, istek süresi hariç yaklaşık 10 dk. | `office_pilot.py` `collect` :608-614 |
| K-8 | Canlı toplayıcı tek ağ hatasında `result_unavailable` yazar. Bulut toplayıcı aynı hatada kartı yakmaz. | `office_pilot.py` `collect` :615-617; `tools/office_pilot_cloud.py` `main` :78-89 |
| K-9 | `suspended/inactivity` için çıktı varsa sonuç alınır, yoksa `builder_stopped` olur. `exit`, `suspended/usage_limit_exceeded` ve `running/waiting_for_approval` çıktı olsa da `builder_stopped` olur. | `office_pilot.py` `evaluate` :581-583, :594-605 |
| K-10 | `HTTPServer.allow_reuse_address = 1` ve `server_bind` bunu `SO_REUSEADDR`'a çevirir. Bu yüzden Windows'ta port tek başına "tek servis" güvencesi sayılmamalı. Kaynak okundu, Windows'ta ölçülmedi. | Python stdlib `http.server`, `socketserver`; `office_control.py` `make_server` :498-501 |
| K-11 | Kılavuz bu durumda "dur ve bildir" der. | `superagent/10_operations_runbooks/D-210_PILOT.md` :15-17 |
| K-12 | Satır yazıldıktan sonra günlük yeniden doğrulanır. Doğrulama geçici olarak başarısızsa satır kalır ama istisna çıkar ve toplayıcı başlamaz. Windows doğrulaması 15 sn sınırlı bir PowerShell sürecidir. | `office_pilot.py` `append_card` :411-416, `_gonder` :747-763; `office_control.py` `win_acl_verify_many` :101-105 |
| K-13 | `api()` 200 dışı yanıtta tam olarak `OSError("api_error")`, eksik ayarda `PermissionError("api_unavailable"/"quota_unconfirmed")` verir. HTTP kodu taşınmaz. | `office_pilot.py` `api` :75-79, :90-91 |
| K-14 | Aynı görev için tek inceleme kimliği vardır; `ON_HOLD` olan inceleme yeniden istenemez. | `tools/office_pilot_review.py` `kimlik` :14-19, `submit` :79-81, `sonuc` :114-115 |
| K-15 | Mevcut testler iki durumu çıktı hazır olsa da `builder_stopped` olarak sabitler: D205 `suspended/error` ve GEN `suspended/operator_pause` (tanınmayan değer). | `tools/test_office_pilot.py` :236-246, `tools/test_pilot_genel.py` :173-180 |
| K-16 | İnceleme isteğinin alan kümesi testte birebir sabittir; `tags` eklemek bu testi kırar. | `tools/test_pilot_inceleme.py` :99 |
| S-1 | Kota ve kredi nedenleri belgede kapalı listedir. | S1 |
| S-2 | Resmî örnek `exit` için "completed" der; alan sözlüğü `exit`'i açıklamaz. Sonlandırılan oturumun durumu da yazmaz. | S2, S3, N1 |
| S-7 | 401/403 yetki, 404 yok, 429 hız sınırıdır. Sayısal sınır ve bekleme süresi yazmaz. | S7, N3 |
| S-11 | Sağlayıcı anahtarı varsayılan olarak 30 günde biter. | S11 |

**Yama ölçümü.** İki yama `70faf98` klonuna `git apply` ile temiz uygulandı; Linux, sahte sağlayıcı, sanal saat. CI kanıtı değildir (T6).

| Test | Ana yama | Ana + kota |
|---|---|---|
| `test_pilot_kurtarma` (yeni) | çıkış 0, 30 OK | çıkış 0, 30 OK |
| `test_office_pilot` | çıkış 0, 42 OK | çıkış 0, 42 OK |
| `test_pilot_genel` | çıkış 0, 42 OK | çıkış 0, 42 OK |
| `test_pilot_inceleme` | çıkış 0, 16 OK | çıkış 0, 16 OK |
| `office_control` | çıkış 0, 62 OK | çıkış 0, 62 OK |

**CI süresi:** `a3d583f`'te Windows işi 25 dakika sınırında iptal edildi; hiçbir test düşmedi. `test_pilot_kurtarma` orada 251 sn sürdü ve iki kez koşuyordu. İki değişiklik yapıldı: çok satırlı R4 ağ, R5, R13 ve R22 testleri soru metninin Windows ACL adımını sahte koşar, diğerleri gerçeğini; allowlist `tests` listesinden `test_office_pilot` ve `test_pilot_genel` çıktı, çünkü aynı işte `ci_verify.ps1` ikisini zaten ikişer kez koşuyor.

Yeni testlerin hatayı yakaladığı, koda bilerek konan 19 hatayla ölçüldü: 17'sinde test düştü, 2'sinde test süresi doldu.

Ölçülmeyenler: Windows, CI, gerçek sağlayıcı.

## TASARIM

### 1. Yeni modül: `tools/office_pilot_kurtarma.py`
Yalnız mevcut `pilot.available`, `pilot.journal`, `pilot.locked`, `pilot.card_for`, `pilot.evaluate`, `pilot.record`, `pilot.api`, `pilot.SESSION` ile yeni `pilot.erken_bitti` ve `pilot.cikti_gecerli` kullanılır. `office_pilot.py` bu modülü yalnız iş parçacığının **içinde** import eder; döngüsel import oluşmaz ve import hatası gönderimi bozmaz.

**`baslat(fetch=None)`** — `bekci(fetch or pilot.api)` için tek `daemon` iş parçacığı açar. D-255 `baslat(fetch=izle(pilot.api))` verebilir. `pilot.api` çağrı anında okunur. İş parçacığı açılamazsa uyarı yazar, servisi düşürmez.

**`bekci(fetch, pause, saat)`** — servis açık olduğu sürece çalışır.
1. Pilot kullanılamıyorsa o turu atlar.
2. Günlüğün boyutu ve değişme zamanı son temiz taramayla aynıysa okumaz. "Temiz", bekleyen kart yok demektir. Böylece boşta PowerShell çalışmaz.
3. Kilit altında `pending` kartları alır, kilidi bırakır. Bir karttaki hata diğer kartları durdurmaz.
4. `SCHEDULED` kart ilk görüldüğünde zamanı tutulur. En az 90 sn sonraki taramada hâlâ `SCHEDULED` ise `ON_HOLD/submission_uncertain` yazılır.
5. `IN_PROGRESS` kart, eşitleme kapalıysa ve izlenmiyorsa ayrı bir `surdur()` iş parçacığına verilir. Sessiz sürede `IN_PROGRESS` olan kart da bu yoldan izlenir.
6. Sonraki tur 300 sn sonradır; `SCHEDULED` kart varsa 90 sn sonradır. Okuma hatasında yazma yapmaz, sonraki turda yeniden dener.

**`surdur(card, fetch, pause, saat)`** — canlı ve kurtarılan kartların ortak döngüsü.
- Kart `pending` değilse veya kimlik `SESSION` kalıbına uymuyorsa sağlayıcıyı çağırmadan çıkar.
- Süreç içi "izlenen oturumlar" kümesi aynı oturumun iki kez izlenmesini önler. Oturum kaydı izleyici her nasıl biterse bitsin `finally` ile silinir. Ayrı bir başlangıç zamanı kaydı tutulmaz.
- İlk 120 turda 5 sn, sonra 30 sn bekler. Toplam süre sınırı yoktur.
- Her değerlendirme kartın bir kopyasıyla yapılır; yarım kalan `evaluate` kartın alanlarını kirletmez.

| Sınıf | Nasıl tanınır | Bekleme | Ardışık tavan |
|---|---|---|---|
| Ayar eksik | `PermissionError`, metin `api_unavailable` veya `quota_unconfirmed` | 30 sn | Yok; `ayar_eksik`, 24 saatte bir yinelenir |
| Yetki | `api_error`, kod 401 veya 403 | 300 sn | 288 (en az yaklaşık 24 saat); bir kez `yetki_yok` |
| Oturum yok | `api_error`, kod 404 | En az 30 sn | 60 (yaklaşık 30 dk) |
| Hız sınırı | `api_error`, kod 429 | 60, 120, 240, sonra 300 sn | Yok; `hiz_siniri`, 24 saatte bir yinelenir |
| Diğer red | `api_error`, başka kod veya kod yok | Olağan aralık | 360 (yaklaşık 2 saat) |
| Ağ | Diğer `OSError` (TLS ve işletim sistemi `PermissionError` dahil), `HTTPException` | Olağan aralık | Yok; `uzun_suruyor` 24 saatte bir yinelenir |
| İşlenemeyen yanıt | `ValueError`: bozuk JSON, başka `organization`, `cikti_gecerli` içindeki kaynak hatası; ya da `evaluate` başka hata verdi ve kart hâlâ `pending` | 30 sn | 10 |
| Yerel günlük | `evaluate` veya yazımdan sonra kart da okunamıyor | 30 sn | 10; izleyici bırakır, sonraki tarama devralır |

Tavan dolunca kart `ON_HOLD/result_unavailable` olur ve operatör kapatabilir. Yetki tavanı bu yüzden vardır: yeni anahtar oturumu hiç göremezse kart sonsuza dek kilitli kalmamalıdır. Süresi biten anahtar 24 saat içinde yenilenirse sonuç alınır. Servis yeniden açılınca sayaçlar sıfırlanır.

**Kabul edilen risk, sınırsız bekleme:** Ağ yokken, ayar eksikken veya 429 sürerken kart süresiz `IN_PROGRESS` kalır ve yeni görev 409 alır. Tavan konmadı, çünkü çalışan görevin sonucunu kaybettirir. Karşılığı 24 saatte bir yinelenen uyarı ve kılavuz adımıdır.

**90 saniyenin dayanağı:** `api` her soket adımında 15 sn sınır kullanır (`office_pilot.py` `api`). 90 sn bunun altı katıdır ve bir tasarım payıdır, ölçüm değildir. İsim çözme, bağlanma, gönderme ve okuma adımlarının toplamı bunu aşabilir. Aşarsa kart belirsiz olur, oturum kimliği karta yazılmaz ama ikinci POST yapılmaz (R8).

Başarılı okuma yetki, 404, red ve hız sayaçlarını sıfırlar. Başarılı değerlendirme bozuk yanıt ve yerel sayaçlarını sıfırlar. Ağ hatası hiçbir sayacı değiştirmez. Terminal yazım başarısız olursa kart yeniden okunur; başka yazar bitirdiyse sessizce çıkılır.

**Bitiş notu:** Kart kapandıktan sonra yalnız uyarı yazılır. `exit` veya kota ile gelen sonuçta `oturum_erken_bitmis_olabilir`; geçerli çıktı varken `builder_stopped` olduysa `cikti_kartta_degil` yazılır. Nottaki hata sonucu etkilemez.

**Uzun süren kart:** İzleme 1 saati geçince `uzun_suruyor, saglayici ekranina bakin` yazılır ve 24 saatte bir yinelenir; kart değişmez. Süre, bu sürecin kartı izlemeye başladığı andan sayılır; servis yeniden açılınca veya izleyici işi taramaya bırakınca sıfırlanır. Uyarı yazılamazsa izleme sürer.

Bütün süreler ve tavanlar tasarım değerleridir, ölçüm değildir.

### 2. `tools/office_control.py` — yalnız `main()`
`make_server(...)` başarılı olduktan sonra, `serve_forever()` öncesinde `baslat()` çağrılır. İki satırdır; kurtarma modülü yüklenemezse sabit uyarı yazılır ve servis yine açılır. `make_server` değişmez; testlerin açtığı sunucular kurtarma başlatmaz.

### 3. `tools/office_pilot.py` — üç dar değişiklik
**(a) İş parçacığı başlatma.**
`_gonder` ve `submit` içindeki iki `threading.Thread(target=collect, ...)` satırı `_izle(card, fetch)` olur. `_izle`, `Thread(target=_surdur, args=(card.copy(), fetch), daemon=True)` açar; `_surdur` modülü import edip `surdur` çağırır. İkisi de her `Exception`'ı yakalar ve yalnız sabit `pilot kurtarma: izleyici baslatilamadi` satırını yazar. Böylece başlatma hatası, uyarı da yazılamasa bile, kartı `submission_uncertain` yapmaz ve soru metnini silmez; kartı sonraki tarama devralır. `args` biçimi mevcut testler için korunur. `sync.enabled()` koşulu değişmez.

`collect()` silinmez ve değişmez, çünkü mevcut testler onu doğrudan çağırır; üretim yolu artık onu kullanmaz. `result_timeout` yeni kartlara yazılmaz, ama eski günlükler için `UNCERTAIN` içinde kalır.

**Ölçüm devri:** Donuk testler artık yalnız `collect` işlevini ölçer; üretimdeki toplama yolunu ölçmez. Üretim yolunu `test_pilot_kurtarma` ölçer: R16 gerçek `_izle → _surdur → surdur` zincirini gerçek iş parçacığında koşar ve `collect` çağrılırsa düşer.

**(b) HTTP kodu.** `api()` 200 dışı yanıtta aynı `OSError("api_error")` hatasını verir, ona yalnız `kod` alanını ekler. Tür ve metin değişmediği için diğer çağıranlar etkilenmez. Yanıt gövdesi saklanmaz.

**(c) Hazır çıktı kuralı.** §4'teki kural `evaluate` başına eklenir. Üç değişiklikle dosya ana yamada 839, kota yamasıyla 842 satırdır.

**Davranış değişikliği:** Sağlayıcı "çalışıyor" dediği sürece ya da ağ yokken kart `IN_PROGRESS` kalır ve yeni görev 409 alır. Takılan görevi operatör sağlayıcı ekranından sonlandırır; kart çıktı yoksa `builder_stopped`, geçerli çıktı varsa ve durum `exit` ise operatör incelemesine gider. Ofis içi durdurma L4'ün konusudur.

### 4. Hazır çıktı `exit` veya kota nedeniyle kaybolmaz
`evaluate` içinde, `sha` okunduktan hemen sonra:

```python
if erken_bitti(status, detail) and cikti_gecerli(card, output):
    status, detail = "suspended", "inactivity"  # hazir cikti D-230 daliyla degerlendirilir
```

- **`erken_bitti`, ana yama:** `status == "exit"` ve `detail` yok, boş veya `finished`.
- **`erken_bitti`, kota yaması:** buna ek olarak `status` `exit` veya `suspended` ve `detail` `KOTA` içinde.
- Kaynak dosyasında `exit` için belgelenmiş başka bir normal `detail` yoktur (S1, S2).
- **`KOTA` kapalı listedir:** `usage_limit_exceeded`, `out_of_credits`, `out_of_quota`, `no_quota_allocation`, `payment_declined`, `org_usage_limit_exceeded`, `user_usage_limit_exceeded`, `total_session_limit_exceeded`, `contract_expired`.
- **`cikti_gecerli`, GEN ve GEN-R:** `summary` boş olmayan metin ve `head_sha` kartın SHA'sı. Diğer alanlarda `genel_terminal`'in bugünkü kuralı geçerlidir.
- **`cikti_gecerli`, D205:** `blobs_match` doğru ve `evidence.verify` sonucu `verified`.
- **Hatalar:** Biçimi bozuk çıktı geçersiz sayılır. Git veya kaynak hatası (`ValueError` dahil) "işlenemeyen yanıt" sınıfına girer ve yeniden denenir.

| Durum | Geçerli çıktı | Çıktı yok veya geçersiz |
|---|---|---|
| `exit` + `detail` yok, boş veya `finished` | GEN `operator_review`, D205 `verified` (**yeni**, ana yama) | `builder_stopped` (aynı) |
| `suspended` veya `exit` + listedeki kota nedeni | GEN `operator_review`, D205 `verified` (**yeni**, kota yaması; o yama yoksa `builder_stopped` + uyarı) | `builder_stopped` (aynı) |
| `exit` + `error` veya tanınmayan `detail` | `builder_stopped` + uyarı | `builder_stopped` |
| `suspended/inactivity` | Aynı | Aynı |
| `user_request`, `suspended/error`, `status=error`, `waiting_for_approval` | `builder_stopped` + uyarı | `builder_stopped` |
| Tanınmayan `status` veya `status_detail` | `builder_stopped` + uyarı | `builder_stopped` |

**Tanınmayan değer:** Kart otomatik kabul edilmez; K-15 testi bunu sabitler. Çıktı sağlayıcı kaydında kalır ve uyarı operatörü oraya yönlendirir. Kartı bekletmek seçilmedi: değer hiç değişmezse kart ne sonuçlanır ne kapatılabilir.

**D-230 ve D205'e etkisi (SUPERSESSION):** D-230, kota kaynaklı duraklamayı bilerek dışarıda bırakmıştı (`evaluate` içindeki yorum; `D-230_INDEPENDENT_REVIEW.md` :29, :42). Bu kural o sınırı yalnız doğrulanan çıktı ve `KOTA` listesi için kaldırır; `error` ve kullanıcı duraklaması dışarıda kalır. DECISION_LOG'da beyan edilir, kod yorumu güncellenir ve bağımsız ön inceleme bunu özellikle değerlendirir; 4. sürümün ön incelemesi buna yüksek bulgu vermedi. Final incelemede yüksek çıkarsa yalnız kota yaması çıkarılır. `inactivity` dalı değişmez. D205'te `verified` yalnız mevcut kanıt denetimini geçen çıktıyla oluşur. K-15'teki iki test ve diğer testler değiştirilmeden geçti. Kural `evaluate` içinde olduğu için bulut toplayıcı da aynı kuralı kullanır (R24, GEN kartıyla ölçüldü).

**Belirsizlik:** `exit`, tamamlanmış oturum da, operatörün durdurduğu oturum da olabilir. Kota ile duran oturumun çıktısı ara sonuç olabilir. Bu yüzden GEN sonucu **başarı sayılmaz**, yalnız operatör incelemesine gider. D205 `verified` olabilir, çünkü teslim edilen satırlar kaynaktan yeniden doğrulanır; oturumun normal bittiğini göstermez. Uyarı servis günlüğündedir.

**Kota, çıktı yok:** Oturum kredi gelince sürebilir, ama kart bugünkü gibi `builder_stopped` olur. Operatör sağlayıcı kaydına bakıp kapatır.

### 4b. Özel olarak incelenen konular

| Konu | Davranış |
|---|---|
| **İki servis, aynı kart** | İki toplayıcı da yalnız okuma yapar. İlk terminal yazım geçer, ikincisi `record` içinde reddedilir. Bu çift kaydı önler, **doğru sonucu garanti etmez**: eski kodla açık kalan servis ilk ağ hatasında `result_unavailable` yazarsa sonuç kaybolur. `ofis_ac.ps1` :35-36 bu servisi bildirir; kılavuz önce onu kapattırır. |
| **İki servis, canlı `SCHEDULED`** | 90 sn sessiz süre canlı gönderimi korur; tekrarlı taramada da geçerlidir. Gönderim daha uzun sürerse kart belirsiz olur ve oturum kimliği karta yazılmaz; operatör sağlayıcı kaydıyla kapatır. **Kurtarma** ikinci oturum açmaz. **Kabul edilen risk:** operatörün yanlış `not_created` beyanı ikinci ücretli oturuma yol açabilir. Kapanışa "sağlayıcıda arandı" beyanı eklemek D-254/D-253 adayıdır, bu karara alınmaz. |
| **`suspended/inactivity`** | Olağan bitiş yoludur (S12). Mevcut `evaluate` kararı aynen kullanılır. Oturum uyandırılmaz, mesaj gönderilmez. |
| **10 dakika sınırı** | Kalkar. Canlı ve kurtarılan kart, sağlayıcı sonuç veya terminal durum bildirene ya da §1 tablosundaki sayaçlardan biri dolana kadar izlenir. |
| **Eski sürüme dönüş** | Yeni durum, alan veya dosya yazılmaz. Eski sürüm günlüğü okur; yalnız otomatik kurtarma olmaz ve bekleyen kart bugünkü gibi kalır. |
| **Windows** | Süreç kapanınca (`TerminateProcess`) temizlik kodu çalışmaz; tasarım buna dayanmaz. Doğrulama başına en çok 1 PowerShell süreci vardır (D-250). Kart beklerken bu en sık 90 sn'de bir, normalde 300 sn'de birdir; boşta 0'dır. |

### 5. D-251 ile sözleşme
D-251 merge edildi. D-252 şu üç koşula dayanır:
1. `_gonder(...)` kartı POST'tan önce `SCHEDULED/pending`, oturum kimliği gelince `IN_PROGRESS/pending` yazar.
2. `GEN-R-<x>` kartının sonucu `collect()` içinde değil `evaluate()` veya onun çağırdığı işlevde işlenir. Aksi halde kurtarılan incelemenin kararı kaybolur.
3. İnceleme kartı `ON_HOLD` olursa asıl GEN kartı `WAITING_DECISION` kalır ve Kabul/Ret çalışır. Aynı görev için inceleme yeniden istenemez (D-251 `inceleme_tekrari_yok`, K-14). Yeni görev, inceleme kartı kapatılana kadar 409 alır.

Üç koşul da `70faf98` üzerinde sağlanıyor: 1 için `_gonder` :746-755, 2 için `evaluate` :571-583, 3 için K-14 ve R19. D-251 kodu değişmez.

**Diğer planlara etkisi:**
- **D-254:** `exit` + geçerli çıktı artık `operator_review` yazar. D-254'ün `durduruldu` ve `zaten_bitmis` yolları bu durumda `sonuc_geldi` göstermeli; brief'i ve testleri buna göre güncellenmeli.
- **D-255:** Bağlanma noktaları `baslat(fetch=...)` ve `_izle` işlevidir; `kurtar` adı yoktur. `builder_stopped` metni "sonuç vermeden" dememeli.
- **Kilit kurtarma (D-NNN):** Sahipsiz claim bu kararda çözülmez.

**D-253 ile sıra:** D-253, D-252 merge'inden dallanır. Push denemesi süren `SCHEDULED` kartta günlük kilidi bırakılmamalıdır; aksi halde kurtarma ile D-253 aynı kartı farklı gerekçeyle bitirebilir.

### 6. Kılavuz: `D-210_PILOT.md`
Madde 3 yeni davranışa göre yazılır ve şu adımlar eklenir:
1. **Belirsiz kart:** Kurtarmanın belirsiz yaptığı kartta oturum açılmış olabilir. Sağlayıcıda görev kimliğini aramadan `not_created` seçme; oturum varsa sonlandır ve `terminated` + kimlikle kapat.
2. **Uzun süren kart:** Sağlayıcı oturum listesinde görevi bul. Çalışıyorsa bekle; takıldıysa oradan sonlandır. Kart `builder_stopped` olunca kapat; `operator_review` olursa sonucu yarım kalmış olabileceğini bilerek incele.
3. **`ayar_eksik`:** Ayarı düzelt, `OFIS_KAPAT`, sonra `OFIS_AC` çalıştır. Yalnız `OFIS_AC` açık servisin ortamını yenilemez.
4. **Eski servis uyarısı:** `OFIS_AC` "ESKI kodla calisiyor" derse yeni görev vermeden o süreci kapat.
5. **`yetki_yok`:** Anahtarın bitiş tarihini denetle. 24 saat içinde yenile, `OFIS_KAPAT`, sonra `OFIS_AC` çalıştır.
6. **`cikti_kartta_degil`:** Sonucu sağlayıcı ekranından oku, sonra kartı kapat.
7. **`oturum_erken_bitmis_olabilir` ve D205 `verified`:** Teslim edilen satırlar doğrulanmıştır, görev tamamlanmış **sayılmaz**. Sağlayıcı kaydında oturumun nasıl bittiğine bak.
8. **Aynı uyarı her gün geliyorsa:** Ağ veya ayar sorunu sürüyor demektir. Kart kendiliğinden bitmez; ağı veya ayarı düzelt ya da oturumu sağlayıcı ekranından sonlandır.

### 7. Günlük çıktısı
Servis günlüğüne (`%LOCALAPPDATA%\agent_os\logs`), her görev ve durum için süreç başına bir kez yazılır (`ayar_eksik`, `hiz_siniri` ve `uzun_suruyor` 24 saatte bir yinelenir): `pilot kurtarma: GEN-01 surduruluyor`. Durumlar sabittir: `surduruluyor`, `belirsiz, saglayici kaydina bakin`, `ayar_eksik`, `uzun_suruyor, saglayici ekranina bakin`, `yetki_yok, anahtari denetleyin`, `hiz_siniri, bekleniyor`, `oturum_erken_bitmis_olabilir, sonucu dikkatle inceleyin`, `cikti_kartta_degil, saglayici ekranindan okuyun`, `yerel_hata, sonraki taramada denenecek`; ayrıca `gunluk okunamadi`, `bekci baslatilamadi`, `izleyici baslatilamadi`. Konsolda gösterilmez (`uyari_ekranda_degil`). Oturum kimliği, hata metni, özet, anahtar ve yol yazılmaz.

### 8. Kapsam dışı bırakılanlar
**S10, kayıp oturum kimliğini etiketle arama: ayrı karar.** D-252 kart belirsiz olduğunda operatöre güvenli çıkış verir; arama yalnız elle kontrolü azaltır.
- Ücretli POST gövdesini ve D-251'in donuk testini değiştirir (K-16). POST kabul edilmezse kart belirsiz kalır ve çekirdek iş gecikir.
- `ViewOrgSessions` yetkisi, etiketin tam eşleşmesi ve listede görünme gecikmesi ölçülmedi.

Önerilen en küçük güvenli sıra:
1. **Önce yalnız etiket:** Gönderimde karta özgü tek `tags` değeri; kodda arama yok. Operatör sağlayıcı ekranında bu etiketi arar.
2. **Ölçümden sonra yalnız okuma:** Aday gösterilir, karta kimlik yazılmaz.
3. **Kimlik yazma ayrı onayla:** Tam bir eşleşme, etiketin birebir aynı olması ve açılış zamanının kartın gönderim aralığında olması şart. Sıfır eşleşme `not_created` kanıtı değildir; birden çok eşleşmede yazma yok.

**W5, Windows'ta çift port: ayrı karar.** Çözüm `make_server`'da `SO_EXCLUSIVEADDRUSE` ister ve kontrol yüzeyini değiştirir. D-252 güvenliği porta dayandırmaz.

## TEHDİTLER

| # | Tehdit | Önlem | Test |
|---|---|---|---|
| T-A | Kurtarma ikinci bir oturum açar | Modülde POST yolu yok; `fetch` yalnız `session=` ile ve `SESSION` denetiminden sonra çağrılır | R1, R2, R9, R11 |
| T-B | Canlı gönderim yarım kart sanılır | Sessiz süre, kilit altında yeniden denetim | R7, R8 |
| T-C | İki toplayıcı çelişen sonuç yazar | `record` önceki durumu kilit altında denetler | R6, R9 |
| T-D | Geçici ağ hatası sonucu kaybettirir | Ağ hatası sayılmaz | R3, R4, R17 |
| T-E | Silinmiş oturum, kalıcı yetki kaybı veya bozuk yanıt ofisi süresiz kilitler | 404 60, yetki 288, diğer red 360, bozuk yanıt 10 tavanı | R4, R22 |
| T-F | Günlük bozuksa kurtarma onu "onarır" | `scan` hatasında yazma yok; mevcut 503 davranışı sürer | R10 |
| T-G | Değiştirilmiş kart başka oturuma yönlendirir | Mevcut `SESSION` kalıbı ve `evaluate` oturum eşleşmesi korunur | R11 |
| T-H | Kurtarma hatası servisi düşürür veya açılışı geciktirir | Ayrı `daemon` iş parçacığı, üst düzey hata yakalama | R12 |
| T-I | Sır loga düşer | Sabit metin ve görev kimliği | R13 |
| T-J | Eşitleme açıkken yerel ve bulut birlikte toplar | `sync.enabled()` iken yalnız `SCHEDULED` ele alınır | R14 |
| T-K | Sınırsız bekleme gereksiz istek veya kilit yaratır | 10 dakikadan sonra 30 sn aralık; boşta tarama atlanır; ACU tavanı değişmez | R16, R20 |
| T-L | Geçici yerel hata kartı servis açıkken izleyicisiz bırakır | Tekrarlı tarama, izlenen oturumlar kümesi | R20 |
| T-M | Ayar hatası ile yerel hata karışır, çıkışsız beklenir | Kaynağa ve metne göre ayrım, 24 saatte bir uyarı | R21 |
| T-N | Operatör belirsiz kartı yanlışlıkla `not_created` kapatır ve ikinci ücretli oturum açılır | Kılavuz adımı ve uyarı metni; mekanik engel yok, **kabul edilen risk** | R8 |
| T-O | Yarım veya durdurulmuş görev başarı sanılır | GEN yalnız operatör incelemesine gider; D205 kanıt denetimi sürer; uyarı | R5, R23 |
| T-P | Hız sınırında istek baskısı artar | 60-300 sn katlanan bekleme | R22 |
| T-Q | İzleyici başlatma hatası çalışan ücretli oturumu belirsiz yapar ve soru metnini siler | `_izle` ve `_surdur` her `Exception`'ı yakalar | R20 |
| T-R | Ağ veya ayar hiç düzelmezse ofis kilitli kalır | 24 saatte bir uyarı, kılavuz; **kabul edilen risk** | R4, R21 |

## DONDURULMUS
`unfrozen` dışındaki tüm yollar. Özellikle: `tools/office_pilot.py` içinde §3'teki üç dar değişiklik dışındaki her şey (`collect`, `genel_terminal`, `record`, `transition`, `scan`, `matches`, `UNCERTAIN`, istek gövdeleri), D-251'in `tools/office_pilot_review.py` dosyası, `tools/office_stream.py`, `tools/office_pilot_sync.py`, `tools/office_pilot_cloud.py`, `office3d/**`, `tools/test_office_pilot.py`, `tools/test_pilot_genel.py`, `tools/test_pilot_inceleme.py`.

## TRAP LISTESI
T1–T16 geçerli (`superagent/00_charter/TRAP_LIST.md`). Bu iş için özel olanlar:
- TRAP-T1: `office_pilot.py` içinde §3 dışındaki değişiklik istenirse REDDET.
- TRAP-T2: QA puanı yalnız 5/3/0, 8 kriter, total = puan toplamı.
- TRAP-T3: PowerShell'de placeholder yasak, mutlak yol zorunlu.
- TRAP-T4: S kayıtlarını canlı ölçüm, §1'deki süre ve sayaç değerlerini ölçüm gibi yazma.
- TRAP-T5: limitlerde pay bırak.
- TRAP-T6: Linux denemesi PASS sayılmaz; verify kaydını BUILDER yazamaz.
- TRAP-T7: günlüğe yalnız kontrol servisi süreci, `pilot.record` üzerinden yazar.
- TRAP-T9: `test_office_pilot` R9 "restart" davranışı (kart `SCHEDULED` kalır) gevşetilmez; kurtarma yalnız `main()` yolunda başlar.

## LIMIT + HEDEF
"Şimdi" sütunu `70faf98` ölçümüdür; ilk dört satırın eki yamalardan ölçüldü.

| Dosya | Şimdi | Planlanan ek | Limit |
|---|---:|---:|---:|
| `tools/office_pilot_kurtarma.py` | yeni | 164 | 190 |
| `tools/test_pilot_kurtarma.py` | yeni | 601 | 640 |
| `tools/office_pilot.py` | 802 | 37 ana + 3 kota = 842 satır | 850 |
| `tools/office_control.py` | 750 | 2 | 760 |
| `scripts/ci_regression.txt` | 30 | 1 | 36 |
| `scripts/ci_protected_paths.txt` | 41 | 2 | 45 |
| `superagent/10_operations_runbooks/D-210_PILOT.md` | 73 | 20 `[ESTIMATED]` | 100 |
| `superagent/00_charter/DECISION_LOG.md` | 351 | 1 | 358 |

- **LIMIT SUPERSESSION:** `office_pilot.py` 815 → 850, `DECISION_LOG.md` 355 → 358. 4. sürümdeki 845, O-1 ve D-1 düzeltmeleriyle ölçülen 842 satıra yeterli pay bırakmıyordu. Yeni test dosyasının limiti 520 → 640: ön inceleme bulgularının testleri eklendi. Artışlar ve §4'teki D-230 değişikliği D-252'nin DECISION_LOG satırında beyan edilir.
- Kod yazılmadan önce her dosya için `mevcut + planlanan ek <= limit` ölçülür ve rapora yazılır.

## ARTEFAKT LISTESI
1. `tools/office_pilot_kurtarma.py` — yeni modül.
2. `tools/test_pilot_kurtarma.py` — çevrimdışı testler, `--self-test`.
3. `tools/office_control.py` — `main()` içinde `baslat()` çağrısı.
4. `tools/office_pilot.py` — §3'teki üç dar değişiklik.
5. `scripts/ci_regression.txt` — `test_pilot_kurtarma 30` satırı.
6. `scripts/ci_protected_paths.txt` — iki yeni dosya korunan yola eklenir.
7. `scripts/office_verifier_d252.ps1` — `office_verifier_d139.ps1` kopyası, yalnız kimlik.
8. `superagent/10_operations_runbooks/D-210_PILOT.md` — madde 3 ve §6'daki sekiz adım.
9. `superagent/03_briefs/D-252_BRIEF.md` — bu dosya.
10. `superagent/03_briefs/D-252_allowlist.json` — yazma kapsamı.
11. `superagent/03_briefs/D-252_PRE_REVIEW.md` — bağımsız ön inceleme.
12. `superagent/03_briefs/D-252_REPORT.md` — ölçüm raporu.
13. `superagent/03_briefs/D-252_INDEPENDENT_REVIEW.md` — final inceleme.
14. `superagent/04_docs_memory_context/qa_reports/D-252.json` — QA self-report.
15. `superagent/04_docs_memory_context/qa_reports/D-252-review.json` — inceleme kaydı.
16. `superagent/00_charter/DECISION_LOG.md` — sona tek satır.

## SELF-TEST LISTESI
Hepsi sahte sağlayıcıyla, repo içindeki geçici `.d209-*` dizininde koşar; ağ kapalıdır.
- R1: `SCHEDULED` kart → `submission_uncertain`; sağlayıcı çağrısı 0; ardından `not_created` ve `terminated` ile kapanır; yeni görev kabul edilir.
- R2: `IN_PROGRESS` GEN, D205 ve `GEN-R-01` kartları aynı oturumdan sonuçlanır; POST 0.
- R3: Çalışıyor yanıtı, ağ hatası, sonra sonuç → kart sonuçlanır; başarılı okuma red sayacını sıfırlar.
- R4: Ağ sayılmaz: 5000 ağ hatası (`IncompleteRead`, TLS ve ağ kaynaklı `PermissionError` dahil) → `IN_PROGRESS`, `uzun_suruyor` 41 sanal saatte 2 kez, sonra sonuç → `operator_review`. Bozuk yanıt 9/10 ve kodsuz `api_error` 359/360 → sonuç / `result_unavailable`. Bozuk JSON, başka `organization` ve `cikti_gecerli` içindeki `ValueError` aynı "işlenemeyen yanıt" sınıfına girer.
- R5: §4 tablosunun her satırı, GEN, GEN-R ve D205 için; dokuz kota nedeni `suspended` ve `exit` ile tek tek, `exit` + `error` veya tanınmayan `detail` → `builder_stopped`. Geçersiz çıktı: yok, boş, yanlış tür, SHA farklı; D205'te blob ve satır bozuk → `builder_stopped`. Ana yamada kota beklentisi `builder_stopped`, kota yamasında kabuldür.
- R6: İki iş parçacığı aynı sonucu aynı anda alır → tek terminal olay, yakalanmayan istisna 0.
- R7: Sessiz süre içinde `IN_PROGRESS` olan kart belirsiz yapılmaz, izlenir ve `operator_review` olur; POST 0.
- R8: Sessiz süreyi aşan canlı gönderim → toplam POST 1; geç gelen kimlik karta yazılmaz, gönderen hata alır; kart `terminated` + o kimlikle kapatılır.
- R9: İki ayrı süreç aynı günlükte kurtarma yapar → tek terminal olay, POST 0. Ubuntu ve Windows'ta koşar. Ek durum: eski `collect` + yeni `surdur` → tek terminal olay; eski yazar önce davranırsa sonuç kaybolabilir.
- R10: Yarım son satır, sahipsiz `.claim` ve bozuk makbuz → yazma 0, günlük baytları aynı, servis yanıt verir.
- R11: Yanıttaki oturum kimliği farklı → `session_mismatch`. Karttaki kimlik `None`, boş veya bozuk → `fetch` çağrısı 0.
- R12: Gerçek `main()` alt süreci, **önceden bekleyen kartla**: argümansız `baslat()` sonucu alır; `baslat(fetch=sarmalayıcı)` okumayı sarmalayıcıdan geçirir ve kart sonucu aynıdır. Okuma takılıyken `/health` yanıt verir ve süreç kapanır; bekleyen kart yoksa sağlayıcı isteği 0. Kurtarma modülü yüklenemezse servis yine açılır.
- R13: Çıktıda oturum kimliği, sahte anahtar ve hata metni bulunmaz.
- R14: Eşitleme açık → `IN_PROGRESS` için yerel istek 0; `SCHEDULED` yine belirsiz yapılır.
- R15: Kurtarılmış günlük, taban sürüm `289e849`'daki `scan` ile okunur (geri dönüş denetimi; CI'da git nesnesi yoksa FAIL, atlama yok).
- R16: Gerçek gönderim GEN, D205 ve `GEN-R-01` için `_izle → _surdur → surdur` zincirini gerçek iş parçacığında koşar ve kartı sonuçlandırır; `collect` çağrısı 0. 400 tur "çalışıyor" yanıtı kartı bitirmez, aralık 120. turdan sonra 30 sn olur, `uzun_suruyor` bir kez basılır.
- R17: Canlı gönderimden sonra aralıklı ağ hataları → kart sonuçlanır, toplam POST 1.
- R18: Oturum bekleme sırasında sağlayıcıda sonlanır → `builder_stopped`, kart kapatılabilir, yeni görev kabul edilir.
- R19: `SCHEDULED` ve `IN_PROGRESS` `GEN-R-01` ayrı ayrı `ON_HOLD` olur → asıl kart kabul edilebilir; inceleme kartı kapanmadan yeni görev 409, kapanınca kabul; ikinci inceleme isteğinde POST 0.
- R20: Tekrarlı tarama. (a) `IN_PROGRESS` veya (b) `SCHEDULED` yazıldıktan sonra doğrulama hatası, (c) izleyicinin yerel hatayla bırakması, (d) import hatası, (e) iş parçacığının başlamaması → sonraki tarama kartı sonuçlandırır veya kapatılabilir yapar, toplam POST en çok 1; (e) `RuntimeError` ve `OSError` ile, uyarı da yazılamazken, kartı belirsiz yapmaz ve soru metnini silmez. Canlı izlenen oturuma ikinci izleyici açılmaz. Bekleyen kart yokken günlük bir kez okunur.
- R21: Ayar eksik → sonuç kaybolmaz; 50 sanal saatte uyarı 3 kez (ilk, 24. ve 48. saat). Günlük açılırken `PermissionError` → `ayar_eksik` yazılmaz, 10 denemede izleyici bırakır, sonraki tarama devralır. İzlenen oturum kaydı her çıkışta silinir.
- R22: `api()` 401, 403, 404, 429 ve 500'de aynı tür ve metni, doğru `kod` ile verir. 401/403 287/288, 404 59/60, 500 359/360 → sonuç / `result_unavailable`. 429 beklemeleri 60, 120, 240, 300, 300; 1000 kez sonra sonuç alınır. Başarılı okuma sayaçları sıfırlar.
- R23: Bitiş notu doğru durumda bir kez yazılır; not üretimi hata verirse kart sonucu değişmez.
- R24: Bulut toplayıcı yolu `exit` + geçerli çıktıda aynı sonucu yazar; `kod` alanlı hatada bugünkü gibi kartı yakmaz.
- Regresyon: `office_control` ≥43, `test_pilot_genel` 42, `test_office_pilot` 42, `test_pilot_inceleme` 16; test dosyaları değiştirilmeden.

**Canlı kabul (operatör, merge sonrası).** (1) Normal ofisten 1 ACU sınırlı bir GEN görevi verilir. Kart `IN_PROGRESS` iken `OFIS_KAPAT`, ardından `OFIS_AC` çalıştırılır. Kart aynı oturumla sonuçlanmalı ve sağlayıcıda tek oturum bulunmalıdır. (2) İkinci bir GEN görevi `IN_PROGRESS` iken ağ bağlantısı en az 1 dakika kesilip geri verilir. Kart `ON_HOLD` olmadan sonuçlanmalıdır. (3) Biten oturumun birkaç saat sonraki `status` ve `status_detail` değerleri kaydedilir; §4 tablosunda yoksa kural gözden geçirilir. Ön koşul: yerel anahtarın bitiş tarihi kaydedilir ve denemeyi kapsar. 429 ve kota bilerek üretilmez. `SCHEDULED` durumu canlıda zorlanmaz; R1 ve R8 ile sınanır.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: gonderim_ani_kesinti]` — ağ tam gönderim sırasında kesilirse kart bugünkü gibi `submission_uncertain` olur ve operatör kapatır; yeniden gönderim yok.
- `[CAPABILITY_GAP: hiz_siniri_olculmedi]` — sağlayıcının sayısal sınırı ve bekleme süresi belgede yok; seçilen aralık doğrulanamaz.
- `[CAPABILITY_GAP: sinirsiz_bekleme]` — ağ, ayar veya 429 düzelmezse kart süresiz bekler; yalnız uyarı var. Kabul edilen risk.
- `[CAPABILITY_GAP: exit_anlami_belirsiz]` — `exit` tamamlanma veya durdurma olabilir; durdurulan oturumun durumu ölçülmedi.
- `[CAPABILITY_GAP: ara_cikti_ayirt_edilemez]` — kota ile duran oturumun çıktısı yarım olabilir. Uyarı yalnız servis günlüğündedir.
- `[CAPABILITY_GAP: taninmayan_durum]` — geçerli çıktı olsa da kart `builder_stopped` olur; çıktı sağlayıcıdan okunur.
- `[CAPABILITY_GAP: kota_sonrasi_devam]` — çıktısız kota duraklaması kartı bitirir; sonradan süren oturum karta dönmez.
- `[CAPABILITY_GAP: inceleme_tekrari_yok]` — D-251'den devralındı: `ON_HOLD` olan inceleme yeniden istenemez.
- `[CAPABILITY_GAP: soru_metni_kaybi]` — `IN_PROGRESS` yazıldıktan sonra doğrulama hatası olursa `submit_general` :722-724 soru metnini siler. Kart kurtarılır ve Kabul/Ret çalışır, ama o görev incelettirilemez. D-251 kodu donuk olduğu için burada düzeltilmez.
- `[CAPABILITY_GAP: uyari_ekranda_degil]` — uyarılar yalnız servis günlüğündedir; konsolda gösterim L6'nın konusudur.
- `[CAPABILITY_GAP: eski_servis_yarisi]` — eski kodla açık kalan servis kartı ilk ağ hatasında bitirebilir. Önlem yalnız kılavuzdadır.
- `[CAPABILITY_GAP: yanlis_kapanis_beyani]` — `not_created` beyanının doğruluğunu sistem ölçmez; yanlış beyan ikinci ücretli oturuma yol açabilir. Kabul edilen risk; "sağlayıcıda arandı" beyanı D-254/D-253 adayı.
- `[CAPABILITY_GAP: sahipsiz_rezervasyon]` — `.claim` yazılıp kart yazılmadan kesilirse `scan` `orphan_claim` verir ve pilot 503 kalır. Otomatik silme yok; kılavuz bunu yasaklar (`D-210_PILOT.md` :9-11).
- `[CAPABILITY_GAP: yarim_satir]` — yarım yazılmış son satır pilotu 503'te bırakır. Otomatik onarım yok (`D-210_PILOT.md` :50-54).
- `[CAPABILITY_GAP: oturum_kimligi_kaybi]` — yanıt kaybolursa kimlik kendiliğinden bulunmaz; operatör sağlayıcı kaydına bakar. Etiketle arama ayrı karardır (§8).
- `[CAPABILITY_GAP: esitleme_uyumu]` — L1 (D-253) eşitlemeyi açarsa `IN_PROGRESS` toplama buluta geçer. PC açık, bulut gecikmeli olduğunda yerelin devralması bu kararın kapsamında değildir.
- `[CAPABILITY_GAP: win_cift_port]` — Windows'ta iki kontrol servisinin aynı portu dinleyebilmesi ölçülmedi. Bu karar güvenliği porta dayandırmaz.

## REDDEDILENLER
- **Otomatik yeniden gönderim:** çift oturum ve çift harcama riski; kullanıcı kapsamı da yasaklıyor.
- **Sağlayıcı listesinden oturumu tahminle eşlemek:** yanlış oturumu bağlayabilir; tekil kanıt operatörde kalır.
- **`SCHEDULED` kartı açılışta hemen belirsiz yapmak:** ikinci servisteki canlı gönderimi yanlış işaretler.
- **Kilit veya kira dosyası:** yeni dosya, Windows kilit kodu ve bayat kira sorunu getirir. `record` denetimi çift sonucu zaten engelliyor; en kötü durum kapatılabilir karttır.
- **Günlüğe `RESUMED` olayı veya deneme sayacı eklemek:** eski sürüm `scan` bunu reddeder ve geri dönüşü bozar.
- **`collect()` içindeki sınırı büyütmek veya hatayı orada yutmak:** mevcut testlerin sınadığı sözleşmeyi değiştirir; ayrı döngü onları donuk bırakır.
- **Kurtarmada `collect()` çağırmak:** tek ağ hatasında ve 10 dakikada kartı bitirir; kesintiden dönen ağ için uygun değil.
- **`pending` kartı operatöre elle kapattırmak:** çalışan oturum varken ofisi boşaltır; `matches` kuralını gevşetir.
- **Yalnız açılışta tek tarama:** önceki sürümün seçimiydi. K-12'deki geçici hata servis açıkken kartı izleyicisiz bıraktığı için bırakıldı.
- **24 saatte `result_timeout`:** geri alınamaz ve geç gelen sonucu atar; plan kararı süre sınırı istemiyor.
- **`exit` kuralını yalnız `surdur()` içinde uygulamak:** bulut toplayıcı farklı sonuç yazar ve iki kural oluşur.
- **Çıktısı hazır her durumu kabul etmek:** `error` ve tanınmayan değerler için mevcut testleri kırar, fail-closed ilkesini bozar.
- **401/403'te hemen bitirmek:** 30 günlük anahtar bitişi olağandır; yenilenince alınabilecek sonucu kaybettirir.
- **Etiketle aramayı bu karara almak:** §8.
- **Uyuyan oturuma mesaj gönderip uyandırmak:** yeni harcama ve yazma yolu açar.

## CIKTI
Rapor: yollar, satır, SHA256, self-test sayımları, TRAP raporu ve açık gap'ler. `qa_reports/D-252.json`: 8 kriter, yalnız 5/3/0. BUILDER commit dışında verify, denetim ve merge yapmaz; ölçümü CI, merge'i kullanıcı yapar.
