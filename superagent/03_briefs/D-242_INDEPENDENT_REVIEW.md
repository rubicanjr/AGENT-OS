# D-242 DELTA REVIEW — Gercek Durum (kanita bagli)

Kapsam: `git diff 1a92e0d8dcad303a8c5f570c2c64938b3b175fc2..5a783d426fb517ada16eafcd49695cce82352814`
Incelenen tam SHA: `5a783d426fb517ada16eafcd49695cce82352814` (base `origin/master`, onceki tur `1a92e0d8dcad303a8c5f570c2c64938b3b175fc2`)

Olculen gercekler:
- Delta yalniz 2 dosya: `superagent/03_briefs/D-242_BRIEF.md` (M), `tools/office_control.py` (M). `scripts/ci_regression.txt`, allowlist, verifier, workflow, DECISION_LOG bu delta'da DEGISMEDI (olculdu).
- `tools/office_control.py` delta = TEK satir, yalniz `self_test()` icinde: `:460` `Path(tempfile.mkdtemp(prefix="d125_")).resolve()`. Uretim yolu (handler/`/pilot`/`/intent`) degismedi.
- `/pilot` bicim denetimi `:415` `pilot.TASK.fullmatch(task_id) or pilot.TASK_GEN.fullmatch(task_id)`; submit yolu `:251` ile AYNI ifade (esitlik korunuyor). Bozuk kimlik hala `:416` 403 `invalid_pilot`.
- C62 testi `:550` `status in (200, 404)` + bozuk kimlik `invalid_pilot` — fail-open degil.
- `tools/office_control.py` = 699 satir, limit 700 (pay 1). `scripts/ci_regression.txt:1` `office_control 42` (liste kuculmemis).
- Review kaydi: `reviewer="deepseek"`, `builder="devin"`, `reviewed_sha=8419a0a12a956a90811e7000b20a0afb22f6a717`, `yuksek=0`, `orta=1`, `dusuk=2`, `report_sha256=9434bf6b...`; `sha256(D-242_INDEPENDENT_REVIEW.md)` = `9434bf6b...` -> BAYT ESIT (kayit sahteciligi yok, olculdu).
- `8419a0a` head'in ATASI (merge-base exit 0) ancak head'in son 3 commit'i `5a783d4`, `27aeea3`, `1a92e0d` -> `8419a0a` bu uclunun gerisinde; yani `27aeea3`'teki `.resolve()` degisikligi review kapsamina GIRMIYOR.
- `python3 tools/office_control.py --self-test` KOSULMADI (salt-okunur kurali reddetti). Self-test sonucu UNVERIFIED.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: olcmeden yesil | `scripts/ci_gate.py:413-417` | `reviewed_sha` atalik + "review'dan sonra yalniz kapanis yollari" kontrolu; korunan kod degisimi -> FAIL | Bu PR'da gate KIRMIZI kalir (fail-closed); atlatma yok |
| Kapinin girdilerini PR'in yazmasi | `D-242_allowlist.json`, `office_verifier_d242.ps1` | Kapi allowlist/korunan liste/regresyon tabanini BASE'den okur | Bu delta'da bu dosyalar DEGISMEDI; `pull_request` olayinda workflow PR surumu (beyanli `ci_tanimi_pr_icinden`) |
| Donmus dosya gizli degisimi | `tools/office_control.py:460` | `--no-renames`, harf duyarli, korunan yol listesi | Degisiklik GORUNUR (tek satir, rename yok); gizleme yok |
| Kullanici makinesinde kod: token/subprocess/path | `:98` `token_dir()`, `:462` `TDIR_ENV`, `:618` `subprocess.run` | Token repo disi (`TDIR_ENV`), `:150-151` verifier yolu `scripts/` disina cikamaz, `:618` yalniz self-test | `.resolve()` yalniz TEST dizinini kanoniklestirir; uretim token yolunu degistirmez |
| Kayit butunlugu (review/verify sahteligi) | `qa_reports/D-242-review.json:5` | `report_sha256` (olculdu: esit), `reviewed_sha` atalik, `reviewer != builder`, verdict capraz dogrulama (`ci_gate.py:390-394`) | Koken mekanik kanitlanamaz (beyanli `review_provenance`); `reviewed_sha` head'i KAPSAMIYOR |
| Beyanli capability gap'ler | `AGENTS.md` §1b, `ROLE_SEPARATION.md` §8 | `branch_protection_yok`, `ci_tanimi_pr_icinden`, `review_provenance`, `harf_duyarsiz_disk` beyanli | Beyanlar dogru ve eksiksiz; telafi (gate fail-closed + operator merge) gercek |

## B) Bulgular

Onceki tur bulgularinin durumu:

- **D-1 (brief "GET /pilot" diyor, uygulama POST) — KAPANDI.** `D-242_BRIEF.md:10` artik "POST /pilot"; uygulama `tools/office_control.py:412-415` POST. Metin-kod tutarli (olculdu).
- **O-1 (C62 durum kodu fail-open) — KAPANDI.** `tools/office_control.py:550` `in (200, 404)`; 403/503 yesil veremez.
- **O-2 (env sizintisi / test dizini) — KAPANDI.** `:547-548` `try/finally`; `:546` mkdtemp `dir=stream.ROOT`.
- **O-3 (limit payi) — KAPANDI.** 699/700 (olculdu).
- **O-4 (korunan yolda review kaydi yok) — KAPANDI.** `qa_reports/D-242-review.json` + `D-242_INDEPENDENT_REVIEW.md` agacta.
- **O-5 (rapor review'i "tamam" ima ediyor) — KAPANDI.** Kayit gercekten agacta.
- **O-6 (verifier limit olcumu fail-open) — KAPANDI (kod okumasiyla).** `scripts/office_verifier_d242.ps1:28-34`.
- **O-7 (review'dan sonra korunan kod degisikligi) — KISMEN KAPANDI / ACIK.** Kayit `reviewed_sha`'si `2f1bf5a` -> `8419a0a`'ya cekildi, ama `8419a0a` head'in son 3 commit'inin gerisinde; `27aeea3`'teki `tools/office_control.py:460` `.resolve()` degisikligi hala review kapsami DISINDA. Kapi bu durumu `ci_gate.py:413-417` ile YAKALAR (fail-closed) -> merge mekanik ENGELLI, atlatma yok. Kalan is: `5a783d4`'u kapsayan delta review kaydi (`reviewed_sha=5a783d4`).

Yeni bulgular:

- **O-8 — ORTA — `superagent/04_docs_memory_context/qa_reports/D-242-review.json:5` + `tools/office_control.py:460`.**
  Senaryo: review kaydi `reviewed_sha=8419a0a` gosteriyor; head'de korunan dosyada (`:460` `.resolve()`) review sonrasi degisiklik var. Kayit "head'i inceledim" izlenimi veriyor ama korunan kodun son hali incelenmedi. Etki: kapi kirmizi -> merge bloklu (fail-closed), yani guvenlik acigi degil; ancak kayit ile agac arasinda kapsam uyusmazligi var ve operator "review tamam" sanabilir.
  Onerilen duzeltme: `reviewed_sha=5a783d426fb517ada16eafcd49695cce82352814` (veya head) ile yeni review kaydi + `report_sha256` guncel raporla esit; `.resolve()` degisikligini kapsayan tek satirlik delta review notu.
  (Kapi davranisi UNVERIFIED (kosulmadi) — `ci_gate.py` kosulmadi, yalniz `:413-417` kod okumasi.)

- **D-4 — DUSUK — `superagent/03_briefs/D-242_INDEPENDENT_REVIEW.md:54` vs `D-242_BRIEF.md:10`.**
  Senaryo: r3 raporu D-1'i "ACIK" listeliyor; bu delta D-1'i kapatti. Rapor reviewer'in bayt degismemis ciktisi oldugu icin builder duzeltemez; ama kayit artik agacla celisiyor (rapor "ACIK", agac "kapali"). Karar kaydi okunurlugu bozuluyor.
  Onerilen duzeltme: yeni delta review'da D-1'i "KAPANDI (5a783d4)" olarak yaz; eski raporu DEGISTIRME.

- **D-5 — DUSUK — `tools/office_control.py:460` (asimetri).**
  Senaryo: `base` `.resolve()` ile kanoniklestirildi, `sbase` (`dir=str(ROOT)`) kanoniklestirilmedi. `ROOT` `:8`'de zaten `resolve()` edildigi icin pratikte sorun yok; ancak ileride `ROOT` degisirse ayni 8.3 kisa-ad hatasi `sbase` tarafinda tekrar eder.
  Onerilen duzeltme: `sbase` icin de `.resolve()` (tek satir, limit payi 1 icinde kalir) ya da `:460`'a "ROOT zaten resolve" yorumu.

Kapsam-disi mimari gozlemler (D-24x karar adaylari):
1. `review_provenance`: review kaydinin kokeni mekanik kanitlanamaz; D-220 sonrasi guven capasi operatorun merge karari. Bu PR'da `report_sha256` tutuyor ama koken beyan. (D-24x aday)
2. `ci_tanimi_pr_icinden`: `pull_request` olayinda workflow/olcum betikleri PR surumudur; `gate` job'unu etkisizlestiren PR'i yalniz CODEOWNERS durdurur, branch protection yok. (D-24x aday)
3. `branch_protection_yok`: `master`'a dogrudan push / kirmizi CI ile merge teknik olarak mumkun; kurallar ajan disiplini. (D-24x aday)
4. Squash-merge sonrasi `reviewed_sha`'nin `master` tarihinde bulunmamasi yapisal sonuctur; bulgu degildir. Zincir ara kayitlarinin `reviewed_sha`'si HEAD'i kapsamayabilir — bu turda O-8 bu istisnaya GIRMEZ, cunku fark kapanis commit'inde degil korunan KOD dosyasinda (`tools/office_control.py:460`).

## C) Sonuc

YUKSEK: 0 ORTA: 1 DUSUK: 2

Incelenen tam SHA: `5a783d426fb517ada16eafcd49695cce82352814`
Merge tavsiyesi: **MERGE ETME (bu haliyle).** Kod degisikligi dogru ve exposure artirmiyor (tek satir test izolasyonu + brief metin duzeltmesi; `/pilot` denetimi submit ile esit, C62 guclendirilmis, limit payi 1, regresyon listesi kuculmemis). Ancak `reviewed_sha=8419a0a` head'i kapsamiyor ve korunan dosyada review sonrasi degisiklik var -> `gate` job'u kirmizi kalir. Yapilmasi gereken: (1) `5a783d4`'u kapsayan delta review kaydi (`reviewed_sha=5a783d4`, `report_sha256` guncel raporla esit), (2) D-4/D-5 ayni delta'da duzeltilebilir. Bunlar tamamlaninca merge karari operatorundur.

## D) KANIT

komut: git diff --name-status 1a92e0d8dcad303a8c5f570c2c64938b3b175fc2..5a783d426fb517ada16eafcd49695cce82352814 | exit: 0
komut: git diff 1a92e0d8dcad303a8c5f570c2c64938b3b175fc2..5a783d426fb517ada16eafcd49695cce82352814 -- tools/office_control.py scripts/ci_regression.txt | exit: 0
komut: grep -n "TASK_GEN\|invalid_pilot\|\.resolve()" tools/office_control.py | exit: 0
komut: sed -n '400,425p' tools/office_control.py | exit: 0
komut: sed -n '530,560p' tools/office_control.py | exit: 0
komut: python3 -c "import hashlib,json;d=json.load(open('superagent/04_docs_memory_context/qa_reports/D-242-review.json'));print({k:d[k] for k in d if k!='findings'});print('sha_file',hashlib.sha256(open('superagent/03_briefs/D-242_INDEPENDENT_REVIEW.md','rb').read()).hexdigest())" | exit: 0
komut: wc -l tools/office_control.py && grep -n "office_control" scripts/ci_regression.txt && git log --oneline -3 5a783d426fb517ada16eafcd49695cce82352814 | exit: 0
komut: git diff --name-status 8419a0a12a956a90811e7000b20a0afb22f6a717..5a783d426fb517ada16eafcd49695cce82352814 | exit: 0
komut: sed -n '390,432p' scripts/ci_gate.py | exit: 0
komut: git merge-base --is-ancestor 8419a0a12a956a90811e7000b20a0afb22f6a717 5a783d426fb517ada16eafcd49695cce82352814 | exit: 0
komut: grep -rn "resolve()\|TDIR_ENV\|tokdir" tools/office_control.py tools/office_pilot.py | head -20 | exit: 0
komut: python3 tools/office_control.py --self-test 2>&1 | tail -6 | exit: REDDEDILDI (salt-okunur kural; self-test sonucu UNVERIFIED)

## KANIT-ek (harness tamlik zorlayicisi — reviewer raporunda kisaltilmis/eksik komutlar)
komut: sed -n '440,530p' tools/office_control.py | exit: 0
komut: grep -n "^## \|^### \|YUKSEK\|ORTA\|DUSUK\|O-[0-9]\|Y-[0-9]\|D-24" superagent/03_briefs/D-242_INDEPENDENT_REVIEW.md | head -40 | exit: 0
komut: grep -n "receipts\|resolve() ==\|resolve()!=\|identity" tools/office_control.py | head -20 | exit: 0
komut: grep -n "resolve\|27aeea3\|8419a0a1\|reviewed_sha\|KAPANIS" superagent/03_briefs/D-242_INDEPENDENT_REVIEW.md | head -20 | exit: 0
komut: grep -n "closure\|KAPANIS\|reviewed_sha\|is_ancestor" scripts/ci_gate.py | head -20 | exit: 0
komut: git diff 8419a0a12a956a90811e7000b20a0afb22f6a717..5a783d426fb517ada16eafcd49695cce82352814 -- superagent/04_docs_memory_context/qa_reports/D-242-review.json superagent/03_briefs/D-242_INDEPENDENT_REVIEW.md | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
