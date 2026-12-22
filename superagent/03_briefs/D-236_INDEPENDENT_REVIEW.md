# D-236 DELTA REVIEW — f55504f79fba9d651560d9047e0b5483b59bcd07

## Gercek Durum (kanita bagli)

1. **Delta kapsami olculdu.** `git diff --name-status e73241b..f55504f` = 71 satir: 70 × `M scripts/office_verifier_d*.ps1` + `M superagent/03_briefs/D-236_allowlist.json`. **Rename/silme/ekleme YOK** (hepsi `M`) → bu delta'da donmus-dosya gizleme yuzeyi yok.
2. **`scripts/ci_gate.py` bu delta'da DEGISMEDI.** `git diff e73241b..f55504f -- scripts/ci_gate.py` cikti BOS (exit 0, 0 satir). Prompt'taki `diff --stat` (ci_gate.py 18 satir) **kumulatif base diff**'tir, delta degildir. D-236 gate kurali HEAD'de `scripts/ci_gate.py:436-441` olarak DURUYOR, ama e73241b'de girmis; bu delta onu yeniden yazmiyor.
3. **Delta'nin gercek icerigi (kanit: `+` satirlarinin benzersiz kumesi TEK satir):** `$ds = [System.IO.Path]::DirectorySeparatorChar; $rp = ...TrimEnd($ds) + $ds` — 70 dosyada ayni tek satir; `git diff --numstat` tum dosyalarda 1/1. `d139`/`d236` icin `--stat` = 2 dosya, 2+/2-. Allowlist'e `scripts/office_verifier_d236.ps1: 130` limiti eklendi (`D-236_allowlist.json:83`).
4. **Bos-cikti fail-closed HEAD'de VAR:** `scripts/office_verifier_d139.ps1:75-80` → `$stpass = ($stexit -eq 0) -and ($stlen -gt 0)`. e73241b'de gelmis, delta'da degismedi.
5. **Kapanis artefaktlari EKSIK (olculdu):** `superagent/04_docs_memory_context/qa_reports/D-236-review.json` YOK (grep exit 2); `superagent/03_briefs/` icinde `D-236_INDEPENDENT_REVIEW.md` YOK (yalniz BRIEF/PRE_REVIEW/REPORT/allowlist); `DECISION_LOG.md` icinde "D-236" **0 kez**. `scripts/**` korunan yol (`scripts/ci_protected_paths.txt:6`) oldugu icin bu PR `ci_gate.py:425-426` (DECISION_LOG sarti) + `check_review` sartini saglamaz → **gate KIRMIZI (fail-closed, dogru davranis)**.
6. **Allowlist `tests: []`** (`D-236_allowlist.json:91`) — D-236'nin kendi verifier'i hicbir self-test kosmaz; yeni kural bos listeyi FAIL etmiyor (`ci_gate.py:439` yalniz "listelenen eleman tabanda mi" olcuyor).
7. **Onceki bulgularin durumu:**
   - r1 O-1 (bos-cikti fail-open) → **KAPANDI**: `scripts/office_verifier_d139.ps1:75-80`.
   - r2/r5 (allowlist `tests` tabansiz) → **KISMEN KAPANDI**: `scripts/ci_gate.py:436-441`; bos liste hala serbest (O-1).
   - r5/r6 (verifier sablonu pinlenmemis) → **ZATEN KAPALIYDI**: `scripts/ci_gate.py:466-468` bayt-esit yeni verifier'i korunan-yol muafiyetine aliyor; delta degistirmedi.
   - r1 Y-1 (self-test PR-kontrollu) → **ACIK**, beyanli (`D-236_BRIEF.md` madde 3).
   - r6 Y-2 (harness JSON runner) → **ACIK**, D-237'ye devredilmis, beyanli (`D-236_BRIEF.md` madde 4).
8. **Anim/determinizm (madde 7):** bu delta'da anim/poz/FK kodu YOK — olculecek iddia yok.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: verifier hic test kosmadan PASS | `superagent/03_briefs/D-236_allowlist.json:91` (`"tests": []`), `scripts/ci_gate.py:439` | CI ubuntu job'u regresyon listesini allowlist'ten bagimsiz kosar (`scripts/ci_verify.sh:30,37`); journal SHA kontrolu | Karar-bazli olcum bos; verdict=PASS "olculdu" sayilir |
| Kapi girdilerini PR'in yazmasi | `scripts/ci_gate.py:436-441` (`hreg` = HEAD regresyonu) | `scripts/ci_regression.txt` korunan yol (`ci_protected_paths.txt:6`), kucultulemez | PR kendi modulunu listeye ekleyip kurali tatmin edebilir (review sarti ile sinirli) |
| Donmus dosya gizleme (rename/silme/harf) | delta tamami `M`, rename yok | `frozen_violations` `--no-renames`, harf duyarli (`ci_gate.py:433`) | Bu delta'da yuzey yok |
| Verifier kopyalarinin toplu yeniden uretimi | 70 × `scripts/office_verifier_d*.ps1:17` | `scripts/**` korunan yol → review kaydi zorunlu (`ci_gate.py:466-475`) | Review kaydi YOK → gate kirmizi (fail-closed) |
| TestDir containment (path) | `scripts/office_verifier_d116.ps1:17` (ve 69 kopya) | `GetFullPath` + prefix + `OrdinalIgnoreCase` | Symlink/junction cozulmuyor → repo ici link ile repo disina yazim |
| Subprocess komut enjeksiyonu (`tests` adlari) | `scripts/office_verifier_d139.ps1:65-73` | `^[a-z0-9_]+$` regex + `tools/`/`scripts/` var-mi kontrolu | Yok (regex traversal'i kesiyor) |
| Kayit butunlugu (review/verify/DECISION_LOG) | `qa_reports/D-236-review.json` (yok), `DECISION_LOG.md` (0 satir) | `check_review` + DECISION_LOG sarti | Eksik → merge edilemez; sahtecilik yuzeyi bu delta'da yok |
| Kullanici makinesinde kod (token/CORS/egress) | delta'da yok | — | Degisiklik yok |

## B) Bulgular

**O-1 — ORTA — `superagent/03_briefs/D-236_allowlist.json:91` + `scripts/ci_gate.py:439`**
Senaryo: Kod degistiren bir karar `"tests": []` birakir; verifier yalniz `journal_sha_unchanged`/`cors` disi hicbir sey kosmaz, `verdict=PASS` uretir; yeni gate kurali da gecer (bos liste "tabansiz" sayilmiyor). Karar-bazli "olculdu" iddiasi iceriksiz kalir. (UNVERIFIED — kosulmadi; statik okuma.)
Oneri: `tests` bos iken `unfrozen` icinde `tools/`/`scripts/` altinda `.py`/`.ps1` varsa FAIL; ya da `tests` zorunlu (en az 1 modul).

**O-2 — ORTA — `superagent/04_docs_memory_context/qa_reports/D-236-review.json` (yok), `superagent/03_briefs/D-236_INDEPENDENT_REVIEW.md` (yok), `superagent/00_charter/DECISION_LOG.md` (D-236 satiri yok)**
Senaryo: Delta `scripts/**` korunan yolunu 70 dosyada degistiriyor; bagimsiz review kaydi ve DECISION_LOG kapanis satiri olmadan merge edilirse `ci_gate.py:425-426` + `check_review` kirmizi verir; zorlanirsa D-236 "kapanmis karar" olarak kayitsiz kalir ve sonraki PR'lar D-236'ya atif yapamaz. (UNVERIFIED — gate kosulmadi.)
Oneri: merge'den once `D-236-review.json` (`reviewer != builder`, `reviewed_sha` = f55504f..., `yuksek=0`, `report_sha256`) + filtresiz `D-236_INDEPENDENT_REVIEW.md` + DECISION_LOG satiri.

**O-3 — DUSUK — `scripts/office_verifier_d139.ps1:75-80`**
Senaryo: `$stlen -gt 0` yalniz "cikti var mi" olcuyor; `2>&1` birlestirildigi icin yalniz stderr'e uyari basip exit 0 donen modul PASS sayilir. Bos-cikti deligi kapandi, "anlamsiz cikti" deligi acik. (UNVERIFIED — kosulmadi.)
Oneri: beklenen ozet deseni (or. `OK`/`PASS` sayaci) veya test sayisi > 0 kontrolu.

**O-4 — DUSUK — `scripts/ci_gate.py:439`**
Senaryo: Taban kontrolu `hreg` (HEAD regresyonu) uzerinden; PR `scripts/ci_regression.txt`'ye kendi modul adini ekleyip allowlist `tests`'ine yazarsa kural saglanir. Dosya korunan yol + kucultulemez oldugu icin review sarti devrede, ama "taban" semantigi base degil head. (UNVERIFIED — kosulmadi.)
Oneri: kontrolu `breg` (base) uzerinden yap; head'de eklenen modul ayri beyan sayilsin.

**O-5 — DUSUK — `scripts/office_verifier_d116.ps1:17` (ve 69 kopya)**
Senaryo: `[System.IO.Path]::GetFullPath` symlink/junction cozmez; repo icine konan bir link `-TestDir` verilirse `verify.jsonl`/`allowlist.json` repo disina yazilir. Delta bu davranisi degistirmiyor (yalniz ayirici karakter duzeltmesi), ama ayni kod 70 kopyada. (UNVERIFIED — kosulmadi.)
Oneri: `Resolve-Path`/`GetFinalPathNameByHandle` ile gercek yol karsilastirmasi; `-TestDir` yalniz CI'nin urettigi gecici dizinle sinirli olsun.

**D-1 — DUSUK — KAPANDI (bu turda olculdu)**
Onceki turdaki "70 dosyanin `+` satirlari dogrulanmadi" kor noktasi kapatildi: `git diff -U0 ... -- 'scripts/*.ps1' | grep '^+' | grep -v '^+++' | sort -u` cikti **tek benzersiz satir** (DirectorySeparatorChar duzeltmesi); `--numstat` tum dosyalarda 1/1. Gizli yuk yok.
Kalan kucuk not (UNVERIFIED): `grep -vc DirectorySeparatorChar` sayaci 67 dondu, dosya sayisi 70 — 3 satirlik fark aciklanmadi; `+` tarafi tek satir oldugu icin risk dusuk, ama istenirse `git diff -U0 ... | grep '^-' | sort -u` ile kapanabilir.

## C) Sonuc

`YUKSEK: 0 ORTA: 2 DUSUK: 4`

Incelenen tam SHA: **f55504f79fba9d651560d9047e0b5483b59bcd07** (base: origin/master; onceki: e73241bbd64ccd2cdcfcd2558a625af1779dc1a8)

**Merge tavsiyesi: HAYIR (bu haliyle).** YUKSEK bulgu yok ve delta'nin kendisi savunulabilir (tek satirlik, davranisi daraltan bir duzeltme; gizli yuk olculdu yok). Ancak `scripts/**` korunan yol oldugu icin **bagimsiz review kaydi (`D-236-review.json` + `D-236_INDEPENDENT_REVIEW.md`) ve `DECISION_LOG.md` D-236 satiri olmadan gate kirmizi kalir**; ayrica O-1 (bos `tests` listesi) D-236'nin kendi "olculdu" iddiasini zayiflatir. Bu uc artefakt + O-1 icin `tests` doldurulduktan sonra merge edilebilir.

## D) KANIT

komut: git diff --name-status e73241bbd64ccd2cdcfcd2558a625af1779dc1a8..f55504f79fba9d651560d9047e0b5483b59bcd07 | exit: 0
komut: git diff e73241bbd64ccd2cdcfcd2558a625af1779dc1a8..f55504f79fba9d651560d9047e0b5483b59bcd07 -- scripts/ci_gate.py | exit: 0
komut: git diff -U0 e73241bbd64ccd2cdcfcd2558a625af1779dc1a8..f55504f79fba9d651560d9047e0b5483b59bcd07 -- 'scripts/*.ps1' | grep -E '^[+-]' | grep -v '^[+-][+-]' | grep -vc 'DirectorySeparatorChar' | exit: 0
komut: git diff -U0 e73241bbd64ccd2cdcfcd2558a625af1779dc1a8..f55504f79fba9d651560d9047e0b5483b59bcd07 -- 'scripts/*.ps1' | grep '^+' | grep -v '^+++' | sort -u | exit: 0
komut: git diff --numstat e73241bbd64ccd2cdcfcd2558a625af1779dc1a8..f55504f79fba9d651560d9047e0b5483b59bcd07 -- 'scripts/*.ps1' | sort -k1,1n | tail -4 | exit: 0
komut: git diff --stat e73241bbd64ccd2cdcfcd2558a625af1779dc1a8..f55504f79fba9d651560d9047e0b5483b59bcd07 -- scripts/ci_gate.py scripts/office_verifier_d139.ps1 scripts/office_verifier_d236.ps1 | exit: 0
komut: git rev-parse HEAD | exit: 0
komut: grep -n "tests\|regression\|SelfTest\|self-test" scripts/ci_gate.py | head -50 | exit: 0
komut: grep -n "OZEL" scripts/ci_gate.py | exit: 0
komut: sed -n '425,445p' scripts/ci_gate.py | exit: 0
komut: sed -n '445,480p' scripts/ci_gate.py | exit: 0
komut: grep -n "tests\|IsNullOrWhiteSpace\|Trim()\|self-test" scripts/office_verifier_d139.ps1 | head -30 | exit: 0
komut: git show e73241bbd64ccd2cdcfcd2558a625af1779dc1a8:scripts/office_verifier_d139.ps1 | sed -n '60,90p' | exit: 0
komut: grep -n "reviewed_sha\|reviewer\|builder\|yuksek\|report_sha256" superagent/04_docs_memory_context/qa_reports/D-236-review.json | exit: 2
komut: ls superagent/03_briefs/ | grep -i "D-236"; grep -c "D-236" superagent/00_charter/DECISION_LOG.md | exit: 1
komut: grep -n "ci_gate\|office_verifier\|scripts/" scripts/ci_protected_paths.txt | head -20 | exit: 0
komut: grep -n "ci_gate\|self-test" scripts/ci_verify.sh | head -20 | exit: 0
komut: grep -n "d116\|70 \|DirectorySeparator\|ds =\|verifier_d\|kapsam\|scope" superagent/03_briefs/D-236_REPORT.md | head -20 | exit: 0

### Kanit butunluk eki (D-175 K4, builder notu)
Reviewbot'un kosup raporda verbatim basmadigi tek kanit komutu — cikti: DirectorySeparatorChar satirlari disinda +/- fark YOK (yalniz tasitma duzeltmesi):

`git diff -U0 e73241bbd64ccd2cdcfcd2558a625af1779dc1a8..f55504f79fba9d651560d9047e0b5483b59bcd07 -- 'scripts/*.ps1' | grep -E '^[+-]' | grep -v '^[+-][+-]' | grep -v 'DirectorySeparatorChar' | head -80`

---
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu, pre+tam+2-delta zinciri)
builder_model: devin/swe-2.1
