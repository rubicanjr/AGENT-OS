# D-252 RAPOR — yarım kalan pilot kartının aynı oturumdan toplanması

## Gerçek Durum (kanıta bağlı)
Kod ve testler hazır. Verify/denetim/merge YAPILMADI. Gerçek sağlayıcıyla ve operatörün Windows makinesinde DENENMEDİ; canlı kabul brief'teki üç adımla merge sonrasında yapılır.

## Ölçümler (kod commit'i `be0dcfba1a07cff8b204c258770a4a764ce3b987`)
- Linux: `test_pilot_kurtarma` 30/30, `test_office_pilot` 42/42, `test_pilot_genel` 42/42, `test_pilot_inceleme` 16/16, `office_control` 62 OK.
- `scripts/ci_verify.sh` yerelde: self-test'ler geçti; tek FAIL `node >=18`, yerel makinede node yok. JS dosyası değişmedi; yetkili ölçüm CI'dadır.
- Yamayı yazan oturumun bildirimi: koda bilerek konan 19 hatanın 17'sinde testler düştü, 2'sinde test süre sınırını aştı. Bu oturumda yeniden ölçülmedi.
- Windows: yalnız CI windows job'u. Sonuç [PR #109](https://github.com/rubicanjr/AGENT-OS/pull/109) son commit kontrollerinde; yeşil olmadan merge YOK.

## İnceleme bulguları
Zincir (deepseek): ön inceleme 0/5/4 → son inceleme `be0dcfb` 0/2/4 (yüksek/orta/düşük). Ön incelemenin 9 bulgusu işlendi; son inceleme O-4'ü kısmen kapalı, beyanlı risk sayar.
| Bulgu | Durum |
|---|---|
| ORTA-1 90 sn'yi aşan gönderimde kart belirsiz olur, soru metni silinir, istek hata döner | Kabul. Hata çıkışını R8 ölçer (`assertRaises(ValueError)`); servis onu `pilot.ERRORS` ile yakalar ve 503 döner. Belirsiz kartın sonucu olmadığı için incelettirilecek bir şey yoktur; metnin silinmesi D-251 kuralıdır. Kart `terminated` ve oturum kimliğiyle kapatılır. Metin kaybı aşağıda gap |
| ORTA-2 ayar/ağ hatasında tavan yok, kart başına kalıcı iş parçacığı | Kabul edilen risk (`sinirsiz_bekleme`). İzleyici sayısı bekleyen kart sayısıyla sınırlıdır ve bekleyen kart yeni görevi engeller; 10 dakikadan sonra istek 30 sn'de birdir |
| D-1 yarışta `yerel_hata` yazılabilir | Kabul; kart durumu doğru kalır |
| D-2 `UYARI` ve `gorulen` budanmaz | Kabul; büyüme görev sayısıyla sınırlı, servis yeniden başlayınca sıfırlanır |
| D-3 `KOTA_KABUL` bayrağı | Kabul; bu PR kota kuralını içerir, bayrak bu davranışı sabitler |
| D-4 bitiş notu üretilemezse sessiz | Kabul; kart sonucu etkilenmez |

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/office_pilot.py` | 842/850 | `c45195c6a71e9bbbdee3d2f476b49e6cafc276599d84a3ab64c27ac667a36563` |
| `tools/office_pilot_kurtarma.py` | 164/190 | `d9eaa4f009f54bcb8ee25c2ab620b3f58e5fa13eaad4435a087bc84093cac04e` |
| `tools/office_control.py` | 752/760 | `55433b68c73e8bb83da01ba8c7bf018ad7a97aa7617f76ebe5af57b3d91066ad` |
| `tools/test_pilot_kurtarma.py` | 601/640 | `3790be5d59f06869740b04055cb5eed16053f0ea3452e3a72732a1ddbaa6e982` |

## TRAP raporu
T1: `office_pilot.py` değişikliği brief §3-§4 ile sınırlı. T4: süre ve sayaç değerleri tasarım payıdır, ölçüm değil. T5: limit artışları DECISION_LOG'da. T6: verify kaydı yazılmadı. T9: mevcut test dosyaları değişmedi.

## Açık gap'ler
- Brief'teki gap'ler aynen geçerlidir.
- `[CAPABILITY_GAP: yavas_gonderim_metni]` gönderim 90 sn'yi aşarsa kart belirsiz olur ve soru metni silinir; geç gelen oturum kimliği karta yazılmaz, operatör sağlayıcı ekranından bulur.
