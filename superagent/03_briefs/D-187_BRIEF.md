# D-187 BRIEF — AGENTS.md §9 TEK CUmLELIK ISTISNASI

**Karar:** D-187 · **Faz A yazari:** ARCHITECT (DSH) · **Tarih:** 2026-11-29
**Dal:** `d-187-agents-md-istisna` · **Taban:** `master` / `origin/master` = `75d671d` (PR #33 merge)
**Tur:** Dokuman/kural. **Kod uretilmez.** Tek dosyada tek satir eklenir.

---

## 0. NEDEN — OLCULEN GEREKCE

`AGENTS.md` §9 bugun her yanitin "Gercek Durum (kanita bagli)" bloguyla baslamasini zorunlu tutuyor. Bu kural, **tek cumlelik** alisverislerde (selamlasma, "orda misin", onay/ret) kanit toplama zincirini tetikliyor.

**Olculen ornek (2026-11-27, bu depo):** "orda misin" sorusuna §9 geregi kanit toplanmaya baslandi; **~7 dakika ve ~108.000 token** harcandi, **hicbir dosya degismedi**. Ucretsiz katman kapasitesinin sinirli oldugu bir rejimde bu, dogrudan is kaybi.

**Ikinci gerekce:** Bu, D-186'dan beri **fiili bir blokaj** haline geldi. `AGENTS.md` satiri calisma agacinda commit'siz durdugu icin `ci_gate --frozen-only` her kararda `frozen_src_m=1` veriyor; `office_verifier_d186.ps1` `FAIL frozen_src_m` ile duruyor, `office_dispatch.py` `gate_exit_missing` alip `ON_HOLD`'a dusuyor. Yani **ofisten karar isletme yolu kapali**. Bu kural kapatildiginda agac temizlenir ve E2 esigi acilir.

## ROL

**ARCHITECT** (bu tur). Faz B'de yalniz `AGENTS.md`'ye tek satir eklenir. Yetki disi istek gelirse REDDET.
**Korunan yol:** `AGENTS.md` `scripts/ci_protected_paths.txt:1` → **bagimsiz review kaydi ZORUNLU**.

## HEDEF

§9'a, "Gercek Durum" blogunun **tek cumlelik** alisverislerde zorunlu olmadigini soyleyen **tek bir alt madde** eklemek; kuralin govdesi **degismeden** kalir.

Eklenecek metin (birebir, `AGENTS.md:134` olarak girer):

```
  - Istisna: selamlasma, durum sorusu ve onay/ret gibi **tek cumlelik** alisverislerde "Gercek Durum" blogu zorunlu degildir; kanit yukumlulugu yalniz dosya degistiren, olcum bildiren ya da karar iceren cevaplar icin gecerli kalir ("kisa cevap" diye genellestirilmez).
```

## KANIT

| Olcum | Deger |
|---|---|
| `AGENTS.md` taban satir (master `75d671d`) | **137** |
| Eklenen satir | **+1** → 138 |
| Silinen satir | **0** |
| Degisen bolum | yalniz §9 |
| `git diff --numstat` (mevcut agac) | `1 0 AGENTS.md` |
| Korunan yol | `scripts/ci_protected_paths.txt:1` = `AGENTS.md` |
| Mevcut kapanmis karar sayisi | D-186'ya kadar (DECISION_LOG 231 satir) |
| `D-187` kullanilmis mi | **0** (DECISION_LOG ve briefs tarandi) |

## DONDURULMUS

`scripts/**` (yalniz `office_verifier_d187.ps1` haric) · `tools/**` · `office3d/**` · `superagent/05_skills/**` · `superagent/00_charter/*` (DECISION_LOG haric) · `.github/**` · `office_events.jsonl` · `_to_delete/` · `MEMORY.md` · `UNVERIFIED_CLAIMS.md` · tum diger karar artefaktlari.

## TRAP LISTESI

- **TRAP-A:** Kuralin kapsami **DARALTILMAZ**. Dosya degistiren, olcum bildiren ya da karar iceren her yanit kanit tasimaya devam eder.
- **TRAP-B:** "Kisa cevapta kanit gerekmez" diye **GENELLESTIRILMEZ**; yalniz `tek cumlelik` alisverisler kapsanir. Metin bu siniri acikca yazar.
- **TRAP-C:** `AGENTS.md`'nin **baska hicbir bolumune** dokunulmaz; §9'un diger dort maddesi degismez.
- **TRAP-D:** Korunan yol → bagimsiz review kaydi olmadan `gate` YESIL OLMAZ.
- **TRAP-E:** Bu karar **kod degistirmez**; `ci_regression.txt`'e satir **EKLENMEZ**.

## 1. KAPSAM VE LIMITLER

| Dosya | Islem | Limit |
|---|---|---:|
| `AGENTS.md` | **+1 satir** (§9 alt madde) | 145 |
| `scripts/office_verifier_d187.ps1` | YENI (D-139 sablonu, bayt-esit) | 115 |
| `superagent/03_briefs/D-187_BRIEF.md` | YENI | 150 |
| `superagent/03_briefs/D-187_allowlist.json` | YENI | 80 |
| `superagent/03_briefs/D-187_REPORT.md` | Faz B | 200 |
| `superagent/03_briefs/D-187_INDEPENDENT_REVIEW.md` | REVIEWER yazar | 200 |
| `superagent/00_charter/DECISION_LOG.md` | Faz C, YALNIZ EKLEME | 250 |
| `qa_reports/D-187.json` | 8 kriter, 5/3/0 | 40 |
| `qa_reports/D-187-verify.jsonl` | VERIFIER yazar | 60 |
| `qa_reports/D-187-review.json` | REVIEWER uretir | 40 |

`limit_note`: `AGENTS.md` 137 → hedef 138 (pay 7). Sayilar Faz B'de teslimde **yeniden olculur** (INC-06).

## 2. ARTEFAKT LISTESI (tek tek sayili)

1. `superagent/03_briefs/D-187_BRIEF.md` — ARCHITECT.
2. `superagent/03_briefs/D-187_allowlist.json` — ARCHITECT.
3. `scripts/office_verifier_d187.ps1` — ARCHITECT, bayt-esit.
4. `AGENTS.md` — BUILDER, **+1/−0**.
5. `superagent/03_briefs/D-187_REPORT.md` — BUILDER.
6. `superagent/04_docs_memory_context/qa_reports/D-187.json` — BUILDER self-report.
7. `superagent/03_briefs/D-187_INDEPENDENT_REVIEW.md` — REVIEWER (BUILDER YAZMAZ).
8. `superagent/04_docs_memory_context/qa_reports/D-187-review.json` — REVIEWER (BUILDER YAZMAZ).
9. `superagent/04_docs_memory_context/qa_reports/D-187-verify.jsonl` — VERIFIER (BUILDER YAZMAZ).
10. `superagent/00_charter/DECISION_LOG.md` — Faz C, YALNIZ EKLEME.

## 3. KABUL KRITERLERI

1. `git diff --numstat -- AGENTS.md` → **`1 0`** (1 ekleme, **0 silme**).
2. `AGENTS.md` icinde `## 9. Iletisim` basligi ve **mevcut dort madde** aynen duruyor (metin karsilastirmasi).
3. Eklenen satir §9'un **alt maddesi** olarak girer (iki bosluk girinti) ve "tek cumlelik"/"genellestirilmez" sinirlarini acikca yazar (TRAP-B).
4. `scripts/office_verifier_d187.ps1`, `office_verifier_d139.ps1`'in yalniz `D-139 -> D-187` ikamesiyle **bayt-esit** kopyasidir; `python scripts/verifier_copy_check.py` exit 0.
5. `AGENTS.md`'nin diger bolumleri degismemis (`git diff` yalniz §9 hunks).
6. `ci_regression.txt` **degismemis** (kod yok).
7. Limitler asilmadi.

## 4. TRAP RAPORU BEKLENTISI

Faz B raporunda TRAP-A..E tek tek "SAGLANDI/ACIK" olarak yazilir; kanit olarak `git diff` hunks ve `numstat` verilir.

## 5. CAPABILITY GAPS

- `[CAPABILITY_GAP: kural_metni_otomatik_test_edilemez]` — Markdown kuralinin **anlamsal** uygulanmasi mekanik olarak test edilemez; yalniz satir varligi ve bicim olculur.

## 6. REDDEDILENLER

| Istek | Neden reddedildi |
|---|---|
| `AGENTS.md`'de baska bolum duzenlemesi | Tek satir kapsami; kapsam genisletme yasak |
| Kuralin tamamen kaldirilmesi | §9'un kanit yukumlulugu korunmali (TRAP-A) |
| Ofis/3D kodu degisikligi | Bu karar yalniz kural metni; ayri karar |
| `ci_regression.txt` guncellemesi | Kod yok (TRAP-E) |

## 7. BEYAN

- Bu karar **korunan yol** degistirir → **bagimsiz review kaydi zorunlu**.
- `D-186` dersi: `claude` aboneligi sona erdigi icin kritik review icin defterde pratikte yalniz `human` kaldi; review kaydi `human` kimligiyle ve **insan onayina** dayanmalidir.
- Bu karar tamamlandiginda **E2 esigi** acilir: calisma agaci temizlenir, `office_verifier_d*` ve `office_dispatch.py` ofisten kosabilir hale gelir. Bu, D-186'nin sahne kanitinin da onkosuludur.

— ARCHITECT: DSH, 2026-11-29. **Faz A sonu. DUR.**
