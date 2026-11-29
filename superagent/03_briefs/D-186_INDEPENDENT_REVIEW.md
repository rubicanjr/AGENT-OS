# D-186 BAGIMSIZ REVIEW — ROL ATFI / FAILURE-PATH DUZELTMESI

**PR:** #33 · **Dal:** `d-186-rol-atfi` · **Base:** `origin/master` = `7cc84eb8d83867ca71d1a0a7b5c8f4bd24d0d862`
**Incelenen commit (reviewed_sha):** `3d3d88cf7430865d28d19b02c0902b4b5f199626`
**Review sonrasi eklenen (kapanis yolu):** `144f35edee3814e8c6304de5251b4133aff94780` — yalniz `DECISION_LOG.md` D-186 kapanis satiri (append-only, +1/−0)
**Karar:** **APPROVE** — YUKSEK 0 · ORTA 0 · DUSUK 4

---

## 0. BEYAN — KIMLIK VE YONTEM (acik)

- **`reviewer`: `human`** (rubicanjr). Bu kayit bir insan incelemesidir.
- **Bulgularin sahibi insandir:** O-1 (failure path `IN_PROGRESS`'te kaliyor) ve O-2 (journal yazimi bloklandiginda fail-open PASS) bulgulari **kullanici tarafindan** tespit edilmistir; builder bunlari ilk surumde kacirmistir. Insan ayrica ilk surumun duz action yazmasini (viewer'in anime etmedigi) reddetmistir.
- **Duzeltmeler DSH oturumuna aittir** (`3d3d88c`).
- **Insan, duzeltmeyi kabul etmistir:** "O-1/O-2 duzeltmesi kabul edilebilir gorunuyor" ve ardindan duzeltme commit'inin atilmasini onaylamistir.
- Bu rapor metni, insanin talimatiyla DSH oturumu tarafindan **derlenmistir**; icerik insanin tespit ve kabulune dayanir. Metin insan tarafindan okunup onaylanmistir.
- **Claude aboneligi sona ermistir**; `REVIEWER_REGISTRY.json`'da kritik yetkili iki kimlikten yalniz `human` kullanilabilir durumdadir. Bu, D-183'un cozmeyi amacladigi yapisal sorunun devam eden halidir (asagida D-4).

**Model alanlari (JSON ile birebir ayni metin):**
- `builder`: `deepseek`
- `builder_model`: `deepseek/deepseek-v4.1-flash:free`
- `reviewer`: `human`
- `reviewer_model`: `insan incelemesi (rubicanjr) - O-1/O-2 bulgulari kullaniciya ait`
- `session_url`: bos (human `url_tipi = bos_ya_da_https`)

---

## 1. KAPSAM VE OLCUM

`git diff --name-status -M origin/master...3d3d88c` → 2 M + 5 A, **rename yok**.

| Dosya | Tur | Not |
|---|---|---|
| `tools/office_dispatch.py` | M (+24/−9) | rol atfi + O-1/O-2 |
| `scripts/ci_regression.txt` | M (1/1) | esik 14 → 24 |
| `scripts/office_verifier_d186.ps1` | A | D-139 sablonu, bayt-esit |
| `D-186_BRIEF.md` / `D-186_allowlist.json` | A | Faz A + §12/§13 errata |
| `D-186_REPORT.md` / `qa_reports/D-186.json` | A | Faz B kayitlari |

**Olculen sonuclar (yeniden kosuldu):**

| Ne | Cikis | Olculen |
|---|---:|---|
| `python tools/office_dispatch.py --self-test` | 0 | **24/24 OK** (D1–D14 korundu; R15–R24) |
| `powershell -File scripts/office_verifier_d186.ps1 -DryRun -BaseRef origin/master` | 0 | `PASS checks=10` |
| `python tools/office_view.py --self-test` | 0 | V12 OK |
| `python tools/office_stream.py --self-test` | 0 | O15b OK |
| `python scripts/verifier_copy_check.py` | 0 | `COPY_CHECK PASS` |

---

## 2. BULGULAR — KAPANIS DURUMU

### KAPATILDI

**O-1 — Failure path `IN_PROGRESS`'te kaliyordu → KAPANDI.**
`hold()` artik `TRANSITION:ON_HOLD` kaydini `status="OK"` ile yazar; is sonucu ve nedeni `detail`'dedir (`"RED gate_exit=1"` gibi). Boylece `office_stream.states()` (`:100`) ve `office3d.js:141` gecisi gercekten uygular.
**Kanit (olculen):** gate FAIL akisinda `states() -> {'state': 'ON_HOLD', ...}`, board satiri `ON_HOLD | D-701 | D-701 | SYSTEM | OK`. Onarim oncesi ayni olcum `IN_PROGRESS` veriyordu.
**Sozlesme yorumu** brief §13.1'de acikca yazildi: `status` = KAYIT durumu (D-117), is sonucu `detail`.

**O-2 — Journal yazimi bloklandiginda fail-open → KAPANDI.**
`dispatch_start` yazilamazsa **yan etki oncesi** abort; her kritik `ev()` donusu kontrol edilir; `TRANSITION:DONE` yazilamazsa PASS yok.
**Kanit (olculen):** journal ENV'i repo disina ayarlandiginda `verdict= FAIL`, `reason= journal_write_failed:dispatch_start:BLOCKED`, `steps=['dispatch_start:BLOCKED']`, **git yan etkisi yok**. Onarim oncesi ayni senaryo `verdict= PASS` ve commit denemesi veriyordu.

### KISMEN KAPATILDI

**O-3 — Testler viewer'i calistirmiyor.** `R24` artik `office3d.js` ve `office3d_anim.js` **gercek kaynagini** okur: `const TRANS = "TRANSITION:"`, `ev.status === "OK"` sarti, `const STATES = A.STATES`, `"ON_HOLD"`/`"IN_PROGRESS"`. Kural degisirse test kirmizi olur. **Ancak viewer calistirilmiyor** (node/DOM yok) → gercek tuketim testi takip borcu olarak kalir (`office3d/**` bu kararda donmustur).

### ACIK KALAN (merge engeli degil)

- **D-1** — testte `lt()` bos rolde `IndexError` (davranisi etkilemiyor).
- **D-3** — testte `open(mx,"w")` encoding eksik (detaylar ASCII oldugu icin bugun etkisiz).
- **D-4** — board `STATUS` kolonu artik `OK` gosterir (gercek sonuc `detail`'de). Kok neden: `office_stream.states()` ve `office3d.js` `ON_HOLD`'u `status`'tan bagimsiz uygulamiyor. **Bu kararda `office_stream.py` donmustur**; takip karari gerekir.
- **Yapisal** — kritik review icin yalniz `human` kaldi (Claude aboneligi bitti). Deftere `dsh` kimligi eklenmesi ayri karar (korunan yol, kendi review'unu gerektirir).

---

## 3. TRAP / RISK

| Konu | Durum |
|---|---|
| TRAP-A (sema/imza) | **SAGLANDI** — `stream.emit` imzasi ve `validate()` degismedi |
| TRAP-B (DONE tek rol) | **SAGLANDI** — COMMITTER (R19) |
| TRAP-C (gecmis kayit) | **SAGLANDI** — geriye donuk yazim yok; karisik journal R21 |
| TRAP-E (test azaltma yok) | **SAGLANDI** — D1–D14 korundu, esik 14 → 24 (artti) |
| TRAP-F (scripts tek dosya) | **SAGLANDI** |
| Kapi atlatma | **YOK** — `ci_gate.py`, `.github/**` degismedi |
| Token/subprocess/egress | **Yeni risk YOK** — yeni subprocess/ag yok; mevcut `git add/commit`, `independent_audit` degismedi |
| Limit supersession | **BEYANLI** — brief 220→240→300, dispatch 210→235; DECISION_LOG kapanis satirinda yazili |
| Donmus yollar | `office3d/**`, `office_stream.py`, `office_view.py`, `office_control.py` **0 degisiklik** |

---

## 4. KANIT KOMUTLARI (birebir kosuldu)

1. `git diff --name-status -M origin/master...3d3d88c`
2. `python tools/office_dispatch.py --self-test`
3. `python tools/office_stream.py --self-test`
4. `python scripts/verifier_copy_check.py`
5. `git diff --numstat origin/master...3d3d88c`

---

## 5. SONUC

| Seviye | Sayi |
|---|---:|
| YUKSEK | **0** |
| ORTA | **0** |
| DUSUK | **4** (O-3 artik; D-1, D-3, D-4) |

**Merge tavsiyesi: APPROVE.** Iki gercek davranis kusuru (O-1, O-2) tespit edilip kapatildi ve ampirik olarak dogrulandi; test sayisi 14 → 24'e cikti; donmus dosyalara dokunulmadi. ACIK kalan 4 DUSUK maddesi merge engeli degildir.

— REVIEWER: human (rubicanjr), 2026-11-29.
