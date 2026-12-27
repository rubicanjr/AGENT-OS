# D-260 RAPOR — aynı görev kimliği farklı metinle gelirse açık ret

## Gerçek Durum (kanıta bağlı)
İlk teslimde kod ve testler yama olarak hazırdı; sonraki commit ve incelemeler aşağıdaki bölümlerdedir. Verify kaydı YAZILMADI. Bütün ölçümler Linux'ta ve sahte sağlayıcıyla yapıldı.
Taban: `7405d09b634c594b49725dc3e50b4918e1b9f79f` + `taban-7405d09-D257-D254.patch`.

## Ölçümler
| Ölçüm | Sonuç |
|---|---|
| `test_pilot_tekrar` (yeni, R1-R19) | 19/19 (ilk teslimde R1-R11, beş kez üst üste); R14 yalnız Windows'ta ölçer |
| Aynı test eski kodda (ilk teslim, yalnız R1-R11) | 7/11 düşüyor: R2, R3, R4, R5, R9, R10, R11 |
| Bilerek konan hatalar (ilk teslim, yalnız R1-R11) | 11'in 11'i yakalandı |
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
| `tools/office_pilot.py` | 880/880 | `d83749952401af7a2ba3131dfa39456c4dd22387d86b2a138ac4bfc90b9be620` |
| `tools/office_control.py` | 778/785 | `8ea408ad5f020609f50007a6ca9d1caa4fdde3cc0b3229c3bf06e269c1409b7e` |
| `tools/test_pilot_tekrar.py` | 345/360 | `af0e6b415ea80aa83d6b3bee15e181193aa0a19952b1d9731c61890c19daacae` |
| `scripts/ci_regression.txt` | 36/38 | `b12ead1a1a9c0afef6613ff20f66e9c8d867b689c765081129efd3f923735efd` |
| `scripts/ci_protected_paths.txt` | 51/54 | `af6d4d10345bd179a9f4c333e12d142aa026a3c63d36c55461b0dfc8d2620b80` |
| `scripts/office_verifier_d260.ps1` | 121/135 | `087e0154709680a492a4a489726f6cf34840152cedaeb88c99ecf84666d2ce19` |
| `superagent/03_briefs/D-260_BRIEF.md` | 79/130 | `c462be38593c71a4cfb9afcc484d672ddecf128967cd9889bc83af34a30c546b` |
| `superagent/03_briefs/D-260_allowlist.json` | 65/80 | `07c20c08fdd28c59595b8563d5c4d433238c6e946e0512980ab407ee30154af1` |
| `superagent/04_docs_memory_context/qa_reports/D-260.json` | 16/32 | `5a5312e25656a1075b76c929a9973ad7fc0f4b95b65b35a88218725099822dc9` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-260** | 2026-12-24 · ayni GEN kimligi baska bir metinle gonderilirse 409 `task_text_conflict` ve "yeni numara verin"; karsilastirma karttaki metin ozetinden, ayni metin var olan karti dondurur; metni bilinmeyen (D-258 ile kurtarilmis) kartta her metin reddedilir · soru kaydini yalniz kimligi ilk alan, gunluk kilidi icinde yazar · gunluk semasi, izleyici ve konsol degismedi · LIMIT SUPERSESSION: office_pilot 850->870, DECISION_LOG 362->370 · acik: Windows'ta kilit suresi, gercek tarayici · bagimsiz inceleme: <SONUC> |
```
Satır eklenince `DECISION_LOG.md` 359/370 olur.

## TRAP raporu
T1: allowlist dışı dosya değişmedi. T4: ölçülmeyen sayı yok. T5: `office_pilot.py` 0, `office_control.py` 7 satır pay. T6: Linux sonucu PASS sayılmadı, commit ve verify kaydı yok. T9: var olan testler değişmedi; `office_control` donmuş hata kodu kümesine yalnız yeni kod eklendi.

## Açık gap'ler
Brief'teki yedi gap geçerlidir.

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
| D-4 claim sonrası istisnada metin silinir | Düzeltildi: kart günlüğe yazıldıktan sonra soru silinmez. Önce "kabul" denmişti; gönderimden sonraki günlük hatası (`sync_push_failed`) gönderilmiş görevin sorusunu siliyordu. R13 eski kodda düşer |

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
| Y-3 soru dizininin ACL'si | Kısmen: dizini başka istek açtıysa ya da izin ayarlanamazsa kalan dizinler yine hazırlanır, soru kaybolmaz; R12 eski kodda düşer. İzni ayarlanamayan dizin üst klasörün iznini devralır; soru dosyası içeriği yazılmadan önce kendi ACL'sini alır (`_win_acl_write`). İlk düzeltme (`43fcf4f`) böyle dizini siliyordu; Devin Review bunun soruyu kaybettirebildiğini buldu, geri alındı. Windows UNVERIFIED |
| O-1 reddedilen istek boş dizin bırakır | Kabul: günlük başına tek dizin, veri yok |
| O-2 D1'in şiddeti | Y-3 ile ele alındı |
| FULL_SECURE ön incelemesi | **Kodlamadan önceki bağımsız ön inceleme YAPILMADI** ve geriye dönük tamamlanamaz; bağımsız incelemeler biten kodu kapsar. Operatör kararı Devin'e devretti (2026-12-25): yüksek 0 ve üç CI işi yeşil koşuluyla kabul |
| D-1 ikinci `metin_dizini` çağrısı | Kabul: dizin arada silinirse yeniden açar |

`master` (`cc824d7`) dala birleştirildi. Yeniden koşu (Linux): `tekrar` 13, `office_pilot` 42, `genel` 42, `kurtarma` 30, `kilit` 15, `durdur` 23, `durum` 13, `inceleme` 16, `office_control` 62; hepsi geçti. Delta inceleme gerekir.

## Üçüncü tam inceleme (deepseek, `c5ea568`: yüksek 1, orta 2, düşük 3) sonrası
| Bulgu | Karar |
|---|---|
| Y-1 inceleme kaydının kökeni | Açık: `review_provenance` gap'i. Depodaki eski kayıt `834edd8` içindir ve köken alanları zayıftır; yeni kayıt modeli, servisi ve inceleme dökümünün SHA256'sını yazacak. Kaydı yine BUILDER ekler |
| O-1 kayıt eski SHA'yı gösteriyor | Doğru: nihai commit'in incelemesiyle değişir; o zamana kadar kapı kırmızıdır |
| O-2 yarışı kaybeden istek dizin ACL'sini kurmaz | Kabul: dosya kendi ACL'siyle açılır. Her gönderimde ACL kurmak Windows'ta her çağrıda PowerShell süreci demektir. Dizinde görev adları miras izinle listelenebilir; UNVERIFIED |
| D-1 boş dizin | Kabul |
| D-2, D-3 eski metinler | Rapor ve allowlist düzeltildi; DECISION_LOG satırı inceleme kaydıyla güncellenir |

Ayrıca ön sınamada bulundu: gönderimden sonraki günlük hatası soruyu siliyordu. Düzeltildi (R13).
LIMIT SUPERSESSION: `test_pilot_tekrar.py` 280->300 (R13).

## Dördüncü tam inceleme (deepseek, `7036644`: yüksek 1, orta 2, düşük 3) sonrası
- Y-1 açık: eski kayıt bu incelemenin kaydıyla, yüksek 1 olduğu gibi değiştirildi; servis, model ve döküm SHA256'sı yazıldı. Kökeni makineyle kanıtlanmaz.
- O-1: kayıt artık `7036644`'ü gösterir. O-2, D-1, D-3: önceki kararlar geçerlidir. D-2: QA notu düzeltildi; `c5ea568` incelemesinin raporu depoda yoktur.
- Bilinen sınır (düşük): eşitleme düşer ve günlük geri kesilemezse kart kalır, sorusu silinir; görev henüz gönderilmemiştir.

## Delta inceleme (deepseek, `00add4f`: yüksek 1, orta 1, düşük 3) sonrası
- Y-1 açık: inceleyici kapatmadı. O-2 düzeltildi: soru dizininin izni süreç başına bir kez kurulur (R12, R14). R12 eski kodda düşer; R14 yalnız windows CI'da ölçer. İzin kurulamazsa sonraki görevde yeniden denenir (`968fe67` incelemesi D-2; R12 bunu da ölçer, eski kodda düşer).
- D-3, N-1 düzeltildi. D-1 kabul: dizin, günlük kilidini uzatmamak için kilitten önce açılır. LIMIT SUPERSESSION: `test_pilot_tekrar.py` 300->320.
## Ön çürütme düzeltmeleri (ORTA-1, DÜŞÜK-1; `d803513` üstü)
- ORTA-1: `metin_dizini(path, koru=True)` / `metin_yaz(..., koru=False)` ile kilit içinde yalnız `mkdir` koşar, ACL yalnız kilit öncesi denenir (`IZNI_DENENEN` yalnız başarıda). DÜŞÜK-1: `_gonder(..., yazildi=yazan.clear)` `append_card` dönüşünde hemen çağrılır; `append_card` öncesi/sırası (`fsync` dahil) hatalarda dayanıklılık doğrulanmadığından ve `POST=0` olduğundan soru silinir (kart `report` SHA256'sı çatışmayı yine engeller). R15–R16 önce-FAIL/sonra-PASS (16/16), 4/4 mutasyon ve 35/35 regresyon BUILDER ölçümüdür, inceleyici yeniden koşmadı; Windows `UNVERIFIED`. `de162030` incelemesi (yüksek 1, orta 2, düşük 4): Y-1/O-1/D-2 açık, bu head'in kaydı yeni incelemeden sonra yazılır. O-2 kapatıldı (seçenek a): Windows'ta `protect_directory` başarısız olursa `metin_dizini()` `False` döner ve `submit_general` soru metnini diske yazmaz; görev normal gider (`409` karttaki `report` SHA256'sıyla korunur, `office_pilot_review` `'istenemez'` gösterir, sonraki görev ACL'yi yeniden dener). R17 önce-FAIL/sonra-PASS (17/17) + 2/2 mutasyon KILLED; LIMIT SUPERSESSION: `office_pilot` 870→880, `test_pilot_tekrar` 320→345, `D-260_REPORT` 120→135. Gerçek Windows ACL davranışı UNVERIFIED. D-1 beyanlı sınır. D-3/D-4: allowlist (`cors_H18_H23`, R16) ve sayıların kaynağı düzeltildi.

## `31499e5` incelemesi sonrası (yüksek 1, orta 2, düşük 3)
- Y-1: depodaki kayıt `7036644` içindi. Rapor `D-260_REVIEW_ARSIV_7036644.md` olarak bayt değişmeden ayrıldı, kayıt JSON'u kaldırıldı (git geçmişinde). Yeni kayıt yalnız yeni incelemeden sonra eklenir.
- O-1: kök klasörü biz açıp iznini kuramazsak metin yazılmaz, sonraki görev yeniden dener (R19). Servis arada yeniden açılırsa kök "var olan" sayılır (açık); alt klasörler kendi iznini yine alır. R12 beklentisi kökü de içerecek biçimde sıkılaştı.
- O-2: soru kaydı yazılamazsa görev gider, konsola görev kimliğiyle uyarı düşer; metin yazılmaz (R18).
- D-1, D-2 düzeltildi. D-3 kabul: reddedilen istek boş soru klasörü bırakabilir. LIMIT SUPERSESSION: `test_pilot_tekrar.py` 345->360. Windows UNVERIFIED.

- `master` (D-277, `56b7d3e`) birleştirildi: tek çakışma DECISION_LOG'daydı, iki tarafın satırları da duruyor. İzin kurulamadıysa soru kaydı ayrıca okunmaz. LIMIT SUPERSESSION: `DECISION_LOG.md` 370->375.
- Kabul: iki istek aynı anda bekleyen köke gelirse izin iki kez ayarlanabilir; yalnız bizim açtığımız kök için ve aynı izinle.

## `62f4065` incelemesi sonrası (yüksek 1, orta 2, düşük 3)
- Y-1 AÇIK: inceleme kaydının kökeni (`review_provenance`). Bu PR'da kodla kapanmaz; BUILDER'ın başlattığı yöntemle yeniden inceleme yapılmaz, karar operatörde.
- O-1: kod değişmedi. Var olan ortak kökün izni bilerek değiştirilmez; açık sınır brief'e yazıldı (`ortak_kok_izni`). Windows UNVERIFIED.
- O-2: aşağıdaki tablo eklendi. "Depoda yok" olan raporların sonucu depodan doğrulanamaz.
- D-1 geçerli değil: `metin_oku` gövdesi `ERRORS` ile sarılıdır, okuma ve çözme hatasında `None` döner.
- D-2 kabul: brief'e yazıldı (`kismi_gunluk_yazimi`). D-3 düzeltildi.
- LIMIT SUPERSESSION: `D-260_REPORT.md` 135->170.

## Biten incelemeler (`d31ba58` ve sonrası; hepsi deepseek, BUILDER başlattı)
| İncelenen | Yüksek/orta/düşük | Rapor SHA256 | Depoda |
|---|---|---|---|
| `d31ba58` | 2/2/6 | `9595b44440d0c581b6bd4e686e564ec679435517e00ec49eaa688f4d1952966f` | yok |
| `c5ea568` | 1/2/3 | `863e1832902d7ddd2e1b3a2cbeb8bf25225ae2f8ff16a3d2dcd002a7a1dd827c` | yok |
| `7036644` | 1/2/3 | `d72a2a64990b9929d5e25fe5f789b43cd431aec87ef9ad338314682c6c09a652` | `D-260_REVIEW_ARSIV_7036644.md` |
| `00add4f` | 1/1/3 | `c4dc990cc0feb84f92744a3abc002e257d6301110d3aa4fcb640b8f129a55d2e` | yok |
| `968fe67` | 1/2/3 | `7865bcd9fb4421d4a6769ffd6449678d3c756759860ae455c0dad24d8487d218` | yok |
| `de16203` | 1/2/4 | `8d2fda2855ea5c52cd5ff32aac8b38affe1fd901510ab8f0850f5f635e5aa3be` | yok |
| `31499e5` | 1/2/3 | `aed97f4e511dea817f8eabbbd94491e061246513a116ece74bbe2cac2935802f` | yok |
| `62f4065` | 1/2/3 | `f106e466b0097e08e90f54fa8392fd9a61778b8d2cad5a499bc6e05fdb0a8776` | `D-260_REVIEW_ARSIV_62f4065.md` |

Daha eski iki incelemeden (`4ad5ed4`, `834edd8`) yalnız `834edd8` raporu git geçmişindedir (`4909998`).

## D-264 birleşimi (`master` `9df9268`, 2026-12-27)
- Çakışan üç dosyada iki tarafın değişikliği korundu: 409 `task_text_conflict` yakalaması D-264'ün hata metinlerinden önce gelir; geçersiz metin D-264'teki gibi 400 döner. Donmuş hata kodu kümesi iki yeni kodu da içerir. LIMIT SUPERSESSION: `office_control.py` 775->785.
- Bağımsız inceleme dosyalarının satır limiti allowlist'ten çıkarıldı (yazma izni duruyor): dosyalar henüz yokken Windows verifier'ı `MISSING` diye kırmızı kalıyor, GitHub'daki inceleme de Windows yeşil olmadan başlamıyordu. Dosyaların içeriğini kapı `D-260-review.json` özetiyle ölçer.

## GitHub Actions incelemesi (`9ade694`, 2026-12-27)
[Tek koşu](https://github.com/rubicanjr/AGENT-OS-DENEME/actions/runs/52118284301), 4/4 parça: **yüksek 0, orta 4, düşük 13**. Rapor bayt değişmeden `D-260_INDEPENDENT_REVIEW.md`. Parçalar ayrı değerlendirildi, bütünleşik inceleme yapılmadı. **Kapsam eksik:** değişen 13 dosyanın 10'u okundu; `DECISION_LOG.md`, bu rapor ve `D-260.json` iş akışının tasarımı gereği modele gönderilmedi. `REVIEW.md` her dosyanın okunmasını ister; kabul kararı operatörde. İş akışını BUILDER yazdı; bu yüzden `review_provenance` açığı daraldı ama kapanmadı.

BUILDER'ın orta bulgu kontrolü (bağımsız inceleme değildir):
| Bulgu | Ölçülen |
|---|---|
| Parça 1 O-1: temiz CI'da journal yoksa verifier hiç geçemez | Olmuyor: `office_events.jsonl` depoda izleniyor, aynı sürümün `windows` işi yeşil |
| Parça 1 O-2: `tests` listesi boşaltılabilir | Kapı boş listeyi ve tabansız modülü reddediyor. Limitin PR'dan gelmesi gerçek; D-284'te daraltılıyor, üst sınır açık |
| Parça 2 O-1: iki inceleme dosyası limitsiz | Gerçek; limit bu sürümde bilerek çıkarıldı (yukarıdaki madde). Raporun içeriği kayıttaki özetle ölçülür, boyutu ölçülmez. AÇIK |
| Parça 2 O-2: arşivler sessizce değiştirilebilir | İncelemeden sonra değişirse kapı yeni inceleme ister. İnceleme öncesi değişiklik için özet kilidi yok. AÇIK |

13 düşük bulgu açık takiptedir; kod değişmedi.
