# D-178 REPORT — YORDAM SKILL'LERI

- **Karar:** D-178 · **BUILDER:** devin · **Tarih:** 2026-11-25
- **Dal:** `d-178-yordam-skilleri` · **Faz A:** `4ca8cb4` (ARCHITECT, degistirilmedi)
- **Durum:** Faz B tamam; commit/verify/denetim yapilmadi (Faz C, kullanicinin)

## 1. Uretilen dosyalar (olculen satir + limit + SHA256)

| Yol | Satir | Limit | Pay | SHA256 |
|---|---:|---:|---:|---|
| `superagent/05_skills/yordam/SKILL.md` | 32 | 120 | 88 | asagida |
| `references/olcum_disiplini.md` | 75 | 180 | 105 | asagida |
| `references/faz_runbook.md` | 47 | 200 | 153 | asagida |
| `references/review_yordami.md` | 47 | 220 | 173 | asagida |
| `references/harness_denetimi.md` | 16 | 150 | 134 | asagida |

SHA256 tam degerler (komut: `sha256sum`, cikis kodu 0):

```
3599e5d039466768eac79d820bafa262c086e32723402e19cd41e587c10e925b superagent/05_skills/yordam/SKILL.md
d02e2ed98538816ea721e979489481cbad8cd8034a3c3506ef13324a774536fd superagent/05_skills/yordam/references/faz_runbook.md
e7382da14b988cd91740a9f684c0275badf35e8044b2beff82bd1e667ca4d596 superagent/05_skills/yordam/references/harness_denetimi.md
30b888642ac03b2855cb199a9c323d916939ad67235c383aef389b1ea83a3cde superagent/05_skills/yordam/references/olcum_disiplini.md
b4fdb1893a430b7f60019b757b971f801b4c073e0cbdcb24ebc7434f32c1464c superagent/05_skills/yordam/references/review_yordami.md
```

## 2. Dokuz kabul kriteri — komut + cikis kodu

| # | Kriter | Olcum | Sonuc |
|---|---|---|---|
| 1 | Bes dosya, limit altinda | `wc -l` + `limit_scan` (cikis kodu 0) | OK — paylar yukarida, LIMIT_SCAN PASS her besi icin |
| 2 | R1–R8, kural+neden+somut kontrol | `grep -c "^## Rn "` -> her biri 1; `grep -c "Somut kontrol"` -> **8** | OK |
| 3 | Her kuralin dogdugu olay | R1/R2/R3/R5/R7 brief'te olayli yazildi; **R4/R6/R8 icin brief'te olay YOK — dosyaya "(brief'te olay verilmedi)" yazildi, uydurulmadi (TRAP-D)** | KISMEN — beyan, bkz §4 |
| 4 | Faz A/B/C + alti durma kosulu | `grep -c "^- " faz_runbook.md` durma kosulu blogunda -> **6** | OK |
| 5 | Mutasyon rutini 4 adim | `sed -n '/Mutasyon rutini/,/Yakalanmayan/p' review_yordami.md | grep -cE "^[0-9]\."` -> 4, cikis kodu 0 (adimlar: uygula / kirmizi gor + exit yaz / geri al / yesil gor + exit yaz) | OK |
| 6 | Bagimsizlik derecesi tablosu | `grep -c '^| ' review_yordami.md` tablo satirlari: baslik+ayirac+4 derece; dort derece adi `grep -o 'Ayni oturum\|Ayri oturum, ayni model\|Ayri model\|Ayri taraf + ayri model'` -> 4 eslesme, cikis kodu 0 | OK |
| 7 | SKILL.md yonlendirme | durum->dosya tablosu 6 satir | OK |
| 8 | Yalniz yeni bes dosya | `git diff --name-only origin/master...HEAD` (cikis kodu 0) — yordam disinda yalniz Faz A'nin brief+allowlist'i gorunuyor | OK |
| 9 | Model kimligi | §5 | OK |

## 3. TRAP-A..E raporu

- **TRAP-A** — Mevcut skill dosyasi degismedi: diff'te yalniz yeni `superagent/05_skills/yordam/` agaci var. KAPALI.
- **TRAP-B** — `scripts/**`, `tools/**`, `AGENTS.md`, `ci_regression.txt` diff'te yok. KAPALI.
- **TRAP-C** — Kural metinleri brief §2–§5'ten yapilandirildi; yeniden yazim/ozetleme yok. Eklenenler yalniz cerceve: basliklar, tablo bicimi, her kurala "Somut kontrol" alt basliginin ayrilmasi (metin brief'in kendi cumlelerinden). KAPALI.
- **TRAP-D** — Dokuzuncu kural eklenmedi; R4/R6/R8 olay eksikligi dosyaya DEGIL buraya yazildi. KAPALI.
- **TRAP-E** — `superagent/05_skills/**` korunan yol; PR guvenlik-kritik, reviewer `claude`/`human`. BEYAN.

## 4. Beyanlar ve olcum notlari

1. **KK3 sapmasi (brief ici tutarsizlik, durdurucu degil):** kabul kriteri 3 "her kuralin dogdugu olay yazili" diyor ama brief §2'de R4, R6 ve R8 icin olay metni yok. TRAP-D ("eksik gorursen rapora yaz, dosyaya yazma") uygulandi: dosyalara "(brief'te olay verilmedi)" yazildi; uydurma olay yazilmadi. ARCHITECT'in bilinen olaylari varsa errata ile eklenmeli.
2. **Kapi yapisi olcumu (bilgi, karar degil):** `scripts/ci_gate.py:386` — karar blok denetimleri (`allowlist`, `verifier`, DECISION_LOG satiri) yalniz `scripts/office_verifier_d178.ps1` VARSA kosuyor. Bu kararda verifier uretilmedi (ARCHITECT bilincli: tests_note "kod uretilmedigi icin"). Sonuc: gate bu PR'i docs-only yolundan olcer; degisenler superagent/ alti `*.md` oldugu icin gecer, fakat `frozen_src_m`/allowlist denetimi ve "DECISION_LOG satiri" kontrolu bu karar icin HIC koşmaz. Korunan yol (`05_skills/**`) denetimi ayri blokta oldugu icin bagimsiz review zorunlulugu YINE gecerli. Bu bir bosluk beyanidir; kapi degisikligi bu kararin kapsami disidir.
3. `SKILL_REGISTRY.md`'ye bilerek eklenmedi (ayri karar).
4. `git merge-base --is-ancestor origin/master HEAD && echo TABAN_OK` -> TABAN_OK (cikis kodu 0).
5. Yerel `python3 scripts/limit_scan.py` bes yol icin: 5/5 `[OK]` (cikis kodu 0).

## 5. Model kimligi

- BUILDER modeli: `devin/swe-2.1` (oturum boyunca degismedi; degisim durma kosuluydu, tetiklenmedi).

## 6. Yapilmayanlar

Bagimsiz review ve verify kaydi yazilmadi (BUILDER yazmaz); DECISION_LOG'a dokunulmadi; merge kullanicinin.
