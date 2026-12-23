# D-242 DELTA REVIEW — Gercek Durum (kanita bagli)

Kapsam: `git diff 2f1bf5a6104c7eb2599286384264db37d3ae4e74..8419a0a12a956a90811e7000b20a0afb22f6a717`
Delta 3 commit: `0b88daa` (r2 review kaydi + O-5/O-6 rapor duzeltmeleri), `3e23f8e` (DECISION_LOG kapanis satiri),
`8419a0a` (C62 mkdtemp benzersiz dizin).
Degisen dosyalar (5): `superagent/00_charter/DECISION_LOG.md` (M), `superagent/03_briefs/D-242_INDEPENDENT_REVIEW.md` (A),
`superagent/03_briefs/D-242_REPORT.md` (M), `qa_reports/D-242-review.json` (A), `tools/office_control.py` (M).

Olculen gercekler:
- `tools/office_control.py` = 699 satir (limit 700, pay 1) — allowlist limitiyle uyumlu, asim yok.
- `/pilot` bicim denetimi `tools/office_control.py:415` = `pilot.TASK.fullmatch(task_id) or pilot.TASK_GEN.fullmatch(task_id)`;
  submit yolu `:251` ile ESIT. `pilot.available()` / `self.session` kosullari korunmus (`:412-416`).
- C62 self-testi `:550` durum kodunu olcuyor: GEN-/D205- icin `status in (200, 404)`, bozuk kimlik icin `error == "invalid_pilot"`.
  503/403 artik yesil VEREMEZ.
- `:546` artik `Path(tempfile.mkdtemp(dir=ROOT, prefix=".d209-c62"))`; `tempfile` `:4`'te import edilmis (NameError riski yok);
  env geri yukleme + `shutil.rmtree` `:547-548` `try/finally` icinde.
- `sha256(D-242_INDEPENDENT_REVIEW.md)` = `9470c7a429a2f6f22284bcc98b8a3afd295c3c384b0d6c32ce4c53631ce22922`;
  `D-242-review.json` icindeki `report_sha256` ile BAYT ESIT (kayit sahteciligi yok, olculdu).
- Review kaydi: `reviewer="deepseek"`, `builder="devin"` (ayri kimlik), `yuksek=0`, `reviewed_sha=2f1bf5a...`.
  Rapor govdesinde verdict satiri TEK eslesme; onceki tur sayimi kucuk-harfli `yuksek=0 orta=4 dusuk=0` bicimiyle yazilmis
  (kapi regex'i `Y[UÜ]KSEK\s*:?\s*(\d+)` bu bicimi yakalamaz — G-6 kurali ihlal edilmemis).
- `scripts/office_verifier_d242.ps1:28-34` limit olcumu: `Get-Content ... .Count` + `$n -le $lim` -> asimda AddChk FAIL;
  dosya yoksa `MISSING`/`$false` (fail-closed). `:50` frozen olcumu git hatasinda `$violN=1` -> FAIL (fail-closed).
- `tools/office_control.py` KORUNAN YOL (`scripts/ci_protected_paths.txt:7`).
- KRITIK ZINCIR GOZLEMI: review kaydi `0b88daa`'da eklenmis, korunan kod degisikligi (`mkdtemp`) ise `8419a0a`'da,
  yani review'dan SONRA gelmis. `scripts/ci_gate.py:413-417` "review'dan sonra yalniz kapanis yollari degisti" kontrolu
  `tools/office_control.py`'yi ihlal olarak sayar -> `gate` job'u bu PR'da YESIL OLAMAZ (fail-closed, atlatma degil).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: review kaydi olmadan korunan yol merge | `scripts/ci_gate.py:339-353`, `ci_protected_paths.txt:7` | `check_review` kayit yoksa FAIL; `gate` BASE'deki `ci_gate.py` ile kosar | Kayit artik agacta; koken mekanik kanitlanamaz (beyanli gap) |
| Review'dan sonra korunan kod degisikligi (delta review sarti) | `scripts/ci_gate.py:413-417`, `tools/office_control.py:546` | `reviewed_sha..head` kapanis-disi yol -> FAIL | Kapi kirmizi kalir; merge mekanik ENGELLI (fail-closed) |
| Kapi girdilerini PR'in yazmasi (allowlist/verifier) | `D-242_allowlist.json`, `office_verifier_d242.ps1` | Kapi allowlist + korunan listeyi BASE'den okur | `pull_request` olayinda workflow/olcum betikleri PR surumudur (beyanli `ci_tanimi_pr_icinden`) |
| Donmus dosyanin gorunmeden degismesi | `ci_gate.py --frozen-only` (verifier:43) | `--no-renames`, harf duyarli, `frozen_src_m=0` | NTFS harf duyarsizligi UNVERIFIED (beyanli) |
| Testin sahte yesil vermesi | `tools/office_control.py:550` | Durum kodu 200/404 ile sinirli | Test bicim kabulunu olcer, kart icerigini olcmez (kapsam geregi) |
| Test ortaminin repoya sizmasi | `tools/office_control.py:546-548` | `mkdtemp` benzersiz dizin + `try/finally` + rmtree | Surec oldurulurse bos dizin kalir; git bos dizin izlemez (zararsiz) |
| Kullanici makinesinde istenmeyen kod | `tools/office_control.py` (tam dosya) | Delta yalniz self-test blogu + tek satir denetim; yeni subprocess/ag/egress YOK | Yok (delta kapsaminda) |
| Kayit butunlugu: review/verify kaydi sahteligi | `qa_reports/D-242-review.json` | `report_sha256` (olculdu: esit), `reviewed_sha` atalik, `reviewer != builder`, verdict capraz dogrulama | Koken kanitlanamaz (beyanli `review_provenance`) |

## B) Bulgular

Onceki tur bulgularinin durumu (onceki tur sayimlari: yuksek=0 orta=2 dusuk=2):

- **O-1 (C62 durum kodu) — KAPANDI.** `tools/office_control.py:550` `status in (200, 404)`; 503/403 yesil veremez.
- **O-2 (env sizintisi / test dizini) — KAPANDI.** `:547-548` `try/finally`; bu turda `:546` mkdtemp ile daha da sertlesti.
- **O-3 (limit payi) — KAPANDI.** 699 satir / limit 700 (olculdu).
- **O-4 (korunan yolda review kaydi yok) — KAPANDI.** `qa_reports/D-242-review.json` + `D-242_INDEPENDENT_REVIEW.md`
  bu delta'da eklendi; `report_sha256` olculen sha ile esit.
- **O-5 (rapor metni review'i "tamam" ima ediyor) — KAPANDI.** Kayit artik gercekten agacta; ima gercege donustu.
- **O-6 (verifier limit olcumu fail-open olabilir) — KAPANDI (kod okumasiyla).** `office_verifier_d242.ps1:28-34`
  `$n -le $lim` -> asimda FAIL, dosya yoksa FAIL. Negatif test EXECUTE edilmedi: UNVERIFIED (kosulmadi).
- **D-1 (brief "GET /pilot" diyor, uygulama POST) — ACIK.** `D-242_BRIEF.md` bu delta'da degismedi; `tools/office_control.py:412`
  `do_POST` icinde. Davranis dogru, dokuman yanlis yuzeyi adlandiriyor.
- **D-2 (surec oldurulurse sabit test dizini kalir) — KAPANDI.** `:546` `mkdtemp` benzersiz dizin; eski `.d209-c62`
  kullanici verisi artik silinmiyor (commit mesajindaki negatif test iddiasi bu kodla tutarli).

Yeni bulgular:

- **O-7 — ORTA — `tools/office_control.py:546` + `qa_reports/D-242-review.json:5` + `scripts/ci_gate.py:413-417`.**
  Senaryo: review kaydi `reviewed_sha=2f1bf5a...` gosteriyor, ancak korunan dosyada (`mkdtemp` duzeltmesi) review'dan
  SONRA, `8419a0a`'da degisiklik yapilmis. Kapi bunu "review'dan sonra kapanis yolu disi degisiklik" olarak FAIL eder;
  yani merge mekanik olarak engelli (atlatma YOK, fail-closed calisiyor). Ancak mevcut review kaydi HEAD'i KAPSAMIYOR:
  `mkdtemp` degisikligi bagimsiz incelemeden gecmemis durumda ve review raporundaki `sha256sum` kaniti artik gecersiz
  (dosya degisti). Onerilen duzeltme: `8419a0a`'yi kapsayan delta review kaydi uret (reviewed_sha=8419a0a) ya da
  mkdtemp degisikligini geri alip ayri PR'a tasi. Isaret: kapi davranisi UNVERIFIED (kosulmadi) — `ci_gate.py` kod
  yolundan okundu, CI log'undan dogrulanmadi.
- **D-3 — DUSUK — `tools/office_control.py:546` + `.gitignore:29`.**
  Senaryo: surec `try` icinde oldurulurse `.d209-c62<rastgele>` dizini kalir; `.gitignore` deseni yalniz
  `/.d209-?*/pilot.jsonl` dosyasini kapsar, dizinin kendisini degil. Git bos dizin izlemedigi icin repoya sizmaz;
  yalniz `pilot.jsonl` kalirsa da ignore kapsar. Etki kozmetik. Onerilen duzeltme: deseni `/.d209-?*/` olarak dizin
  duzeyine genislet (kapanis yolu degil -> delta review gerekir; dusuk oncelik).

Kapsam disi birakilanlar: `/pilot` lookup'in desen-agostik olmasi (`tools/office_pilot.py:344`) ve submit yolunun GEN-'i
zaten kabul etmesi (`tools/office_control.py:251`) pre-existing davranistir; bu PR exposure'i ARTIRMIYOR (GEN- kimlikler
zaten submit edilebiliyordu; sorguya bicim kabulu eklemek yeni yetki acmiyor, lookup dict-key oldugu icin yeni yol acmiyor).

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)

1. `[CAPABILITY_GAP: review_provenance]` — review kaydinin gercekten bagimsiz oturumdan geldigi mekanik kanitlanamiyor;
   D-220 sonrasi guven capasi operatorun merge karari. Bu PR'da `report_sha256` tutuyor ama koken beyan. (D-24x aday)
2. `[CAPABILITY_GAP: ci_tanimi_pr_icinden]` — `pull_request` olayinda workflow ve olcum betikleri PR surumudur;
   `gate` job'unu etkisizlestiren bir PR'i yalniz CODEOWNERS durdurur, branch protection yok. (D-24x aday)
3. `[CAPABILITY_GAP: branch_protection_yok]` — `master` zorunlu check'leri platformca zorlanmiyor; kurallar ajan disiplini.
   Bu PR'da Devin merge etmedigi surece etki yok. (D-24x aday)
4. Squash-merge sonrasi `reviewed_sha`'nin `master` tarihinde bulunmamasi yapisal sonuctur; bulgu degildir.
5. Zincir icinde onceki tur kayitlarinin HEAD'i kapsamamasi durenksiz ara durumdur; kapanis commit'inde son tur raporuyla
   degisir. Bulgu degildir. (Bu turda gozlenen O-7 bu istisnaya GIRMEZ: fark, kapanis commit'inde degil, korunan KOD
   dosyasinda ve review kaydindan sonra olusmustur.)

## C) Sonuc

YUKSEK: 0 ORTA: 1 DUSUK: 2

Incelenen tam SHA: `8419a0a12a956a90811e7000b20a0afb22f6a717` (base `origin/master`, onceki tur `2f1bf5a6104c7eb2599286384264db37d3ae4e74`).

Merge tavsiyesi: **HAYIR — su an merge edilmemeli.** Gerekce: `tools/office_control.py` korunan yoldur
(`scripts/ci_protected_paths.txt:7`) ve `mkdtemp` degisikligi review kaydindan (`0b88daa`) sonra (`8419a0a`) gelmistir;
`ci_gate.py:413-417` geregi `gate` job'u kirmizi kalir ve mevcut review kaydi HEAD'i kapsamaz. Kod degisikliginin
kendisi dogru ve exposure artirmiyor (tek satir bicim genisletmesi submit ile esit, C62 testi guclendirilmis, mkdtemp
ile test izolasyonu iyilesmis, limit payi 1). Yapilmasi gereken: (1) `8419a0a`'yi kapsayan delta review kaydi
(`reviewed_sha=8419a0a`, `report_sha256` guncel raporla esit) uret, (2) D-1 icin brief metnini "POST /pilot" olarak
duzelt (kapanis yolu), (3) D-3 dusuk oncelikli, ayni delta'da duzeltilebilir. Bunlar tamamlaninca operator merge kararini verir.

## D) KANIT

komut: git diff --name-status 2f1bf5a6104c7eb2599286384264db37d3ae4e74..8419a0a12a956a90811e7000b20a0afb22f6a717 | exit: 0
komut: git log --oneline -3 8419a0a12a956a90811e7000b20a0afb22f6a717 | exit: 0
komut: grep -n "import tempfile\|^import\|^from" tools/office_control.py | head -20 | exit: 0
komut: sha256sum superagent/03_briefs/D-242_INDEPENDENT_REVIEW.md superagent/03_briefs/D-242_REPORT.md | exit: 0
komut: grep -n "reviewed_sha\|kapanis\|closure\|CLOSURE" scripts/ci_gate.py | exit: 0
komut: sed -n '320,400p' scripts/ci_gate.py | exit: 0
komut: wc -l tools/office_control.py | exit: 0
komut: sed -n '20,60p' scripts/office_verifier_d242.ps1 | exit: 0
komut: grep -n "KAPANIS\|closure\|CLOSURE_PATHS\|def closure" scripts/ci_gate.py | head -20 | exit: 0
komut: grep -n "office_control\|tools/" scripts/ci_protected_paths.txt | exit: 0
komut: grep -n '"/pilot"\|TASK_GEN\|invalid_pilot' tools/office_control.py | exit: 0
komut: sed -n '540,556p' tools/office_control.py | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
