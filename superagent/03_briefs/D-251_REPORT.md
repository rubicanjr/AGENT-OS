# D-251 RAPOR — genel görev sonucuna ayrı oturumda inceleme

## Gerçek Durum (kanıta bağlı)
Kod ve testler hazır. Kapsam: "İncelet" düğmesi, `GEN-R-<x>` inceleme görevi, sonucun aynı kartta gösterimi. Verify/denetim/merge YAPILMADI. Gerçek sağlayıcıyla ve operatörün Windows makinesinde DENENMEDİ; M4 bu PR ile kapanmaz.

## Ölçümler (kod commit'i `1decfbc950a95e5662efc2f0d6f94d6f72d3e0b5`)
- Linux: `test_pilot_inceleme` 16/16, `test_pilot_genel` 42/42. `7744c0f`'de ayrıca `test_office_pilot` 42/42, `office_control` self-test PASS.
- Tarayıcı, sahte sağlayıcı (`7744c0f`): görev → cevap → İncelet → vazgeç (gönderim 0) → onay → sürüyor → YANLIŞ + gerekçe → Ret → `ON_HOLD/closed_rejected`. Toplam 2 gönderim, ikisi de 1 ACU sınırlı. Yanıttaki HTML düz metin göründü.
- Windows: yalnız CI windows job'unda (gerçek ACL yazımı dahil); sonuç [PR #108](https://github.com/rubicanjr/AGENT-OS/pull/108) son commit kontrollerinde.
- Kimliksiz `git clone --depth 1` + `fetch <sha>` + `checkout`: başarılı; repo public.

## Eşitleme bulgusu (operatör bildirdi, yeniden üretildi)
`sync.push` False dönünce: `submit_general` → `orphan_claim`; `inspect` → `orphan_claim`; `close_task_review` → `pilot_unavailable`. Sonraki her okuma hata verir, sağlayıcı isteği 0. Gönderim hatası `289e849`'da da üretildi. `test_sync_push_error_rollback` hatayı ilk `pull` içindeki `remote_tip`'te verdiği için `.claim` yazılmadan durur. Eşitleme kapalı olduğundan bugün oluşmaz. Düzeltme D-253'te; ondan önce eşitleme AÇILMAZ.

## İnceleme bulguları
Zincir (deepseek): ön `ffa2acd` 0/6/4 → `7744c0f` 0/2/5 → tam ağaç `1decfbc` 0/2/5 (yüksek/orta/düşük).
| Bulgu | Durum |
|---|---|
| r1 O-1 reddedilen gönderimin metni kalıyor | Düzeltildi, I5c/I5d |
| r1 O-2 repo private | Reddedildi: public, kimliksiz klon ölçüldü |
| r2 O-1 eşzamanlı aynı görevde metin silinir | Reddedildi: rezervasyon ve kart aynı `locked()` bölgesinde, ikinci istek mevcut kartı alır; 30 yarışta metin kaybı 0, istisna 0, gönderim 1 |
| r2 O-2 başarısız inceleme yeniden istenemez | Kabul, aşağıda gap |
| r2 D-1 olmayan görevde 503; D-3 meşgulken gereksiz yazım; D-5 metin saklama | Kabul, engellemez |
| r2 D-2 kapanış belgeleri | Bu commit'te eklendi |
| r2 D-4 `alinamadi` yoklamayı durdurur | Reddedildi: ağ/503 `okunamadi`'dır ve yeniden denenir; `alinamadi` kalıcı kart durumudur |

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/office_pilot.py` | 802/815 | `62e1dd9759236d31df38d5b9d4e7be090115f25381f4dfcb4f752c64695c6c13` |
| `tools/office_pilot_review.py` | 117/170 | `385fe6f98fef6226771655496cc9cb305fef555d5a0789a56f9edf787cba7af8` |
| `tools/office_control.py` | 750/775 | `4ff999f0c24d78b13d850f5a27005124abac042c0ac9d5492ea43252e6e84277` |
| `office3d/office3d_console.js` | 636/650 | `e91358fe737f7ce235a12de79bf2b15791ade7da0b3eecd886372b815d4c45b3` |
| `tools/test_pilot_inceleme.py` | 259/330 | `36472564f307103b553a0b0bd6de836e747bc8eb9e22e4d2ca231e6e53ca7c0a` |

## TRAP raporu
T4: Windows süresi ölçülmedi, yazılmadı. T5: limitlerde pay var; artışlar DECISION_LOG'da. T6: verify kaydı yazılmadı. T9: mevcut test değiştirilmedi. T16: soru/cevap/gerekçe journal'da yok (I1).

## Açık gap'ler
- Brief'teki gap'ler aynen: `inceleme_ayni_saglayici`, `inceleme_enjeksiyon`, `inceleme_karti_panoda`, `eski_gorev_metni`, `yarim_kart_kurtarma` (D-252), `sync_push_yarim` (D-253), `inceleme_surerken_mesgul`.
- `[CAPABILITY_GAP: inceleme_tekrari_yok]` inceleme `ON_HOLD` ile biterse o görev için yeniden istenemez; kart "sonuç alınamadı" der, Kabul/Ret çalışır.
- `[CAPABILITY_GAP: metin_saklama]` incelemesi istenmeyen görevin soru metni, 30 günü geçip yeni bir görev gönderilene kadar korunan dizinde kalır.
