# D-236 DELTA REVIEW — d3be4fe764312fce43aa5a34cbe357a3627e7232 → fb7b60e9cb598f26370e7a59c525eed8a930b909

## Gercek Durum (kanita bagli)

1. **Delta kapsami olculdu.** `git diff --name-status d3be4fe..fb7b60e` = **6 yol, hepsi `M`**: `scripts/ci_gate.py`, `scripts/review_precheck.py`, `superagent/00_charter/DECISION_LOG.md`, `superagent/03_briefs/D-236_INDEPENDENT_REVIEW.md`, `superagent/03_briefs/D-236_allowlist.json`, `superagent/04_docs_memory_context/qa_reports/D-236-review.json`. **Rename/silme/harf varyanti YOK** → bu deltada donmus-dosya gizleme yuzeyi yok. `tools/*` (office_control/pairing/pilot) bu deltada DEGISMEDI.
2. **Zincir olculdu:** `fb7b60e` (limit supersession) ← `5502ee5` (G-4/G-5 + verdict tolerans + precheck fixture) ← `b395b1e` (kapanis) ← `d3be4fe` (drill) ← `d972449` ← `037505b` ← `79d6e52` ← `eeeb0c4` ← `25a8a1f` ← `2832a19` (origin/master).
3. **Kayit oz-hash'i TUTARLI (olculdu).** `sha256sum D-236_INDEPENDENT_REVIEW.md` = `a412ef11646431506a72950e735be6a9974c3597f8c19de548d935acf4c18fe1` = `D-236-review.json:9` `report_sha256`. `reviewed_sha` = `d3be4fe` (`D-236-review.json:5`), head `fb7b60e`'nin atasi.
4. **G-2 capraz dogrulamasi bu kayit icin PASS (olculdu).** Raporun son verdict satiri `D-236_INDEPENDENT_REVIEW.md:74` = `YUKSEK: 0 ORTA: 4 DUSUK: 3`; json `orta:4 dusuk:3` (`D-236-review.json:7-8`) → esit.
5. **KRITIK: review kaydi yine head'i kapsamiyor (3. tekrar).** `reviewed_sha=d3be4fe`, head `fb7b60e`. Arada `scripts/ci_gate.py` (G-4/G-5 + verdict regex tolerans) ve `scripts/review_precheck.py` degisti; ikisi de `closing()` (`scripts/ci_gate.py:209-212`) kumesinde DEGIL → `contributed()` (`scripts/ci_gate.py:264-277`) bunlari "kapanis yolu degil" sayar → `ci_gate.py` DELTA REVIEW FAIL verir. Yani kapi bu head'de **kirmizi** (fail-closed, dogru davranis) ve review kaydinin "yuksek 0" verdicti G-4/G-5 gate kodunu hic kapsamiyor.
6. **Rapor govdesi kendi kendisiyle CELISIKLI (olculdu).** `D-236_INDEPENDENT_REVIEW.md:8` hala "`sha256sum ... = b18c6ac...` = `D-236-review.json:9`" ve "gercek json `orta:3 dusuk:5`" diyor; dosyanin gercek sha256'si `a412ef11...`, json `orta:4 dusuk:3`, govdedeki son verdict satiri `:74` = `ORTA: 4 DUSUK: 3`. Ayni bayat iddia `:34`, `:35`, `:43`, `:70` satirlarinda da duruyor. Rapor review'dan sonra **yerinde yeniden yazilmis**, eski turun oz-hash'i ve sayilari "kanit" olarak govdede kalmis.
7. **Yeni gate kodu HEAD'de VAR (olculdu):** G-3 marker taramasi artik karar dalindan cikip **her PR'da** kosuyor (`scripts/ci_gate.py:419-423`); G-4 `tests` tip kontrolu (`:458-463`); G-5 docs-only PR'da review artefakti kilidi (`:476-479`); verdict regex Turkce tolerans + IGNORECASE (`:375`). Negatif testler G84/G85 (`:769`, `:771`).
8. **Limit uyumu (olculdu):** `ci_gate.py` 963 satir / limit 990 (pay 27), `review_precheck.py` 223 / 243 (pay 20), `office_verifier_d236.ps1` 118 / 130. Limit artirimi (960→990) `DECISION_LOG.md` "D-236 limit+fixture supersession" satirinda beyan edilmis (AGENTS.md §Faz B madde 3 uyumlu).
9. **Kapi girdileri:** `D-236_allowlist.json` `unfrozen`'a `scripts/review_precheck.py` eklendi ve `limits`'e 243 girdisi de eklendi (temiz). ANCAK `limits` blogunda hala `office_verifier_d233/d234/d239.ps1` **yok** → 3 dosya limitsiz unfreeze (onceki tur Y-2 ACIK). `tests: []` hala bos.
10. **DECISION_LOG butunlugu:** delta yalniz **2 satir ekleme** (append-only, eski satir yeniden yazilmamis). Ancak "D-236 master-merge" satiri "merge aday head `d3be4fe`" diyor; head `fb7b60e` hicbir satirda yok.
11. **Anim/determinizm (madde 7):** delta'da animasyon/poz/FK kodu YOK — olculecek iddia yok (N/A).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: review'suz gate kodu merge | `D-236-review.json:5` (`reviewed_sha=d3be4fe`) + head `fb7b60e` + `ci_gate.py:209-212,264-277` | `contributed()` + DELTA REVIEW sarti (fail-closed) | Kapi bu head'de KIRMIZI olmak zorunda; branch protection yok → disiplinle merge edilirse incelenmemis G-4/G-5 kodu girer |
| Kayit sahteciligi: govdede bayat oz-hash/sayi | `D-236_INDEPENDENT_REVIEW.md:8,34,35,43,70` vs `:74` + `D-236-review.json:7-9` | `report_sha256` + G-2 son-eslesme (`ci_gate.py:375`) | Govde kendi hash'i ve json sayilari hakkinda YANLIS beyan tasiyor; G-2 yalniz son eslesmeyi olctugu icin durmuyor |
| Kendi review artefaktini review sonrasi yeniden yazma | `ci_gate.py:209-212` (`closing()` kendi `-review.json` + `_INDEPENDENT_REVIEW.md`'yi kapsar), `:256,258` (G-1 yalniz BASKA karar) | G-1 immutable (baska karar) | Kendi kararinin kaydi serbestce yeniden yazilir; bu deltada somut ornek (D-220 beyanli gap) |
| Kapi girdisini PR'in yazmasi (allowlist/limits) | `D-236_allowlist.json` `limits` blogu (d233/d234/d239 yok), `tests: []` | Degisen yol kumesi base'e gore olculur; sablon-pini | Limitsiz unfreeze + bos tests listesi: satir tavani ve karar-bazli self-test olculmuyor |
| Gate workflow'unun kendisinin degistirilmesi | `.github/workflows/verify.yml` + `scripts/ci_protected_paths.txt` (yalniz `pilot_collect.yml`) | `gate` job'u BASE'in `ci_gate.py`'si ile kosar | Workflow dosyasi korunan listede degil → `gate` job'u etkisizlestirilebilir (beyanli gap, bu deltada degismedi) |
| Donmus dosyalarin gorunmez degisimi | delta tamami `M`, rename/silme yok | `--no-renames` + harf duyarli unfrozen (`ci_gate.py:107-119`) | Bu deltada yuzey yok |
| Kullanici makinesinde kod (token/CORS/subprocess/egress) | delta'da `tools/*` yok; `ci_gate.py` yalniz mevcut `gh api` cagrisini koruyor | — | Yeni yuzey yok |
| Anim/determinizm | — | Kapsamda animasyon/poz kodu yok | UYGULANAMAZ (N/A) |

## B) Bulgular

### Onceki bulgularin durumu (d3be4fe turu: O-1..O-3, Y-1..Y-4, D-1..D-3)

| ID | Durum | Kanit |
|---|---|---|
| O-1 / Y-4 (review kaydi head'i kapsamiyor) | **ACIK — 3. TEKRAR** | `D-236-review.json:5` = `d3be4fe`; head `fb7b60e`; arada `ci_gate.py` + `review_precheck.py` (kapanis yolu degil) → `ci_gate.py:264-277` DELTA REVIEW |
| O-2 (kendi review kaydi/raporu append-only degil) | **ACIK (somut kanit)** | `D-236_INDEPENDENT_REVIEW.md:8` eski hash `b18c6ac` + eski sayilar `orta 3/dusuk 5`; gercek hash `a412ef11`, json `orta 4/dusuk 3` |
| O-3 (G-2 son eslesmeyi alir) | **ACIK** | `:8` icinde eski `YUKSEK: 0 ORTA: 2 DUSUK: 4` metni duruyor; G-2 `:74`'u aldigi icin PASS (`ci_gate.py:375`) |
| Y-1 (govdede bayat hash/sayilar) | **ACIK — tekrar uretildi** | ayni satirlar; sayilar bu kez asagi (dusuk 5→3) yonde degisti, mekanizma iki yonde de kor |
| Y-2 (d233/d234/d239 limitsiz unfreeze) | **ACIK** | `D-236_allowlist.json` `limits` blogunda yalniz `ci_gate.py`, `d139`, `d236`, `review_precheck` var |
| Y-3 (`verify.yml` korunan listede degil) | **ACIK** | bu deltada `ci_protected_paths.txt` degismedi |
| D-1 (DECISION_LOG bayat aday SHA) | **ACIK** | "D-236 master-merge" satiri `d3be4fe` diyor; head `fb7b60e` |
| D-2 (`tests: []`) | **ACIK** | `D-236_allowlist.json` `"tests": []`; G-4 yalniz tip kontrolu yapiyor |
| D-3 (yeni verifier'lar kosulmadi) | **ACIK / UNVERIFIED** | `office_verifier_d233/d234/d239.ps1` (118 satir) bu turda kosulmadi; windows CI dry-run kaniti yok |
| Onceki D-1 (`=======` setext false-positive) | **ACIK** | `ci_gate.py:420-423` hala `l.startswith(b"=======")` |
| Onceki D-2 (marker taramasi yalniz DECISION_LOG) | **ACIK** | `ci_gate.py:420` yalniz `LOG` |
| Onceki D-3 (G-1 yalniz baska karar) | **ACIK** | `ci_gate.py:256,258` |

### Yeni bulgular

**Y-1 · ORTA · `superagent/04_docs_memory_context/qa_reports/D-236-review.json:5` + head `fb7b60e` + `scripts/ci_gate.py:209-212,264-277`**
Senaryo: Review kaydi `reviewed_sha=d3be4fe` uzerine kurulu; head `fb7b60e` ve arada `5502ee5` (G-4/G-5 + verdict regex tolerans + precheck fixture) var. `closing()` `ci_gate.py`/`review_precheck.py` icermedigi icin `contributed()` bu iki yolu "kapanis yolu degil" sayar → DELTA REVIEW FAIL. Sonuc: (a) PR bu haliyle merge edilemez, (b) review kaydi "yuksek 0" verdictini hic incelemedigi ~20 satir gate kodu ve `review_precheck.py` fixture degisikligi icin beyan ediyor, (c) `DECISION_LOG` "master-merge" satiri hala `d3be4fe`'yi aday gosteriyor. (UNVERIFIED — gate kosulmadi; kod okumasi.)
Oneri: `fb7b60e` uzerinde yeni delta review turu kosup `reviewed_sha`'yi guncelle; `DECISION_LOG` aday SHA'sini head ile hizala. Alternatif: G-4/G-5 + precheck degisikligini ayri PR'a tasi.

**Y-2 · ORTA · `superagent/03_briefs/D-236_INDEPENDENT_REVIEW.md:8` (+`:34`,`:35`,`:43`,`:70`) vs `:74` + `D-236-review.json:7-9`**
Senaryo: Rapor review'dan sonra yerinde yeniden yazilmis; govdede eski turun oz-hash'i (`b18c6ac...`) ve eski bulgu sayilari (`orta 3 / dusuk 5`) "olculdu" diye kanit olarak duruyor, dosyanin gercek sha256'si `a412ef11...` ve json `orta 4 / dusuk 3`. G-2 son eslesmeyi (`:74`) aldigi icin kapi PASS veriyor; govdedeki celiski mekanik olarak gorunmez. Bu turda sayilar asagi (dusuk 5→3) yonde degistigi icin "verdict dusurme" deseni artik somut olarak gozlenmistir; ayni mekanizma YUKSEK sayisini 1→0 yapmak icin de kullanilabilir. (UNVERIFIED — gate kosulmadi; dosya okumasi.)
Oneri: review kaydini tur basina ayri dosyaya yaz (`D-236-review-r1.json`, `-r2.json`) veya kayit icine `record_sha256` + onceki kaydin ozet zinciri ekle; G-2'yi "govdede TEK verdict satiri olmali, coklu eslesme → FAIL" seklinde sikilastir; govdede gecen `sha256sum` iddiasini kapi `report_sha256` ile karsilastirsin.

**Y-3 · ORTA · `superagent/03_briefs/D-236_allowlist.json` `limits` blogu (d233/d234/d239 girdileri yok) + `"tests": []`**
Senaryo: 3 yeni verifier `unfrozen`'da ama `limits`'te karsiligi yok; `review_precheck.py` icin limit eklendigi halde ayni disiplin verifier'lara uygulanmamis. `tests: []` bos oldugu icin D-236 kendi verifier'i karar-bazli hicbir self-test kosmaz; G-4 yalniz tip kontrolu yapiyor, bos listeyi FAIL etmiyor. Kapi girdisi (allowlist) kendi kendini genisletebilir. (UNVERIFIED — gate kosulmadi.)
Oneri: `ci_gate.py`'ye "unfrozen'daki her `scripts/office_verifier_*.ps1` icin `limits` girdisi zorunlu" kontrolu + negatif testi ekle; `tests` bos iken `unfrozen`'da `.py`/`.ps1` varsa uyari/FAIL.

**D-1 · DUSUK · `scripts/ci_gate.py:420-423`**
Senaryo: `b"======="` oneki markdown setext basligi (`Baslik\n=======`) ile de eslesir; DECISION_LOG'a setext baslik eklenirse gate yanlis kirmizi verir. Tarama hala yalniz `DECISION_LOG.md` uzerinde; brief/rapor/allowlist artefaktlarindaki commit'lenmis marker kalintisi taranmiyor. (UNVERIFIED — kosulmadi.)
Oneri: `=======` icin tam-satir esitligi (`^=======$`) kullan; taramayi degisen tum `*.md`/`*.json` kapanis yollarina genislet.

**D-2 · DUSUK · `scripts/ci_gate.py:375`**
Senaryo: Turkce tolerans regex'i `Y[UÜ]KSEK` + `IGNORECASE` ile genisledi; ancak `YÜKSEK`/`YUKSEK` disindaki yazimlar (or. `Yuksek`, `YÜKSEK`) artik eslesirken, rapor govdesinde baska bir baglamda gecen "YUKSEK: 1" alintisi son satirdan once yer alirsa yine son eslesme kazanir. Tolerans genislemesi yanlis-pozitif riskini artirmaz ama yanlis-negatif korumasini da artirmaz. (UNVERIFIED — kosulmadi.)
Oneri: verdict satirini raporun son N satirinda ara; bulgu tablosundaki satir sayisi ile verdict sayilarini capraz dogrula.

**D-3 · DUSUK · `scripts/review_precheck.py:155-160`**
Senaryo: Fixture'a `YUKSEK: 0 ORTA: 0 DUSUK: 0` satiri eklenerek G-2 zorunluluguna uyum saglanmis; bu, precheck'in kendi self-test fixture'inin kapi kuralina gore sekillendirilmesidir (test gevsetme degil, uyarlama). Ancak `review_precheck.py` bu deltada review kapsami disinda kaldi (Y-1) ve 223/243 satir limitine yakin. (UNVERIFIED — kosulmadi.)
Oneri: precheck fixture degisikligini de review kapsamina al; limit payini (20 satir) koru.

**Dogrulanan (bulgu degil):** `report_sha256` = raporun gercek sha256'si (`a412ef11...`); govde son verdict satiri (`:74`) json ile esit (G-2 PASS); `DECISION_LOG` deltasi yalniz 2 satir ekleme (append-only, eski satir yeniden yazilmamis); limitler uyumlu (963/990, 223/243, 118/130) ve limit artirimi beyanli; `ci_protected_paths.txt` / `ci_regression.txt` bu deltada degismedi (sikilastirma geri alinmadi); `tools/*` uretim kodu degismedi; rename/silme/harf varyanti yok. Anim/determinizm iddiasi bu deltada yok; FK/rig konusu kapsam disi.

## C) Sonuc

`YUKSEK: 0 ORTA: 3 DUSUK: 3`

Incelenen tam SHA: **fb7b60e9cb598f26370e7a59c525eed8a930b909** (base `origin/master` = `2832a19`; onceki inceleme `d3be4fe764312fce43aa5a34cbe357a3627e7232`).

**Merge tavsiyesi: HAYIR (bu haliyle).** YUKSEK bulgu ve kapi atlatma yolu bulunmadi; G-3/G-4/G-5 kontrolleri ve negatif testleri (G84/G85) mekanik olarak dogru yonde, limitler uyumlu ve limit artirimi beyanli. Ancak review kaydi `reviewed_sha=d3be4fe` ile PR'in son commit'ini (`fb7b60e`) kapsamiyor; `scripts/ci_gate.py` ve `scripts/review_precheck.py` review sonrasi degistigi icin `ci_gate.py:264-277` DELTA REVIEW ister ve gate kirmizi kalir. Ek olarak Y-2 (govdede bayat oz-hash + sayilar; bu kez asagi yonde) kayit butunlugu acisindan ucuncu kez tekrarlanan bir desendir ve D-220 beyanli gap'in somut kanitidir. Merge icin: (1) `fb7b60e` uzerinde yeni delta review turu (`reviewed_sha=fb7b60e`, `yuksek=0`, govdede TEK verdict satiri, bayat hash/sayi temizligi), (2) `DECISION_LOG` aday SHA'sinin head ile hizalanmasi, (3) Y-3 (limitsiz unfreeze + bos tests) icin allowlist duzeltmesi gerekir. Y-3'un kalici kapanisi (workflow dosyasinin korunan listeye alinmasi) operator kararidir.

## D) KANIT

komut: git diff --name-status d3be4fe764312fce43aa5a34cbe357a3627e7232..fb7b60e9cb598f26370e7a59c525eed8a930b909 | exit: 0
komut: git log --oneline -12 fb7b60e9cb598f26370e7a59c525eed8a930b909 | exit: 0
komut: sha256sum superagent/03_briefs/D-236_INDEPENDENT_REVIEW.md | exit: 0
komut: grep -n "YUKSEK\|ORTA\|DUSUK\|reviewed_sha\|report_sha256\|sha256" superagent/03_briefs/D-236_INDEPENDENT_REVIEW.md superagent/04_docs_memory_context/qa_reports/D-236-review.json | exit: 0
komut: grep -n "IGNORECASE\|review artefakti\|tests alani liste\|conflict marker\|def closing\|def contributed" scripts/ci_gate.py | exit: 0
komut: sed -n '1,12p' superagent/03_briefs/D-236_INDEPENDENT_REVIEW.md | exit: 0
komut: sed -n '205,290p' scripts/ci_gate.py | exit: 0
komut: grep -n "append_only\|LOG\b\|journal" scripts/ci_gate.py | head -30 | exit: 0
komut: wc -l scripts/ci_gate.py scripts/review_precheck.py scripts/office_verifier_d233.ps1 scripts/office_verifier_d234.ps1 scripts/office_verifier_d239.ps1 scripts/office_verifier_d236.ps1 | exit: 0
komut: grep -n "def case_problems" -A12 scripts/ci_gate.py | exit: 0

---
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
