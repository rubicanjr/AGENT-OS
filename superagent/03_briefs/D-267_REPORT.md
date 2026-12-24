# D-267 RAPOR — konsoldan girilen gizli değer reddedilir

## Gerçek Durum (kanıta bağlı)
Kod ve testler yama olarak hazır. Bağımsız inceleme, commit, verify kaydı ve merge YAPILMADI. Ölçümler Linux'ta, uydurma değerlerle yapıldı; Windows ve gerçek tarayıcı ölçülmedi.

## Taban ve sıra
Yama iki dalı da ister: `4909998` + D-264 ve `d-261-maskeleme` (`bce3ae8`). `tools/redaction.py` yoksa kontrol servisi açılmaz.
- D-261 ile D-264 birleşince yalnız `DECISION_LOG.md` çakışıyor (iki dal da sona satır ekliyor; ikisi de kalır). `ci_regression.txt` ve `ci_protected_paths.txt` iki dalda da değişti, kendiliğinden birleşti.
- D-267 yaması hem yalnız D-264'lü ağaca hem D-261 ile birleşmiş ağaca temiz uygulanıyor. Çalışması için D-261 gerekir.

## Değerin gittiği yerler (gerçek HTTP; git ve sağlayıcı sahte)
G = günlük ve `/events`, C = git commit mesajı, S = sağlayıcı ve soru dosyası, Y = HTTP yanıtı, M = makbuz dosyası, - = biçim kuralı zaten reddediyor ya da değer yazılmıyor.

| Biçim | emit görev | emit eylem | emit ayrıntı | commit | sohbet | genel görev | kapanış kanıtı | D-267 ile |
|---|---|---|---|---|---|---|---|---|
| `sk-`, `ghp_`, `xoxb-` | G Y | G Y | G Y | C | C Y | S | G M Y | Hepsi ret |
| `Bearer ...` | - | - | G Y | C | C Y | S | - | Hepsi ret |
| Slack webhook adresi | - | - | G Y | C | C Y | S | - | Hepsi ret |
| `postgres://ad:parola@` | - | - | - | - | - | S | - | Hepsi ret |
| `Server=..;Password=..` | - | - | - | - | - | S | - | Hepsi ret |
| Özel anahtar (PEM) | - | - | - | - | C Y | S | - | Hepsi ret |
| `api_key=...` | - | - | - | - | - | S | - | **Açık kaldı** |
| JWT (`eyJ...`) | - | G Y | G Y | C | C Y | S | G M Y | **Açık kaldı** |

`AKIA...` biçimi tabloda yok; ret testlerinde (S1-S4) var. Konsol ekranı `emit` ayrıntısını sabit yazar; o alana serbest metin yalnız doğrudan HTTP isteğiyle gelir.

## Yanlış ret

| Girdi | Denenen | Reddedilen |
|---|---:|---:|
| Rastgele GEN kimliği | 200.000 | 0 |
| Rastgele D205 kimliği | 200.000 | 0 |
| Rastgele 40 haneli SHA | 200.000 | 0 |
| Rastgele SHA256 | 200.000 | 0 |
| Rastgele `devin-` oturum kimliği | 200.000 | 0 |
| Depodaki dosya yolları | 893 | 0 |
| Depodaki günlük olayları | 10 | 0 |
| Depodaki metin satırları (Türkçe belgeler ve kod) | 107.183 | 26 |

26 satırın hepsi maskeleme testlerindeki, model kaydındaki ya da D-261 belgelerindeki uydurma anahtar örneğidir; düz metin yok.

**Bilinen yanlış ret:** `sk-` ile biten sözcük, büyük harf ve rakam karışık devam ederse reddedilir: `task-ABCD1234`, `desk-Setup2024`, `risk-Analizi2024x`. `task-1a2b3c4d5e` kabul edilir. Kural D-261'dendir (`redaction.py` `_TOKEN`); GEN kimlikleri büyük harfli olduğu için etkilenmez.

## Testler

| Ölçüm | Yeni kod | Eski kod |
|---|---|---|
| `test_gizli_girdi` | 8/8 | 7'si düşüyor (S1-S7) |
| `office3d_d267_test` | 3/3 | K2 düşüyor |
| Bilerek konan 11 hata | 11'i yakalandı | - |

S8, K1 ve K3 korunması gereken davranışı ölçer: eski günlük bayt bayt aynı kalır ve okunur, konsol metni zaten gösterir. S7 eski kodda yalnız `_gizli` olmadığı için düşer.
`scripts/ci_verify.sh`, birleşmiş ağaca uygulanan yama atılacak bir yerel klonda commit edilerek koşuldu. Karar kapısı dışındaki bütün denetimler geçti (`office_control` 62, `test_office_pilot` 42, `genel` 42, `redaction` 37, `kurtarma` 30, `durdur` 23, `inceleme` 16, `kilit` 15, `durum` 13, `tekrar` 11, `iz` 11, CORS, office3d testleri). Karar kapısında iki eksik var: DECISION_LOG satırı ve bağımsız inceleme kaydı.

**Verifier `tests`:** kapı en az bir regresyon modülü ister; en kısası `office_stream` yazıldı. `test_gizli_girdi` aynı işte `ci_regression.txt` ile koşar, ikinci kez eklenmedi.

## İnceleyicinin bakması gereken yer
- `approval` ve `detail_nonce` taranmaz. İkisi de sunucunun verdiği değerle eşleşmezse istek düşer; bu yüzden günlüğe kullanıcı metni taşıyamazlar.
- Ret, bekleyen onayı da düşürür (var olan `reject` davranışı).
- `_commit` içindeki eski kontrol anahtarı denetimi artık ikinci savunmadır; silinmedi.
- Yeni alan: servis kendi `DEVIN_API_KEY` değerini istekte arar. Değer yalnız karşılaştırılır, yazılmaz.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/office_control.py` | 790/800 | `c9bd40f7b65413e0a4783eb2214c212313e0497050528786fb14612cc7cc8c73` |
| `office3d/office3d_chat.js` | 140/150 | `571d1c4eb1ee133bc114ae9dba500063797a785527734c2d17e19e1903fcd1e3` |
| `tools/test_gizli_girdi.py` | 153/200 | `011617e6ed7236ecac2bd25e0643521717974f701695bd11da4f12250d32edd2` |
| `scripts/office3d_d267_test.mjs` | 43/60 | `e074c2df568095c0fb14f25b0f06e7bf5e9f5d3c8bb0918c65edf2518b574240` |
| `scripts/ci_verify.sh` | 87/90 | `b8bd692d554ba729424ad5d1a60c97816b16950d09a7582c3526775088689c0b` |
| `scripts/ci_regression.txt` | 40/42 | `3b6db78c109efec0ef79bac119d61bf53263c6bdd435494b3af0cba48d55b08c` |
| `scripts/ci_protected_paths.txt` | 53/56 | `b8b1fba7d0ffc4bc0b51d8a386b9e3239f8d7c1fca7b409eb13a216f771386c3` |
| `scripts/office_verifier_d267.ps1` | 121/135 | `042299d3d940a14c1f2233490e76f25e37d6f79835de1b44ed11d7f81503bddf` |
| `superagent/03_briefs/D-267_BRIEF.md` | 63/130 | `f3edf1652c83680183af17ff2207d9ebac37a5186e0e27b496c17c14a9f27216` |
| `superagent/03_briefs/D-267_allowlist.json` | 61/80 | `096e829b0486f0b84811d2a6b7909ead64bcdb678fbc8485065c90ea6048b13a` |
| `superagent/04_docs_memory_context/qa_reports/D-267.json` | 16/32 | `c4d004f98cd5c45db6689f30674b9e6c5619a74d74ccb71b2dd279cb355751ca` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-267** | 2026-12-24 · konsol isteginde anahtar bicimli deger ya da servisin kendi anahtari varsa istek kayit, onay, alt surec ve saglayicidan once 400 `message_contains_secret` ile reddedilir; maskeleme yok; kapsam emit, commit, sohbet, genel gorev metni, kapanis kaniti; kalip D-261 `has_secret` · var olan gunluk degismez · LIMIT SUPERSESSION: office_control 785->800, ci_regression 38->42, ci_protected_paths 54->56 · acik: JWT ve ad=deger, dogrudan `office_stream --emit`, eski kayitlar, Windows ve gercek tarayici · bagimsiz inceleme: <SONUC> |
```

## TRAP raporu
T1: allowlist dışı dosya değişmedi. T4: ölçülmeyen sayı yok. T5: en dar pay `ci_verify.sh` 3 satır. T6: Linux sonucu PASS sayılmadı, commit ve verify kaydı yok. T9: var olan test değişmedi.

## Açık gap'ler
Brief'teki beş gap geçerlidir.

## Kapanış: bağımsız inceleme (deepseek, `1f622bd`: yüksek 0, orta 1, düşük 5)
- İnceleyici testleri koşmadı. Ana oturum `test_gizli_girdi`'yi koştu (8/8, Linux); `office3d_d267_test` yalnız yazan oturumda koştu (3/3), CI'da yeniden ölçülecek.
- O-1 kabul: `desk-Setup2024` gibi adlar da reddedilir. Hiçbir şey yazılmadan durur, operatör adı değiştirir. GEN kimlikleri etkilenmez.
- O-2, O-4 kabul: salt okunur `/pilot` yollarında serbest metin yoktur; JSON `bytes` üretmez.
- O-3 kabul: yeni test `ci_regression.txt` ile koşar (D-262: aynı test iki kez koşmaz).
- D-1, D-2 beyanlı. D-261 bu karardan önce merge edilmelidir.
