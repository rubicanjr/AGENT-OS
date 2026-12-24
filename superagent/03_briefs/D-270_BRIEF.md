# D-270 — Kimliksiz kartta kapanış, yazılan oturum sağlayıcıdan okunmadan olmaz

Taban: `d-269-ad-deger` `bcefc0e6ae800915e29196ede8b608f3dbe0bcc0`. İlk sürüm `a8ea0a7` üzerinde yazıldı; ikinci sürüm bağımsız incelemenin O-1, O-2, D-1 ve D-2 bulgularını, bu üçüncü sürüm delta incelemenin O-1, D-2, D-3 ve D-4 bulgularını kapatır.

## KARAR ID
D-270 · FULL_SECURE (korunan pilot yolu).

## ROL
ARCHITECT + BUILDER: Devin. İlk sürümün bağımsız incelemesi: yüksek 0, orta 2, düşük 4. İkinci sürümün delta incelemesi: orta 1, düşük 4 (yüksek bildirilmedi). Üçüncü sürümün delta incelemesi zorunlu, YAPILMADI. Merge operatörün.

## HEDEF
Kartta oturum kimliği yokken `terminated` yanıtı, yazılan oturum sağlayıcıda gerçekten bitmişse kartı kapatır. Diğer her durumda kart açık kalır ve yeni görev başlamaz.

## KANIT
`KIMLIKSIZ_KART.md` ölçümü (`a8ea0a7`, sahte sağlayıcı): oturumun açılıp kimliğin yazılamadığı 12 yolun 12'sinde yanlış yanıt ikinci oturumu açtı. `office_pilot.py` `matches()`, kart kimliksizse yazılan her kimliği kabul ediyor; kapanışta sağlayıcı okunmuyordu.

## TASARIM
1. Denetlenen kart: kimliği hiç yazılmamış belirsiz kart ya da `session_mismatch` (sağlayıcı başka kimlikle yanıt vermiş).
2. İki faz (O-1). `denetle()`, `pilot.LOCK` alınmadan önce kartı okur ve `terminated` yanıtında bir GET yapar. Hepsi tutmalı: kuruluş, oturum kimliği, açılış zamanı (görevin ilk kaydına göre ±15 dk) ve durum (`exit` ya da `error`).
   `engel()`, kilit altında ve ağsız karar verir: kart ya da hedef kaydı ilk fazdan sonra değiştiyse, bu oturum için durdurma başladıysa ya da denetim yapılmamışsa kapanış yok.
3. Yanıt yok, bozuk, 200 dışı, ayar eksik ya da beklenmeyen hata: kapanış yok (409 `closure_conflict`). Günlüğe ve makbuza yazılmaz.
4. Denetim iki adımda da çalışır: onay istenirken ve onaydan sonra.
5. "Sağlayıcıda bittiğini gördüm" beyanı (D-254) bu denetimin yerine geçmez. Tersi geçerlidir: denetim bitişi doğruladıysa ve kart değişmediyse durdurma izi ya da önceki süreçten kalmış olmak kapanışı engellemez, beyan istenmez.
6. `not_created` değişmez (D-252'de kabul edilmiş risk). Kimliği yazılı diğer kartlar da değişmez; onlarda GET yapılmaz.
   Günlük kaydı yok (O-2): `terminated` ayrı nedenle (`kayit_yok`) reddedilir; ekran D-210 kılavuzundaki adımlara yönlendirir.
7. Konsol: soru ve iki onay riski anlatır; ret nedeni yazılır; tanınmayan yanıt ("bitti") sessizce kaybolmaz.
8. `office_control.py`: 4 satır eklendi, 2 satır silindi. Kilit orada alındığı için GET'i dışarı çıkarmanın açık yolu budur.

## DONDURULMUS
Allowlist dışındaki her dosya; özellikle `office_pilot.py`, `office_pilot_kurtarma.py`.

## TRAP LISTESI
T1-T16 geçerlidir. Özellikle T4, T5, T6, T9.

## LIMIT + HEDEF
LIMIT SUPERSESSION: `office_pilot_durdur.py` 335->395, `office3d_console.js` 770->785, `ci_regression.txt` 43->44, `ci_protected_paths.txt` 56->58, `ci_verify.sh` 90->92, `DECISION_LOG.md` 372->376. Diğer sınırlar allowlist'tedir.

## ARTEFAKT LISTESI
Allowlist'teki `unfrozen` yolları.

## SELF-TEST LISTESI
`tools/test_pilot_kapanis.py`: E1 süren oturum, E2 yanlış kimlik, E3 bitmiş oturum, E4 ulaşılamayan sağlayıcı, E5 onay arasında değişen durum, E6 beyan, E7 kimliği uyuşmayan kart, E8 değişmeyen yollar, E9 servis günlüğü, E10 ağ çağrısı kilit dışında, E11 okuma sürerken değişen kart, E12 günlük kaydı yok, E13 durdurma izi varken doğrulanmış bitiş, E14 bitişi görülmeyen kimlikli kart, E15 istisna tipi günlükte.
`scripts/office3d_d270_test.mjs`: K1-K10 soru, onay ve ret metinleri.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: not_created_denetimi]` Yanlış `not_created` ikinci oturumu hâlâ açabilir. Kesmek için sağlayıcıda oturum aramak gerekir; operatör kararı bekliyor.
- `[CAPABILITY_GAP: gorev_bagi]` Denetim oturumun aynı kuruluşta ve aynı ±15 dk içinde açıldığını görür, bu göreve ait olduğunu göremez. O aralıkta bitmiş başka bir oturumun kimliği kabul edilir.
- `[CAPABILITY_GAP: saglayici_yoksa_kapanis_yok]` Sağlayıcıya ulaşılamazken ya da oturum kaydı silinmişse kart `terminated` ile kapatılamaz ve yeni görev başlamaz.
- `[CAPABILITY_GAP: uyuyan_oturum]` `suspended` bitmiş sayılmaz; oturum sağlayıcıda sonlandırılmalıdır.
- `[CAPABILITY_GAP: gunluk_kaydi_yok]` Görevin günlük kaydı okunamıyorsa kart `terminated` ile kapatılamaz ve ofiste başka kapatma yolu yoktur; D-210 adımları incelemeye götürür.
- `[CAPABILITY_GAP: ret_nedeni]` Günlük kaydı yok, kart değişti, denetim yok, durdurma sürüyor ve bitiş görülmedi ayrı yazılır. Diğer üç olasılığı ekran birlikte yazar; hangisi olduğu yalnız servis günlüğündedir.

## REDDEDILENLER
- Kimliksiz kartı hiç kapatmamak: oturum hiç açılmadıysa ofis kalıcı olarak kilitlenir.
- `terminated` seçeneğini kaldırmak: oturumu gerçekten bitiren operatöre yalnız yanlış kayıt kalır.

## CIKTI
Yama ve `D-270_REPORT.md`. Commit, PR ve canlı deneme bu işin dışındadır.
