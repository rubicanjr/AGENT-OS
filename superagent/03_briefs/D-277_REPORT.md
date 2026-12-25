# D-277 RAPOR — pilot_busy metni, yetki beklemesi, masadan kalkış

## Gerçek Durum (kanıta bağlı)
PR #123 açık; bağımsız inceleme `d8c166b` için yapıldı. Verify kaydı ve merge YAPILMADI. Ölçümler Linux'ta, gerçek Chrome ve sahte sağlayıcıyla yapıldı; Windows UNVERIFIED.

## Y-4: pilot_busy
Komut: `node ek277.mjs E277 eski` (taban) ve `node ek277.mjs Y277 yeni` (yama). Açık kart varken ikinci görev gönderildi.

| | Ekran çıktısı | Sağlayıcı POST |
|---|---|---:|
| Taban | `HTTP 409 / error=pilot_busy / (bos)` | 1 |
| D-277 | `HTTP 409 / error=pilot_busy / Gönderilmedi: açık kalmış bir kart var, başka bir istek işleniyor ya da kart onay sırasında değişti. Önce açık karta bakın; hâlâ çalışıyorsa bitmesini bekleyin. Oturumun bitmesi yetmeyebilir: kart sonuçlanmadan yeni görev gönderilemez.` | 1 |

"Gönderilmedi" kesindir: `Busy`, claim yazılmadan ve sağlayıcı çağrılmadan yükselir (`office_pilot.py:777, 813`).

## Y-5: 401/403 beklemesi
Komut: `node ek277c.mjs E277 eski` ve `node ek277c.mjs Y277 yeni uzun`.

| Ölçülen | Taban | D-277 |
|---|---|---|
| 401 metni | "Anahtarın yetkisi yok; anahtarı denetleyin" | aynı + "Ofis 5 dk arayla yeniden dener, 24 saat sonra durur; anahtarı değiştirdiyseniz OFIS_KAPAT, sonra OFIS_AC" |
| Sağlayıcı düzeldikten sonraki 60 sn'de okuma | 0 | 0 |
| Kendiliğinden dönüş | ölçülmedi | 298 sn |
| OFIS_KAPAT + OFIS_AC ile dönüş | 6 sn, POST 1 | 6 sn, POST 1 |

403 metni de aynıdır. Bekleme aralığı değişmedi; metin artık 288 x 300 sn = 24 saatlik tavanı da söyler.

## Y-6: BUILDER kalkışı
Komut: `node ek277.mjs ...`; her `requestAnimationFrame` karesinde mover durumu ve `Page.startScreencast` görüntüleri kaydedildi. Bu makinede GPU yok, kare aralığı yaklaşık 0,2 sn.

| Evre (durdurma sonrası) | Taban | D-277 |
|---|---|---|
| Masada ayağa kalkma | 3 kare, 451 ms | 3 kare, 427 ms |
| Girişe yürüme | 11 kare, 2.176 ms | 11 kare, 2.056 ms |
| Varışta | 4 kare: **boşluğa oturup yeniden kalkıyor** | 4 kare: ayakta |

- **Neden görünmedi:** uygulama kareyi atlamıyor; kalkış ekran akışında var (`y6_eski_serit.png`). İkinci prova çekimi `film(s, "durdurma", 9, 2500)` ile iki kare arasında en az 2,5 sn bekliyordu; kalkışın tasarım süresi 0,4 sn (`SIT_T`), kalkış ve yürüyüş toplamı 1,6 sn.
- **Katkı:** kart SYSTEM'e geçince BUILDER ilk kalkış karesinde maviden griye dönüyor (opaklık 0,45).
- **Bulunan gerçek hata:** varışta `posing = 0` yapılırken `posePrev` "sit" kalıyordu. İkinci provanın 4. karesindeki çömelmiş gri figür budur. Tek atamayla düzeldi.
- 60 kare/sn hızda kalkış 24 karedir; bu değer testte ölçüldü, ekranda ölçülmedi.

## Testler
| Test | Yeni kod | Eski kodda düşen |
|---|---:|---:|
| `office3d_d277_test` | bu VM'de node yok; Chrome/gerçek-DOM uyarlaması 15/15 (orijinal 14 + ek XSS, resmi sayılmaz) | 10 |
| `test_pilot_durum` | 14/14 | mutasyon: 24-saat beklentisi eklenince önce FAIL, üretim metni düzeltince PASS |

- Bilerek konan 8 hatanın hepsi yakalandı.
- Bu ayrık dalda `d264` ve `d267` test dosyaları yoktur; `ci_verify.sh` içindeki iki yabancı çağrı çıkarıldı. Genel varlık taraması: `ci_verify.sh` 20 dosya referansı, `ci_verify.ps1` 11 dosya referansı ve `ci_regression.txt` 34 modül için eksik yok.
- Bu VM'de node olmadığı için tam `ci_verify.sh` resmi biçimde koşulamadı. Python regresyonu ve karar testi ayrıca ölçüldü; kapıda beklenen iki eksik DECISION_LOG satırı ve taze bağımsız incelemedir.
- D-276 ve D-276-ek ile iki sırada da temiz uygulandı; birleşik ağaçta `d276` 12/12, `d277` 14/14 geçti.

## İnceleyicinin bakması gereken yer
- `setTarget` ve `applyPose` değişmedi; yalnız varış satırı. A3 yolda dönen karakteri, A2 oturuşu korur.
- Aynı 409 `pilot_busy` "İncelet" düğmesinde de `render()` üzerinden açıklanır. Durdur kendi metnini kullanır, değişmedi.
- R12'nin süre eşleşmesi: `SINIR["yetki"]` değişirse test düşer, metin de güncellenmelidir.

## PR hazırlığı (2026-12-25, ayrık master dalı)
- P0 düzeltmesi: `ci_verify.sh` içindeki D-264/D-267 çağrıları çıkarıldı; D-277 satırı korundu.
- P2 düzeltmesi: yetki metnine gerçek tavan eklendi. Hesap: `SINIR["yetki"]=(288,300)`, 288 x 300 sn = 24 saat (`office_pilot_kurtarma.py:14,106-109`). Test önce FAIL (`exit=1`), metin düzeltildikten sonra PASS (`exit=0`, 14 OK).
- Bu rapordaki satır/SHA256 tablosu ayrık ağaçta yeniden ölçüldü. Bağımsız inceleme eski zincir SHA `270a700` içindir; yeni head için taze inceleme zorunludur.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `office3d/office3d_console.js` | 757/790 | `b46f8596d76be3efd78d4c09c94cb531019785a0a80de8bbf2615f9ade2cc22b` |
| `office3d/office3d_anim.js` | 241/260 | `b933467dd1ed41974cc3c1e96b45a641e950c92734c8db8dbed0ef36798c179a` |
| `tools/office_pilot_durum.py` | 161/180 | `12c7a2231a05072a44b4e3b7090828568d9eec485ec3e633079456893af3a350` |
| `tools/test_pilot_durum.py` | 317/350 | `5ee6f3c90a0c6b727e452ceaf18637ea4c1a99b321251c174c4128f029dd541c` |
| `scripts/office3d_d277_test.mjs` | 61/80 | `dd165a7455cd8784d6a0403d285b68d140894219767bfa34e75f76f3652c73dc` |
| `scripts/ci_verify.sh` | 86/90 | `d498244ff132e13fe1f932830d6427146fefa4e4552848589cb3c7c0be5ebd6c` |
| `scripts/ci_regression.txt` | 34/43 | `512f1a24a0b007a0dcffe622935d11c83c18f425d263123e7b2c759eaed8dcf1` |
| `scripts/office_verifier_d277.ps1` | 121/135 | `f1b52d8780221a761d2bc7407e20caa068a7147a761d1f5e23edfc0368e7ee5a` |
| `superagent/03_briefs/D-277_BRIEF.md` | 56/140 | `c6808c143c51e767287afaf37714522f045cbb17699df18d8330e0b432c7dd54` |
| `superagent/03_briefs/D-277_allowlist.json` | 62/80 | `97d108747be6b169cbde979bd5573250169cba7735b3f76932e2ba0d32d9f342` |
| `superagent/04_docs_memory_context/qa_reports/D-277.json` | 16/32 | `834700657db349a0fcbca23b9689e49147776b199c1d0e4e0e2b5d4ebf840732` |

## DECISION_LOG satır önerisi (ilk taslak; güncel satır DECISION_LOG'da)
```
| **D-277** | 2026-12-24 · konsol `pilot_busy` reddini aciklar (gonderilmedi, acik karta bakin); 401/403 satiri 5 dk araligi, 24 saat tavani ve anahtar degisince OFIS_KAPAT/OFIS_AC adimini yazar; `office_control.py` ve bekleme suresi degismedi · kalkis karesi atlanmiyor (olculdu: 3 kare, 451 ms; prova cekimi 2,5 sn araliktaydi); varista `posePrev` "stand": karakter bosluga oturup ikinci kez kalkmaz · acik: GLB sahnesi, seyrek cekim, Windows, resmi node, hint tekillestirme; bagimsiz inceleme: <SONUC> |
```

## TRAP raporu
T1: allowlist dışı dosya değişmedi. T4: ölçülmeyen sayı yok. T5: en dar pay `ci_verify.sh` 4 satır (86/90); limit aşımı ve sessiz limit artışı yok. T6: Linux sonucu CI PASS sayılmadı, verify kaydı yok. T9: mevcut test değişmedi.

## Açık gap'ler
Brief'teki dört madde geçerlidir. Ek açık gap'ler: sunucu `hint` ile konsol `MESGUL` metni çift kaynak (P3); bilinmeyen/özel olmayan hatalarda `hint` ekrana girmiyor (P3); orijinal `office3d_d277_test.mjs` bu VM'de node olmadığı için resmi sayılmadı.

## Kapanış: bağımsız inceleme (deepseek, 2 tur; son `270a700` yüksek 0, orta 0, düşük 5)
- İlk tur O-1 (yanıltıcı yönerge: operatör uçuştaki kartı kapatabilirdi) metin düzeltmesiyle kapandı; delta doğruladı.
- O-1..O-5 (delta) kabul: metin kesinliği, test pin kapsamı, verifier şablonu — fail-closed, güvenlik etkisi yok; `mesgul_nedeni` sunucu ayrımı ayrı karar adayı.
- Y-6 ölçümü: uygulama kare atlamıyordu, prova çekimi seyrekti; asıl bulunan gerçek hata (BUILDER boşluğa oturup iki kez kalkıyordu) düzeltildi.
- Windows: UNVERIFIED.

## Merge öncesi düzeltme (2026-12-25)
- Ret, açık kalmış kart (`access_denied`, `missing_session`, `result_timeout` gibi) yüzünden de gelir; "birkaç saniye bekleyin" bu durumda yanlış yönlendiriyordu. Metin üç nedeni de yazar ve önce karta baktırır. Kart kapatmayı önermez (O-1 korunur).
- B1 beklentisi yeni metne genişletildi; eski metinde düşer. `office3d_d277_test` 14/14. Bu değişiklik bağımsız delta inceleme bekler.

## Tam inceleme (deepseek, `501c20e`: yüksek 0, orta 1, düşük 3)
- O-1 kapandı: eski kayıt ve rapor bu incelemeninkiyle değişti.
- O-2 (verifier `tests` davranış testlerini saymıyor), O-4 (`pilot_busy` durdurma yolundan da gelebilir) açık takip maddeleridir; o turda kod değişmedi.

## PR #123 bulgusu (Devin Review, `82c6ab6`)
- Metin "bitmesini bekleyin, sonra yeniden gönderin" diyordu. `result_timeout` gibi sonucu alınamayan kart oturum bitince de ON_HOLD/belirsiz kalır; `office_pilot.py:368` kartın durumuna bakar ve yeni gönderim aynı 409'u alır. Metin bunu söyler; kart kapatmayı önermez (ilk tur O-1 korunur).
- B1 artık metnin tamamını pinler; O-3 kapandı.

## Son inceleme (deepseek, `d8c166b`: yüksek 0, orta 1, düşük 3)
- O-1 (kayıt eski kodu kapsıyordu) bu incelemenin kaydıyla kapandı. D-2'nin rapor kısmı düzeltildi; brief'teki eski satır numaraları (`791-792`, `832-833`) açık, güncel yerler `777` ve `813`.
- D-1 (verifier `tests` davranış testlerini saymıyor) ve D-3 (`pilot_busy` metni inceleme yolunda da görünebilir) açık takip maddesidir.
