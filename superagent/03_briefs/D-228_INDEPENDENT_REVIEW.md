# D-228 DELTA REVIEW — 45050a2f128f033dee498d0ed94ce64dbf5e1417

## Gercek Durum (kanita bagli)
Delta 5 dosya: scripts/ci_regression.txt, superagent/03_briefs/D-228_BRIEF.md, D-228_REPORT.md,
D-228_allowlist.json, tools/workflow_pin_check.py (git diff --name-status, exit=0). Onceki inceleme
commit'i 8ef25d2, yeni commit 45050a2 ("tur-3 fix"). Delta'da .github/workflows, scripts/ci_gate.py,
scripts/ci_verify.*, DECISION_LOG.md, verify/review kayitlari DEGISMEDI -> karar kapisi girdileri ve
kayit butunlugu bu turda dokunulmadi. Degisiklik yalniz statik lint modulu + dokuman/limit hizalamasi.
Olculen tek davranis: workflow_pin_check.violations() artik flow-style ve "uses :" varyantlarini yakaliyor
(fixture 3 ihlal), bos dizinde fail-closed donuyor; ancak tirnakli deger ve "@" icermeyen/docker://
referanslarinda fail-open DEVAM ediyor (olculdu: violations() -> []).

## A) Tehdit listesi
| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kayan/tag-pin action ile supply-chain (startup_failure + mutable ref) | .github/workflows/pilot_collect.yml (bu delta'da degismedi), tools/workflow_pin_check.py:10,24-30 | SHA-pin lint + ci_regression baglantisi (min 3) | Tirnakli deger ve "@"siz/docker:// ref'ler taranmiyor -> lint fail-open |
| Kapi girdisini PR'in kendisi yazmasi (korunan yol listesi) | scripts/ci_protected_paths.txt:33 (bu PR kendini ekliyor) | Kapi listeyi BASE daldan okur (AGENTS.md §1b) | Liste kucultmesi mekanik olarak olculmuyor (beyanli gap) |
| Regresyon listesinin kucultulmesi | scripts/ci_regression.txt:26 (2 -> 3) | Kapi "liste kuculemez" olcer | Min sayim, fixture olmayan "repo taramasi" [OK] satiriyla da karsilanabilir |
| Kayit sahteciligi (verify/review/DECISION_LOG) | delta'da ilgili dosya YOK | append-only + gate SHA/ozet kontrolu | Bu delta'da yeni risk yok |
| Kullanici makinesinde kod (token/subprocess/egress) | delta'da yok (yalniz stdlib lint) | - | Yok; workflow_pin_check ag/LLM/subprocess kullanmiyor (dosya:1-73) |
| Anim/determinizm | kapsam disi (delta'da anim kodu yok) | - | Uygulanamaz |

## B) Bulgular

### Onceki bulgularin durumu
- N-1 (regex fail-open) — KISMEN KAPANDI. tools/workflow_pin_check.py:10 yeni desen
  `uses\s*:\s*([\w./-]+@[^\s},#]+)`; flow-style ve "uses :" varyantlari artik yakalaniyor
  (fixture: 3 ihlal, olculdu). ANCAK: (a) `uses: "actions/checkout@v4"` gibi tirnakli deger deseni
  kaciriyor (desen `uses:` sonrasi bosluk+`"` gorunce eslesmiyor) — UNVERIFIED (kosulmadi, regex
  okumasindan cikarim); (b) eski surumdeki "refsiz uses:" dali TAMAMEN KALDIRILDI, bu yuzden
  `uses: actions/checkout` ve `uses: docker://alpine:3.8` artik hicbir ihlal uretmiyor
  (olculdu: violations() -> []). Yani kapsam bir sinifta kapandi, baska bir sinifta geriledi.
- N-2 (alt dizin / bos dizin) — KAPANDI. tools/workflow_pin_check.py:19 rglob, :20-21 bos dizin
  fail-closed; olcum: bos dizin -> 1 ihlal ("bos dizin").
- N-3 (brief kapsam celiskisi) — KAPANDI. D-228_BRIEF.md Kapsam bolumu allowlist ile birebir
  (5 dosya + verifier/kayit dosyalari) hizalanmis (diff, exit=0).
- N-4 (limitsiz unfrozen) — KAPANDI. D-228_allowlist.json limits: ci_regression.txt 40,
  ci_protected_paths.txt 60 eklendi.
- O-1 (onceki tur: regression kalici baglanti) — KAPANDI. scripts/ci_regression.txt:26
  `workflow_pin_check 3`; scripts/ci_verify.sh:30-34 bu listeyi okuyup `tools/<modul>.py --self-test`
  kosuyor (grep, exit=0) -> modul gercekten CI'da kosuyor.

### Yeni bulgular
- O-1 | ORTA | tools/workflow_pin_check.py:10,24-30
  Senaryo: Bir PR `.github/workflows/*.yml` icine `uses: "actions/checkout@v4"` (tirnakli) ya da
  `uses: docker://alpine:3.8` (mutable tag) yazar. Lint hicbir ihlal uretmez (olculen ikinci vaka:
  violations() -> []), yani "kalici statik kapi" bu siniflarda fail-open. Tirnakli varyant
  UNVERIFIED (kosulmadi). Etki: supply-chain lint'i sessizce yesil verir; merge kapisi
  (ci_gate.py) bu lint'e bagli olmadigi icin dogrudan kapi atlatma DEGIL, savunma derinligi kaybi.
  Oneri: YAML'i `yaml.safe_load` ile ayristirip `uses` anahtarlarini yapisal olarak topla (stdlib
  yok -> basit tirnak/bosluk normalizasyonu + `docker://` icin ayri kural ve acik beyan), ve
  "@"siz `uses:` icin "refsiz" ihlalini geri getir.
- O-2 | ORTA | scripts/ci_protected_paths.txt:33 (ve genel olarak liste dosyasi)
  Senaryo: Bu PR kendi modulunu korunan listeye ekliyor; kapi listeyi BASE'den okudugu icin etki
  merge sonrasi baslar (dogru tasarim). Kalan risk: sonraki bir PR korunan listeden satir SILEREK
  review zorunlulugunu dusurebilir; kapi yalniz regresyon listesi icin "kuculemez" olcuyor.
  Raporda [CAPABILITY_GAP: protected_list_superset] olarak BEYAN EDILMIS (dogru beyan), telafi
  gercek ama eksik. Oneri: korunan liste icin de min-satir/asgari-kume kontrolu (regresyon
  listesiyle ayni desen) — ayri karar, korunan dosya.
- D-1 | DUSUK | tools/workflow_pin_check.py:19
  Senaryo: `uses:` yalniz `.github/workflows` altinda taranmiyor; composite action tanimlari
  (`.github/actions/**/action.yml`) ve varsa diger workflow konumlari kapsam disi. Repoda boyle
  dizin olup olmadigi UNVERIFIED (kosulmadi). Oneri: tarama kokunu `.github/` yap, `action.yml|yaml`
  desenlerini de ekle.
- D-2 | DUSUK | tools/workflow_pin_check.py:17-18,62-68 + scripts/ci_regression.txt:26
  Senaryo: min=3 sayimi uc [OK] satirina dayaniyor; bunlardan biri fixture degil "repo taramasi:
  ihlal yok" satiri. Ayrica "dizin yok" fail-closed dali (:17-18) icin fixture testi YOK (yalniz
  bos dizin test ediliyor). Oneri: dizin-yok fixture'i ekle, min sayimi fixture [OK]'lerine ayir.
- D-3 | DUSUK | superagent/03_briefs/D-228_REPORT.md (Review tur-3 bolumu), D-228_BRIEF.md Kapsam
  Senaryo: "kalici statik kapi" ifadesi modulun gercek rolunu (ubuntu job'unda kosan self-test lint,
  merge kapisi degil) oldugundan guclu tanimliyor; O-1'deki fail-open ile birlikte okuyucuda
  yanlis guven olusturabilir. Oneri: "statik lint (kapi degil)" olarak duzelt.

## C) Sonuc
YUKSEK: 0 ORTA: 2 DUSUK: 3
Incelenen tam SHA: 45050a2f128f033dee498d0ed94ce64dbf5e1417 (base origin/master, onceki 8ef25d2b7655dfdde9745672da8cc9c52a8261f2)
Merge tavsiyesi: YUKSEK bulgu yok, kapi atlatma yok, kayit butunlugu bu delta'da dokunulmadi -> merge
edilebilir (karar kullanicinin, C-1). O-1 icin merge sonrasi ayri karar onerilir: tirnakli deger,
"@"siz ve `docker://` referanslarini kapsayan yapisal tarama; O-2 icin korunan liste asgari-kume
kontrolu. Bu iki ORTA bulgu savunma derinligi/lint kapsami olup mevcut merge kapisini fail-open
yapmiyor.

## D) KANIT
komut: git diff --name-status 8ef25d2b7655dfdde9745672da8cc9c52a8261f2..45050a2f128f033dee498d0ed94ce64dbf5e1417 | exit: 0
komut: git log --oneline -3 45050a2f128f033dee498d0ed94ce64dbf5e1417 | exit: 0
komut: cat -n tools/workflow_pin_check.py | exit: 0
komut: grep -n "regression\|workflow_pin\|tools/" scripts/ci_verify.sh | head -40 | exit: 0
komut: python3 -c "import tempfile,pathlib,sys;sys.path.insert(0,'tools');import workflow_pin_check as w;d=pathlib.Path(tempfile.mkdtemp());p=d/'.github/workflows';p.mkdir(parents=True);(p/'a.yml').write_text('uses: actions/checkout\nuses: docker://alpine:3.8\n');print(w.violations(d))" | exit: 0
komut: grep -n "tools/\|workflow_pin\|ci_regression" scripts/ci_protected_paths.txt | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu, tam+delta zinciri)
builder_model: devin/swe-2.1
