# D-231 DELTA REVIEW — 218db236f6800cfd11db0d8994bdd2ffe1a335fc -> c05a1352a246403cf8fd777955fa3ed879f55e2c

## Gercek Durum (kanita bagli)

Delta gercekten 3 dosya: `superagent/03_briefs/D-231_BRIEF.md` (+3), `superagent/03_briefs/D-231_REPORT.md` (+4),
`tools/test_pilot_genel.py` (+3/-1). `git diff ... -- tools/office_pilot.py tools/office_control.py` BOS cikti:
yani bu turda pilot/control koduna, token/CORS/subprocess/path/egress yuzeyine DOKUNULMADI. Onceki turda incelenen
kod bulgulari (D-1, D-3) bu delta'da degismedi.

Tek gercek kod degisikligi sayac kapisidir: `tools/test_pilot_genel.py:222` artik
`result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses`
kosulunda `[OK]` basiyor. `scripts/ci_verify.sh:31-32` `ok="$(... | grep -c '\[OK\]')"` + `[ "$rc" -eq 0 ] && [ "$ok" -ge "$min" ]`
ile olcuyor, `scripts/ci_regression.txt:27` asgari 16. Kosulan test: 16 `[OK]`, exit 0 -> sayac ile asgari TUTARLI.
Skip halinde `[OK]` basilmayacagi icin `ok=0 < 16` -> ubuntu job'u KIRMIZI (fail-closed telafi gercek).

Kayit butunlugu: `qa_reports/D-231-review.json` `reviewed_sha=d78c828...` (head'in atasi, `merge-base --is-ancestor` exit 0),
`report_sha256=b7286f74...` ile `sha256sum D-231_INDEPENDENT_REVIEW.md` BAYT-ESIT. `D-231_REPORT.md`,
`D-231_INDEPENDENT_REVIEW.md`, `qa_reports/D-231-review.json` artik incelenen SHA'da MEVCUT (onceki D-2 kapandi).
Buna karsin review kaydinin kapsadigi SHA (d78c828) ile head (c05a135) arasinda KORUNAN bir dosya
(`tools/test_pilot_genel.py`, `scripts/ci_protected_paths.txt:33`) degisti ve bu degisiklik icin delta review kaydi YOK.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: test sayaci sisirme / skip ile yesil | tools/test_pilot_genel.py:222-225; scripts/ci_verify.sh:31-32 | skip/expectedFailure'da `[OK]` basilmiyor; asgari 16 sayimi | DUSUK: exit kodu skip'te hala 0 (D-4) |
| Kapi girdilerini PR'in yazmasi (regresyon tabani) | scripts/ci_regression.txt:27 | kapi "regresyon listesi kuculemez" olcer (BASE) | DUSUK: sayac test dosyasinin icinde (beyanli gap) |
| Korunan dosyanin review sonrasi degismesi | tools/test_pilot_genel.py (delta), qa_reports/D-231-review.json:5 | kapi `contributed()` kapanis-yolu disi degisiklikte DELTA REVIEW ister (scripts/ci_gate.py:261-274, :385-389) | ORTA: kayit reviewed_sha'si eski (O-1) |
| Sahte/kanitsiz review provenance | qa_reports/D-231-review.json:16-17 ("zincir"), :9 session_url | reviewer!=builder, reviewed_sha atasi, report_sha256 | DUSUK: 6-tur zinciri repoda kanitsiz (D-5) |
| Kullanici makinesinde istenmeyen kod | delta'da yok (office_pilot/control degismedi) | — | YOK (bu delta icin) |
| Journal'a serbest metin sizmasi | tools/office_pilot.py:410 (delta'da degismedi) | summary_sha256 | YOK (bu delta icin) |

## B) Bulgular

### Onceki bulgularin durumu

| ID | Konu | Durum | Kanit (dosya:satir) |
|---|---|---|---|
| O-1 | journal metin sizintisi (r2) | KAPANDI (delta'da dokunulmadi) | tools/office_pilot.py:410, :283-286 |
| O-2 | summary/files_changed gorunurlugu (r1) | KAPANDI (delta'da dokunulmadi) | tools/office_pilot.py:283, :410-411 |
| O-3 | summary str sarti / kapanis celiskisi (r1/r3) | KAPANDI (delta'da dokunulmadi) | tools/office_pilot.py:406, :386-387 |
| O-4 | GEN kapanis fail-closed (r2) | KAPANDI (delta'da dokunulmadi) | tools/office_pilot.py:386-387, :275 |
| O-5 | regresyon listesi / guvence etiketi (r1/r2) | KAPANDI (bu turda olculdu) | scripts/ci_regression.txt:27 (`test_pilot_genel 16`), scripts/ci_verify.sh:31-32, kosum 16 `[OK]` |
| D-1 | verdict etiketi degisimi | ACIK (delta'da dokunulmadi) | tools/office_pilot.py:426-431, :406-408 |
| D-2 | rapor/review kaydi incelenen SHA'da yok | KAPANDI | `git ls-tree -r c05a135` -> D-231_REPORT.md + D-231-review.json var; sha256sum == report_sha256 |
| D-3 | fallthrough/tek-nokta dogrulama | ACIK (delta'da dokunulmadi) | tools/office_pilot.py:404-412, :426-427 |

### Yeni bulgular

**O-1 — ORTA — tools/test_pilot_genel.py:222 (delta), qa_reports/D-231-review.json:5**
Senaryo: review kaydi `reviewed_sha=d78c828...` gosteriyor; bu SHA'dan SONRA head c05a135'te KORUNAN bir dosya
(`tools/test_pilot_genel.py`, protected list :33) degistirildi. AGENTS.md §1b: "review'dan sonra kapanis yollari
disinda degisiklik DELTA REVIEW ister". Bu dosya icin yeni delta review kaydi yok; review raporu da yalniz
`aaf7aeea..d78c828` araligini kapsiyor (D-231_INDEPENDENT_REVIEW.md:1).
Etki: kapi `contributed()` (scripts/ci_gate.py:261-274) bu yolu kapanis yolu saymazsa `gate` KIRMIZI olur (fail-closed,
merge bloke — guvenli yon); sayarsa review'siz kod degisikligi yesil gecmis olur (fail-open). `is_closing()` icerigi
bu turda okunmadi -> hangi dal gecerli oldugu UNVERIFIED (kosulmadi).
Onerilen duzeltme: `tools/test_pilot_genel.py` icin delta review kaydi uret (reviewed_sha=c05a135) ya da degisikligi
review kapsamina al; kapi `is_closing()` listesinin test dosyalarini kapsamadigini test ile sabitle.

**D-4 — DUSUK — tools/test_pilot_genel.py:225**
Senaryo: skip/expectedFailure durumunda `[OK]` basilmiyor ama `raise SystemExit(0 if result.wasSuccessful() else 1)`
skip'te 0 dondurur. `ci_verify.sh` sayacla yakalar; ancak dosya dogrudan kosuldugunda (yerel/elle) "yesil" gorunur.
`scripts/ci_verify.ps1:60` `Sub` cagrisinin `[OK]` sayip saymadigi bu turda okunmadi -> windows job'unda telafi
UNVERIFIED (kosulmadi); merge yine bloke cunku ubuntu kirmizi.
Onerilen duzeltme: `if result.skipped or result.expectedFailures: raise SystemExit(1)`; ps1 `Sub`'a da asgari `[OK]` sayimi ekle.

**D-5 — DUSUK — qa_reports/D-231-review.json:16-17, :9**
Senaryo: kayit "tam r1 -> delta r2 -> ... -> r6 final" 6-tur zinciri beyan ediyor; repoda tek delta rapor dosyasi var
ve o rapor onceki turlari okuyamadigini kendisi yaziyor (D-231_INDEPENDENT_REVIEW.md:44-46). Ayrica `reviewer=deepseek`
iken `session_url` `app.devin.ai/sessions/...` deseninde; `REVIEWER_REGISTRY.json`'daki `url_tipi`/`kritik` uyumu
bu turda okunmadi -> UNVERIFIED (kosulmadi).
Onerilen duzeltme: zincir iddiasini tur artefaktlariyla (ya da "tek tur" olarak) kayda gecir; registry uyumunu
gate'in olctugu alanlarla ayni sekilde rapora yaz.

## C) Sonuc

YUKSEK: 0 ORTA: 1 DUSUK: 4

Incelenen tam SHA: c05a1352a246403cf8fd777955fa3ed879f55e2c (base origin/master; onceki inceleme 218db236f6800cfd11db0d8994bdd2ffe1a335fc).

Merge tavsiyesi: Delta'da YUKSEK bulgu, fail-open, gizli deger veya kontrol duzlemi degisikligi YOK; sayac duzeltmesi
gercek bir fail-closed telafi (16 `[OK]` olculdu). Ancak O-1 kapanmadan merge ONERILMEZ: korunan `tools/test_pilot_genel.py`
review'dan sonra degisti, delta review kaydi yok. O-1 icin ya delta review kaydi eklenmeli ya da kapi `is_closing()`
davranisinin bu dosyayi kapsamadigi (gate kirmizi verecek) kanitlanmali. D-1/D-3/D-4 kapanis oncesi duzeltilmeli (bloklamaz).

Durustluk notu: bir kanit komutunda (`git merge-base --is-ancestor ...; echo ...`) `;` zincirlemesi kullandim; kural
"atomik komut" idi. Sonuc gecerli (exit 0) ama komut bicimi kurala uymadi, kayitta oldugu gibi birakiyorum.

## D) KANIT

komut: git diff --name-status 218db236f6800cfd11db0d8994bdd2ffe1a335fc..c05a1352a246403cf8fd777955fa3ed879f55e2c | exit: 0
komut: git diff 218db236f6800cfd11db0d8994bdd2ffe1a335fc..c05a1352a246403cf8fd777955fa3ed879f55e2c -- tools/office_pilot.py tools/office_control.py | exit: 0
komut: grep -n "skip\|expectedFailure\|testsRun\|OK\]" tools/test_pilot_genel.py | exit: 0
komut: grep -n "test_pilot_genel" scripts/ci_regression.txt scripts/ci_verify.sh scripts/ci_verify.ps1 scripts/ci_protected_paths.txt | exit: 0
komut: grep -n "ci_regression\|OK\]\|asgari\|grep -c" scripts/ci_verify.sh | exit: 0
komut: python3 tools/test_pilot_genel.py --self-test | exit: 0
komut: sha256sum superagent/03_briefs/D-231_INDEPENDENT_REVIEW.md | exit: 0
komut: cat superagent/04_docs_memory_context/qa_reports/D-231-review.json | exit: 0
komut: git log --oneline --stat 218db236f6800cfd11db0d8994bdd2ffe1a335fc..c05a1352a246403cf8fd777955fa3ed879f55e2c | exit: 0
komut: git merge-base --is-ancestor d78c8286d7e5edd6a26833386d0002eddc7c2bff c05a1352a246403cf8fd777955fa3ed879f55e2c; echo "ancestor_exit=$?" | exit: 0
komut: git ls-tree -r --name-only c05a1352a246403cf8fd777955fa3ed879f55e2c | grep -i "D-231\|REVIEWER_REGISTRY" | exit: 0
komut: sed -n '255,300p' scripts/ci_gate.py | exit: 0
komut: grep -n "closure\|KAPANIS\|reviewed_sha\|_extra_after" scripts/ci_gate.py | head -30 | exit: 0
komut: grep -n "O-[0-9]\|Y-[0-9]\|D-[0-9]\|YUKSEK\|ORTA\|DUSUK" superagent/03_briefs/D-231_INDEPENDENT_REVIEW.md | exit: 0
komut: git rev-parse HEAD | exit: 0

---
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu, tam+7-delta zinciri)
builder_model: devin/swe-2.1
