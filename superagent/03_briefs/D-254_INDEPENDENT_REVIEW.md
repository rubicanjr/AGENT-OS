# D-254 DELTA BAGIMSIZ GUVENLIK INCELEMESI (ek yama)

## Gercek Durum (kanita bagli)

Incelenen commit: f2065ebc881ff873820c2afedf63f59b6d04da2f (HEAD, "Merge branch 'd-257-konsol-kart' into d-254-acil-durdurma").
Delta tabani: b0d2818 (onceki tur). Delta kapsami 3 urun dosyasi: tools/office_pilot_durdur.py (+109/-35), tools/office_control.py (+3/-1), office3d/office3d_console.js (+15/-2). Test/brief/allowlist degisiklikleri bu turda ayrica incelenmedi (onceki turda kapsandi).

Odak maddelerinin olcumu:

1) O-1 vaka_uygun — tools/office_pilot_durdur.py:247-250 + tools/office_control.py:296-297. Iki yonde zorunlu: `bitis` varsa `durdur-beyan-<task_id>` oneki sart, yoksa `durdur-beyan-` oneki YASAK. Cagri `valid_proof` sonrasi `or` zincirinde; valid_proof `evidence_ref` bicimini zaten dogruladigindan KeyError yolu yok. Kisa devre sirasi nedeniyle gecersiz kanitta vaka_uygun hic cagrilmaz. D205/GEN-R: vaka_uygun yalniz `closing` dalinda; `reviewing` (close_task_review) etkilenmez, yani inceleme kapanisi bu kapidan gecmez — ama inceleme kapanisi pilot kartini kapatmadigi icin yeni gorev acmaz (kapsam-disi gozlem). Eski kart: beyansiz kapanis onek yasagi nedeniyle eskisi gibi calisir (J5 testi bunu olcuyor).

2) O-2 onceki_surec — :203-210. `ILK[task]` bulunamazsa KeyError; KeyError pilot.ERRORS icinde (tools/office_pilot.py:116) oldugu icin /pilot ve /intent 503 doner: fail-closed, kapi ACILMAZ. `ILK.setdefault` yarisi GIL altinda tekrarli taramada zararsiz. ACILIS/ILK karsilastirmasi ISO-8601 UTC string'lerinin sozluk sirasina dayanir (ayni bicimde dogru). Belirsiz kartin sonsuza kilitlenmesi: evet, beyan veya GET'te exit/error olmadan kapanmaz — brief §10 O-2'de beyan edilmis, fail-closed yon. Saglayici oturumu hic olusmamis kart: `onceki_surec` `card["session_id"]` yoksa False doner, kapi eskisi gibi; `hedef` de session_id'siz karti reddeder (:63-72).

3) O-3 503 ve isle() yazilamadi — uygula() icindeki `raise ValueError("pilot_unavailable")` (:139-141) yutma try'sinin DISINDA, dolayisiyla 503'e ulasir; office_control:349-350 ve :483-484 bunu 503'e cevirir. isle() (:108-121) `kaldi` bayragini evaluate sonrasi kart yeniden okunarak kurar, sync aciksa `kaldi=False`; `yazilamadi` yalniz `karar == "pending"` iken gorunume girer (:233).

4) D-1 kilit — KILIT (threading.Lock, :23) ile pilot.LOCK (RLock, office_pilot.py:30) arasinda ters yon YOK: gorunum/alanlar/engel KILIT'i biraktiktan sonra onceki_surec (pilot.LOCK) cagirir; niyet pilot.LOCK→KILIT sirasini kullanir; uygula/isle/ayarla yalniz KILIT alir ve ag cagrilari kilit disinda. Deadlock yolu bulunmadi.

5) D-3 sure<=0 — istek() `sure <= 0` icin (None, None) doner (:44-45). uygula DELETE'ten once `if son_an - saat() < SOKET: return` (:167) ile korur, yani `gonderildi=True` yalniz gercek bir DELETE denemesinden hemen once yazilir. Kalan risk: `gonderildi=True` yazildiktan sonra istek() erken donerse (sure<=0 yarisi veya GET-DELETE arasi anahtar kaybi) DELETE gitmeden "belirsiz" kalir; pratikte ulasilamaz (UNVERIFIED), sonuc fail-closed.

6) D-4 onek — istek() GET'te `sid` (karttaki bicim), DELETE'te `onekli(sid)` kullanir (:47-49); bizim() iki tarafi onekli karsilastirir (:78-80). Dogru.

7) Konsol checkIntents — office3d_console.js:187 `else if (await checkIntents() && valid())`. checkIntents basarisizlikta null doner (:600) → onayli istek GITMEZ, `sent` false kalir, mesaj yazilir. Basarida `r.body` doner (truthy). POST tekrari yok: `sent` yalniz bu daldan sonra true olur ve catch'te yeniden denenmez. Onay TTL'i (60 sn) checkIntents'in 1.5 sn'si kadar kisalir; suresi dolarsa 409 mesaji gorunur.

8) hiz_siniri/401/403 metinleri — stopText'te ayri dallar var (console:156-160); `hiz_siniri` `gonderildi` durumuna gore iki farkli metin uretir, `yetki_yok` 401/403'u adlandirir.

9) Yeni test gucu — tools/test_pilot_durdur.py R17-R21, `yazilamadi`, `acilis_oncesi`, `hiz_siniri`, onek iki yon (J5) iddialarini iceriyor; konsol testi J5 vaka oneki uyusmazligini iki yonde olcuyor.

10) En cok bir DELETE — niyet() icinde `sid in SURUYOR` denetimi ile `SURUYOR.add(sid)` ayni pilot.LOCK blogu icinde (:270-279), dolayisiyla iki esZamanli onayli istek serilesir; ikinci istek 409 `pilot_busy` alir. DENEME sayaci eski onayi gecersizlestirir. Iddia hala dogru.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Baska oturumun sonlandirilmesi | office_pilot_durdur.py:63-72, 78-80, 88-95 | Kimlik yalniz karttan; org_id + onekli kimlik + created_at penceresi | Ayni 15 dk icinde acilmis oturum (T-J, beyanli) |
| Onaysiz/tekrarlanan DELETE | :262-284 | Tek kullanimlik onay + SURUYOR kumesi + DENEME bagi | Ikinci servis sureci (beyanli gap) |
| Durmayan oturumun "durdu" gorunmesi | :88-95, 155-190 | Yalniz GET'te exit/error; suspended bitis degil | Saglayicinin bitis degeri olculmedi (beyanli) |
| Hazir sonucun kaybi | :155-165, 108-121 | DELETE oncesi okuma + evaluate yolu + yazilamadi | evaluate yarisi (beyanli) |
| Kapi atlatma (kapanis) | office_control.py:308-311 | engel() sunucuda, tum kapanis isteklerinde | Ikinci servis sureci |
| Kayit butunlugu (journal) | :134-141 | journal SHA degismez; yazim yok | — |
| Token/anahtar sizmasi | :36-61, 122-124 | Sabit sozcuklu gunluk; ham deger yok | — |
| Kullanici makinesinde istenmeyen kod | :36-61 | Sabit host, yonlendirme yok, yalniz GET/DELETE | — |

## B) Bulgular

O-1 · ORTA · tools/office_pilot_durdur.py:203-210
Senaryo: journal'da o goreve ait hic olay yoksa (journal rotasyonu/kesilmesi, kartin olayi tasinmis) `ILK[task]` KeyError atar. KeyError pilot.ERRORS icinde oldugu icin /pilot yanitinin TAMAMI 503 olur; kart gorunumu, durdurma dugmesi ve kapanis dugmesi ayni anda kaybolur. Fail-closed (kapi acilmaz) ama operatorun tek karti icin tum pilot paneli kapanir ve brief'te bu yol beyan edilmemis.
Onerilen duzeltme: `ILK.get(task)` ile baslangic degerini `ACILIS`e esitle veya bulunamayan gorev icin `False` donup durumu `acilis_oncesi` yerine ayri bir `olay_yok` degeriyle goster; 503 yerine kart bazli bilgi don.

O-2 · ORTA · tools/office_pilot_durdur.py:203-210 (cagri: :216-221, :255-259)
Senaryo: `ILK` yalniz pozitif onbellek; gorev journal'da bulunamazsa her cagride tum journal `pilot.LOCK` altinda bastan okunur. /pilot 5 sn'de bir yoklandigi icin (K-12) bu, kilit altinda tekrarlanan tam journal okumasina donusur ve tum pilot islemlerini geciktirir.
Onerilen duzeltme: negatif onbellegi de tut (ornegin `ILK[task] = ACILIS` ile isaretle) veya journal'i tek seferlik dizin olarak onbellege al.

D-1 · DUSUK · tools/office_pilot_durdur.py:167-171
Senaryo: `gonderildi=True` DELETE cagrisindan once yazilir; istek() `sure <= 0` veya GET-DELETE arasi PermissionError nedeniyle erken donerse DELETE hic gitmeden kart "belirsiz" olarak kapanis kapisina takilir ve operatorun tek cikisi beyandir. Pratikte ulasilamaz (UNVERIFIED, kosulmadi).
Onerilen duzeltme: `gonderildi` bayragini yalniz istek() gercekten bir HTTP denemesi yaptiginda (donen kod None degilse) isaretle.

D-2 · DUSUK · tools/office_pilot_durdur.py:247-250
Senaryo: onek denetimi `startswith(BEYAN_VAKA + task_id)` ile yapilir; bir gorev kimligi digerinin oneki ise (ornegin "GEN-0" ve "GEN-02") yanlis gorevin beyan vaka numarasi kabul edilir. Mevcut adlandirmada boyle bir cift yok (UNVERIFIED, kosulmadi).
Onerilen duzeltme: onekten sonra tam esitlik (`vaka == BEYAN_VAKA + task_id` veya onek + ayirici) kullan.

D-3 · DUSUK · office3d/office3d_console.js:187
Senaryo: onay penceresi kapandiktan sonra `checkIntents()` en cok 1.5 sn bekler; bu sure 60 sn'lik onay TTL'inden dusulur. Operator pencerede uzun kalirsa onay suresi dolar ve istek 409 `approval_expired` alir; mesaj gorunur ama operator yeniden onaylamak zorunda kalir.
Onerilen duzeltme: onay istegi ile onay tuketimi arasindaki kontrolu TTL'e dokunmayan bir yol ile yap (ornegin onay yanitindaki kalan sureyi tasi) veya TTL'i bu kontrol kadar uzat.

D-4 · DUSUK · tools/office_pilot_durdur.py:210
Senaryo: `ILK[task] < ACILIS` karsilastirmasi ISO-8601 string'lerinin sozluk sirasina dayanir. Journal zaman damgasi bicimi alt saniye duyarliligina gecerse karsilastirma sessizce yanlis siralar ve `acilis_oncesi` yanlis sonuc verir (UNVERIFIED, kosulmadi).
Onerilen duzeltme: iki tarafi `calendar.timegm(time.strptime(...))` ile sayiya cevirip karsilastir (uygula() zaten bu yolu kullaniyor).

D-5 · DUSUK · office3d/office3d_console.js:158, 165
Senaryo: `acilis_oncesi` metni kucuk harfle baslar ve "Durdurma  " onekinden sonra "Durdurma  gecmisi bilinmiyor: ..." seklinde okunur; ayrica `yazilamadi` uyarisi `sonuc_hazir` durumunda bastirilir, yani sonuc karta yazilamadiginda ek uyari gorunmez.
Onerilen duzeltme: metni buyuk harfle baslat; `sonuc_hazir` icin de yazilamadi bilgisini ayri cumlede goster.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)

- G-1 (ORTA, D-24x aday): `engel()` yalniz `closing` dalinda cagrilir (office_control.py:308-311). Inceleme kapanisi (`close_task_review`) bu kapidan gecmez. Pilot kartini kapatmadigi icin bugun yeni gorev acmiyor, ancak kapi tek noktaya bagli; ileride baska bir kapanis yolu eklenirse sessizce atlanir. Mekanik telafi: kapiyi `close_task`/`close_task_review` icinde de cagir.
- G-2 (DUSUK, D-24x aday): `SONUC`/`SURUYOR`/`DENEME` yalniz surec belleginde (beyanli `[CAPABILITY_GAP: durdurma_izi_yok]`); servis yeniden acilinca durdurma sonucu ve `stop_review` uyarisi silinir, kapanis kapisi `onceki_surec` ile kismen telafi edilir.
- G-3 (DUSUK, D-24x aday): `scripts/ci_protected_paths.txt` kuculmesi mekanik olarak olculmuyor (beyanli `[CAPABILITY_GAP: korunan_liste_kuculmesi_olculmuyor]`); bu PR listeyi yalniz buyutuyor, exposure artmiyor.
- G-4 (bilgi): squash-merge edilmis kararlarin `reviewed_sha`'si master tarihinde bulunmaz; yapisal sonuc, bulgu degil.
- G-5 (bilgi): eksik `D-254-review.json` ve DECISION_LOG satiri kapanis commit'inde eklenecek; talimat geregi bulgu sayilmadi.

## C) Sonuc

YUKSEK: 0 ORTA: 2 DUSUK: 5

Incelenen tam SHA: f2065ebc881ff873820c2afedf63f59b6d04da2f (delta tabani b0d2818).
Onceki tur sayimlari: yuksek=0 orta=3 dusuk=6; bu turda O-1/O-2/O-3 ve D-1/D-3/D-4 kapandi, yerine iki yeni ORTA (O-1, O-2) ve bes DUSUK kayda gecti.
Merge tavsiyesi: YUKSEK bulgu yok; O-1 ve O-2 kapanis oncesi duzeltilmeli (ikisi de tek dosyada, kucuk degisiklik). D-1..D-5 kapanis sonrasi ayri kararla ele alinabilir. Kapi atlatma, yetki yukseltme, gizli deger sizmasi veya kayit sahteciligi bulunmadi; kalan riskler fail-closed yonde ve brief'te beyan edilmis.

## D) KANIT

komut: git diff --stat b0d2818 HEAD -- tools/office_pilot_durdur.py tools/office_control.py office3d/office3d_console.js | exit: 0
komut: git log --oneline -3 HEAD | exit: 0
komut: git diff b0d2818 HEAD -- tools/office_pilot_durdur.py | exit: 0
komut: git diff b0d2818 HEAD -- tools/office_control.py office3d/office3d_console.js | exit: 0
komut: grep -n "KILIT\|def ayarla\|def isle\|def niyet\|def uygula\|def hedef\|SURUYOR\|SONUC\|ILK\|ACILIS\|BEYAN_VAKA\|def istek" tools/office_pilot_durdur.py | exit: 0
komut: sed -n '1,120p' tools/office_pilot_durdur.py | exit: 0
komut: sed -n '108,200p' tools/office_pilot_durdur.py | exit: 0
komut: sed -n '200,300p' tools/office_pilot_durdur.py | exit: 0
komut: grep -n "def _now\|def locked\|^LOCK\|RLock\|def require\|UNCERTAIN" tools/office_stream.py tools/office_pilot.py | exit: 0
komut: grep -n "def valid_proof\|ERRORS\|def card_for\|def events" tools/office_pilot.py | exit: 0
komut: grep -n "async function checkIntents" -A 22 office3d/office3d_console.js | exit: 0
komut: sed -n '160,180p' tools/office_pilot.py | exit: 0
komut: grep -n "durdur\.\|engel\|503\|except" tools/office_control.py | sed -n '1,60p' | exit: 0
komut: grep -n "vaka_uygun\|onceki_surec\|acilis_oncesi\|hiz_siniri\|yazilamadi\|R17\|R18\|R19\|R20\|R21" tools/test_pilot_durdur.py | head -40 | exit: 0
komut: sed -n '400,415p' tools/office_pilot.py | exit: 0
komut: grep -n "def events" -A 12 tools/office_pilot.py; grep -n "ILK\[" tools/office_pilot_durdur.py | exit: 0
komut: grep -rn "close_task\|mode.*close\|\"close\"" tools/*.py scripts/*.py | grep -v test_ | head -20 | exit: 0
komut: sed -n '300,320p' tools/office_control.py | exit: 0

## E) Kapanis

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
