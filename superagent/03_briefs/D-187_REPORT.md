# D-187 REPORT — AGENTS.md §9 TEK CUmLELIK ISTISNASI

**Karar:** D-187 · **BUILDER:** DSH · **Tarih:** 2026-11-29
**Dal:** `d-187-agents-md-istisna` · **Taban:** `origin/master` = `75d671d` (PR #33 merge)
**Tur:** Kural metni. **Kod uretilmedi.**

---

## 0. DEGISEN DOSYALAR, SATIR, LIMIT, SHA256

| Yol | Satir | Limit | Pay | SHA256 |
|---|---:|---:|---:|---|
| `AGENTS.md` | **138** | 145 | 7 | `e66bfcb94ac76623a8aeecb9aa1745c7d09de228edf5317640328c30c02a946f` |
| `scripts/office_verifier_d187.ps1` | **113** | 115 | 2 | `d745529dff8aaf87fa4e421fcf569efaa55af7311d8c4eba4f4ffc811edfc290` |
| `superagent/03_briefs/D-187_BRIEF.md` | **120** | 150 | 30 | `d50b4020a790cd7afb17ec0e22753bfa5627603526940b030d958a75f9faa271` |
| `superagent/03_briefs/D-187_allowlist.json` | **56** | 80 | 24 | `893ae037ab194c5aa7376f2a0aeae3323794aecda93e289e9637ad1315fc7529` |

**`git diff --numstat -- AGENTS.md` → `1  0`** (1 ekleme, **0 silme**).

---

## 1. YEDI KABUL KRITERI — KOMUT, EXIT, OLCULEN

### K1 — `AGENTS.md` +1/−0
**Komut:** `git diff --numstat -- AGENTS.md`
```
1	0	AGENTS.md
```
→ **K1 PASS**

### K2 — §9'un mevcut dort maddesi aynen duruyor
**Komut:** `python -c` (§9 blogu `- ` satirlari)
```
- Dil: Turkce. Kullanici "dogru ve kapsamli", "kusursuz", "projeyi bozmasin" ister.
- Yanit "Gercek Durum (kanita bagli)" ile baslar; tablo + net baslik.
  - Istisna: selamlasma, durum sorusu ve onay/ret gibi **tek cumlelik** ...
- Her oneri: ne / neden simdi / kim / beklenen cikti / **durma kosulu**.
- Komut: tek blok, mutlak yol, placeholder yok; ciktiyi daralt ("FAIL satirini getir").
madde sayisi: 5   (4 mevcut + 1 yeni alt madde)
```
→ **K2 PASS**

### K3 — Yeni satir §9 alt maddesi; sinirlar yazili (TRAP-B)
**Komut:** `python -c` (metin kontrolleri)
```
tek cumlelik: True
genellestirilmez: True
girinti (alt madde): True
```
→ **K3 PASS** — "kisa cevapta kanit gerekmez" genellemesi metinde **acikca yasaklanmistir**.

### K4 — Verifier sablonla bayt-esit
**Komut:** `python scripts/verifier_copy_check.py`
```
COPY_CHECK PASS
```
**exit=0** · Elle capraz kontrol: `D-187 -> D-139` geri ikamesi sonrasi icerik **esit**, kalan `D-139` referansi **0**.
→ **K4 PASS**

### K5 — `AGENTS.md`'nin diger bolumleri degismemis
**Komut:** `git diff -- AGENTS.md | grep '^@@'`
```
@@ -131,6 +131,7 @@ Durum her zaman olculur: ...
```
**Tek hunk**, §9 icinde. Baska bolum dokunulmadi.
→ **K5 PASS**

### K6 — `ci_regression.txt` degismemis (kod yok, TRAP-E)
**Komut:** `git diff --numstat -- scripts/ci_regression.txt`
```
(empty)
```
→ **K6 PASS**

### K7 — Limitler asilmadi
| Dosya | Olculen | Limit | Pay |
|---|---:|---:|---:|
| `AGENTS.md` | 138 | 145 | 7 |
| `scripts/office_verifier_d187.ps1` | 113 | 115 | 2 |
| `D-187_BRIEF.md` | 120 | 150 | 30 |
| `D-187_allowlist.json` | 56 | 80 | 24 |
→ **K7 PASS**

**Verifier dry-run (tum kriterler dahil):** `DRYRUN D-187 verdict=PASS checks=6`, **exit=0**

---

## 2. TRAP RAPORU

| TRAP | Durum | Kanit |
|---|---|---|
| **TRAP-A** (kapsam daralmaz) | **SAGLANDI** | §9'un dort maddesi aynen duruyor (K2); kural "dosya degistiren, olcum bildiren ya da karar iceren" yanitlar icin gecerli kaldi |
| **TRAP-B** (genellestirme yok) | **SAGLANDI** | Metin `tek cumlelik` ile sinirli; `("kisa cevap" diye genellestirilmez)` ifadesi birebir var (K3) |
| **TRAP-C** (baska bolum yok) | **SAGLANDI** | Tek hunk `@@ -131,6 +131,7 @@`, §9 icinde (K5) |
| **TRAP-D** (korunan yol → review) | **ACIK — bekliyor** | `AGENTS.md` `ci_protected_paths.txt:1`; review kaydi henuz YOK |
| **TRAP-E** (kod yok → regression eklenmez) | **SAGLANDI** | `ci_regression.txt` diff bos (K6) |

---

## 3. CAPABILITY GAPS

- `[CAPABILITY_GAP: kural_metni_otomatik_test_edilemez]` — Markdown kuralinin **anlamsal** uygulanmasi mekanik olarak test edilemez; yalniz satir varligi ve bicim olculdu (K2/K3).

---

## 4. BEYAN

- **Commit / push / merge YAPILMADI.**
- **Verify kaydi (`D-187-verify.jsonl`) YAZILMADI** — BUILDER yazamaz (TRAP-T6); VERIFIER/CI isidir.
- **Bagimsiz review kaydi YOKTUR** — `D-187_INDEPENDENT_REVIEW.md` ve `qa_reports/D-187-review.json` yazilmadi. `AGENTS.md` korunan yol oldugu icin merge icin **zorunludur**; QA `dogruluk` **3**.
- **DECISION_LOG kapanis satiri YAZILMADI** (Faz C).
- `office_events.jsonl`, `_to_delete/`, `D-186-verify.jsonl` dosyalarina **dokunulmadi**.

**Beklenen etki (bu karar merge edilince):** calisma agacindaki `AGENTS.md` kirliligi kalkar; `ci_gate --frozen-only` temiz doner; `office_verifier_d186.ps1` `frozen_src_m` hatasindan kurtulur ve `office_dispatch.py --decision D-186` ofisten **PASS** verir. Bu, E2 esiginin (ofisten karar isletme) onkosuludur.

— BUILDER: DSH, 2026-11-29. **DUR.**
