# D-254 — Karttan operatör onaylı "Durdur" (L4 acil durdurma)

> **5. sürüm · bağımsız inceleme bulguları işlendi (§10).** Taban: `master` @ `4976c7efdf8b45bbd1d320776603363196b25ee8` (PR #109 / D-252 merge edildi) + D-257 yaması ve eki (merge edilmedi, bağımsız incelemede). 3. sürümün tasarımı değişmedi; koddan çıkan netleştirmeler §9'dadır. Kod commit edilmedi; §10 değişiklikleri için delta inceleme, CI ve canlı deneme YAPILMADI.

## KARAR ID
D-254 · Çalışan pilot oturumunu karttan, operatör onayıyla sonlandırma. `4976c7e` DECISION_LOG'unda D-254 satırı yok (yeniden kontrol edildi).

## ROL
Taslak: ARCHITECT. Uygulama: BUILDER (ayrı Devin oturumu). VERIFIER: GitHub Actions. Merge ve canlı durdurma: operatör.

## HEDEF
Operatör, oturumu bilinen D205, GEN veya GEN-R- kartında "Durdur"a basar, onaylar ve kartın sağlayıcı oturumu sonlandırılır. Ekran yalnız sağlayıcıdan okunan sonucu "durduruldu" diye gösterir; okunamadıysa bunu açıkça söyler. Yeni oturum açılmaz, başka oturuma dokunulmaz, günlük şeması değişmez.

## OPERATÖR KARARI (2026-12-24, 13:02 +03)
**Karar (değişmedi): durdurmadan sonra kart otomatik kapanmaz; operatör ayrı onayla kapatır.** Çıktısı olmayan durdurulmuş kart `ON_HOLD/builder_stopped` olur, "Sağlayıcı kaydıyla kapat" ile kapanır ve o zamana kadar yeni görev 409 alır. Oturum geçerli çıktıyla bittiyse kart `operator_review` olur ve operatör Kabul veya Ret verir (D-252 §4).

Gerekçe: sonlandırılmış oturumun API'de hangi durumla göründüğü ölçülmedi. Yanlış okuma, oturum çalışırken kartı kapatıp yeni görevi açabilir. Canlı kabulde ölçülünce otomatik kapanış ayrı kararla ele alınabilir.

Bu onay yalnız kapanış yolunu kapsar. Kodlama ayrıca onaylandı (ana oturumun bildirimi, 2026-12-24). Gerçek DELETE, canlı görev, günlük taşıma ve merge ayrıca onay ister.

## KANIT

### Resmî API belgesi (2026-12-24'te okundu)
Kaynaklar: [Terminate Session](https://docs.devin.ai/api-reference/v3/sessions/delete-organizations-sessions), [Get Session](https://docs.devin.ai/api-reference/v3/sessions/get-organizations-session), [Archive Session](https://docs.devin.ai/api-reference/v3/sessions/post-organizations-sessions-archive).

| No | Belgedeki bilgi | Tasarıma etkisi |
|---|---|---|
| B-1 | Çağrı: `DELETE /v3/organizations/{org_id}/sessions/{devin_id}`; isteğe bağlı `archive`, varsayılan `false` | Gövdesiz tek istek |
| B-2 | Çağıran, oturumu kendisi açtıysa **ya da** oturumda `session.configure` izni varsa **ya da** kuruluşta `ManageOrgSessions` yetkisi varsa yeterlidir | Oturumu açan aynı anahtar için ek yetki gerekmez. Anahtarın kullanıcısı değiştiyse 403 beklenir |
| B-3 | Sonlandırılan oturum **sürdürülemez**; kayıt görüntülenebilir | Geri alınamaz; iki aşamalı onay zorunlu |
| B-4 | `devin_id`, `devin-` önekiyle verilir | Önek kartta yoksa DELETE'te eklenir; GET §9 N-5 |
| B-5 | 200 yanıtı oturum nesnesidir, ama `structured_output` ve `status_detail` yalnız get/list uçlarında doludur | Sonuç DELETE yanıtından okunmaz; ayrıca GET yapılır |
| B-6 | Hata kodları: 401, 403, 404, 409, 410, 422, 429 | Kodların bu uçtaki özel anlamı belgede yok |
| B-7 | `created_at` zorunlu alandır | Yanlış oturum denetiminde kullanılır |

**UNVERIFIED (belgede yok):** sonlanan oturumun `status` değeri (`exit` varsayılıyor), ikinci DELETE'in yanıtı, durumun ne kadar sürede değiştiği, çocuk oturumların akıbeti, `created_at` birimi, işlem sırasında harcanan ACU, bizim anahtarımızın gerçek yetkisi.

### Depodaki durum
Bulgular `be0dcfb`'de yazıldı; `4976c7e` + D-257'de yeniden okundu. Python kaynaklarındaki satırlar aynıdır; K-17 değişti.
| No | Bulgu | Kaynak |
|---|---|---|
| K-1 | `api()` yalnız GET ve POST yapar; HTTP kodunu yalnız hatada (`kod`) verir ve kota onayı ister | `tools/office_pilot.py` `api` :73-100 |
| K-2 | Pilot modları kapanış, kabul/ret ve incelemedir; durdurma yok | `tools/office_control.py` `run_intent` :263-275 |
| K-3 | Onay gövdenin tamamına bağlı, 60 sn geçerli ve tek kullanımlıktır. Bekleyen onay yalnız bellektedir: `_save` diske yalnız oturum zamanlarını yazar, `_load` onayı `None` yapar | `tools/office_pairing.py` :16, `_load` :130-147, `_save` :149-170, `authorize` :232-261 |
| K-4 | `IN_PROGRESS → ON_HOLD/builder_stopped` geçişi zaten tanımlı | `office_pilot.py` `transition` :277-300 |
| K-5 | `exit` ve `KOTA` nedenleri **geçerli çıktıyla** `operator_review` (GEN) veya `verified` (D205) yazar; çıktısız veya geçersizse `builder_stopped`. `suspended` de `builder_stopped` yazar, ama oturumun kalıcı bittiğini göstermez | `office_pilot.py` `erken_bitti` :569, `cikti_gecerli` :573, `evaluate` :583-628 |
| K-6 | Geç kalan ikinci yazar kilit altında reddedilir | `office_pilot.py` `record` :430-439 |
| K-7 | `builder_stopped` kart `terminated` ve oturum kimliğiyle kapatılabilir; D205 ve GEN aynı yolu kullanır. `journal_id`, `event_seq` ve `event_sha256` **kartta değil, `targets[task]` kaydındadır**; kartta yalnız `source_sha` vardır | `office_pilot.py` `scan` :356, `matches` :171-178, `close_task` :441-460 |
| K-8 | Oturum kimliği yalnız gönderim yanıtından karta yazılır; `SCHEDULED` kartta boştur | `office_pilot.py` `_gonder` :771-804, `submit` :806-842 |
| K-9 | `OFIS_KAPAT` yerel süreçleri kapatır; pilot sağlayıcı çağrısı içermez | `scripts/ofis_kapat.ps1`, `scripts/ofis_servis.py` |
| K-10 | Yeni sabit hata değeri eklemek `office_control` C61 testini bozar | `office_control.py` self-test C61 |
| K-11 | Bekleyen onay konsol oturumu başınadır; iki sekmenin ayrı onayı olur | `office_pairing.py` `authorize` |
| K-12 | `/pilot` yanıtı 5 sn'de bir okunur ve kart metni ondan yeniden çizilir; pano satırı değişince mevcut akışlar eski yanıtı atar | `office3d_console.js` `refreshPilot`, `showPilot`, `updateTasks`; `office_control.py` `do_POST` |
| K-13 | `pilot.ERRORS` `HTTPException` içermez | `office_pilot.py` :116 |
| K-14 | `operator_review` olan inceleme kartı "bitti" sayılır ve ilk satırdaki karar gösterilir | `office_pilot_review.py` `sonuc` |
| K-15 | D205 `verified` kartta Kabul/Ret yolu yoktur | `office_control.py` `run_intent` (`reviewing and not genel` ret) |
| K-16 | Kapı, allowlist `tests` listesindeki her adı `ci_regression.txt`'te arar. O listedeki her ad da `tools/<ad>.py` olarak koşulur; konsol testi (`.mjs`) oraya yazılamaz | `scripts/ci_gate.py` :484, `scripts/ci_verify.sh` :30 |
| K-17 | **D-257 öncesi:** `/intents` yoklaması 1,5 sn'de vazgeçer; `setOnline(false)` `clearPilot()` ile seçili kartı siler ve bağlantı dönünce kart geri gelmez | `office3d_console.js` `checkIntents`, `setOnline`, `clearPilot`. Windows'ta M4 denemesinde bir kez görüldü (1501 ms; ana oturumun bildirimi, bu oturumda ölçülmedi) |

**Kodlama öncesi deneme sürümü** (güncel ölçüm D-254_REPORT.md'dedir). `be0dcfb`'nin geçici kopyasında modül, `office_control.py` ve konsol değişikliği yazıldı; Linux'ta durum tutan sahte sağlayıcı ve sahte tarayıcıyla koştu. CI kanıtı değildir (T6). Gerçek sağlayıcıya istek gönderilmedi.

| Senaryo | `durum` / `adim` | Kart | İstekler | Kapatma isteği |
|---|---|---|---|---|
| Çıktısız oturum durduruldu | `durduruldu` / `kapat` | `builder_stopped` | GET, DELETE, GET | 200 |
| DELETE sonrası `exit` + geçerli çıktı (GEN, GEN-R) | `sonuc_geldi` / `karar` | `operator_review` | GET, DELETE, GET | reddedildi |
| Aynısı, D205 | `sonuc_geldi` / `incele` | `verified` | GET, DELETE, GET | reddedildi |
| Önceden `exit` + geçerli çıktı | `sonuc_geldi` / `karar` | `operator_review` | GET | reddedildi |
| DELETE sonrası `running/finished` + çıktı | `sonuc_geldi` / `karar`, bitiş görülmedi | `operator_review` | GET, DELETE, 3 GET | reddedildi |
| Geçersiz çıktı (GEN SHA, D205 biçim) | `durduruldu` / `kapat` | `builder_stopped` | GET, DELETE, GET | 200 |
| DELETE sonrası 3 `suspended` türü veya tanınmayan durum | `istek_kabul` / `saglayici` | değişmedi | GET, DELETE, 3 GET | 409 |
| Aynısı, sonra D-252 izleyicisi `builder_stopped` yazdı | `istek_kabul` / `saglayici` | `builder_stopped` | — | **409**; bitiş görülünce 200 |
| DELETE yanıtı kayboldu, oturum bitti | `durduruldu` / `kapat` | `builder_stopped` | GET, DELETE, GET | 200 |
| DELETE ulaşmadı; 404, 409, 429, 500 | `belirsiz` / `saglayici` | değişmedi | 1 DELETE, 3 GET | 409 |
| DELETE 403 | `yetki_yok` / `saglayici` | değişmedi | GET, DELETE | 409 |
| İlk GET'te yarım yanıt; yanlış kuruluş, kimlik veya zaman | `ulasilamadi`; `kimlik_uyusmuyor` | değişmedi | DELETE 0 | 409 |
| İki sekme eşzamanlı, sonra üçüncü sekmenin eski onayı | ikinci ve üçüncü 409 | — | **DELETE 1** | 409 |
| Gerçek `surdur` ile yarış, 40 deneme | karta uygun `adim` | her birinde tek bitiş satırı | — | — |
| DELETE sonrası günlük okunamadı | `durduruldu` / `bekle` | değişmedi | GET, DELETE, GET | — |
| Eşitleme açık, çıktılı ve çıktısız | `durduruldu` / `bulut` | yerel yazım 0 | GET, DELETE, GET | — |
| Bitiş görülmedi, kart `builder_stopped`, operatör bitiş beyanıyla kapattı | — | `closed_terminated` | DELETE eklenmedi | beyansız 409, yanlış beyan 400, beyanla **200** |
| Aynısı, kart hâlâ `IN_PROGRESS` | `istek_kabul` / `saglayici` | değişmedi | — | beyanla da 409 |
| Servis yeniden açıldı, eski sekmenin onayı geldi | 409 `approval_expired` | değişmedi | 0 | — |
| `journal_id`, `event_seq`, `event_sha256`, `source_sha` tek tek farklı; eksik alan | 409; eksik alan 400 | değişmedi | 0 | — |
| 262144 ve 262145 baytlık yanıt | ilki okunur, ikincisi "yanıt yok" | — | — | — |
| Konsol: 10 kart durumu, kesintiler, `/intents` kopması, beyanla kapanış | 33 denetim geçti | — | — | — |

Eşitleme sahte işlevlerle denendi; bulut tetiği deneme sürümünde yok. Mevcut testler deneme sürümünde değiştirilmeden: `test_office_pilot` 42, `test_pilot_genel` 42, `test_pilot_inceleme` 16, `test_pilot_kurtarma` 30, `test_pairing_store` 23, `office_control` 62, hepsi çıkış 0; CORS testi çıkış 0. `office3d_d213_test` 57 denetim geçti; bu test bugün CI'da koşmuyor, sonuç yalnız yereldir.

Ölçülmeyenler: gerçek sağlayıcı ve DELETE, sonlanan oturumun `status` değeri, anahtarın yetkisi, Windows, gerçek tarayıcı, gerçek eşitleme.

## TASARIM

### 1. Yeni modül: `tools/office_pilot_durdur.py`
`office_pilot.py` değişmez. Modülde `POST` yolu yoktur.

- **`istek(method, sid, sure)`** — yalnız `GET` ve `DELETE`; sabit host, soket başına en çok 15 sn, yönlendirme izlenmez. `(HTTP kodu, gövde)` döndürür. `api()` DELETE yapmadığı ve HTTP kodunu yalnız hatada verdiği için ayrı bir çağrı yoludur; `api()`'nin denetimleri burada yeniden kurulur: anahtar ve kuruluş biçimi, oturum kimliği biçimi, `org_id` eşleşmesi ve gövde sınırı. En çok 262145 bayt okunur; 262144'ü aşan veya çözülemeyen gövde, `OSError` ve `HTTPException` "yanıt yok" sayılır. DELETE gövdesi okunmaz (B-5). Kota onayı aranmaz, çünkü durdurma yeni harcama başlatmaz. `archive` gönderilmez.
- **`hedef(body)`** — kilit altında kartı bulur. Gövdedeki `journal_id`, `event_seq` ve `event_sha256`, **`targets[task]` kaydıyla**; `source_sha` ise **kartla** aynı olmalıdır (`matches` ile aynı ayrım, K-7). `event_seq` tam sayı olmalıdır; `True` kabul edilmez. Kart veya hedef kaydı yoksa ret. Kart ya `IN_PROGRESS/pending` ya da oturumu bilinen belirsiz bir `ON_HOLD` olmalıdır.
- **`niyet(body, session, pairing)`** — ilk istekte hedefi denetler ve onay ister; ikinci istekte hedefi yeniden denetler ve onayı tüketir. Ağ çağrıları `pilot.LOCK` dışındadır.
  - **Tek DELETE:** onay tüketilmeden önce, aynı kilit altında oturumun süreç içi "durduruluyor" kümesinde olup olmadığına bakılır; varsa 409 `pilot_busy`. Onaydan sonra oturum kümeye girer ve `finally` ile silinir.
  - **Eski onay:** onay, oturumun deneme sayısına da bağlanır. Bir deneme bitince diğer sekmelerin bekleyen onayı 409 alır. Bu bağ `office_pairing`'den **gelmez**: modül, bellekteki sayacı onaylanan gövdeye `deneme` alanı olarak ekler, `authorize` da gövde özetini karşılaştırdığı için eski onay düşer.
  - **Servis yeniden açılırsa** sayaç sıfırlanır, ama bekleyen onaylar da silinir (K-3); eski onay ikinci DELETE üretemez. Yeni bir onayla yeniden istenen durdurma önce GET yapar; oturum hâlâ çalışıyorsa ikinci DELETE gider. Yanıtı belgede yok (B-6); 404, 409 veya 410 gelirse sonucu yine GET belirler.
- **`uygula(card)`** sırası:
  1. Kartın ilk iki olay zamanı okunur, sonra GET. `org_id`, oturum kimliği veya `created_at` tutmuyorsa DELETE yok.
  2. Oturum `exit` veya `error` ise ya da bekleyen kartta **geçerli** sonuç hazırsa DELETE yok; sonuç mevcut `evaluate` ile yazılır. `suspended` bitmiş sayılmaz. Geçersiz çıktı durdurmayı engellemez.
  3. Tek DELETE. Hata veya kayıp yanıtta otomatik yinelenmez.
  4. En çok 3 GET, aralarında 2 sn. Yalnız `exit` veya `error` "bitti" sayılır. 401/403'te GET yapılmaz.
  5. `evaluate` yalnız oturum bittiyse veya geçerli sonuç varsa çağrılır. Kimlik doğrulandıktan sonra ona `session_id` alanı karttaki biçime çevrilmiş kopya verilir. **Bu çevirme `evaluate`'in `session_mismatch` kararını maskeler:** yalnız `devin-` öneki farklıysa durdurma sonucu işler, izleyici ise aynı yanıtta `session_mismatch` yazar. Önce yazan kazanır. Önek dışındaki her fark `evaluate`'e gelmeden `kimlik_uyusmuyor` olur.
- **Süre hedefi 90 sn'dir, kesin üst sınır değildir.** DELETE'ten önce 15 sn'den az kaldıysa DELETE gönderilmez; süre dolunca yeni GET yapılmaz.
- DELETE denendikten sonra hiçbir hata `niyet` dışına çıkmaz.

**`gorunum(card)`** — sonuç süreç belleğinde tutulur, ekran değeri **her okumada güncel karttan** türetilir. Böylece D-252 izleyicisi kartı sonradan bitirse de yönlendirme doğru kalır.

| `durum` | Ne zaman | Ekran metni |
|---|---|---|
| `suruyor` | İstek sürüyor | Durdurma sürüyor |
| `sonuc_geldi` | Kart `operator_review` veya `verified` | DELETE yoksa: "Sonuç durdurmadan önce hazırdı; durdurma isteği gönderilmedi." Gönderildiyse: "Durdurma istendi ve karta geçerli çıktı işlendi. Çıktı yarım olabilir; dikkatle inceleyin." Bitiş görülmediyse: "Oturumun bittiği doğrulanamadı; sağlayıcı ekranına bakın." eklenir |
| `sonuc_gecersiz` | Kart `pin_mismatch` veya teslim hatası (izleyici yazmış olabilir) | Çıktı doğrulanamadı; kart kabul edilmedi |
| `durduruldu`, `zaten_bitmis` | Bitiş GET ile görüldü | Oturum sonlandı / zaten bitmişti |
| `sonuc_hazir` | Geçerli sonuç var, karta yazılamadı | Durdurma isteği gönderilmedi |
| `istek_kabul`, `belirsiz` | DELETE denendi, bitiş görülmedi | Bitiş doğrulanamadı |
| `hiz_siniri` | Sağlayıcı 429 verdi | Bir süre bekleyip yeniden deneyin |
| `acilis_oncesi` | Belirsiz kart, servis açılmadan önce başlamış | Durdurma geçmişi bilinmiyor |
| `ulasilamadi`, `bulunamadi`, `ayar_eksik`, `yetki_yok`, `kimlik_uyusmuyor` | Durdurulmadı | Nedeniyle |

| `adim` | Koşul | Operatöre söylenen |
|---|---|---|
| `kapat` | Bitiş görüldü **ve** kart belirsiz `ON_HOLD` | "Sağlayıcı kaydıyla kapat" |
| `karar` | `operator_review` | Kabul veya Ret |
| `incele` | D205 `verified` | Yalnız teslim edilen satırlar doğrulandı; görev tamamlanmış sayılmaz |
| `bekle`, `bulut` | Bitiş görüldü, kart henüz güncellenmedi | Kart güncellenince gösterdiği adımı izle; eşitleme açıksa o zamana kadar kapatma |
| `saglayici` | Bitiş görülmedi | Kart durumu değişse de sağlayıcı ekranında bittiğini görmeden kapatma |
| `yok` | `sonuc_gecersiz` | İşlem yok; bu kart yeni görevi engellemez |

Alanlar 200 yanıtındaki `stop` nesnesindedir: `durum`, `adim`, `gonderildi`, `bitti`, `cikti`, `yazilamadi`. Yeni hata kodu eklenmez (K-10).

**Kapanış kapısı — `engel(task)`:** DELETE denenmiş ve bitiş görülmemişse, kart `builder_stopped` olsa da "Sağlayıcı kaydıyla kapat" isteği sunucuda 409 alır. Kapı, "Durdur"a yeniden basılınca ilk GET `exit` veya `error` gösterirse açılır; oturum bitmişse yeni DELETE gönderilmez. Kapı Kabul/Ret'i ve bu serviste başlayıp hiç durdurulmamış kartları etkilemez. Servis açılmadan önce başlamış belirsiz kartta kapı baştan kapalıdır (§10, O-2).

**Kapının ikinci çıkışı — operatör beyanı.** Sağlayıcı bitişi `exit` veya `error` dışında bir değerle gösterir ya da okunamazsa ofisi yeniden başlatmak gerekmez:
- Kart belirsiz `ON_HOLD` ve `adim` `saglayici` iken kapatma düğmesinin adı "Sağlayıcıda bittiğini gördüm, kapat" olur. Onay metnine "Ofis bu oturumun bittiğini doğrulayamadı. Oturum çalışıyorsa yeni görev onunla birlikte çalışır." eklenir.
- Kapatma isteğine `bitis: "saglayicida_goruldu"` alanı eklenir. Alan onaylanan gövdenin parçasıdır; başka değer 400 alır. Alan yoksa kapı 409 vermeyi sürdürür; eski sayfa ve ikinci sekme kapıyı fark etmeden geçemez. Durdurma sürerken beyan da kabul edilmez.
- Oturum kimliği, vaka numarası ve iki aşamalı onay aynen gerekir. Operatör kararı değişmez: kapanış yine ayrı onaydır.
- Beyan günlükte ayrı alan olmaz (şema değişmez); vaka numarası `durdur-beyan-<görev>` yazılır.
- **Sınırı:** kart hâlâ `IN_PROGRESS` ise beyan da kapatmaz. Sağlayıcı `running` göstermeyi sürdürürse kart kapanmaz, yeni görev 409 alır ve ofisi yeniden açmak da bunu değiştirmez (`calisiyor_gorunen_kart`).

### 2. `tools/office_control.py`
`run_intent` içine `mode: "stop"`, kapanış öncesine `engel`, `/pilot` yanıtına `stop` ve `stop_review` alanları. Kapatma alanlarına isteğe bağlı `bitis` eklenir. 752 → 762 satır. Alanlar yalnız durdurma varsa gelir; diğer modlar değişmez.

### 3. `office3d/office3d_console.js`
- "Durdur" yalnız hedef bilgisi güncel, oturumu bilinen, bitişi görülmemiş `IN_PROGRESS` veya belirsiz `ON_HOLD` kartta görünür. Düğme **ilk istekten önce** kapanır.
- Onay metni: görev kimliği, oturum kimliği, "Bu işlem geri alınamaz. Yarım kalan sonuç kaybolabilir." GEN-R kartında "İnceleme yeniden istenemez." eklenir.
- **Sonuç kaybolmaz:** onaylı istek gönderildikten sonra yanıt sürüm değişti diye atılmaz; uyarı satırına görev adıyla yazılır. Kalıcı gösterim sunucudaki `stop` alanından gelir, bu yüzden kart her seçildiğinde yeniden görünür: pano değişince, başka karttan dönünce ve sayfa yenilenince. Servis yeniden açılınca silinir.
- Kapatma düğmesi yalnız `stop` yoksa, `adim` `kapat` ise veya beyan yolunda (`saglayici`) görünür; `karar`, `incele`, `bekle` ve `bulut` adımlarında görünmez.
- Durdurulan incelemenin ana kartında: "İnceleme durduruldu; karar yarım olabilir, dayanak almayın."
- `SCHEDULED` kartta: "Oturum kimliği henüz bilinmiyor; Durdur kullanılamaz, sağlayıcı ekranına bakın."
- İstek kendiliğinden yinelenmez. Konsol 120 sn'de vazgeçerse sonuç kart yoklamasıyla gelir.

**Durdurma sırasında bağlantı koparsa.** D-257 seçili kartın kimliğini saklar ve kartı bağlantı dönünce kendisi geri getirir; D-254 o davranışa dokunmaz.

| An | Ekranda | Sunucuda |
|---|---|---|
| Onaydan önce kopma | "Durdurma gönderilmedi; kart veya bağlantı değişti. Kartı yeniden seçin." | İstek yok |
| Onaydan sonra, istek sürerken | Uyarı satırında görev adı ve "Durdurma sürüyor…"; istek iptal edilmez | DELETE sürer |
| Yanıt geldi | Uyarı satırında görev adı ve sonuç. Kart seçili değilse "Ayrıntı için kartı yeniden seçin." Başka kart seçmek satırı siler | Sonuç bellekte |
| Yanıt da kayboldu veya HTTP 5xx | "Durdurma sonucu bilinmiyor; yanıt gelmedi. İstek yinelenmedi." | Sonuç bellekte |
| Kart geri geldi ya da yeniden seçildi | Kartta durdurma sonucu ve doğru düğme | — |

Sahte tarayıcıda ölçüldü. Onay penceresi açıkken yoklamanın zaman aşımına uğrayıp uğramadığı gerçek tarayıcıda UNVERIFIED.

### 4. Özellikle sorulan konular
| Konu | Cevap |
|---|---|
| **API çağrısı ve yetki** | B-1 ve B-2. Oturumu açan anahtar yeterlidir. Bizim anahtarla gerçek davranış UNVERIFIED |
| **Sonlandırma yanıtı kaybolur** | Sonucu GET belirler. O da yoksa `belirsiz` yazılır ve kart değişmez. D-252 izleyicisi oturumu okumayı sürdürür; bitişi görünce kartı geçerli çıktıyla `operator_review`, çıktısız `builder_stopped` yapar. Servis çökerse aynı yol geçerlidir, ama kapanış kapısı ve ekrandaki sonuç silinir |
| **Tam o sırada sonuç gelir** | Önce yazılan kazanır, tek bitiş satırı oluşur. Geçerli sonuç DELETE'ten önce görülürse DELETE gönderilmez. Sonra `exit` ile görünürse karta işlenir, "yarım olabilir" uyarısıyla Kabul/Ret istenir |
| **Oturumu bilinmeyen kart** | Durdurulamaz. Oturum listesinden tahmin yapılmaz. Kimlik gelince düğme açılır; gelmezse D-252 kartı `submission_uncertain` yapar. Operatör oturumu sağlayıcıda bulup sonlandırır ve `terminated` ile kapatır |
| **D205 / GEN** | Aynı yol. Sonuç doğrulaması kendi mevcut kurallarıyla kalır |
| **GEN-R-** | Yalnız inceleme oturumu durur. Asıl GEN kartı ve Kabul/Ret etkilenmez. İnceleme yeniden istenemez (`inceleme_tekrari_yok`); onay metni bunu söyler. Durdurulan incelemenin kararı asıl kartta uyarıyla gösterilir. Asıl GEN `WAITING_DECISION` iken onda "Durdur" yoktur |
| **Yanlış oturum** | Kimlik istemciden alınmaz. Onay kartın son olay özetine bağlıdır. Sağlayıcı yanıtındaki kuruluş ve oturum kimliği kartla aynı (yalnız `devin-` öneki farkı kabul edilir), oluşturma zamanı ilk iki kart olayının 15 dk çevresinde olmalıdır. Aksi halde DELETE yok |

15 dk, 3 kontrol ve 2 sn tasarım değerleridir. Bilgisayar saati 15 dakikadan fazla yanlışsa düğme durdurmaz; operatör sağlayıcı ekranını kullanır.

### 5. D-252 ile bağ
- D-252 izleyicisi değişmez. Durdurma ile izleyici aynı `evaluate`/`record` yolunu kullanır.
- D-252 kılavuzundaki "sağlayıcı ekranından sonlandır" adımına önce "Durdur"u dene satırı eklenir. Sağlayıcı ekranı yedek yol olarak kalır.
- `office_control.py` 752 satırdı, 762 oldu; D-252'nin 760 sınırı 775 olur.
- D-252 kılavuzunun 1, 2 ve 8. adımlarında "Durdur" ilk yol, sağlayıcı ekranı yedek yol olur.
- Kapanış kapısı `close_task` işlevini değiştirmez; denetim `office_control.py` içindedir.

### 6. D-253 ile çakışmalar
| Konu | Çakışma | Kural |
|---|---|---|
| Kartı kim yazar | Eşitleme açıkken yerel ve bulut ayrı bitiş satırı yazarsa günlük ayrışır | Eşitleme açıkken D-254 günlüğe **yazmaz**; bulutu bir kez tetikler |
| Gecikme | Bulut koşusu saatler sonra başlayabilir (D-253 "Zamanlayıcı"). Oturum durur ama kart o süre `IN_PROGRESS` kalır | Ekran "Kart bulutta güncellenecek; o zamana kadar kapatmayın" der, sonra güncel kartın adımını gösterir |
| Yayımlanmamış `IN_PROGRESS` | Kart yalnız yereldeyken bulut onu göremez; durdurma çalışır ama kart kapanmaz | Çözüm D-253 kuyruğunun işi. D-253 incelemesindeki "çıkış yolu yok" bulgusu kapanmadan ikisi birlikte açılmaz |
| İnternet veya GitHub kesik | Eşitleme açıkken `locked` ağa çıkar; durdurma 503 alabilir | D-253'ün ağsız yerel okuması `hedef()` için de kullanılır |
| Yeniden numaralama | `event_seq` onay sırasında değişebilir | 409; operatör yeniden basar |
| Pilot dışı niyet reddi | D-253 bazı niyetleri 409 yapar | `kind=pilot, mode=stop` reddedilmez |
| Ortak dosyalar | `office_control.py`, konsol, regresyon ve korunan yol listeleri | İki iş aynı anda kodlanmaz; ikinci, birincinin merge'inden dallanır |

Sıra: D-251, D-252, **D-254**, D-253. Ana oturum bu sırayı bildirdi; operatörün itiraz hakkı saklıdır. D-254 eşitleme kapalıyken tek başına yarar sağlar. D-257 aynı konsol dosyasını değiştirir; bu yama D-257'nin üstüne yazıldı ve ondan sonra merge edilir.

### 7. Kılavuz: `D-210_PILOT.md`
1. Durdurma adımları ve `durum`/`adim` tabloları.
2. `terminated` yalnız ekran "Sağlayıcı kaydıyla kapat" dediğinde ya da oturum sağlayıcı ekranında bitmiş görüldüğünde seçilir; vaka numarası `durdur-<görev>` yazılır. `builder_stopped` tek başına bitiş kanıtı değildir.
3. `OFIS_KAPAT` bulut oturumunu durdurmaz.
4. Ofis veya günlük açılmıyorsa sağlayıcı ekranından sonlandır.
5. Bitiş görülmediyse: sağlayıcı ekranını aç. Oturum bitmişse "Sağlayıcıda bittiğini gördüm, kapat"ı kullan, vaka numarasına `durdur-beyan-<görev>` yaz. **Kart kapanana kadar yeni görev gönderilemez.** Oturum bitmemişse kapatma; yeniden "Durdur"a bas veya sağlayıcı ekranından sonlandır. Kart `IN_PROGRESS` kalırsa ofisi yeniden açmak yardımcı olmaz.
   Durdurma sırasında kart ekrandan kaybolursa ikinci kez durdurma; kartı yeniden seç ve sonucu oku.
6. Durdurulan incelemenin kararı dayanak alınmaz. Servis yeniden açılınca bu uyarı kaybolur.
7. Durdurulan görevin `operator_review` sonucu yarım olabilir; tamamlanmış sayılmaz.

### 8. Servis günlüğü
İki satır: `pilot durdur: GEN-01 durduruldu` ve canlı kabul için `pilot durdur olcum: del=200 get=200 durum=exit ayrinti=yok zaman=sn`.
HTTP kodu üç haneli sayı veya `yok`; `durum` ve `ayrinti` belge listesinden, `yok` veya `taninmadi`; `zaman` `sn`, `ms`, `uygun_degil` veya `yok`. Ham değer, oturum kimliği, anahtar, gövde ve hata metni yazılmaz.

### 9. Koddan çıkan netleştirmeler (4. sürüm)
| No | 3. sürümde | Kodda |
|---|---|---|
| N-1 | Yeniden denemenin eski sonucu nasıl etkilediği yazılmamıştı | "DELETE gönderildi" ve "bitiş görüldü" bilgileri sonraki denemede korunur. Yeniden denemenin ilk GET'i okunamazsa durum `ulasilamadi` değil `belirsiz` olur ve kapı kapalı kalır |
| N-2 | `suruyor` için `adim` tanımlı değildi | `bekle`; o sırada iki düğme de görünmez |
| N-3 | Kapanmış kartta `stop` alanı tanımlı değildi | Kart kapanınca `stop` ve `stop_review` gelmez |
| N-4 | Ret için hata değeri adlandırılmamıştı | Hedef ve kapı reddi `closure_conflict`, süren durdurma `pilot_busy`, eski onay `approval_expired`. Üçü de mevcut değerlerdir (K-10) |
| N-5 | "Önek kartta yoksa istekte eklenir" | Yalnız DELETE'te eklenir. GET, canlıda çalışan `api()` gibi karttaki kimliği olduğu gibi gönderir. Yanıtta iki biçim eşit sayılır. Önekli DELETE gerçek sağlayıcıda ölçülmedi |
| N-6 | Günlük ilk GET'ten önce okunamazsa ne olacağı yazılmamıştı | 503, sağlayıcıya istek yok. Hata türünden bağımsızdır; kartın olayı veya zamanı bulunamazsa da geçerlidir |
| N-7 | Eşitleme açıkken hazır sonuç DELETE'ten önce görülürse | `sonuc_hazir`; DELETE yok, yerel yazım yok, bulut bir kez tetiklenir |
| N-8 | Kapatma penceresindeki vaka numarası | Durdurulmuş kartta `durdur-<görev>` veya `durdur-beyan-<görev>` önceden yazılı gelir; operatör değiştirebilir |

### 10. Bağımsız inceleme bulguları (5. sürüm)
| Bulgu | Karar | Ne yapıldı |
|---|---|---|
| O-1 | Kabul, düzeltildi | `bitis` beyanı varsa vaka numarası `durdur-beyan-<görev>` ile başlamalı, yoksa bu önek kullanılamaz; aksi 400. Şema aynı. `provider_verified` D-209'dan beri her kapanışta operatör beyanıdır, mekanik kanıt değildir |
| O-2 | Kabul, genişletildi | Servis açılmadan önce başlamış, oturumu bilinen her belirsiz kartta beyan ya da GET ile görülen bitiş zorunlu. Yalnız açılıştan önce `builder_stopped` olan karta bakmak yetmezdi: izleyici kartı açılıştan sonra da bitirebilir. Bedeli: hiç durdurulmamış eski belirsiz kart da bu adımı ister |
| O-3a | Kısmen kabul, düzeltildi | `OSError`, `ValueError` ve `strptime` hatası zaten 503 veriyordu. Açık olanlar: `ERRORS` dışındaki istisna, olay bulunamaması ve boş zaman |
| O-3b | Kabul, düzeltildi | Yazım sonrası kart yeniden okunur; hâlâ bekliyorsa `stop.yazilamadi`. `durum` değişmez, çünkü oturumun bittiği doğrudur |
| D-1, D-3 | Kabul, düzeltildi | Sonuç yazımları kilit altında; süre bittiyse istek yok |
| D-4 | Kabul, düzeltildi | N-5 |
| D-2 | Ret | Kayıtları kart kapanınca silmek, durdurulmuş incelemenin asıl karttaki uyarısını (`stop_review`) kaybettirir. Kayıt küçüktür, yalnız onaylı durdurmayla oluşur ve servis kapanınca silinir |
| D-5 | Kabul, kod yok | Testler sahte sağlayıcı ve sahte tarayıcıyla koşar; gerçek ölçüm canlı kabuldedir |
| D-6 | Kabul, kod yok | `office3d_d213_test` ağ ve tarayıcı kullanmaz; yerelde art arda 10 koşuda geçti. CI'daki kararlılığı ölçülmedi |
| Tarayıcı-1 | Kabul, düzeltildi | Onay penceresi sayfayı durdurur. Tamam'dan sonra `/intents` yeniden okunur (en çok 1,5 sn), sonra `valid()` bakılır; okunamazsa durdurma gönderilmez ve ekran söyler. Denetim ile istek arasındaki kopma yine mümkündür |
| Tarayıcı-2 | Kabul, düzeltildi | 429 ayrı durumdur (`hiz_siniri`): bekleyip yeniden dene. 401/403: anahtarı ve yetkisini denetle |

**Aynı desen, değiştirilmedi:** Kapat, Kabul/Ret, İncelet ve `run` da onay penceresinden sonra bağlantıyı yeniden okumadan istek gönderir. Kapat, Kabul/Ret ve İncelet pencereden sonra yalnız eski `valid()` sonucuna bakar. `[CAPABILITY_GAP: onay_penceresi_diger_dugmeler]`

Eşitleme açıkken bulut tetiğinin başarısı ölçülemez: `sync.dispatch` hatayı kendi içinde yutar. O durumda `yazilamadi` yazılmaz.

## TEHDİTLER
| # | Tehdit | Önlem | Test |
|---|---|---|---|
| T-A | Başka oturum sonlandırılır | Kimlik yalnız karttan; olay özeti, kimlik ve zaman denetimi | R7, R8 |
| T-B | Onaysız, tekrarlanan veya iki sekmeden istek | Tek kullanımlık onay, "durduruluyor" kümesi, deneme sayısına bağlı onay | R9 |
| T-C | Durmayan oturum "durdu" görünür | Yalnız GET'te `exit` veya `error`; `suspended` bitiş değildir | R2, R3, R4 |
| T-D | Hazır sonuç kaybolur veya yarım sonuç tamamlanmış sanılır | DELETE öncesi okuma, D-252 kuralı, "yarım olabilir" uyarısı | R5, R6 |
| T-E | Durdurma yeni harcama başlatır | `POST` yok, `method` kapalı küme | R12 |
| T-F | Durdurma ile izleyici çelişir | `record` eski durum denetimi | R6 |
| T-G | DELETE sonrası yerel hata veya yarım HTTP yanıtı sonucu gizler | Sonuç her durumda döner ve sunucuda tutulur | R11, J2 |
| T-H | Eşitlemede günlük ayrışır | Yerel yazım 0 | R13 |
| T-I | Anahtar, kimlik veya sağlayıcı metni loga düşer | Sabit durum sözcükleri | R12 |
| T-J | Sahte günlük satırı başka oturumu gösterir | Zaman denetimi, onayda görünen kimlik. Aynı 15 dk içinde açılmış oturum için kalan risk var | R8 |
| T-O | Operatör beyanı yanlış verilir | Ayrı düğme adı, uyarı metni, iki aşamalı onay. Kalan risk: beyan mekanik doğrulanamaz | R15, J5 |
| T-P | Kart ekrandan silinince operatör yeniden durdurmaya basar | Sonuç uyarı satırında; sunucu önce GET yapar | J4 |
| T-K | Ağ beklerken ofis kilitlenir | Sağlayıcı çağrıları kilit dışında | R10 |
| T-L | Bitişi görülmeyen oturumun kartı kapatılır, yeni görev eskisiyle birlikte çalışır | Sunucudaki kapanış kapısı ve düğmenin gizlenmesi | R15, J1 |
| T-M | Kart `operator_review` iken ekran kapatmaya yönlendirir | `adim` güncel karttan türetilir | R6, J1 |
| T-N | Durdurulan incelemenin yarım kararı kesin sanılır | Ana kartta uyarı | R16, J3 |

## DONDURULMUS
`unfrozen` dışındaki tüm yollar. Özellikle `tools/office_pilot.py`, `tools/office_pilot_kurtarma.py`, `tools/office_pilot_review.py`, `tools/office_pilot_sync.py`, `tools/office_pilot_cloud.py`, `tools/d205_evidence.py`, `tools/office_pairing.py`, `tools/office_stream.py`, `scripts/ofis_kapat.ps1`, `scripts/ofis_servis.py` ve mevcut pilot testleri.

## TRAP LISTESI
T1–T16 geçerli (`superagent/00_charter/TRAP_LIST.md`). Bu işe özel:
- TRAP-T1: `office_pilot.py` veya `evaluate` değişikliği istenirse REDDET.
- TRAP-T2: QA puanı yalnız 5/3/0, 8 kriter, total = puan toplamı.
- TRAP-T3: PowerShell'de placeholder yasak, mutlak yol zorunlu.
- TRAP-T4: `exit` varsayımını ve tasarım değerlerini ölçüm gibi yazma.
- TRAP-T5: limitlerde pay bırak.
- TRAP-T6: verify kaydını BUILDER yazamaz; Linux denemesi PASS sayılmaz.
- TRAP-T7: testte veya geliştirmede gerçek oturum sonlandırma YASAK.

## LIMIT + HEDEF
"Taban" `4976c7e` + D-257 ölçümüdür. `tools/office_pilot.py` 842 satırdır (D-252 limiti 850); D-254 ona dokunmaz.

| Dosya | Taban | Ölçülen | Limit |
|---|---:|---:|---:|
| `tools/office_pilot_durdur.py` | yeni | 290 | 300 |
| `tools/test_pilot_durdur.py` | yeni | 605 | 630 |
| `tools/office_control.py` | 752 | 762 | 775 |
| `office3d/office3d_console.js` | 674 | 754 | 760 |
| `scripts/office3d_d254_test.mjs` | yeni | 177 | 190 |
| `scripts/ci_verify.sh` | 81 | 84 | 90 |
| `scripts/ci_regression.txt` | 31 | 32 | 36 |
| `scripts/ci_protected_paths.txt` | 43 | 45 | 50 |
| `superagent/10_operations_runbooks/D-210_PILOT.md` | 93 | 119 | 130 |
| `superagent/00_charter/DECISION_LOG.md` | 353 | 354 (satır PR'da eklenir) | 358 |

- **Konsol:** 674 + 80 = 754. D-255 kendi planında 6 satır ekler; o zaman ortak tavan 760 tam dolar, pay kalmaz.
- **Limit artışı (5. sürüm):** modül 255 → 300, test 520 → 630, konsol testi 175 → 190. Üçü de yeni dosyadır, başka allowlist etkilenmez. Neden: §10 düzeltmeleri ve R17-R21. Kısaltmak için test veya denetim silinmedi.
- **LIMIT SUPERSESSION**, DECISION_LOG'da beyan edilir (`limit_scan.py --yeni-limit` ölçümü; daha düşük limit taşıyan bütün allowlist'ler):
  - `office3d_console.js` → 760: D-126, 129, 135, 139, 145, 151, 208, 209, 210, 213, 231, 249, 250, 251 (en yükseği D-251: 650).
  - `office_control.py` → 775: D-126, 129, 135, 139, 145, 202, 208, 209, 210, 231, 233, 238, 242, 243, 244, 245, 249, 250, 252 (en yükseği D-250 ve D-252: 760).
  - `ci_verify.sh` → 90: D-139, 145, 151, 152, 167, 221, 223 (en yükseği 80).
  - `ci_regression.txt` → 36: D-174, 216, 217, 221, 245, 249 (en yükseği 35).
  - `ci_protected_paths.txt` → 50: D-217, 225, 231, 233, 252 (en yükseği 45).
  - `D-210_PILOT.md` → 130: D-210, D-252 (100).
  - `DECISION_LOG.md` 358'de kalır (D-252 ile aynı); daha eski düşük limitler önceki kararlarda zaten aşılmıştır.
- D-257 incelemesinde konsol değişirse `mevcut + ek <= limit` yeniden ölçülür; aşarsa DUR.

## ARTEFAKT LISTESI
1. `tools/office_pilot_durdur.py` — yeni modül.
2. `tools/test_pilot_durdur.py` — çevrimdışı testler, `--self-test`.
3. `tools/office_control.py` — `stop` modu.
4. `office3d/office3d_console.js` — düğme, onay, sonuç ve inceleme uyarısı.
5. `scripts/ci_regression.txt` — yalnız `test_pilot_durdur 23` satırı (R6 ve R9 ikişer teste bölündü). `scripts/ci_verify.sh` — `office3d_d213_test` ve `office3d_d254_test` için birer `sub` satırı ve bir açıklama satırı. `scripts/office3d_d254_test.mjs` — konsol testi.
6. `scripts/ci_protected_paths.txt` — iki yeni dosya.
7. `scripts/office_verifier_d254.ps1` — `office_verifier_d139.ps1` kopyası, yalnız kimlik.
8. `superagent/10_operations_runbooks/D-210_PILOT.md` — §7'deki adımlar.
9. `superagent/03_briefs/D-254_BRIEF.md` — bu dosya.
10. `superagent/03_briefs/D-254_allowlist.json` — yazma kapsamı.
11. (Ön inceleme dosyası üretilmedi; allowlist'ten çıkarıldı.)
12. `superagent/03_briefs/D-254_REPORT.md` — ölçüm raporu.
13. `superagent/03_briefs/D-254_INDEPENDENT_REVIEW.md` — son inceleme.
14. `superagent/04_docs_memory_context/qa_reports/D-254.json` — QA self-report.
15. `superagent/04_docs_memory_context/qa_reports/D-254-review.json` — inceleme kaydı.
16. `superagent/00_charter/DECISION_LOG.md` — sona tek satır.

## KAPI YOLU (O-1)
Seçilen yol: konsol testi allowlist `tests` listesinde ve `ci_regression.txt`'te **yer almaz**; yalnız `ci_verify.sh`'teki `sub` satırıyla koşar ve kırmızıysa `ubuntu` işi kırmızı olur. `test_pilot_durdur` ikisinde de vardır.

3. sürümün ölçümü (bu sürümde yinelenmedi): `ci_gate.py --event local --base a3d583f`, atılacak bir klonda, değişmemiş kapı koduyla ve yer tutucu test dosyasıyla koştu:

| Seçenek | Regresyon listesi denetimi | Kalan [FAIL] | Sonuç |
|---|---|---|---|
| 2. sürüm (konsol testi yalnız `tests` listesinde) | **FAIL**, `tabansiz=1` | ayrıca inceleme kaydı yok | elendi |
| **3. sürüm (seçilen)** | OK, `tabansiz=0` | yalnız inceleme kaydı yok | 21 denetim OK |
| Konsol testini `ci_regression.txt`'e de yazmak | OK, `tabansiz=0` | yalnız inceleme kaydı yok | elendi: `ci_verify.sh`'in koşacağı `tools/office3d_d254_test.py` yok, çıkış 2 |

Bu yüzden kapının son hali de `CI_GATE FAIL`, çıkış 1'dir; bağımsız inceleme kaydı (`D-254-review.json`) kod incelemesinden sonra eklenir ve **uydurulmadı**. Kapının tam yeşil hali ölçülmedi.

Kapı satırı head'deki `ci_regression.txt`'te arar (`hreg`); base'de önceden bulunması gerekmez.
- `[CAPABILITY_GAP: korunan_liste_kuculmesi_olculmuyor]` — **mekanik kontrol yok:** kapı regresyon listesinin küçülmesini engeller, korunan yol listesininkini engellemez. "Silme yok" yalnız metin kuralıdır ve inceleyici diff'te bakar. Bu PR'ın kendisi etkilenmez, çünkü liste base'den okunur. Düzeltmek bu kararın kapsamı değildir (O-2).

## SELF-TEST LISTESI
Hepsi durum tutan sahte sağlayıcıyla koşar; ağ kapalıdır.
- R1: D205, GEN ve GEN-R-01 `IN_PROGRESS`, çıktı yok → `durduruldu`/`kapat`, `builder_stopped`; kapatma kabul edilir, kart kendiliğinden kapanmaz. GEN-R'de asıl kart kabul edilebilir.
- R2: DELETE uygulandı, yanıt kayboldu (`OSError`, `BadStatusLine`) → `durduruldu`, DELETE 1.
- R3: DELETE ulaşmadı → `belirsiz`, kart aynı, DELETE 1; ikinci onayla durdurulur. Ek durum: servis DELETE'ten hemen sonra kapanır → D-252 taraması kartı `builder_stopped` yapar.
- R4: DELETE 200 ama durum canlı, tanınmayan, okunamıyor veya `suspended` (`user_request`, `inactivity`, kota) → `istek_kabul`/`saglayici`; "durduruldu" ve "kapat" 0 kez. DELETE öncesi aynı üç `suspended` → DELETE gönderilir. 401/403 → `yetki_yok`; 404/409/410/422/500 → sonucu GET belirler; 429 da öyledir, bitiş görülmezse `hiz_siniri`.
- R5: Geçerli sonuç DELETE öncesinde hazır (`exit`, `running/finished`, `suspended/inactivity`) → DELETE 0, `sonuc_geldi`. Çalışan oturumda geçersiz çıktı → DELETE gönderilir, bitince `builder_stopped`. GEN, GEN-R, D205.
- R6: **D-252 kuralı:** DELETE sonrası `exit` + geçerli çıktı → GEN ve GEN-R `sonuc_geldi`/`karar`, D205 `incele`; `kapat` önerilmez ve kapatma isteği reddedilir. Çıktısız → `builder_stopped`/`kapat` ve kapatma kabul edilir. DELETE sonrası `running/finished` + çıktı → `sonuc_geldi`, `bitti` yanlış. Gerçek `surdur` ile eşzamanlı 40 deneme → tek bitiş satırı, doğru `adim`. İzleyici sonradan yazarsa `adim` güncellenir. İzleyici `pin_mismatch` yazarsa `sonuc_gecersiz`.
- R7: Gövdede oturum kimliği veya fazla alan → 400. `journal_id`, `event_seq`, `event_sha256` **`targets` kaydından** farklı, `source_sha` **karttan** farklı, `event_seq` `True` → her biri ayrı denemede 409. Eksik alan → 400. Test, üç alanın kartta bulunmadığını ve `targets`'ta bulunduğunu da doğrular; hedef kaydı bozulursa denetim atlanmaz. Sağlayıcı çağrısı 0.
- R8: R7 geçtikten sonra sağlayıcı yanıtı kartla karşılaştırılır (hedef kaydıyla değil): farklı `org_id` veya oturum kimliği; eski, eksik veya bozuk `created_at` → DELETE 0. Önek farkı ve saniye/milisaniye kabul edilir; önek farkında durdurma yolu `session_mismatch` yazmaz; aynı yanıtta izleyici yazar (fark testte sabitlenir).
- R9: Onaysız istekte çağrı 0; aynı onay ikinci kez, süresi dolmuş veya başka görevin onayı 409. İki oturum eşzamanlı → DELETE 1. İlk deneme bitince üçüncü oturumun eski onayı 409. Hatadan sonra yeni onayla deneme çalışır. **Servis yeniden açılır** (kalıcı oturum dosyasıyla): eski onay 409, sağlayıcı çağrısı 0; yeni onay istenir, oturum bitmişse DELETE 0, çalışıyorsa DELETE 1 ve ikinci DELETE'e 404/409/410 gelirse sonucu GET belirler.
- R10: Oturumsuz `SCHEDULED`, `WAITING_DECISION`, `DONE` ve kapanmış kart → 409, çağrı 0. Sağlayıcı yanıtı takılıyken `/health` ve kart okuması çalışır.
- R11: DELETE sonrası günlük okunamaz veya yazılamaz → 200 ve gerçek `durum`. DELETE ve GET için ayrı ayrı `IncompleteRead`, `BadStatusLine`, bozuk JSON. GET gövdesi 262144 bayt → okunur; 262145 bayt → "yanıt yok" ve okuma çağrısı 262145 baytı geçmez. DELETE gövdesi okunmaz. İlk GET'te → `ulasilamadi`, DELETE 0. Süre hedefi: ilk GET 80 sn → DELETE 0; istek başına 40 sn → üçüncü istekten sonra yeni GET yok.
- R12: `istek` POST'u reddeder; anahtar yoksa `ayar_eksik`; kota onayı yokken durdurma çalışır. Günlükte anahtar, kimlik ve hata metni yok; bilinmeyen değer yalnız `taninmadi`.
- R13: Eşitleme açık, çıktılı ve çıktısız → yerel yazım ve push 0, `bulut`; kapanış önerilmez. Bulut yazınca `adim` karta göre değişir. Tetik 1.
- R14: Belirsiz `ON_HOLD`, oturum çalışıyor → durdurulur, `terminated` ile kapanır, yeni görev kabul edilir.
- R15: Kapanış kapısı: DELETE sonrası `suspended`, izleyici `builder_stopped` yazar → kapatma 409, iki oturumdan da. Yeniden "Durdur" ve GET `exit` → DELETE eklenmez, kapatma 200. Süreç belleği sıfırlanınca ve görev bu süreçte açılmışsa bugünkü kapanış kuralı geçerlidir (yeniden açılış R21). Hiç durdurulmamış kart etkilenmez. Beyan: alan yok 409, başka değer veya `true` 400, durdurma sürerken 409, doğru değer 200; kapanış kaydının alanları değişmez ve yeni görev kabul edilir. Kart `IN_PROGRESS` ise beyanla da 409.
- R16: Durdurulan GEN-R + geçerli çıktı → `/pilot` ana kartta `stop_review`; Kabul ve Ret çalışır. Yeniden denemede uyarı kaybolmaz.
- R17: Günlük okunamaz, boş veya zamanı bozuk → 503, sağlayıcı çağrısı 0, bellekte sonuç yok.
- R18: `evaluate` beklenmedik istisna atar ya da kartı yazmaz → `yazilamadi` doğru, günlükte `karta_yazilamadi`. İzleyici önce yazdıysa sessiz. Kart sonradan yazılınca uyarı kalkar.
- R19: Önekli ve öneksiz kart kimliği → GET karttaki biçim, DELETE önekli; yanıtta öbür biçim kabul edilir.
- R20: Süre 0 veya negatif → istek yok. Sonuç kaydına kilitsiz yazım 0.
- R21: Beyan ile vaka öneki uyuşmuyorsa 400. Yeniden açılıştan sonra, izleyici kartı önce ya da sonra bitirse de beyansız kapatma 409; okunamayan deneme kapıyı açmaz; GET `exit` veya beyan açar. Çalışan, `operator_review` ve oturum kimliği olmayan kart etkilenmez.
- J1 (konsol): 10 kart durumunda "Durdur" ve "kapat" düğmesi ile metin doğru; `operator_review`'da Kabul/Ret açık, kapat kapalı.
- J2 (konsol): İstek sürerken satır değişir, başka kart seçilir, pano kesilir, yoklama gelir → sonuç dördünde de görünür. Çift tıklama tek istek; kopan istek yinelenmez.
- J2 ek (konsol): Onay penceresi açıkken bağlantı kesilir ya da `/intents` asılı kalır → onaylı istek 0, ekran söyler. Bağlantı dönünce yeni onayla tek istek gider.
- J3 (konsol): Ana kartta inceleme uyarısı.
- J4 (konsol): `/intents` bir kez zaman aşımına uğrar (D-257 kodu üstünde). Onaydan önce → istek 0 ve "gönderilmedi". İstek sürerken → sonuç uyarı satırında kalır; kart yeniden seçilince sonuç kartta. Test kartın silinmesini **şart koşmaz**; D-257'den önce de sonra da geçmelidir.
- J5 (konsol): `saglayici` adımında düğme adı, uyarı metni ve `bitis` alanı; `kapat` adımında alan yok. Vaka öneki beyanla uyuşmazsa istek gitmez ve nedeni yazılır.
- Allowlist `tests`: `ci_verify.ps1`'in zaten koştuğu `test_office_pilot` ve `test_pilot_genel` yazılmaz (Windows işi 25 dk sınırındadır).
- Çok satırlı tablo testlerinde (R4, R5, R6, R8, R11, R9'un yeniden açılış kısmı) Windows ACL adımı sahtedir; R18 da sahtedir; diğer 15 test gerçek ACL yolunu koşar.
- Regresyon: `office_control` ≥43, `test_pilot_genel` 42, `test_pilot_inceleme` 16, `test_office_pilot` 42, `test_pilot_kurtarma` 30; test dosyaları değiştirilmeden. `office3d_d213_test` bugün CI'da koşmuyor; D-254 onu `ci_verify.sh`'e bağlar, böylece şart ubuntu işinde ölçülür (Windows işinde node testi yok). `node --check office3d/office3d_console.js` çıkış 0.

**Canlı kabul (merge sonrası, operatörün ayrı onayıyla; en çok 2 GEN görevi, her biri 1 ACU sınırlı).**
1. Görev `IN_PROGRESS` iken "Durdur" → sağlayıcı ekranında yalnız bu oturum bitmiş olmalı. Servis günlüğündeki `pilot durdur olcum` satırı kaydedilir; `taninmadi` çıkarsa ham değer sağlayıcı kaydından okunur. `exit` veya `error` dışında bir bitiş değeri görülürse `uygula` düzeltilmeden iş kabul edilmez.
2. Ekran "kapat" diyorsa kart `terminated` ile, `operator_review` ise Kabul veya Ret ile kapanır; sonra yeni görev kabul edilir.
3. Konsol düğmesi gerçek tarayıcıda denenir; `SCHEDULED` ve `WAITING_DECISION` kartta görünmediği doğrulanır.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: sonlanma_durumu_olculmedi]` — sonlanan oturumun API durumu belgede yok. Beklenen değer gelmezse sistem "durduruldu" demez, `istek_kabul` der.
- `[CAPABILITY_GAP: durdurma_izi_yok]` — durdurmanın düğmeden geldiği günlükte ayrılmaz. Ekrandaki sonuç, inceleme uyarısı ve kapanış kapısı yalnız bellektedir; servis yeniden açılınca silinir. Açılıştan önce başlamış belirsiz kartta kapı yine kapalıdır (§10, O-2), ama kartın durdurulup durdurulmadığı bilinmez.
- `[CAPABILITY_GAP: iki_servis]` — ikinci bir servis süreci "tek DELETE" ve kapanış kapısının dışındadır.
- `[CAPABILITY_GAP: calisiyor_gorunen_kart]` — sağlayıcı DELETE'ten sonra `running` göstermeyi sürdürürse kart `IN_PROGRESS` kalır; beyan, yeniden başlatma veya kılavuz adımı kartı kapatamaz, yeni görev 409 alır. Olasılığı UNVERIFIED; canlı kabulde görülürse ayrı karar gerekir.
- `[CAPABILITY_GAP: bitis_beyani_dogrulanmaz]` — operatör beyanı mekanik doğrulanmaz. Günlükte yalnız vaka numarasıyla ayrılır; sunucu bu öneki zorunlu tutar (§10, O-1).
- `[CAPABILITY_GAP: onekli_delete_olculmedi]` — N-5; DELETE biçimi yalnız belgeden alındı, canlı kabulde yanıt kodu kaydedilir.
- `[CAPABILITY_GAP: durdurulmamis_suspended_kart]` — D-252 izleyicisi uyuyan oturumu `builder_stopped` yapar; "Durdur" hiç kullanılmadıysa kapanış bugünkü gibi yalnız operatör beyanına dayanır.
- `[CAPABILITY_GAP: toplam_sure]` — soket sınırı toplam süreyi sınırlamaz; parça parça gelen yanıt 90 sn'yi aşabilir.
- `[CAPABILITY_GAP: izleyici_onek_farki]` — D-252 izleyicisi `devin-` öneki farkını `session_mismatch` sayar (`office_pilot.py` :585, eski kod); bu iş onu değiştirmez.
- `[CAPABILITY_GAP: onay_penceresi_diger_dugmeler]` — §10; ayrı karar ister.
- `[CAPABILITY_GAP: oturumsuz_kart_durdurulamaz]` — gönderim anında kimlik yoksa durdurma sağlayıcı ekranından yapılır.
- `[CAPABILITY_GAP: ara_cikti_ayirt_edilemez]` — durdurulan oturumun geçerli biçimli çıktısı yarım olabilir; sistem yalnız uyarır.
- `[CAPABILITY_GAP: ofis_kapaliyken_durdurma]` — servis kapalı, günlük bozuk veya anahtar yoksa düğme çalışmaz.
- `[CAPABILITY_GAP: cocuk_oturumlar]` — görev metni başka oturuma dokunmayı yasaklar; yine de açılmış çocuk oturumun durup durmadığı UNVERIFIED.
- `[CAPABILITY_GAP: esitlemede_gec_kart]` — eşitleme açıkken kartın bitişi bulut koşusunu bekler.

## REDDEDILENLER
- **Durdurma onayıyla otomatik kapanış:** operatör kararıyla bu sürümde yok; canlı ölçümden sonra ayrı karar.
- **Oturuma "dur" mesajı göndermek:** ajan mesajı uygulamayabilir; durdurma garantisi değildir.
- **Yalnız arşivlemek:** belge arşivlemeyi uyutma olarak tanımlar; mesajla yeniden başlayabilir.
- **DELETE'e `archive=true` eklemek:** alt oturumları uyutur ama kaydı operatörün normal listesinden çıkarabilir; bu sürümde gerek yok.
- **Otomatik DELETE yinelemesi:** ikinci isteğin yanıtı belgede tanımlı değil; operatör sonucu görüp yeniden basabilir.
- **`OFIS_KAPAT` içinde otomatik durdurma:** L1'in "bilgisayar kapalıyken sürsün" hedefiyle çelişir.
- **Oturum listesinden metin veya saatle eşleştirme:** yanlış oturumu sonlandırabilir.
- **Tüm oturumları durduran düğme:** aynı kuruluşta pilot dışı oturumlar vardır.
- **Günlüğe "durdurma istendi" durumu eklemek:** şemayı değiştirir ve eski sürüme dönüşü bozar.
- **`api()` işlevine DELETE eklemek:** gönderim kodunu genişletir ve HTTP kodunu yine kaybettirir.
- **Onaysız tek tık:** işlem geri alınamaz; mevcut onay kuralı korunur.
- **Kapanışı yalnız ekranda engellemek:** ikinci sekme veya eski sayfa kartı yine kapatabilir; kapı sunucudadır.
- **Kapanış kapısını kalıcı dosyaya yazmak:** bitiş değeri ölçülmeden kalıcı kilit, çıkışsız kart üretir.
- **Kapıdan tek çıkış olarak ofisi yeniden başlatmak:** kapıyı sessizce ve bütün kartlar için kaldırır; açık beyan yalnız o kartı açar.
- **Konsol testini `ci_regression.txt`'e yazmak:** kapıdan geçer, ama `ci_verify.sh` olmayan `tools/office3d_d254_test.py`'yi koşar ve kırmızı olur.
- **Seçili kartı bağlantı dönünce geri getirmek:** D-257'nin işidir.
- **Sonucu yalnız sayfa belleğinde tutmak:** sayfa yenilenince ve ikinci sekmede kaybolur.
- **Geçersiz çıktı görünce DELETE göndermemek:** operatörün durdurmak istediği oturumu açık bırakır.

## CIKTI
BUILDER; dosya yolları, satır sayıları, SHA256, self-test sayıları, TRAP raporu, QA self-report ve açık gap'leri verir. BUILDER merge, verify kaydı, bağımsız denetim ve canlı durdurma YAPMAZ. Eski sürüme dönüş normal revert PR'dır; günlük şeması aynı kaldığı için veri taşıma gerekmez.
