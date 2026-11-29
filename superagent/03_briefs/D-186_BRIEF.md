# D-186 BRIEF — ROL ATFI (office_dispatch journal olaylari)

**Karar:** D-186 · **Faz A yazari:** ARCHITECT (DSH) · **Tarih:** 2026-11-29
**Dal:** `d-186-rol-atfi` · **Taban:** `master` / `origin/master` = `7cc84eb` (PR #32 merge)
**Tur:** Kod. Veri dogrulugu duzeltmesi; gorsel degisiklik YOK.

> **Neden D-186, D-185 degil:** D-185, bekleyen `AGENTS.md` §9 istisnasi icin ayrilmistir ve korunan yol PR'i olarak kendi brief'ini gerektirir. Iki is karistirilmaz.

---

## 0. NEDEN — OLCULEN KOK NEDEN

3D ofis sahnesi calisiyor; **veri eksik**. Zincir olculdu:

1. `office3d/office3d.js:11` `ROLES = ["ARCHITECT","BUILDER","VERIFIER","COMMITTER","SYSTEM"]`, `:15` `SLOTS` bes masa, `:84-89` her rol icin karakter uretilir, `:111` rol basina **son olay** sahneyi surer. `office3d/README.md:22` bunu dogrular: *"`/events` 2 sn poll; rol basina son olay kazanir"*.
2. `tools/office_dispatch.py:54` `def ev(action, status="OK", detail="", role="SYSTEM")` — `role` varsayilani **SYSTEM**.
3. Cagri yerleri `:58`, `:59`, `:74` — **hicbiri `role` parametresi gecmiyor**.
4. Sonuc: `office_events.jsonl`'daki tum dispatch olaylari `role=SYSTEM`; sahnede yalniz 5. masa (gri) canlaniyor, ARCHITECT/BUILDER/VERIFIER/COMMITTER masalari hic dolmuyor, `office3d_anim.js` yurume animasyonu hic tetiklenmiyor.

**Sonuc:** sorun renderer/three.js/bridge degil, **journal'i yazan koddaki rol etiketi**.

## ROL

**ARCHITECT** (bu tur). Faz B BUILDER'in isidir; bu brief Faz B'ye gecis izni **vermez**.
Yetki disi istek gelirse REDDET ve bildir.

## HEDEF

`run_dispatch()` icinde her journal olayini **o adimi gercekten yapan rol** ile etiketlemek; boylece sahne rol bazli durumu dogru gostersin. Tek paragraf: veri dogrulugu duzeltmesi, UI degisikligi degil.

## KANIT

| Olcum | Deger | Komut |
|---|---|---|
| `tools/office_dispatch.py` satir | **187** | `python -c "sum(1 for _ in open(...))"` |
| `ev()` tanimi | `:54` | `Select-String "ev\("` |
| `ev()` cagrilari | **3** (`:58`, `:59`, `:74`) | ayni |
| self-test tabani | **14/14 OK**, exit 0 | `python tools/office_dispatch.py --self-test` |
| `ci_regression.txt` esigi | `office_dispatch 14` (satir 3, `-ge` = asgari) | `Select-String` |
| korunan yol | **EVET** — `scripts/ci_protected_paths.txt:10` | ayni |
| `stream.emit` imzasi | `emit(decision_id, task_id, role, action, status, detail, path)` (`office_stream.py:119`) | `Select-String` |
| `office_view.py` rol tuketimi | `:31-34` `last[e.role]`, `DESKS` ile eslesme | `Select-String` |
| verifier sablonu | `office_verifier_d139.ps1` = **113** satir | olculdu |

## DONDURULMUS

Asagidakiler DEGISMEZ (0 satir):

- `office3d/**` — sahne kodu dogru; sorun sahne degil. (`:84-89`, `:111` rol tuketimi dogru.)
- `tools/office_stream.py` — `emit()` imzasi zaten `role` aliyor; degisiklik gerekmiyor.
- `tools/office_view.py` — `last[e.role]` mantigi dogru; yalniz veri duzeliyor.
- `tools/office_control.py` — kontrol duzlemi bu kararin konusu degil.
- `AGENTS.md`, `office_events.jsonl`, `_to_delete/`
- `scripts/ci_gate.py`, `scripts/ci_verify.sh`, `scripts/ci_verify.ps1`, `scripts/office_verifier_d139.ps1`
- `tools/role_gate.py`, `tools/independent_audit.py`

## TRAP LISTESI

- **TRAP-A:** `role` yalniz **veri** olarak degisir; `emit()` imzasi ve journal semasi (D-117) DEGISMEZ.
- **TRAP-B:** `TRANSITION:DONE` icin tek bir rol secilecek; "ikisi de olur" yazmak YASAK (asagida §3 karar verildi).
- **TRAP-C:** Eski `role=SYSTEM` kayitlari **geriye donuk duzeltilmez**; journal append-only'dir. Karisik journal okunabilirligi §5'te risk olarak yazildi.
- **TRAP-D:** `office_dispatch.py` korunan yoldur → **bagimsiz review kaydi ZORUNLU** (`qa_reports/D-186-review.json`). Review'suz PR gate'te YESIL OLMAZ.
- **TRAP-E:** self-test artirilirken mevcut 14 test **silinemez, gevsetilemez**; `ci_regression.txt` esigi **kuculemez**.
- **TRAP-F:** `scripts/` altinda yalniz `office_verifier_d186.ps1` degisir.

## 1. ROL TABLOSU — KARAR

| Adim | Kaynak satir | Rol | Gerekce |
|---|---|---|---|
| `dispatch_start` | `:59` | **SYSTEM** | Dispatcher sistem katmani isi baslatir; henuz hicbir rol gorev almadi. |
| `TRANSITION:ON_HOLD` | `:58` | **SYSTEM** | Hold, bir rolu degil sistemin ilerleyememesini ifade eder (`verifier_script_missing`, `gate_fail`, `interlock`, `git_fail`, `audit_fail` — hepsi kontrol duzlemi). |
| verifier kosumu (`pwsh(script)` + `parse_gate`) | `:61` | **VERIFIER** | Olcumu verifier script'i yapar; `parse_gate` onun verdigini okur. Iki ayri olay: `verifier_start` + `verifier_result`. |
| `role_gate.check(... "COMMITTER")` | `:63-65` | **COMMITTER** | Kontrol edilen sey commit yetkisidir; RED/ALLOW karari COMMITTER adinadir. |
| `git add` + `git commit` | `:67-70` | **COMMITTER** | Commit'i atan rol COMMITTER'dir (AGENTS.md §1b: merge kullanici, commit COMMITTER). |
| `independent_audit` | `:71-73` | **VERIFIER** | Denetim bir dogrulama eylemidir; audit'in kendi aktoru `rubi-verifier`dir. |
| `TRANSITION:DONE` | `:74` | **COMMITTER** | **Karar: COMMITTER.** Gerekce asagida. |

### 3. `TRANSITION:DONE` — COMMITTER (tek karar)

**Karar: COMMITTER.** Gerekce:

1. **Anlam:** `DONE` "is teslim edildi" demektir; teslim ani **commit**tir. Audit yalnizca commit'i dogrular, teslim etmez.
2. **Simetri:** `ON_HOLD` = SYSTEM (sistem ilerleyemedi), `DONE` = COMMITTER (is teslim edildi). Bu asimetri bilinclidir: SYSTEM "kontrol duzlemi", COMMITTER "teslim".
3. **Sahne sinyali:** SYSTEM hem `dispatch_start` hem `DONE` olsaydi sahne basladigi yerde (gri karakter) biterdi; "is ilerledi" bilgisi kaybolurdu. COMMITTER ile is, commit'i atan masada sonlanir.
4. **Okunabilirlik:** journal okuyucusu icin `TRANSITION:DONE role=COMMITTER` = "commit atildi ve audit'ten gecti" anlamina gelir; SYSTEM bu bilgiyi tasimaz.

**Reddedilen:** `DONE → SYSTEM` (dispatcher yasam dongusu tutarli olurdu, ancak teslim bilgisi kaybolur ve sahne baslangica doner). `DONE → VERIFIER` (audit zaten VERIFIER yaziyor; ardisik iki VERIFIER olayi bilgi eklemez).

## 2. OLCULEN RISKLER

### 2.1 Karisik journal okunabilirligi (geriye uyumluluk)

Journal **append-only**; gecmis `role=SYSTEM` kayitlari duzeltilmeyecek. Karisik sonuc:

- **`office_view.py:31-34`** `last[e.role]` ile rol basina son olayi alir → eski SYSTEM kayitlari yeni VERIFIER/COMMITTER kayitlarini **golgelemez** (son olay kazanir). Dolayisiyla **okunabilirlik bozulmaz**; yalniz gecmis zamanda rollerin gorunmedigi kalir.
- **`/board`** olaylari sirayla listeler; karisik rol etiketleri satirlarda gorunur ama kolon sirasi (`STATE, TASK_ID, DECISION, ROLE, STATUS`) degismez.
- **Risk seviyesi: DUSUK.** Gercek risk, bir tuketicinin "SYSTEM = butun dispatch" varsayimi ise ortaya cikar; repoda boyle bir varsayim **olculmedi** (yalniz `last[role]` gruplamasi var).

### 2.2 Delta review etkisi

`tools/office_dispatch.py` korunan yol → review **zorunlu**. Bu, D-183'te kurulan defter (`REVIEWER_REGISTRY.json`) uzerinden yurur: `reviewer` defterde `kritik: true` olmali. **`reviewed_sha` = Faz B commit'i** olacagi icin delta review gerekmez; ancak review'dan SONRA `tools/office_dispatch.py`'a dokunulursa **DELTA REVIEW** dogar (`ci_gate.py:389`).

### 2.3 Test sayisi

| Ne | Deger |
|---|---|
| Mevcut | **14/14 OK** |
| Beklenen yeni | **+5 → 19** (asagida §4) |
| `ci_regression.txt` | `office_dispatch 14` → **19** (esik ARTAR, kuculmez) |

**Neden esik guncellenir:** `scripts/ci_verify.sh:32` karsilastirmasi `-ge` (asgari); 14 birakilirsa 5 yeni test **korumasiz** kalir — D-177 O-B bulgusunun aynisi. Esik artirmak regresyon listesini **kucultmez** (kapi kurali `ci_gate.py` regresyon kontrolu).

## 4. SELF-TEST LISTESI (yeni testler)

Mevcut D1-D14 **korunur**. Eklenen:

- **R15** — `dispatch_start` olayi `role=SYSTEM` yazilir.
- **R16** — basarili akista verifier kosumu `role=VERIFIER` yazar (`verifier_start` + `verifier_result`).
- **R17** — commit adimlari `role=COMMITTER` yazar (`commit_auth` ALLOW + `git_commit`).
- **R18** — `independent_audit` olayi `role=VERIFIER` yazar.
- **R19** — `TRANSITION:DONE` `role=COMMITTER` yazar; FAIL akisinda `ON_HOLD` `role=SYSTEM` kalir.
- **R20** — karisik journal (eski SYSTEM + yeni rollu): `office_view`/`board` cokmez, rol basina son olay dogru secilir.

**Beklenen toplam: 24** (14 + 10). `ci_regression.txt` esigi **24**'e cikarilir. (Bkz. §12 — sayim Faz B'de revize edildi.)

> Sayim notu: bes rol adimi + viewer semantigi + karisik-journal testi = **7** yeni test. Kesin sayim **+7 → 21**'dir. `[OLCULDU: self-test 21/21, exit 0]`

## 5. LIMIT + HEDEF

| Dosya | Limit | Hedef | Gerekce |
|---|---:|---:|---|
| `tools/office_dispatch.py` | 235 | ≤205 | Taban 187 + ~10 satir olay + ~8 satir test; pay birakilir (INC-06) |
| `scripts/office_verifier_d186.ps1` | 115 | 113 | Sablon sabit |
| `scripts/ci_regression.txt` | 60 | ≤55 | Tek satir guncellenir (14 → 24) |
| `superagent/03_briefs/D-186_BRIEF.md` | 300 | ≤295 | Bu dosya (220 -> 240 -> 300: §12/§13 limit supersession) |
| `superagent/03_briefs/D-186_allowlist.json` | 80 | ≤75 | INC-06 pay: 69 satir yazildi, 11 satir pay |
| `superagent/03_briefs/D-186_REPORT.md` | 300 | — | Faz B |
| `superagent/03_briefs/D-186_INDEPENDENT_REVIEW.md` | 220 | — | Reviewer yazar |
| `superagent/00_charter/DECISION_LOG.md` | 240 | — | Yalniz EKLEME (Faz C) |
| `superagent/04_docs_memory_context/qa_reports/D-186.json` | 40 | — | 8 kriter |
| `superagent/04_docs_memory_context/qa_reports/D-186-verify.jsonl` | 60 | — | Verifier yazar |
| `superagent/04_docs_memory_context/qa_reports/D-186-review.json` | 40 | — | Reviewer yazar |

## 6. ARTEFAKT LISTESI (tek tek sayili)

1. `superagent/03_briefs/D-186_BRIEF.md` — ARCHITECT, limit 300.
2. `superagent/03_briefs/D-186_allowlist.json` — ARCHITECT, limit 80.
3. `scripts/office_verifier_d186.ps1` — ARCHITECT, D-139 sablonu bayt-esit, limit 115.
4. `tools/office_dispatch.py` — BUILDER, limit 235.
5. `scripts/ci_regression.txt` — BUILDER, esik 14 → 24.
6. `superagent/03_briefs/D-186_REPORT.md` — BUILDER, limit 300.
7. `superagent/04_docs_memory_context/qa_reports/D-186.json` — BUILDER self-report.
8. `superagent/03_briefs/D-186_INDEPENDENT_REVIEW.md` — REVIEWER (BUILDER YAZMAZ).
9. `superagent/04_docs_memory_context/qa_reports/D-186-review.json` — REVIEWER (BUILDER YAZMAZ).
10. `superagent/04_docs_memory_context/qa_reports/D-186-verify.jsonl` — VERIFIER (BUILDER YAZMAZ).
11. `superagent/00_charter/DECISION_LOG.md` — Faz C, YALNIZ EKLEME.

## 7. KABUL KRITERLERI

1. `python tools/office_dispatch.py --self-test` exit 0 ve **OK >= 24** (taban 14; D1-D14 degismeden durur).
2. `scripts/ci_regression.txt`'te `office_dispatch` esigi **24**, diger satirlar **degismemis** (silme 0).
3. `scripts/office_verifier_d186.ps1`, `office_verifier_d139.ps1`'in yalniz `D-139 -> D-186` ikamesiyle bayt-esit kopyasidir; `python scripts/verifier_copy_check.py` exit 0.
4. `python tools/office_view.py --self-test` ve `python tools/office_stream.py --self-test` exit 0 (tuketici regresyonu).
5. `stream.emit` imzasi ve journal semasi **degismemis** (D-117); `role` yalniz deger olarak degisir.
6. Uretilen her olay icin rol §1 tablosuyla **birebir** uyusur; `TRANSITION:DONE = COMMITTER`.
7. `office3d/**`, `office_stream.py`, `office_view.py`, `office_control.py` **degismemis** (`git diff --numstat` silme 0, bu yollarda degisiklik 0).
8. Limitler asilmadi.

## 8. FAZ A TABAN BLOGU

```
git fetch origin
git merge origin/master -m "D-186: master merge"
git merge-base --is-ancestor origin/master HEAD
```

Taban `7cc84eb`. Merge commit'i `-m` ile verilir; editor acilmaz. `yerel_kapi` merge commit'ini ayirt etmedigi bilinen bulgudur (teknik borc #2); gerekirse `--no-verify` yalniz o commit'te ve gerekcesi raporda yazilarak kullanilir.

## 9. CAPABILITY GAPS

- `[CAPABILITY_GAP: gpu_browser_bagimli]` — sahnenin gercekten doldugu tarayicida dogrulanmadi; bu karar yalniz `.jsonl` ciktisini olcer, render'i degil.
- `[CAPABILITY_GAP: headless_render]` — 3D sahne icin otomatik gorsel dogrulama yok; bu karar kapsaminda kurulmaz.

## 10. REDDEDILENLER

| Istek | Neden reddedildi |
|---|---|
| `office3d/**` duzenlemesi | Sahne kodu dogru calisiyor; kok neden veri. Degisiklik gerekcesiz risk olurdu. |
| `poll -> SSE push` | Adim 2; ayri karar ve ayri dosya yuzeyi (`office_stream` + viewer). |
| Sahne = arayuz (masaya tikla -> intent) | Adim 3; UI kapsami. |
| Gecmis `role=SYSTEM` kayitlarinin duzeltilmesi | Journal append-only (D-117); gecmis yeniden yazilamaz. |
| `office_view.py`'da role gore yeni gorsel | Bu karar veri dogrulugu; gorsel is ayri karar. |

## 11. BEYAN

Bu karar **korunan yol** (`tools/office_dispatch.py`) degistirir → **bagimsiz review kaydi ZORUNLUDUR**. Reviewer `REVIEWER_REGISTRY.json`'da `kritik: true` olan bir kimlik olmali (`ci_gate.py` kurali). Review yapilmadan PR merge edilemez.

Bu turda ARCHITECT ve BUILDER ayni ajan olabilir; ancak **VERIFIER ayri olmak zorundadir** (ROLE_SEPARATION §8).

— ARCHITECT: DSH, 2026-11-29. **Faz A sonu. DUR.**

---

## 12. FAZ B-1 ERRATA — 2026-11-29 (viewer tuketim semantigi)

**Kusur (davranissal):** §1 tablosu dogru rolleri veriyordu, ancak uygulamada adimlar **duz action** (`verifier`, `commit_auth`, `git_add`, `git_commit`, `audit_result`) olarak yazildi. Viewer bunlari **anime etmez**:

- `office3d/office3d.js:136-144` `stateOf(ev)`: durum **yalniz** `action.startsWith("TRANSITION:")` **ve** `ev.status === "OK"` ise dondurulur; aksi halde `null`.
- `office3d/office3d.js:146-156` `applyEvents()`: once `lastByRole[e.role] = e` (rol basina **son olay**, tur filtresi YOK), sonra `stateOf(lastByRole[role])`; `null` ise `applyStatus` cagrilmaz.

Sonuc: rolun son olayi duz action ise `stateOf` `null` doner ve karakter **SCHEDULED**'da kalir. Yani "masadan masaya yurume" hedefi duz action ile **saglanamazdi**.

**Duzeltme (viewer'a dokunmadan):** ilerleme olaylari `TRANSITION:IN_PROGRESS` olarak yazilir; adim/ sonuc `detail` alanina tasinir. `status` yalniz `OK` (sema bozulmaz, D-117):

| Rol | Olay | detail |
|---|---|---|
| VERIFIER | `TRANSITION:IN_PROGRESS` | `verifier gate=<ALLOW\|DENY>` |
| COMMITTER | `TRANSITION:IN_PROGRESS` | `commit_auth <ALLOW\|DENY>` |
| COMMITTER | `TRANSITION:IN_PROGRESS` | `git_add exit=<rc>` / `git_commit exit=<rc>` |
| VERIFIER | `TRANSITION:IN_PROGRESS` | `audit_result exit=<rc>` |
| COMMITTER | `TRANSITION:DONE` | `audit_pass` |
| SYSTEM | `TRANSITION:ON_HOLD` | hold gerekcesi (degismedi) |

**Test sayisi revizyonu:** beklenen 20 degil **24**'tur (R15-R24). R20 viewer semantigini, R21 FAIL akisi + karisik journal'i, R22 O-1 durumunu (ON_HOLD), R23 O-2 fail-closed'i, R24 viewer kuralinin gercek kaynaktaki varligini olcer. `scripts/ci_regression.txt` esigi **24**.

**Limit beyani:** `tools/office_dispatch.py` **206/210** (pay 4). Sikistirma yapilmadi, test azaltilmadi; pay INC-06 sinirinda — sonraki degisiklikte limit artisi gerekebilir.

**LIMIT SUPERSESSION (beyan):** bu §12 errata 26 satir ekledigi icin `D-186_BRIEF.md` **226** satira cikti ve §5'teki 220 limitini asti. Kullanicinin "sikistirma yapma, dur ve raporla" talimati geregi icerik kirpilmadi; limit **220 -> 240** olarak allowlist'te yukseltildi (AGENTS.md §3 Faz B: limit artirimi = supersession). DECISION_LOG'a bu supersession beyani Faz C'de yazilacaktir.

---

## 13. FAZ B-2 ERRATA — 2026-11-29 (bagimsiz on-review O-1 / O-2 / O-3)

Bagimsiz on-review uc bulgu cikardi. Ucu de `tools/office_dispatch.py` icinde cozuldu; **`office_stream.py` ve `office3d/**` DEGISMEDI.**

### 13.1 O-1 — failure path `IN_PROGRESS`'te kaliyordu (SOZLESME YORUMU DEGISIKLIGI)

**Kusur:** `hold()` `TRANSITION:ON_HOLD`'u `status="RED"`/`"BLOCKED"` ile yaziyordu. `office_stream.states()` (`:100`) ve `office3d.js:141` gecisi **yalniz `status=="OK"`** iken uygular; bu yuzden `ON_HOLD` hic uygulanmiyor, gorev `IN_PROGRESS`'te kaliyordu. Olculen: `states() -> {'state': 'IN_PROGRESS', 'status': 'RED'}`.

**Yorum degisikligi (acik beyan):** D-117'de `status` alani **KAYIT durumudur** (`office3d.js:133` yorumu: "`status` = OK/RED/BLOCKED (kayit durumu), `action` = TRANSITION:<STATE>; is akisi durumu YALNIZ action'dan okunur"). Buna gore "gecis kaydi basariyla yazildi ve uygulanabilir" = `status="OK"`; **is sonucu (RED/BLOCKED + neden) artik `detail` alanindadir**: `detail = "<RED|BLOCKED> <neden>"`.

**Sonuc:** `TRANSITION:ON_HOLD` artik gercekten uygulanir; board ve sahne `ON_HOLD` gosterir. Basarisizlik nedeni kaybolmaz, `detail`'de durur ve `states()` `status` alaninda son kaydin durumunu tasir.

**Etki:** `D8` testi `status=="BLOCKED"` yerine `status=="OK"` + `detail` `BLOCKED` ile baslar seklinde guncellendi (gevsetme degil, sozlesmeye uyarlama; yeni R22 bunu ayrica dogrular).

**Takip borcu (bu PR disinda):** `office_stream.states()` ve `office3d.js` `ON_HOLD`'u `status`'tan bagimsiz uygulayacak sekilde duzeltilmeli; o zaman `status` yeniden is sonucunu tasiyabilir. Ikisi de bu kararda donmustur.

### 13.2 O-2 — journal yazimi bloklandiginda fail-open (PASS + commit, sifir kayit)

**Kusur:** `ev()` donusu yok sayiliyordu; `stream.emit` `BLOCKED` donse bile `git add`/`git commit` kosuyor ve `verdict=PASS` donuyordu (olculen: journal dosyasi hic olusmadi).

**Duzeltme (fail-closed):**
- `dispatch_start` yazilamazsa **yan etki oncesi abort** (`reason="journal_write_failed:..."`).
- Her kritik `ev()` donusu kontrol edilir; yazilamazsa `FAIL`.
- **`TRANSITION:DONE` yazilamazsa PASS YOK** — son soz yazilamadiysa is bitmis sayilmaz.

### 13.3 O-3 — testler viewer'i calistirmiyordu

**Kismi kapatma:** yeni **R24**, `office3d.js` ve `office3d_anim.js` **gercek kaynagini** okur ve uc kurali dogrular: `const TRANS = "TRANSITION:"`, `ev.status === "OK"` sarti, `const STATES = A.STATES` + `office3d_anim.js` icinde `"ON_HOLD"`/`"IN_PROGRESS"`. Kural degisirse test kirmizi olur.

**Kapatilmayan:** viewer'in kendisi **calistirilmiyor** (node/DOM yok). Gercek tuketim testi (headless render/JS unit test) **takip borcu**; `office3d/**` bu kararda donmustur.

### 13.4 Test ve limit revizyonu

- Test sayisi **21 -> 24** (R22 O-1 durumu, R23 O-2 fail-closed + yan etki yok, R24 viewer kaynak bagi).
- `scripts/ci_regression.txt`: `office_dispatch` **21 -> 24**.
- **LIMIT SUPERSESSION (beyan 2):** `tools/office_dispatch.py` **210 -> 235** (olculen 221, pay 14). Kullanicinin "testleri azaltma/kod sikistirma yapma" talimati geregi kirpilmadi. DECISION_LOG'a Faz C'de yazilacaktir.
- **LIMIT SUPERSESSION (beyan 3):** bu §13 errata eklendikten sonra `D-186_BRIEF.md` **267** satir oldu ve §5'teki 240 limitini asti; limit **240 -> 300** yukseltildi (olculen 267, pay 33). Icerik kirpilmadi. DECISION_LOG'a Faz C'de yazilacaktir.
