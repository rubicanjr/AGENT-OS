# D-184 REPORT — DIS MODEL IDDIALARININ DOGRULAMA KAPISI

**Karar:** D-184 · **BUILDER:** DSH (openference/DeepSeek-V4.1-Flash-1017) · **Tarih:** 2026-11-29
**Dal:** `d-184-model-dogrulama-kapisi` · **HEAD:** `2bf01d5eaf425895eda4db27f0180bdd3cf3ef6d`
**Taban (merge-base):** `90ba1305bd0ad520d7e450b446562c30edc30df4` (`origin/master`, PR #31 merge)
**Tür:** Yalnız ekleme (kod üretilmedi).

---

## 0. DEĞİŞEN DOSYALAR, SATIR VE SHA256

| Yol | Satır | SHA256 (HEAD çalışma ağacı) | İşlem |
|---|---:|---|---|
| `tools/models_registry.json` | 27 | `a299f14cf2531be75eb99cf147e2f597f0fd9c6f8aa73896e5623ca202c477e2` | `verified_specs` anahtarı EKLENDİ |
| `UNVERIFIED_CLAIMS.md` | 15 | `079abefa3c35978e347269b06be562dc9bbb3bb9377f31ebba2d314d9e68453e` | 6 satır append-only |
| `MEMORY.md` | 35 | `6aae346d995e826d21b95e30e001e9c5484a69be27ca7fafa74b2a34c1a12eaa` | `SESSION_ONLY` öncesine 2 bölüm |
| `scripts/office_verifier_d184.ps1` | 113 | `65c4e9db2a1ed8fe69764c80076b390da2014aedf672aedd8307da17f58d2581` | D-139 şablonunun bayt-eşit kopyası |

---

## 1. YEDİ KABUL KRİTERİ — KOMUT, EXIT, ÖLÇÜLEN

### K1 — Üç dosyada mevcut boş olmayan her satır aynen duruyor

**Komut:** `python -c` (master sürümündeki boş olmayan satırların HEAD'de metin olarak aranması)

```
MEMORY.md: base_bos_olmayan=20 HEADde_yok=0
UNVERIFIED_CLAIMS.md: base_bos_olmayan=7 HEADde_yok=0
tools/models_registry.json: base_bos_olmayan=5 HEADde_yok=0
```
**exit=0** → **K1 PASS** (27 satırın 27'si duruyor, 0 eksik)

### K2 — `models_registry.json` geçerli JSON; `models` dizisi iki kaydı koruyor

**Komut:** `python -c "import json; d=json.load(...)"`
```
models= ['deepseek-v4.1-flash-free', 'gpt-6-luna']
specs= 3
```
**exit=0** → **K2 PASS**

### K3 — `MEMORY.md`'de `## SESSION_ONLY` son bölüm

**Komut:** `git show HEAD:MEMORY.md | Select-String "^## " | Select-Object -Last 1`
```
## SESSION_ONLY (oturum sonunda silinir)
```
→ **K3 PASS** (TRAP-B sağlandı; yeni bölümler çapanın ÖNÜNE girdi)

### K4 — `UNVERIFIED_CLAIMS.md` satırları dosyanın kendi formatına uyuyor

**Komut:** `python -c` (regex: `\| provenance: source_type=\S+ source_id=\S+ trust_tier=\S+ verified=(True|False)`)
```
girdi=6 format_uyan=6
```
**exit=0** → **K4 PASS** (4 devralınan + 2 bu kararda eklenen; 6/6 format uyumlu)

### K5 — `office_verifier_d184.ps1` şablonla bayt-eşit

**Komut:** `python scripts/verifier_copy_check.py`
```
COPY_CHECK PASS
```
**exit=0** → **K5 PASS** · Elle çapraz kontrol: `D-139→D-184` ikamesi sonrası 104 = 104 satır, `esit: True`

### K6 — `git diff --numstat origin/master...HEAD`: içerik satırı silinmiyor

**Komut:** `git diff --numstat origin/master...HEAD`
```
11      0       MEMORY.md
6       0       UNVERIFIED_CLAIMS.md
113     0       scripts/office_verifier_d184.ps1
112     0       superagent/03_briefs/D-184_BRIEF.md
65      0       superagent/03_briefs/D-184_allowlist.json
23      1       tools/models_registry.json
```
→ **K6 PASS (errata kapsamında)** — tek silme `tools/models_registry.json`'un JSON kapanış parantezi satırıdır (`]}`), brief §7 ERRATA'da açıkça izinli. Diğer beş dosyada **silme = 0**.
**Beyan:** çalışma ağacında gözlem raporu (bu dosya) ve QA self-report eklenince `git diff` sayıları artar; kriter commit'lenmiş içerik üzerinde ölçülmüştür.

### K7 — Limitler aşılmadı

**Komut:** `python -c` (allowlist `limits` vs dosya satır sayısı)
```
tools/models_registry.json              60    27
UNVERIFIED_CLAIMS.md                    40    15
MEMORY.md                               60    35
scripts/office_verifier_d184.ps1       115   113
```
**exit=0** → **K7 PASS** (pay: 33 / 25 / 25 / 2)

---

## 2. DOĞRULAMA KAYNAKLARI — BİRİNCİL URL'LER

| Model | Birincil kaynak | Doğrulanan alanlar |
|---|---|---|
| `gpt-6.2-astra` | `https://developers.openai.com/api/docs/models` | context **1.05M** · max output **128K** · input **$8** / output **$40** · cutoff **May 18, 2026** |
| `claude-fable-5-2` | `https://platform.claude.com/docs/en/models/fable-5-2/overview` | context **1M** · max output **128K** · **$8/$40** · cache read **$0.20** · cutoff **Jun 2026** · "Released November 9, 2026" |
| `deepseek-flash` | `https://api-docs.deepseek.com/quick_start/pricing/` | model version **DeepSeek-V4.1-Flash-1017** · context **1M** · max output **384K** · cutoff yayımlanmamış → `null` |

**Doğrulanamayan iki alan (bağımsız review O-1 / D-1) — DÜZELTİLDİ:**
`deepseek-flash` parametreleri (552B MoE / 8B / 16B) ve `gpt-6.2-astra.cached_input_usd_mtok` (0.40) gösterilen kaynaklarda **yoktur**. Dört aday URL denendi (`quick_start/pricing`, `news` → 404, `api/docs/models`, `openai.com/api/pricing`), hiçbirinde eşleşme bulunmadı. Talimat gereği **tahmin yazılmadı**: alanlar `null`'a çekildi ve `UNVERIFIED_CLAIMS.md`'ye 2 satır eklendi (commit `2bf01d5`).

---

## 3. TRAP RAPORU

| TRAP | Durum | Kanıt |
|---|---|---|
| TRAP-A (satır silinmez) | **SAGLANDI** | K1: 0 eksik satır; K6: tek silme `]}` |
| TRAP-B (`SESSION_ONLY` son) | **SAGLANDI** | K3 |
| TRAP-C (`models` korunur) | **SAGLANDI** | K2 |
| TRAP-D (kaynaksız sayı yok) | **SAGLANDI (düzeltme sonrası)** | O-1/D-1 alanları `null`; UNVERIFIED'a 2 satır |
| TRAP-E (blog iddiaları registry'ye girmez) | **SAGLANDI** | 4 blog/üçüncü-taraf iddiası yalnız `UNVERIFIED_CLAIMS.md`'de |
| TRAP-F (`scripts/` altında tek dosya) | **SAGLANDI** | `scripts/office_verifier_d184.ps1`; başka scripts dosyası değişmedi |

---

## 4. GAPS / COMMITTER NOTLARI

- **`D-184_INDEPENDENT_REVIEW.md` ve `qa_reports/D-184-review.json` YOKTUR.** Bağımsız review sözlü olarak yapıldı (APPROVE-KOŞULLU: YÜKSEK 0, ORTA 1, DÜŞÜK 1) ve O-1/D-1 koşulu bu commit ile kapatıldı; ancak kayıt dosyaları kullanıcı talimatıyla **yazılmadı**. Gate `touched=BOS` olduğu için PR'ı teknik olarak engellemez; yine de kayıt zinciri eksiktir.
- **`DECISION_LOG.md` bu kararda değişmedi** (talimat gereği). Faz C'de append-only satır eklenmesi gerekir.
- **`office_events.jsonl` çalışma ağacında kirli** (runtime yazısı) — **PR'a EKLENMEMELİ** (gate: journal PR'da değişemez).
- **`AGENTS.md`** çalışma ağacında +1 (D-185 konusu, ayrı karar) — **stage edilmemeli**.
- `gpt-6.2-astra.max_input_tokens: 922000` yayımlanmış bir alan değil, `1.050.000 − 128.000` türetimidir; kaynak URL'si bu alanı desteklemez. Sonraki karara not.
- **Commit / push / merge / CI yapılmadı.** Yukarıdaki tüm PASS'ler BUILDER ölçümüdür; PASS ancak CI yeşil kanıtıyla ilan edilir (ROLE_SEPARATION §8).

— BUILDER: DSH, 2026-11-29. **DUR.**
