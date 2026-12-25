# D-277 RAPOR — pilot_busy metni, yetki beklemesi, masadan kalkış

## Gerçek Durum (kanıta bağlı)
Kod ve testler yama olarak hazır. Bağımsız inceleme, push, PR, verify kaydı ve merge YAPILMADI. Commit yalnız atılacak yerel klonlarda atıldı. Ölçümler Linux'ta, gerçek Chrome ve sahte sağlayıcıyla yapıldı; Windows UNVERIFIED.

## Y-4: pilot_busy
Komut: `node ek277.mjs E277 eski` (taban) ve `node ek277.mjs Y277 yeni` (yama). Açık kart varken ikinci görev gönderildi.

| | Ekran çıktısı | Sağlayıcı POST |
|---|---|---:|
| Taban | `HTTP 409 / error=pilot_busy / (bos)` | 1 |
| D-277 | `HTTP 409 / error=pilot_busy / Gönderilmedi: açık kalmış bir kart var, başka bir istek işleniyor ya da kart onay sırasında değişti. Önce açık karta bakın; hâlâ çalışıyorsa bitmesini bekleyin, sonra yeniden gönderin.` | 1 |

"Gönderilmedi" kesindir: `Busy`, claim yazılmadan ve sağlayıcı çağrılmadan yükselir (`office_pilot.py:791-792, 832-833`).

## Y-5: 401/403 beklemesi
Komut: `node ek277c.mjs E277 eski` ve `node ek277c.mjs Y277 yeni uzun`.

| Ölçülen | Taban | D-277 |
|---|---|---|
| 401 metni | "Anahtarın yetkisi yok; anahtarı denetleyin" | aynı + "Ofis 5 dk arayla yeniden dener; anahtarı değiştirdiyseniz OFIS_KAPAT, sonra OFIS_AC" |
| Sağlayıcı düzeldikten sonraki 60 sn'de okuma | 0 | 0 |
| Kendiliğinden dönüş | ölçülmedi | 298 sn |
| OFIS_KAPAT + OFIS_AC ile dönüş | 6 sn, POST 1 | 6 sn, POST 1 |

403 metni de aynıdır. Bekleme süresi değişmedi.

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
| `office3d_d277_test` | 14/14 | 10 |
| `test_pilot_durum` | 14/14 | 1 (R12) |

- Bilerek konan 8 hatanın hepsi yakalandı.
- Değişmeyen `d213`, `d223`, `d248`, `d254`, `d257`, `d264`, `d267`, harness (70/70) ve `office_binding_check` (76/76) geçti.
- `scripts/ci_verify.sh` atılacak klonda: karar kapısı dışındaki bütün denetimler geçti. Kapıda iki eksik var: DECISION_LOG satırı ve bağımsız inceleme kaydı.
- D-276 ve D-276-ek ile iki sırada da temiz uygulandı; birleşik ağaçta `d276` 12/12, `d277` 14/14 geçti.

## İnceleyicinin bakması gereken yer
- `setTarget` ve `applyPose` değişmedi; yalnız varış satırı. A3 yolda dönen karakteri, A2 oturuşu korur.
- Aynı 409 `pilot_busy` "İncelet" düğmesinde de `render()` üzerinden açıklanır. Durdur kendi metnini kullanır, değişmedi.
- R12'nin süre eşleşmesi: `SINIR["yetki"]` değişirse test düşer, metin de güncellenmelidir.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `office3d/office3d_console.js` | 787/790 | `37091a19042ddfd93a51d470671bba48755381c45a13e79e3469ea378647905f` |
| `office3d/office3d_anim.js` | 241/260 | `b933467dd1ed41974cc3c1e96b45a641e950c92734c8db8dbed0ef36798c179a` |
| `tools/office_pilot_durum.py` | 161/180 | `536bcd3a4c500ca0bd36526b3e8fe78ac9ef08a3746f7b606a2302a3d228eedc` |
| `tools/test_pilot_durum.py` | 315/350 | `4a34d6d5c09151cd189f493b22c89bda51727ffc0d7a39b09e036880809df3a8` |
| `scripts/office3d_d277_test.mjs` | 61/80 | `95ad64cd6f4cbfed0f2ac62748065581d8bb641e97306fdd9f463cb65fa036f6` |
| `scripts/ci_verify.sh` | 90/90 | `2d254477ca6fc10e216b2ee37944ac7545d96389f040631abbde7bd53d46273d` |
| `scripts/ci_regression.txt` | 42/43 | `8292ece8d36b182a93f06d0803d39ba09aaac3985a67f6022818c26dc42c1d69` |
| `scripts/office_verifier_d277.ps1` | 121/135 | `f1b52d8780221a761d2bc7407e20caa068a7147a761d1f5e23edfc0368e7ee5a` |
| `superagent/03_briefs/D-277_BRIEF.md` | 56/140 | `c6808c143c51e767287afaf37714522f045cbb17699df18d8330e0b432c7dd54` |
| `superagent/03_briefs/D-277_allowlist.json` | 62/80 | `7bd170f5b86e05cac328a85f5b71e0f858d74c667d7de1b46952f27c6324494e` |
| `superagent/04_docs_memory_context/qa_reports/D-277.json` | 16/32 | `54161454decb64d79f88eb3e76d7ca7d01b99a0ee7e9f8ec8facee0798818623` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-277** | 2026-12-24 · konsol `pilot_busy` reddini aciklar (gonderilmedi, acik karta bakin); 401/403 satiri 5 dk araligi ve anahtar degisince OFIS_KAPAT/OFIS_AC adimini yazar; `office_control.py` ve bekleme suresi degismedi · kalkis karesi atlanmiyor (olculdu: 3 kare, 451 ms; prova cekimi 2,5 sn araliktaydi); varista `posePrev` "stand": karakter bosluga oturup ikinci kez kalkmaz · LIMIT SUPERSESSION: office3d_console 770->780 · acik: GLB sahnesi, seyrek cekim, Windows · bagimsiz inceleme: <SONUC> |
```

## TRAP raporu
T1: allowlist dışı dosya değişmedi. T4: ölçülmeyen sayı yok. T5: en dar pay `ci_verify.sh` 2 satır; D-276 ile birlikte 1 satır. T6: Linux sonucu CI PASS sayılmadı, verify kaydı yok. T9: mevcut test değişmedi.

## Açık gap'ler
Brief'teki dört madde geçerlidir.

## Kapanış: bağımsız inceleme (deepseek, 2 tur; son `270a700` yüksek 0, orta 0, düşük 5)
- İlk tur O-1 (yanıltıcı yönerge: operatör uçuştaki kartı kapatabilirdi) metin düzeltmesiyle kapandı; delta doğruladı.
- O-1..O-5 (delta) kabul: metin kesinliği, test pin kapsamı, verifier şablonu — fail-closed, güvenlik etkisi yok; `mesgul_nedeni` sunucu ayrımı ayrı karar adayı.
- Y-6 ölçümü: uygulama kare atlamıyordu, prova çekimi seyrekti; asıl bulunan gerçek hata (BUILDER boşluğa oturup iki kez kalkıyordu) düzeltildi.
- Windows: UNVERIFIED.

## Merge öncesi düzeltme (2026-12-25)
- Ret, açık kalmış kart (`access_denied`, `missing_session`, `result_timeout` gibi) yüzünden de gelir; "birkaç saniye bekleyin" bu durumda yanlış yönlendiriyordu. Metin üç nedeni de yazar ve önce karta baktırır. Kart kapatmayı önermez (O-1 korunur).
- B1 beklentisi yeni metne genişletildi; eski metinde düşer. `office3d_d277_test` 14/14. Bu değişiklik bağımsız delta inceleme bekler.
