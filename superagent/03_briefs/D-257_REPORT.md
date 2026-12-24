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
`| **D-257** | 2026-12-24 · konsol: tek /intents zaman asimi secili pilot kartini unutturmaz; kart baglanti donunce sunucudan yeniden okunur, bekleyen onay ve nonce gecersiz kalir, 401/403 ve secim degisikliginde donmez · office3d_d257_test 23 (eski kodda 10 dusuyor) · LIMIT SUPERSESSION: console 650->675, ci_verify.sh 80->85 · gap: windows_kok_neden_olculmedi | OPERATÖR | D-257 CLOSED_WITH_GAPS |`

## Ana oturumun ekleri (yamadan sonra)
- M4 canlı ağ kaydında 1501 ms'lik `/intents` sırasında açık `/pilot` isteği en çok 2'ydi. Bu kayıt tarayıcı bağlantı sınırı adayını desteklemiyor; Windows'taki neden açık.
- Allowlist `tests` listesinden `test_office_pilot` ve `test_pilot_genel` çıktı: `ci_verify.ps1` ikisini aynı işte zaten ikişer kez koşuyor ve windows işi 25 dakika sınırına yakın.

## Kalan riskler
Brief'in CAPABILITY GAPS bölümü. En önemlisi: kopmanın Windows'taki nedeni doğrulanmadı, kopma yine yaşanabilir.
