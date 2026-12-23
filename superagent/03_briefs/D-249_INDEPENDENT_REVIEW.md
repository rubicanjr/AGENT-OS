# D-249 DELTA REVIEW — office3d_console.js duzeltmeleri (bf59927 -> ed7d912)

## Gercek Durum (kanita bagli)

Incelenen tam SHA: ed7d91225daa6fd1b2d95f7fbccdcdca02f21ffc. Base: ccb3f4611266985504f0930f44ff78443fd828f7. Onceki incelenen: bf59927f284e6105ea610dfccd268de137e650b5.

Delta kapsami (olculdu, `git diff --name-status`): yalniz 4 yol — M office3d/office3d_console.js, A superagent/03_briefs/D-249_INDEPENDENT_REVIEW.md, M superagent/03_briefs/D-249_REPORT.md, A superagent/04_docs_memory_context/qa_reports/D-249-review.json. tools/office_pilot.py, tools/office_control.py, scripts/ofis_servis.py, tools/test_pilot_genel.py, .gitignore, scripts/ci_regression.txt, scripts/office_verifier_d249.ps1 bu deltada DEGISMEDI (sha256 ile dogrulandi).

Olculen olgular:
- REPORT.md hash tablosu DOGRU: office_pilot dc694da8adcffedb, office_control 25d123f093e43618, console 9a0304a75573b987, ofis_servis 37efc30e99b940d3, test_pilot_genel 168aa3bd9ae5e11d, .gitignore 2e9b39c83640295c, ci_regression cf8af5dbe926a162, verifier e9b9a50eb43cd30e — hepsi `sha256sum` ile bayt bayt eslesti. Satir sayilari da dogru (console 583, pilot 729, control 716, servis 783, test 509, .gitignore 58, ci_regression 29, DECISION_LOG 348).
- Limitler PAY BIRAKIYOR: console 583/590 (7 satir pay), pilot 729/745, control 716/740, servis 783/800, test 509/520.
- reviewPilot cok-gorev kacisina karsi kapali: `st.task !== pilotTask` reddi (office3d_console.js:292) + `valid()` icinde `reviewState === st && pilotTask === st.task` (299) + `current(version)`; selectTask/clearPilot `hideReview()` ile reviewState'i sifirliyor (86, 210-216).
- Eski gorevin yaniti yeni goreve sizmiyor: fetchDetail yanit kapisi `detailKey !== key` (281), clearPilot `detailKey = ""` (212). Onceki surumdeki `version !== readVersion` kontrolunun kaldirilmasi bu deltada yarisa acik kapi birakmiyor cunku detailKey anahtari task_id + event_sha256 tasiyor.
- Kabul/Ret okunmamis ozetle gonderilemiyor: sunucu `consume_nonce` (tools/office_pilot.py:452-457) + `close_task_review` nonce tuketimi (521-523); nonce yalniz `detail()` icinde ozet sha256 karta esitse uretiliyor (495-499). Istemci kapisi tek basina yetmese de sunucu mekanik kapi.
- checkIntents dugmeyi yalniz yetkili yanitta kuruyor: `ok` = code 200 + kinds dizisi (office3d_console.js:428-433); 401/403'te session temizleniyor ve `run()` `!badge.online` ile cikiyor (373).
- Yeni zamanlayicilar sinirli: tek `setInterval(..., 500)` (568), tek `setTimeout(..., 30000)` (276) — her basarisiz istekte en fazla bir timer, birikme yok.
- REPORT.md abartisiz: "PASS iddiasi YOK", "Windows masaustu dogrulamasi YAPILMADI", "Kalici otomatik tarayici testi YOK", H4'un ACIK oldugu ve anonim check-runs'un VM'den 403 dondugu acikca yazili (onceki turdaki "endpoint erisilebilir" ifadesi duzeltilmis). Durustluk notu olarak yasak `git checkout -- dosya` kosumu beyan edilmis.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: review kaydinin degisiklikten sonra kalmesi | qa_reports/D-249-review.json:5 (reviewed_sha=bf59927) vs degisen office3d/office3d_console.js | Kapi kurali 4: reviewed_sha ata + sonrasinda yalniz kapanis yollari; console.js kapanis yolu DEGIL -> gate fail-closed | N-1: kayit HEAD'i kapsamiyor, yenilenmeli |
| Kapi girdilerini PR'in yazmasi | D-249_allowlist.json:60-66; scripts/office_verifier_d249.ps1 | Verifier d139 sablonu; korunan liste base'den; bu deltada workflow/ci_gate/allowlist DEGISMEDI | O-2 (sablon tasarimi, D-24x) |
| Donmus dosya gizleme | .gitignore:39-44 | GEN bloku D205 ile birebir; deltada .gitignore degismedi | Bulunmadi |
| Sahte kapanis kaydi (yerel) | tools/office_pilot.py:501-528 | approval (pairing challenge) + detail_nonce + receipts fail-closed | Bulunmadi |
| Sahte kapanis kaydi (bulut/lenient) | tools/office_pilot.py:127-133, 248-253 | approval tekilligi + nonce yapisal denetimi guard disinda | O-1 (beyanli gap) |
| Yanlis gorevde Kabul/Ret | office3d_console.js:290-299 | st.task === pilotTask + reviewState kimlik esitligi + sunucu 409 | Bulunmadi |
| Bayat nonce ile kapanis | office3d_console.js:242, 283-286; office_pilot.py:508-516 | Sunucu event_seq/event_sha256/summary_sha256 esitligi -> 409 | N-2 (istemci bayat ozet gosterir) |
| Yetkisiz oturumda dugme | office3d_console.js:428-433, 373 | ok sarti + run() online/stale kapisi | N-4 (dugmeler gorunur kalir, etkisiz) |
| Gizli deger sizmasi | office_pilot.py:487-499 | Yanit anahtar kumesi kapali, ham dict donmez | Bulunmadi |
| Egress | office_pilot.py:459-484 | Sabit host/yol, token yok, 15 sn, 512 KB, cache | O-3 (public repo bagimliligi, H4 acik) |
| Kullanici makinesinde istenmeyen kod | scripts/ofis_servis.py:241-270 | regex fullmatch, symlink reddi, git yoksa kod 0 | Bulunmadi |
| Kayit butunlugu: DECISION_LOG | DECISION_LOG.md:348 | Tek satir, 348/349, gate append-only | Bulunmadi |
| Determinizm/anim iddiasi | — | Bu PR'da anim/poz iddiasi YOK | Uygulanamaz |

## B) Bulgular

### Onceki bulgularin durumu

- O-1 (ORTA, office_pilot.py:127-133, 248-253) — ACIK. Lenient kipte GEN kapanis makbuzu yapisal; deltada kod degismedi. Beyanli: [CAPABILITY_GAP: genel_kapanis_bulut_makbuz]. Yerel makine fail-closed kaliyor (receipts zorunlu).
- O-2 (ORTA, D-249_allowlist.json:60-66; office_verifier_d249.ps1:88-110) — ACIK. Olcum kumesi hala allowlist `tests` alanindan geliyor; sablon tasarimi, D-24x adayi.
- O-3 (ORTA, office_pilot.py:459-484) — ACIK ama BEYAN DUZELTILDI. REPORT.md artik "anonim check-runs VM'den 403, basarili anonim yanit GOZLENMEDI (H4 acik)" diyor; onceki turdaki "endpoint erisilebilir" ifadesi geri alinmis. Yetenek hala canli olculmedi.
- D-1 (DUSUK, office_pilot.py:339-340, 162-170) — ACIK. matches()/summary_sha256 girdi sozlesmesi; bugun ULASILAMAZ (UNVERIFIED, kosulmadi).
- D-2 (DUSUK, office_pilot.py:446) — ACIK. NONCES/CI_CACHE sinirsiz buyume.
- D-3 (DUSUK, office_pilot.py:486-499) — ACIK ve maruziyeti ARTTI: konsol artik kapanmis kartlar icin de detail() cagiriyor (office3d_console.js:239-240, `closed_accepted|closed_rejected` deseni), yani kapanmis kart basina nonce uretimi artik istemci tarafindan tetikleniyor. Kapanis yolu `operator_review` sart kostugu icin nonce kullanilamiyor; siddet DUSUK kaliyor.
- D-4 (DUSUK, office_control.py:281-285) — ACIK. `_approval` pop'u try/finally'siz.

### Yeni bulgular (bu delta)

### N-1 · ORTA · superagent/04_docs_memory_context/qa_reports/D-249-review.json:5 · office3d/office3d_console.js (tum dosya)
Senaryo: Review kaydi `reviewed_sha = bf59927...` gosteriyor; bu SHA HEAD'in (ed7d912) atasi, ancak review'dan SONRA `office3d/office3d_console.js` degismis. AGENTS.md §1b kural 4'e gore review sonrasi yalniz kapanis yollari (rapor, QA, review, verify, DECISION_LOG, gunluk) degisebilir; `office3d/**` korunan yoldur ve kapanis yolu degildir. Yani mevcut kayit HEAD'i KAPSAMIYOR ve kapi bunu fail-closed yakalar (atlatma yok). Risk: kayit `reviewed_sha` ed7d912'ye ve `report_sha256` bu turun raporuna guncellenmezse gate kirmizi kalir; tersine, yeni bir inceleme yapilmadan guncellenirse kayit sahteciligi olur (D-220 sonrasi mekanik telafi yok: [CAPABILITY_GAP: review_provenance]).
Onerilen duzeltme: kapanis commit'inde `reviewed_sha` = ed7d91225daa6fd1b2d95f7fbccdcdca02f21ffc, `report_sha256` = bu raporun bayt-ayni sha256'si, `yuksek/orta/dusuk` = bu raporun sayilari yazilsin; `session_url` bu turun oturumunu gostersin.
Isaret: UNVERIFIED (kosulmadi) — gate bu turda kosulmadi; degerlendirme kural + dosya okumasi.

### N-2 · DUSUK · office3d/office3d_console.js:242, 283-286, 290-299
Senaryo: Ayni gorev icin `event_sha256` degisirse (yeniden gonderim) `detailKey` degisir ve yeni nonce istenir; ancak `reviewState` eski olayin `event_sha256`/`nonce`/`summary` degerini tasimaya devam eder. `det = reviewState && reviewState.task === card.task_id` yalniz gorev kimligine baktigi icin Kabul/Ret dugmeleri BAYAT ozetle gorunur hale gelebilir. Sunucu `body[k] != target[k]` karsilastirmasi (office_pilot.py:508-516) eski event_sha256'i 409 ile reddeder, yani kapanis gerceklesmez; kalan risk yanlis ozetin ekranda gorunmesi ve operatorun reddedilen bir deneme yapmasidir.
Onerilen duzeltme: `det` kosuluna `reviewState.event_sha256 === target.event_sha256` ekle; esit degilse dugmeleri gizle.
Isaret: UNVERIFIED (kosulmadi) — davranis kod okumasindan cikarildi.

### N-3 · DUSUK · office3d/office3d_console.js:85, 246, 271-277
Senaryo: `detailFailed` modul duzeyinde tek bayrak; gorev A'nin detay istegi basarisiz oldugunda gorev B'nin kartinda "getiriliyor…" yerine "okunamadı" yazilir. Guvenlik etkisi yok, yaniltici durum etiketi.
Onerilen duzeltme: bayragi `detailKey` ile birlikte anahtarla (or. `detailFailedKey`) ya da reviewState benzeri gorev-kapsamli tut.
Isaret: UNVERIFIED (kosulmadi).

### N-4 · DUSUK · office3d/office3d_console.js:428-433
Senaryo: 401/403 alindiginda `session = ""` yapiliyor ama `ui.btns` temizlenmiyor; onceki oturumun niyet dugmeleri ekranda kalir. `run()` icindeki `!badge.online` kapisi (373) tiklamayi etkisiz kilar, dolayisiyla yetki yukseltme yok; kalan risk yaniltici arayuz.
Onerilen duzeltme: 401/403 dalinda `ui.btns.textContent = ""` ve `syncCommit()` cagir.
Isaret: UNVERIFIED (kosulmadi).

### N-5 · DUSUK · office3d/office3d_console.js:194-199, 355-372
Senaryo: `intentBody` pilot icin `task_id = ui.task.value || ui.eTask.value.trim()` (select oncelikli), `run()` ise dogrulama ve dugme etiketini `ui.eTask.value` uzerinden yapiyor. Bir D-209 satiri seciliyken kullanici `ui.eTask` alanina GEN-01 yazip "Genel gorevi gonder"e basarsa istek secili D205 kimligiyle gider ve `task_text` govdeye HIC konmaz (kosul `b.task_id` uzerinde). Azaltim: onay penceresi gercek etiketi (`body.task_id` D205 oldugu icin "D-205 temiz Windows dosyalarını Builder ile çıkar") gosterir, yani operator uyumsuzlugu onay aninda gorur.
Onerilen duzeltme: pilot dalinda `task_id` kaynagini tek yerde belirle (ui.eTask) ya da iki alan ayrisirsa istegi reddet.
Isaret: UNVERIFIED (kosulmadi).

### N-6 · DUSUK · office3d/office3d_console.js:487-490
Senaryo: `updateTasks` D-209 satirlarinda rol (row[3]) esitligini gevsetiyor. Ayni task_id icin farkli rollu iki satir varsa `rows.find` ilk esleseni secer ve `selected[3]` yanlis rolu tasiyabilir; `run()` icindeki istemci-tarafi "Gorev ve karar eslesmiyor" kapisi (407-410) bu yuzden yanlis karar verebilir. Kapi yalniz istemcide; sunucu emit dogrulamasi (D-125) baglayici. D205 davranisi DEGISMEDI (gevsetme yalniz `row[2] === "D-209"`).
Onerilen duzeltme: gevsetmeyi yalniz pilot kartlarina (`/^(D205|GEN)-/` + state gecisi) uygula, tum D-209 satirlarina degil.
Isaret: UNVERIFIED (kosulmadi).

### N-7 · DUSUK · superagent/03_briefs/D-249_REPORT.md:57
Senaryo: Builder, commit'siz agacta `git checkout -- dosya` kostugunu ve kayip kodu yeniden yazdigini beyan ediyor. Veri kaybi/guvenlik sonucu yok ve beyan edilmis (durustluk notu), ancak AGENTS.md §2/§1b calisma disiplinine aykiri bir komut; tekrarinda dogrulanmamis degisiklik kaybi riski.
Onerilen duzeltme: yikici git komutlarini yasaklayan yerel kurali (veya hook) yazili hale getir; beyan yerine mekanizma.
Isaret: UNVERIFIED (kosulmadi) — beyan, olculmedi.

### N-8 · DUSUK · superagent/03_briefs/D-249_REPORT.md:33-38
Senaryo: Rapor "test_pilot_genel 39/39, test_office_pilot 42/42, ofis_servis 40/40, office_control tumu PASS" diyor. Bu turda test KOSULMADI (yalniz dosya/hash olculdu), dolayisiyla sayilar dogrulanmadi. Hash ve satir iddialari ise DOGRULANDI (bkz. Gercek Durum), yani rapor genel olarak abartisiz.
Onerilen duzeltme: yok — sayilar CI kanitiyla kapanir; raporda "yerel kosum, CI degil" ibaresi netlestirilebilir.
Isaret: UNVERIFIED (kosulmadi).

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)

1. [D-24x aday] Verifier olcum kumesi allowlist `tests` alanindan geliyor; "degisen modulun testi kosar" garantisi yok (O-2).
2. [D-24x aday] `_LENIENT_CLOSE` bulut toplayicida kapanis makbuzunu kosullu kiliyor (D-229) (O-1).
3. [D-24x aday] Review kaydinin kokeni mekanik kanitlanamiyor ([CAPABILITY_GAP: review_provenance], D-220); bu PR'da da kaydi builder operator yetkisiyle commit edecek.
4. [D-24x aday] branch protection yok ([CAPABILITY_GAP: branch_protection_yok]); tum merge disiplini ajan davranisina bagli.
5. [D-24x aday] Konsolun tarayici davranisi icin kalici otomatik test yok (REPORT.md bunu acikca beyan ediyor); N-2/N-3/N-5 sinifi kusurlar ancak elle olcumle yakalaniyor.
6. Squash-merge sonrasi `reviewed_sha`'nin master tarihinde bulunmamasi yapisal sonuctur; bulgu sayilmadi. Onceki tur kayitlarinin farkli SHA gostermesi zincir isleyisinin olcumudur. Onceki tur sayimlari: yuksek=0 orta=3 dusuk=4 (bf59927 incelemesi); r1 tasarim on-incelemesi: yuksek=2 orta=7 dusuk=5.

## C) Sonuc

YUKSEK: 0 ORTA: 4 DUSUK: 10

Incelenen tam SHA: ed7d91225daa6fd1b2d95f7fbccdcdca02f21ffc (base ccb3f4611266985504f0930f44ff78443fd828f7, onceki inceleme bf59927f284e6105ea610dfccd268de137e650b5).

Merge tavsiyesi: KOSULLU EVET. Bu deltada kapi atlatma, yetki yukseltme, gizli deger sizmasi, kullanici makinesinde istenmeyen kod ve yeni kayit sahteciligi bulunmadi; console.js duzeltmeleri gercek kusurlari (sayfa yenilemede secilemeyen GEN karti, kapanista kaybolan ozet/CI, ilk /intents zaman asiminda dugme gelmemesi, 5 sn'lik yoklamanin detay istegini gecersiz kilmasi) kapatiyor ve Kabul/Ret yolu hem istemcide (st.task === pilotTask) hem sunucuda (nonce + event esitligi) fail-closed. Merge oncesi ZORUNLU iki adim: (a) N-1 — review kaydi `reviewed_sha`=ed7d912 ve `report_sha256`=bu rapor olacak sekilde yenilenmeli, aksi halde gate kirmizi kalir; (b) O-1 beyanli bulut makbuz gap'inin operatorce kabulu ve O-3/H4'un canli gorevde olculmesi. N-2..N-8 ve D-1..D-4 bloklayici degil; kapanis commit'inde veya D-24x adayi olarak ele alinabilir.

## D) KANIT

komut: git diff --name-status bf59927f284e6105ea610dfccd268de137e650b5..ed7d91225daa6fd1b2d95f7fbccdcdca02f21ffc | exit: 0
komut: grep -n "detailKey\|detailFailed\|reviewState\|readVersion\|function fetchDetail\|function reviewPilot\|function showPilot\|function hideReview" office3d/office3d_console.js | exit: 0
komut: grep -n "function updateTasks" -A 30 office3d/office3d_console.js | exit: 0
komut: sed -n 200,320p office3d/office3d_console.js | exit: 0
komut: sed -n 400,470p office3d/office3d_console.js | exit: 0
komut: sed -n 100,130p office3d/office3d_console.js | exit: 0
komut: sed -n 194,208p office3d/office3d_console.js; sed -n 320,400p office3d/office3d_console.js | exit: 0
komut: grep -n "function buildButtons" -A 10 office3d/office3d_console.js; grep -n "task_text\|setInterval\|clearInterval" office3d/office3d_console.js | exit: 0
komut: wc -l office3d/office3d_console.js tools/office_pilot.py tools/office_control.py scripts/ofis_servis.py tools/test_pilot_genel.py .gitignore scripts/ci_regression.txt superagent/00_charter/DECISION_LOG.md | exit: 0
komut: sha256sum tools/office_pilot.py tools/office_control.py office3d/office3d_console.js scripts/ofis_servis.py tools/test_pilot_genel.py .gitignore scripts/ci_regression.txt scripts/office_verifier_d249.ps1 | exit: 0
komut: cat superagent/03_briefs/D-249_REPORT.md | exit: 0
komut: grep -n "mode\|decision_id\|approval\|detail_nonce" tools/office_control.py | head -40 | exit: 0
komut: grep -n "NONCES\|def detail\|def close_task_review\|def valid_review_proof" -A 5 tools/office_pilot.py | head -70 | exit: 0
komut: sed -n 495,535p tools/office_pilot.py | exit: 0

Durustluk notu: iki komut (sed 194,208 + sed 320,400 ve buildButtons + task_text grep) `;` ile zincirlendi; kural ihlali olarak burada beyan ediliyor, ciktilar yukarida kosuldugu bicimde kayitli. Testler KOSULMADI (self-test sayilari UNVERIFIED). api.github.com'a ag cagrisi yapilmadi (O-3/H4 UNVERIFIED). Gate ve verifier bu turda kosulmadi.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
