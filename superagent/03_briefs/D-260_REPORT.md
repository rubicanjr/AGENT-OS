# D-260 RAPOR — aynı görev kimliği farklı metinle gelirse açık ret

## Gerçek Durum (kanıta bağlı)
Kod ve testler yama olarak hazır. Bağımsız inceleme, commit, verify kaydı ve merge YAPILMADI. Bütün ölçümler Linux'ta ve sahte sağlayıcıyla yapıldı.
Taban: `7405d09b634c594b49725dc3e50b4918e1b9f79f` + `taban-7405d09-D257-D254.patch`.

## Ölçümler
| Ölçüm | Sonuç |
|---|---|
| `test_pilot_tekrar` (yeni, R1-R11) | 11/11, beş kez üst üste |
| Aynı test eski kodda | 7/11 düşüyor: R2, R3, R4, R5, R9, R10, R11 |
| Bilerek konan hatalar | 11'in 11'i yakalandı |
| `test_office_pilot`, `test_pilot_genel`, `test_pilot_inceleme`, `test_pilot_kurtarma`, `test_pilot_durdur`, `test_pilot_kilit` | 42, 42, 16, 30, 23, 15; hepsi geçti, dosyalar değişmedi |
| `office_control`, CORS | 62 OK; geçti |
| office3d testleri | Hepsi geçti; konsol dosyası değişmedi |
| `scripts/ci_verify.sh` | İki kırmızı: karar kapısı ve temiz çalışma ağacı. Yama commit edilmediği için ikisi de bu yama hakkında hüküm vermez |

R1, R6, R7 ve R8 eski kodda düşmez; korunması gereken davranışı ölçerler.

Gerçek HTTP servisleriyle yarış, onaylı iki istek aynı anda:

| Durum | Önce: ret | Önce: soru kaydı kayıp | Sonra: ret | Sonra: soru kaydı kayıp |
|---|---|---|---|---|
| İki sekme, farklı metin | 0/30 | 28/30 | 30/30 | 0/30 |
| İki servis, farklı metin | 0/30 | 20/30 | 30/30 | 0/30 |

Aynı metinde iki servis 30/30 aynı kartı aldı. Her turda tek gönderim oldu.

Konsol: gerçek konsol kodu Node'da sahte sayfayla koşuldu. Ekran `HTTP 409`, `error=task_text_conflict` ve Türkçe cümleyi gösterdi. Bu deneme CI'ya eklenmedi; testler yalnız sunucu yanıtını korur.

## İnceleyicinin bakması gereken yer
Soru metni artık günlük kilidi içinde, rezervasyondan hemen önce yazılır. İlk taslak kilidin dışında yazıyordu ve D-258'in iki testini düşürdü; ayrıntı brief'in "Taslaktan sapma" bölümünde. Windows'ta izin ayarının kilidi ne kadar tuttuğu ölçülmedi.

## Ölçülmeyenler
- Windows, gerçek tarayıcı, gerçek sağlayıcı ve gerçek eşitleme.
- PR karar kapısı ve verifier `-DryRun`: commit gerekir. İnceleme kaydı ve raporu eklenene kadar kapı kırmızı kalır.
- D-255 ile birleşme: o kod bu oturumda görülmedi. Ortak dosyalar `office_pilot.py`, `office_control.py` ve iki CI listesidir.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/office_pilot.py` | 851/870 | `cfa0076d4a0034336252e9d4b88b8a9a2dcf030f11c981d5c92810ab2e5865d8` |
| `tools/office_control.py` | 765/775 | `58b6424e57b8cf7f8a426c4fe06902840286f2df37b002b20da938d2b39e1381` |
| `tools/test_pilot_tekrar.py` | 264/280 | `7995ec3261dcb4a4526ce3505dff0abaf8dcb28eb7f2ef2b64c64523e4b1da50` |
| `scripts/ci_regression.txt` | 34/36 | `498c00e006eb0ce4f3d8d3e423aeea373d529e8ea457b23c9d77cc42823af92d` |
| `scripts/ci_protected_paths.txt` | 48/50 | `38df11048eeedc6ccf6385b936273aa61ab55648a01ac32a0322309716ce918c` |
| `scripts/office_verifier_d260.ps1` | 121/135 | `087e0154709680a492a4a489726f6cf34840152cedaeb88c99ecf84666d2ce19` |
| `superagent/03_briefs/D-260_BRIEF.md` | 73/130 | `01c5582a231eaec3e825dc9810c55d4afeea4bbf42f9a639e0ef550fdcd2846e` |
| `superagent/03_briefs/D-260_allowlist.json` | 60/80 | `9f9231e33d826d43e6eb865fd842824873f92e681dec3164ce87d56541b9c593` |
| `superagent/04_docs_memory_context/qa_reports/D-260.json` | 16/32 | `d794d6a93834c547e7c0757e64afeacae13b2478540e6dd77104957c0aeac3aa` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-260** | 2026-12-24 · ayni GEN kimligi baska bir metinle gonderilirse 409 `task_text_conflict` ve "yeni numara verin"; karsilastirma karttaki metin ozetinden, ayni metin var olan karti dondurur; metni bilinmeyen (D-258 ile kurtarilmis) kartta her metin reddedilir · soru kaydini yalniz kimligi ilk alan, gunluk kilidi icinde yazar · gunluk semasi, izleyici ve konsol degismedi · LIMIT SUPERSESSION: office_pilot 850->870, DECISION_LOG 362->370 · acik: Windows'ta kilit suresi, gercek tarayici · bagimsiz inceleme: <SONUC> |
```
Satır eklenince `DECISION_LOG.md` 359/370 olur.

## TRAP raporu
T1: allowlist dışı dosya değişmedi. T4: ölçülmeyen sayı yok. T5: `office_pilot.py` 19, `office_control.py` 10 satır pay. T6: Linux sonucu PASS sayılmadı, commit ve verify kaydı yok. T9: var olan testler değişmedi; `office_control` donmuş hata kodu kümesine yalnız yeni kod eklendi.

## Açık gap'ler
Brief'teki dört gap geçerlidir.

## Ana oturum eki: D-255 üzerine taşıma
Yama D-255 dalına (`8e18bf6`) çakışmasız uygulandı. `ci_protected_paths.txt` limiti 54, `ci_regression.txt` limiti 38 (D-255 ile aynı). Yeniden koşu (Linux): `test_pilot_tekrar` 11, `durum` 13, `durdur` 23, `kurtarma` 30, `kilit` 15, `genel` 42, `office_pilot` 42, `inceleme` 16, `pairing_store` 23; konsol `d213` 73, `d254` 51, `d257` 42; hepsi geçti.
`tests` listesinden `test_pilot_tekrar`, `test_pilot_kurtarma` ve `test_pilot_durdur` çıkarıldı: üçü aynı işte `ci_regression.txt` ile zaten koşar, ikinci koşu `windows` işini 25 dakika sınırına yaklaştırır (D-254'te ölçüldü).
