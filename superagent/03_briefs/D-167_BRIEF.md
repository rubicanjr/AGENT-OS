# D-167 BRIEF — SUREC_ONLEYICI_ARACLAR: tekrarlayan surec hatalarini kural metniyle degil ARACLA yakalamak

> Kaynak: kullanici onayli gece gorevi (2026-11-24 00:25 +03). Gorev metnini (araclar, testler, kisitlar) Claude (VERIFIER) yazdi; kod oncesi incelemenin yerine gecer. Bu dosya o metnin BRIEF_TEMPLATE basliklarina dokulmus halidir + ARCHITECT'in olcumleri ve "en dar yorum" kararlari (asagida YORUM KARARLARI). Faz A ve Faz B ayni gece yapildi (kullanici karari). Kod sonrasi bagimsiz review: Claude, YAPILMADI (sabah).

## KARAR ID
D-167 · Dort salt-okur surec araci (`review_precheck.py` + `on_kontrol.ps1`, `limit_scan.py`, `verifier_copy_check.py`) ve bunlarin CI'a baglanmasi.
Numara: kullanici onerisi D-167. Olcum (`origin/master @ 587b28a08af14374ea68ded3b05416d239267df6` + 11 uzak dal, `git grep -IE "D-167\b|d167\b|d-167\b"`): 0 esleme. D-162..D-166 da repoda gecmiyor; D-162 kullanicinin onleyici skill kontrolleri taslagina ayrildi (repo disi), D-163..D-166 icin repoda kayit YOK — kullanici D-167 dedigi icin "en kucuk bos numara" kurali (AGENTS §3 Faz A-2) yerine kullanici numarasi alindi (beyan).

## ROL
ARCHITECT + BUILDER: Devin (kullanici: Faz A ve Faz B bu gece birlikte). Brief icerigi: Claude (VERIFIER). REVIEWER: `claude`, kod sonrasi, sabah. COMMITTER: kullanici.
Devin merge ETMEZ; review / verify kaydi / DECISION_LOG YAZMAZ.

## HEDEF
23 Kasim'da olculen dort surec hatasi sinifini push/merge ONCESINDE, deterministik ve salt-okur araclarla yakalamak:

| Olay | Olcum | Arac |
|---|---|---|
| O1 review kaydinda yanlis 40-hane SHA (D-152: `5865bc8` != `5865bc0`; D-149: `5faf180` != `5faf100`); ancak push sonrasi CI `gate`'te yakalandi | DECISION_LOG, review kayitlari, CI log'lari | A1 |
| O2 DECISION_LOG satiri commit'e girmedi (D-152, `6dab687` ile duzeltildi) | git gecmisi | A1 |
| O3 limit supersession'inda ayni yolu limitleyen diger allowlist'ler taranmadi | `D-161_REPORT.md` §3 | A2 |
| O4 sablon kopyalari sablondan ayrisabilir; kalici esitlik kontrolu yok | D-161 brief H14 | A3 |

## KANIT
Taban `origin/master @ 587b28a08af14374ea68ded3b05416d239267df6` (D-161 merge'i). Olcumler bu oturumda.

| Ne | Olcum | Nasil |
|---|---|---|
| `ci_gate.py` yerelde base/head ile kosulabiliyor | `scripts/ci_gate.py:6` (`--event local`), `:474-477` (`--base --head --branch --root`), `:487-488` (yerel varsayilanlar), `:499` (`run_check="skip"`: yalniz CI run sonucu atlanir) | okundu |
| Kapi commit'i olcer, calisma agacini degil | `ci_gate.py:60-62` `git show <ref>:<yol>`; `:344-346` `base...head` | okundu |
| A1'in yakalamasi istenen kontroller kapida var | `:334` reviewed_sha 40 hane + repoda + head'in atasi; `:330` report_sha256; `:374` DECISION_LOG satiri | okundu |
| CI kapiyi base surumunden kosar | `.github/workflows/verify.yml:65-72` (`origin/master:scripts/ci_gate.py`) | okundu |
| Kapanmis karar yerelde yeniden olculurse | `:371` + `:121-126` (`trusted`: once `origin/master`) -> "kayitli DEGIL" FAIL verir | okundu |
| Verifier kopyalari (`master`) | `d139` (sablon) + `d145`, `d149`, `d151`, `d152`, `d161`: 113 satir, kimlik normalize bayt-esit | KOSULDU (A3) |
| Sablon-turevi olmayanlar | `d116`, `d117`, `d118`, `d121`, `d122`, `d124`, `d125`, `d129`, `d134`, `d135` (10 dosya): `-DryRun`/`-TestDir` yok | KOSULDU (A3) |
| `office_verifier_e2_test.ps1` limitleri | D-139: 65, D-145: 65, D-161: 100; dosya 96 satir | KOSULDU (A2) |
| `ci_verify.sh` / `ci_verify.ps1` limitleri | D-139, D-145, D-151, D-152: 75 / 85; taban 69 / 81 satir | KOSULDU (A2) |
| Gercek journal | SHA256 `6d196e4addbca732bd8f1461f77daec3675d05fece76d5720baefe4e780b4f4c` (LF) | KOSULDU |

## ARACLAR
Hepsi stdlib-only, SALT OKUR (dosya/commit/kayit DEGISTIRMEZ), ag YOK, `shell=True` YOK. Subprocess: yalniz A1'de, yalniz `git` ve `python`; A2 ve A3'te subprocess YOK.

**A1 `scripts/review_precheck.py D-NNN [--base origin/master] [--head HEAD] [--branch <dal>] [--root <repo>]`** — `git commit` sonrasi, `git push` ONCESI.
- Kontrol mantigi YAZILMAZ: `scripts/ci_gate.py --root <repo> --event local --base .. --head .. --branch ..` alt surec olarak kosulur; hukum onun exit kodu + son satiridir (`CI_GATE PASS|FAIL`).
- A1'in ekledigi (kapi kontrolu DEGIL): girdi dogrulamasi (kimlik `D-NNN`, dal `d-NNN-<ad>`, `--root` repo koku, ref'ler cozuluyor, `base..head` bos degil, review kaydi varsa JSON nesnesi); `[OK]/[FAIL] kapi kodu origin/master (yoksa base) surumuyle ayni`; FAIL'de `[TESHIS]` satirlari (reviewed_sha uzunluk/hex/repoda/ata, PR commit'leri arasinda yakin SHA, olculen report_sha256). TESHIS hukme katilmaz.
- Cikti: `[OK]/[FAIL]` satirlari, son satir `PRECHECK PASS|FAIL`; exit 0/1; girdi/ortam hatasi exit 2 (son satir yine `PRECHECK FAIL`).
- `scripts/on_kontrol.ps1`: PS 5.1; ilk satir betigin konumundan repo kokune `Set-Location`; `python scripts\review_precheck.py @args`; exit kodunu aynen dondurur; python kosulamazsa exit 2.

**A2 `scripts/limit_scan.py <yol> [--yeni-limit N] [--root <repo>]`** — `superagent/03_briefs/*_allowlist.json` icinde yolu `limits`'te tasiyan HER allowlist, limiti, dosyanin guncel satir sayisi. Asim -> FAIL. Yol normalize edilir (`./`, `//`, ters bolu); anahtarla yalniz harf/yazim farkiyla eslesen yol FAIL (R1). `--yeni-limit N`: limiti N'den kucuk her allowlist de FAIL (supersession beyani). Son satir `LIMIT_SCAN PASS|FAIL`.

**A3 `scripts/verifier_copy_check.py [--root <repo>]`** — sablon-turevi (`[switch]$DryRun` VE `$TestDir` tasiyan; harf duyarsiz, bosluk toleransli — R1) her `office_verifier_dNNN.ps1`, sablon `office_verifier_d139.ps1`'in `D-139` -> `D-NNN` ciktisiyla bayt bayt (uretim yonu; yer tutucusu kalmis kopya da FAIL — R1). Ayrisan kopya FAIL; turev olmayanlar ADIYLA `[KAPSAM DISI]`. Sablon yok/okunamiyor/turev tanimina uymuyor -> FAIL. Son satir `COPY_CHECK PASS|FAIL`.

**CI baglantisi:** `ci_verify.sh` +4 satir (uc self-test + A3 repo olcumu), `ci_verify.ps1` +3 satir (uc self-test, A3 repo olcumu, `on_kontrol.ps1` argumansiz -> exit 2). Regresyon listesi (`ci_regression.txt`) DEGISMEZ. A2'nin repo olcumu CI'a BAGLANMAZ (bugun bilerek FAIL: D-161 Secenek A).

## YORUM KARARLARI (kullanici uyuyor; en dar yorum)
1. **A1 = ince sarmalayici (import degil).** `ci_gate.py` yerelde kosulabiliyor (KANIT satir 1) -> gorev metninin birinci kolu. Kapi fonksiyonlari import EDILMEZ; yalniz self-test, test iskelesi icin `ci_gate._Repo` ve `_rmtree`'yi import eder.
2. **Kimlik argumani zorunlu.** Gorev metni "argumansiz ... exit 2" ve "`on_kontrol.ps1` ... `python scripts/review_precheck.py`" diyor. Birlikte okuma: sarmalayici kendi argumanlarini aynen gecirir (`on_kontrol.ps1 D-161`). Gerekce: yanlis dalda (or. `master`) kapi bos fark gorup PASS verirdi; kimlik + dal eslesmesi bunu exit 2 yapar.
3. **"Bozuk JSON exit 2".** Kapi bozuk review JSON'una `[FAIL]` (exit 1) verir; gorev metni exit 2 istedigi icin A1 kaydi kapidan ONCE okur ve JSON nesnesi degilse exit 2 doner. Bu bir girdi kontroludur, kapi hukmunu degistirmez (iki yonde de PASS yok).
4. **Kapi kodu = calisma agacindaki `scripts/ci_gate.py`,** CI ile ayni sirayla (once `origin/master`, yoksa base; `verify.yml:65-72` — R1) okunan blob ile (CRLF normalize) esitligi olculur; farkliysa `[FAIL]`. Alternatif (base surumunu gecici dosyaya yazip kosmak) repo disina yazma gerektirir -> secilmedi. Sonuc: `ci_gate.py`'yi degistiren bir PR'da A1 FAIL verir (fail-closed, beyanli sinir).
5. **`--yeni-limit` anlami:** "asim varsa FAIL"in planlanan limite uygulanmasi. Limit artiran karar ciktida hangi allowlist'lerin eskidigini gorur.
6. **A3 satir sonu normalize ETMEZ** ("tek bayt farki FAIL").
7. **Limit artisi YOK:** `ci_verify.sh` 73/75, `ci_verify.ps1` 84/85 mevcut limitler icinde (ps1'de uc `Sub` cagrisi tek satirda: bicim-only sikistirma).

## R1 (otomatik Devin Review, ilk commit `9e69706`; 4 bulgu, hepsi olculup duzeltildi)
| Bulgu | Yanlis sonuc veren girdi | Duzeltme | Test |
|---|---|---|---|
| 0001 `limit_scan` | `./scripts/office_verifier_e2_test.ps1`: dosya sayiliyor, anahtar eslesmiyor -> asimda PASS | yol `posixpath.normpath`; harf/yazim farkli anahtar FAIL | L13, L14 |
| 0002 `verifier_copy_check` | kopyada `[string] $TestDir` -> kapsam disi -> karsilastirilmadan PASS | turev tanimi regex (harf duyarsiz, bosluk toleransli) | C11 |
| 0003 `verifier_copy_check` | kopyada `$did = 'D-NNN'` -> indirgeme sonrasi esit -> PASS | karsilastirma uretim yonunde (`D-139` -> `D-<num>`) | C12 |
| 0004 `review_precheck` | `--base <baska dal>`: kapi kodu o daldan dogrulaniyor; CI once `origin/master`'i kullanir | once `origin/master`, yoksa base | P19, P20 |

## DONDURULMUS
`scripts/ci_gate.py`, `tools/**`, `office3d/**`, `.github/**`, `superagent/05_skills/**`, `superagent/00_charter/**` (DECISION_LOG sonuna kullanicinin tek D-167 satiri haric), mevcut verifier'lar (`scripts/office_verifier_d*.ps1`, `office_verifier_e2_test.ps1`), `scripts/ci_regression.txt`, `scripts/ci_protected_paths.txt`, mevcut `*_allowlist.json`'lar, `AGENTS.md`, `office_events.jsonl`. Tam liste: `D-167_allowlist.json`.

## TRAP LISTESI
T1 donmus = 0 satir (`ci_gate --frozen-only`). T2 QA 5/3/0. T3 PS'te placeholder yok; `on_kontrol.ps1` yolu betik konumundan turetir. T4 olculmeyen sayi yok. T5 limit payi (asagida). T6 BUILDER verify/commit-gate/denetim YAPMAZ; araclar da kayit YAZMAZ. T7 journal'a dokunulmaz; self-test'ler gecici dizinde. T9 mevcut testler gevsetilmez (regresyon listesi ayni). T10 kanit iceriden. T11 Python kodu PS'e yapistirilmaz. T13 yeni bagimlilik yok. T15 keyfi shell/exec yok: `shell=True` YOK, argumanlar liste; `-` ile baslayan ref reddedilir. T16 token/gizli deger yok. T8, T12, T14: ilgisiz.

## LIMIT + HEDEF
Limitler gorev metninden, [ESTIMATED] (kullanici/Claude tahmini; teslimde olculur).
- `scripts/review_precheck.py`: limit <=250.
- `scripts/limit_scan.py`: limit <=150.
- `scripts/verifier_copy_check.py`: limit <=150.
- `scripts/on_kontrol.ps1`: limit <=30.
- `scripts/office_verifier_d167.ps1`: limit <=115 (sablon limiti).
- `scripts/ci_verify.sh`: limit <=75 (DEGISMEDI). `scripts/ci_verify.ps1`: limit <=85 (DEGISMEDI).

## ARTEFAKT LISTESI (tek tek sayili)
1. `scripts/review_precheck.py` — YENI, A1.
2. `scripts/on_kontrol.ps1` — YENI, A1 sarmalayicisi.
3. `scripts/limit_scan.py` — YENI, A2.
4. `scripts/verifier_copy_check.py` — YENI, A3.
5. `scripts/office_verifier_d167.ps1` — YENI, sablonun `D-139` -> `D-167` bayt-esit kopyasi.
6. `scripts/ci_verify.sh` — yalniz 4 satir ekleme.
7. `scripts/ci_verify.ps1` — yalniz 3 satir ekleme.
8. `superagent/03_briefs/D-167_BRIEF.md` — bu dosya.
9. `superagent/03_briefs/D-167_allowlist.json`.
10. `superagent/03_briefs/D-167_REPORT.md` — kapanis.
11. `superagent/04_docs_memory_context/qa_reports/D-167.json` — QA self-report.
12. Kullanici yazar: `D-167_INDEPENDENT_REVIEW.md`, `D-167-review.json`, `DECISION_LOG.md` D-167 satiri.

## SELF-TEST LISTESI
Her arac `--self-test`; gercek repo dosyasina YAZMAZ; repo ICINDE gecici dizin (`tempfile.mkdtemp(dir=ROOT)`), sonunda silinir.
- **A1 (P01-P20):** dogru kayit PASS · salt-okur (agac, ref, stash ayni) · head = base exit 2 · kimlik/dal uyusmazligi exit 2 · kapi kodu okunamiyor exit 2 · kapi ciktisi/exit celiskisi exit 2 · sentinel'siz exit 0 exit 2 · SHA 1 karakter farkli (O1) FAIL + TESHIS dogru SHA · ata olmayan SHA FAIL · 39 hane FAIL · rapor 1 bayt farkli FAIL · DECISION_LOG satiri yok (O2) FAIL · bozuk JSON exit 2 · kapi kodu base'den farkli FAIL · argumansiz/gecersiz kimlik/taninmayan secenek exit 2 · `--root` repo koku degil exit 2 · cozulemeyen/`-` ile baslayan ref exit 2 · gecici dizin silindi · R1: `origin/master` varsa kapi kodu ondan dogrulanir (base farkli olsa da OK; `origin/master` farkliysa FAIL).
- **A2 (L01-L14):** tek allowlist asim yok PASS · ikinci allowlist 65 vs 96 FAIL (O3) · yol hicbir allowlist'te yok bilgi + PASS · `--yeni-limit` supersession FAIL · bozuk JSON FAIL · limit tam sayi degil FAIL · dosya yok exit 2 · dosya yok + `--yeni-limit` PASS · argumansiz/repo disi yol exit 2 · CRLF/CR/newline'siz satir sayimi · sinir (limit = satir) PASS · gecici dizin silindi · R1: ayni dosyanin farkli yazimi (`./`, `//`, ters bolu) asimi gizleyemez · yalniz harf farkiyla eslesen anahtar FAIL.
- **A3 (C01-C12):** bes kopya esit PASS · tek bayt farki FAIL (dosya adiyla) · eski desen kapsam disi · sablon yok FAIL · sablon yolu dizin FAIL · sablon turev tanimina uymuyor FAIL · kopyada `D-139` kalmis FAIL · scripts dizini yok FAIL · CRLF farki FAIL · gecici dizin silindi · R1: parametre yazimi degisen kopya (`[string] $TestDir`, `$testdir`, `[Switch] $dryrun`) kapsam disi DEGIL, FAIL · kimlik yerine `D-NNN` kalmis kopya FAIL.
- **Genel:** arac kendi hatasinda PASS VERMEZ (P05-P07, P16, L05, L09, C04-C06, C08).
- **CI:** `ubuntu` + `windows` job'lari uc self-test'i ve A3 repo olcumunu kosar; `windows` ayrica `on_kontrol.ps1`'i argumansiz kosup exit 2 bekler.

## CAPABILITY GAPS
- [CAPABILITY_GAP: ps1_yerel_kosum_yok] `on_kontrol.ps1` Linux'ta kosmaz; yalniz CI `windows` job'unda parse + argumansiz exit 2 olculur. Gercek masaustunde ve gercek bir review kaydiyla Windows'ta KOSULMADI.
- [CAPABILITY_GAP: ag_yok_bayat_base] A1 `git fetch` yapmaz; yerel `origin/master` bayatsa hukum bayat tabana goredir.
- [CAPABILITY_GAP: ci_run_sonucu_yerelde_yok] Verify kaydinin run sonucu (`gh api`) yerelde olculmez (`ci_gate` `run_check="skip"`).
- [CAPABILITY_GAP: a3_turev_tanimi_atlatilabilir] `$TestDir`'i TAMAMEN silinen (ya da `$DryRun` switch'i kaldirilan) bir kopya "kapsam disi" listelenir (adiyla gorunur, FAIL olmaz). Yazim farki (bosluk/harf) R1'de kapatildi. Tanim gorev metninden; sikilastirma ayri karar.
- [CAPABILITY_GAP: araclar_zorlanmiyor] A1 ve A2'yi kosmak insan/ajan disiplinidir; CI yalniz self-test'lerini ve A3'u kosar.

## REDDEDILENLER
Kapsam disi, YAPILMADI (sonraki karar): `incident_log`'a olay kaydi ve kural terfisi (SKL-OPS-001; insan onayi) · D-162 onleyici skill kontrolleri · `ci_gate.py` degisikligi · T7 (yerel frozen olcumu journal silinmesini gormuyor) · D-139/D-145 allowlist'lerindeki 65 limiti (D-161 Secenek A: degistirilmez).

## CIKTI
PR (base `master @ 587b28a`), `needs-independent-review`. REPORT: yollar + satir + SHA256; uc self-test ciktisi + exit; A1'in D-161 (`21a6524`) uzerinde kosumu; A2'nin `office_verifier_e2_test.ps1` ciktisi; A3'un `master` ciktisi; CI sonucu; gap'ler; "yapilmadi" beyanlari. Head SHA `git rev-parse HEAD`'den birebir. Merge, review kaydi, verify kaydi, DECISION_LOG: BUILDER YAPMAZ.
