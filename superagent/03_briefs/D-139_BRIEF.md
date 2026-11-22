# D-139 BRIEF — CI_VERIFIER + OTONOM_MOD

## KARAR ID
D-139 · CI verifier (GitHub Actions) + otonom mod (Devin = BUILDER + COMMITTER, kullanici = veto).

## ROL
ARCHITECT + BUILDER: Devin (bulut ajani), tek oturum; Faz A -> B arasi onay beklenmez (kullanici karari 2026-11-22).
VERIFIER: GitHub Actions. Bagimsiz review: ayri Devin oturumu. COMMITTER: Devin (kosullu).

## HEDEF
Kullanicinin elle kostugu Faz C'yi (verifier + commit) bagimsiz ve otomatik bir kapiya tasimak: her PR ve `master` push'unda
ubuntu + windows-latest uzerinde olcum; verifier'lara kayit yazmayan `-DryRun`; errata E2'nin kapatilmasi (FAIL olcumu kayda gecer);
sozlesmenin (AGENTS.md, ROLE_SEPARATION.md) otonom moda cekilmesi; `OFIS_AC`'nin guncellemeyi kendiliginden almasi.
Kanit: Actions run URL'si (iki job yesil), E2 testi E1-E9, bagimsiz review bulgu listesi.

## KANIT
- Repoda CI yok: `.github/workflows` bulunmuyor (olcum, master `a11c484`).
- Errata E2: `qa_reports/D-129.json` errata listesi; `scripts/office_verifier_d129.ps1` yalniz `$need -and $all` iken kayit ekliyor, FAIL'de eklemiyor.
- Gate SON kaydi okur: `tools/role_gate.py` `_last()` + self-test R12.
- `node --check a.js b.js` yalniz ilk dosyayi denetler (D-138 olcumu).
- Yerel taban olcumu (Linux, Python 3.10.12, node v24.22.2): 13/13 self-test exit 0, CORS 7/7, 4 JS exit 0, journal SHA `6d196e4a...4f4c` once=sonra.
- PowerShell bu VM'de YOK -> `.ps1` degisiklikleri yalniz CI windows job'unda dogrulanir. [CAPABILITY_GAP: windows_masaustu_dogrulanmadi]

## DONDURULMUS
`tools/**`, `office3d/**`, `scripts/ofis_bootstrap.ps1`, `scripts/ofis_doktor.ps1`, `scripts/office_verifier_d116..d135.ps1` (10 dosya),
`scripts/office_control_cors_test.py`, `office_events.jsonl`, `superagent/**` (allowlist `unfrozen`'da sayilanlar haric).
Not: `role_gate.py` DEGISMEZ; otonom mod sozlesme + CI ile kurulur.

## TRAP LISTESI
- T1 donmus dosyaya 0 satir (CI `frozen_src_m` ile olcer). - T2 QA 5/3/0. - T3 placeholder yok. - T4 olculmeyen sayi yok.
- T5 limit payi. - T6 verify kaydi yalniz CI yesil kanitiyla. - T7 testler journal'a yazmaz (SHA once=sonra). - T9 test gevsetilmez.
- T13 yeni bagimlilik yok (runner'daki python/node/git; `actions/checkout` commit SHA'ya sabitli). - T16 secret/token yok.
- TRAP-CI1: workflow'da `pull_request_target` YOK, `secrets.*` YOK, `permissions: contents: read`, `persist-credentials: false`.
- TRAP-CI2: `${{ }}` ifadesi `run:` icine gomulmez (yalniz `env:`); dal adi regex ile dogrulanir.
- TRAP-CI3: E2 testi gercek `*-verify.jsonl`'a YAZMAZ (`-TestDir`, repo ici gecici dizin).

## LIMIT + HEDEF
| Dosya | Limit | Olculen |
|---|---|---|
| `.github/workflows/verify.yml` | <=50 | 41 |
| `scripts/ci_verify.sh` | <=45 | 35 |
| `scripts/ci_verify.ps1` | <=65 | 52 |
| `scripts/office_verifier_d139.ps1` | <=115 | 103 |
| `scripts/office_verifier_e2_test.ps1` | <=60 | 50 |
| `scripts/ofis_ac.ps1` | <=90 | 81 (onceki 54) |
| `AGENTS.md` | <16384 byte | 13796 byte (CI olcer) |
D-129 kod limitleri (6 dosya) allowlist'te korunur; kod dosyasi degismez.

## ARTEFAKT LISTESI (tek tek sayili)
1. `.github/workflows/verify.yml` — YENI, CI tanimi.
2. `scripts/ci_verify.sh` — YENI, ubuntu olcumu.
3. `scripts/ci_verify.ps1` — YENI, windows olcumu.
4. `scripts/ci_regression.txt` — YENI, 13 modul listesi.
5. `scripts/office_verifier_d139.ps1` — YENI, `-DryRun` / `-BaseRef` / `-TestDir` + E2.
6. `scripts/office_verifier_e2_test.ps1` — YENI, E1-E9.
7. `scripts/ofis_ac.ps1` — acilista `git pull --ff-only origin master`.
8. `AGENTS.md` — OTONOM MOD.
9. `superagent/00_charter/ROLE_SEPARATION.md` — §8 eklendi.
10. `superagent/00_charter/DECISION_LOG.md` — tek D-139 satiri.
11. `superagent/03_briefs/D-139_BRIEF.md` — bu dosya.
12. `superagent/03_briefs/D-139_allowlist.json`.
13. `superagent/03_briefs/D-139_REPORT.md`.
14. `superagent/04_docs_memory_context/qa_reports/D-139.json` — QA self-report.
15. `superagent/04_docs_memory_context/qa_reports/D-139-verify.jsonl` — CI yesilden SONRA, `verifier_actor="github-actions"`.
16. `agentos22-23.11.md` — saatlik calisma gunlugu (kullanici istegi).

## SELF-TEST LISTESI
- C1 ubuntu: 13 modul `--self-test` exit 0. - C2 ubuntu: CORS testi exit 0. - C3 ubuntu: her `office3d/*.js` AYRI `node --check` exit 0 (>=4 dosya).
- C4 ubuntu: AGENTS.md <16384 byte. - C5 ubuntu + windows: journal SHA once=sonra; calisma agaci temiz.
- W1 windows: PS surumu 5.x. - W2: tum `scripts/*.ps1` `Parser::ParseFile` hata 0 (>=16 dosya). - W3: 13 self-test + CORS Windows'ta exit 0.
- W4: `office_verifier_d139.ps1 -DryRun -BaseRef origin/master` exit 0 (limitler, `frozen_src_m=0`, testler, journal SHA).
- E1 PASS olcum -> 1 PASS kaydi. - E2 PASS tekrar -> yeni kayit yok. - E3 `-DryRun` + FAIL -> exit 1, dosya degismez.
- E4 PASS varken FAIL olcum -> FAIL kaydi eklenir, son kayit FAIL. - E5 FAIL kaydinda `pass=false` check var. - E6 ilk kayit korunur.
- E7 `-DryRun` + PASS -> kayit sayisi ayni. - E8 FAIL sonrasi PASS -> PASS eklenir. - E9 repo disi `-TestDir` -> exit 2.

## CAPABILITY GAPS
- [CAPABILITY_GAP: otonom_committer_equals_builder] · [CAPABILITY_GAP: ci_tanimi_pr_icinden] · [CAPABILITY_GAP: branch_protection_yok]
- [CAPABILITY_GAP: verify_kaydi_imzasiz] · [CAPABILITY_GAP: ofis_ac_auto_pull_guveni] (ayrinti: ROLE_SEPARATION §8)
- [CAPABILITY_GAP: windows_masaustu_dogrulanmadi] — `ofis_ac.ps1` gercek masaustunde kosulmadi; CI yalniz parse eder (sunucu/tarayici baslatmaz).
- [CAPABILITY_GAP: eski_verifierlar_dryrun_yok] — d116..d135 verifier'lari donmus; `-DryRun` ve E2 duzeltmesi yalniz d139 ve sonrasinda.

## REDDEDILENLER
- `role_gate.py` degisikligi (kosul 5'i gevsetmek): REDDEDILDI; guvenlik cekirdegi, ayri karar gerekir.
- Eski verifier'lara (d116..d135) `-DryRun` eklemek: REDDEDILDI; kapanmis kararlarin donmus dosyalari.
- Sahte kimlik ayrimi (`devin-builder` / `devin-committer`): REDDEDILDI.
- Branch protection ayarini degistirmek: kapsam disi (repo ayari, kullanici karari gerekir).

## CIKTI
`superagent/03_briefs/D-139_REPORT.md` (yollar + satir + SHA256 + CI run URL'si + TRAP raporu) ve `qa_reports/D-139.json`.
Verify kaydi + merge: Devin, YALNIZ CI yesil + bagimsiz review'da YUKSEK bulgu yoksa. Aksi halde DUR, kullaniciya don.
