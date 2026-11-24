# D-160 BRIEF — SKILLS_AUDIT_FIX: 05_skills eski tarihli dosyalarda kanitli 11 duzeltme

## KARAR ID
D-160 · `superagent/05_skills` altindaki 16 eski tarihli dosyanin salt-okur denetiminde (FAZ A, 19 bulgu) kullanicinin onayladigi 11 bulgunun duzeltilmesi. Model KOSULMADI, olcum kaydi DEGISMEDI.

## ROL
ARCHITECT + BUILDER: Devin (FAZ A raporu 2026-11-23 19:55; kullanici onayi 20:02 `ONAY: 1, 2, 6, 7, 8, 10, 11, 12, 13, 14, 19`; karar numarasi kullanicinin sorusu uzerine Devin onerisi). VERIFIER: CI. COMMITTER: kullanici.
Devin merge ETMEZ; review / verify / DECISION_LOG kaydi YAZMAZ. Brief commit'siz yazildi; dal + tek commit + PR kullanicinin 2026-11-23 karariyla acildi: "Uc onerini de uygula: D-160 kalsin, spec kollari kalsin, dal + commit + PR ac (merge yok)" (oturum kaydi; asagida "Onayin sozunden sapma"). R1 (2026-11-24): on inceleme sonrasi duzeltmeler `D-160_REPORT.md` §7.

## HEDEF
Repo ici kanitla celisen ya da bozuk kodlanmis satirlari en kucuk diff ile duzeltmek; turetilmis iki dosyayi (social spec kollari, social agent paketi) kaynak skill ile yeniden esitlemek. Kanit: her bulgu icin hedef dosya:satir + alinti + celisen kaynak dosya:satir + alinti (FAZ A raporu, kullaniciya teslim edildi). Bu karar hicbir skill'in ISE YARADIGINI kanitlamaz.

## KANIT
Taban `origin/master @ ddbe0978c7423eaa71fbc3ad05a85ad196b684c3`. Olcumler bu oturumda yapildi.
- Bulgu 1: `skill_factory.md` 589-705 araliginda 63 satir bozuk kodlama (`## D-87 â€” ...`); 61/63 satir kati cp1252 -> UTF-8 geri donusumuyle, kalan 2 satir (L671, L693) cp1252'de kodlanamayan ham U+009E bayti korunarak ayni donusumle duzgun metne doner (R1 duzeltmesi: once "63/63 satir cp1252" yaziyordu; uretilen metin ayni); giris commit'i `e356c9e`.
- Bulgu 2: `skill_factory.md` L6/L16 "guncel surum 1.4.0"; ayni dosya L992 `## D-99 — Skill Factory v1.9.0 Eki`.
- Bulgu 6: `skill_social_monitoring.md` L29 `Versiyon: 1.0.0`; ayni dosya L9 `crossmind_version: 1.1.0`.
- Bulgu 7: L341 `(aşağıdaki tabloda)`; dosya L345'te biter, tablo yok.
- Bulgu 8: L240 `Manuelle izleme`; L52 `Manuel İzleme`.
- Bulgu 10: L109 Twitter kotasi etiketsiz; L258 olculmemis sayiya `[UNVERIFIED]` ister. Sayi dis iddia, DEGISTIRILMEDI (`UNVERIFIED`).
- Bulgu 11: spec L6 `purpose` control kolunu yanlis tarif eder; ayni dosya L20 `control_diff` ve olcum (control = skill - 119 satir + 3 satir; R1 duzeltmesi, once 117 yaziyordu) baska.
- Bulgu 12: `skill_ops_playbook.md` L75 `I1..I12`; `tools/incident_log.py --self-test` I1..I15 yazar (exit 0).
- Bulgu 13: L78 yazim hatasi `cikitisinda`.
- Bulgu 14: social agent paketi 2026-11-19 tarihli; bugunku `tools/agent_packager.py` 4 metadata alani daha uretir.
- Bulgu 19: `skill_template_v2.md` L16/L117 "Mevcut 4 skill v1"; `skill_lint`'in legacy v1 dedigi dosya 3 (premium 3.0.0 ile v2 oldu).

### Onayin sozunden sapma (kullaniciya bildirildi 2026-11-23; kullanici ayni gun "spec kollari kalsin" karari verdi, bkz. ROL)
- Ilk onay (20:02) "spec v1 kolu" diyordu; bulgu 6, 7, 10'un satirlari spec'in control (L24) ve v2 (L34) kollarinda da birebir bulundugu icin uc kol da guncellendi. Gerekce: yalniz v1 guncellenirse control/v1 arasina D-93 bloklarindan bagimsiz 3 fark girer ve L20'deki tanim bozulur.

### Durustluk notu
- Spec'in yuklendigini gormek icin `tools/eval_runner.py <spec> --backend mock --reps 1` kosuldu; arac `skill_social_monitoring_microtest_spec_report.json` olcum kaydini ezdi. Dosya `git show HEAD:<yol>` ile ayni baytlarla geri yazildi (SHA256 `220f935f9edf17df69979cb519d20e644fed7359a70eb0758841b82331a7702e` = denetim baslangic degeri). Onlem: bu kararda `eval_runner` repo ici spec yoluyla KOSULMAZ.

## DONDURULMUS
`tools/**` · `office3d/**` · `scripts/**` (yalniz yeni `office_verifier_d160.ps1` haric) · `superagent/05_skills/SKILL_REGISTRY.md` · `superagent/05_skills/skill_crypto_monitoring/**` · premium dosyalari (skill, evals, spec, rapor, feed, responses, agent paketi) · social olcum kayitlari (`_evals.json`, `_microtest_spec_report.json`, `social_monitoring_feed.json`, `social_monitoring_responses.json`) · `superagent/05_skills/eval/**` · `superagent/07_eval/**` · `AGENTS.md` · `office_events.jsonl`. Tam liste: `D-160_allowlist.json`.

## TRAP LISTESI
T1 donmus=0 satir (olculdu: `ci_gate.py --frozen-only` FROZEN_VIOLATIONS=0) · T2 QA 5/3/0 · T4 olculmeyen sayi yok; dis iddia `[UNVERIFIED]` · T5 limit payi (asagida) · T6 BUILDER verify/review kaydi YAZMADI, commit kapisi/denetim KOSMADI (dal commit'i + PR: Devin, kullanici karariyla) · T7 journal degismedi · T9 test gevsetilmedi (test dosyasi degismedi) · T10 kanit dosya:satir + exit kodu · T13 yeni bagimlilik yok. T3, T8, T11, T12, T14, T15, T16: bu kararda ilgili yuzey YOK.

## LIMIT + HEDEF
| Dosya | Limit | Olculen |
|---|---|---|
| `superagent/05_skills/skill_factory.md` | 1100 | 1071 |
| `superagent/05_skills/skill_social_monitoring.md` | 360 | 345 |
| `superagent/05_skills/skill_ops_playbook.md` | 110 | 101 |
| `superagent/05_skills/skill_template_v2.md` | 130 | 120 |

Satir sayilari degisiklik oncesiyle ayni (bu karar satir eklemez/silmez; yalniz agent paketi arac ciktisi olarak 38 -> 46 satir).

## ARTEFAKT LISTESI (tek tek sayili)
1. `superagent/05_skills/skill_factory.md` — bulgu 1 (63 satir) + bulgu 2 (L6, L16).
2. `superagent/05_skills/skill_social_monitoring.md` — bulgu 6, 7, 8, 10 (4 satir).
3. `superagent/05_skills/skill_social_monitoring_microtest_spec.json` — bulgu 11 (L6) + bulgu 6, 7, 8, 10 kopyalari (L24, L29, L34).
4. `superagent/05_skills/agent_packages/skill_social_monitoring.agent_package.json` — bulgu 14; arac ciktisi.
5. `superagent/05_skills/skill_ops_playbook.md` — bulgu 12, 13 (2 satir).
6. `superagent/05_skills/skill_template_v2.md` — bulgu 19 (2 satir).
7. `superagent/03_briefs/D-160_BRIEF.md` — bu dosya.
8. `superagent/03_briefs/D-160_allowlist.json` — izin listesi.
9. `scripts/office_verifier_d160.ps1` — `office_verifier_d139.ps1`'in bayt-esit `D-139` -> `D-160` kopyasi.
10. `superagent/03_briefs/D-160_REPORT.md` — BUILDER raporu.
11. `superagent/04_docs_memory_context/qa_reports/D-160.json` — QA self-report.

## SELF-TEST LISTESI
- R1 `python3 tools/skill_lint.py superagent/05_skills/skill_ops_playbook.md` -> PASS, exit 0.
- R2 `python3 tools/skill_lint.py superagent/05_skills/skill_template_v2.md` -> PASS, exit 0.
- R3 `python3 tools/skill_lint.py` factory ve social -> exit 1, TEK gerekce `legacy v1 ... migration ZORUNLU DEGIL` (degisiklik oncesiyle ayni; tasima kapsam disi).
- R4 `python3 tools/skill_lint.py --self-test` -> 12 OK, exit 0.
- R5 `python3 tools/incident_log.py --self-test` -> 15 OK, exit 0.
- R6 JSON parse: spec ve social paketi -> exit 0.
- R7 spec v1 kolu = skill dosyasi (bayt-esit); control = skill - 119 + 3 satir (R1 duzeltmesi); v2 = control + 15 satir.
- R8 `bash scripts/ci_verify.sh` -> commit'ten sonra tum satirlar OK beklenir (commit'siz agacta tek FAIL "calisma agaci temiz").
- R9 `python3 tools/agent_packager.py --self-test` -> exit 1 BEKLENIR (`master`'daki D-157 cokusu; bu karar duzeltmez).

## CAPABILITY GAPS
- `[CAPABILITY_GAP: agent_packager_v2_source]` premium agent paketi (FAZ A bulgu 3) yeniden uretilemez; D-157'ye bagli.
- `[CAPABILITY_GAP: social_olcum_guncelligi]` social olcum kaydi (kilo, 3 tekrar) spec'in onceki metnine ait; yeniden kosulmadi.
- `[CAPABILITY_GAP: windows_dogrulama]` Windows'ta yalniz CI windows job'u olcer; gercek masaustunde dogrulanmadi.

## REDDEDILENLER
- FAZ A bulgu 3, 4, 5, 15, 16: ayri karar ister (onay disi). Bulgu 9, 17, 18: degisiklik onerilmedi.
- `SKILL_REGISTRY.md` duzeltmeleri (fabrika surumu L17, fabrika SHA256 L95, "4 skill" L214): kullanici talimatiyla uygulanmadi; ayri oneri.
- `skill_factory.md` L19'daki "1.3.0/1.4.0 satirlari tarihsel" cumlesi: onay disi, dokunulmadi (bulgu 2'nin artigi).
- Legacy v1 skill'lerin v2'ye tasinmasi: kapsam disi.

## CIKTI
Yollar + satir + SHA256 + exit kodlari: `D-160_REPORT.md`. Korunan yol (`superagent/05_skills/**`): PR bagimsiz review kaydi olmadan `gate`'ten GECMEZ. Dal commit'i + PR: Devin (kullanici karariyla). Merge / verify kaydi / bagimsiz review kaydi / DECISION_LOG / commit kapisi (`role_gate`) / denetim: BUILDER YAPMADI; kullanicinin ve CI'in isidir.
