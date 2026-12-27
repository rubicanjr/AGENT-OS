# D-260 — Aynı görev kimliği farklı metinle gelirse açık ret

Taban: `master` `7405d09b634c594b49725dc3e50b4918e1b9f79f` + D-257 ve D-254 (`taban-7405d09-D257-D254.patch`). Satır numaraları bu tabana göredir.

## KARAR ID
D-260 · FULL_SECURE (korunan pilot ve kontrol yolları).

## ROL
ARCHITECT + BUILDER: Devin. Bağımsız inceleme zorunlu, uygulamadan önce YAPILMADI. Merge operatörün.

## HEDEF
Var olan bir GEN kimliği başka metinle gönderilirse operatör açık bir ret görür ve ilk görevin soru kaydı bozulmaz.

## KANIT
- `tools/office_pilot.py` `_gonder`: kimlik varsa metne bakmadan eski kartı döndürüyordu. Denemelerin hepsinde ikinci istek uyarısız 200 aldı.
- `submit_general`: soru metnini kilidin dışında, kimlik alınmadan önce yazıyordu. Kaybeden istek kazananın dosyasını ezdi: iki sekmede 28/30, iki serviste 20/30.
- Çift oturum oluşmadı; her turda gönderim 1.

## TASARIM
1. `_gonder`: kimlik varsa kartın `report` değeri (metnin SHA256 özeti) yeni metnin özetiyle karşılaştırılır. Farklıysa `Conflict`, aynıysa bugünkü gibi var olan kart. Denetim "pilot meşgul" denetiminden öncedir.
2. `submit_general`: soru metnini yalnız kimliği ilk alan yazar; günlük kilidi içinde ve rezervasyondan hemen önce. Gönderim hata verirse yalnız yazan siler.
3. `run_intent`: `Conflict` için 409 `task_text_conflict`; `tail` alanında "Bu görev numarası başka bir metinle kullanılmış; yeni numara verin." Konsol `tail` alanını zaten gösterir, konsol dosyası değişmez.
4. Günlük şeması, onay akışı, inceleme bağı, izleyici, `durum` ve `/pilot` değişmez. Metin ve ACU günlüğe yazılmaz.

**Karşılaştırılacak kayıt yoksa: ret.**

| Durum | Sonuç |
|---|---|
| Soru dosyası silinmiş, kartın özeti var | Karşılaştırma özetten yapılır; normal davranış |
| D-258 aracının soru metni olmadan kurtardığı kart (`SORU_YOK` özeti) | Aynı metin dahil her metin 409; yeni kimlik istenir |
| Günlükteki özet boş ya da bozuk | Günlük bütünüyle okunmaz; 503, gönderim yok |

**Taslaktan sapma.** Taslak, metni kart yazıldıktan sonra ve kilidin dışında yazıyordu. Bu, D-258'in `test_k02` ve `test_k08` testlerini düşürdü: ofis rezervasyondan sonra ölürse araç soruyu diskteki dosyadan kurtarır. Metin bu yüzden rezervasyondan önce, kilit içinde yazılır. Bedeli, dosya yazımı ve Windows izin ayarı süresince kilidin tutulmasıdır; aynı kilit bugün de `git ls-remote` boyunca tutulur.

## DONDURULMUS
Allowlist dışındaki her dosya; özellikle konsol, eşitleme, kurtarma, durdurma, kilit ve inceleme modülleri.

## TRAP LISTESI
T1-T16 geçerlidir. Özellikle T4, T5, T6, T9.

## LIMIT + HEDEF
Sınırlar allowlist'tedir. LIMIT SUPERSESSION: `office_pilot.py` 850->870, `DECISION_LOG.md` 362->370. Neden: +9 satır kod ve D-255/D-259 satırlarına pay.

## ARTEFAKT LISTESI
Allowlist'teki `unfrozen` yolları.

## SELF-TEST LISTESI
`tools/test_pilot_tekrar.py`; sağlayıcı sahte.
- R1: aynı metin, aynı kart; dosyalar bayt bayt aynı.
- R2: farklı metin (tek karakter, boşluk, büyük harf dahil) 409; dosyalar bayt bayt aynı.
- R3: iki sekme, tek servis, aynı anda.
- R4: iki servis süreci, aynı anda.
- R5: sonucu gelmiş, durmuş ve kapanmış kart.
- R6: iş sürerken yeni kimlik `pilot_busy`; dosya kalmaz.
- R7: soru kaydı istekten önce yazılır; yazılamazsa görev yine gider; gönderim hata verirse dosya kalmaz.
- R8: inceleme yeniden istenince aynı kart.
- R9: servis yeniden açılınca.
- R10: D-258 ile kurtarılan kart, metni bilinen ve bilinmeyen.
- R11: soru dosyası yok; günlük özeti bozuk.
- R12: soru dizini yarışı ya da izin hatası; kalan dizinler yine açılır, başkasının açtığı soru dizininin izni bir kez kurulur.
- R14: aynı davranış gerçek Windows ACL'siyle; yalnız windows CI'da ölçer.
- R13: günlüğe yazılan görevin sorusu sonraki hatada silinmez; başka görevlerin taze sorusu korunur.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: acu_farki]` ACU kartta tutulmaz. Aynı metin farklı ACU ile gelirse var olan kart döner; bugün üst sınır 1 olduğu için etkisi yok.
- `[CAPABILITY_GAP: windows]` Süreç yarışları ve kilit içindeki izin ayarının süresi yalnız CI'da ölçülecek.
- `[CAPABILITY_GAP: ret_onaydan_sonra]` Ret, onay penceresinden sonra gelir; onay isteğinde kimlik denetimi yok.
- `[CAPABILITY_GAP: silme_yarisi]` Rezervasyon dosyası hiç açılamazsa, kilit bırakıldıktan sonra yapılan silme aynı kimliği o anda alan başka sekmenin soru kaydını silebilir. Yalnız "İncelet" etkilenir.
- `[CAPABILITY_GAP: ortak_kok_izni]` Var olan ortak kök klasörün (`token_dir`) izni bu işte denetlenmez ve değiştirilmez: değişiklik alt dosyalara yayılır; `receipts()` da aynı kökü değiştirmez. Soru metninin alt klasörleri ve dosyası kendi iznini alır. Windows'ta kökün kendisi UNVERIFIED.
- `[CAPABILITY_GAP: kismi_gunluk_yazimi]` Kart günlüğe yazılıp `append_card` hata verirse ve günlük geri kesilemezse kart kalır, soru metni silinir. Görev gönderilmemiştir; yalnız "İncelet" etkilenir. Ölçülmedi.
- `[CAPABILITY_GAP: review_provenance]` İnceleme kaydının ayrı bir inceleyiciden geldiği makineyle kanıtlanmaz (D-220).

## REDDEDILENLER
- Yeni kimliği kendiliğinden üretmek: operatörün bilmediği ikinci iş ve harcama doğurur.
- Farkı yalnız konsolda denetlemek: iki sekme ve bayat ekran geçer.
- `SORU_YOK` kartında aynı metni kabul etmek: aynı olduğu kanıtlanamaz.

## CIKTI
Yama ve `D-260_REPORT.md`. Commit, PR ve canlı deneme bu işin dışındadır.
