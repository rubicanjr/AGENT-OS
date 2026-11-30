# D-188 BRIEF — DISPATCH DONE SEMANTIGI (master-da-koşan dispatch için)

**Karar:** D-188 · **Faz A yazari:** ARCHITECT (DSH) · **Tarih:** 2026-11-30
**Dal:** `d-188-dispatch-done-semantics` · **Taban:** `origin/master` = `7486d12` (PR #34 merge)
**Tur:** Kod. Davranis duzeltmesi; güvenlik yuzeyi degismez.

> **Kapsam notu:** Bu karar `tools/office_dispatch.py`'i degistirir — **korunan yol** (`ci_protected_paths.txt:10`) → **bagimsiz review kaydi ZORUNLU**.

---

## 0. NEDEN — OLCULEN KOK NEDEN

D-186/D-187 merge edildi; `frozen_src_m` engeli kalkti. Ofisten `DISPATCH` (D-186) artık verifier'i **geciyor** (`verifier gate=ALLOW`, `commit_auth ALLOW`, `git_add exit=0`) — ama zincir **DONE'a ulasamiyor**:

**Olculen (2026-11-30 10:22, master `7486d12`):**
```
{"verdict": "FAIL", "steps": ["dispatch_start:WRITTEN",
 "TRANSITION:IN_PROGRESS:WRITTEN", "TRANSITION:IN_PROGRESS:WRITTEN",
 "gate:ALLOW", "log:skipped", "git_add:0",
 "TRANSITION:IN_PROGRESS:WRITTEN", "git_commit:1",
 "TRANSITION:ON_HOLD:WRITTEN"], "reason": "git_commit_failed"}
```

**Kok neden:** `office_dispatch.py:74` yalniz **tek** durumu bilir: `rc != 0 and "nothing to commit" not in o`. Iki farkli senaryo ayni kapidan FAIL'e dusuyor:

| Senaryo | rc | cikti | Dogru sonuc | Mevcut sonuc |
|---|---|---|---|---|
| **A — staged bos** (kararin dosyalari zaten commit'li; D-186'nin durumu) | 1 | "nothing to commit" | **DONE** (is bitmis) | DONE ✓ (zaten istisnali) |
| **B — master dalinda yerel_kapi RED** (ajan master'a commit edemez; AGENTS.md §1) | 1 | "[IHLAL] yerel ajan 'master' dalina commit edemez" | **bilincli sonuc** — dispatch'i *bagimsiz izleme kipi* olarak tamamlamak | `git_commit_failed` FAIL |

**Gercek durum:** Ofis, master checkout'unda calisiyor (OFIS_AC ana dal uzerinde). Dispatch'in commit adimi **yalniz feature dalinda anlamli**. Master'da kosuldugunda zincirin geri kalanı (audit → DONE) **henuz gecerli bir olcumken** atlanıyor.

## ROL

**ARCHITECT** (bu tur). Faz B'de yalniz `tools/office_dispatch.py` degisir.

## HEDEF

`run_dispatch`, commit adiminin **neden** basarisiz oldugunu ayirt etsin: (1) "staged bos" → DONE, (2) "commit yetkisi yok (master)" → **bilincli SKIP_COMMIT sonucu**: audit ve DONE yine kosar, `reason=None`, `verdict=PASS` ve `detail`'de "commit_skipped: master dal" beyani. (3) Diger her hata → mevcut `hold` davranisi.

## KANIT

| Olcum | Deger |
|---|---|
| `tools/office_dispatch.py` satir | **221** |
| self-test | **24/24**, exit 0 |
| `:74` mevcut kosul | `rc != 0 and "nothing to commit" not in o` |
| master'da `git status --porcelain` staged | **bos** (=[]; dispatch'in kendi git_add'i sonrasi temiz) |
| D-186 dispatch gecerli olcum | `verifier gate=ALLOW` → `git_commit:1` → `git_commit_failed` |
| `yerel_kapi.py` master kurali | "yerel ajan 'master' dalina commit edemez (RED kip)" |
| `ci_regression.txt` | `office_dispatch 24` |

## DONDURULMUS

`tools/office_stream.py` · `tools/office_view.py` · `tools/office_control.py` · `tools/role_gate.py` · `tools/independent_audit.py` · `tools/yerel_kapi.py` · `office3d/**` · `scripts/**` (yalniz `office_verifier_d188.ps1` + `ci_regression.txt` haric) · `AGENTS.md` · `office_events.jsonl` · `_to_delete/` · `.github/**`

## TRAP LISTESI

- **TRAP-A:** `yerel_kapi.py` DEGISTIRMEZ — master-commit yasagi korunur (§1). Dispatch yalniz **o yasagin sonucunu dogru yorumlar**.
- **TRAP-B:** "nothing to commit" **bilincli istisna** kalir; genisletilmez.
- **TRAP-C:** SKIP_COMMIT yalniz **master** dalinda; feature dalinda davranis bugunkuyle AYNI (commit kosar, DONE'a gider).
- **TRAP-D:** Korunan yol → bagimsiz review kaydi zorunlu.
- **TRAP-E:** Mevcut 24 test **silinmez/gevsetilmez**; yeni testler eklenir.
- **TRAP-F:** `scripts/` altinda yalniz `office_verifier_d188.ps1` + `ci_regression.txt` (esik).

## 1. TASARIM — TEK KARAR

```python
# mevcut:
for cmd in (stage, ["git","commit",...]):
    rc, o = run(cmd); ...
    if rc != 0 and "nothing to commit" not in o: return hold("git_%s_failed" % cmd[1])

# yeni: commit adimi AYRI; uc sonuc
#   (1) rc==0                      -> normal yol (DONE'a gider)
#   (2) rc!=0, staged bos          -> DONE (is zaten bitmis; detail='nothing to commit')
#   (3) rc!=0, master dalinda      -> SKIP_COMMIT: audit+DONE kosar, PASS, detail='commit_skipped'
#   (4) diger                      -> hold (degismedi)
```

**Gerekce:** (2) zaten istisnali; (3) icin dal okumasi `git rev-parse --abbrev-ref HEAD` ile tek komut, ag yok; `master` sabitine baglanir (D-131/§5 "commit ASLA otomatik" ilkesiyle uyumlu: master'da commit **denemez bile** — denemeden once dal kontrol edilir, hata mesaji cozumlenmez).

**Kesin kural:** commit adimi **yalniz dal != master iken kosulur**; master'da `git_add`/`git_commit` **hic cagrilmaz** ve `detail='commit_skipped: master branch'` ile journal'a tek COMMITTER olayi yazilir. Bu, yerel_kapi'nin RED mesajini cozumleme **girimi (parse)** gerektirmez — daha az kirilgan.

## 2. OLCULEN RISKLER

| Risk | Degerlendirme |
|---|---|
| master'da yanlislikla commit | **Azalir**: bugun commit *deneniyor* (rc=1 aliniyor); yeni tasarimda hic denenmiyor |
| feature dalda davranis degisimi | **YOK** (TRAP-C); mevcut 24 test korur |
| SKIP_COMMIT'in kotuye kullanimi (hic commit atmadan PASS) | Sadece `dal==master`'da; dal adi `git rev-parse` ile olculur, tahmin degil |
| Journal karisikligi | Yeni olaylar D-186 semasiyla (`TRANSITION:IN_PROGRESS`, detail'de beyan) |

## 3. LIMIT + HEDEF

| Dosya | Limit | Hedef | Gerekce |
|---|---:|---:|---|
| `tools/office_dispatch.py` | 245 | ≤240 | Taban 221 + ~15 satir; pay birakilir |
| `scripts/office_verifier_d188.ps1` | 115 | 113 | Sablon sabit |
| `scripts/ci_regression.txt` | 60 | ≤55 | Esik 24 → 27 |
| `superagent/03_briefs/D-188_BRIEF.md` | 180 | ≤175 | Bu dosya |
| `superagent/03_briefs/D-188_allowlist.json` | 80 | ≤75 | — |
| `superagent/03_briefs/D-188_REPORT.md` | 250 | — | Faz B |
| `superagent/03_briefs/D-188_INDEPENDENT_REVIEW.md` | 200 | — | REVIEWER yazar |
| `superagent/00_charter/DECISION_LOG.md` | 250 | — | Faz C, yalniz ekleme |
| `qa_reports/D-188.json` | 40 | — | 8 kriter |
| `qa_reports/D-188-verify.jsonl` | 60 | — | VERIFIER yazar |
| `qa_reports/D-188-review.json` | 40 | — | REVIEWER uretir |

## 4. SELF-TEST LISTESI (yeni)

Mevcut D1-D14 + R15-R24 **korunur**. Eklenen:

- **R25** — dal=master iken `git_add`/`git_commit` **cagrilmaz**; `commit_skipped` COMMITTER olayi yazilir; zincir audit → DONE'a gider; `verdict=PASS`, `reason=None`.
- **R26** — dal != master iken davranis **degismez** (commit kosar; "nothing to commit" DONE'a goturur; diger hata hold).
- **R27** — staged-bos senaryosu (feature dal taklidi) → DONE, `detail='nothing to commit'`.

**Beklenen toplam: 27** (24 + 3). `ci_regression.txt` esigi **27**.

## 5. ARTEFAKT LISTESI (tek tek)

1. `superagent/03_briefs/D-188_BRIEF.md` — ARCHITECT.
2. `superagent/03_briefs/D-188_allowlist.json` — ARCHITECT.
3. `scripts/office_verifier_d188.ps1` — ARCHITECT, bayt-esit.
4. `tools/office_dispatch.py` — BUILDER, limit 245.
5. `scripts/ci_regression.txt` — BUILDER, esik 24 → 27.
6. `superagent/03_briefs/D-188_REPORT.md` — BUILDER.
7. `qa_reports/D-188.json` — BUILDER self-report.
8. `superagent/03_briefs/D-188_INDEPENDENT_REVIEW.md` — REVIEWER.
9. `qa_reports/D-188-review.json` — REVIEWER.
10. `qa_reports/D-188-verify.jsonl` — VERIFIER.
11. `superagent/00_charter/DECISION_LOG.md` — Faz C, ekleme.

## 6. KABUL KRITERLERI

1. `python tools/office_dispatch.py --self-test` exit 0, **OK >= 27**.
2. `scripts/ci_regression.txt` esigi **27**, diger satirlar degismemis.
3. `office_verifier_d188.ps1` bayt-esit; `verifier_copy_check.py` exit 0.
4. `office_view` + `office_stream` self-test exit 0.
5. `stream.emit` imzasi ve sema degismemis.
6. **master dalindan dispatch** → `verdict=PASS`, `detail`'de `commit_skipped` beyani, journal'da DONE olayi.
7. `office_stream.py`/`office_view.py`/`office_control.py`/`yerel_kapi.py` **degismemis**.
8. Limitler asilmadi.

## 7. CAPABILITY GAPS

- `[CAPABILITY_GAP: master_commit_yasagi_tasarimsal]` — master'da commit yapilamaz; bu karar onu "hata" olmaktan cikarip bilincli kipa cevirir, yasagi **kaldir**maz.

## 8. REDDEDILENLER

| Istek | Neden |
|---|---|
| `yerel_kapi.py`'de master istisnasi | §1 yasagi tasarimsal; gevsetilemez (TRAP-A) |
| Dispatch'i her dalda commit'e zorlamak | master'da COMMITTER = kullanici; ajan degil |
| "nothing to commit" mesajini cozumleme | kirilgan; dal kontrolu daha guvenli |

## 9. BEYAN

- Korunan yol → **bagimsiz review kaydi zorunlu**; reviewer `human` (claude aboneligi yok; D-187 deseni).
- Bu karar merge edilince **ofisten tam karar dongusu** calisir: status/health/verify/dispatch/gate hepsi; DONE sahneye dusen standart akis olur.
- Sonraki karar **D-126** (ofis chat) — bu karar onun onkosulu degil, ama sahne geribildirimini tamamlar.

## 10. ERRATA — LIMIT SUPERSESSION (Faz B kapanis, 2026-11-30)

**Karar:** `tools/office_dispatch.py` limiti **245 -> 260** (supersession).

| Olcum | Deger |
|---|---|
| Taban `7486d12` | 221 |
| Faz B sonrasi | **255** (eski limit 245 = **asim +10**) |
| Yeni limit | **260** (pay 5) |

**Gerekce:** R25-R27 testleri zorunlu (§4); TRAP-E test silinemez/gevsetilemez; R25/R26 ampirik ayrisiyor (master: yalniz `rev-parse`; feature: `+add+commit`); kod sikistirma **YAPILMADI** — 255 satirin tamami islevsel.

**Kapsam:** Yalniz bu dosya. Diger dort dosya limit icinde (`verifier` 113/115, `ci_regression` 18/60, bu brief ≤180, `allowlist` 63/80). **Kayit:** `DECISION_LOG.md`'ye **Faz C'de** yazilacak.

---

— ARCHITECT: DSH, 2026-11-30. **Faz A sonu. DUR.**
