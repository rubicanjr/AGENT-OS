# D-257 teslim raporu

Taban `70faf989b827b9dfb93e0d6161211626c236ca47`. `D-257.patch` SHA256 `99227337e72866caf1f3ae37fde3e02033968bf91e49e81f5143a9c254c451cb`; `git apply` ile temiz uygulanır, PR #109'un kod commit'i `be0dcfb` üzerine de temiz uygulanır. Bütün ölçümler Linux'tadır. Commit/verify/denetim yapılmadı; bağımsız inceleme **YAPILMADI**.

## Testler
| Test | Eski kod | Yeni kod |
|---|---|---|
| `office3d_d257_test` (yeni) | 13 geçti, **10 düştü** | 23 geçti, 0 düştü |
| `office3d_d213_test` (CI'da koşmaz) | — | 57 geçti |
| `office_control` | — | 62 |
| `test_office_pilot` / `test_pilot_genel` / `test_pilot_inceleme` | — | 42 / 42 / 16 |

`scripts/ci_verify.sh` atılacak bir klonda, yer tutucu DECISION_LOG satırıyla bütünüyle koştu (`ci_verify_linux.txt`). Tek [FAIL] kaynağı eksik `D-257-review.json`; bu yüzden çıkış 1. Kapının diğer denetimleri geçti.

## Gerçek Chrome 156 + gerçek Control (sahte sağlayıcı, `/intents` bir kez 3 sn geciktirildi)
| An | Eski kod | Yeni kod |
|---|---|---|
| `/intents` vazgeçme | 1500 ms | 1501 ms |
| Kopma | kart yok | "GEN-01 · Bağlantı kesildi; …", düğme yok |
| Bağlantı döndü, 2,5 sn sonra, tıklama yok | **kart yok** | **kart, İncelet, Kabul, Ret geri geldi** |

Tarayıcı bağlantı sınırı: 2 / 4 / 5 / 6 bekleyen `/pilot` ile `/intents` 5 ms / 4 ms / 234 ms / **vazgeçti, 1504 ms**.

## Neden
Tablo ve hüküm brief'in KANIT bölümünde, ham çıktı `neden_olcum_linux.txt`'te. `neden_olcum.py` Windows'ta da koşacak biçimde yazıldı ama orada denenmedi: `python neden_olcum.py <repo kökü>`. Repo kökünde geçici `.d209-*` dizini açar ve siler; ağa çıkmaz, gerçek günlüğe yazmaz.

## D-254'e etkisi
- D-254 deneme yaması D-257 üstünde tek yerde çakışır (`clearPilot` başlangıcı); elle birleştirilir. Birlikte yaklaşık 729 satır, sınır 760.
- D-254 deneme testindeki "istek sürerken kopma: kart ekrandan silinir" denetimi artık geçmez; brief v3 bunu zaten şart koşmuyor, denetim çıkarılmalı.
- D-254'ün "Kartı yeniden seçin" metinleri gereksizleşir; brief §3'teki kopma tablosu D-257 birleşince güncellenmeli.

## DECISION_LOG için önerilen satır (yamada yok; PR #109 aynı dosyaya ekliyor)
`| **D-257** | 2026-12-24 · konsol: tek /intents zaman asimi secili pilot kartini unutturmaz; kart baglanti donunce sunucudan yeniden okunur, bekleyen onay ve nonce gecersiz kalir, 401/403 ve secim degisikliginde donmez · office3d_d257_test 42 (eski kodda 22 dusuyor) · LIMIT SUPERSESSION: console 650->690, ci_verify.sh 80->90 · gap: windows_kok_neden_dogrulanmadi | OPERATÖR | D-257 CLOSED_WITH_GAPS |`

## Ana oturumun ekleri (yamadan sonra)
- M4 canlı ağ kaydında 1501 ms'lik `/intents` sırasında açık `/pilot` isteği en çok 2'ydi. Bu kayıt tarayıcı bağlantı sınırı adayını desteklemiyor; Windows'taki neden açık.
- Allowlist `tests` listesinden `test_office_pilot` ve `test_pilot_genel` çıktı: `ci_verify.ps1` ikisini aynı işte zaten ikişer kez koşuyor ve windows işi 25 dakika sınırına yakın.

## Kalan riskler
Brief'in CAPABILITY GAPS bölümü. En önemlisi: kopmanın Windows'taki nedeni doğrulanmadı, kopma yine yaşanabilir.

## Inceleme sonrasi ek yama (66b840a incelemesi: yuksek 0, orta 2, dusuk 4)
Taban: `D-257.patch` uygulanmış `70faf98`, brief ve allowlist `superagent/03_briefs/` altında, allowlist `tests` listesinden iki modül çıkarılmış. Commit, push, PR YOK. Yalnız Linux, Node 24, sahte ağ; gerçek tarayıcı bu ek için yeniden koşulmadı.

| Bulgu | Düzeltme | Denetim |
|---|---|---|
| O-1 | Kopmada, seçimde ve kart olayı değişince süren `/pilot` okumaları iptal edilir; `/intent` edilmez | 6 kopma-dönüşte en çok 1 açık istek |
| O-2 | `D-257_PRE_REVIEW.md` allowlist'in üç bölümünden ve brief listesinden çıktı | — |
| D-1 | `setOnline(false, true)`: unutma niyeti argümanda, sıraya bağlı değil | niyet 403 denetimi; argüman kaldırılınca düşüyor |
| D-2 | Eski panoda kart bekler; görülüp kaybolan görev dönmez; panoya düşmemiş yeni görev döner | 7 denetim |
| D-3 | Aşağıda | — |
| D-4 | `ci_verify.sh` limiti 90; brief'te sürüm tablosu | eski kod 20/22, ilk yama 32/10, ek 42/0 (geçen/düşen) |

**D-3 dayanağı:** `scripts/ci_regression.txt:27` (`test_pilot_genel`) ve `:29` (`test_office_pilot`) `scripts/ci_verify.ps1:35-40` döngüsünde koşar; `scripts/ci_verify.ps1:59-60` ikisini bir kez daha koşar. `office_verifier_d257.ps1:65` allowlist `tests` listesini ayrıca koştuğu için listede kalsalardı üçüncü kez koşacaklardı.

**Limitler:** konsol 674/690 (önce 675), test 183/200 (önce 150), `ci_verify.sh` 81/90 (önce 85). Bunlar DECISION_LOG satırında beyan edilmeli.

## Windows neden olcumu
2026-12-24, operator PC (Windows 11, Py 3.11.9), gecici klon, sahte veri: temel 30 ms; pilot.LOCK 2 sn 31 ms; pairing.lock 2 sn 2003 ms; 4 es zamanli /pilot 29 ms; 40 bos baglanti 29 ms; 4 is parcacigi surekli Python hesabi 1427 ms; tek tek GIL tutan cagrilar en cok 20 ms.
Yorum: baglanti sayisi ve pilot.LOCK elendi; surec ici yogun Python hesabi (GIL) en yakin aday, canli anda dogrulanmadi.

## Ikinci inceleme (6c885db: yuksek 0, orta 2, dusuk 5)
- O-1 duzeltildi: `AbortSignal.any` yoksa yalniz sure siniri kullanilir; kart calisir, iptal kapali kalir.
- O-2 reddedildi: `showPilot` yeni kart olayinda `fetchDetail` ve `fetchInspect`'i ayni senkron akista cagirir (satir 278 ve 282). `inspectKey` iptal yaniti islenmeden degisir, eski istek `refreshPilot`'a ulasmadan doner.
- O-3, O-5, O-6, O-7 kabul edilen risk. O-4: 401/403 en gec bir sonraki `/intents` yoklamasinda `setOnline(false, true)` ile gorevi unutturur.

## Gercek tarayici denemesi (ek yamayla; Linux, Chrome 156, gercek Control, sahte saglayici)
Kod yazan oturumun olcumu; bagimsiz degildir. Pano verisi ve 403 test duzeninden geldi, Windows olculmedi. 5/5 gecti:
- `/intents` 3 sn gecikince dugmeler gizlendi; baglanti donunce kart tiklamadan 0,5 sn'de geldi.
- 6 kopma-donuste en cok 1 ayrinti, toplam 2 acik `/pilot` istegi (yalniz ilk yamayla 4 ve 5).
- Eski panoda kart bekledi; panodan kalkan gorev ve 403 sonrasi kart donmedi.
- Donusten sonra Kabul yeni nonce ile tek kapanis satiri yazdi.
- `[CAPABILITY_GAP: iptal_gunluk_gurultusu]` birakilan istek Control gunlugune `BrokenPipeError` dokumu yazar.
