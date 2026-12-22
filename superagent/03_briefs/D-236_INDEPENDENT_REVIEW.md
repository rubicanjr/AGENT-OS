# D-236 DELTA REVIEW — 25a8a1ff4c75d8d11459f5a30106eedd94f77640 → d3be4fe764312fce43aa5a34cbe357a3627e7232

## Gercek Durum (kanita bagli)

1. **Delta kapsami olculdu.** `git diff --name-status 25a8a1f..d3be4fe` = 33 yol: 12 × `M`, 21 × `A`. **Rename/silme YOK** (hepsi `A`/`M`) → bu deltada donmus-dosya gizleme (rename/harf farki) yuzeyi yok.
2. **Master-merge icerigi tek komutta ayiklandi.** `git diff --name-status origin/master d3be4fe` 78 yol dondurdu ve bu listede `verify.yml`, `ci_protected_paths.txt`, `ci_regression.txt`, `tools/*`, `D-233*/D-234*/D-239*` artefaktlari **YOK**. Yani delta'da `A`/`M` gorunen D-233/D-234/D-239 brief/report/review/qa satirlari ile `tools/office_pairing.py`, `tools/office_control.py`, `tools/office_pilot.py`, `tools/test_office_pilot.py`, `tools/test_pilot_genel.py`, `tools/test_pairing_store.py` **base (origin/master=2832a19) icerigiyle bayt ayni master-merge**tir; bu turda yeni uretim kodu degildir. Prompt'taki `diff --stat` (70 verifier, 2220 ekleme) **kumulatif base diff**'tir, delta degildir.
3. **Gercek yeni is:** `scripts/ci_gate.py` (M — G-1/G-2/G-3, onceki turda 25a8a1f'de incelendi), `scripts/office_verifier_d236.ps1` (A), `scripts/office_verifier_d233/d234/d239.ps1` (A), `DECISION_LOG.md` (M), D-236 artefaktlari (M/A).
4. **Sablon-pini TUTUYOR (olculdu).** `diff scripts/office_verifier_d139.ps1 scripts/office_verifier_d233.ps1` ve `..._d239.ps1` → exit 1, **yalniz 2 hunk**: satir 1 (baslik) + satir 8 (`$did`). 3 yeni verifier sablonun bayt-esit turevidir; "PR kendi olcum betigini yazar" riski bu dosyalar icin somut olarak kapali.
5. **Bos-cikti fail-closed ve platform ayirici duzeltmesi HEAD'de VAR:** `scripts/office_verifier_d139.ps1:79`, `d233:79`, `d234:79`, `d239:79` → `$stpass = ($stexit -eq 0) -and ($stlen -gt 0)`; `:17` → `$ds = [System.IO.Path]::DirectorySeparatorChar` (onceki turun D-2 bulgusu kapandi).
6. **Review kaydi kendi icinde CELISIKLI (olculdu).** `sha256sum D-236_INDEPENDENT_REVIEW.md` = `b18c6ac384edf03c1ac57bfd3f53ca33e531e33dc236b352ca06f98a373e564c` = `D-236-review.json:9` `report_sha256` (bayt tutarli). ANCAK rapor govdesi `D-236_INDEPENDENT_REVIEW.md:8` hala "`sha256sum ... = f5a1a565...` = `D-236-review.json:9`" ve "`YUKSEK: 0 ORTA: 2 DUSUK: 4`; json `orta:2 dusuk:4`" diyor; gercek json `orta:3 dusuk:5` (`D-236-review.json:7-8`), raporun son verdict satiri `:74` = `YUKSEK: 0 ORTA: 3 DUSUK: 5`. Yani rapor review'dan sonra **yerinde yeniden yazilmis**, eski turun oz-hash'i ve sayilari govdede "kanit" olarak kalmis.
7. **Kapi girdileri:** `scripts/ci_protected_paths.txt` bu deltada yalniz **genisledi** (+`tools/office_pairing.py`, +`tools/test_pairing_store.py`); `scripts/ci_regression.txt` tabani **buyudu** (`test_pilot_genel 16→19`, `+test_pairing_store 11`). Ikisi de sikilastirma yonunde. `D-236_allowlist.json:79-81` 3 yeni verifier'i `unfrozen`'a ekliyor, fakat `limits` blogunda (`:84-88`) yalniz `office_verifier_d236.ps1` var → eklenen 3 dosya **limitsiz unfreeze**.
8. **`verify.yml` korunan listede DEGIL (olculdu).** `grep -n "workflows\|verify" scripts/ci_protected_paths.txt` → yalniz `:37 .github/workflows/pilot_collect.yml`. `scripts/**` korunuyor (`:28` yorumu) ama gate'i kosan workflow dosyasinin kendisi korunmuyor; bu deltada `verify.yml:39` timeout 15→25 degisti ve review kaydi zorunlulugu dogmadi.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: review'suz kod merge | `D-236-review.json:5` (`reviewed_sha=25a8a1f`) + head `d3be4fe` + `ci_gate.py` `closing()` | `contributed()` + DELTA REVIEW sarti (fail-closed) | Gate bu head'de KIRMIZI olmak zorunda; branch protection yok → disiplinle merge edilirse incelenmemis 4 verifier girer |
| Kapi girdisini PR'in yazmasi (allowlist/limits) | `D-236_allowlist.json:79-81` (unfrozen) vs `:84-88` (limits) | Degisen yol kumesi base'e gore olculur; sablon-pini | Limitsiz unfreeze: 3 verifier icin satir tavani olculmuyor |
| Gate workflow'unun kendisinin degistirilmesi | `.github/workflows/verify.yml:39` + `ci_protected_paths.txt:37` (yalniz pilot_collect) | `gate` job'u BASE'in `ci_gate.py`'si ile kosar | Workflow dosyasi korunan listede degil → `gate` job'u kaldirilabilir/`continue-on-error` eklenebilir; review kaydi zorunlu olmaz (beyanli gap, liste eksikligi somut) |
| Kayit sahteciligi / bayat kanit | `D-236_INDEPENDENT_REVIEW.md:8` (f5a1a565, orta 2/dusuk 4) vs `:74` + `D-236-review.json:7-8` (orta 3/dusuk 5) | `report_sha256` + G-2 son-eslesme kontrolu | Govde kendi dosyasinin hash'i hakkinda YANLIS beyan tasiyor; G-2 yalniz son eslesmeyi olctugu icin durmuyor |
| Review gecmisi silinmesi (append-only degil) | `D-236_INDEPENDENT_REVIEW.md` + `D-236-review.json` (review sonrasi M) | G-1 yalniz BASKA kararin artefaktini korur | Kendi kararinin kaydi review sonrasi yeniden yazilabilir (D-220 beyanli gap; bu deltada somut ornek) |
| Donmus dosyalarin gorunmez degisimi | `git diff --name-status --no-renames` | `--no-renames` + harf duyarli unfrozen olcumu | Bu deltada rename/silme YOK (olculdu) |
| Kullanici makinesinde kod (token/subprocess/path/egress) | `tools/office_pairing.py`, `office_control.py`, `office_pilot.py` | Bu deltada DEGISMEDI (master-merge, base ile bayt ayni) | Yeni yuzey yok; D-233 store Windows ACL gap'i beyanli |
| Anim/determinizm | — | Kapsamda animasyon/poz kodu yok | UYGULANAMAZ (N/A) |

## B) Bulgular

### Onceki bulgularin durumu (25a8a1f turu: O-1..O-3, D-1..D-3)

| ID | Durum | Kanit |
|---|---|---|
| O-1 (review kaydi PR'in son commit'ini kapsamiyor, `reviewed_sha` bayat) | KISMEN KAPANDI, YENI HEAD'DE YENIDEN ACILDI | `D-236-review.json:5` artik `25a8a1f` (f55504f degil) ve `report_sha256` bayt tutarli; ancak head `d3be4fe` ve review sonrasi `scripts/office_verifier_d233/d234/d239/d236.ps1` degisti — `closing()` disi → DELTA REVIEW |
| O-2 (kendi review kaydi/raporu append-only degil) | ACIK (somut kanit) | `D-236_INDEPENDENT_REVIEW.md:8` eski turun hash'ini (f5a1a565) ve sayilarini (orta 2/dusuk 4) tasiyor; dosyanin gercek sha256'si b18c6ac, json orta 3/dusuk 5 |
| O-3 (G-2 govde verdict satirini tek kaynak saymaz / son eslesme) | ACIK | `:8` icinde eski `YUKSEK: 0 ORTA: 2 DUSUK: 4` satiri duruyor; G-2 son eslesmeyi (`:74`) aldigi icin PASS veriyor — celiskili govde mekanik olarak gorunmez |
| D-1 (verifier sablon-pini / copy-check) | KAPANDI | `diff d139 vs d233` ve `d139 vs d239` → yalniz 2 hunk (satir 1, 8) |
| D-2 (`-TestDir` ayirici, Linux'ta reddeder) | KAPANDI | `office_verifier_d139/d233/d234/d239.ps1:17` → `DirectorySeparatorChar` |
| D-3 (DECISION_LOG bayat aday SHA) | KISMEN | `DECISION_LOG.md` "D-236 G-kapanis" satiri 25a8a1f'i gosteriyor; head `d3be4fe` hicbir karar satirinda yok |

### Yeni bulgular

**Y-1 · ORTA · `superagent/03_briefs/D-236_INDEPENDENT_REVIEW.md:8` + `:74` + `superagent/04_docs_memory_context/qa_reports/D-236-review.json:7-8`**
Senaryo: Review raporu review'dan sonra yerinde yeniden yazilmis; govdede eski turun oz-hash'i (`f5a1a565...`) ve eski bulgu sayilari (`ORTA: 2 DUSUK: 4`) "olculdu" diye kanit olarak duruyor, dosyanin gercek sha256'si `b18c6ac...` ve json `orta:3 dusuk:5`. G-2 son eslesmeyi (`:74`) aldigi icin kapi PASS veriyor; yani govdedeki celiski mekanik olarak gorunmez. Bu turda sayilar YUKARI (2→3, 4→5) gittigi icin verdict dusurme amaci yok; ancak ayni mekanizma asagi yon icin de kor.
Onerilen duzeltme: review kaydini tur basina ayri dosyaya yaz (`D-236-review-r1.json`, `-r2.json`) veya kayit icine `record_sha256` + onceki kaydin ozeti zinciri ekle; G-2'yi "govdede TEK verdict satiri olmali" seklinde sikilastir (coklu eslesme → FAIL).

**Y-2 · ORTA · `superagent/03_briefs/D-236_allowlist.json:79-81` vs `:84-88`**
Senaryo: 3 yeni verifier (`office_verifier_d233/d234/d239.ps1`) `unfrozen`'a eklenmis ama `limits` blogunda karsiligi yok; yalniz `office_verifier_d236.ps1: 130` var. Bu dosyalar sablon turevi oldugu icin bugun zararsiz, fakat limitsiz unfreeze kapi girdisinin (allowlist) kendi kendini genisletmesidir: sonraki turda ayni yola sinirsiz satir eklenebilir ve verifier satir tavani olculmez.
Onerilen duzeltme: `unfrozen`'daki her `scripts/office_verifier_*.ps1` icin `limits` girdisi zorunlu olsun; `ci_gate.py`'ye "unfrozen ⊆ limits" kontrolu ekle (negatif testiyle).

**Y-3 · ORTA · `.github/workflows/verify.yml:39` + `scripts/ci_protected_paths.txt:37`**
Senaryo: Gate'i kosan workflow dosyasi korunan listede degil (listede yalniz `pilot_collect.yml`). `pull_request` olayinda workflow dosyasi PR'in surumunden alindigi icin bir PR `gate` job'unu kaldirabilir veya `continue-on-error` ekleyebilir; bu durumda review kaydi zorunlulugu dogmaz ve "review kaydi olmadan yesil olmaz" garantisi workflow'a dokunmayan PR'larla sinirli kalir. Bu deltada somut degisiklik yalniz `timeout-minutes: 15→25` (zararsiz) ama yuzey gercek.
Onerilen duzeltme: `ci_protected_paths.txt`'ye `.github/workflows/verify.yml` (ve `ci_verify.*`, `ci_gate.py` zaten `scripts/**` ile kapsanıyor) ekle; workflow degisikligini `human` reviewer zorunluluguna bagla.

**Y-4 · ORTA · `superagent/04_docs_memory_context/qa_reports/D-236-review.json:5` + head `d3be4fe` + `scripts/office_verifier_d233/d234/d239/d236.ps1`**
Senaryo: `reviewed_sha=25a8a1f`; head `d3be4fe` ve arada `d972449`, `037505b`, `79d6e52`, `eeeb0c4` var. Review sonrasi 4 verifier dosyasi eklendi/degisti ve bunlar `closing()` kumesinde degil → kapi bu head'de DELTA REVIEW ile FAIL vermek zorunda (fail-closed, dogru davranis). Kapi atlatma YOK; ancak merge edilirse "incelenen kod != merge edilen kod" olur ve review kaydinin `kanit` listesindeki tum komutlar `f55504f..25a8a1f` araligini olcuyor — `d3be4fe`'yi olcen tek bir kanit satiri yok.
Onerilen duzeltme: `d3be4fe` uzerinde yeni delta review turu kosup `reviewed_sha`'yi guncelle; `DECISION_LOG` "D-236 G-kapanis" satirina head SHA'yi yaz.

**D-1 · DUSUK · `superagent/00_charter/DECISION_LOG.md` (D-236 satiri)**
Senaryo: D-236 satiri hala "PR aday `f55504f79fba9d651560d9047e0b5483b59bcd07`" diyor; "G-kapanis" satiri 25a8a1f'i gosteriyor; head `d3be4fe` hicbir satirda yok. Kapi SHA olcmedigi icin sapma gorunmez; sonraki denetci bayat SHA'yi merge edilen kod sanabilir.
Onerilen duzeltme: karar satirina head SHA'yi (veya "merge aday head bu zincirin ucu") ekle.

**D-2 · DUSUK · `superagent/03_briefs/D-236_allowlist.json` `tests: []`**
Senaryo: D-236'nin kendi verifier'i hicbir self-test kosmaz; yeni "tests-in-regression" kurali bos listeyi FAIL etmiyor (yalniz listelenen elemanin tabanda olmasini olcuyor). Brief bunu bootstrap sinirlamasi olarak beyan ediyor; mekanik telafi yok.
Onerilen duzeltme: `tests` bos ise `ci_gate.py` uyari satiri bassin; D-237 harness-runner adayina bagla.

**D-3 · DUSUK · `scripts/office_verifier_d233/d234/d239.ps1` (yeni, 118 satir)**
Senaryo: 3 yeni verifier sablon turevi (yalniz 2 hunk fark) ve `-DryRun`/`-BaseRef` davranisi bu turda KOSULMADI; windows CI parse/dry-run kaniti bu turda olculmedi (UNVERIFIED — kosulmadi). `-TestDir` ayirici duzeltmesi sablondan miras alindigi icin Linux tarafinda artik dogru.
Onerilen duzeltme: `python3 scripts/verifier_copy_check.py` cikitisini review kaydina kanit olarak ekle (bu turda kosturulmadi).

**Dogrulanan (bulgu degil):** `scripts/ci_protected_paths.txt` yalniz genisledi (2 satir eklendi, silme yok); `scripts/ci_regression.txt` tabani kuculmedi (`test_pilot_genel 16→19`, `+test_pairing_store 11`); 70 verifier kopyasi bu deltada DEGISMEDI (master-merge icerigi, `git diff origin/master` listesinde yok); `D-236-review.json` `report_sha256` = `D-236_INDEPENDENT_REVIEW.md` gercek sha256 (`b18c6ac...`); `tools/*` uretim kodu bu deltada degismedi. Anim/determinizm iddiasi bu deltada yok; FK/rig konusu kapsam disi.

## C) Sonuc

YUKSEK: 0 ORTA: 4 DUSUK: 3

Incelenen tam SHA: `d3be4fe764312fce43aa5a34cbe357a3627e7232` (base `origin/master` = `2832a19`, onceki inceleme `25a8a1ff4c75d8d11459f5a30106eedd94f77640`).

Merge tavsiyesi: **KOSULLU — bu head ile MERGE ETMEYIN.** `d3be4fe` review kapsami disinda (`reviewed_sha=25a8a1f`, `closing()` disi 4 verifier yolu) oldugu icin kapi fail-closed kirmizi olacak. Merge icin ya (1) `d3be4fe` icin delta review kaydi uretilmeli (reviewer != builder, `reviewed_sha=d3be4fe`, `yuksek=0`, rapor ozeti bayt tutarli, govde tek verdict satiri), ya da (2) 3 yeni verifier + `d236.ps1` ayri bir PR'a tasinmali. Ek olarak Y-1 (govdede bayat hash/sayilar), Y-2 (limitsiz unfreeze) ve D-1 (DECISION_LOG head SHA) kayit hijyeni olarak duzeltilmeli; Y-3 (workflow dosyasi korunan listede degil) icin operator karari gerekli. YUKSEK bulgu ve kapi atlatma yolu bulunmadi; sablon-pini ve bos-cikti fail-closed onceki turlarin aciklarini gercekten kapatmis.

## D) KANIT

komut: git diff --name-status 25a8a1ff4c75d8d11459f5a30106eedd94f77640..d3be4fe764312fce43aa5a34cbe357a3627e7232 | exit: 0
komut: git log --oneline -10 d3be4fe764312fce43aa5a34cbe357a3627e7232 | exit: 0
komut: git diff --name-status origin/master d3be4fe764312fce43aa5a34cbe357a3627e7232 | exit: 0
komut: git diff 25a8a1ff4c75d8d11459f5a30106eedd94f77640..d3be4fe764312fce43aa5a34cbe357a3627e7232 -- .github/workflows/verify.yml scripts/ci_protected_paths.txt scripts/ci_regression.txt superagent/03_briefs/D-236_allowlist.json | exit: 0
komut: grep -n "stlen -gt 0\|did = 'D-\|DirectorySeparatorChar\|github-actions" scripts/office_verifier_d233.ps1 scripts/office_verifier_d234.ps1 scripts/office_verifier_d239.ps1 scripts/office_verifier_d139.ps1 | exit: 0
komut: cat superagent/04_docs_memory_context/qa_reports/D-236-review.json | exit: 0
komut: sha256sum superagent/03_briefs/D-236_INDEPENDENT_REVIEW.md | exit: 0
komut: grep -n "YUKSEK:\|reviewed_sha\|report_sha256\|ORTA:" superagent/03_briefs/D-236_INDEPENDENT_REVIEW.md | exit: 0
komut: grep -n "verify.yml\|ci_verify\|ci_gate\|ci_protected\|ci_regression" scripts/ci_protected_paths.txt | exit: 0
komut: grep -n "office_verifier_d233\|office_verifier_d234\|office_verifier_d239\|office_verifier_d236\|\"limits\"" superagent/03_briefs/D-236_allowlist.json | exit: 0
komut: diff scripts/office_verifier_d139.ps1 scripts/office_verifier_d233.ps1 | exit: 1
komut: diff scripts/office_verifier_d139.ps1 scripts/office_verifier_d239.ps1 | exit: 1
komut: git log --oneline -3 origin/master | exit: 0
komut: grep -n "workflows\|verify" scripts/ci_protected_paths.txt | exit: 0

---
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
