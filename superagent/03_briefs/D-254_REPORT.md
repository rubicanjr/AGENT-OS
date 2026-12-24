# D-254 RAPOR — karttan operatör onaylı "Durdur"

## Gerçek Durum (kanıta bağlı)
Kod ve testler yama olarak hazır. Commit, verify, bağımsız kod incelemesi, CI ve merge YAPILMADI. Gerçek DELETE gönderilmedi, gerçek oturum sonlandırılmadı.
Taban: `master` `4976c7efdf8b45bbd1d320776603363196b25ee8` + D-257 yaması ve eki (merge edilmedi). D-257 değişirse konsol yeniden ölçülür.

## Ölçümler (Linux, sahte sağlayıcı)
| Test | Sonuç |
|---|---|
| `test_pilot_durdur` (yeni, R1-R16) | 18/18, üç kez üst üste |
| `office3d_d254_test` (yeni, J1-J5) | 40/40; eski konsolda 35 denetim düşüyor, çıkış 1 |
| `test_office_pilot`, `test_pilot_genel`, `test_pilot_inceleme`, `test_pilot_kurtarma`, `test_pairing_store` | 42, 42, 16, 30, 23; hepsi geçti, dosyalar değişmedi |
| `office_control`, CORS | 62 OK, çıkış 0 |
| `office3d_d213`, `d223`, `d248`, `d257` | 57, 18, 39, 42; hepsi geçti |
| `scripts/ci_verify.sh` | Tek FAIL: "calisma agaci temiz"; yama commit edilmediği için beklenir. Kapı adımının PASS'i anlamlı değildir: HEAD ile master aynı |

Koda bilerek konan 34 hatanın 32'sinde testler ilk koşuda düştü. Kaçan ikisi için konsol testine iki denetim eklendi; ikisi de artık yakalanıyor.
Yarış testi: gerçek `surdur` ile 40 eşzamanlı deneme, her birinde tek bitiş satırı ve en çok bir DELETE.

## Ölçülmeyenler
- Windows (testler, PowerShell verifier'ı, 25 dk sınırındaki süre) ve gerçek tarayıcı.
- Gerçek sağlayıcı: DELETE yanıtı, sonlanan oturumun `status` değeri, anahtarın yetkisi, `devin-` önekli GET.
- PR karar kapısı ve `-DryRun`: commit gerekir. İnceleme kaydı ve raporu eklenene kadar ikisi de kırmızı kalır.
- Gerçek eşitleme (yalnız sahte işlevlerle denendi).

## Brief (3. sürüm) ile kod arasındaki farklar
| Konu | Yer | Ne yapıldı |
|---|---|---|
| Kopmada kart silinir, sonra geri gelmez (K-17, §3) | `office3d_console.js` `suspendPilot`, `resumePilot` | D-257 ile artık doğru değil; tablo güncellendi, D-257 davranışına dokunulmadı |
| `ci_regression` satırı 16 | `scripts/ci_regression.txt` | 18: R6 ve R9 ikişer test |
| Test dosyası limiti 450 | allowlist | 520; 450 tahmindi, test silinmedi |
| `office_control.py` 12 ekleme, 3 silme | `run_intent`, `do_POST` | 13 ekleme, 4 silme |
| `ci_verify.sh` limiti 85 | allowlist | 90 (görev talimatı) |
| `D-254_PRE_REVIEW.md` ve CI'da zaten koşan iki test | allowlist | Çıkarıldı (görev talimatı) |
| Brief'in tanımlamadığı sekiz nokta | brief §9, N-1..N-8 | Kodda seçilen davranış yazıldı; inceleyicinin bakması gerekir |

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/office_pilot_durdur.py` | 243/255 | `ca1da3fdce85f8e4b664329b5254016ff464909f267d6d2bb1ec1af0b12ad85e` |
| `tools/test_pilot_durdur.py` | 498/520 | `6f902dfd62b263a7d7f4194a09f61920ed803a5ec01dc74cecd65b88a432d1c0` |
| `tools/office_control.py` | 761/775 | `171a6d489ffc7ab844b488f7848894bbc091a1910646e33a18ce44a6dd6eba06` |
| `office3d/office3d_console.js` | 745/760 | `2a86ce3c75648afcf6d637be47020a91ec297fb687b58bc284a59f1bcd16221b` |
| `scripts/office3d_d254_test.mjs` | 153/175 | `0b5d612bee2ce6937b389a5094a43b703fdae172dc2213bc9af5a6851c0b7dcd` |
| `scripts/ci_verify.sh` | 84/90 | `1488a241af9a65b872b939906aaf53c2a1e43ddc426e5e92f43e17ccd6a75f27` |
| `scripts/ci_regression.txt` | 32/36 | `5941d2191c737c7cc4d893926db43fa8645d8aef3733477621c68cbce6e6a2e2` |
| `scripts/ci_protected_paths.txt` | 45/50 | `a0975d37aa0e8179ee6bf2a8a447d3b2112a3a3a0f7bac1ab61f7bc45e019bb4` |
| `scripts/office_verifier_d254.ps1` | 121/135 | `48f262c5c4d6127cf74d7506a5ecd6fb3bd799814ba64d3b59148ccdf732ce90` |
| `superagent/10_operations_runbooks/D-210_PILOT.md` | 119/130 | `e8944907bc73a06a8c60f7330cf8fe91be54604793b4167c8538e845983a3136` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-254** | 2026-12-24 · karttan operator onayli "Durdur": oturumu bilinen `IN_PROGRESS` veya belirsiz `ON_HOLD` kartin saglayici oturumu tek DELETE ile sonlandirilir; yalniz GET'te gorulen `exit`/`error` "durduruldu" sayilir; kart otomatik KAPANMAZ (operator karari), bitisi gorulmeyen kart operator beyani olmadan kapatilamaz; POST yok, journal semasi degismedi · `office3d_d213_test` CI'ya baglandi · LIMIT SUPERSESSION: office3d_console 650->760, office_control 760->775, ci_verify.sh 80->90, ci_regression 35->36, ci_protected_paths 45->50, D-210_PILOT 100->130 (etkilenen allowlist'ler brief LIMIT bolumunde) · acik: gercek saglayicida bitis degeri, Windows ve tarayici denemesi · bagimsiz inceleme: <SONUC> |
```

## TRAP raporu
T1: `office_pilot.py` ve `evaluate` değişmedi. T4: `exit` varsayımı ve süreler ölçüm gibi yazılmadı. T5: konsolda 15 satır pay kaldı. T6: verify kaydı yazılmadı, Linux sonucu PASS sayılmadı. T7: gerçek oturum sonlandırılmadı. T9: mevcut test dosyaları değişmedi.

## Açık gap'ler
Brief'teki gap listesi geçerlidir. Yeni: `[CAPABILITY_GAP: onekli_get_olculmedi]`. Kapanan: `kart_silinince_ilerleme_yok`.
