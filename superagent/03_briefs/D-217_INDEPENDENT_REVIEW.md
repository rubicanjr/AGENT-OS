# D-217 DELTA REVIEW (1709126 → 14dae21) — Bagimsiz Guvenlik Incelemesi

## Gercek Durum (kanita bagli)

Incelenen commit: `14dae21264a24c3be5557c13f6fecfa698abd760`. Base: `7c0cf054cc20379698484a3ea57bcf10bc0dafc8`. Onceki inceleme: `1709126fc33bcab937f20b7cd09b0215d8d90678`.

**Olcum 1 — delta'nin buyuk kismi PR'in katkisi DEGIL.** `git diff --stat 1709126..14dae21` 46 dosya / 3361 ekleme gosteriyor; ancak `git diff --stat 7c0cf05..14dae21` yalniz **13 dosya / 880 ekleme** gosteriyor ve bu kume onceki turdaki D-217 katkisiyla birebir ayni. Aradaki 33 dosya (`office3d/**`, `tools/agent_packager.py`, `D-213/216/220/222_*`, `ROLE_SEPARATION.md`, `REVIEW_BRIEF_TEMPLATE.md`, `ci_regression.txt`'nin `agent_packager` satiri) **master merge'i** ile gelmis ve base'de zaten var: `git show 7c0cf05:tools/agent_packager.py | grep -c matches_release` → **3** (yani `matches_release` base'de mevcut). Bu delta'da PR'in kendi katkisi yalnizca **kapanis kayitlari** (review.json, REPORT.md, DECISION_LOG) ve `ci_protected_paths.txt`'e 3 satirdir.

**Olcum 2 — `1709126` base'in atasi degil.** `git merge-base --is-ancestor 1709126 7c0cf05` → **NO**. Bu yuzden `ci_gate.contributed()` (ci_gate.py:261-278) master-merge yollarini "base ilerlemesi" sayip atlar (G44 vakasi) ve gate'in DELTA REVIEW vermemesi beklenir. Bu davranisi **kosamadim** (`ci_gate.py --self-test` iki kez REDDEDILDI) → UNVERIFIED.

**Olcum 3 — review kaydi yerinde yeniden yazildi.** `reviewed_sha 492e31a→1709126`, `orta 2→4`, `dusuk 3→9`, `report_sha256 0e6718…→11434d…`. Yeni `report_sha256`, commit'li raporun gercek SHA256'si ile **esit** (`sha256sum` → `11434da93cf5204771f4072a493546de9cb6cffc49cfbd033b90eeef8605548a`); rapor `reviewed_sha`'yi **3 kez** metin olarak iceriyor. Yeni kayit kendi icinde tutarli; ancak **eski kayit (492e31a turu) repodan silindi** — geri donusumsuz.

**Olcum 4 — D-222 artefakt seti eksik.** `superagent/03_briefs/D-222_BRIEF.md` ve `D-222_INDEPENDENT_REVIEW.md` var; `D-222_allowlist.json` **YOK** (`cat` → No such file) ve `qa_reports/D-222-review.json` **YOK** (`ls qa_reports | grep D-22[02]` → yalniz D-220). Brief bunu beyan ediyor ("Bu PR'da kod yok. Uygulama turunda izin listesi ayrıca yazılır"), yani gizli degil — ama D-222 brief'i bu PR'in allowlist'i disinda bir dosyadir ve `superagent/00_charter/**` korunan yoldur.

---

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: gate kodu/listesi PR'dan gelir | `.github/workflows/verify.yml`, `scripts/ci_gate.py` | Kapi ayri `gate` job'unda; kod+liste base'den okunur (ci_gate.py:448-451) | Workflow'u degistiren PR'i yalniz CODEOWNERS durdurur; branch protection yok → [CAPABILITY_GAP: branch_protection_yok] |
| Korunan yol listesinin sessizce kucultulmesi | `scripts/ci_protected_paths.txt:13-15` | Liste base'den okunur; `scripts/**` korunur | `ci_gate.py` self-test `must[]` bu 3 yolu icermiyor → silinirse hicbir test kirilmaz (O-3) |
| Review kaydinin sahte/yeniden yazilmasi | `qa_reports/D-217-review.json:3-11` | `report_sha256` + `reviewed_sha` + `reviewer != builder` olculur (ci_gate.py:365-389) | `closing()` (ci_gate.py:209-215) review.json'i kapanis yolu sayar; `append_only()` yalniz `*-verify.jsonl` icin kosar (ci_gate.py:246-252) → **review gecmisi append-only degil** (O-5) |
| Kayit kokeni (reviewer gercekten bagimsiz mi) | `qa_reports/D-217-review.json:8-13` | Beyan + operator merge karari | Mekanik kanit yok → [CAPABILITY_GAP: review_provenance]; D-220 ile kabul edilmis |
| `session_url` desen kontrolu | `qa_reports/D-217-review.json:9` (`""`) | AGENTS.md §1b kosul 4 `url_tipi` deseni ister | Bos deger: gate reddediyorsa merge bloke, reddetmiyorsa provenance beyana iner (O-6, UNVERIFIED) |
| Kullanici makinesinde kod: token/egress | `office3d/office3d_console.js`, `office3d/office3d_tasks.js` | Token modul belleginde; `credentials:"omit"`, `redirect:"error"`, yalniz 127.0.0.1 | Bu delta'da PR katkisi degil (master merge); yeniden incelenmedi |
| Journal butunlugu | `office_events.jsonl` | `frozen_violations` journal'i PR'da reddeder (ci_gate.py:246-248) | Bu delta'da journal'a dokunulmadi (base..head'de yok) |
| Gelecek kapi: onay kontrolu bootstrap'i | `D-222_BRIEF.md` (TASARIM 2 / O-5) | Brief'te acikca beyan: dosya base'de yokken `check_approval` uygulanmaz | Bir kerelik fail-open penceresi; beyan var, mekanik kilit yok (D-14) |

---

## B) Bulgular

### Onceki bulgularin durumu

| ID | Onceki bulgu | Durum | Kanit |
|---|---|---|---|
| **O-1** | Review kaydi HEAD'i kapsamiyor (`reviewed_sha=492e31a`), sonrasinda 4 kapanis-disi yol degisti → DELTA REVIEW gerekli | **KAPANDI** | `qa_reports/D-217-review.json:3` artik `1709126`; `report_sha256` = commit'li raporun SHA256'si (olculdu, esit); `1709126..14dae21` farki master-merge (base ilerlemesi, `contributed()` atlar) + kapanis yollari. Gate'in fiilen yesil oldugu UNVERIFIED (self-test kosulamadi) |
| **O-2** | `D-217_REPORT.md` 107 satir > limit 100 → verifier deterministik kirmizi | **KAPANDI** | `wc -l` → **100**; allowlist limits `D-217_REPORT.md: 100` → `n <= lim` saglanir. Pay birakilmadi (bkz. D-12) |
| **O-3** | `ci_protected_paths.txt`'e eklenen 3 yol `ci_gate.py` self-test `must[]`'ta yok | **ACIK** | `git diff --name-only 1709126..14dae21 -- scripts/ci_gate.py` → **bos** (kapi bu PR'da degismedi); liste +3 satir korunuyor ama test kilidi yok |
| **O-4** | `test_agent_runner` kalici regresyon tabaninda yok | **ACIK** | `grep -n test_agent_runner scripts/ci_regression.txt` → **exit=1** (eslesme yok). Onarim/fallback entegrasyonunun tek testi hala taban disi |
| **D-1..D-9** | Onceki turun dusuk bulgu seti | **KAPANDI (kanit yok) / ACIK** | Bu delta'da o bulgulara yonelik duzeltme dosyasi degismedi (PR katkisi yalniz kapanis kayitlari). D-3 = O-4 ile ayni → ACIK |

### Yeni bulgular

**O-5 · ORTA · `superagent/04_docs_memory_context/qa_reports/D-217-review.json:3-11`**
Senaryo: Review kaydi yerinde yeniden yazildi — `reviewed_sha` 492e31a→1709126, `orta` 2→4, `dusuk` 3→9, `report_sha256` 0e6718…→11434d…. `ci_gate.closing()` (ci_gate.py:209-215) `D-NNN-review.json`'i kapanis yolu sayar; `frozen_violations()` `append_only()`'yi yalniz `*-verify.jsonl` icin kosar (ci_gate.py:246-252). Sonuc: **review kaydinin gecmisi append-only degil**; bir sonraki tur onceki turun bulgu sayilarini ve `reviewed_sha`'sini iz birakmadan degistirebilir. AGENTS.md §1b'deki "kayit, bagimsiz inceleyici oturumunun bayt degismemis ciktisidir" iddiasi bu yuzeyde **denetlenemez** — eski kayit artik repoda yok. Bu turda yeni kayit kendi icinde tutarli oldugu icin sahtecilik kaniti YOK; bulgu mekanizma eksikligidir.
Onerilen duzeltme: review kaydini da `-verify.jsonl` gibi append-only olc (`D-NNN-review.jsonl` + son kayit gecerli) ya da `closing()`'den cikarip "review'dan sonra review.json degisti → DELTA REVIEW" kuralina bagla. Ayri karar; `ci_gate.py` bu PR'in allowlist'inde degil.

**O-6 · ORTA · `qa_reports/D-217-review.json:9` (`"session_url": ""`)**
Senaryo: `reviewer=deepseek` D-218 ile `kritik: true` deftere eklendi; AGENTS.md §1b kosul 4 `session_url`'in reviewer kimliginin `url_tipi` deseninde olmasini sart kosar. Kayitta `session_url` **bos**; oturum yalniz `dsh_session` alaninda (`:13`). Iki olasilik: (a) gate bos `session_url`'i reddeder → PR yesil olamaz (fail-closed, zararsiz ama merge bloke); (b) gate deepseek icin `session_url` deseni uygulamiyor → provenance kontrolu beyana iner (fail-open). Hangisi oldugu **UNVERIFIED (kosulmadi)** — `ci_gate.py --self-test` iki kez REDDEDILDI, `gh`/ag yok.
Onerilen duzeltme: `session_url`'i doldur ya da gate'in deepseek icin `dsh_session` desenini olctugunu negatif testle (bos/yanlis desen → FAIL) kanitla.

**D-10 · DUSUK · `superagent/00_charter/DECISION_LOG.md` (D-217 satirlari)**
Ayni karar icin iki satir: ilk tur (`492e31a`, orta 2/dusuk 3, `CLOSED_WITH_GAPS`) ve delta-3 hizalama (`1709126`, orta 4/dusuk 9). Hizalama satiri eklendi ama eski satir "CLOSED_WITH_GAPS" olarak duruyor; iki satir ayni karar icin farkli bulgu sayisi bildiriyor. Okuyucu hangi kaydin gecerli oldugunu yalniz `reviewed_sha`'dan cikarabilir.
Oneri: eski satira "supersede: delta-3 satirina bak" isareti (append-only bozulmadan).

**D-11 · DUSUK · commit `6a5d414`**
`Merge remote-tracking branch 'origin/d-217-structured-output' into d-217-structured-output` — ayni adli dalin kendi uzak izleme daliyla merge'u. Bu, uzak dalin gecmisinin degistigine (force-push/rebase) isaret edebilir; AGENTS.md §1b'de "gecmis yeniden yazma / force push" bir DURMA kosuludur. Neden oldugu **UNVERIFIED (kosulmadi)**; merge sonucu base ile ayni oldugu icin kod butunlugu etkilenmemis.
Oneri: dal gecmisi olayini ledger'a yaz; ayni desen tekrarlarsa durma kosulu uygula.

**D-12 · DUSUK · `superagent/03_briefs/D-217_REPORT.md` (100 satir / limit 100)**
O-2 tam sinirda kapandi; INC-06 "PAY BIRAK" kurali ihlal edildi (pay = 0). Bir sonraki satir eklemesi verifier'i deterministik kirmiziya cevirir.
Oneri: raporu ~90 satira sikistir.

**D-13 · DUSUK · `superagent/03_briefs/D-217_REPORT.md` olcum satirlari**
Raporun "DRYRUN PASS checks 13" gibi olcum satirlari yeni HEAD'de **UNVERIFIED (kosulmadi)** — verifier PowerShell'dir, Linux'ta kosulmaz; `ci_gate.py --self-test` de reddedildi. Raporun iddialari bu turda yeniden olculemedi.
Oneri: rapor olcum satirlarina kosulan SHA'yi yaz.

**D-14 · DUSUK · `superagent/03_briefs/D-222_BRIEF.md` (TASARIM 2 / O-5)**
Gelecek onay kapisi icin beyan edilen bootstrap: "`OPERATORS.json` base'de ilk kez yokken `check_approval` bu turda uygulanmaz". Bu, kapi devreye girerken **bir kerelik fail-open penceresi** birakir; brief bunu acikca beyan ediyor (gizli degil) ama mekanik kilit (ornegin "dosya yoksa gate FAIL, bootstrap yalniz operator etiketiyle") tanimlanmamis.
Oneri: bootstrap'i ayri bir `--bootstrap-approval` bayragina bagla; bayrak yoksa fail-closed.

---

## C) Sonuc

`YUKSEK: 0 ORTA: 4 DUSUK: 5`

Incelenen tam SHA: `14dae21264a24c3be5557c13f6fecfa698abd760` (base `7c0cf054cc20379698484a3ea57bcf10bc0dafc8`).

**Merge tavsiyesi: KOSULLU — su an merge ETME.**
- YUKSEK bulgu yok; O-1 ve O-2 kapandi, PR'in kendi katkisi 13 dosya/880 satir ve onceki turdaki kume ile ayni.
- Ancak **O-6** merge oncesi netlestirilmeli: `session_url` bos oldugu icin gate'in fail-open mi fail-closed mu davrandigi bilinmiyor; fail-open ise korunan yolda provenance kontrolu fiilen beyana inmis olur. Bu, merge kararini dogrudan etkiler.
- **O-5** kayit butunlugu mekanizma eksikligidir; D-222 kapsamina alinip ayri kararla kapatilabilir (bu PR'i bloke etmesi sart degil, ama operator bilerek kabul etmeli).
- **O-3** ve **O-4** onceki turdan devralinan, kucuk ve mekanik duzeltmeler; ayri bir kucuk PR'da kapatilmasi yeterli.
- Kosul: O-6 netlesir + operator O-5'i yazili kabul ederse, `gate`/`ubuntu`/`windows` uc job yesil oldugu **olculdugunde** merge edilebilir. CI sonucunu bu incelemede goremedim (ag/`gh` yok) → UNVERIFIED.

---

## D) KANIT

komut: `git -C /home/ubuntu/repos/agent-os-vm log --oneline -3 14dae21264a24c3be5557c13f6fecfa698abd760 && git -C /home/ubuntu/repos/agent-os-vm diff --stat 1709126fc33bcab937f20b7cd09b0215d8d90678..14dae21264a24c3be5557c13f6fecfa698abd760` | exit: 0
komut: `git -C /home/ubuntu/repos/agent-os-vm diff --name-status 1709126fc33bcab937f20b7cd09b0215d8d90678..14dae21264a24c3be5557c13f6fecfa698abd760` | exit: 0
komut: `git -C /home/ubuntu/repos/agent-os-vm diff 1709126fc33bcab937f20b7cd09b0215d8d90678..14dae21264a24c3be5557c13f6fecfa698abd760 -- tools/agent_packager.py` | exit: 0
komut: `git -C /home/ubuntu/repos/agent-os-vm diff 1709126fc33bcab937f20b7cd09b0215d8d90678..14dae21264a24c3be5557c13f6fecfa698abd760 -- superagent/04_docs_memory_context/qa_reports/D-217-review.json superagent/00_charter/DECISION_LOG.md scripts/ci_regression.txt office3d/serve.py` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && sha256sum superagent/03_briefs/D-217_INDEPENDENT_REVIEW.md && git show 14dae21264a24c3be5557c13f6fecfa698abd760:superagent/04_docs_memory_context/qa_reports/D-217-review.json | head -20 && echo "--- base review ---" && git show 1709126fc33bcab937f20b7cd09b0215d8d90678:superagent/03_briefs/D-217_INDEPENDENT_REVIEW.md | sha256sum` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && grep -n "report_sha256\|reviewed_sha\|CLOSURE\|closure\|kapanis\|delta" scripts/ci_gate.py | head -60` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && sed -n '240,300p' scripts/ci_gate.py && echo "=== CLOSURE DEF ===" && grep -n "def closure\|CLOSURE_PATHS\|closure_paths\|_CLOSURE" scripts/ci_gate.py | head -20` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && grep -n "def is_closing" -A 20 scripts/ci_gate.py && echo "=== PROTECTED ===" && cat scripts/ci_protected_paths.txt` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && echo "=== D-222 allowlist ===" && cat superagent/03_briefs/D-222_allowlist.json && echo "=== sha in review report ===" && grep -c "1709126fc33bcab937f20b7cd09b0215d8d90678" superagent/03_briefs/D-217_INDEPENDENT_REVIEW.md && echo "=== D-217 review report head ===" && head -30 superagent/03_briefs/D-217_INDEPENDENT_REVIEW.md` | exit: 1
komut: `cd /home/ubuntu/repos/agent-os-vm && grep -n "def closing" -A 15 scripts/ci_gate.py && echo "=== base has D-222? ===" && git ls-tree -r --name-only 7c0cf054cc20379698484a3ea57bcf10bc0dafc8 -- superagent/03_briefs/ | grep -E "D-21[367]|D-22[02]" ; echo "=== 1709126 ancestor of base? ===" && git merge-base --is-ancestor 1709126fc33bcab937f20b7cd09b0215d8d90678 7c0cf054cc20379698484a3ea57bcf10bc0dafc8 && echo YES || echo NO` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && cat superagent/03_briefs/D-222_BRIEF.md && echo "=== D-222 review json? ===" && ls superagent/04_docs_memory_context/qa_reports/ | grep -E "D-22[02]"` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && grep -c "1709126fc33bcab937f20b7cd09b0215d8d90678" superagent/03_briefs/D-217_INDEPENDENT_REVIEW.md` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && git diff 1709126fc33bcab937f20b7cd09b0215d8d90678..14dae21264a24c3be5557c13f6fecfa698abd760 -- superagent/00_charter/ROLE_SEPARATION.md superagent/00_charter/REVIEW_BRIEF_TEMPLATE.md` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && git diff --name-only 1709126fc33bcab937f20b7cd09b0215d8d90678..14dae21264a24c3be5557c13f6fecfa698abd760 -- scripts/ci_protected_paths.txt tools/structured_output.py tools/agent_runner.py; echo "---base DECISION_LOG D-217 satir sayisi---"; git show 7c0cf054cc20379698484a3ea57bcf10bc0dafc8:superagent/00_charter/DECISION_LOG.md | grep -c "D-217"` | exit: 1
komut: `cd /home/ubuntu/repos/agent-os-vm && grep -nE "^\|?\s*(Y-|O-|D-)[0-9]+|KAPANDI|KISMEN|ACIK|YUKSEK|ORTA|DUSUK" superagent/03_briefs/D-217_INDEPENDENT_REVIEW.md | head -60` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && wc -l superagent/03_briefs/D-217_REPORT.md && grep -n "test_agent_runner" scripts/ci_regression.txt; echo "regression_exit=$?"; python3 -c "import json;d=json.load(open('superagent/03_briefs/D-217_allowlist.json'));print(d['limits'])"` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && echo "=== PR'in base'e gore gercek katkisi ===" && git diff --stat 7c0cf054cc20379698484a3ea57bcf10bc0dafc8..14dae21264a24c3be5557c13f6fecfa698abd760 && echo "=== base agent_packager matches_release? ===" && git show 7c0cf054cc20379698484a3ea57bcf10bc0dafc8:tools/agent_packager.py | grep -c "matches_release"` | exit: 0

Kosulamayan (REDDEDILDI, salt-okunur kural ihlali olarak isaretlendi): `python3 scripts/ci_gate.py --self-test` (iki deneme) — bu nedenle gate'in DELTA REVIEW/`session_url` davranisi UNVERIFIED.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
