# D-186 REPORT — ROL ATFI (office_dispatch journal olaylari)

**Karar:** D-186 · **BUILDER:** DSH · **Tarih:** 2026-11-29
**Dal:** `d-186-rol-atfi` · **Taban:** `origin/master` = `7cc84eb` (PR #32 merge)
**Tur:** Kod. Veri dogrulugu duzeltmesi + fail-closed sertlestirme; gorsel degisiklik YOK.
**PR:** #33 · **Incelenen/duzeltilen commit (Faz B-1):** `ceeb152ac99596cd9e36232ba1f5822e074030e6` (bu rapor o commit'ten **sonraki** calisma agacini anlatir; yeni commit henuz yok)

---

## 0. DEGISEN DOSYALAR, SATIR, LIMIT, SHA256 (calisma agaci)

| Yol | Satir | Limit | Pay | SHA256 | numstat |
|---|---:|---:|---:|---|---|
| `tools/office_dispatch.py` | **221** | 235 | 14 | `6ca80d519ecc99a47d55457773ce17b5460ca9b4bd02aa76cee016d09b2e14de` | +24/−9 |
| `scripts/ci_regression.txt` | **18** | 60 | 42 | `9b9f2812d6ddb51825edb8b540d93b88edec1365e506ac58d378f968de4c1f1e` | 1/1 |
| `scripts/office_verifier_d186.ps1` | **113** | 115 | 2 | `39e7ee20c9dc8c4f424f03a350dc6bcb194278030a6b4ea1d144e6209bbe0392` | yeni dosya |
| `superagent/03_briefs/D-186_BRIEF.md` | **268** | 300 | 32 | `ce8c8774259a458bab7555c3223af38859a129ff38142be39ddb2f8743600067` | +50/−10 |
| `superagent/03_briefs/D-186_allowlist.json` | **64** | 80 | 16 | `1cc891ec2a3b8d1fdd2d05b16131c8df1772e4c0a9af587b30153dbe9609b9dc` | 5/5 |

`scripts/ci_regression.txt`: `office_dispatch 14 → 24` (esik **artti**).

---

## 1. OLCUM SONUCLARI

| Ne | Komut | Cikis | Olculen |
|---|---|---:|---|
| Self-test | `python tools/office_dispatch.py --self-test` | **0** | **24/24 OK** (taban 14) |
| Verifier dry-run | `powershell -File scripts/office_verifier_d186.ps1 -DryRun -BaseRef origin/master` | **0** | `DRYRUN D-186 verdict=PASS checks=10` |
| Tuketici: view | `python tools/office_view.py --self-test` | **0** | V12 OK |
| Tuketici: stream | `python tools/office_stream.py --self-test` | **0** | O15b OK |
| Verifier kopya | `python scripts/verifier_copy_check.py` | **0** | `COPY_CHECK PASS`, esit_kopya=22 |

**Test listesi (R satirlari):**
```
R15 dispatch_start -> SYSTEM
R16 verifier -> VERIFIER TRANSITION:IN_PROGRESS
R17 commit_auth + git_* -> COMMITTER TRANSITION:IN_PROGRESS
R18 audit_result -> VERIFIER TRANSITION:IN_PROGRESS
R19 DONE -> COMMITTER
R20 viewer: VERIFIER/COMMITTER son olayi TRANSITION + status OK
R21 FAIL akisi ON_HOLD -> SYSTEM + karisik journal okunur
R22 O-1: FAIL akisinda durum ON_HOLD (IN_PROGRESS'te kalmaz) + neden detail'de
R23 O-2: journal BLOCKED -> verdict FAIL journal_write_failed, git yan etkisi YOK
R24 O-3: viewer kurali gercek kaynakta (TRANS sabiti + OK sarti + STATES'te ON_HOLD/IN_PROGRESS)
```

---

## 2. FAZ B-1 ERRATA — VIEWER TUKETIM SEMANTIGI

**Ilk uygulama reddedildi (kullanici bulgusu).** Ilk surum adimlari duz action olarak yaziyordu; viewer bunlari anime etmez:

- `office3d/office3d.js:136-144` `stateOf()`: durum **yalniz** `action.startsWith("TRANSITION:")` **ve** `ev.status === "OK"` ise dondurulur.
- `office3d/office3d.js:146-156` `applyEvents()`: `lastByRole[e.role] = e` (rol basina **son** olay), sonra `stateOf(...)`; `null` ise `applyStatus` cagrilmaz.

**Duzeltme:** ilerleme olaylari `TRANSITION:IN_PROGRESS`, adim `detail`'de. `office3d/**`, `office_stream.py`, `office_view.py`, `office_control.py` **degismedi (0)**.

---

## 3. O-1 / O-2 DUZELTMESI (bagimsiz on-review bulgulari)

### O-1 — failure path `IN_PROGRESS`'te kaliyordu → **KAPATILDI**

**Kusur:** `hold()` `ON_HOLD`'u `status="RED"`/`"BLOCKED"` ile yaziyordu; `office_stream.py:100` ve `office3d.js:141` gecisi yalniz `status=="OK"` iken uygular → `ON_HOLD` hic uygulanmiyor, gorev `IN_PROGRESS`'te kaliyordu.

**Duzeltme (sozlesme yorumu, brief §13.1):** `status` **kayit durumudur** (D-117; `office3d.js:133` yorumu); is sonucu ve nedeni `detail`'e tasindi.
```python
ev(TRANS + "ON_HOLD", "OK", status + " " + why, "SYSTEM")
```

**Olculen (onarim sonrasi):**
```
verdict= FAIL  reason= gate_exit=1
  dispatch_start         | SYSTEM   | OK | dispatcher
  TRANSITION:IN_PROGRESS | VERIFIER | OK | verifier gate=DENY
  TRANSITION:ON_HOLD     | SYSTEM   | OK | RED gate_exit=1
states() -> {'D-701': {'state': 'ON_HOLD', ...}}
board    -> ON_HOLD | D-701 | D-701 | SYSTEM | OK
```

### O-2 — journal yazimi bloklandiginda fail-open → **KAPATILDI**

**Kusur:** `ev()` donusu yok sayiliyordu; `emit` `BLOCKED` donse bile `git add`/`git commit` kosuyor, `verdict=PASS` donuyordu (journal dosyasi hic olusmadan).

**Duzeltme (fail-closed):**
- `dispatch_start` yazilamazsa **yan etki oncesi abort**: `reason="journal_write_failed:..."`.
- Her kritik `ev()` donusu kontrol edilir.
- **`TRANSITION:DONE` yazilamazsa PASS YOK.**

**Olculen (onarim sonrasi):**
```
verdict= FAIL
reason= journal_write_failed:dispatch_start:BLOCKED
steps= ['dispatch_start:BLOCKED']
git yan etkisi var mi: False
```

### O-3 — testler viewer'i calistirmiyor → **KISMEN KAPATILDI**

**R24** gercek kaynagi okur: `office3d.js` icinde `const TRANS = "TRANSITION:"`, `ev.status === "OK"` sarti, `const STATES = A.STATES`; `office3d_anim.js` icinde `"ON_HOLD"`/`"IN_PROGRESS"`. Kural degisirse test kirmizi olur.

**Kapatilmayan:** viewer **calistirilmiyor** (node/DOM yok). Gercek tuketim testi **takip borcu** (`office3d/**` donduruldu).

---

## 4. LIMIT SUPERSESSION (2 BEYAN)

| # | Dosya | Once | Sonra | Olculen | Pay | Gerekce |
|---|---|---:|---:|---:|---:|---|
| 1 | `D-186_BRIEF.md` | 220 | 240 → **300** | 268 | 32 | §12 + §13 errata; "sikistirma yapma" talimati |
| 2 | `tools/office_dispatch.py` | 210 | **235** | 221 | 14 | O-1/O-2 + R22-R24; "test azaltma/kod sikistirma yok" talimati |

**Ikisi de DECISION_LOG'a Faz C'de yazilmalidir** (AGENTS.md §3 Faz B). Su an defterde D-186 satiri **yoktur**.

Test sayisi: **21 → 24** (R22–R24 eklendi); esik `ci_regression.txt` **21 → 24**.

---

## 5. TRAP RAPORU

| TRAP | Durum | Kanit |
|---|---|---|
| TRAP-A (sema/imza degismez) | **SAGLANDI** | `stream.emit` imzasi ve `validate()` degismedi; yalniz deger |
| TRAP-B (DONE tek rol) | **SAGLANDI** | `TRANSITION:DONE` = COMMITTER (R19) |
| TRAP-C (gecmis kayit duzeltilmez) | **SAGLANDI** | geriye donuk yazim yok; karisik journal R21 |
| TRAP-D (korunan yol → review zorunlu) | **ACIK** | `D-186-review.json` ve `D-186_INDEPENDENT_REVIEW.md` **yoktur**; on-review formal sayilmadi, `_to_delete/dsh-pre-review/`'e tasindi |
| TRAP-E (test azaltma/gevsetme yok) | **SAGLANDI** | D1–D14 korundu; D8 sozlesmeye uyarlandi (status=OK + detail=BLOCKED), yeni R22 ile guclendirildi; esik 24'e **artti** |
| TRAP-F (scripts altinda tek dosya) | **SAGLANDI** | `office_verifier_d186.ps1` + `ci_regression.txt` (allowlist'te) |

---

## 6. CAPABILITY GAPS

- `[CAPABILITY_GAP: gpu_browser_bagimli]` — sahnenin tarayicida doldugu dogrulanmadi; yalniz `.jsonl` ve kaynak kurali olculdu.
- `[CAPABILITY_GAP: headless_render]` — otomatik gorsel dogrulama yok; R24 kaynak duzeyinde bag kurar, viewer'i calistirmaz.
- `[CAPABILITY_GAP: poll_2s]` — 2 sn poll, dispatch <1 sn → ara adimlar gorsel olarak kacabilir (SSE = adim 2).

---

## 7. KALAN TAKIP BORCLARI

| # | Borc | Neden bu PR disinda |
|---|---|---|
| 1 | `office_stream.states()` ve `office3d.js` `ON_HOLD`'u `status`'tan bagimsiz uygulamali | Ikisi de donduruldu; kok neden O-1 ile ayni. Duzeltilince `status` yeniden is sonucunu tasiyabilir |
| 2 | Board `STATUS` kolonu artik `OK` gosterir (RED `detail`'de) | 1'in sonucu; `states()` duzeltilmeden cozulmez |
| 3 | Gercek viewer tuketim testi (node/headless) | `office3d/**` donduruldu; adim 4 |
| 4 | Testte `lt()` bos rolde `IndexError` | Davranisi etkilemiyor |
| 5 | Testte `open(mx,"w")` encoding eksik | Detaylar ASCII |
| 6 | Iki limit supersession DECISION_LOG'a yazilmadi | Faz C |
| 7 | `DECISION_LOG` kapanis satiri ve verify kaydi yok | Faz C / VERIFIER |

---

## 8. KABUL KRITERLERI — DURUM

| # | Kriter | Durum | Olcum |
|---|---|---|---|
| 1 | self-test exit 0, OK >= 24 | **PASS** | 24/24, exit 0 |
| 2 | `ci_regression.txt` esigi 24, diger satirlar degismemis | **PASS** | `office_dispatch 24`; diger 17 satir ayni |
| 3 | verifier sablonla bayt-esit; copy_check exit 0 | **PASS** | 113=113, `COPY_CHECK PASS` |
| 4 | view + stream self-test exit 0 | **PASS** | ikisi de exit 0 |
| 5 | `emit` imzasi ve sema degismemis | **PASS** | diff'te imza satiri yok |
| 6 | her olay rol tablosuyla uyusur; DONE=COMMITTER; ON_HOLD uygulanir | **PASS** | R15–R22 |
| 7 | `office3d/**`, stream, view, control degismemis | **PASS** | `git diff --name-only` bu yollarda 0 |
| 8 | limitler asilmadi | **PASS** | 221/235, 113/115, 18/60, 268/300, 64/80 |

---

## 9. BEYAN

- **Commit / push / merge YAPILMADI.** Bu rapor calisma agacini anlatir; `ceeb152` uzerine yeni commit **yoktur**.
- **Verify kaydi (`D-186-verify.jsonl`) YAZILMADI** — BUILDER yazamaz (TRAP-T6); CI/VERIFIER isidir. Tum PASS'ler BUILDER olcumudur.
- **Formal bagimsiz review YOKTUR.** On-review formal sayilmamis, iki dosyasi `_to_delete/dsh-pre-review/` altina tasinmistir. `tools/office_dispatch.py` korunan yol (`ci_protected_paths.txt:10`) oldugu icin merge icin review kaydi **zorunludur**; QA `dogruluk` **3**'tur.
- **DECISION_LOG kapanis satiri YAZILMADI** (Faz C).
- `AGENTS.md`, `office_events.jsonl`, `_to_delete/` dosyalarina dokunulmadi.

— BUILDER: DSH, 2026-11-29. **DUR.**
