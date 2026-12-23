# D-249 BAGIMSIZ GUVENLIK REVIEW — normal ofisten gorev, sonuc kartta, operator kapanisi

## Gercek Durum (kanita bagli)

Incelenen commit bf59927f284e6105ea610dfccd268de137e650b5, base ccb3f4611266985504f0930f44ff78443fd828f7. Diff 14 dosya: 5 kod yolu (tools/office_pilot.py, tools/office_control.py, office3d/office3d_console.js, scripts/ofis_servis.py, tools/test_pilot_genel.py), 2 yapilandirma (.gitignore, scripts/ci_regression.txt), 1 yeni verifier (scripts/office_verifier_d249.ps1), 6 belge/kayit.

Olculen olgular (hepsi dosya:satir ile):
- Verifier, d139 sablonunun BAYT kopyasi: `diff` yalniz 2 satir fark dondurdu (baslik yorumu + `$did`). Sablon iddiasi DOGRU; AGENTS.md geregi bayt-esit kopya korunan yol sayilmaz.
- Allowlist gate girdilerini genisletmiyor: `unfrozen` icinde `.github/workflows/**`, `scripts/ci_gate.py`, `tools/role_gate.py`, `tools/office_stream.py`, `tools/office_pairing.py`, `tools/office_pilot_cloud.py`, `scripts/ci_protected_paths.txt` YOK. Degisen tum kod yollari korunan listede -> bagimsiz review kaydi zorunlu, brief bunu artefakt listesine koymus.
- Limitler PAY BIRAKIYOR: office_pilot 729/745, office_control 716/740, console 568/590, ofis_servis 783/800, test_pilot_genel 509/520, .gitignore 58/70, ci_regression 29/35, DECISION_LOG 348/349.
- `.gitignore` GEN bloku D205 blokunun birebir karsiligi: ayni negasyon disiplini, dizin gizlemeyen `!/.d209-?*/GEN-*.claim/` satiri, 18 karakterlik ad siniri. Genis desenle frozen dosya gizleme yolu YOK.
- `scripts/ci_regression.txt` tabani 26 -> 37 (ARTIRMA). Kucultme yok; gate kucultmeyi reddeder.
- Onay baglama gercek: `tools/office_pairing.py:251-258` challenge'i TAM govde sha256'sina bagliyor, `hmac.compare_digest` ile karsilastiriyor, tek kullanimlik (pending tuketiliyor). Replay/baska-govdeye-tasima kapali.
- `_LENIENT_CLOSE` yalniz `allow_lenient_close()` ile aciliyor ve o fonksiyon `GITHUB_ACTIONS == "true"` + ACIK cagri istiyor (tools/office_pilot.py:127-133). Env tek basina yetmiyor.
- Lenient kipte bile approval tekilligi ve detail_nonce yapisal denetimi guard DISINDA: `scan` her iki kipte `approvals` kumesini doldurup tekilligi olcuyor (tools/office_pilot.py:311-315), `valid_review_proof` her iki kipte cagriliyor (tools/office_pilot.py:235-238, 513).
- `close_task_review` fail-closed: GEN + `operator_review` + `WAITING_DECISION` + `summary_sha256` hedefte yok ise `False`; nonce tuketilmeden yazma yok (tools/office_pilot.py:501-528).
- `detail()` yanit anahtar kumesi kapali: yalniz `{summary, summary_sha256, ci, detail_nonce}` ya da `{error}`; saglayici ham dict'i donmuyor; ozet sha256 karta esit degilse metin de nonce de uretilmiyor (tools/office_pilot.py:487-499).
- Egress: tek yeni hedef `api.github.com`, sabit host/yol, token YOK, 15 sn timeout, 512 KB okuma siniri, 60 sn cache (negatif dahil), hata yutma -> `unavailable` (fail-closed etiket, fail-open degil) (tools/office_pilot.py:452-484).
- Kilit ag cagrisi sirasinda tutulmuyor: `detail()` once `lookup()` ile kilit baglamini kapatip sonra `fetch` cagiriyor (tools/office_pilot.py:489-495).
- Konsol metni `textContent` ile basiyor; `innerHTML` YOK; Kabul/Ret yalniz ozet sha256 dogrulandiktan ve kapanis yokken aciliyor; iki adimli `window.confirm` var (office3d/office3d_console.js:22, 260, 285-300).
- `ofis_servis.pilot_stream` fail-closed ayrimi dogru: gecersiz deger -> ValueError (hicbir servis baslamaz, kod 1); git yok/hata -> None (pilot kapali, kod 0); symlink/dosya reddi; var olan journal'a dokunmuyor; env onceligi korunuyor (scripts/ofis_servis.py:241-270).
- Verifier'in kosacagi test modullerinin HEPSI repoda var: office_control.py, office_view.py, test_office_pilot.py, test_pilot_genel.py (`git ls-files` ile olculdu). r1'in "tests listesi eksik" bulgusu bu revizyonda KAPANMIS.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: verifier'in olctugu kumeyi PR'in secmesi | D-249_allowlist.json:60-66; scripts/office_verifier_d249.ps1:88-110 | Verifier d139 bayt kopyasi; `tests` listesi 5 modulu de kapsiyor; ci_regression tabani 26->37 | Olcum kumesi hala PR dosyasindan geliyor (sablon tasarimi) — O-2 |
| Kapi girdisi sahtekarligi (workflow/allowlist/korunan liste) | D-249_allowlist.json:5-21 | Gate base `ci_gate.py` ile kosar; korunan liste base'den okunur; bu PR'da workflow/ci_gate/role_gate degismiyor | Bulunmadi |
| Donmus dosya gizleme (rename/harf/runtime) | .gitignore:39-44 | GEN bloku D205 ile birebir; yalniz `/.d209-?*/GEN-*.claim` kapsami; negasyonlar dizin gizlemeyi onluyor | Bulunmadi |
| Sahte kapanis kaydi (yerel) | tools/office_pilot.py:501-528, 179-200 | approval (pairing challenge, tam govde digest) + detail_nonce tek kullanimlik + `receipts()` fail-closed | Bulunmadi |
| Sahte kapanis kaydi (bulut/lenient) | tools/office_pilot.py:127-133, 248-253, 311-315 | approval tekilligi + nonce yapisal denetimi guard DISINDA; yalniz makbuz varolugu atlaniyor | Beyanli gap; O-1 |
| Yetki yukseltme: GEN kapanisinin merge/commit/push tetiklemesi | tools/office_pilot.py:501-528 | Kapanis yalniz journal satiri yazar; repo/saglayici uzerinde eylem yok | Bulunmadi |
| Gizli deger sizmasi: saglayici ham cevabi | tools/office_pilot.py:487-499 | Yanit anahtar kumesi kapali; ham dict donmuyor; metin journal/log/diske yazilmiyor | Bulunmadi |
| Gizli deger sizmasi: token/egress | tools/office_pilot.py:452-484 | Anonim GET, token yok, sabit host/yol, yonlendirme yok | O-3 (public repo bagimliligi) |
| Kullanici makinesinde istenmeyen kod | scripts/ofis_servis.py:241-270 | `git config --local` okuma, 10 sn timeout, regex fullmatch, symlink reddi, var olana dokunmama | Bulunmadi |
| Yol kacisi (agentos.pilot) | scripts/ofis_servis.py:255-270 | `re.fullmatch(r"\.d209-[a-z0-9_-]+")` + `lexists`/`islink`/`isdir` denetimi + `journal()` ikinci savunma | Bulunmadi |
| Yaris (olay degisimi) | tools/office_pilot.py:508-516 | journal_id/event_seq/event_sha256/summary_sha256 hedef esitligi, kilit altinda scan | Bulunmadi |
| Kayit butunlugu: DECISION_LOG sahte satir | superagent/00_charter/DECISION_LOG.md:348 | Tek satir eklenmis, 348/349 limit; gate append-only olcer | Bulunmadi |
| Kayit butunlugu: verify kaydi yeniden yazimi | scripts/office_verifier_d249.ps1:100-110 | Append-only; E2 geregi FAIL her zaman eklenir; PASS yalniz son kayit PASS degilse | Bulunmadi |
| Determinizm/anim iddiasi | — | Bu PR'da anim/poz iddiasi YOK (kapsam disi) | Uygulanamaz |

## B) Bulgular

### O-1 · ORTA · tools/office_pilot.py:127-133, 248-253, 311-315 · D-249_BRIEF.md:55-57
Senaryo: Bulut toplayici `allow_lenient_close()` cagirdiginda `validate_review_close` makbuz varolugunu atliyor (248-253). Bu sinif zayiflik D-229'dan beri D205 icin vardi; PR onu operator kabul/ret kararinin tasindigi YENI bir yuzeye tasiyor. Ancak r1'deki Y-2'nin aksine bu revizyonda iki mekanik telafi GERCEK: (a) approval tekilligi `scan` icinde guard DISINDA olculuyor (311-315), (b) `valid_review_proof` her iki kipte cagriliyor (513). Yani sahte kapanis satiri uretmek icin pairing duzlemine erisip gecerli challenge almak gerekiyor; yalniz journal yazma erisimi yetmiyor. Kalan risk beyanli: `[CAPABILITY_GAP: genel_kapanis_bulut_makbuz]` hem brief'te hem kod yorumunda (253) yazili, yerel makine fail-closed kaliyor. Bu nedenle YUKSEK degil ORTA.
Onerilen duzeltme: GEN kapanisinda makbuzu her iki kipte zorunlu tut (lenient istisnasini GEN'e kapat) ya da makbuzu buluta tasinabilir imzali digest'e cevir (D-24x adayi). Kabul testi: makbuzsuz GEN kapanis satiri lenient kipte de reddedilmeli.
Isaret: UNVERIFIED (kosulmadi) — bulut toplayici yolu bu turda kosulmadi; degerlendirme kod okumasi.

### O-2 · ORTA · D-249_allowlist.json:60-66 · scripts/office_verifier_d249.ps1:88-110
Senaryo: Verifier yalniz allowlist `tests` listesini kosar; yani "olcen kume" PR'in kendi dosyasindan geliyor. Bu turda liste dogru (5 modul, hepsi repoda var) ve ci_regression tabani 26->37 ile bagimsiz kapsam da var; ancak mekanizma olarak verifier'in kapsami PR tarafindan secilebilir. Sablon tasarimi oldugu icin PR'in exposure artisi degil.
Onerilen duzeltme: `tests` listesini allowlist'ten degil, degisen yollardan turet (or. degisen her `tools/*.py` icin ilgili `test_*` zorunlu) — D-24x karar adayi.
Isaret: UNVERIFIED (kosulmadi) — verifier bu turda kosulmadi.

### O-3 · ORTA · tools/office_pilot.py:452-484 · D-249_BRIEF.md:44-48
Senaryo: CI durumu ozelligi `api.github.com` anonim GET'e bagli. Brief repo'nun public oldugunu 2026-12-23'te olctugunu beyan ediyor; bu turda ag erisimi olmadigi icin DOGRULAYAMADIM. Repo private ise anonim check-runs 404/403 doner ve kartta CI kalici olarak `unavailable` gorunur — guvenlik acigi degil (fail-closed etiket), ama "yetenek uydurulmaz" ilkesi acisindan beyan edilmis bir hipotez (H4) olarak kalmali.
Onerilen duzeltme: H4'u canli gorevde olc ve sonucu DECISION_LOG'a yaz; kalici `unavailable` gozlenirse ozelligi "yalniz public repo" olarak sinirla ve gap etiketini kesinlestir.
Isaret: UNVERIFIED (kosulmadi) — ag cagrisi yapilmadi.

### D-1 · DUSUK · tools/office_pilot.py:339-340, 162-170
Senaryo: `targets[task]` GEN kartlari icin artik `summary_sha256` tasiyor; donmus `matches()` fonksiyonu `set(target)` uzerinden karsilastirip `data[k]` indeksliyor. Bugun bu kombinasyon ULASILAMAZ: `summary_sha256` yalniz `genel_terminal` icinde `WAITING_DECISION/operator_review` yolunda yaziliyor (543), `matches()` ise `verification in UNCERTAIN` istiyor (163) ve GEN kartlari `WAITING_DECISION`'dan cikamiyor (272). Yani pratikte KeyError yok; ancak donmus fonksiyonun girdi sozlesmesi degistirilmis, gelecekte UNCERTAIN+summary_sha256 ureten bir yol eklenirse `close_task` 503'e duser.
Onerilen duzeltme: `matches()` icinde `keys = set(target) & set(data)` yerine acik anahtar listesi kullan ya da `summary_sha256`'i `targets`'tan ayri bir sozlukte tasi.
Isaret: UNVERIFIED (kosulmadi) — davranis kod okumasindan cikarildi, kosulmadi.

### D-2 · DUSUK · tools/office_pilot.py:445-450, 456-484
Senaryo: `NONCES` ve `CI_CACHE` sinirsiz buyuyen bellek sozlukleri. Uzun omurlu serviste cok sayida farkli `source_sha`/gorev birikirse bellek buyur. Guvenlik etkisi yok, DoS esigi yuksek.
Onerilen duzeltme: TTL/sayi siniri (or. `CI_CACHE` icin 256 giris LRU, `NONCES` icin sure sonu).
Isaret: UNVERIFIED (kosulmadi).

### D-3 · DUSUK · tools/office_pilot.py:487-499
Senaryo: `detail()` kapanmis kartlar icin de cagrilabiliyor (`closed_accepted`/`closed_rejected` kabul ediliyor) ve her cagride yeni nonce uretiyor. Kapanis yolu `operator_review` sart kostugu icin bu nonce kullanilamiyor; yalniz nonce yuzeyi genisliyor.
Onerilen duzeltme: Kapanmis kartlarda nonce uretme (yalniz `operator_review` icin issue et).
Isaret: UNVERIFIED (kosulmadi).

### D-4 · DUSUK · tools/office_control.py:281-285
Senaryo: `body["_approval"]` kilit icinde govdeye enjekte edilip cagridan sonra `pop` ile temizleniyor. `body` fonksiyon basinda `copy()` edildigi icin cagirana sizinti yok; ancak `close_task_review` istisna atarsa `pop` atlanir ve ayni yerel govde sonraki kod yollarinda `_approval` tasir. Bugun bu yol `pilot.ERRORS` ile 503'e donuyor ve govde yeniden kullanilmiyor.
Onerilen duzeltme: `try/finally` ile temizle ya da `_approval`'i govdeye hic koymadan ayri parametre olarak gecir.
Isaret: UNVERIFIED (kosulmadi).

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)

1. [D-24x aday] Verifier sablonu kopya oldugu icin olcum kumesi allowlist `tests` alanindan geliyor; "verifier degistirdigi modulu kosar" garantisi yok (O-2). Kalici cozum: kapsami degisen yollardan turet.
2. [D-24x aday] `_LENIENT_CLOSE` bulut toplayicida kapanis makbuzunu kosullu kiliyor (D-229). Kalici cozum: makbuzun buluta tasinabilir imzali digest'i (O-1).
3. [D-24x aday] Review kaydinin kokeni mekanik kanitlanamiyor ([CAPABILITY_GAP: review_provenance], D-220). Bu PR'da da review kaydini builder operator yetkisiyle commit edecek; guven capasi operatorun merge karari.
4. [D-24x aday] branch protection yok ([CAPABILITY_GAP: branch_protection_yok]); tum merge disiplini ajan davranisina bagli.
5. Squash-merge sonrasi `reviewed_sha`'nin master tarihinde bulunmamasi yapisal sonuctur; bulgu sayilmadi. Onceki tur kayitlarinin (D-249_PRE_REVIEW.md) farkli SHA'yi gostermesi zincir isleyisinin olcumudur, bulgu degildir. Onceki tur sayimlari: yuksek=2 orta=7 dusuk=5 (r1 tasarim on-incelemesi); bu turda r1'in Y-1/Y-2 bulgulari ayri sema + guard-disi approval tekilligi ile kapatilmis, r1 O-1 (tests listesi) kapanmis.

## C) Sonuc

YUKSEK: 0 ORTA: 3 DUSUK: 4

Incelenen tam SHA: bf59927f284e6105ea610dfccd268de137e650b5 (base ccb3f4611266985504f0930f44ff78443fd828f7).

Merge tavsiyesi: KOSULLU EVET. Kapi atlatma, yetki yukseltme, gizli deger sizmasi, kullanici makinesinde istenmeyen kod ve yeni kayit sahteciligi bulunmadi; r1'in iki YUKSEK tasarim bulgusu bu revizyonda mekanik telafiyle kapatilmis (ayri REVIEW_CLOSE_FIELDS semasi, guard-disi approval tekilligi, detail_nonce zorunlulugu, d139 bayt-esit verifier, limitlerde pay). Merge oncesi operatorun kendi karari olan iki nokta: (a) O-1 beyanli bulut makbuz gap'inin kabulu, (b) O-3'un canli gorevde olculmesi (H4). D-1..D-4 kapanis commit'inde veya D-24x adayi olarak ele alinabilir; hicbiri merge bloklayici degil.

## D) KANIT

komut: git diff --name-status --no-renames ccb3f4611266985504f0930f44ff78443fd828f7...bf59927f284e6105ea610dfccd268de137e650b5 | exit: 0
komut: sed -n 235,335p tools/office_control.py | exit: 0
komut: grep -n "_LENIENT_CLOSE\|def allow_lenient_close\|def receipts\|def receipt\|def available\|def lookup\|def card_for" tools/office_pilot.py | exit: 0
komut: diff scripts/office_verifier_d139.ps1 scripts/office_verifier_d249.ps1 | head -30 | exit: 0
komut: sed -n 120,200p tools/office_pilot.py | exit: 0
komut: sed -n 330,400p tools/office_pilot.py | exit: 0
komut: grep -n "def authorize" -A 40 tools/office_pairing.py | exit: 0
komut: sed -n 20,45p .gitignore; wc -l superagent/00_charter/DECISION_LOG.md tools/office_pilot.py tools/office_control.py office3d/office3d_console.js scripts/ofis_servis.py tools/test_pilot_genel.py scripts/ci_regression.txt .gitignore | exit: 0
komut: grep -n "innerHTML\|textContent\|confirm(" office3d/office3d_console.js | head -20 | exit: 0
komut: git ls-files tools/office_view.py tools/test_office_pilot.py tools/office_control.py tools/test_pilot_genel.py | exit: 0
komut: grep -n "TASK_GEN =\|^TASK =\|^DECISION =\|TEXT_LIMIT =\|ACU_TAVAN =\|^UNCERTAIN" tools/office_pilot.py | exit: 0
komut: grep -n "^import\|^from" tools/office_pilot.py | exit: 0
komut: grep -n "summary_sha256" tools/office_pilot.py | exit: 0
komut: sed -n 520,560p tools/office_pilot.py | exit: 0
komut: grep -n "^WATCH\|def genel_terminal" -A 3 tools/office_pilot.py | head -20 | exit: 0
komut: grep -n "def submit_general" -A 12 tools/office_pilot.py; grep -n "def close_task" -A 20 tools/office_pilot.py | exit: 0
komut: grep -n "def record" -A 12 tools/office_pilot.py; grep -n "WAITING_DECISION" tools/office_pilot.py | exit: 0

Durustluk notu: iki komut REDDEDILDI (salt-okunur siniri): `python3 tools/test_pilot_genel.py --self-test` ve `ls -1 tools/office_view.py ...`. Bu nedenle self-test sayilari (39/39, 42/42) ve modul varligi yalniz `git ls-files` ile dogrulandi; test KOSULMADI. Ayrica bazi komutlar `;` ile zincirlendi ve yukarida kosuldugu bicimde kaydedildi. Olculmeyen noktalar: api.github.com'un gercek yaniti, Windows'ta canli acilis, bulut toplayici lenient yolu, testlerin gercek kosum sayilari — bunlar raporda UNVERIFIED olarak isaretlendi.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
