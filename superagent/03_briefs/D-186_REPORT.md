# D-186 REPORT — ROL ATFI (office_dispatch journal olaylari)

**Karar:** D-186 · **BUILDER:** DSH · **Tarih:** 2026-11-29
**Dal:** `d-186-rol-atfi` · **Taban:** `origin/master` = `7cc84eb` (PR #32 merge)
**Tur:** Kod. Veri dogrulugu duzeltmesi; gorsel degisiklik YOK.

---

## 0. DEGISEN DOSYALAR, SATIR, LIMIT, SHA256

| Yol | Satir | Limit | Pay | SHA256 | Islem |
|---|---:|---:|---:|---|---|
| `tools/office_dispatch.py` | **206** | 210 | 4 | `12fb9f238471b63714d5994d376cd4fa28d31ac6177c373db30ac6a088e5fee5` | +22/−3 (rol atfi) |
| `scripts/ci_regression.txt` | **18** | 60 | 42 | `e70bb438c27c615d943ab8a1d346021e593ba4226de7ca1a6cce4546dd742dd5` | 1 satir (14→21) |
| `scripts/office_verifier_d186.ps1` | **113** | 115 | 2 | `39e7ee20c9dc8c4f424f03a350dc6bcb194278030a6b4ea1d144e6209bbe0392` | YENI (sablon kopyasi) |
| `superagent/03_briefs/D-186_BRIEF.md` | **228** | 240 | 12 | `8686febe9a9af57513f3f2a6bf4de5ca230a21f64ff25cee99e71d16b410ddab` | §12 errata eklendi |
| `superagent/03_briefs/D-186_allowlist.json` | **64** | 80 | 16 | `1fa114a80f1731adf0d2958257bf85cae800230ac74b11779491fa8b78eb6799` | limit + tutarlilik |

`git diff --numstat`: `tools/office_dispatch.py` **22 ekleme / 3 silme** · `scripts/ci_regression.txt` **1/1**

---

## 1. OLCUM SONUCLARI

| Ne | Komut | Cikis | Olculen |
|---|---|---:|---|
| Self-test | `python tools/office_dispatch.py --self-test` | **0** | **21/21 OK** (taban 14, D1-D14 degismedi) |
| Verifier dry-run | `powershell -File scripts/office_verifier_d186.ps1 -DryRun -BaseRef origin/master` | **0** | `DRYRUN D-186 verdict=PASS checks=10` |
| Tuketici: view | `python tools/office_view.py --self-test` | **0** | V12 OK |
| Tuketici: stream | `python tools/office_stream.py --self-test` | **0** | O15b OK |
| Verifier kopya | `python scripts/verifier_copy_check.py` | **0** | `COPY_CHECK PASS`, esit_kopya=22 |

**Self-test 21/21 ciktisi (R satirlari):**
```
[OK]  R15 dispatch_start -> SYSTEM
[OK]  R16 verifier -> VERIFIER TRANSITION:IN_PROGRESS
[OK]  R17 commit_auth + git_* -> COMMITTER TRANSITION:IN_PROGRESS
[OK]  R18 audit_result -> VERIFIER TRANSITION:IN_PROGRESS
[OK]  R19 DONE -> COMMITTER
[OK]  R20 viewer: VERIFIER/COMMITTER son olayi TRANSITION + status OK
[OK]  R21 FAIL akisi ON_HOLD -> SYSTEM + karisik journal okunur
```

---

## 2. FAZ B-1 ERRATA — VIEWER TUKETIM SEMANTIGI (davranissal duzeltme)

**Ilk uygulama reddedildi (kullanici bulgusu).** Ilk surumde adimlar duz action olarak yaziliyordu
(`verifier`, `commit_auth`, `git_add`, `git_commit`, `audit_result`). Viewer bunlari **anime etmez**:

- `office3d/office3d.js:136-144` `stateOf(ev)`: durum **yalniz** `action.startsWith("TRANSITION:")`
  **ve** `ev.status === "OK"` ise dondurulur; aksi halde `null`.
- `office3d/office3d.js:146-156` `applyEvents()`: `lastByRole[e.role] = e` (rol basina **son** olay,
  tur filtresi yok), sonra `stateOf(lastByRole[role])`; `null` ise `applyStatus` cagrilmaz.

**Sonuc:** duz action son olay oldugunda karakter **SCHEDULED**'da kalir; "masadan masaya yurume"
hedefi saglanmazdi.

**Duzeltme (viewer'a dokunmadan):** ilerleme olaylari `TRANSITION:IN_PROGRESS`, adim `detail`'de.
`status` yalniz `OK`/`RED` — journal semasi (D-117) **bozulmadi**.

Gercek dispatch ciktisi (olculen):

```
ROL         SON ACTION              STATUS  DETAIL              VIEWER STATE
VERIFIER    TRANSITION:IN_PROGRESS  OK      audit_result exit=0  IN_PROGRESS
COMMITTER   TRANSITION:DONE         OK      audit_pass           DONE
SYSTEM      dispatch_start          OK      dispatcher           (durum degismez)

dispatch_start           SYSTEM    dispatcher
TRANSITION:IN_PROGRESS   VERIFIER  verifier gate=ALLOW
TRANSITION:IN_PROGRESS   COMMITTER commit_auth ALLOW
TRANSITION:IN_PROGRESS   COMMITTER git_add exit=0
TRANSITION:IN_PROGRESS   COMMITTER git_commit exit=0
TRANSITION:IN_PROGRESS   VERIFIER  audit_result exit=0
TRANSITION:DONE          COMMITTER audit_pass
```

**Sinir (durust beyan):** poll 2 sn, dispatch <1 sn → sahne cogu zaman **son** durumu yakalar
(VERIFIER=IN_PROGRESS, COMMITTER=DONE). Ara adimlarin gorsel yuruyusu icin adim 2 (SSE push)
gerekir; bu kararin vaadi "veri dogru"dur, "her adim gorunur" degil.

---

## 3. LIMIT SUPERSESSION (BEYAN)

`§12` errata 26 satir ekledigi icin `D-186_BRIEF.md` 220 limitini asti (226). Kullanicinin
"sikistirma yapma, dur ve raporla" talimati geregi **icerik kirpilmadi**; limit **220 → 240**
yukseltildi (AGENTS.md §3 Faz B: limit artirimi = supersession). **DECISION_LOG'a bu beyan Faz C'de
yazilmalidir.**

Test sayisi da revize edildi: beklenen **20 → 21** (R15-R21); `ci_regression.txt` esigi **21**.

---

## 4. TRAP RAPORU

| TRAP | Durum | Kanit |
|---|---|---|
| TRAP-A (sema/imza degismez) | **SAGLANDI** | `stream.emit` imzasi degismedi; yalniz `role`/`action`/`detail` degerleri; `status` OK/RED |
| TRAP-B (DONE icin tek rol) | **SAGLANDI** | `TRANSITION:DONE` = COMMITTER (R19) |
| TRAP-C (gecmis kayit duzeltilmez) | **SAGLANDI** | journal'a geriye donuk yazim yok; karisik journal testi R21 |
| TRAP-D (korunan yol -> review zorunlu) | **ACIK — review YOK** | `tools/office_dispatch.py` korunan yol; `D-186-review.json` henuz yok |
| TRAP-E (test azaltma/gevsetme yok) | **SAGLANDI** | D1-D14 aynen; esik 14→21 (artti) |
| TRAP-F (scripts altinda tek dosya) | **SAGLANDI** | yalniz `office_verifier_d186.ps1` + `ci_regression.txt` (allowlist'te) |

---

## 5. CAPABILITY GAPS

- `[CAPABILITY_GAP: gpu_browser_bagimli]` — sahnenin tarayicida gercekten doldugu **dogrulanmadi**;
  bu karar yalniz `.jsonl` ciktisini ve viewer'in kuralini olcer.
- `[CAPABILITY_GAP: headless_render]` — otomatik gorsel dogrulama yok.
- `[CAPABILITY_GAP: poll_2s]` — ara adimlar gorsel olarak kacabilir (adim 2 konusu).

---

## 6. KABUL KRITERLERI — DURUM

| # | Kriter | Durum | Olcum |
|---|---|---|---|
| 1 | self-test exit 0, OK >= 21 | **PASS** | 21/21, exit 0 |
| 2 | `ci_regression.txt` esigi 21, diger satirlar degismemis | **PASS** | numstat 1/1, diger 17 satir ayni |
| 3 | verifier sablonla bayt-esit; copy_check exit 0 | **PASS** | 113=113, `COPY_CHECK PASS` |
| 4 | view + stream self-test exit 0 | **PASS** | ikisi de exit 0 |
| 5 | `emit` imzasi ve sema degismemis | **PASS** | diff'te imza satiri yok |
| 6 | her olay §1 rol tablosuyla uyusur; DONE=COMMITTER | **PASS** | R15-R19 |
| 7 | `office3d/**`, stream, view, control degismemis | **PASS** | `git diff --name-only` bu yollarda 0 |
| 8 | limitler asilmadi | **PASS** | 206/210, 113/115, 18/60, 228/240, 64/80 |

---

## 7. BEYAN

- **Commit / push / merge YAPILMADI.**
- **Verify kaydi (`D-186-verify.jsonl`) YAZILMADI** — BUILDER yazamaz (TRAP-T6); CI/VERIFIER isidir.
   Yukaridaki tum PASS'ler BUILDER olcumudur; PASS ancak CI yesil kanitiyla ilan edilir
   (ROLE_SEPARATION §8).
- **Bagimsiz review YAPILMADI.** `D-186_INDEPENDENT_REVIEW.md` ve `qa_reports/D-186-review.json`
   yoktur. `tools/office_dispatch.py` korunan yol oldugu icin PR merge icin review kaydi ZORUNLUDUR.
   Bu nedenle QA `dogruluk` kriteri **3**'tur.
- **DECISION_LOG kapanis satiri YAZILMADI** (Faz C).
- `AGENTS.md`, `office_events.jsonl`, `_to_delete/` dosyalarina dokunulmadi.

— BUILDER: DSH, 2026-11-29. **DUR.**
