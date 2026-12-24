# D-276 RAPOR — sağlayıcı metninin ekran kopyası maskelenir

## Gerçek Durum (kanıta bağlı)
Kod ve testler yama olarak hazır. Bağımsız inceleme, push, PR, verify kaydı ve merge YAPILMADI. Commit yalnız atılacak yerel klonlarda atıldı. Ölçümler Linux'ta, sahte sağlayıcı ve uydurma değerle yapıldı; Windows UNVERIFIED.

## Gerçek Chrome ölçümü
Gerçek ofis servisleri; aynı akış taban `bcefc0e` ve yamalı kodda koşuldu. Özet `sk-`, JWT ve `Parola:` değeri içeriyordu.

| Ölçülen | Taban | D-276 |
|---|---|---|
| Kartta görünen değer | sk, jwt, parola | yok |
| Kabul penceresinde | sk, jwt, parola | yok; "gizli değer maskelendi" yazıyor |
| Kapanıştan sonra kartta | sk, jwt, parola | yok |
| Karttaki SHA256 = ham özetin SHA256'sı | evet | evet |
| Kabul sonucu | `closed_accepted` | `closed_accepted` |
| Ret sonrası görev alanında | değer duruyor | boş; görev kimliği duruyor |
| Ret sonrası sohbet balonunda | değer duruyor | "(mesaj silindi: …)" |

Pilot günlüğünde ve olay günlüğünde değer iki sürümde de yok.

## Testler
| Test | Yeni kod | Eski kodda düşen |
|---|---:|---:|
| `test_gizli_ekran` | 7/7 | 5 |
| `office3d_d276_test` | 12/12 | 8 |

- Eski kodda geçen 6 denetim, korunması gereken davranışı ölçer: maskesiz metin bayt-aynı, değişmiş metin `summary_mismatch`, başka hatada metin silinmez, bildirim yok.
- E6 ve E7 eski kodda işlev olmadığı için düşer; davranış kanıtı E1, E2 ve E5'tedir.
- Bilerek konan 15 hatanın hepsi yakalandı. Biri (sohbetteki eski sürüm denetiminin silinmesi) ilk koşuda kaçtı; Y2 sıkılaştırıldı.
- `scripts/ci_verify.sh` atılacak klonda: karar kapısı dışındaki bütün denetimler geçti. Kapıda iki eksik var: DECISION_LOG satırı ve bağımsız inceleme kaydı.

## Fazla maskeleme
- Depodaki 109.926 satırdan 105'i değişiyor. `mask_ekran`, `mask_secrets`'ın üstüne 2 satır ekliyor.
- 100.000 rastgele GEN kimliği, oturum kimliği, 40 haneli SHA ve SHA256 satırında 0 değişiklik.
- Bilinen: `desk-Setup2024` ve belgelerdeki uydurma anahtar örnekleri de maskelenir.

## İnceleyicinin bakması gereken yer
- `giris_gizli` içindeki koşul `_ad_deger` işlevine taşındı; konsol reddi aynı (`test_gizli_girdi` 11/11, `redaction` 49/49).
- `/pilot` yanıtına yalnız maskeleme olduğunda `maskeli` alanı eklenir; kapalı anahtar kümesini ölçen mevcut test değişmeden geçiyor.
- Operatör maskeli metne bakarak karar verir; kapanış ham metnin SHA256'sına bağlıdır. Bildirim bu farkı gösterir.
- Ret sonrası temizlik görev metninin tamamını siler. Yanlış retlerde kullanıcı metni yeniden yazar.
- Verifier `tests` için `office_stream` yazıldı; yeni test zaten `ci_regression.txt` ile koşuyor (D-262).

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/redaction.py` | 319/330 | `d8ae0e8e702fae0925ca91ad75745d2fba36b8276297aaca6006bf316eb85bc6` |
| `tools/office_pilot.py` | 869/880 | `5df552d1ca2a6f0964df9effef05e56d0a913ef0506476d9084232181e8f0bf0` |
| `tools/office_pilot_review.py` | 118/170 | `a79b38e220217cc2e7cf62f6df1da3daf5a04bd82ac08547fe4ee003ecf6ea29` |
| `office3d/office3d_console.js` | 770/780 | `f3c14aab513c3f33042406613afef2b7c9984c4ad9dda2b3f04f288e6fa9cbfa` |
| `office3d/office3d_chat.js` | 144/150 | `d494b2ee8af41bc5d3fcef11530eced9174ecf99f079e5f1a80a9795c77f8c31` |
| `tools/test_gizli_ekran.py` | 114/140 | `e892d27c6a6fc85ff0a0c2897c277f4426c00d7cdaac1314bbfca85f031fef93` |
| `scripts/office3d_d276_test.mjs` | 78/90 | `c696be502fab7ca791785b61d58bdb2fa2653fadd5eb6c92ee5dccd42a9308ae` |
| `scripts/ci_verify.sh` | 88/90 | `841013a56eb8c569fd178eab0575f3d3f679dd6158523c3d86dd408cfcf9e453` |
| `scripts/ci_regression.txt` | 41/43 | `58d102e333c16f9f9a1b233f7a3cddcb10bfaa78b6cb844f16725ccdaaccd3fc` |
| `scripts/ci_protected_paths.txt` | 54/56 | `a3a25179aab495d2fc0d74fcf802e2d44b7405859e1459694f28a14d85d634fc` |
| `scripts/office_verifier_d276.ps1` | 121/135 | `b4bf1ccaabc2b4113dd7b93396d7bc359df250324ec6dcafd2fc80e9db082f51` |
| `superagent/03_briefs/D-276_BRIEF.md` | 65/140 | `2e8392bdeccbca7ea89d439ff16762d291e46fd7d0422d4c9a79aecff84eea2b` |
| `superagent/03_briefs/D-276_allowlist.json` | 71/80 | `1e75ac2d748bb1e0f0e378b5b722082b86fd0bf36a6b79328f53ae4908918d63` |
| `superagent/04_docs_memory_context/qa_reports/D-276.json` | 16/32 | `bbaa70fa795f6a5094ffc78c0a76b8677fc6a2d62424e0965fd41de4705df0b5` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-276** | 2026-12-24 · saglayici ozeti ve inceleme gerekcesinin yalniz ekrana giden kopyasi maskelenir (`redaction.mask_ekran` = `mask_secrets` + D-269 ad=deger); SHA256 ve kapanis bagi ham metinde; ekran "gizli deger maskelendi" yazar; deger yoksa yanit bayt-ayni · konsol `message_contains_secret` reddinde sohbet balonu ve istek alanlari temizlenir · `office_control.py` degismedi · LIMIT SUPERSESSION: redaction 320->330, office_pilot 870->880, office3d_console 770->780 · acik: taninmayan bicim, duz sozcuk parola, `desk-Setup2024` fazla maskesi, ozetteki kontrol anahtari, Windows · bagimsiz inceleme: <SONUC> |
```

## TRAP raporu
T1: allowlist dışı dosya değişmedi. T4: ölçülmeyen sayı yok. T5: en dar pay `ci_regression.txt`, `ci_protected_paths.txt` ve `ci_verify.sh` 2 satır. T6: Linux sonucu CI PASS sayılmadı, verify kaydı yok. T9: mevcut test değişmedi.

## Açık gap'ler
Brief'teki maddeler geçerlidir.

## Ek: inceleme sonrası düzeltme (D-276.patch üstüne `D-276-ek.patch`)
| Bulgu | Yapılan |
|---|---|
| O-1 | Kimlik alanı yalnız seçili kartın kendi kimliğini taşıyorsa korunur; başka değer silinir. Y8 ilk yamada düşer, ekte geçer; Y9 kartın kimliğinin korunduğunu ölçer |
| D-1 | Durum alanı ret sonrası boşalır. Alanda placeholder yoktu; `OK` eklendi |
| D-2 | `maskeli` yalnız gerekçe metinse eklenir. Bugünkü kod gerekçeyi hep metin üretir; davranış değişmedi |
| D-3, D-4 | Kod değişmedi; brief'e `metin_kaybi` ve `tanimsiz_bicim_cok_kelime` eklendi |

- **O-1 gerçek Chrome'da yeniden üretilemedi:** kimlik alanına metin girilince seçili kart zaten düşüyor ve ilk yama da alanı siliyor (`ui.eTask` `input` dinleyicisi). Y8 değeri olaysız yazarak durumu kurar; düzeltme ikinci savunmadır.
- **D-1 sonucu:** operatör ret sonrası durum alanına `OK` yazmalıdır; boş durumla gönderim kabul edilmez.
- **D-4 ölçümü:** `password=Kirmizi9 kedi masada` ilk kelimeyi kapatır. `parola: Kirmizi9 kedi masada` D-269 düz yazı kuralına girer, hiç kapanmaz. Tırnaklı değer bütün kapanır.
- Bilerek konan 15 hata ölçümü ilk yama içindir; ekten sonra yinelenmedi.

## Kapanış: bağımsız inceleme (deepseek, 2 tur; son: `1dcbabd` yüksek 0, orta 0, düşük 4)
- İlk tur O-1 (kimlik alanında seçili kart varken değer kalması) tek satırla kapandı; delta doğruladı.
- D-1..D-4 kabul: fail-closed kozmetik/kenar durum (placeholder, None-tip koruması, pilot kind temizlik kapsamı, brief cümle darlığı); kayıt ya da sızıntı etkisi yok.
- Beyanlı ORTA sınır: `parola: değer ek-kelime` yazımı hiç maskelenmiyor (D-269 düz-yazı kuralı); brief'te gap.
- Windows ve gerçek sağlayıcı: UNVERIFIED.
