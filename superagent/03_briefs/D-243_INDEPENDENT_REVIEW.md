# D-243 BAGIMSIZ GUVENLIK REVIEW — Gercek Durum (kanita bagli)

Incelenen commit: 8bd4fb8087c43fcee0eba10fc1386df485e6fba0 (HEAD, `git rev-parse HEAD` ile dogrulandi)
Base: origin/master · Kapsam: diff'teki 7 dosyanin tamami
Yontem: yalniz salt-okunur olcum; PR aciklamasi ve builder raporu iddia kaynagi olarak KULLANILMADI.

Ozet gercek durum (olculen):
- `tools/office_control.py` 695 satir (limit 700, pay 5) — `wc -l` ile olculdu.
- Uretim kodu (self_test disi tum govde) master ile AST-esdeger: NONSELFTEST_EQ True. Yani "uretim kodu davranisi degismedi" iddiasi MEKANIK olarak dogrulandi.
- Tam dosya AST'si FARKLI (AST_EQ False) — beklenen: C63 test blogu eklendi. Raporun "AST-dump BIREBIR esdeger" ifadesi tam dosya icin gecerli DEGIL; yalniz sikistirilan bicim blogu icin iddia edilmis, o alt kume ayri olculmedi (UNVERIFIED).
- `scripts/office_verifier_d243.ps1`, `office_verifier_d242.ps1`'in D-242→D-243 ikamesiyle BAYT-ESIT (IDENTICAL) — beyan edilen "d242 kopyasi" iddiasi dogru; `verifier_copy_check` (ci_verify.ps1:57-58) bunu CI'da ayrica zorluyor.
- `scripts/ci_regression.txt`: office_control 42 -> 43 (taban BUYUDU, kuculmedi).
- `superagent/00_charter/DECISION_LOG.md` icinde D-243 satiri YOK (grep bos) — allowlist'te unfrozen olarak listeli olmasina ragmen karar satiri bu PR'da yazilmamis.
- C63 testi gercek HTTP yuzeyini olcuyor: `ppilot` -> POST /pilot (office_control.py:543-545), izole journal `.d209-*` (546), `pilot.remote_master_sha` monkeypatch (549) + `fetch` stub PermissionError (550) => ag erisimi YOK, journal'a duz metin dusmez (submit_general yalniz sha256 yazar, office_pilot.py:527-556).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi olcmeden yesil verme (fail-open) | scripts/office_verifier_d243.ps1:60-66, 88-90 | frozen olcumu `ci_gate.py --frozen-only`'a delege; FROZEN_ERROR/exit!=0 -> FAIL; self-test "bos cikti + exit 0" artik FAIL (satir 88-90) | allowlist `tests: []` ise hic self-test kosmadan PASS (sablon kaynakli, asagida O-1) |
| Kapinin girdilerini PR'in yazmasi | D-243_allowlist.json:1-25, scripts/office_verifier_d243.ps1:1-121 | verifier sablon-turevi bayt-esit zorunlu (ci_verify.ps1:57-58); frozen listesi BASE'deki ci_gate.py'den | allowlist + test listesi PR'dan; beyanli CAPABILITY_GAP: ci_tanimi_pr_icinden (exposure ARTMIYOR) |
| Donmus dosyanin gorunmeden degismesi | scripts/ci_gate.py:558-576 (frozen_only), verifier:44-56 | `--no-renames`, harf duyarli, journal degisikligi ihlal, verify kaydi append-only | Yok (bu PR'da frozen=[] ve degisen yollar allowlist icinde) |
| Kullanici makinesinde istenmeyen kod / egress | tools/office_control.py:546-553 | test izole journal + monkeypatch + stub; `sync.enabled()` yolu PermissionError ile kesiliyor (office_pilot.py:560-566) | Test blogu uretim importlarini kullanir; monkeypatch global modul alanina yazilir, `finally` ile geri alinir (549-551) |
| Kayit butunlugu (verify/review/DECISION_LOG) | DECISION_LOG.md (D-243 satiri yok), qa_reports/D-243.json:1-12 | gate karar ID'sinin BASE'de kayitli OLMAMASINI ister; kapanis yollari append-only | Karar satiri kapanista eklenmezse izlenebilirlik kaybi (D-1) |
| Token/gizli deger sizmasi | tools/office_control.py:556-558 (C63 chk) | C63 yalniz task_id/server/sha256 deseni olcer; duz metin journal'a yazilmiyor | Gizlilik iddiasi bu testte OLCULMUYOR (D-3) |

## B) Bulgular

### Kapsam-disi mimari gozlemler (pre-existing, exposure ARTMIYOR — D-24x karar adayi)

O-1 · ORTA · scripts/office_verifier_d243.ps1:76-92 (sablon: d242 ile bayt-esit)
Senaryo: allowlist `tests` listesi bos birakilirsa `foreach($t in @($al.tests))` hic donmez; yalniz limit + frozen + journal SHA olculur ve `-DryRun` exit 0 (PASS) verir. Yani "self-test'ler kosuldu" garantisi allowlist'in kendi icerigine bagli.
Durum: d242 sablonunda da ayni (bu PR exposure'i artirmiyor, sablon bayt-esit kopya). D-24x aday: `tests` bos ise FAIL (fail-closed) kurali.
Onerilen duzeltme: `if(@($al.tests).Count -eq 0){ AddChk 'tests_nonempty' '>=1' '0' $false }`.

O-2 · ORTA · D-243_allowlist.json:1-25 + scripts/office_verifier_d243.ps1:1-121
Senaryo: kapinin test listesi, limitleri ve verifier'i PR'in kendi iceriginden gelir; workflow'a dokunmayan bir PR'da bunlari gevsetmek mekanik olarak yalniz CODEOWNERS/branch protection ile durur.
Durum: AGENTS.md'de beyanli [CAPABILITY_GAP: ci_tanimi_pr_icinden]; bu PR'da allowlist dar (tek test, limit 700) ve verifier sablon-esit — exposure azaltan yonde. D-24x aday: allowlist'in BASE'den okunmasi.

### PR kapsamli bulgular

D-1 · DUSUK · superagent/00_charter/DECISION_LOG.md (D-243 satiri yok; allowlist'te unfrozen)
Senaryo: karar ID'si defterde kayitli olmadan PR kapanirsa "hangi kararla hangi degisiklik" izi eksik kalir; sonraki turlar D-243'u defterde bulamaz.
Olcum: `grep -n "D-243" superagent/00_charter/DECISION_LOG.md` -> bos.
Onerilen duzeltme: kapanis commit'inde D-243 satirini deftere ekle (kapi BASE'de kayitli olmamasini istedigi icin bu satir PR'in kendi gate'ini kirmaz).

D-2 · DUSUK · superagent/03_briefs/D-243_REPORT.md:6
Senaryo: "12 satir birlestirme, AST-dump BIREBIR esdeger" ifadesi tam dosya icin dogru degil (olculen: AST_EQ False). Uretim kodu icin dogru olan ifade NONSELFTEST_EQ True'dur; rapor bu ayrimi yazmadigi icin iddia oldugundan genis okunuyor.
Onerilen duzeltme: raporu "self_test disi govde AST-esdeger; tam dosya AST'si C63 eklemesiyle farkli" seklinde daralt.

D-3 · DUSUK · tools/office_control.py:556-558
Senaryo: C63 chk yalniz `task_id`, `server`, `report` sha256 deseni ve bilinmeyen ID 404'unu olcuyor; kartin durumu (bu yolda ON_HOLD), `source_sha` ve "journal'da duz metin yok" kosulu olculmuyor. Rapor bunu durustce beyan ediyor (D-243_REPORT.md:19-21) ve gizlilik `tools/test_pilot_genel.py:58` icinde ayrica olculuyor — ancak o test bu PR'in allowlist `tests` listesinde YOK.
Onerilen duzeltme: C63'e `c63k.get("state")` ve `source_sha` deseni kontrolu ekle; ya da allowlist `tests`'e `test_pilot_genel` ekle.

D-4 · DUSUK · scripts/ci_regression.txt:1
Senaryo: taban 43, gercek OK sayisi 62 (rapor beyanli). Taban dusuk oldugu icin 19 testin sessizce kaybolmasi regresyon kapisindan gecerdi.
Durum: taban BUYUDU (42->43), yani bu PR exposure'i artirmiyor; tarihsel konservatif precedent.
Onerilen duzeltme: tabani gercek sayima yukseltme karari ayri D-24x olarak ele alinsin.

UNVERIFIED (kosulmadi): "62/62 OK exit=0" iddiasi — self-test kosusu bu oturumda engellendi (yalniz salt-okunur komut izni). Bu sayi CI kanitiyla dogrulanmalidir; T6 geregi PASS yalniz CI yesili ile ilan edilir.

## C) Sonuc

YUKSEK: 0 ORTA: 2 DUSUK: 4

Incelenen tam SHA: 8bd4fb8087c43fcee0eba10fc1386df485e6fba0
Merge tavsiyesi: YUKSEK bulgu yok; uretim kodu davranisinin degismedigi mekanik olarak dogrulandi (self_test disi govde AST-esdeger), verifier sablon-esit ve fail-closed, regresyon tabani buyudu. Kosullu onay: (a) CI'da uc job yesil olmali (ubuntu/windows/gate) ve `-DryRun` verifier PASS vermeli, (b) D-1 (DECISION_LOG satiri) kapanis commit'inde eklenmeli, (c) D-2 rapor ifadesi daraltilmali. O-1/O-2 kapsam-disi mimari gozlemdir, bu PR'i bloklamaz; D-24x karar adayi olarak kaydedilmeli.

## D) KANIT

komut: git rev-parse HEAD | exit: 0
komut: wc -l tools/office_control.py scripts/office_verifier_d243.ps1 scripts/ci_regression.txt | exit: 0
komut: grep -n "frozen-only\|--allowlist\|--base\|FROZEN_VIOLATIONS" scripts/ci_gate.py | exit: 0
komut: grep -n "def submit_general\|GENEL_SERIT\|def remote_master_sha\|fetch" tools/pilot.py | exit: 2
komut: grep -rn "import pilot\|from tools import pilot\|pilot\." tools/office_control.py | head -20 | exit: 0
komut: sed -n '540,585p' scripts/ci_gate.py | exit: 0
komut: diff <(sed 's/D-242/D-243/g' scripts/office_verifier_d242.ps1) scripts/office_verifier_d243.ps1 | exit: 2
komut: grep -n "verifier\|DryRun\|ci_regression\|ci_gate" scripts/ci_verify.ps1 | head -30 | exit: 0
komut: python3 -c "import re;a=open('scripts/office_verifier_d242.ps1',encoding='utf-8').read().replace('D-242','D-243');b=open('scripts/office_verifier_d243.ps1',encoding='utf-8').read();print('IDENTICAL' if a==b else 'DIFF');import difflib;print(''.join(list(difflib.unified_diff(a.splitlines(1),b.splitlines(1)))[:40]))" | exit: 0
komut: grep -n "def submit_general\|def remote_master_sha\|remote_master_sha\|def available\|GENEL_SERIT" tools/pilot.py | head -20 | exit: 2
komut: grep -rln "GENEL_SERIT" --include=*.py . | head | exit: 0
komut: grep -rn "def submit_general\|def remote_master_sha\|GENEL_SERIT =" --include=*.py . | head -20 | exit: 0
komut: sed -n '480,560p' tools/office_pilot.py | exit: 0
komut: grep -n "def api\|def available\|def journal_id\|def lookup" tools/office_pilot.py | head | exit: 0
komut: sed -n '560,600p' tools/office_pilot.py | exit: 0
komut: grep -n "ENV\|def journal" tools/office_pilot.py | head -20 | exit: 0
komut: sed -n '25,45p' tools/office_pilot.py | exit: 0
komut: grep -n "ENV\|environ" tools/office_pilot.py | head -20 | exit: 0
komut: python3 -c "import ast,subprocess;b=subprocess.run(['git','show','origin/master:tools/office_control.py'],capture_output=True,text=True).stdout;h=open('tools/office_control.py').read();print('AST_EQ',ast.dump(ast.parse(b))==ast.dump(ast.parse(h)))" | exit: 0
komut: sed -n '150,200p' tools/office_control.py | exit: 0
komut: grep -n "metin_journalda_yok\|def test_submit_metin" tools/test_pilot_genel.py | head | exit: 0
komut: python3 -c "import ast,subprocess;b=ast.parse(subprocess.run(['git','show','origin/master:tools/office_control.py'],capture_output=True,text=True).stdout);h=ast.parse(open('tools/office_control.py').read());f=lambda t:[n for n in t.body if not (isinstance(n,ast.FunctionDef) and n.name=='self_test')];print('NONSELFTEST_EQ',ast.dump(ast.Module(body=f(b),type_ignores=[]))==ast.dump(ast.Module(body=f(h),type_ignores=[])))" | exit: 0
komut: grep -n "D-243" superagent/00_charter/DECISION_LOG.md | head -5 | exit: 0
komut: grep -n "office_control\|pilot" scripts/ci_protected_paths.txt | exit: 0
komut: grep -n "def ppilot" -A 25 tools/office_control.py | exit: 0

Kosulmayan (kapi tarafindan reddedildi, kanit degildir): `python3 tools/office_control.py --self-test 2>&1 | tail -6` — salt-okunur komut kisiti nedeniyle calistirilmadi; bu yuzden "62/62 OK" iddiasi UNVERIFIED olarak isaretlendi.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
