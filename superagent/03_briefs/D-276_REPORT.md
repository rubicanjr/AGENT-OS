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
| `office3d_d276_test` | 10/10 | 6 |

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
| `tools/office_pilot_review.py` | 118/170 | `fba5519631f6d87ad52ea32dcbb7445ec0bd894fd622c43afea4f11339f90235` |
| `office3d/office3d_console.js` | 770/780 | `8c21a25655465ed0f10c65d4aef453b353dcb4c003555ebdb67bda0c8f5231d0` |
| `office3d/office3d_chat.js` | 144/150 | `d494b2ee8af41bc5d3fcef11530eced9174ecf99f079e5f1a80a9795c77f8c31` |
| `tools/test_gizli_ekran.py` | 114/140 | `e892d27c6a6fc85ff0a0c2897c277f4426c00d7cdaac1314bbfca85f031fef93` |
| `scripts/office3d_d276_test.mjs` | 71/90 | `a8006e6295173b77284133b59f7b902b3bcac84c3c6229bf45ef1654e827d950` |
| `scripts/ci_verify.sh` | 88/90 | `841013a56eb8c569fd178eab0575f3d3f679dd6158523c3d86dd408cfcf9e453` |
| `scripts/ci_regression.txt` | 41/43 | `58d102e333c16f9f9a1b233f7a3cddcb10bfaa78b6cb844f16725ccdaaccd3fc` |
| `scripts/ci_protected_paths.txt` | 54/56 | `a3a25179aab495d2fc0d74fcf802e2d44b7405859e1459694f28a14d85d634fc` |
| `scripts/office_verifier_d276.ps1` | 121/135 | `b4bf1ccaabc2b4113dd7b93396d7bc359df250324ec6dcafd2fc80e9db082f51` |
| `superagent/03_briefs/D-276_BRIEF.md` | 63/140 | `a09ed7996f2558c7995423828f40ada0b624b2b646a6478a74bf44ca58389d63` |
| `superagent/03_briefs/D-276_allowlist.json` | 71/80 | `f6f232c4e68cc3b19bca65261d2bc1f455253399c99818875434b579d3ca28d6` |
| `superagent/04_docs_memory_context/qa_reports/D-276.json` | 16/32 | `bbaa70fa795f6a5094ffc78c0a76b8677fc6a2d62424e0965fd41de4705df0b5` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-276** | 2026-12-24 · saglayici ozeti ve inceleme gerekcesinin yalniz ekrana giden kopyasi maskelenir (`redaction.mask_ekran` = `mask_secrets` + D-269 ad=deger); SHA256 ve kapanis bagi ham metinde; ekran "gizli deger maskelendi" yazar; deger yoksa yanit bayt-ayni · konsol `message_contains_secret` reddinde sohbet balonu ve istek alanlari temizlenir · `office_control.py` degismedi · LIMIT SUPERSESSION: redaction 320->330, office_pilot 870->880, office3d_console 770->780 · acik: taninmayan bicim, duz sozcuk parola, `desk-Setup2024` fazla maskesi, ozetteki kontrol anahtari, Windows · bagimsiz inceleme: <SONUC> |
```

## TRAP raporu
T1: allowlist dışı dosya değişmedi. T4: ölçülmeyen sayı yok. T5: en dar pay `ci_regression.txt`, `ci_protected_paths.txt` ve `ci_verify.sh` 2 satır. T6: Linux sonucu CI PASS sayılmadı, verify kaydı yok. T9: mevcut test değişmedi.

## Açık gap'ler
Brief'teki beş madde geçerlidir.
