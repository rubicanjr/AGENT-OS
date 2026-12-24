# D-270 RAPOR — kimliksiz kartta kapanış sağlayıcıdan denetlenir

## Gerçek Durum (kanıta bağlı)
İlk sürüm bağımsız incelendi: yüksek 0, orta 2, düşük 4. Bu sürüm O-1, O-2, D-1 ve D-2'yi kapatır; D-3 ve D-4'e dokunulmadı. Düzeltmenin delta incelemesi, commit, verify kaydı ve merge YAPILMADI. Ölçümler Linux'ta, sahte sağlayıcı ve uydurma değerlerle yapıldı. Windows, gerçek tarayıcı ve gerçek sağlayıcı UNVERIFIED.

## Taban
`d-269-ad-deger` `bcefc0e6ae800915e29196ede8b608f3dbe0bcc0`. `D-270.patch` bu tabana tam yamadır (ilk sürüm + düzeltme). `D-270-duzeltme.patch` yalnız düzeltmedir ve ilk sürümün üstüne uygulanır. İlk yama bu tabana `ci_regression.txt` yüzünden temiz oturmuyordu (D-269 komşu satırı değiştirmiş).

## İnceleme bulguları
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
| Ölçüm | Yeni kod | D-270 ilk sürümü | D-270'siz `bcefc0e` |
|---|---|---|---|
| `test_pilot_kapanis` | 12/12; üst üste 30 koşunun 30'u | 3'ü düşüyor (E10-E12) | 11'i düşüyor (E1-E7, E9-E12) |
| `office3d_d270_test` | 10/10 | 2'si düşüyor (K8, K10) | 8'i düşüyor (K1-K5, K7, K8, K10) |
| Bilerek konan 14 hata | 14'ü yakalandı | - | - |

- E10: sahte sağlayıcı yanıtı bekletirken başka bir iş parçacığı kilidi alıp kartı okur. İlk sürümde iki adımda da alamadı.
- E11 ve E12 ilk sürümde önce eksik `RET` adı yüzünden düşüyordu. Ad eklenince de davranış farkıyla düştüler (ayrı neden yok; durdurma başlamışken 200).
- Komutlar: `python3 tools/test_pilot_kapanis.py --self-test`, `node scripts/office3d_d270_test.mjs`.

`scripts/ci_verify.sh` bu tabanda, commit edilmemiş geçici klonda koşuldu: çıkış 1. Düşen yalnız iki adım: karar kapısı ve temiz çalışma ağacı (ikisi de commit yapılmadığı için). PR kapısı UNVERIFIED. Diğer adımlar geçti.

## Var olan testlerde değişiklik (beyan)
`test_office_pilot.py` ve `test_pilot_kurtarma.py`, kimliksiz kartı uydurma kimlikle kapatıyordu. İkisine yalnız sahte "bitmiş oturum" yanıtı eklendi. Beklenen değerler ve test sayıları (42, 30) aynı; uyarlanan testler eski kodda da geçiyor.

## Bu düzeltmede değişen test beklentisi (beyan)
K8, D-1'in istediği değişikliği ölçtüğü için güncellendi: önce "soru eski metin" bekliyordu, şimdi risk cümlesini bekliyor. Diğer testlerin beklentileri aynı.

## İnceleyicinin bakması gereken yer
- `office_control.py` DEĞİŞTİ (4 satır ekleme, 2 satır silme). Kilit orada alınıyor; GET'i kilit dışına çıkarmak için `denetle()` çağrısı `with pilot.LOCK` satırından önceye kondu. İlk sürümün "dokunulmadı" beyanı artık geçerli değil.
- GET sürerken yalnız o kapanış isteği bekler. Soket sınırı 5 sn'dir ve her okuma içindir: yanıtı damla damla gönderen sunucu o isteği uzatabilir, kilidi tutamaz.
- Kapanış iki adımlı olduğundan sağlayıcı iki kez okunur. Sağlayıcıya yazma isteği (POST, DELETE) yoktur.
- GET ile kilit arasında oturumun sağlayıcıda yeniden çalışmaya başlaması görülmez; `exit` ve `error` son durum sayılır.
- Konsol bu kartlarda `terminated` için gelen 409'da sunucunun ayrı nedenini, yoksa aynı üç olasılığı yazar; süresi dolmuş onay da buna dahildir.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/office_pilot_durdur.py` | 382/395 | `034c6458821f3bf874dfeffd36497f01b9c6ecded237d80707c509f15e142ea1` |
| `tools/office_control.py` | 792/800 | `7dc0bc6bdc555d4d95c8b13475adad62c751e0c0b5235c331c6c584925684c89` |
| `office3d/office3d_console.js` | 774/785 | `dd98be4390b9f7a8817395aee81ce0bfd3d477a0a4215106567e7b72260a687f` |
| `tools/test_pilot_kapanis.py` | 191/210 | `a93e4ad74f0fe91dd6da6cfb7dc1f77cd3d9cf0c6c946d5f9d1a72dd55766b56` |
| `tools/test_office_pilot.py` | 896/910 | `dca5d071fa78d234039b89e3cdc17e820d36785ad7f314bca097628a96993777` |
| `tools/test_pilot_kurtarma.py` | 616/630 | `98abd40e74503be7af95bc00c45f4044d31ebfc14cffde1e02bf2302628282f8` |
| `scripts/office3d_d270_test.mjs` | 70/90 | `741949fd58566ab37fb7efd6ebbd1889865caef77422a4dbbb6ba1a823a12929` |
| `scripts/ci_verify.sh` | 88/92 | `5785c5a16ede2d4a3bf7c6dc0331ade172144b821710e7d318d683a0e6cdc52c` |
| `scripts/ci_regression.txt` | 41/44 | `de4c7e953b53612719adf4ba270f11531bd80d2d91106d748eaa234b30fb813b` |
| `scripts/ci_protected_paths.txt` | 54/58 | `821a4da49ee0b8009b6da5cab3783af81f604d07b73a1b0de92eebdcc3de87ef` |
| `scripts/office_verifier_d270.ps1` | 121/135 | `758d2aa6806f562b0af53611ad82c5fb432da440e0e5a059256c8eda851bf7cf` |
| `superagent/10_operations_runbooks/D-210_PILOT.md` | 156/165 | `ebb28261630527152f8a2200602eaf94f452e2f46166a44bec7e5a2f0b153a62` |
| `superagent/03_briefs/D-270_BRIEF.md` | 58/130 | `a089bb7734fc8f5fb849c34b3f9d5d63b757767cd1a35b8a836320a2194bf570` |
| `superagent/03_briefs/D-270_allowlist.json` | 74/80 | `ebfc8cbb9fce135337e17dd02f22df02c770a2276e4759096b27cd5f93a4e78c` |
| `superagent/04_docs_memory_context/qa_reports/D-270.json` | 16/32 | `573cfe4e8c91660d43ec1c6e9457576421d6f08634088c43e6690dbf3108ebfc` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-270** | 2026-12-24 · kimligi yazilmamis ya da `session_mismatch` kartta `terminated` kapanisi, yazilan oturum saglayicidan okunup kurulus, kimlik, acilis zamani (15 dk) ve bitis tutarsa olur; oturum suruyorsa ya da saglayiciya ulasilamiyorsa kart acik kalir; D-254 beyani yerine gecmez · `not_created` degismedi (D-252 kabul edilmis risk) · konsol riski ve ret nedenini yazar · saglayici `pilot.LOCK` disinda okunur, kart kilit altinda yeniden dogrulanir (`office_control.py` 4 satir) · gunluk kaydi yoksa ayri ret `kayit_yok` · LIMIT SUPERSESSION: office_pilot_durdur 335->395, office3d_console 770->785, ci_verify 90->92, ci_regression 43->44, ci_protected_paths 56->58, DECISION_LOG 372->376 · acik: yanlis `not_created`, gunluk kaydi olmayan kart, ayni aralikta bitmis baska oturum, Windows ve gercek tarayici · bagimsiz inceleme: yuksek 0 orta 2 (duzeltildi) dusuk 4 (D-1, D-2 duzeltildi; D-3, D-4 <GEREKCE>); delta: <SONUC> |
```

## TRAP raporu
T1: allowlist dışı dosya değişmedi. T4: ölçülmeyen sayı yok. T5: en dar pay `ci_regression.txt` 3 satır. T6: Linux sonucu PASS sayılmadı; commit ve verify kaydı yok. T9: var olan testlerde yalnız yukarıdaki beyanlı uyarlama var.

## Açık gap'ler
Brief'teki altı gap geçerlidir.
