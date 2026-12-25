# D-255 BAGIMSIZ INCELEME — 5b4bc8505fb306ca43cf51a129ff929d7720c31f

## Gercek Durum (kanita bagli)

Incelenen tam SHA 5b4bc8505fb306ca43cf51a129ff929d7720c31f (taban/merge-base ba3d058126a9b9d15ebee7d59259e8237fce830b; `git merge-base` ile olculdu). Diff 17 dosya: 11 ekleme + 6 degisiklik, silme/rename YOK (`git diff --no-renames --name-status`: hepsi M veya A; `office_events.jsonl` diffte yok). Urun kodu ana yuzeyi: `tools/office_pilot_durum.py` (161 satir, yeni), `tools/office_pilot_kurtarma.py` (+`_izlenen`, tek arguman), `tools/office_control.py` (korumali import + `/pilot` yanitina `calisma` alani), `office3d/office3d_console.js:380` (tek satir). Kapi girdileri: `scripts/office_verifier_d255.ps1` D-139 sablonunun `$did` satiri disinda bayt-esit (`git diff --no-index` ile olculdu, exit 1 = beklenen fark); `scripts/ci_protected_paths.txt:42-43` yalniz iki ekleme; `scripts/ci_regression.txt:32` yalniz `test_pilot_durum 13` eklemesi; allowlist `tests` = `office_stream` + `journal_sha_unchanged`.

Olculen kosular (bu makinede, Linux): `tools/test_pilot_durum.py --self-test` 13/13 OK exit 0; `tools/test_pilot_kurtarma.py --self-test` 30 OK exit 0; `tools/test_pilot_durdur.py --self-test` 23 OK exit 0; `tools/office_control.py --self-test` tum C denetimleri OK exit 0; `scripts/office_control_cors_test.py` exit 0; `scripts/ci_gate.py --self-test` 102/102 PASS exit 0. `node --check office3d/office3d_console.js` KOSULAMADI (exit 127, node yok) -> konsol ve R12 JS testi UNVERIFIED (kosulmadi). PowerShell verifier, Windows, gercek saglayici ve tarayici UNVERIFIED (kosulmadi).

Kayit butunlugu olcumu: `superagent/03_briefs/D-255_INDEPENDENT_REVIEW.md` sha256 = e4c17f3d6a277417e03b0feeabc8c5ea01b8fbb8579eb92ceff6ca4867607de1, `D-255-review.json:9` `report_sha256` ile birebir ayni. Review `reviewed_sha` 2e0d1b0 HEAD'in atasi (`git merge-base --is-ancestor` exit 0). `reviewer: deepseek` defterde `kritik: true` (`REVIEWER_REGISTRY.json:6-7`), `builder: devin`, `reviewer != builder`, verdict satiri tam bir kez ve json alanlariyla esit. `DECISION_LOG.md:360` satiri tabana gore yalniz SONA ekleme (append-only; taban diff'i `@@ -357,3 +357,4 @@` tek ekleme). ANCAK: PR'in SON commit'i 5b4bc85, review'dan (2e0d1b0) SONRA `tools/test_pilot_durum.py:30`'u degistiriyor; bu dosya kapanis yolu degil (bkz. O-1). Satir sayilari allowlist limitlerinin altinda (`wc -l`: durum 161/180, test 299/350, kurtarma 173/190, control 766/775, konsol 755/760, d213 322/340, regression 34/38, protected 49/54, verifier 121/135, D-210 150/165, DECISION_LOG 360/370, review md 48/400, review.json 32/110).

Siniflandirma modeli iddialari (dosyadan, kanit degeri tasimaz): builder_model: devin/swe-2.1 · reviewer_model: deepseek-ai/deepseek-v4.1-flash-1214 (munito.ai). Bu satirlar `D-255-review.json:11-12` ve `D-255_INDEPENDENT_REVIEW.md` sonunda beyan edilmis; review oturumunun gercekligi mekanik olarak dogrulanamaz (UNVERIFIED).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: review'siz/delta'siz yesil | `scripts/ci_gate.py:265-279,415-418`; `qa_reports/D-255-review.json:5` | `contributed()` review'dan sonra kapanis disi degisikligi FAIL eder; `check_review` verdict/SHA zinciri | O-1: son commit test dosyasini degistirdi -> gate kirmizi (atlatma yok, merge bloke). Kosuldu: davranis kod okumasi, CI kosusu UNVERIFIED (kosulmadi) |
| Kapi girdilerini PR yazmasi | `scripts/ci_protected_paths.txt:42-43`, `scripts/ci_regression.txt:32`, `D-255_allowlist.json` | Kapi listeleri/regresyon tabani/sablon `origin/master`+base'den (`ci_gate.py:101-128,462,517`); regresyon kucultulemez | Yeni modul/yollari bu PR ekliyor; liste buyutme PR icinden bu turda etkisiz. `tools/` disi varsayilan korunmaz (beyanli gap) |
| Donmus dosyanin gizli degisimi (rename/harf/journal/runtime) | butun diff; `office_events.jsonl` yok | `--no-renames`, harf duyarli unfrozen, journal muaf degil (`ci_gate.py:245-262`) | Yok (olculdu: name-status M/A, silme/rename 0) |
| Kullanici makinesinde istenmeyen kod/ag/yazma | `tools/office_pilot_durum.py:53-88,98-113,140-161`; `tools/office_control.py:16,484-486` | Yeni modulde subprocess/ag/dosya yazimi yok; `pilot.LOCK` kullanilmaz; hata yutulur, `/pilot` 200 kalir; modul yoksa alan cikmaz | Her `/pilot` yoklamasinda (5 sn) tum pilot gunlugu okunur (D-1); 64 oturum tavani tam |
| Gizli deger sizmasi (token, gorev metni, yol, hata metni, oturum kimligi) | `tools/office_pilot_durum.py:15-50,116-137`; `office3d_console.js:380` | Kapali sozlukler (`HATA`,`NEDEN`,`ACIK`), sabit metin, `textContent`; R3 testi (kosuldu) | Saticiya ozgu degerlerin gercek davranisi UNVERIFIED (kosulmadi) |
| Kayit butunlugu (review/verify/DECISION_LOG sahteciligi) | `D-255-review.json`, `D-255_INDEPENDENT_REVIEW.md`, `DECISION_LOG.md:360` | `report_sha256` esit (olculdu), verdict tek-eslesme, append-only log, `record_sha256` kurali | O-2: review kaydini BUILDER yazip commit ediyor (beyanli); kapi kokeni olcemez |
| Workflow / tedarik zinciri | `.github/workflows/verify.yml:29,41,56` | Action'lar commit SHA'ya pinli; workflow bu PR'da DEGISMEDI; `gate` job'u origin/master ci_gate.py kosar | [CAPABILITY_GAP: ci_tanimi_pr_icinden] beyanli; workflow degistiren baska PR'i yalniz CODEOWNERS durdurur |
| Verifier'in sablondan sapmasi / fail-open olcumu | `scripts/office_verifier_d255.ps1:10` | `git diff --no-index` ile d139'a karsi tek fark `$did`; gate sablon karsilastirmasi (`ci_gate.py:521-523`) | Yok (olculdu) |
| Konsolda HTML/kod enjeksiyonu | `office3d/office3d_console.js:380` | `Array.isArray` + `textContent`; R12 testi eklenmis | R12'in CI'da gercekten kostugu bu incelemede UNVERIFIED (kosulmadi, node yok) (D-5) |
| Testlerin gevsetilmesi | `tools/test_pilot_durum.py:30` | Son commit SADECE mock'u kaldiriyor (`acl_sahte` R7'de artik cagrilmiyor), assert'ler degismedi, 13/13 kosuldu | Windows'ta gercek ACL yolunun token dizinini yonlendirip yonlendirmedigi UNVERIFIED (kosulmadi) (D-3) |

## B) Bulgular

**O-1 — ORTA — Review kaydi bu HEAD'i kapsamiyor; delta inceleme eksik, kapi kirmizi**
Dosya:satir: `qa_reports/D-255-review.json:5` (`reviewed_sha` = 2e0d1b03a3dc71b63011537f3112a3a240f95caa), `tools/test_pilot_durum.py:30` (5b4bc85'te degisti), `scripts/ci_gate.py:265-279` ve `:415-418`, `D-255_REPORT.md:97`.
Senaryo: PR'in son commit'i (5b4bc85) `setUp` kosulunu `"r10" not in name` -> `not any(r in name for r in ("r07","r10"))` yapiyor. `tools/test_pilot_durum.py` kapanis yolu degil (`closing()` listesinde yok). `contributed(base, 2e0d1b0, 5b4bc85, num)` bu yolu `extra` listesine koyar ve `check_review` "review'dan sonra yalniz kapanis yollari degisti" kontrolu FAIL olur. Yani bu HEAD'de `gate` job'u mekanik olarak KIRMIZI olmalidir; `D-255_INDEPENDENT_REVIEW.md` ve `DECISION_LOG.md:360` ise delta olarak yalniz 2e0d1b0'i belgeliyor. Kapi fail-closed oldugu icin atlatma yok; ancak kayit, merge edilecek agaci kapsamiyor ve kirmizi CI'ya ragmen merge edilirse mekanik dayanak yok. Davranis koddan cikarildi: `gate` FAIL'i KOSULMADI (ci_gate.py bu PR uzerinde KOSULMADI; yalniz self-test 102/102 kosuldu).
Duzeltme: 5b4bc85 sonrasi icin yeni bir bagimsiz delta inceleme kaydi (yeni `reviewed_sha` = 5b4bc85 veya sonrasi, `report_sha256` yeni rapora esit) eklenmeli; `DECISION_LOG.md` D-255 satirina bu delta eklenmeli. Aksi halde merge YOK.

**O-2 — ORTA — Review kaydinin kokeni mekanik olarak dogrulanamaz; kaydi BUILDER yazip commit ediyor**
Dosya:satir: `D-255_allowlist.json:16-17` (review md + review json unfrozen'da), `D-255-review.json` (reviewer/builder/verdict alanlari beyan), `DECISION_LOG.md:360` sonunda "review kaydini BUILDER operator yetkisiyle commit eder (D-220)", `ROLE_SEPARATION.md` [CAPABILITY_GAP: review_kaydi_builder_yazar / review_provenance].
Senaryo: Ayni oturum (devin) `D-255_INDEPENDENT_REVIEW.md` icerigini ve `D-255-review.json` alanlarini (`reviewer: deepseek`, `yuksek: 0`) yazabilir; kapi yalniz ic tutarlilik olcer (report_sha256 esittir, verdict tek-eslesmedir, `reviewer in defter`, `reviewer != builder`). Gercek bir deepseek oturumu olmadan da tum kapilar yesil olabilir. Beyan edilmis ve operator karariyla (D-220) kabul edilmis bir gap; bu PR'da yeni yetki yaratmiyor. Ancak brief'in "CAPABILITY GAPS" bolumu bu kalemi listelemiyor (D-2).
Duzeltme: D-255 kaydina ve brief gap listesine `[CAPABILITY_GAP: review_provenance]` satiri; merge oncesi operatorun review raporu SHA256'sini ve `reviewed_sha`'yi reviewer oturumunun son mesajiyla karsilastirmasi (charter'daki telafi). Kalici: CODEOWNERS/branch protection (operator karari).

**D-1 — DUSUK — Her `/pilot` yoklamasinda tum pilot gunlugu okunuyor**
Dosya:satir: `tools/office_pilot_durum.py:98-113` (`pilot.journal().read_bytes().splitlines(True)`), cagri `:148`, `:140-161`; konsol yoklamasi 5 sn (`office3d_console.js:752`).
Senaryo: Gunluk append-only buyudukce her konsol yoklamasinda tam dosya okunup `task` iceren satirlar `json.loads` edilir ve SHA hesaplanir. Kilit yok, yazma yok; guvenlik siniri degil (127.0.0.1 + token) ama yavas disk/OneDrive/Windows uzerinde gecikme buyuyebilir; olcum (rapor :82, 10k/50k satir 11/65 ms) yalniz Linux, medyan. Builder bunu D-1 olarak kabul edip telafisiz birakiyor.
Duzeltme: `_zamanlar` icin son N bayt/offset tabanli okuma ya da `(size,mtime)` anahtarli kart basina onbellek; olcume Windows + 200k satir eklenmesi.

**D-2 — DUSUK — Beyan edilen capability gap listesi eksik**
Dosya:satir: `D-255_BRIEF.md` "CAPABILITY GAPS" bolumu (8 kalem: durum_bellekte, yerel_yazim_nedeni_gorunmez, beklenmeyen_kota_ayrintisi, kayit_bozukken_durum_yok, yalniz_secili_kart, iki_servis, uyku_sonrasi, windows_olculmedi); `D-255_REPORT.md:71-72` "Brief'teki gap listesi gecerlidir".
Senaryo: (a) review kaydinin BUILDER tarafindan yazilmasi/provenance (O-2), (b) her yoklamada tam gunluk okuma maliyeti (D-1), (c) yeni testlerin Windows'ta gercek ACL/token dizini yoluna dokunmasi (D-3) gap listesinde yok. (b) ve (c) calisma davranisini etkileyen kalan riskler; brief bunlari beyan etmiyor. Telafiler gercek: sabit sozlukler, `textContent`, `Array.isArray`, try/except ile `/pilot` 200; 64 oturum tavani (R9 kosuldu).
Duzeltme: uc kalemi gap listesine ekle; her gap icin tek satir "telafi" ve "olculdu/UNVERIFIED" etiketi.

**D-3 — DUSUK — R7'nin gercek ACL yoluna alinmasi: test gevsetilmedi, ama Windows yan etkisi UNVERIFIED**
Dosya:satir: `tools/test_pilot_durum.py:30`, `tools/test_pilot_kurtarma.py:235-244` (`acl_sahte`), `tools/office_pilot.py:186-214` (`receipts` / `win_acl_verify_many`).
Senaryo: Eski kosul `"r10" not in name` idi; yeni kosul R7'yi de gercek ACL yoluna alir. Bu bir SIKILASTIRMADIR: `control.protect_directory` ve `control._win_acl_write` mock'lari R7'de artik uygulanmiyor, assert'ler degismedi, 13/13 bu makinede exit 0. Windows'taki 503'un nedeni test karisikligi: sahte ACL yazimi (`write_text`) gercek `win_acl_verify_many` dogrulamasindan gecemez -> `ValueError("pilot_unavailable")` -> 503. Yani urun hatasi gizlenmiyor; aksine gercek yol artik testte kosuluyor ve urun hatasi olsaydi test duserdi. KALAN RISK: `receipts()` `control.token_dir()` altina yazar; bu dizinin teste gecici dizine yonlendirilip yonlendirilmedigi bu incelemede okunamadi/olculmedi. Yonlendirilmiyorsa, operatorun Windows makinesinde `--self-test` kosmak `%LOCALAPPDATA%\agent_os\pilot-closures` altina gercek makbuz yazabilir (D-252 R01'de zaten ayni desen var, yeni degil).
UNVERIFIED (kosulmadi): Windows'ta R7'nin sonucu ve token_dir hedefi.
Duzeltme: `DurumTests.setUp` icine `control.token_dir`'in repo ici gecici dizine yonlendirildigini dogrulayan acik assert ya da testin bu dizini gecici olarak patch'lemesi; `D-255_REPORT.md:96` iddiasinin Windows CI linkiyle esleştirilmesi.

**D-4 — DUSUK — Rapor/brief sayilari ve limit tabani tutarsiz (kayit hijyeni)**
Dosya:satir: `D-255_REPORT.md:50-61` (tablo: `office_pilot_durum.py` 159/180, `test_pilot_durum.py` 297/350, `D-210_PILOT.md` 136/145, `ci_regression.txt` 33/38) karsi olculen `wc -l`: 161, 299, 150, 34; `D-255_REPORT.md:75` bunu beyan ediyor, `:97` 299/350 ve test SHA'si e22a188... iddiasi. `D-255_BRIEF.md` LIMIT SUPERSESSION tablosunda DECISION_LOG 358->370 ve D-210_PILOT 150->165 yaziyor, tabandaki gercek degerler 360/137. Bu bir sahtecilik degil (verifier gercek sayilari olcer, hepsi limit altinda), yalniz kayit tutarsizligi. `:97`'deki SHA bu incelemede hesaplanmadi: UNVERIFIED (kosulmadi).
Duzeltme: Kapanis commit'inde tabloyu HEAD'e gore yenile; limit supersession satirinda "taban" degerini base dosyadan al.

**D-5 — DUSUK — R12 JS testinin CI'da kosuldugu bu incelemede dogrulanamadi**
Dosya:satir: `scripts/office3d_d213_test.mjs:290-322` (R12 eklentisi), `D-255_allowlist.json:61-64` (`tests` yalniz `office_stream` + `journal_sha_unchanged`), `D-255_BRIEF.md` "Allowlist tests" notu ("Konsol testi regresyon modulu olmadigindan listeye giremez").
Senaryo: R12'in (bolum gorunurlugu, HTML duz metin, dugmelerin ayni kalmasi, `calisma` istege geri gonderilmemesi) CI'da hangi adimda kostugu bu incelemede olculmedi; `node --check` exit 127 (node yok) ve `ci_verify.sh` grep cikdisinda `.mjs` satiri yakalanmadi. R12 yalniz yerelde kosuyorsa regresyon korumasi yoktur.
UNVERIFIED (kosulmadi).
Duzeltme: `scripts/ci_verify.sh`/`.ps1` icinde `office3d_d213_test.mjs` kosusunun satir numarasi kanit olarak rapora yazilsin; PR basliginda bu dosyanin hangi CI adiminda kosuldugu belirtilsin.

**Ek odak — `tools/test_pilot_durum.py` setUp: test gevsetildi mi, urun hatasi mi gizleniyor?**
Hukum: test GEVSETILMEDI; urun hatasi GIZLENMIYOR. `git show 5b4bc85` tek satir: `if "r10" not in self._testMethodName` -> `if not any(r in self._testMethodName for r in ("r07","r10"))`, yani R7 icin eklenen `acl_sahte()` mock'u KALDIRILIYOR (daha siki). Assert'ler, `temiz()`, patch'ler degismedi. Kosuldu: 13/13 OK exit 0. Windows'taki 503'un nedeni sahte ACL yazimi ile gercek `win_acl_verify_many` dogrulamasinin uyusmazligi (test artefact), urun kodu degil. Kalan risk D-3'te (token dizini yonlendirmesi UNVERIFIED).

## C) Sonuc

Bulgular: O-1, O-2 ORTA; D-1..D-5 DUSUK. YUKSEK bulgu yok: kapi atlatma, yetki yukseltme, gizli deger sizmasi ve kullanici makinesinde istenmeyen kod calismasi olculen yuzeyde bulunmadi; yeni modul ag/subprocess/dosya yazimi yapmiyor, `pilot.LOCK` kullanmiyor, hata yutup `/pilot` 200 donduruyor, tum metinler kapali sozlukten. Verifier sablonun aynisi, kapi girdileri BASE/TRUST'tan okunuyor, diffte silme/rename/journal degisikligi yok, review kaydinin SHA zinciri tutarli.

Merge tavsiyesi: **BU ASAMADA MERGE YOK.** 5b4bc85 HEAD'inde `gate` job'u mekanik olarak kirmizi olmalidir (O-1: review sonrasi `tools/test_pilot_durum.py` degisti, delta inceleme eksik). Kosul: (1) 5b4bc85'i kapsayan yeni bagimsiz delta inceleme kaydi (yeni `reviewed_sha`, yeni `report_sha256`) ve `DECISION_LOG.md` guncellemesi; (2) son commit'te `ubuntu`+`windows`+`gate` uc job yesil; (3) operator review raporu SHA256'sini reviewer oturumunun son mesajiyla karsilastirir (D-220 telafisi); (4) D-3'teki token_dir yonlendirmesi Windows CI'da dogrulanir. Bu kosullar saglanirsa urun deltasi (sure/okuma/bekleme nedeni, bilgi amacli, yazma ve ag yok) dusuk risklidir ve merge edilebilir.

Incelenen tam SHA: 5b4bc8505fb306ca43cf51a129ff929d7720c31f (taban ba3d058126a9b9d15ebee7d59259e8237fce830b)

YUKSEK: 0 ORTA: 2 DUSUK: 5

## Kosulan komutlar

- `grep -n '' tools/office_pilot_durum.py` -> exit=0
- `python3 tools/test_pilot_durum.py --self-test` -> exit=0 (13/13 OK)
- `python3 tools/test_pilot_kurtarma.py --self-test` -> exit=0 (30 OK)
- `python3 tools/test_pilot_durdur.py --self-test` -> exit=0 (23 OK)
- `python3 tools/office_control.py --self-test` -> exit=0
- `python3 scripts/office_control_cors_test.py` -> exit=0
- `python3 scripts/ci_gate.py --self-test` -> exit=0 (102/102 PASS)
- `git diff --no-renames --name-status ba3d058126a9b9d15ebee7d59259e8237fce830b...5b4bc8505fb306ca43cf51a129ff929d7720c31f` -> exit=0 (17 yol, hepsi M/A)
- `git show 5b4bc8505fb306ca43cf51a129ff929d7720c31f` -> exit=0 (yalniz 2 dosya: REPORT + tools/test_pilot_durum.py:30)
- `git diff --no-index -- scripts/office_verifier_d139.ps1 scripts/office_verifier_d255.ps1` -> exit=1 (yalniz `$did` satiri farkli)
- `sha256sum superagent/03_briefs/D-255_INDEPENDENT_REVIEW.md superagent/03_briefs/D-255_REPORT.md superagent/03_briefs/D-255_BRIEF.md superagent/03_briefs/D-255_allowlist.json` -> exit=0 (review md e4c17f3d... = `report_sha256`)
- `node --check office3d/office3d_console.js` -> exit=127 (node yok; UNVERIFIED)

Ekler: `superagent/03_briefs/D-255_INDEPENDENT_REVIEW.md` (bu rapor). builder_model: devin/swe-2.1 · reviewer_model: deepseek-ai/deepseek-v4.1-flash-1214 (munito.ai)