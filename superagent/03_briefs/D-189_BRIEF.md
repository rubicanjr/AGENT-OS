# D-189 BRIEF — DISPATCH_FOLLOWUPS: D-188 takip borclari D-a + D-b

## KARAR ID
D-189 (rezerve degil; D-188 kapanis review'unda insan tarafindan bulunan takip borclari)

## ROL
ARCHITECT+BUILDER: devin (otonom mod). VERIFY: GitHub Actions. COMMITTER: kullanici.

## HEDEF
D-188 bagimsiz review'unun iki DUSUK bulgusunu kapatmak:
- D-a: master dalinda yazilan `commit_skipped` olayinin `ev(...)` donusu kontrol edilmiyor; journal yazim disipliniyle tutarsiz (sessiz kayip).
- D-b: detached HEAD'de `rev-parse --abbrev-ref HEAD` ciktisi `"HEAD"` olur -> `"master"` degil -> commit yoluna girer; fail-closed ruhuna aykiri.

## KANIT (on-olcum)
- `tools/office_dispatch.py` 255 satir (limit 260); `ev()` kullanimlari satir 75 kontrolsuz (digerlerinin hepsi `if not ev(...): return jblocked()`).
- Self-test base: 27/27 (R25-R27 dahil).
- `git status --short`: yalniz office_events.jsonl (runtime, PR disi).

## KAPSAM / METOT
- D-b: `br == "HEAD"` -> `hold("branch_detached")` (fail-closed, add/commit CAGRILMAZ).
- D-a: `commit_skipped` ev() cagrisini digerleriyle ayni fail-closed kaliba cevir.
- Yeni regresyon testleri R28 (detached HEAD) + R29 (journal BLOCKED'de commit_skipped ev fail-closed). Test azaltilmaz (TRAP-E).

## DONDURULMUS
`tools/office_dispatch.py` disindaki her sey. Supersession beyani: `office_dispatch.py` limit 260 -> **275** (olculen 269; R28/R29 zorunlu test satirlari; bicim-only sikistirma denendi, mevcut kod/test sikistirilmadi). DECISION_LOG'a Faz C'de yazilacak.

## TRAP
T1-T16 + TRAP-A..E (brief'te okundu). Ozellikle T9 (test gevsetme yok — esitlik YUKSELTILDI: ci_regression office_dispatch 27->29), T6 (verify artefakti CI yazar), T7 (journal'a yalniz sistem).

## LIMIT
| Artefakt | Hedef | Ust sinir |
|---|---:|---:|
| `tools/office_dispatch.py` | 269 | 275 (supersession beyanli) |
| `scripts/office_verifier_d189.ps1` | 113 | 115 |
| `scripts/ci_regression.txt` | 19 | 60 |
| `superagent/03_briefs/D-189_BRIEF.md` | 55 | 90 |
| `superagent/03_briefs/D-189_allowlist.json` | 60 | 80 |

## ARTEFAKT
- `tools/office_dispatch.py` (degisen: D-a fail-closed + D-b detached blok + R28/R29)
- `scripts/office_verifier_d189.ps1` (yeni; bayt-esit D-139 ikamesi)
- `scripts/ci_regression.txt` (degisen: esik 27->29)
- `superagent/03_briefs/D-189_BRIEF.md` (yeni)
- `superagent/03_briefs/D-189_allowlist.json` (yeni)
- `superagent/03_briefs/D-189_REPORT.md` (yeni)
- `superagent/04_docs_memory_context/qa_reports/D-189.json` (yeni)
- `superagent/04_docs_memory_context/qa_reports/D-189-verify.jsonl` (CI/VERIFIER yazar)

## SELF-TEST
`python3 tools/office_dispatch.py --self-test` -> exit 0; beklenen: R1-R27 mevcut testlerin her biri [OK] (degismez), R28 detached HEAD -> FAIL branch_detached + add/commit CAGRILMAZ [OK], R29 commit_skipped ev() fail-closed kalibi kaynaktan [OK]; toplam 29/29.

## CAPABILITY GAPS
yok (kucuk takip borcu kapanisi).

## REDDEDILENLER
D-a/D-b disinda dispatch refaktoru; detached HEAD'de commit'e izin verme secenegi (fail-closed ruhuna aykiri).

## CIKTI
PR; merge kullanicinin; korunan yol (`tools/**`) -> bagimsiz review zorunlu.
