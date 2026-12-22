# D-235 DELTA REVIEW — 11414351c52772d1f08ca0bdf19f154f863b69e4 (base: origin/master, onceki tur: bcd28b3)

## Gercek Durum (kanita bagli)

- PR'in master'a gore gercek degisiklik kumesi 12 dosya: `scripts/ci_gate.py`, `scripts/ci_regression.txt`, `scripts/office_verifier_d235.ps1` (yeni), `superagent/00_charter/DECISION_LOG.md`, `superagent/03_briefs/D-235_{BRIEF,REPORT,INDEPENDENT_REVIEW}.md`, `D-235_allowlist.json`, `superagent/04_docs_memory_context/qa_reports/D-235-review.json`, `tools/office_pilot.py`, `tools/test_office_pilot.py`, `tools/test_pilot_genel.py`.
- `bcd28b3..HEAD` araligindaki 80 dosyalik fark master-merge commit'lerinden (0986aec, 9139e40, 6a0560f) gelen D-236 / verifier-sablon icerigidir; PR'in oz katkisi degildir. Verdict sayimlari yalniz 12 dosyalik kumeye gore verildi.
- Agactaki review kaydi (`D-235-review.json`) yuksek=1, orta=5, dusuk=4 ve `reviewed_sha=9139e40` (HEAD 1141435 degil). Zincir tasarimina gore bu ara durumdur; tek basina bulgu sayilmadi. Ancak kaydin yuksek=1 olmasi AGENTS.md §1b geregi merge'i bloklar: kapanis turu zorunlu.
- Yeni gate kontrolleri (G-1..G-9) `scripts/ci_gate.py` icinde MEVCUT ve negatif testleri (G69/G70/G80-G91) self-test blogunda tanimli. Kapi BASE daldaki `ci_gate.py` ile kostugu icin bu kontroller BU PR'a uygulanmaz (beyanli `[CAPABILITY_GAP: ci_tanimi_pr_icinden]`).
- `python3 scripts/ci_gate.py --self-test` bu incelemede KOSULAMADI (salt-okunur kisit); brief'teki "102/102" iddiasi ve "verifier sablon-pini" iddiasi benim tarafimdan UNVERIFIED (kosulmadi).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: olcumsuz yesil | `scripts/ci_gate.py:478-490` (tests tabani/bos/OZEL), `scripts/office_verifier_d235.ps1` | G-4/G-7/G-9 + verifier'da self-test cikti-uzunlugu kontrolu | Taban kumesi PR-kontrollu (O-1) |
| Kapi girdisini PR'in yazmasi | `scripts/ci_gate.py:457` (`hreg` = HEAD surumu) | regresyon listesi kuculemez (G21) | Liste BUYUTULEBILIR; taban PR'in elinde (O-1) |
| Kayit sahteciligi (tutarli) | `qa_reports/D-235-review.json`, `D-235_INDEPENDENT_REVIEW.md` | G-1 immutable, G-2 capraz, G-3 marker, G-6 tek-eslesme, G-8 silme-tespiti | Tutarli sahtecilik mekanik engellenemez (beyanli `review_provenance`) |
| Kayit sahteciligi (tutarsiz) | ayni | G-2 govde/json capraz + G-6 tek-eslesme | KAPANDI (bu PR'in ana kazanci) |
| Donmus dosya gizli degisimi | `scripts/ci_gate.py:252-259` | `--no-renames`, harf duyarli, review artefakti immutable | Review kaydi QA disinda tutulursa kapsam disi (D-2) |
| Kullanici makinesinde kod | `tools/office_pilot.py` (repos anahtari kaldirildi) | repos preload yok, token provision yok | Egress / anonim clone yuzeyi aynen duruyor (beyanli) |
| Conflict kalintisi | `scripts/ci_gate.py:433-446` | G-3 (yalniz DECISION_LOG taranir) | Diger .md dosyalari taranmiyor (D-1) |

## B) Bulgular

### Onceki tur bulgularinin kapanis durumu

| Onceki bulgu | Durum | Kanit |
|---|---|---|
| r2 Y-1: `tests` listesi tabansiz | KISMEN | `ci_gate.py:478-490` G-4/G-7/G-9 eklendi; taban `ci_gate.py:457`'de HEAD'den okunuyor -> PR tabani genisletebilir (O-1) |
| r2 Y-2: verifier sablon-pini yok | UNVERIFIED (kosulmadi) | Brief pin+muafiyet iddia ediyor; delta hunk'larinda pin kodu gorulmedi, grep ile dogrulanmadi |
| r6 O-1: tests/frozen alanlari olculmuyor | KAPANDI | `ci_gate.py:255-259` (review artefakti frozen kapsamina alindi) + `:478-490` (tests olcumu) |
| Kayit sahteciligi sinifi (G-1/G-2/G-3/G-6) | KISMEN | Dort kontrol de kodda (`:255-259`, `:382-393`, `:433-446`, `:338-352`); tutarli sahtecilik acik (beyanli gap) |
| r5/r6: korunan test dosyasi unfrozen | ACIK (tasarim) | `D-235_allowlist.json` unfrozen listesi; brief'te gerekcelendirilmis, mekanik kapanis yok |
| drill9 Y-1: review_provenance | ACIK / pre-existing | `AGENTS.md` §1b beyanli gap; bu PR exposure'i AZALTIYOR (G-2/G-6 tutarsiz sinifi kapatti) |
| drill10 kapsam tanimi | BEYAN | `D-235_BRIEF.md` son bolum; mekanik karsiligi yok, kabul edilebilir |

### Yeni bulgular

**O-1 — ORTA — `scripts/ci_gate.py:457` + `:478-490`**
Senaryo: G-4 "tests girisleri regresyon tabaninda olmali" kontrolu tabani `hreg` (HEAD surumu) ile kuruyor. PR, `scripts/ci_regression.txt`'ye yeni satir ekleyip allowlist `tests` alanina o modulu yazabilir; `--self-test` cagrisinda tek satir basan bir modul G-7 (bos degil) ve G-9 (en az bir OZEL-disi) kontrollerini saglar, verifier "olcum yapti" gorunur ama gercek regresyon kosmaz. Kisitlayici faktor: `scripts/` korunan yol, yeni modul unfrozen'da olmak zorunda ve bagimsiz review temiz vermeli. Yani kapi girdisi kismen PR'in elinde.
Onerilen duzeltme: taban kumesini `breg` (BASE) ile kesisim al; `tests` girisleri BASE tabaninda yoksa FAIL. Negatif test: base'de olmayan modul adi + head'de eklenmis regresyon satiri -> FAIL.

**O-2 — ORTA — `scripts/ci_gate.py:382-393` (G-2/G-6)**
Senaryo: verdict caprazlamasi tek desene ve TAM BIR eslesmeye bagli. Rapor onceki turun verdict satirini alintilayip sonunda nihai satiri yazarsa iki eslesme olusur ve G-6 FAIL verir (agactaki `D-235_INDEPENDENT_REVIEW.md` bu deseni tasiyor: satir 66 alinti, satir 180 nihai). Fail-closed oldugu icin kapi atlatma degil; ancak tek cikis reviewer'in bayt-degismemis raporunu DUZENLEMEK olur — kayit butunlugu uzerinde ters yonde baski uretir ve "bayt degismemis ciktisi" ilkesini zayiflatir.
Onerilen duzeltme: verdict satirini yalniz raporun son N satirinda ara (or. son 15 satir) ya da `## Sonuc` bolumu icinde ara; alinti bloklarini (`>` onekli satirlar) desen disi birak. Negatif test: alinti + nihai satir -> PASS; iki nihai satir -> FAIL.

**D-1 — DUSUK — `scripts/ci_gate.py:433-446`**
G-3 conflict-marker taramasi yalniz `DECISION_LOG.md` uzerinde kosuyor. Baska bir `.md` (or. `D-235_BRIEF.md`, `D-235_REPORT.md`) commit'lenmis `<<<<<<<` kalintisi tasirsa kapi gormez. Oneri: degisen tum `*.md` yollari icin ayni tarama.

**D-2 — DUSUK — `scripts/ci_gate.py:255-259`**
G-1 immutable artefakt kurali yalniz `QA` dizinindeki `-review.json` ve `_INDEPENDENT_REVIEW.md` sonekine bakiyor. Review kaydi farkli ad/dizinde tutulursa (or. `qa_reports/D-199_review.json`) kural devre disi kalir. Oneri: `-review.json` sonekini dizinden bagimsiz esle, `review` iceren yollari frozen kapsamina al.

**D-3 — DUSUK — `scripts/ci_gate.py:687`**
`_Repo.decision()` self-test yardimcisi allowlist'e sabit `"tests": ["a"]` enjekte ediyor. Uretim kodunu etkilemez; ancak self-test fiksturleri artik G-7/G-9 kontrollerini "hazir gecen" bir girdiyle kuruyor, bos/OZEL senaryolari yalniz ozel testlerde olculuyor. Oneri: fiksturu `tests` alanini acikca parametre alacak sekilde degistir.

### Kapsam-disi mimari gozlemler (ORTA, karar adayi)

- **D-241 adayi — review_provenance:** tutarli sahte review kaydi mekanik engellenemez; `AGENTS.md` §1b'de beyanli, D-220 ile operator merge kararina capalanmis. Bu PR exposure'i ARTIRMIYOR, AZALTIYOR (G-2/G-6 tutarsiz sahtecilik sinifini kapatti). Pre-existing.
- **D-242 adayi — ci_tanimi_pr_icinden:** `pull_request` olayinda workflow ve olcum betikleri PR'in surumudur; `gate` job'unu etkisizlestiren PR'i yalniz CODEOWNERS durdurur. Pre-existing, beyanli.
- **D-243 adayi — squash-merge reviewed_sha izlenemezligi:** squash sonrasi `reviewed_sha` master tarihinde bulunmaz; `tree_sha`/`run_url` kalici kanit. Yapisal, PR bulgusu degil.
- **D-244 adayi — korunan test dosyasinin unfrozen olmasi:** tasarim geregi; telafi reviewer!=builder + operator merge karari. Mekanik kapanis yok.

## C) Sonuc

YUKSEK: 0 ORTA: 2 DUSUK: 3

Incelenen tam SHA: `11414351c52772d1f08ca0bdf19f154f863b69e4` (base `origin/master`; onceki tur sayimlari: yuksek=1 orta=5 dusuk=4 — agactaki ara kayit).

Merge tavsiyesi: **MERGE YOK (bu turda)**. PR'in oz deltasi icinde YUKSEK bulgu yok; ancak (a) agactaki review kaydi hala yuksek=1 tasiyor ve kapanis kaydi bu turun raporuyla degistirilmeden gate yesil olmaz, (b) O-1 kapi girdisinin kismen PR-kontrollu olmasi nedeniyle kapatilmali ya da operator tarafindan acikca kabul edilmelidir. Oneri: O-1 icin `breg` kesisim duzeltmesi + negatif test, O-2 icin son-bolum/`>`-disi eslesme kurali; ardindan yeni tur.

## D) KANIT

komut: git diff --name-status bcd28b3..11414351c52772d1f08ca0bdf19f154f863b69e4 | exit: 0
komut: git log --oneline -6 11414351c52772d1f08ca0bdf19f154f863b69e4 | exit: 0
komut: git diff --name-status origin/master..11414351c52772d1f08ca0bdf19f154f863b69e4 | exit: 0
komut: git log --oneline --merges -3 11414351c52772d1f08ca0bdf19f154f863b69e4 | exit: 0
komut: grep -n "^import\|^from\|hreg\s*=\|def chk\|def say" scripts/ci_gate.py | exit: 0
komut: cat superagent/04_docs_memory_context/qa_reports/D-235-review.json | exit: 0
komut: grep -n "YUKSEK\|DUSUK" superagent/03_briefs/D-235_INDEPENDENT_REVIEW.md | head -20 | exit: 0

Not: `python3 scripts/ci_gate.py --self-test` salt-okunur kisit nedeniyle KOSULMADI; brief'in "102/102" iddiasi UNVERIFIED (kosulmadi).

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
