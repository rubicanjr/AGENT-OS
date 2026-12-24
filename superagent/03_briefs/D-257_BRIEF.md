# D-257 — Geçici bağlantı kopması seçili kartı unutturmaz

> **Durum:** kod yama olarak hazır, commit edilmedi. Taban `master` @ `70faf989b827b9dfb93e0d6161211626c236ca47`. Bağımsız ön inceleme **YAPILMADI**; konsol korunan yoldur, FULL_SECURE inceleme merge'den önce şarttır.

## KARAR ID
D-257 · Konsolda tek bir `/intents` zaman aşımı seçili pilot kartını siliyor ve bağlantı dönünce kart geri gelmiyor. `70faf98` DECISION_LOG'unda D-257 satırı yok.

## ROL
ARCHITECT + BUILDER: Devin. VERIFIER: GitHub Actions. Merge ve Windows canlı kabulü: operatör.

## HEDEF
Bağlantı dönünce seçili kart tıklamadan geri gelir. Kopukken eski kartın düğmeleri kullanılamaz; bekleyen onay ve nonce geçersiz kalır. Yetki reddinde veya seçim değişince eski kart dönmez.

## KANIT

### Kart neden dönmüyor
`office3d_console.js` `checkIntents` 1,5 sn'de vazgeçer → `setOnline(false)` → `clearPilot()` → `pilotTask = ""`. `setOnline(true)` ve `connect` görevi geri yüklemez, `refreshPilot` da boş `pilotTask` ile hemen döner. Gerçek Control ve gerçek Chrome'da yeniden üretildi (Linux).

### `/intents` neden 1,5 sn yanıt alamıyor
Her neden tek tek zorlandı (`neden_olcum.py`, ayrı istemci süreci, Linux, Python 3.10; tarayıcı satırı Chrome 156):

| Zorlanan neden | `/intents` en uzun | Hüküm |
|---|---:|---|
| Temel | 5 ms | — |
| `pilot.LOCK` 2 sn tutulu | 82 ms | **Elendi:** `/intents` bu kilidi almaz |
| 4 eş zamanlı `/pilot`, tarama başına 0,6 sn alt süreç | 9 ms | **Tek başına elendi.** Ama `/pilot` süreleri 1,1-2,5 sn oldu: canlıdaki 1,4-2,7 sn, kilitte sıra bekleme ile uyumlu |
| 40 açık, boş bağlantı (iş parçacığı) | 8 ms | **Elendi** (bu sayı için) |
| 4 iş parçacığı sürekli Python hesabı | 539 ms | Yavaşlatır, bu ölçümde 1,5 sn'ye çıkmadı |
| GIL 2 × 0,9 sn bırakılmadan tutulu | 1803 ms | Mümkün; Windows'ta kimin tutacağı ölçülmedi |
| `pairing.lock` 2 sn tutulu | 2004 ms | Mümkün; kart ayrıntısı okunurken bu kilidi uzun tutan kod yolu bulunmadı |
| **Tarayıcı: aynı anda 6 bekleyen `/pilot`** | **vazgeçti, 1504 ms** | **Belirtiyi aynen üretir.** 2 ve 4 istekte 4-5 ms, 5 istekte 234 ms |

**Sonuç:** pilot kilidi ve iş parçacığı elendi. En güçlü aday tarayıcının sunucu başına 6 bağlantı sınırıdır: 1501 ms, isteğin sunucuya hiç gitmeden sırada beklemesiyle de oluşur. **Canlı denemede o anda kaç istek açıktı bilinmiyor; kök neden Windows'ta UNVERIFIED.** Tek kartın normal akışı en çok 3-4 istek açar (kod okuması); sınıra ulaşmak için kartlar arasında hızlı geçiş veya ikinci konsol sekmesi gerekir. Kesinleştirmek için M4 ağ kaydında 1501 ms'lik isteğin başladığı anda açık `/pilot`, `/intent` ve `OPTIONS` sayılır; 6 ise neden budur, değilse GIL adayı `neden_olcum.py` ile Windows'ta ölçülür.

SSL bağlamı kurma (1 ms) ve 112 sertifikayı tek tek yükleme (GIL en çok 7 ms) Linux'ta neden olarak zayıf çıktı; Windows sertifika deposu ölçülmedi.

### Düzeltme nedenden bağımsızdır
Neden hangisi olursa olsun kusur, tek yoklama hatasının seçimi silmesidir. 1,5 sn değiştirilmedi: süreyi değiştirecek Windows ölçümü yok.

## TASARIM
- **Kopma (`suspendPilot`):** `clearPilot()` aynen çalışır (nonce, inceleme, kapanış hedefi, okuma sürümü silinir, düğmeler gizlenir). Yalnız görev kimliği `resumeTask`'ta kalır; ekranda "GEN-02 · Bağlantı kesildi; kart bağlantı dönünce yeniden okunur" yazar. Eski kart metni gösterilmez.
- **Onaylar:** çevrimiçi → çevrimdışı geçişindeki `invalidate()` değişmedi. `pilotTask` kopukken boştur, bu yüzden düğme işleyicilerinin mevcut denetimleri de reddeder.
- **Dönüş (`resumePilot`):** yalnız çevrimdışı → çevrimiçi geçişinde görev sunucudan yeniden okunur; ayrıntı ve nonce yeniden alınır.
- **Eski yanıt:** `clearPilot` her çağrıda `pilotEpoch`'u artırır. Kopmadan önce istenen ayrıntı veya inceleme yanıtı, kart geri geldikten sonra ulaşsa da atılır.
- **Seçim değişirse:** seçim, görev alanı, karar alanı veya pano değişikliği `clearPilot` çağırır ve `resumeTask`'ı siler.
- **401/403:** `/intents` reddinde oturum silinir, görev unutulur. Diğer isteklerdeki 401/403'te de (`fail`) kart kendiliğinden dönmez. Yeni eşleşmede kart yeniden seçilir (bugünkü gibi).

## DONDURULMUS
`unfrozen` dışındaki her yol. Özellikle PR #109 dosyaları (`tools/office_control.py`, `tools/office_pilot.py`, `tools/office_pilot_kurtarma.py`, `tools/test_pilot_kurtarma.py`, `scripts/ci_regression.txt`, `scripts/ci_protected_paths.txt`, `D-210_PILOT.md`) ve `scripts/office3d_d213_test.mjs`. DECISION_LOG iki işte de değişir; bu yüzden yamada yoktur, satırı PR'ı açan ekler.

## TRAP LISTESI
T1–T16 (`superagent/00_charter/TRAP_LIST.md`).
- TRAP-T1: donmuş dosyaya ekleme istenirse REDDET.
- TRAP-T2: QA puanı yalnız 5/3/0, 8 kriter.
- TRAP-T3: PowerShell'de placeholder yasak, mutlak yol.
- TRAP-T4: Windows kök nedenini ölçülmüş gibi yazma.
- TRAP-T5: limitlerde pay bırak.
- TRAP-T6: Linux sonucu PASS değildir; verify kaydını BUILDER yazamaz.

## LIMIT + HEDEF
| Dosya | Önce | Şimdi | Limit |
|---|---:|---:|---:|
| `office3d/office3d_console.js` | 636 | 656 | 675 |
| `scripts/office3d_d257_test.mjs` | yeni | 128 | 150 |
| `scripts/ci_verify.sh` | 79 | 81 | 85 |
| `scripts/office_verifier_d257.ps1` | yeni | 121 | 135 |

- **D-254 payı:** 656 + D-254'ün 73 satırı + D-255'in 6 satırı = 735; ortak 760 sınırının altında.
- **`ci_verify.sh` payı:** D-257 2 satır, D-254 3 satır ekler: 84 / 85. D-255 bu dosyaya satır ekleyecekse limit yeniden hesaplanmalı.
- **LIMIT SUPERSESSION** (DECISION_LOG'da beyan): konsol 675, en yükseği D-251'in 650'si olan 14 allowlist'i (D-126, 129, 135, 139, 145, 151, 208, 209, 210, 213, 231, 249, 250, 251) aşar. `ci_verify.sh` 85, en yükseği 80 olan yedi allowlist'i (D-139, 145, 151, 152, 167, 221, 223) aşar.

## ARTEFAKT LISTESI
1. `office3d/office3d_console.js` — düzeltme.
2. `scripts/office3d_d257_test.mjs` — konsol testi, 23 denetim.
3. `scripts/ci_verify.sh` — testi koşan satır ve açıklaması.
4. `scripts/office_verifier_d257.ps1` — D-139 şablonu, yalnız kimlik.
5. `superagent/03_briefs/D-257_BRIEF.md` — bu dosya.
6. `superagent/03_briefs/D-257_allowlist.json` — yazma kapsamı.
7. `superagent/03_briefs/D-257_PRE_REVIEW.md` — bağımsız ön inceleme (yapılmadı).
8. `superagent/03_briefs/D-257_REPORT.md` — ölçüm raporu.
9. `superagent/03_briefs/D-257_INDEPENDENT_REVIEW.md` — son inceleme.
10. `superagent/04_docs_memory_context/qa_reports/D-257.json` — QA self-report.
11. `superagent/04_docs_memory_context/qa_reports/D-257-review.json` — inceleme kaydı.
12. `superagent/00_charter/DECISION_LOG.md` — sona tek satır.

## SELF-TEST LISTESI
`node scripts/office3d_d257_test.mjs`; ağ ve paket yok. Eski kodda 10 denetim düşer, yeni kodda 23/23 geçer.
- R1: Kopma → görev adı görünür, eski kart metni ve dört düğme yok; işleyiciler elle çağrılsa da istek 0.
- R2: Üç kez üst üste kopma, sonra dönüş → kart tıklamadan gelir.
- R3: Dönüşte Kabul yalnız yeni nonce ile gider; kopmadan önceki ayrıntı yanıtı geç gelirse yeni nonce'u ezmez.
- R4: Kabul, İncelet ve Kapat'ın ilk isteği sürerken kopma → onay isteği gitmez, kart geri gelir.
- R5: Kopukken başka görev seçimi, seçimi bırakma, görev alanını değiştirme, görevin panodan çıkması → eski kart dönmez. Görevin durumu değiştiyse güncel haliyle gelir.
- R6: 401 ve 403 → oturum silinir, kart gizli; yeni eşleşmede de dönmez. Kopmadan sonra 401 ve niyet isteğinde 403 → kart dönmez.
- Regresyon: `office3d_d213_test` 57 denetim (CI'da koşmuyor, yalnız yerel), `test_pilot_genel` 42, `test_pilot_inceleme` 16, `test_office_pilot` 42, `office_control` 62; dosyalar değiştirilmeden.

**Canlı kabul (Windows, operatör):** GEN kartı açıkken Control kısa süre yanıtsız kalır; kart tıklamadan geri gelir, Kabul/Ret ayrıntı yeniden yüklenince görünür. Aynı anda DevTools Ağ sekmesinde açık istek sayısı kaydedilir.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: windows_kok_neden_olculmedi]` — `/intents` gecikmesinin Windows'taki nedeni bilinmiyor; kopma yine olabilir, yalnız sonucu düzeldi.
- `[CAPABILITY_GAP: donus_yoklamaya_bagli]` — kart ancak sonraki başarılı yoklamada döner; yoklama aralığı 5 sn. Ayrıntı ayrıca yeniden okunur.
- `[CAPABILITY_GAP: yinelenen_kopma]` — ayrıntı okuması her seferinde 5 sn'yi aşar ve kopmaya yol açarsa kart gelip gidebilir. Ayrıntı isteği yalnız okumadır, ACU harcamaz.
- `[CAPABILITY_GAP: iptal_edilmeyen_istek]` — kart değişince eski `/pilot` istekleri iptal edilmez, yalnız yanıtları atılır; bağlantı sınırını doldurabilir.
- `[CAPABILITY_GAP: windows_ci_node_testi_yok]` — konsol testi yalnız ubuntu işinde koşar.

## REDDEDILENLER
- **1,5 sn'yi büyütmek:** nedeni düzeltmez ve Windows ölçümüne dayanmaz.
- **Kopukken eski kartı ekranda tutmak:** eski durum güncel sanılır.
- **Tek zaman aşımında çevrimiçi kalmak:** düğmeler ulaşılamayan sunucuya karşı açık kalır.
- **Nonce'u saklayıp geri yüklemek:** güvenliği gevşetir.
- **Eski `/pilot` isteklerini iptal etmek:** bağlantı sınırı adayı canlıda doğrulanırsa doğru sonraki adımdır; ölçülmeden bu karara alınmadı.
- **Sunucuyu değiştirmek:** `office_control.py` PR #109'dadır ve kök neden kanıtı yok.

## CIKTI
Yama, brief, allowlist, rapor. Commit, PR, QA kaydı, DECISION_LOG satırı, inceleme ve verify BUILDER'ın bu teslimi dışındadır.
