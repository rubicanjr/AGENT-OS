# D-236 DELTA REVIEW — 25a8a1ff4c75d8d11459f5a30106eedd94f77640

## Gercek Durum (kanita bagli)

1. **Delta kapsami olculdu.** `git diff --name-status f55504f..25a8a1f` = 5 satir: `M scripts/ci_gate.py`, `M superagent/00_charter/DECISION_LOG.md`, `M superagent/03_briefs/D-236_BRIEF.md`, `A superagent/03_briefs/D-236_INDEPENDENT_REVIEW.md`, `A superagent/04_docs_memory_context/qa_reports/D-236-review.json`. Rename/silme YOK; 70 verifier kopyasi bu delta'da DEGISMEDI (onceki turun D-1 kor noktasi kapali kalir).
2. **HEAD olculdu:** `git rev-parse HEAD` = 25a8a1ff4c75d8d11459f5a30106eedd94f77640; son 3 commit: 25a8a1f (G-1/G-2/G-3), be60f87 (K4 eki), 6370177 (review kaydi + DECISION_LOG).
3. **Yeni gate kodu HEAD'de VAR (olculdu):** G-1 `scripts/ci_gate.py:255-258` (baska kararin `-review.json` / `_INDEPENDENT_REVIEW.md` immutable), G-2 `scripts/ci_gate.py:371-378` (govde verdict satiri ↔ json capraz dogrulama), G-3 `scripts/ci_gate.py:439-443` (DECISION_LOG conflict-marker taramasi). Negatif testler G80-G83 `scripts/ci_gate.py:741-751`.
4. **Kayit butunlugu bu turda TUTARLI (olculdu):** `sha256sum D-236_INDEPENDENT_REVIEW.md` = `f5a1a5655802122b57ffba0aedd42bd19d9ba01729b4164ce6e8c685fb7aeea9` = `D-236-review.json:9` `report_sha256`. Govde verdict satiri `D-236_INDEPENDENT_REVIEW.md:60` = `YUKSEK: 0 ORTA: 2 DUSUK: 4`; json `yuksek:0 orta:2 dusuk:4` (`D-236-review.json:6-8`) → G-2 bu kayit icin PASS. `reviewed_sha` = f55504f, HEAD'in atasi (`git merge-base --is-ancestor` exit 0).
5. **KRITIK: review kaydi PR'in gercek icerigini KAPSAMIYOR (olculdu).** `reviewed_sha` = f55504f; G-1/G-2/G-3 kod degisikligi ve `D-236_BRIEF.md` kapsam genislemesi **f55504f'ten SONRA** (25a8a1f) girdi. Review kaydinin `kanit` listesindeki tum komutlar `e73241b..f55504f` araligini olcuyor (`D-236-review.json:12-58`). `closing()` (`scripts/ci_gate.py:209-212`) `_BRIEF.md` icermiyor; `contributed()` (`scripts/ci_gate.py:275`) yalniz kapanis yollarini atlar → `scripts/ci_gate.py` ve `D-236_BRIEF.md` "review'dan sonra degisen (kapanis yolu degil)" listesine duser ve `scripts/ci_gate.py:401-402` DELTA REVIEW FAIL verir. Yani PR bu haliyle **kirmizi** (fail-closed, dogru davranis) ve review kaydi "yuksek 0" verdictini incelemedigi kod icin beyan ediyor. (UNVERIFIED — gate kosulmadi; kod okumasi.)
6. **Gate self-test KOSULMADI:** `python3 scripts/ci_gate.py --self-test` sandbox tarafindan reddedildi → "94/94 PASS" iddiasi **UNVERIFIED**.
7. **Onceki bulgularin durumu:**
   - r1 O-1 (bos-cikti fail-open) → **KAPANDI** (`scripts/office_verifier_d139.ps1:75-80`; bu delta degistirmedi).
   - r2/r5 (allowlist `tests` tabansiz) → **KISMEN** (`scripts/ci_gate.py:436-441`; bos liste hala serbest) — bu delta degistirmedi.
   - r5/r6 (sablon pini) → **ZATEN KAPALI** (`scripts/ci_gate.py:466-468`).
   - r1 Y-1 (self-test PR-kontrollu) → **ACIK**, beyanli (`D-236_BRIEF.md` madde 3).
   - r6 Y-2 (harness JSON runner) → **ACIK**, D-237'ye devir beyanli (`D-236_BRIEF.md` madde 4).
   - Onceki tur O-1 (bos `tests`) → **ACIK** (`D-236_allowlist.json:91` `"tests": []`).
   - Onceki tur O-2 (review kaydi + DECISION_LOG eksik) → **KAPANDI**: iki artefakt eklendi, sha256/verdict/ancestor olculdu tutarli (madde 4).
   - Onceki tur O-3 (anlamsiz cikti) → **ACIK** (`d139.ps1:75-80` yalniz uzunluk olcuyor).
   - Onceki tur O-4 (taban `hreg` = HEAD) → **ACIK** (`ci_gate.py:436-441`).
   - Onceki tur O-5 (symlink containment) → **ACIK** (70 kopya, bu delta dokunmuyor).
   - Onceki tur D-1 (70 dosya `+` satirlari) → **KAPANDI** (bu delta o dosyalara dokunmuyor).
8. **Anim/determinizm (madde 7):** delta'da anim/poz/FK kodu YOK — olculecek iddia yok.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: review kaydi incelemedigi kodu "yuksek 0" ile kapatir | `D-236-review.json:5` (`reviewed_sha`=f55504f), `ci_gate.py:401-402` | `contributed()` + DELTA REVIEW sarti | Gate kirmizi → merge edilemez; ama kayit metni PR'in tamamini kapsiyor gibi okunur |
| Kayit sahteciligi: govde verdict'i ile json celiskisi | `ci_gate.py:371-378` (G-2) | son `YUKSEK/ORTA/DUSUK` eslesmesi ↔ json | Iki beyan birbiriyle karsilastiriliyor; gercek bulgu sayisi olculmuyor |
| Kendi kararinin review artefaktini review sonrasi yeniden yazma | `ci_gate.py:255-258` (G-1 yalniz BASKA karar), `ci_gate.py:209-212` (`-review.json` kapanis yolu) | `report_sha256` + G-2 ic tutarlilik | `reviewed_sha` sonrasi kendi `-review.json` + rapor birlikte yeniden yazilirsa DELTA sayilmaz (D-220 beyanli gap) |
| Gecmis review artefakti degistirme (baska karar) | `ci_gate.py:255-258` (G-1) | immutable kurali | Kural yalniz `-review.json`/`_INDEPENDENT_REVIEW.md`; `D-NNN.json` QA kaydi kapsam disi |
| Commit'lenmis conflict marker | `ci_gate.py:439-443` (G-3) | DECISION_LOG satir-basi tarama | Yalniz DECISION_LOG; `=======` oneki setext basligiyla false-positive |
| Kapi girdilerini PR'in yazmasi | `ci_gate.py:436-441` (`hreg`=HEAD), `D-236_allowlist.json:91` | `ci_regression.txt` korunan yol + kucultulemez | PR kendi modulunu listeye ekleyip kurali tatmin edebilir; `tests: []` serbest |
| Donmus dosya gizleme (rename/silme/harf) | delta tamami `M`/`A`, rename yok | `frozen_violations` `--no-renames`, harf duyarli (`ci_gate.py:433`) | Bu delta'da yuzey yok |
| Kullanici makinesinde kod (token/CORS/egress/subprocess) | delta'da yok | — | Degisiklik yok |

## B) Bulgular

**O-1 — ORTA — `superagent/04_docs_memory_context/qa_reports/D-236-review.json:5` + `scripts/ci_gate.py:209-212,275,401-402`**
Senaryo: Review kaydi `reviewed_sha=f55504f` uzerine kurulu; PR'in son commit'i 25a8a1f ve `scripts/ci_gate.py` (G-1/G-2/G-3) ile `D-236_BRIEF.md` bu SHA'dan SONRA degisti. `closing()` `_BRIEF.md` icermedigi icin `contributed()` bu iki yolu "kapanis yolu degil" sayar → `ci_gate.py:401-402` DELTA REVIEW FAIL. Sonuc: (a) PR bu haliyle merge edilemez, (b) review kaydi "yuksek 0" verdictini hic incelemedigi 50 satirlik gate kodu icin beyan ediyor, (c) `DECISION_LOG.md` D-236 satiri hala "PR aday f55504f" diyor, yani kapanis kaydi HEAD'i gostermiyor. (UNVERIFIED — gate kosulmadi; kod okumasi.)
Oneri: 25a8a1f uzerinde yeni bir delta review turu kosup `reviewed_sha`'yi 25a8a1f yap; `DECISION_LOG` satirindaki aday SHA'yi guncelle. Alternatif: G-1/G-2/G-3'u ayri bir PR'a tasi.

**O-2 — ORTA — `scripts/ci_gate.py:255-258` + `scripts/ci_gate.py:209-212`**
Senaryo: G-1 yalniz BASKA kararin review artefaktini korur; kendi kararinin `D-NNN-review.json` ve `D-NNN_INDEPENDENT_REVIEW.md` dosyalari `closing()` icinde oldugu icin `contributed()` tarafindan atlanir. Builder, review turundan sonra bu iki dosyayi birlikte yeniden yazip `yuksek` sayisini dusurebilir, `report_sha256`'yi yeni rapora gore guncelleyebilir; G-2 yalniz iki beyanin birbiriyle tutarliligini olcer, gercek bulgu sayisini olcmez. Yani D-235/c649a05 sinifi (govde 1 / json 0) tek basina kapanir, ama "review'dan sonra verdict dusurme" sinifi ACIK kalir. (UNVERIFIED — kosulmadi.)
Oneri: `-review.json` icin de `append_only()` uygula (verify.jsonl ile ayni kural) ya da review kaydini `reviewed_sha` sonrasi degistiginde DELTA REVIEW zorunlu kil; `report_sha256`'yi review turunun ilk haline pinle.

**O-3 — ORTA — `scripts/ci_gate.py:371-378`**
Senaryo: G-2 `re.findall` ile TUM eslesmeleri bulup **son** eslesmeyi kullanir. Rapor govdesinde alintilanan eski bir verdict satiri (or. onceki turun `YUKSEK: 1 ...` metni) son satirdan once gecerse ve gercek verdict satiri `DÜŞÜK` gibi Turkce karakterle yazilirsa regex hic eslesmez → `vok=False` → FAIL (fail-closed, guvenli yon). Ters yon: builder raporun SONUNA json ile uyumlu bir satir ekleyip govdedeki gercek bulgu tablosunu degistirmeden kontrolu tatmin edebilir; kontrol "govde verdict satiri"nin raporun iddia ettigi tek kaynak oldugunu dogrulamaz. (UNVERIFIED — kosulmadi.)
Oneri: verdict satirini raporun son N satirinda ara; `DÜŞÜK`/`YÜKSEK` varyantlarini normalize et; bulgu tablosundaki satir sayisi ile verdict sayilarini capraz dogrula.

**D-1 — DUSUK — `scripts/ci_gate.py:441`**
Senaryo: `b"======="` oneki markdown setext basligi (`Baslik\n=======`) ile de eslesir; DECISION_LOG'a ileride setext baslik eklenirse gate yanlis kirmizi verir. (UNVERIFIED — kosulmadi.)
Oneri: `=======` icin tam-satir esitligi veya `^=======$` deseni kullan.

**D-2 — DUSUK — `scripts/ci_gate.py:439-443`**
Senaryo: Marker taramasi yalniz `DECISION_LOG.md` uzerinde; brief/rapor/allowlist gibi kapanis artefaktlarinda commit'lenmis marker kalintisi taranmiyor. (UNVERIFIED — kosulmadi.)
Oneri: taramayi degisen tum `*.md`/`*.json` kapanis yollarina genislet.

**D-3 — DUSUK — `scripts/ci_gate.py:255-258`**
Senaryo: G-1 yalniz `-review.json` ve `_INDEPENDENT_REVIEW.md` desenlerini korur; `qa_reports/D-NNN.json` (QA self-report) ve `D-NNN_REPORT.md` baska PR'da degistirilebilir. (UNVERIFIED — kosulmadi.)
Oneri: immutable kuralini `D-NNN.json` ve `D-NNN_REPORT.md` icin de uygula.

**D-4 — DUSUK — `superagent/03_briefs/D-236_allowlist.json:91`**
Senaryo: `"tests": []` hala bos; D-236'nin kendi verifier'i karar-bazli hicbir self-test kosmaz, yeni kural bos listeyi FAIL etmiyor (`ci_gate.py:436-441`). Onceki turdan ACIK, bu delta kapatmadi (beyanli). (UNVERIFIED — kosulmadi.)
Oneri: `tests` bos iken `unfrozen` icinde `tools/`/`scripts/` altinda `.py`/`.ps1` varsa FAIL.

**D-5 — DUSUK — `superagent/00_charter/DECISION_LOG.md` (D-236 satiri)**
Senaryo: Kapanis satiri "PR aday `f55504f...`" diyor, gercek HEAD 25a8a1f; kayit ile agac arasinda SHA sapmasi var (O-1'in kayit tarafi). (UNVERIFIED — kosulmadi.)
Oneri: satiri HEAD SHA'si ile guncelle veya "aday" ifadesini kaldirip `reviewed_sha` ile hizala.

## C) Sonuc

`YUKSEK: 0 ORTA: 3 DUSUK: 5`

Incelenen tam SHA: **25a8a1ff4c75d8d11459f5a30106eedd94f77640** (base: origin/master; onceki: f55504f79fba9d651560d9047e0b5483b59bcd07)

**Merge tavsiyesi: HAYIR (bu haliyle).** YUKSEK bulgu yok; G-1/G-2/G-3 mekanik olarak dogru yonde ve negatif testleri (G80-G83) mevcut. Ancak review kaydi `reviewed_sha=f55504f` ile PR'in son commit'ini (25a8a1f) kapsamiyor; `scripts/ci_gate.py` ve `D-236_BRIEF.md` review sonrasi degistigi icin `ci_gate.py:401-402` DELTA REVIEW ister ve gate kirmizi kalir. 25a8a1f uzerinde yeni bir delta review turu + `reviewed_sha`/DECISION_LOG SHA guncellemesi sonrasi merge edilebilir. O-2 (kendi review kaydinin append-only olmamasi) D-220 beyanli gap'in devami; kapanis icin D-237 adayidir.

## D) KANIT

komut: git diff --name-status f55504f79fba9d651560d9047e0b5483b59bcd07..25a8a1ff4c75d8d11459f5a30106eedd94f77640 | exit: 0
komut: git rev-parse HEAD && git log --oneline -3 | exit: 0
komut: sed -n '215,275p' scripts/ci_gate.py | exit: 0
komut: sed -n '330,400p' scripts/ci_gate.py | exit: 0
komut: sed -n '400,418p' scripts/ci_gate.py | exit: 0
komut: sha256sum superagent/03_briefs/D-236_INDEPENDENT_REVIEW.md | exit: 0
komut: grep -n "YUKSEK:\|report_sha256\|reviewed_sha\|\"yuksek\"\|\"orta\"\|\"dusuk\"" superagent/03_briefs/D-236_INDEPENDENT_REVIEW.md superagent/04_docs_memory_context/qa_reports/D-236-review.json | exit: 0
komut: grep -n "def closing" -A8 scripts/ci_gate.py | exit: 0
komut: grep -n "G80\|G81\|G82\|G83\|verdict" scripts/ci_gate.py | head -20 | exit: 0
komut: grep -n "append_only\|-review.json" scripts/ci_gate.py | head -20 | exit: 0
komut: grep -n "mark\|<<<<<<<" scripts/ci_gate.py | head -12 | exit: 0
komut: git merge-base --is-ancestor f55504f79fba9d651560d9047e0b5483b59bcd07 25a8a1ff4c75d8d11459f5a30106eedd94f77640 | exit: 0
komut: python3 scripts/ci_gate.py --self-test 2>&1 | tail -6 | exit: REDDEDILDI (sandbox: yalniz salt-okunur komut) — 94/94 iddiasi UNVERIFIED

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
