# D-270 RAPOR — kimliksiz kartta kapanış sağlayıcıdan denetlenir

## Gerçek Durum (kanıta bağlı)
Üçüncü sürüm. İlk sürümün incelemesi: yüksek 0, orta 2, düşük 4. İkinci sürümün delta incelemesi: orta 1, düşük 4 (yüksek bildirilmedi). Bu sürüm delta incelemenin O-1, D-2, D-3 ve D-4 bulgularını kapatır; D-1'e (`denetle()` onaydan önce GET yapıyor) dokunulmadı. Bu sürümün delta incelemesi, commit, verify kaydı ve merge YAPILMADI. Ölçümler Linux'ta, sahte sağlayıcı ve uydurma değerlerle yapıldı. Windows, gerçek tarayıcı ve gerçek sağlayıcı UNVERIFIED.

## Taban
`d-269-ad-deger` `bcefc0e6ae800915e29196ede8b608f3dbe0bcc0`. `D-270-duzeltme-2.patch` ikinci sürümün (`D-270.patch`) üstüne uygulanır. İlk yama bu tabana `ci_regression.txt` yüzünden temiz oturmuyordu (D-269 komşu satırı değiştirmiş).

## Delta inceleme bulguları (bu sürüm)
| Bulgu | İkinci sürüm | Bu sürüm |
|---|---|---|
| O-1 | Bitiş doğrulansa da durdurma izi olan kart 409 alır | Kart değişmediyse doğrulanmış bitiş yeter, kart kapanır |
| D-2 | Durdurma retleri nedensiz | `durdurma_suruyor` ve `bitis_gorulmedi` ayrı metinle döner |
| D-3 | İstisna sessizce yutulur | Servis günlüğü satırına yalnız tip adı eklenir (`istisna=TimeoutError`); ileti ve kimlik yazılmaz |
| D-4 | Denetim yapılmamışsa `kart_degisti` | Ayrı neden `denetim_yok` |

- **O-1'in sırası:** Erken çıkış, kart karşılaştırmasından SONRA. Önce konsaydı okuma sürerken değişen kart da kapanırdı.
- **O-1'in kapsamı:** Çıkmaz beyansız istekteydi. D-254 beyanıyla (`bitis`) gelen istek ikinci sürümde de kapanıyordu (ölçüldü). Önceki süreçten kalan `session_mismatch` kart da aynı kuralla düzeldi.
- **D-2'nin kapsamı:** Eski `True` iki ayrı durumu taşıyordu: durdurma sürüyor, ya da durdurma bitti ama bitiş görülmedi. Tek metin ikincide yanlış olurdu; bu yüzden iki anahtar var. Kararın kendisi değişmedi.
- **D-3'ün yeri:** Ağ hataları `istek()` içinde yutulduğu için tip oradan alınır. İmza ve dönüş aynı, durdurma akışı değişmedi.

## İlk incelemenin bulguları (ikinci sürümde kapandı)
| Bulgu | Önce | Sonra |
|---|---|---|
| O-1 | GET `pilot.LOCK` altında | GET kilitten önce; kilit altında kart, hedef kaydı ve süren durdurma yeniden okunur, değiştiyse 409 |
| O-2 | Günlük kaydı yoksa genel ret | Ayrı neden `kayit_yok`: ekranda metin, servis günlüğünde satır, D-210'da adımlar, brief'te gap |
| D-1 | `session_mismatch` kartında risk cümlesi yok | Soruda ve iki onayda var |
| D-2 | Verifier `tests` listesinde yok | `test_pilot_kapanis` eklendi |

- **O-1'in yan kazancı:** İlk sürüm, ikinci adımın GET'i sürerken başlayan durdurmayı görmüyor ve kartı kapatıyordu (E11, `200 != 409`). Bu sürüm 409 verir.
- **O-2'nin sınırı:** Kart da olay listesi de aynı günlükten okunur. Kart varken kaydın bulunmamasını doğal yoldan üretemedim; test olay listesini süzerek üretir. Kart hiç yokken de aynı neden döner. Bu durumda kart kapanmaz; kapatma yolu EKLENMEDİ, yalnız sınıflandırıldı.

## Davranış
| Kimliksiz kartta yanıt | Önce | Sonra |
|---|---|---|
| `terminated`, oturum sürüyor ya da uyuyor | Kapanır, ikinci oturum açılabilir | 409, kart açık, yeni görev reddedilir |
| `terminated`, kimlik yanlış, başka kuruluş ya da ±15 dk dışında | Kapanır | 409, kart açık |
| `terminated`, sağlayıcıya ulaşılamıyor ya da ayar eksik | Kapanır | 409, kart açık; bağlantı dönünce kapanır |
| `terminated`, oturum gerçekten bitmiş | Kapanır | Kapanır |
| `not_created` | Kapanır | Değişmedi (D-252 riski) |
| Tanınmayan yanıt ("bitti") | Pencere sessizce kapanır | Neden yazılır, kart açık |

`session_mismatch` kartında (sağlayıcı başka kimlikle yanıt vermiş) aynı denetim karttaki kimlikle yapılır. Kimliği yazılı diğer belirsiz kartlarda GET yapılmaz; D-254 kuralları geçerlidir.

## Testler
| Ölçüm | Bu sürüm | İkinci sürüm | D-270'siz `bcefc0e` |
|---|---|---|---|
| `test_pilot_kapanis` | 15/15; üst üste 30 koşunun 30'u | 4'ü düşüyor (E11, E13-E15) | 14'ü düşüyor |
| `office3d_d270_test` | 10/10 | 10/10 (ekran değişmedi) | 8'i düşüyor (K1-K5, K7, K8, K10) |
| Bu düzeltmeye konan 12 hata | 12'si yakalandı | - | - |

- E13: durdurma izi olan, sağlayıcıda bitmiş kart kapanır. İkinci sürümde aynı test `409 != 200` ile düştü. Oturum sürüyorsa ya da kart değiştiyse kapanmaz.
- E14 ve E11'in durdurma bölümü ikinci sürümde yalnız yeni neden adları olmadığı için düşer; ret kararı orada da aynıydı.
- E10: sahte sağlayıcı yanıtı bekletirken başka bir iş parçacığı kilidi alıp kartı okur. İlk sürümde iki adımda da alamadı.
- Komutlar: `python3 tools/test_pilot_kapanis.py --self-test`, `node scripts/office3d_d270_test.mjs`.

`scripts/ci_verify.sh` bu tabanda, commit edilmemiş geçici klonda koşuldu: çıkış 1. Düşen yalnız iki adım: karar kapısı ve temiz çalışma ağacı (ikisi de commit yapılmadığı için). PR kapısı UNVERIFIED. Diğer adımlar geçti.

## Var olan testlerde değişiklik (beyan)
`test_office_pilot.py` ve `test_pilot_kurtarma.py`, kimliksiz kartı uydurma kimlikle kapatıyordu. İkisine yalnız sahte "bitmiş oturum" yanıtı eklendi. Beklenen değerler ve test sayıları (42, 30) aynı; uyarlanan testler eski kodda da geçiyor.

## Bu düzeltmede değişen test beklentisi (beyan)
K8, D-1'in istediği değişikliği ölçtüğü için güncellendi: önce "soru eski metin" bekliyordu, şimdi risk cümlesini bekliyor. E11'in iki beklentisi D-2 ve D-4 için güncellendi: denetim yoksa `denetim_yok` (önce `kart_degisti`), durdurma sürerken ret metni. Diğer testlerin beklentileri aynı.

## İnceleyicinin bakması gereken yer
- `office_control.py` DEĞİŞTİ (4 satır ekleme, 2 satır silme). Kilit orada alınıyor; GET'i kilit dışına çıkarmak için `denetle()` çağrısı `with pilot.LOCK` satırından önceye kondu. İlk sürümün "dokunulmadı" beyanı artık geçerli değil.
- GET sürerken yalnız o kapanış isteği bekler. Soket sınırı 5 sn'dir ve her okuma içindir: yanıtı damla damla gönderen sunucu o isteği uzatabilir, kilidi tutamaz.
- Kapanış iki adımlı olduğundan sağlayıcı iki kez okunur. Sağlayıcıya yazma isteği (POST, DELETE) yoktur.
- GET ile kilit arasında oturumun sağlayıcıda yeniden çalışmaya başlaması görülmez; `exit` ve `error` son durum sayılır.
- Konsol bu kartlarda `terminated` için gelen 409'da sunucunun ayrı nedenini, yoksa aynı üç olasılığı yazar; süresi dolmuş onay da buna dahildir.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/office_pilot_durdur.py` | 390/395 | `2461b181cd8b48b6b2306e2ea86477fce7eb92c26773a8b30a619b2460862033` |
| `tools/office_control.py` | 792/800 | `7dc0bc6bdc555d4d95c8b13475adad62c751e0c0b5235c331c6c584925684c89` |
| `office3d/office3d_console.js` | 774/785 | `dd98be4390b9f7a8817395aee81ce0bfd3d477a0a4215106567e7b72260a687f` |
| `tools/test_pilot_kapanis.py` | 252/270 | `a6fa488559fe4870f132c3625b7d4bf87ed45f9df5aaf54a7847557f6b52a34b` |
| `tools/test_office_pilot.py` | 896/910 | `dca5d071fa78d234039b89e3cdc17e820d36785ad7f314bca097628a96993777` |
| `tools/test_pilot_kurtarma.py` | 616/630 | `98abd40e74503be7af95bc00c45f4044d31ebfc14cffde1e02bf2302628282f8` |
| `scripts/office3d_d270_test.mjs` | 70/90 | `741949fd58566ab37fb7efd6ebbd1889865caef77422a4dbbb6ba1a823a12929` |
| `scripts/ci_verify.sh` | 88/92 | `5785c5a16ede2d4a3bf7c6dc0331ade172144b821710e7d318d683a0e6cdc52c` |
| `scripts/ci_regression.txt` | 41/44 | `cc8db7fa276b9acc5235c8f0b01735587666585530fbe21e40cfafa043597761` |
| `scripts/ci_protected_paths.txt` | 54/58 | `821a4da49ee0b8009b6da5cab3783af81f604d07b73a1b0de92eebdcc3de87ef` |
| `scripts/office_verifier_d270.ps1` | 121/135 | `758d2aa6806f562b0af53611ad82c5fb432da440e0e5a059256c8eda851bf7cf` |
| `superagent/10_operations_runbooks/D-210_PILOT.md` | 156/165 | `ebb28261630527152f8a2200602eaf94f452e2f46166a44bec7e5a2f0b153a62` |
| `superagent/03_briefs/D-270_BRIEF.md` | 58/130 | `eed5ae7e26a38e342ae82b5c6b7b8b0c0fbf558f79f8e348e6b16e14e5da3c8f` |
| `superagent/03_briefs/D-270_allowlist.json` | 74/80 | `4088c2eef8433d981b3f99601f98930707b0f85a71177973c9a60623278e4d61` |
| `superagent/04_docs_memory_context/qa_reports/D-270.json` | 16/32 | `802b933ef9dd76013529b8dc8a4a02b96883f4ef732799a1650f303ae284c846` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-270** | 2026-12-24 · kimligi yazilmamis ya da `session_mismatch` kartta `terminated` kapanisi, yazilan oturum saglayicidan okunup kurulus, kimlik, acilis zamani (15 dk) ve bitis tutarsa olur; oturum suruyorsa ya da saglayiciya ulasilamiyorsa kart acik kalir; D-254 beyani yerine gecmez · `not_created` degismedi (D-252 kabul edilmis risk) · konsol riski ve ret nedenini yazar · saglayici `pilot.LOCK` disinda okunur, kart kilit altinda yeniden dogrulanir (`office_control.py` 4 satir) · dogrulanmis bitis durdurma izinden once gelir, beyan istenmez · ayri ret nedenleri `kayit_yok`, `kart_degisti`, `denetim_yok`, `durdurma_suruyor`, `bitis_gorulmedi` · LIMIT SUPERSESSION: office_pilot_durdur 335->395, office3d_console 770->785, ci_verify 90->92, ci_regression 43->44, ci_protected_paths 56->58, DECISION_LOG 372->376 · acik: yanlis `not_created`, gunluk kaydi olmayan kart, ayni aralikta bitmis baska oturum, Windows ve gercek tarayici · bagimsiz inceleme: yuksek 0 orta 2 (duzeltildi) dusuk 4 (D-1, D-2 duzeltildi; D-3, D-4 <GEREKCE>); delta 1: orta 1 dusuk 4 (D-1 <GEREKCE>, digerleri duzeltildi); delta 2: <SONUC> |
```

## TRAP raporu
T1: allowlist dışı dosya değişmedi. T4: ölçülmeyen sayı yok. T5: en dar pay `ci_regression.txt` 3 satır. T6: Linux sonucu PASS sayılmadı; commit ve verify kaydı yok. T9: var olan testlerde yalnız yukarıdaki beyanlı uyarlama var.

## Açık gap'ler
Brief'teki altı gap geçerlidir.

## Kapanış: bağımsız inceleme (deepseek, 3 tur; son: `8e47e56` yüksek 0, orta 1, düşük 4)
- O-1 gerekçeli kabul: bulgunun önkoşulu kodda yok. `office_control.py:449-465` (`_pre`): oturumlu istekte `pairing.active(session)` yanlışsa gövde okunmadan 401; `denetle`'ye yalnız canlı, eşleşmiş oturum ulaşır. Kalan etki: yetkili operatör oturumunun kapanış denemesi başına bir GET; sınır operatörün kendi tıklaması. Düşük olarak kabul.
- D-1..D-4 kabul: tanı yanıltması ve test darlığı; hepsi fail-closed, kayıt/gizli değer etkisi yok.
- İlk tur O-1/O-2 (kilit altında ağ, StopIteration) ve ikinci tur O-1 (doğrulanmış bitiş dead-end'i) düzeltmelerle kapandı.
- Windows ve gerçek sağlayıcı: UNVERIFIED.
