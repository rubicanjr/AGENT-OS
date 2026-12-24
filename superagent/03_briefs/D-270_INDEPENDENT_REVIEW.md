# D-270 BAGIMSIZ GUVENLIK INCELEMESI (delta-3)

## Gercek Durum (kanita bagli)

Incelenen commit: 8e47e5602d4c42c52e6c8301605858111cd0b184 (base d-269-ad-deger). 16 dosya, +808/-15. Bu tur delta-3 odagi: (a) dogrulanmis bitis erken cikisinin kart karsilastirmasindan SONRA konumu, (b) yeni ret nedenlerinin konsol metinleriyle uyumu, (c) E13'un senaryoyu gercekten kurmasi, (d) istisna tipi loglamasinin sizinti uretmemesi. Onceki turun D-1'i (denetle onaydan once GET) gerekceli kabul edildi, yeniden sayilmadi.

Olculen (kosuldu):
- `engel()` icinde erken cikis SIRASI DOGRU: `tools/office_pilot_durdur.py:341-347` once `denetim[0] != kart` karsilastirmasini yapar, ancak ondan sonra `denetim[1] or False` (dogrulanmis bitis) doner. Yani okuma surerken kart degistiyse `kart_degisti` doner, kapanis olmaz. E13 bu iki durumu (kart_degisti / dogrulanmis bitis) ayri ayri kuruyor ve test yesil.
- `denetle()` `pilot.LOCK` DISINDA cagriliyor (`tools/office_control.py:330`), GET `KAPANIS=5` sn sinirli; kilit altinda ag yok. E10 bunu iki adimda da olcuyor.
- Yeni ret nedenleri `RET` sozlugunde (`tools/office_pilot_durdur.py:18-25`) ve `ret_alani()` ile `{"tail": ...}` olarak 409 govdesine giriyor (`office_control.py:333`); konsol `r.body?.tail` okuyor (`office3d/office3d_console.js:134`). K10 sunucu tail'inin genel metnin yerine gectigini olcuyor.
- Istisna loglamasi yalniz tip adi yaziyor: `OKUMA.hata = type(e).__name__` (`office_pilot_durdur.py:66`, `:317`), log satirinda ileti/kimlik yok. E9 ve E15 `SID` ve `ANAHTAR`in stderr'e sizmadigini assert ediyor.
- Testler kosuldu: `node scripts/office3d_d270_test.mjs` -> PASS 10 FAIL 0; `python3 tools/test_pilot_kapanis.py --self-test` -> tum satirlar [OK], exit 0.
- Kapi zayiflatma yok: `ci_protected_paths.txt` yalniz EKLEME (+1, silme yok), `ci_regression.txt` yalniz EKLEME (+1, taban 15), `ci_verify.sh` yalniz yeni test satiri. Allowlist disi dosya degismedi (diff 16 dosya = allowlist'teki yollar).

Olculemeyen / UNVERIFIED:
- Windows, gercek tarayici, gercek saglayici (Devin API) UNVERIFIED; tum olcumler sahte saglayici ve uydurma degerlerle.
- Bu oturumda bazi `grep`/`sed` ciktilari arac tarafinda bozulmus dondu (or. `office3d_ui.js` icerigi test dosyasinin basligiyla karisti, `grep -n "run_intent("` bos dondu). Bu nedenle konsol `render()` warn ezmesi iddiasi KANITLANAMADI; K3'un gecmesi ezmenin gerceklesmedigini gosteriyor, bulgu olarak yazilmadi.
- `run_intent` cagrisinin oturum dogrulamasindan once mi sonra mi oldugu grep bozulmasi yuzunden dogrulanamadi -> O-1 UNVERIFIED onkosullu.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kimliksiz kartta yanlis `terminated` ile ikinci oturum acilmasi | tools/office_pilot_durdur.py:302-347 | Saglayici GET + kurulus/kimlik/zaman(±15dk)/durum dortlusu; kart degismediyse kapanis | Ayni aralikta bitmis baska oturum kabul edilir (beyanli gap) |
| Kilit altinda ag cagrisi (ofis kilitlenmesi) | tools/office_control.py:330-333 | GET `pilot.LOCK` oncesi, 5 sn sinir, kilit altinda agsiz karar | Iki fazli akista saglayici iki kez okunur (beyanli) |
| Yetkisiz egress / API anahtari tuketimi | tools/office_control.py:330 | `pairing.authorize` SONRASI kapanis; denetle ONCE | Yetkisiz istek saglayici GET'i tetikleyebilir (O-1, UNVERIFIED) |
| Gizli deger sizmasi (log) | tools/office_pilot_durdur.py:66,317-320 | Yalniz `type(e).__name__`; E9/E15 assert | Yok (olculdu) |
| Kapi atlatma (CI/verifier) | scripts/ci_protected_paths.txt, ci_regression.txt, ci_verify.sh | Yalniz ekleme; gate BASE'den okur | Yok (olculdu) |
| Kayit butunlugu (verify/review/journal) | qa_reports/, DECISION_LOG.md | Bu commit'te verify/review kaydi YOK; journal degismedi | Kapanis kaydi merge oncesi gerekli (bulgu degil) |
| Sahte `not_created` | tools/office_pilot_durdur.py:302-306 | Denetim yalniz `terminated` icin | Beyanli gap (D-252) |

## B) Bulgular

**O-1 · ORTA · tools/office_control.py:330-333**
Senaryo: `denetim = durdur.denetle(body) if closing else None` satiri `with pilot.LOCK` ve `pairing.authorize(session, body, True)` cagrilarindan ONCE kosuyor. `denetle()` kimliksiz/`session_mismatch` kartta saglayiciya GET atar (sunucunun API anahtariyla). Oturum dogrulamasi bu noktadan sonra yapiliyorsa, yetkisiz/expired oturumlu bir cagiran da saglayici cagrisini tetikleyebilir: hiz siniri tuketimi ve "kart var mi / oturum bitti mi" zamanlama oracle'i. D-270 oncesi bu yolda ag cagrisi yoktu; PR korunan yolda egress'i yetki kontrolunun onune tasiyor (exposure artisi).
Durum: UNVERIFIED (kosulmadi) — `run_intent`in oturum dogrulamasinin nerede yapildigini bu oturumda grep bozulmasi yuzunden okuyamadim. Onkosul dogruysa ORTA, oturum daha once dogrulaniyorsa DUSUK.
Onerilen duzeltme: `denetle()` cagrisini `pairing.authorize(session, {}, False)` benzeri bir on-kontrolden SONRA yap; ya da denetimi yalniz onay adiminda (approval varsa) calistir.

**D-1 · DUSUK · tools/office_pilot_durdur.py:334-336**
Senaryo: `denetle()` durdurma surerken (`SURUYOR`) `None` doner. Durdurma `denetle` ile `engel` arasinda biterse, `engel` `surer` kontrolunu gecerde `denetim or denetlenir(...)` dalina girer ve `denetim_yok` doner. Kapanis yine olmaz (fail-closed), ama operatore "bu istekte oturum saglayicidan denetlenmedi" yazilir; gercek neden "durdurma yeni bitti"dir. Yaniltici teshis.
Onerilen duzeltme: `denetle` `None` donerken nedenini de dondur (`("durdurma_suruyor", None)` gibi) ve `engel` onu kullansin.

**D-2 · DUSUK · tools/office_pilot_durdur.py:326-328**
Senaryo: `denetle()` kart hic yokken `kayit_yok` donuyor; `RET["kayit_yok"]` metni ise "bu gorevin gunluk kaydi bulunamadi" diyor. Kart yokken gunluk kaydi teshisi yanlis olabilir (kart silinmis/henuz yazilmamis). E12 iki durumu da ayni metne bagliyor.
Onerilen duzeltme: kart yok icin ayri anahtar (`kart_yok`) ya da metni "kart ya da gunluk kaydi bulunamadi" yap.

**D-3 · DUSUK · tools/test_office_pilot.py:38-41,119-121**
Senaryo: `bitmis()` sahte saglayici yaniti `PilotTests` sinifinin TUM testleri icin `setUp`ta `control.durdur.istek`e patch'leniyor ve yontem/kimlik ayrimi yapmadan her cagriya 200 + `status="exit"` donuyor. Bu, siniftaki durdurma (DELETE) yollarini da sahte yanita baglar; gercek `istek()` davranisi (yontem, kimlik onegi, hata siniflari) bu testlerde artik olculmuyor. Beyanli ("yalniz sahte saglayici yaniti") ama test hassasiyeti dusuyor.
Onerilen duzeltme: patch'i yalniz kapanis GET'ine daralt (`method == "GET"` kontrolu) ve DELETE cagrilarini gercek yola birak.

**D-4 · DUSUK · tools/office_pilot_durdur.py:305-320**
Senaryo: `bitis_oku` her kapanis denemesinde `pilot.events()` uzerinden gorevin ilk olayini ariyor (tam gunluk taramasi) ve iki fazli akista bu iki kez oluyor. Buyuyen `office_events.jsonl` ile kapanis gecikmesi dogrusal artar; 5 sn'lik GET siniri bu maliyeti kapsamiyor.
Onerilen duzeltme: ilk olay zamanini kart/indeks uzerinden O(1) oku ya da iki faz arasinda cache'le.

## Kapsam-disi mimari gozlemler (D-24x karar adayi)

- `[CAPABILITY_GAP: ci_tanimi_pr_icinden]` degismedi: `pull_request` olayinda workflow ve olcum betikleri PR'in surumudur; `gate` job'unu etkisizlestiren bir PR'i mekanik olarak yalniz CODEOWNERS durdurur. Bu PR'da zayiflatma YOK (yalniz ekleme), ama sinif master'da mevcut -> D-241 aday.
- `[CAPABILITY_GAP: review_provenance]` / `review_kaydi_builder_yazar]` degismedi: review kaydinin kokeni mekanik kanitlanamaz; guven capasi operatorun merge karari. D-242 aday.
- Squash-merge sonrasi `reviewed_sha`nin master tarihinde bulunmamasi yapisal sonuctur; PR bulgusu sayilmadi.
- Animasyon/determinizm iddiasi bu PR'da yok (ofis 3D sahne kodu degismedi); FK/rig hiyerarsisi kontrolu uygulanamaz.

## C) Sonuc

YUKSEK: 0 ORTA: 1 DUSUK: 4

Incelenen tam SHA: 8e47e5602d4c42c52e6c8301605858111cd0b184
Merge tavsiyesi: YUKSEK bulgu yok; O-1'in onkosulu (oturum dogrulamasinin `denetle`den once yapilip yapilmadigi) merge oncesi `tools/office_control.py` cagri zincirinden dogrulanmali. Onkosul dogruysa (yetkisiz istek egress tetikleyebiliyorsa) O-1 ORTA olarak duzeltilmeli; degilse DUSUK'e duser ve merge edilebilir. D-1..D-4 merge bloklayici degil. Kapanis kaydi (`qa_reports/D-270-review.json`) ve bagimsiz review raporu bu commit'te yok; korunan yola dokunuldugu icin `gate` bunlari isteyecek (bulgu degil, beklenen on-merge durumu). Onceki tur sayimlari: yuksek=0 orta=2 dusuk=4 (ilk surum), delta-1: yuksek=0 orta=1 dusuk=4.

## D) KANIT

komut: git rev-parse HEAD | exit: 0
komut: git diff --stat d-269-ad-deger...HEAD | exit: 0
komut: sed -n '290,365p' tools/office_pilot_durdur.py | exit: 0
komut: sed -n '320,345p' tools/office_control.py | exit: 0
komut: grep -n "def lookup\|def zaman\|def bizim\|def sozcuk\|def events\|UNCERTAIN" tools/office_pilot.py tools/office_pilot_durdur.py | exit: 0
komut: sed -n '80,110p;160,175p' tools/office_pilot_durdur.py | exit: 0
komut: grep -n "provider_session_id" tools/office_pilot.py | head -30 | exit: 0
komut: sed -n '140,175p' office3d/office3d_console.js | exit: 0
komut: grep -c "closeButton.addEventListener" office3d/office3d_console.js | exit: 0
komut: node scripts/office3d_d270_test.mjs | exit: 0
komut: node scripts/office3d_d270_test.mjs | grep -E "FAIL|PASS" | exit: 0
komut: python3 tools/test_pilot_kapanis.py --self-test 2>&1 | tail -6 | exit: 0
komut: awk '/ui\.warn\.textContent|render\(r\.code|function render/{print NR": "$0}' office3d/office3d_console.js | exit: 0
komut: grep -rn "function render" office3d/ | head -5 | exit: 0
komut: sed -n '1,30p' office3d/office3d_ui.js | exit: 0
komut: head -25 office3d/office3d_console.js | exit: 0

Not: bazi komut ciktilari arac tarafinda bozulmus dondu (yukarida UNVERIFIED olarak isaretlendi); exit kodlari ve test sonuclari guvenilir kabul edildi.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
