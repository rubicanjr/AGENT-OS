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
| `tools/office_pilot.py` | 864/870 | `8439c5e9cd9c91bf5c7d10a3f91681f605898df58547f914ffeafb19533a10f6` |
| `tools/office_control.py` | 769/775 | `99aeeab8bb60c871ec8cf8c7b2c690bc315b393a33cc5bf3bd82abb888912bd9` |
| `tools/test_pilot_tekrar.py` | 278/280 | `3797ec25887aa63f6e7b6e7fe5c3edd494ad9e89303eccebd3afe6f07ee6eefd` |
| `scripts/ci_regression.txt` | 35/38 | `fc95b8e4ff6b7c7d2e4c3e191eff94339259d29c8a253db828c81f7b635c79a4` |
| `scripts/ci_protected_paths.txt` | 50/54 | `002280ec9f8c62c88200b65b845bdf8f744a4c31bd3b218cb594070b34457251` |
| `scripts/office_verifier_d260.ps1` | 121/135 | `087e0154709680a492a4a489726f6cf34840152cedaeb88c99ecf84666d2ce19` |
| `superagent/03_briefs/D-260_BRIEF.md` | 74/130 | `eb5ed3a94a04b480076470a52ae477ea8a2f8aa14fcf7f5359996386e033171e` |
| `superagent/03_briefs/D-260_allowlist.json` | 57/80 | `6be4670d9b8a7211142d8dc7ea4e405ee3ef0b6af930b9d4e3ee807efb0dd3ce` |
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

## Bağımsız inceleme (`4ad5ed4`: yüksek 0, orta 2, düşük 4) sonrası
| Bulgu | Karar |
|---|---|
| O-1 satır/SHA tablosu eski | Tablo bu teslimden yeniden üretildi |
| O-2 dizin ve ACL işlemi günlük kilidi içinde | Düzeltildi: dizinler ve ilk açılıştaki ACL süreçleri kilitten önce hazırlanır (`metin_dizini`). Kilit içinde yalnız tek dosya yazımı kalır; bunun Windows süresi UNVERIFIED |
| D-1 inceleme kartında "yeni numara verin" yanıltıcı olabilir | Kabul: dar bir yarışta oluşur, görev gönderilmez, veri kaybı yok |
| D-2 sahipsiz metin yeni yazımı engeller | Geçerli değil: `metin_yaz` aynı adlı eski dosyayı yazmadan önce siler; 30 günden eskiler de silinir |
| D-3 kapsam metni R1-R10 | R1-R11 olarak düzeltildi |
| D-4 claim sonrası istisnada metin silinir | Kabul: önceki davranışla aynı, bu karar değiştirmez |

Yeniden koşu (Linux): `test_pilot_tekrar` 11, `genel` 42, `kurtarma` 30, `inceleme` 16, `durum` 13; hepsi geçti.

## Kapanış: delta inceleme (deepseek, `834edd8`: yüksek 0, orta 0, düşük 3)
- D-260-D1 kabul: iki süreç ilk dizini aynı anda açarsa kısa bir süre dizinin kendi ACL'si uygulanmamış olabilir. Windows'ta ölçülmedi (UNVERIFIED).
- D-260-D2 kabul: reddedilen gönderim boş bir dizin bırakabilir; günlük ve kart değişmez.
- D-260-D3: O-2 kısmen kapandı. Dizin ve ACL kilitten önce hazırlanır, tek dosya yazımı kilit içinde kalır.

## İkinci tam inceleme (deepseek, `d31ba58`: yüksek 2, orta 2, düşük 6) sonrası
| Bulgu | Karar |
|---|---|
| Y-1 kapı kodu PR head'inden okunabilir | Bu depoda koşul oluşmuyor: `git ls-tree origin/master scripts/ci_gate.py` = `24c5a90`; `verify.yml:66` önce onu okur. BOOTSTRAP dalı dosya `master`'dan silinirse çalışır; bu PR iki dosyaya da dokunmaz |
| Y-2 inceleme kaydını BUILDER ekler | Doğru ve açık: `review_provenance` gap'i (D-220). Kod ile kapanmaz; güven çapası operatörün merge kararıdır |
| Y-3 soru dizininin ACL'si | Düzeltildi: izni ayarlanamayan dizin silinir ve sonraki istek yeniden açar; dizini başka istek açtıysa kalan dizinler yine hazırlanır. R12 eklendi, eski kodda düşer. Dizin açılışı ile ACL arasındaki kısa süre kalır; dosyanın kendi ACL'si vardır. Windows UNVERIFIED |
| O-1 reddedilen istek boş dizin bırakır | Kabul: günlük başına tek dizin, veri yok |
| O-2 D1'in şiddeti | Y-3 ile ele alındı |
| D-1 ikinci `metin_dizini` çağrısı | Kabul: dizin arada silinirse yeniden açar |

`master` (`cc824d7`) dala birleştirildi. Yeniden koşu (Linux): `tekrar` 12, `office_pilot` 42, `genel` 42, `kurtarma` 30, `kilit` 15, `durdur` 23, `durum` 13, `inceleme` 16, `office_control` 62; hepsi geçti. Delta inceleme gerekir.
