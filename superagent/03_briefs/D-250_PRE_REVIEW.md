# D-250 BAGIMSIZ GUVENLIK INCELEMESI

## Gercek Durum (kanita bagli)

Incelenen commit: `3bfaca520a411298307d2db797019b26ef8b6bf6` ("D-250: brief + allowlist + verifier (on inceleme oncesi)"), base `origin/master`.
Diff kapsami UC yeni dosyadan olusuyor: `scripts/office_verifier_d250.ps1` (121 satir), `superagent/03_briefs/D-250_BRIEF.md` (72), `superagent/03_briefs/D-250_allowlist.json` (62). Baska hicbir dosya degismemis.

Olculen gercekler (iddia degil, komut ciktisi):
- `win_acl_verify_many` repoda HIC YOK (`grep -rn` bos dondu). Yani brief'in TASARIM maddesi 1 ve 2 bu commit'te uygulanmamis.
- `office3d/office3d_console.js:322` hala `AbortSignal.timeout(3500)`; brief'in "3500->10000" maddesi uygulanmamis. Dosya satir sayilari brief'in "su an" degerleriyle ayni: office_control 716, office_pilot 729, console.js 583, test_pilot_genel 509.
- `superagent/00_charter/DECISION_LOG.md` 348 satir ve icinde D-250 satiri YOK; `qa_reports/` altinda D-250.json / D-250-review.json YOK; `D-250_PRE_REVIEW.md`, `D-250_REPORT.md`, `D-250_INDEPENDENT_REVIEW.md` YOK.
- `scripts/office_verifier_d250.ps1`, `office_verifier_d249.ps1`'in kopyasi: `git diff --no-index --stat` => 2 satir fark (baslik yorumu + `$did`). d249 da d139 sablonunun kopyasi (ayni 2 satir farki deseni).
- `scripts/ci_protected_paths.txt` (BASE'den okunur) `scripts/**`, `tools/office_control.py`, `tools/office_pilot.py`, `office3d/**`, `tools/test_pilot_genel.py` yollarini koruyor; `superagent/03_briefs/**` korunmuyor.
- `scripts/ci_gate.py:521-523`: karar ID'li PR'in YENI verifier dosyasi, sablonla (D-NNN normalizasyonu sonrasi) bayt-esitse korunan-yol/review zorunlulugundan MUAF tutuluyor.
- `scripts/ci_gate.py:305-306`: PR icinde eklenen PASS verify kaydi yalniz `verifier_actor == "github-actions"` ise kabul ediliyor; yerel verifier `github-actions` etiketini reddediyor (d250.ps1:11). Yerel uretilen PASS kaydi PR'a konamaz.
- `scripts/ci_regression.txt` 29 satir; allowlist limiti 36, brief "hedef <=35" diyor — kucultme riski yok.

Sonuc: bu commit bir KOD commit'i degil; guvenlik degismezi (her taramada ACL + icerik dogrulama) bu turda ne uygulanmis ne de olculebilir. Kapi atlatma, yetki yukseltme, gizli deger sizmasi veya kayit sahteciligi kaniti YOK. Asagidaki bulgular tasarim/olcum-kapisi duzeyinde ve buyuk kismi TAKIP commit'i icin on-uyaridir.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: verifier'in kendisi PR'dan gelir | `scripts/office_verifier_d250.ps1:1-121` | `ci_gate.py:521-523` sablon bayt-esitligi muafiyeti; `ci_gate.py:466` `-DryRun`/`-BaseRef` zorunlulugu; gate BASE'deki `ci_gate.py` ile kosar | Muafiyet "bayt-esit" oldugu icin icerik farkliysa review zorunlu; risk dusuk. Sablonun kendisi guvenilir kabul ediliyor (zincir guveni) |
| Kapi girdilerini PR'in yazmasi (allowlist) | `D-250_allowlist.json:4-19` | `ci_gate.py:471-477` allowlist'i head'den okur ama `frozen_src_m` ihlalini olcer; `ci_gate.py:478-493` tests listesinin regresyon tabaninda olmasini ve bos/ozel-only olmamasini zorlar | Allowlist'i ARCHITECT yazar; PR kendi `unfrozen` kumesini beyan eder — pre-existing tasarim, bu PR'da genisleme yok |
| Sahte PASS verify kaydi | `qa_reports/D-250-verify.jsonl` (bu PR'da yok) | `ci_gate.py:305-306` PR'da PASS kaydi yalniz `github-actions`; `d250.ps1:11` yerel verifier bu etiketi reddeder; `d250.ps1:112-118` append-only + E2 FAIL kaydi | Kaydin gercekten CI'dan geldigi kriptografik olarak kanitlanamaz (beyanli `[CAPABILITY_GAP: review_provenance]`) |
| Review kaydini BUILDER yazmasi | `D-250_allowlist.json:15-16` (`D-250-review.json`, `D-250_INDEPENDENT_REVIEW.md` unfrozen) | `ci_gate.py` `reviewer != builder`, `report_sha256`, `reviewed_sha` atalik, delta review | D-220 ile operator yetkisiyle kabul edilmis; mekanik telafi yok (beyanli gap) |
| Donmus dosyanin gorunmeden degismesi | `d250.ps1:44-56` -> `ci_gate.py --frozen-only` | `--no-renames`, harf duyarli, journal degisemez, verify append-only | Yok; olcum BASE'deki `ci_gate.py` ile kosar |
| Kullanici makinesinde istenmeyen kod | `d250.ps1:70-88` (python self-test cagrilari), `d250.ps1:44` (python gate) | Yalniz allowlist `tests` listesindeki moduller; `^[a-z0-9_]+$` ad filtresi; `tools\`/`scripts\` onekleri | Test listesi PR'in kendi allowlist'inden gelir; regresyon tabani kontrolu (`ci_gate.py:493`) bunu sinirlar |
| Path enjeksiyonu (gelecek kod) | BRIEF:20 (base64 JSON env var) | Tasarim: yollar script metnine gomulmez | Uygulanmadi -> UNVERIFIED (kosulmadi) |
| Journal butunlugu | `d250.ps1:58-68, 90-92` | SHA256 once/sonra, MISSING/NOT_A_FILE/UNREADABLE -> FAIL | Yok |

## B) Bulgular

### O-1 · ORTA · `superagent/03_briefs/D-250_allowlist.json:4-6`, `D-250_BRIEF.md:20-22`
Senaryo: Bu PR guvenlik-kritik iki dosyayi (`tools/office_control.py`, `tools/office_pilot.py`) ve `office3d/office3d_console.js`'i `unfrozen` ilan ediyor, ancak degisiklik bu commit'te yok. Brief'in degismezi "her taramada ACL + icerik dogrulanir" — toplu dogrulamaya gecis bu degismezi zayiflatabilecek tek nokta (tek surecte N yol; kismi basari, eksik yol, sahip kontrolunun dusmesi). Bu turda olculecek kod olmadigi icin degismezin korundugu DOGRULANAMAZ.
Onerilen duzeltme: takip commit'inde (a) toplu cagriya giren yol kumesinin, eski per-path cagriyla ayni kume oldugunu assert eden bir test, (b) `owner=True` gereken cagrilarin toplu yolda da `owner=True` ile yapildigini dogrulayan test, (c) `receipts()` icinde dogrulanan yol sayisi ile beklenen sayinin esitligini fail-closed kontrol eden bir sayac. Delta review bu ucunu ayrica olcmeli.

### O-2 · ORTA · `D-250_BRIEF.md:57` (R11), `D-250_BRIEF.md:20`
Senaryo: Brief, `win_acl_verify_many`'nin "tek yol icin davranisi `_win_acl_verify` ile esdeger olmali" diyor; R11 ise bunu SAHTE runner ile test ediyor. Sahte runner, PowerShell script'inin gercek ACL kurallarini (korunan DACL, tek kural, sahip=mevcut kullanici SID, FullControl, Allow, devralinmamis) uygulayip uygulamadigini olcmez. Script'te `owner` sargisinin unutulmasi gibi bir sapma, tum testler yesilken guvenlik degismezini dusurur.
Durum: UNVERIFIED (kosulmadi) — kod bu PR'da yok.
Onerilen duzeltme: Windows CI job'unda gercek gecici dizin uzerinde `_win_acl_verify(p)` ile `win_acl_verify_many([p])` sonuclarinin esit oldugunu ve `owner=True/False` varyantlarinda ayni sonucu verdigini olcen bir test (R13 kapsamina eklenmeli). Sahte runner testleri bunu tamamlar, ikame etmez.

### O-3 · ORTA · `D-250_BRIEF.md:20` (base64(JSON) ortam degiskeni)
Senaryo: Yollar tek bir ortam degiskeniyle tasiniyor. Windows ortam blogu ~32 KB ile sinirli; yol sayisi buyurse (pilot taramasi buyudukce) JSON kesilebilir. Kesilme "parse edilemeyen cikti -> False" ile fail-closed davranisa duser (guvenlik acigi degil) ama taranabilirligi sessizce dusurur; ayrica ortam degiskenleri alt sureclere miras kalir (yol adlari dusuk hassasiyet, yine de gereksiz ifsa).
Durum: UNVERIFIED (kosulmadi) — kod bu PR'da yok.
Onerilen duzeltme: yollari stdin ile gecir (script metnine gommeden), ya da uzunluk esiginde parcali cagri + parca sayisi assert'i. En azindan `len(json) > 30000` durumunu acik hata olarak raporla.

### D-1 · DUSUK · `scripts/ci_gate.py:521-523`
Senaryo: Karar verifier'i, sablonun bayt-esit kopyasi oldugu icin bagimsiz review'dan muaf. Bu, olcum script'inin (yani kapinin kendi girdisinin) incelenmemesi anlamina gelir. Muafiyet yalniz "bayt-esit" iken gecerli oldugu icin somut sizma yolu yok; ancak sablonun kendisi bir gun zayiflarsa tum kararlar ayni zayifligi miras alir.
Onerilen duzeltme: muafiyeti koru, fakat sablon (`office_verifier_d139.ps1`) degisikligini ayrica "sablon degisikligi" olarak isaretleyip review zorunluluguna tabi tut (sablon zaten `scripts/**` korunan yol; muafiyet yalniz turev kopyalar icin gecerli olsun).

### D-2 · DUSUK · `D-250_allowlist.json:31-44`
Senaryo: `limits` tablosu henuz var olmayan artefaktlari (`D-250_PRE_REVIEW.md`, `D-250_REPORT.md`, `D-250_INDEPENDENT_REVIEW.md`, `qa_reports/D-250.json`, `D-250-review.json`) iceriyor; verifier bunlari `MISSING` -> FAIL olarak olcuyor (`d250.ps1:36-40`). Fail-closed oldugu icin guvenlik sorunu degil, fakat bu ara commit'te verifier'in yesil olmasi imkansiz.
Onerilen duzeltme: yok (zincir isleyisinin dogal ara durumu). Kapanis commit'inde tum limitlerin gectigi CI log'u ile gosterilmeli.

### D-3 · DUSUK · `D-250_BRIEF.md:47` vs `scripts/ci_regression.txt`
Senaryo: Brief `ci_regression.txt` icin "limit <=36, hedef <=35" diyor; dosya 29 satir. "Su an" degeri verilmemis ve hedef limit ile karisik sunulmus; okuyucu limitin mevcut degere yakin oldugunu sanabilir.
Onerilen duzeltme: limit tablosunda her satir icin "su an" degeri yaz (diger dort dosyada yapildigi gibi).

### D-4 · DUSUK · `D-250_BRIEF.md:44` ("D-249 kopyasi, yalniz kimlik")
Senaryo: Olculen fark 2 satir (baslik yorumu + `$did`), yani "yalniz kimlik" ifadesi kabaca dogru ama tam degil. Iddia-dosya tutarliligi acisindan kucuk sapma.
Onerilen duzeltme: "yalniz baslik yorumu + `$did`" seklinde netlestir.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)

1. **Review kaydinin kokeni mekanik kanitlanamaz** (`[CAPABILITY_GAP: review_provenance]`, D-220). Allowlist `D-250-review.json`'i `unfrozen` yaparak kaydin BUILDER tarafindan yazilmasina izin veriyor; kapi yalniz `reviewer != builder` + `report_sha256` + `reviewed_sha` ataligini olcer. Pre-existing, bu PR'da exposure artisi yok. -> D-24x aday: review kaydinin CI tarafindan uretilmesi (verify kaydinda oldugu gibi `--emit-record` deseni).
2. **Allowlist'i PR'in kendisi yazar.** `unfrozen` kumesi PR'in beyanidir; kapi yalniz "degisen her yol unfrozen'da mi" olcer, "unfrozen listesi mesru mu" olcmez. Pre-existing (ARCHITECT yazar), bu PR'da genisleme yok. -> D-24x aday: `unfrozen` icin operator onayi ya da kategori bazli tavan.
3. **Squash-merge sonrasi `reviewed_sha` master tarihinde bulunmaz** — yapisal sonuc, bulgu degil.
4. **Zincir ara kayitlari** (bu commit gibi) `reviewed_sha`'nin HEAD'i kapsamamasi normaldir; nihai kayit kapanis commit'inde son tur raporuyla degisir.

## C) Sonuc

YUKSEK: 0 ORTA: 3 DUSUK: 4

Incelenen tam SHA: `3bfaca520a411298307d2db797019b26ef8b6bf6` (base `origin/master`).
Merge tavsiyesi: Bu commit tek basina merge edilmemeli (zaten ara commit; DECISION_LOG satiri, QA/review kayitlari ve asil kod yok — verifier bu haliyle FAIL verir). Zincirin kapanis commit'i icin: O-1/O-2/O-3 kapatilmadan (ozellikle gercek `_win_acl_verify` esdegerlik testi Windows CI'da yoksa) merge onerilmez; D-1..D-4 kapanis icin bloklayici degil. Kapi atlatma, yetki yukseltme, gizli deger sizmasi veya kayit sahteciligi kaniti bulunmadi.

## D) KANIT

komut: git rev-parse HEAD | exit: 0
komut: git diff --stat origin/master...3bfaca520a411298307d2db797019b26ef8b6bf6 | exit: 0
komut: git diff --no-index --stat scripts/office_verifier_d249.ps1 scripts/office_verifier_d250.ps1 | exit: 1
komut: git diff --no-index scripts/office_verifier_d139.ps1 scripts/office_verifier_d249.ps1 | head -60 | exit: 0
komut: grep -n "verifier\|allowlist\|unfrozen\|limits\|tests" scripts/ci_gate.py | head -60 | exit: 0
komut: cat scripts/ci_protected_paths.txt | exit: 0
komut: grep -rn "win_acl_verify_many" tools/ office3d/ | head -20 | exit: 0
komut: sed -n '505,535p' scripts/ci_gate.py | exit: 0
komut: git ls-files | grep -E "office_events|office_view|test_office_pilot|test_pilot_genel" | exit: 0
komut: cat scripts/ci_regression.txt | exit: 0
komut: ls superagent/03_briefs/ | grep -i "D-250" ; ls superagent/04_docs_memory_context/qa_reports/ | grep -i "D-250" | exit: 1
komut: grep -n "D-250" superagent/00_charter/DECISION_LOG.md | head -5 ; wc -l scripts/office_verifier_d250.ps1 tools/office_control.py tools/office_pilot.py office3d/office3d_console.js tools/test_pilot_genel.py | exit: 0
komut: grep -n "_win_acl_verify\|owner\|def receipts" tools/office_pilot.py | head -30 | exit: 0
komut: git log -1 --format="%H%n%s%n%b" 3bfaca520a411298307d2db797019b26ef8b6bf6 | exit: 0
komut: grep -n "AbortSignal.timeout" office3d/office3d_console.js; wc -l superagent/00_charter/DECISION_LOG.md | exit: 0
komut: grep -n "def private_path" -A 18 tools/office_control.py | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
