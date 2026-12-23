# D-242 DELTA REVIEW — Gercek Durum (kanita bagli)

Kapsam: `git diff 0851b24f5e06cbe8b0a06ae88aa426bc4fdf04fb..2f1bf5a6104c7eb2599286384264db37d3ae4e74`
Delta tek commit: `2f1bf5a D-242 r1 duzeltme: C62 durum-kodu kontrolu, try/finally env, pay 1`.
Degisen dosyalar (7): `scripts/ci_regression.txt`, `scripts/office_verifier_d242.ps1`, `superagent/03_briefs/D-242_BRIEF.md`,
`superagent/03_briefs/D-242_REPORT.md`, `superagent/03_briefs/D-242_allowlist.json`,
`superagent/04_docs_memory_context/qa_reports/D-242.json`, `tools/office_control.py`.

Olculen gercekler:
- `tools/office_control.py` = 699 satir (limit 700, pay 1) — brief/allowlist limitiyle uyumlu.
- `sha256(tools/office_control.py)` = `7cc9a952719e8ff098a59a3fb041e2ce39f949287d8449058f275684d7518324`;
  raporun iddia ettigi `7cc9a952719e8ff0` oneki ile TUTARLI (rapor iddiasina guvenilmedi, olculdu).
- `/pilot` bicim denetimi (satir 415) artik `pilot.TASK.fullmatch(task_id) or pilot.TASK_GEN.fullmatch(task_id)`;
  submit yolu (satir 251) ile esitlik saglanmis. `pilot.available()` ve `self.session` kosullari KORUNMUS.
- C62 self-testi (satir 549-550) artik durum kodunu olcuyor: GEN-/D205- icin `status in (200, 404)`,
  bozuk kimlik icin `error == "invalid_pilot"`. Onceki surumdeki "yalniz error alanina bak" zayifligi giderilmis.
- Env geri yukleme + dizin temizligi `try/finally` icinde (satir 548-549); `.gitignore:29` `/.d209-?*/pilot.jsonl`
  deseni `.d209-c62` dizinini kapsiyor (negation satirlari 35-38 yalniz kucuk-harf disi karakterli dizinleri geri acar).
- `scripts/office_verifier_d242.ps1:10` `github-actions` disindaki izinli aktorleri kabul ediyor, `github-actions`'i REDDEDIYOR
  (kaydin tek kaynagi `ci_gate.py --emit-record`). `-DryRun` (satir 96-98) kayit yazmadan 0/1 donuyor.
- `scripts/office_verifier_d242.ps1:50` frozen olcumu `ci_gate.py --frozen-only` exit'ine bagli; git hatasinda `violN=1` -> FAIL (fail-closed).
- `tools/office_control.py` KORUNAN YOL (`scripts/ci_protected_paths.txt:7`). Buna ragmen agacta
  `qa_reports/D-242-review.json` ve `qa_reports/D-242-verify.jsonl` YOK (qa_reports'ta yalniz `D-242.json` var).
  `ci_gate.py:353` review kaydi yoksa FAIL verir -> `gate` job'u bu PR'da YESIL OLAMAZ. Kapi fail-closed calisiyor.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: review kaydi olmadan korunan yol merge | `scripts/ci_gate.py:339-353`, `scripts/ci_protected_paths.txt:7` | `check_review` kayit yoksa FAIL; `gate` job'u BASE'deki `ci_gate.py` ile kosar | Kayit sonradan eklenirse gate yesile donebilir; kaydin kokeni mekanik kanitlanamaz (beyanli gap) |
| Kapi girdilerini PR'in yazmasi (allowlist/verifier) | `superagent/03_briefs/D-242_allowlist.json`, `scripts/office_verifier_d242.ps1` | Kapi allowlist'i ve korunan listeyi BASE'den okur; verifier sablon kopyasi | `pull_request` olayinda workflow/olcum betikleri PR surumudur (beyanli `ci_tanimi_pr_icinden`) |
| Donmus dosyanin gorunmeden degismesi | `scripts/ci_gate.py --frozen-only` (verifier:43) | `--no-renames`, harf duyarli, `frozen_src_m=0` | NTFS harf duyarsizligi UNVERIFIED (beyanli) |
| Testin sahte yesil vermesi (503'i kabul) | `tools/office_control.py:550` | Durum kodu 200/404 ile sinirli; 403/503 FAIL uretir | Test yalniz bicim kabulunu olcer, kart icerigini olcmez (kapsam geregi) |
| Test ortaminin repoya sizmasi | `tools/office_control.py:548`, `.gitignore:29` | `try/finally` + rmtree + gitignore deseni | Surec oldurulurse dizin diskte kalir (ignore'lu, zararsiz) |
| Kullanici makinesinde istenmeyen kod | `tools/office_control.py` (tam dosya) | Delta yalniz self-test blogu + tek satir denetim; subprocess/ag/egress eklenmemis | Yok (delta kapsaminda) |
| Kayit butunlugu: review/verify kaydi sahteligi | `qa_reports/` | `ci_gate.py:341-351` silme-tespiti, `report_sha256`, `reviewed_sha` atalik, `reviewer != builder` | Kayit agacta yok; koken kanitlanamaz (beyanli `review_provenance`) |

## B) Bulgular

Onceki tur bulgularinin durumu (onceki tur sayimlari: yuksek=0 orta=4 dusuk=0):

- **O-1 (C62 durum kodu) — KAPANDI.** `tools/office_control.py:550` artik `rr[...][0] in (200, 404)` olcuyor;
  503 `pilot_unavailable` ve 403 `invalid_pilot` artik yesil VEREMEZ. Onceki "yalniz `error` alanina bak" zayifligi giderildi.
- **O-2 (env sizintisi / test dizini) — KAPANDI.** `tools/office_control.py:548-549` `try/finally`; `.gitignore:29`
  `/.d209-?*/pilot.jsonl` deseni `.d209-c62` dizinini kapsiyor, negation satirlari (35-38) bu dizini geri acmiyor.
- **O-3 (limit payi) — KAPANDI.** 699 satir / limit 700, pay 1; rapor metni de "Pay: 1" olarak duzeltilmis.
- **O-4 (korunan yolda review kaydi olmadan kod commit'i) — KISMEN.** Rapor metnine ilke olarak yazilmis
  (`D-242_REPORT.md` r1 paragrafi) fakat mekanik karsiligi yok: `qa_reports/D-242-review.json` hala agacta YOK.
  Kapi bunu yakaliyor (gate kirmizi) — yani atlatma degil, gecikmis artefakt.

Yeni bulgular:

- **O-5 — ORTA — `superagent/03_briefs/D-242_REPORT.md` (r1 paragrafi) + `qa_reports/` (eksik artefakt).**
  Senaryo: rapor "zincir (deepseek, korunan yol tam inceleme) degisikligi butunuyle inceliyor" diyerek review'in
  yapildigini ima ediyor; ancak `qa_reports/` icinde yalniz `D-242.json` var, `D-242-review.json` ve
  `D-242-verify.jsonl` yok. Okuyucu/operator rapor metnine dayanarak "review tamam" sanabilir.
  Etki sinirli: `ci_gate.py:353` review kaydi yoksa FAIL verdigi icin merge mekanik olarak ENGELLI (fail-closed).
  Onerilen duzeltme: rapor metninde review'in "BEKLIYOR" oldugunu acikca yaz; `D-242-review.json` +
  `D-242_INDEPENDENT_REVIEW.md` eklenmeden PR'i merge adayina koymama. (Davranis cikarimi: UNVERIFIED (kosulmadi) —
  gate'in bu PR'da kirmizi kaldigi CI log'undan dogrulanmadi, yalniz `ci_gate.py` kod yolundan okundu.)
- **O-6 — ORTA — `scripts/office_verifier_d242.ps1:28-34` (limit olcumu).**
  Senaryo: `$al.limits` uzerinde donuluyor ancak limit karsilastirmasinin satir sayisini gercekten olctugu ve
  asimda FAIL urettigi bu turda okunmadi. Limit olcumu fail-open ise 700 siniri disiplinle sinirli kalir.
  Onerilen duzeltme: limit asimi negatif testi (or. 701 satirlik gecici kopya) ile verifier'in FAIL verdigini kanitla.
  Isaret: UNVERIFIED (kosulmadi).
- **D-1 — DUSUK — `superagent/03_briefs/D-242_BRIEF.md` (HEDEF) vs `tools/office_control.py:414`.**
  Brief "/pilot GET sorgu endpoint'i" diyor; uygulama `do_POST` icinde (`route == "/pilot"`). Davranis dogru,
  dokuman yanlis yuzeyi adlandiriyor; ileride yanlis dosyaya bakan bir ajan uretebilir.
  Onerilen duzeltme: brief metnini "POST /pilot" olarak duzelt (kapanis yolu, delta review gerektirmez).
- **D-2 — DUSUK — `tools/office_control.py:548-549`.**
  Senaryo: surec `try` blogunda oldurulurse `.d209-c62` dizini diskte kalir; `.gitignore` kapsadigi icin repoya
  sizmaz, ancak sonraki kosularda `mkdir(exist_ok=True)` eski `pilot.jsonl` ile devam eder ve test kirlenebilir.
  Onerilen duzeltme: `try` oncesi `shutil.rmtree(pil, ignore_errors=True)` ile temiz baslangic.

Kapsam disi birakilanlar: `/pilot` lookup'in desen-agostik olmasi (`tools/office_pilot.py:344`) ve submit yolunun
GEN-'i zaten kabul etmesi (`tools/office_control.py:251`) pre-existing davranistir; bu PR exposure'i ARTIRMIYOR
(GEN- kimlikler zaten submit edilebiliyordu, sorgu eklemek yeni yetki acmiyor). Bu nedenle bulgu sayilmadi.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)

1. `[CAPABILITY_GAP: review_provenance]` — review kaydinin gercekten bagimsiz oturumdan geldigi mekanik olarak
   kanitlanamiyor; D-220 sonrasi guven capasi operatorun merge karari. Bu PR'da review artefakti hic yok, yani
   risk gercekleşmedi; kalici cozum D-222. (D-24x aday)
2. `[CAPABILITY_GAP: ci_tanimi_pr_icinden]` — `pull_request` olayinda workflow ve olcum betikleri PR surumudur;
   `gate` job'unu etkisizlestiren bir PR'i yalniz CODEOWNERS durdurur, branch protection yok. (D-24x aday)
3. `[CAPABILITY_GAP: branch_protection_yok]` — `master` zorunlu check'leri platformca zorlanmiyor; kurallar ajan
   disiplini. Bu PR'da Devin merge etmedigi surece etki yok. (D-24x aday)
4. Squash-merge sonrasi `reviewed_sha`'nin `master` tarihinde bulunmamasi yapisal sonuctur; bulgu degildir.
5. Zincir icinde onceki tur kayitlarinin HEAD'i kapsamamasi durenksiz ara durumdur; kapanis commit'inde son tur
   raporuyla degisir. Bulgu degildir.

## C) Sonuc

YUKSEK: 0 ORTA: 2 DUSUK: 2

Incelenen tam SHA: `2f1bf5a6104c7eb2599286384264db37d3ae4e74` (base `origin/master`, onceki tur `0851b24f5e06cbe8b0a06ae88aa426bc4fdf04fb`).

Merge tavsiyesi: **HAYIR — su an merge edilmemeli.** Gerekce: `tools/office_control.py` korunan yoldur
(`scripts/ci_protected_paths.txt:7`) ve `qa_reports/D-242-review.json` + `D-242_INDEPENDENT_REVIEW.md` agacta yok;
`ci_gate.py:353` geregi `gate` job'u kirmizi kalir. Kod degisikliginin kendisi dogru ve exposure artirmiyor
(tek satir bicim genisletmesi, submit ile esitlik, C62 testi guclendirilmis, limit payi 1). Yapilmasi gereken:
(1) bagimsiz review kaydi + filtresiz rapor ekle, (2) O-5 geregi rapor metninde review durumunu "BEKLIYOR" olarak
duzelt, (3) O-6 limit negatif testini kanitla. Bunlar kapanis yolu oldugu icin delta review gerekmez; ardindan
operator merge kararini verir.

## D) KANIT

komut: grep -n "TASK_GEN\|invalid_pilot" tools/office_control.py | exit: 0
komut: wc -l tools/office_control.py | exit: 0
komut: ls superagent/04_docs_memory_context/qa_reports/ | grep -i "d-242" | exit: 0
komut: git log --oneline 0851b24f5e06cbe8b0a06ae88aa426bc4fdf04fb..2f1bf5a6104c7eb2599286384264db37d3ae4e74 | exit: 0
komut: grep -n "office_control\|office_pilot\|tools/" scripts/ci_protected_paths.txt | exit: 0
komut: git diff 0851b24f5e06cbe8b0a06ae88aa426bc4fdf04fb..2f1bf5a6104c7eb2599286384264db37d3ae4e74 -- scripts/ci_regression.txt | exit: 0
komut: sed -n '395,425p' tools/office_control.py | exit: 0
komut: grep -n "DryRun\|throw\|catch\|exit 1\|frozen\|limit" scripts/office_verifier_d242.ps1 | exit: 0
komut: grep -n "github-actions\|VerifierActor\|review" scripts/office_verifier_d242.ps1 | exit: 0
komut: grep -n "review\|protected" scripts/ci_gate.py | head -40 | exit: 0
komut: sha256sum tools/office_control.py | exit: 0
komut: grep -n "d209" .gitignore | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
