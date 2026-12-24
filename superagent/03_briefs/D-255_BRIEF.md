# D-255 — kartta "Çalışma durumu" bölümü (L6)

> **3. sürüm · kodla birlikte.** Taban `master` @ `a0370d30db274c24d509c0ef4bef2a92e7332cbe` + `taban-D257-D254.patch` (D-257 ve D-254, eki dahil; ikisi de merge edilmedi).
> **[ÖLÇÜLDÜ]** = bu tabanda, Linux, sahte sağlayıcı. CI kanıtı değildir. **[ÇIKARIM]** = kod okuması.

## KARAR ID
D-255 · Pilot kartında çalışma durumu.

## ROL
ARCHITECT: bu belge. BUILDER: kod yama olarak yazıldı; merge sırası D-257, D-254, D-255. VERIFIER: GitHub Actions. COMMITTER: operatör. Korunan yol: bağımsız FULL_SECURE inceleme zorunlu.

## HEDEF
Operatör servis günlüğünü açmadan seçili kartta şunları görür: görev ne kadardır sürüyor, sağlayıcı en son ne zaman başarıyla okundu, okuma sürüyor mu, kart neden bekliyor. Bölüm yalnız bilgi verir; karta yazmaz, karar vermez, yeni ağ çağrısı ve ACU harcaması yapmaz.

## KANIT
| No | Bulgu | Kaynak (taban) |
|---|---|---|
| K1 | Bütün yerel toplayıcı okumaları tek işlevden geçer: canlı gönderim `_izle` → `_surdur` → `surdur`; açılıştaki kart `baslat` → `bekci` → `tara` → `surdur` | `office_pilot.py:753-761`; `office_pilot_kurtarma.py:40-52,117-132,143-164` |
| K2 | Sağlayıcı yalnız `fetch(session=sid)` ile okunur | `office_pilot_kurtarma.py:74` |
| K3 | Hata sınıfları D-252'de hazır: ağ, `red`, `yetki`, `yok`, `hiz`, `bozuk`, `ayar` | `sinif` :31-37, `KOD` :15 |
| K4 | `yetki` ve `hiz` sınıfında iki okuma arası 300 sn'ye çıkar; tarama aralığı da 300 sn'dir | `SINIR` :14, `_dongu` :86-95, `TUR` :11 |
| K5 | `main()` `baslat()`'ı argümansız çağırır; D-252 testi (R12) argümansız sahte `baslat` kullanır | `office_control.py:755`; `test_pilot_kurtarma.py:55` |
| K6 | Kart yanıtı kart, bağ ve D-254 `stop`/`stop_review` alanlarını taşır; süre ve okuma bilgisi yok | `office_control.py:482`; `office_pilot_durdur.py:237-244` |
| K7 | Bağ, son günlük satırının sıra numarası ve SHA256 değeridir | `office_pilot.py:356` |
| K8 | Windows günlük kilidi veri bölgesinin çok ötesindeki tek bayttadır; kilitsiz okuma engellenmez [ÇIKARIM] | `office_pilot.py:148` |
| K9 | Konsol kartı 5 sn'de bir okur, metni `textContent` ile basar | `office3d_console.js:752` (yoklama), `:325-391` (`showPilot`), `:386` |

### Ölçüm sonucu
Test, hata enjeksiyonu ve tarayıcı sonuçları `D-255_REPORT.md`'dedir.

## v2 → v3 FARKLARI
| Konu | v2 | v3 |
|---|---|---|
| Durdurma sırasındaki metin | Düşünülmemişti | Durdurma sürerken "Durdurma sürüyor; ofisi kapatmayın" yazar; "OFIS_KAPAT" önerisi çıkmaz. Durdurma istendi veya bitiş görüldüyse "çalışıyor" yerine "Durdurma satırına bakın" |
| Bölümün yeri | Durdurma satırından sonra | Önce; D-254'ün sonraki adım metni düğmelerin yanında kalır |
| Neden metinleri | "Oturum durdu, sonuç karta alınamadı" | "Çalışma durdu…"; `builder_stopped` oturum bitişinin kanıtı değildir (D-254) |
| Konsola eklenen | 2 satır | 1 satır |
| Gönderilmeyen satırlar | — | `SCHEDULED` kartta D-254'ün kimlik satırı ayrı kalır, tekrarlanmaz |
| Limitler | Tahmin | Ölçüldü, aşağıda |

`acilis_oncesi` (D-254) ile çelişme yok: yalnız belirsiz `ON_HOLD` kartta çıkar; D-255 aynı kartta yalnız bekleme nedenini yazar, oturumun bittiğini söylemez.

## v1 → v2 FARKLARI
| İnceleme bulgusu | Sonuç |
|---|---|
| Y-1 bağlanma noktası yok | `izle()` artık `surdur` içinde tek noktada. `main()`, `submit`, `_gonder` ve `office_pilot.py` **değişmez** |
| O-1 erken "yeniden açın" | `SCHEDULED` kartta "Gönderim sonucu bekleniyor"; sessizlik en yeni olaydan sayılır |
| O-2 biten kartta uyarı | Okuma satırları yalnız `IN_PROGRESS/pending` kartta |
| O-3 hata varken "okuyor" | Son deneme hatalıysa hata metni gösterilir |
| O-4 durmuş oturum "çalışıyor" | Yalnız `status_detail` boş veya `working` iken "çalışıyor" |
| O-5 limitler | Yeniden ölçüldü, aşağıda |
| D-1 güvenlik duvarı | Sınıflandırma D-252'nin `sinif` işlevine bırakıldı; ikinci liste yok |
| D-2 `builder_stopped` metni | "Çalışma durdu, sonuç karta alınamadı" |
| D-3 günlük okuma çelişkisi | `izle` yalnız bellek; `satirlar` günlüğü kilitsiz salt okur |
| D-4 D-253 alanları | Kapsamdan çıktı; eşitleme açıkken tek sabit satır |
| "7 dakika" notu | 120 sn'de "gecikti", 420 sn'de "durdu" |

D-252'ye bu iş için eklenen `baslat(fetch=None)` parametresi kullanılmaz: `main()`'den sarmalamak hem K5'teki donuk testi kırar hem canlı gönderimi kapsamaz.

## TASARIM

### 1. `tools/office_pilot_durum.py` (yeni)
- **`izle(sid, fetch, sinif)`** okuma işlevini sarar; oturum başına başlama, son deneme, son başarı, hata sınıfı ve sabit listeden durum tutar. Sonuç ve istisna aynen geçer. Kendi hatasını yutar.
- **`satirlar(card, target, stop)`** en çok 4 sabit Türkçe satır döndürür; istisna yükseltmez, hata olursa "Çalışma durumu okunamadı" der.
- En çok 64 oturum tutulur. Ağ, yazma, `pilot.LOCK` ve PowerShell yok.

### 2. Bağlama
- `office_pilot_kurtarma.py` `surdur`: `_dongu`'ya `fetch` yerine `_izlenen(sid, fetch)` verilir. Modül yüklenemezse `fetch` aynen döner; **toplama hiçbir koşulda durmaz.**
- `office_control.py` `/pilot`: yalnız kart bulunduğunda `calisma` alanı; aynı yanıtta hesaplanan `stop` satır metnine verilir. Modül yüklenemezse alan çıkmaz, kart yine gelir. `detail` ve `review` yanıtları değişmez.
- Konsol `showPilot`: bir satır. Alan dizi değilse bölüm çıkmaz; `calisma` hiçbir isteğe geri gönderilmez ve düğme görünürlüğünü etkilemez.

### 3. Satırlar
| Kart | Satırlar |
|---|---|
| Hepsi | `Süre` — ilk satırdan şimdiye, bitmişse sonuç satırına kadar. Son satırın SHA'sı bağla tutmazsa veya süre negatifse "bilinmiyor" |
| `SCHEDULED` | Gönderim sonucu bekleniyor |
| `IN_PROGRESS` | `Son başarılı okuma` + `Durum` |
| Diğer | `Durum` — neden sözlüğü; bilinmeyen kod "Bilinmeyen durum" |
| Bekleyen, 60 dk üstü | Beklenenden uzun sürüyor; sağlayıcı ekranına bakın |

`IN_PROGRESS` kartında sessizlik: servis açılışı, izlemenin başlaması ve son denemeden **en yenisinden** sayılır; hiç deneme yoksa kartın son satırı da hesaba katılır.

| Sessizlik | Metin |
|---|---|
| ≤120 sn | Görev açılıyor / çalışıyor / sürdürülüyor, "Oturum yanıt verdi, sonuç işleniyor", hata metni ya da "İlk okuma bekleniyor" |
| 121-420 sn | "Okuma gecikti; ofis kendisi yeniden dener". Son hata `yetki` veya `hiz` ise o hatanın metni kalır |
| >420 sn | "Okuma durdu; OFIS_KAPAT, sonra OFIS_AC" |
| >420 sn, durdurma istendi veya bitiş görüldü | "Okuma durdu; önce Durdurma satırına bakın" |

Durdurma sürüyorsa bu tablo yerine "Durdurma sürüyor; ofisi kapatmayın" yazılır.

120, 420 ve 60 dk tasarım değeridir. 420 = 300 sn bekleme + 15 sn istek süresi + pay. Yalnız `OFIS_AC` açık servisi yenilemediği için iki adım birlikte yazılır.

**Eşitleme açıksa** `IN_PROGRESS` kartta tek satır: "Bulutta; bu bilgisayardan izlenemez". Yerel/bulut farkı D-253'e aittir.

## KONSOL TAVANI
Tavan 760 kaldı. Konsol tabanda 754 satırdı, D-255 ile **755** [ÖLÇÜLDÜ]; pay 5 satır. Mevcut konsol kodu sıkıştırılmadı. Metinler sunucuda üretildiği için konsola tek satır girdi. Tavan artırımı ve ayrı modül gerekmedi; modül `serve.py` izin listesini ve korunan yolu değiştirir, satır kazandırmaz.

## D-254 VE D-257 İLE ÖRTÜŞME
D-255 yaması D-254'ün eki uygulanmış hali üzerindedir. O kod incelemede değişirse şu yerlere yeniden bakılır:

| Yer | Bağ |
|---|---|
| `office_control.py` `/pilot` yanıtı | `durdur.alanlar(card)` bir kez çağrılır, `stop` alanı `satirlar`'a verilir |
| `stop` alanı | Yalnız `durum == "suruyor"`, `gonderildi`, `bitti` okunur; adları değişirse R5 testi düşer |
| Konsol `showPilot` | Tek satır, `stopText` satırından hemen önce |
| `ci_regression.txt`, `ci_protected_paths.txt`, `D-210_PILOT.md` | Satırlar eklendi, silinmedi |
| Durdurma okuması | D-254'ün GET/DELETE'i `surdur`'dan geçmez, toplayıcı okuması sayılmaz |
| D-257 kopma ve dönüş | Kopukken kart metni silindiği için bölüm de görünmez; dönüşte taze yanıtla gelir |

## TEHDİTLER
| No | Tehdit | Önlem | Test |
|---|---|---|---|
| T1 | İzleme toplamayı bozar | Aynen geçirme, hatayı yutma, yükleme hatasında ham `fetch` | R1, R2 |
| T2 | Sır, görev metni, yol, oturum kimliği sızar | Sabit metin, kapalı liste | R3 |
| T3 | Sağlayıcı değeri ekrana kod taşır | Kapalı liste + `textContent` | R3, R12 |
| T4 | Ölü toplayıcı veya durmuş oturum "çalışıyor" görünür | Son deneme ve `status_detail` | R5 |
| T5 | Çalışan toplayıcı "durdu" görünür, operatör gönderimi keser | En yeni olaydan sayma, `SCHEDULED` ayrımı | R5 |
| T6 | Süre başka satırdan hesaplanır | `event_sha256` bağı | R7 |
| T7 | Durum okuması günlüğü kilitler | Kilitsiz, istek başına bir ek okuma | R8 |
| T8 | Durdurma sürerken "ofisi kapat" önerilir, DELETE sonucu kaybolur | `stop` alanı önceliklidir | R5 |

## DONDURULMUS
`unfrozen` dışındaki her yol. Özellikle `tools/office_pilot.py`, `office_pilot_review.py`, `office_pilot_sync.py`, `office_pilot_cloud.py`, D-254'ün `office_pilot_durdur.py` dosyası, `office3d/serve.py`, `scripts/ci_verify.sh` ve mevcut test dosyaları (yalnız `office3d_d213_test.mjs`'e ekleme yapılır).

## TRAP LISTESI
T1-T16 (`TRAP_LIST.md`). T4: 120/420/60 ölçüm gibi yazılmaz. T9: mevcut test gevşetilmez. Ek kural: bilinmeyen durumda "çalışıyor" yazılmaz.

## LIMIT + HEDEF
| Dosya | Taban | Şimdi | Limit |
|---|---:|---:|---:|
| `tools/office_pilot_durum.py` | yeni | 159 | 180 |
| `tools/test_pilot_durum.py` | yeni | 297 | 350 |
| `tools/office_pilot_kurtarma.py` | 164 | 173 | 190 |
| `tools/office_control.py` | 762 | 766 | 775 |
| `office3d/office3d_console.js` | 754 | 755 | 760 |
| `scripts/office3d_d213_test.mjs` | 290 | 322 | 340 |
| `scripts/ci_regression.txt` | 32 | 33 | 38 |
| `scripts/ci_protected_paths.txt` | 45 | 47 | 54 |
| `scripts/office_verifier_d255.ps1` | yeni | 121 | 135 |
| `D-210_PILOT.md` | 123 | 150 | 165 |
| `DECISION_LOG.md` | 355 | 355 | 370 |

Modül limiti v2'deki 150'den 180'e çıktı: 23 bekleme nedeni ve 7 hata metni ayrı satırlardadır, kısaltılmadı.

**LIMIT SUPERSESSION:** `D-210_PILOT.md` 150→165, `DECISION_LOG.md` 358→370, `ci_regression.txt` 36→38, `ci_protected_paths.txt` 50→54, `office3d_d213_test.mjs` 320→340; DECISION_LOG satırında beyan edilir. `office_pilot.py`'ye satır eklenmez, 850 limiti değişmez.

## ARTEFAKT LISTESI
1. `tools/office_pilot_durum.py` — yeni modül.
2. `tools/test_pilot_durum.py` — R1-R11, 13 test.
3. `tools/office_pilot_kurtarma.py` — `_izlenen` ve `surdur`'daki tek argüman.
4. `tools/office_control.py` — import ve `calisma` alanı.
5. `office3d/office3d_console.js` — bir satır.
6. `scripts/office3d_d213_test.mjs` — R12.
7. `scripts/ci_regression.txt` — `test_pilot_durum 13`.
8. `scripts/ci_protected_paths.txt` — modül ve testi.
9. `scripts/office_verifier_d255.ps1` — D-139 kopyası.
10. `superagent/10_operations_runbooks/D-210_PILOT.md` — metinlerin anlamı ve yapılacak iş.
11. `superagent/03_briefs/D-255_BRIEF.md`.
12. `superagent/03_briefs/D-255_allowlist.json`.
13. `superagent/03_briefs/D-255_REPORT.md`.
14. `superagent/03_briefs/D-255_INDEPENDENT_REVIEW.md`.
15. `superagent/04_docs_memory_context/qa_reports/D-255.json`.
16. `superagent/04_docs_memory_context/qa_reports/D-255-review.json`.
17. `superagent/00_charter/DECISION_LOG.md` — tek satır; metni raporda, yamada yok.

14, 16 ve 17 bu yamada yoktur; inceleme ve PR aşamasında eklenir.

`D-255_PRE_REVIEW.md` listede yok. Ön inceleme repoya alınacaksa yol ve limit o zaman eklenir.

## SELF-TEST LISTESI
Ağ kapalı, sahte sağlayıcı, geçici `.d209-*`. Tablo testlerinde ACL adımı sahtedir; `patch.object(pilot, "threading")` kuralı geçerlidir.
- R1: Yanıt ve yedi hata sınıfı nesne kimliğiyle aynen iletilir; çağrı sayısı artmaz.
- R2: Kayıt veya kilit bozulur veya modül yüklenemez → toplama yine sonuçlanır, `/pilot` 200 verir.
- R3: Hata metni, durum değeri, görev metni, sonuç, oturum kimliği, anahtar ve yol `calisma` alanında 0 kez.
- R4: Sözlük `UNCERTAIN`, `DELIVERY`, ret ve kapanış kodlarını kapsar; yeni kod yazılmazsa test kalır.
- R5 (üç test): durdurma sürerken/istendiğinde/bittiğinde çelişen metin çıkmaz; 120/121 ve 420/421 sn sınırları; 1 saatlik serviste yeni `SCHEDULED` ve `IN_PROGRESS`; 300 sn beklenen 401 ve 429; `finished`, `waiting_for_user`, bilinmeyen detay.
- R6: `detail`, inceleme ve kart okuması son okuma anını değiştirmez.
- R7: Süre bekleyen, biten, kapatılan kartta doğru; bozuk bağ, yarım satır ve geri giden saat "bilinmiyor".
- R8: Bir `/pilot` isteğinde ek git ve PowerShell 0, ek günlük okuması en çok 1; günlük baytı ve zamanı aynı.
- R9: 65. oturum en eskisini düşürür; 8 eşzamanlı yazarda istisna 0.
- R10: Açılışta bekleyen kart (`baslat` → `bekci` → `tara` → `surdur`) ve canlı gönderim (`_surdur`) alanı doldurur. Gerçek `main()` süreci burada açılmaz; `main()`'in `baslat()` çağırdığı D-252 R12 testindedir.
- R11: Eşitleme açıkken yalnız bulut satırı.
- R12 (JS): GEN, D205 ve `GEN-R-` kartında bölüm görünür; HTML düz metin kalır; alan yokken kart ve bütün düğmeler (Durdur dahil) aynı.

**Allowlist `tests`:** `test_pilot_durum` ve diğer pilot testleri `ci_verify.ps1`'de regresyon listesinden zaten koşar. `ci_gate.py` en az bir modül istediği için yalnız `office_stream` yazıldı. Konsol testi regresyon modülü olmadığından listeye giremez.

**Canlı kabul:** Ayrı görev ve ACU gerekmez; merge sonrasındaki ilk gerçek görevde bakılır.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: durum_bellekte]` Son okuma bilgisi servis kapanınca silinir; süre silinmez.
- `[CAPABILITY_GAP: yerel_yazim_nedeni_gorunmez]` Yerel günlük hatası yalnız servis günlüğünde; bu sırada kart "Görev çalışıyor" veya "sonuç işleniyor" göstermeyi sürdürebilir.
- `[CAPABILITY_GAP: beklenmeyen_kota_ayrintisi]` Sağlayıcının ayrıntı kodu ekrana çıkmaz; kart yalnız "Çalışma durdu" der.
- `[CAPABILITY_GAP: kayit_bozukken_durum_yok]` `/pilot` 503 verince bölüm de görünmez.
- `[CAPABILITY_GAP: yalniz_secili_kart]` Panodaki diğer kartlarda durum yok.
- `[CAPABILITY_GAP: iki_servis]` İki Control varsa biri diğerinin okumasını göremez.
- `[CAPABILITY_GAP: uyku_sonrasi]` Bilgisayar uykudan dönünce ilk okumaya kadar "durdu" görünebilir.
- `[CAPABILITY_GAP: windows_olculmedi]`

## REDDEDILENLER
Günlüğe "okundu" olayı yazmak (şema değişir) · durumu dosyaya yazmak (bayat veri, izin) · kart açılınca sağlayıcıyı okumak (yeni ağ çağrısı) · servis günlüğünü karta taşımak (sızma) · `main()`'den sarmalamak (K5) · ayrı `/durum` ucu · yüzde veya kalan süre (sağlayıcı vermiyor).

## CIKTI
Uygulama turunda yollar, satırlar, SHA256, test çıkışları, QA, açık gap'ler. BUILDER verify, denetim ve merge yapmaz.
