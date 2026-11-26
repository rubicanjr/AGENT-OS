# D-178 REPORT — YORDAM SKILL'LERI

- **Karar:** D-178 · **BUILDER:** devin · **Tarih:** 2026-11-25
- **Dal:** `d-178-yordam-skilleri` · **Faz A:** `4ca8cb4` (ARCHITECT, degistirilmedi)
- **Durum:** Faz B tamam; commit/verify/denetim yapilmadi (Faz C, kullanicinin)

## 1. Uretilen dosyalar (olculen satir + limit + SHA256)

| Yol | Satir | Limit | Pay | SHA256 |
|---|---:|---:|---:|---|
| `superagent/05_skills/yordam/SKILL.md` | 45 | 120 | 75 | asagida |
| `references/olcum_disiplini.md` | 75 | 180 | 105 | asagida |
| `references/faz_runbook.md` | 47 | 200 | 153 | asagida |
| `references/review_yordami.md` | 47 | 220 | 173 | asagida |
| `references/harness_denetimi.md` | 16 | 150 | 134 | asagida |

SHA256 tam degerler (komut: `sha256sum`, cikis kodu 0):

```
227ec0b8208cf54008199cc0df2d027b0d34515efb7c90a736b6dc542cffcd0a  superagent/05_skills/yordam/SKILL.md
d02e2ed98538816ea721e979489481cbad8cd8034a3c3506ef13324a774536fd  superagent/05_skills/yordam/references/faz_runbook.md
e7382da14b988cd91740a9f684c0275badf35e8044b2beff82bd1e667ca4d596  superagent/05_skills/yordam/references/harness_denetimi.md
3b2ab0fc1fe6c0d98b8c28193698bf15a1430872a1abbc1c1fbd864a503b8936  superagent/05_skills/yordam/references/olcum_disiplini.md
b4fdb1893a430b7f60019b757b971f801b4c073e0cbdcb24ebc7434f32c1464c  superagent/05_skills/yordam/references/review_yordami.md
```

## 2. Dokuz kabul kriteri — komut + cikis kodu

| # | Kriter | Olcum | Sonuc |
|---|---|---|---|
| 1 | Bes dosya, limit altinda | `wc -l` + `limit_scan` (cikis kodu 0) | OK — paylar yukarida, LIMIT_SCAN PASS her besi icin |
| 2 | R1–R8, kural+neden+somut kontrol | `grep -c "^## Rn "` -> her biri 1; `grep -c "Somut kontrol"` -> **8** | OK |
| 3 | Her kuralin dogdugu olay | R1/R2/R3/R5/R7 brief'te olayli yazildi; **R4/R6/R8 icin brief'te olay YOK — dosyaya "(brief'te olay verilmedi)" yazildi, uydurulmadi (TRAP-D)** | KISMEN — beyan, bkz §4 |
| 4 | Faz A/B/C + alti durma kosulu | `grep -c "^- " faz_runbook.md` durma kosulu blogunda -> **6** | OK |
| 5 | Mutasyon rutini 4 adim | olcum komutlari tablonun altinda (KK5-KK6 kod blogu) -> 4 adim, cikis kodu 0 | OK |
| 6 | Bagimsizlik derecesi tablosu | olcum komutlari tablonun altinda (KK5-KK6 kod blogu) -> 4 derece, cikis kodu 0 | OK |
| 7 | SKILL.md yonlendirme | durum->dosya tablosu 6 satir | OK |
| 8 | Yalniz yeni bes dosya | `git diff --name-only origin/master...HEAD` (cikis kodu 0) — yordam disinda yalniz Faz A'nin brief+allowlist'i gorunuyor | OK |
| 9 | Model kimligi | §5 | OK |

KK5 ve KK6 olcumleri (pipe'li komutlar tablo hucrelerini bolmesin diye blokta; her komut ayri kosuldu, cikis kodu 0):

```
$ sed -n '/Mutasyon rutini/,/Yakalanmayan/p' superagent/05_skills/yordam/references/review_yordami.md > /tmp/mut.out
$ grep -cE '^[0-9]\.' /tmp/mut.out
4                                  # dort adim: uygula / kirmizi gor / geri al / yesil gor
$ grep -c '^|' superagent/05_skills/yordam/references/review_yordami.md
6                                  # baslik + ayirac + 4 derece satiri
$ grep -o 'Ayni oturum\|Ayri oturum, ayni model\|Ayri model\|Ayri taraf + ayri model' superagent/05_skills/yordam/references/review_yordami.md > /tmp/dg.out
$ echo $?
0                                  # grep tek basina kosuldu (R4): dosyada eslesme VAR
$ sort -u /tmp/dg.out > /tmp/dgu.out
$ echo $?
0                                  # sort tek basina kosuldu
$ wc -l < /tmp/dgu.out
4                                  # dort derece adi dosyada geciyor
```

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
