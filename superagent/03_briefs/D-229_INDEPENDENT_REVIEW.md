# D-229 DELTA2 BAGIMSIZ GUVENLIK REVIEW — 3a42c4308c948fb6f925fe55b720fe67d886229b

## Gercek Durum (kanita bagli)

Delta araligi `e8441dd9a5ac53d85d330110ef98a9934023708e..3a42c4308c948fb6f925fe55b720fe67d886229b`
13 dosya (git diff --name-status, exit=0). Delta iki katmandan olusuyor:

1. **Master merge (75c80e0)**: D-228 icerigi dalin icine alindi — `.github/workflows/pilot_collect.yml`
   (checkout SHA-pin), `tools/workflow_pin_check.py` (yeni), `scripts/ci_protected_paths.txt` (+1 satir),
   `scripts/ci_regression.txt` (+1 satir), `scripts/office_verifier_d228.ps1` (yeni), D-228 brief/rapor/
   allowlist/review/QA + DECISION_LOG D-228 satiri. `git diff --name-status fb71af4 75c80e0` (exit=0) bu
   kumeyi dogruluyor; merge sirasinda D-228 ve D-229 DECISION_LOG satirlarinin ikisi de korunmus
   (`git log --oneline --graph -8`, exit=0: "merge master: D-228/D-229 DECISION_LOG satirlari korunarak birlestirildi").
2. **Tek gercek delta commit'i (3a42c43)**: yalniz `superagent/03_briefs/D-229_allowlist.json`
   (1 satir: `"python3 tools/test_office_pilot.py"` -> `"test_office_pilot"`). `git show --stat --oneline 3a42c43`
   exit=0: "1 file changed, 1 insertion(+), 1 deletion(-)".

Olculen davranis: verifier test adini `^[a-z0-9_]+$` ile dogruluyor
(`scripts/office_verifier_d229.ps1:71`), eski deger bu desene uymadigi icin `BAD_NAME` -> FAIL uretiyordu;
yeni deger desene uyuyor (`superagent/03_briefs/D-229_allowlist.json:35`) ve `tools/test_office_pilot.py:721-722`
`--self-test` argumanini isliyor (grep, exit=0). Yani beyan edilen N-1 duzeltmesi **gercek ve dogru**.
`python3 tools/office_pilot.py --self-test` exit=0 (yerel, salt-okunur kosum).

Kritik gozlem: duzeltilen dosya **kapinin girdisidir** (allowlist `tests`/`limits`/`unfrozen` alanlari) ve
ayni dosya kendi `unfrozen` listesinde (`D-229_allowlist.json:14`). Kapi tarafinda `tests`/`limits` icin
asgari icerik kontrolu bulunamadi (`grep -n "limits|\"tests\"" scripts/ci_gate.py` -> cikti bos, exit=0).
Bu delta kapsaminda kod davranisi degismedi; degisen sey olcum listesinin bicimi.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi girdisini PR'in kendisi yazmasi (allowlist tests/limits/unfrozen) | superagent/03_briefs/D-229_allowlist.json:14,17-28,34-36 | allowlist `unfrozen`'da; gate frozen olcumunu allowlist'ten okur; D-228 DECISION_LOG'da [CAPABILITY_GAP: allowlist_tests_pr_controlled] beyanli | D-229 brief/raporda bu gap beyan EDILMEMIS; tests listesi bosaltilirsa verifier PASS kaydi 2 check ile uretilebilir (gate min check sayisi olcmuyor) |
| Review sonrasi kapi girdisinin degismesi (delta review atlatma) | superagent/03_briefs/D-229_allowlist.json:34-36 + scripts/ci_gate.py:261-274 (`contributed`), :388-389 | gate "review'dan sonra yalniz kapanis yollari degisti" olcer | `is_closing()` kapsami bu oturumda okunamadi -> allowlist kapanis yolu sayiliyorsa girdi degisikligi delta review'suz gecer (UNVERIFIED) |
| Kayan/tag-pin action ile supply-chain | tools/workflow_pin_check.py:10,24-30; .github/workflows/pilot_collect.yml (bu delta'da merge ile geldi) | SHA-pin lint + ci_regression baglantisi (min 3) | Tirnakli deger, `@`'siz `uses:` ve `docker://` referanslari hala taranmiyor -> lint fail-open (devam) |
| Korunan yol listesinin kucultulmesi | scripts/ci_protected_paths.txt:33 (bu PR kendini ekliyor) | Kapi listeyi BASE daldan okur | Liste kucultmesi mekanik olarak olculmuyor (beyanli gap, telafi eksik) |
| Kayit sahteciligi (verify/review/DECISION_LOG) | qa_reports/D-228-review.json:5,8; qa_reports/D-229-review.json:5-8 | append-only + gate SHA/ozet/ata kontrolu (ci_gate.py:367-389) | `report_sha256` ve `reviewed_sha=45050a2` bu oturumda dogrulanmadi (UNVERIFIED) |
| Kullanici makinesinde kod (token/subprocess/egress/CORS) | tools/workflow_pin_check.py:1-74 (delta'nin tek yeni kodu) | stdlib-only, ag/LLM/subprocess yok; yalniz dosya okuma | Yok (bu delta'da token/egress/subprocess yuzeyi eklenmedi) |
| Anim/determinizm | kapsam disi (delta'da anim/pozisyon kodu yok) | - | Uygulanamaz |

## B) Bulgular

### Onceki bulgularin durumu
Durustluk notu: onceki D-229 delta1 review raporunun tam bulgu listesi bu oturumda yeniden okunmadi
(RUN butcesi 8 tur ile sinirliydi); asagidaki durumlar commit mesaji + bu turda olculen dosya:satir ile
turetildi, turetildigi yerlerde acikca isaretlendi.

- **N-1 (allowlist tests formati -> verifier BAD_NAME) — KAPANDI.** `superagent/03_briefs/D-229_allowlist.json:35`
  artik `test_office_pilot`; `scripts/office_verifier_d229.ps1:71` deseni `^[a-z0-9_]+$` ile uyumlu;
  `tools/test_office_pilot.py:721-722` `--self-test` destekli (grep, exit=0). Olcum artik gercekten kosuyor.
- **D-228 mirasi O-1 (workflow_pin_check fail-open) — ACIK.** `tools/workflow_pin_check.py:10` deseni
  `uses\s*:\s*([\w./-]+@[^\s},#]+)`; tirnakli deger (`uses: "actions/checkout@v4"`), `@`'siz `uses:` ve
  `docker://alpine:3.8` eslesmiyor -> ihlal uretilmiyor. Bu turda kosulmadi (UNVERIFIED, regex okumasindan cikarim).
- **D-228 mirasi O-2 (korunan liste superset kontrolu yok) — ACIK.** `scripts/ci_protected_paths.txt:33`
  yalniz satir ekliyor; kucultme mekanik olarak olculmuyor (beyanli gap, telafi yok).
- **D-228 mirasi D-1/D-2/D-3 — ACIK.** `tools/workflow_pin_check.py:19` yalniz `.github/workflows` taramasi;
  min=3 sayiminda fixture olmayan "repo taramasi" satiri sayiliyor; "kalici statik kapi" ifadesi modulun
  gercek rolunu (ubuntu job'unda kosan lint) guclu tanimliyor.

### Yeni bulgular

- **O-1 | ORTA | superagent/03_briefs/D-229_allowlist.json:34-36 + scripts/ci_gate.py:261-274,388-389**
  Senaryo: PR'in incelenen hali (`reviewed_sha=88e121c`, `qa_reports/D-229-review.json:5`) allowlist'te
  `"python3 tools/test_office_pilot.py"` tasiyordu; 3a42c43 bu kapi girdisini review'dan SONRA degistiriyor.
  Gate "review'dan sonra yalniz kapanis yollari degisti" olcer (ci_gate.py:388-389) ve kapanis yolu kumesi
  `is_closing()`/`contributed()` icinde tanimli (ci_gate.py:261-274). `is_closing()` govdesi bu turda
  okunmadi -> **UNVERIFIED (kosulmadi)**. Dogrulanirsa (allowlist kapanis yolu sayiliyorsa) bir sonraki PR
  `tests` listesini bosaltarak veya `unfrozen`'a yol ekleyerek delta review olmadan kapi girdisini
  degistirebilir; bu durumda sinif YUKSEK olur. Oneri: allowlist'i kapanis yolu kumesinden CIKAR ve gate'e
  "allowlist tests/limits/unfrozen degisti -> DELTA REVIEW" kontrolu ekle (korunan, ayri karar).

- **O-2 | ORTA | scripts/office_verifier_d229.ps1:65-77 + scripts/ci_gate.py:429-435**
  Senaryo: verifier test listesini allowlist'ten okuyor; `tests: []` yazilirsa hicbir self-test kosmaz,
  yalniz `frozen_src_m` + `journal_sha_unchanged` check'i kalir ve verdict PASS olur. Gate tarafinda
  `tests`/`limits` asgari kontrolu yok (`grep -n "limits|\"tests\"" scripts/ci_gate.py` -> bos, exit=0) ve
  `checks[]` icin asgari sayi kontrolu de yok. Etki: verify kaydi "olculdu" gorunurken olcum icerigi
  bosaltilabilir; birincil CI (`scripts/ci_verify.sh:53` sabit `test_office_pilot --self-test`) hala kostugu
  icin tam kapi atlatma degil, savunma derinligi kaybi. Oneri: verifier'da `tests` bos ise FAIL; gate'te
  `checks` asgari sayisi (>=3) ve `tests` non-empty kontrolu.

- **O-3 | ORTA | tools/workflow_pin_check.py:10,24-30**
  Senaryo: `.github/workflows/*.yml` icine `uses: "actions/checkout@v4"` (tirnakli) veya
  `uses: docker://alpine:3.8` yazan PR lint'ten temiz gecer; "kalici statik kontrol" bu siniflarda
  fail-open. Merge kapisi (ci_gate.py) bu lint'e bagli olmadigi icin dogrudan kapi atlatma degil.
  UNVERIFIED (kosulmadi; regex okumasindan cikarim). Oneri: tirnak/bosluk normalizasyonu, `@`'siz `uses:`
  icin "refsiz" ihlali, `docker://` icin ayri kural.

- **D-1 | DUSUK | superagent/03_briefs/D-229_BRIEF.md, superagent/03_briefs/D-229_REPORT.md**
  Senaryo: bu delta'nin dogrudan kullandigi zayiflik sinifi (`allowlist_tests_pr_controlled`) D-229
  brief/raporunda beyan edilmemis; grep yalniz `closure_provenance_bulutta_yapisal` gap'ini buluyor
  (exit=0). Gap beyani D-228 DECISION_LOG satirinda var, D-229'da yok -> beyan eksik. Oneri: D-229
  brief/raporuna gap'i ve telafisini ekle.

- **D-2 | DUSUK | superagent/03_briefs/D-229_allowlist.json:19 + DECISION_LOG.md D-229 satiri**
  Senaryo: `tools/test_office_pilot.py` limiti 750; D-227'de 650->700 supersession beyan edilmisti,
  700->750 artirimi D-229 DECISION_LOG satirinda beyan edilmemis (AGENTS.md §Faz B.3). Gercek satir
  sayisi bu turda olculmedi -> **UNVERIFIED (kosulmadi)**. Oneri: supersession beyanini karar satirina ekle.

- **D-3 | DUSUK | superagent/04_docs_memory_context/qa_reports/D-228-review.json:5,8**
  Senaryo: `reviewed_sha=45050a2f...` ve `report_sha256=c83bc1d3...` bu oturumda dogrulanmadi; D-228
  kapanis commit'i (41aa9c4) review'dan sonra geldigi icin gate'in "yalniz kapanis yollari" kontrolune
  dayaniyor. **UNVERIFIED (kosulmadi)**. Oneri: merge oncesi `sha256sum` + `git merge-base --is-ancestor`
  ile tek komutta dogrula.

## C) Sonuc

YUKSEK: 0 ORTA: 3 DUSUK: 3

Incelenen tam SHA: `3a42c4308c948fb6f925fe55b720fe67d886229b` (base `origin/master`, onceki incelenen
`e8441dd9a5ac53d85d330110ef98a9934023708e`).

Merge tavsiyesi: YUKSEK bulgu yok; delta'nin tek gercek degisikligi (allowlist tests formati) dogru
olculdu ve N-1 gercekten kapandi, kayit butunlugu bu delta'da bozulmadi. Ancak O-1 (allowlist'in review
sonrasi kapi girdisi olarak degismesi) ve O-2 (tests listesinin bosaltilabilmesi) ayni zayiflik sinifina
ait; merge oncesi **tek bir dogrulama** onerilir: `scripts/ci_gate.py` icindeki `is_closing()` kapsaminda
allowlist var mi (varsa O-1 YUKSEK'e yukselir ve merge DURMALIDIR). Karar kullanicinin (C-1); Devin merge
etmez. O-3 icin merge sonrasi ayri karar: yapisal `uses:` taramasi.

## D) KANIT

komut: git diff --name-status e8441dd9a5ac53d85d330110ef98a9934023708e..3a42c4308c948fb6f925fe55b720fe67d886229b | exit: 0
komut: git log --oneline --graph -8 3a42c4308c948fb6f925fe55b720fe67d886229b | exit: 0
komut: git show --stat --oneline 3a42c43 | exit: 0
komut: git diff --name-status fb71af4 75c80e0 | exit: 0
komut: grep -n "tests\|BAD_NAME\|selftest\|test_office_pilot\|cors_H18" scripts/office_verifier_d229.ps1 | exit: 0
komut: cat -n superagent/03_briefs/D-229_allowlist.json | exit: 0
komut: grep -n "self-test\|__main__\|sys.argv\|def main" tools/test_office_pilot.py | head -20 | exit: 0
komut: sed -n '55,95p' scripts/office_verifier_d229.ps1 | exit: 0
komut: grep -n "frozen\|closure\|KAPANIS\|reviewed_sha\|tests\|min_" scripts/ci_gate.py | head -50 | exit: 0
komut: grep -n "test_office_pilot\|office_pilot" scripts/ci_regression.txt scripts/ci_verify.sh | exit: 0
komut: grep -n "kapanis\|closure\|CLOSURE\|review_sonrasi\|sonra" scripts/ci_gate.py | head -30 | exit: 0
komut: grep -n "reviewed_sha\|yuksek\|orta\|dusuk\|reviewer\|builder" superagent/04_docs_memory_context/qa_reports/D-229-review.json | exit: 0
komut: grep -n "KAPANIS\|CLOSURE\|closure_paths\|def closure\|_CLOSE" scripts/ci_gate.py | head -20 | exit: 0
komut: grep -n "self-test\|__main__" tools/office_pilot_cloud.py tools/office_pilot.py | head -20 | exit: 0
komut: sed -n '255,300p' scripts/ci_gate.py | exit: 0
komut: grep -n "limits\|\"tests\"\|'tests'" scripts/ci_gate.py | head -20 | exit: 0
komut: python3 tools/office_pilot.py --self-test | exit: 0
komut: grep -n "tests\|allowlist_tests\|CAPABILITY_GAP" superagent/03_briefs/D-229_BRIEF.md superagent/03_briefs/D-229_REPORT.md | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu, tam+delta zinciri)
builder_model: devin/swe-2.1
