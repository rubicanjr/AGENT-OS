# D-139 BRIEF — CI_VERIFIER + OTONOM_MOD

## KARAR ID
D-139 · CI verifier (GitHub Actions) + otonom mod (Devin = BUILDER; COMMITTER = TUM PR'larda kullanici — branch protection aktif olana kadar Devin hicbir PR'i merge etmez (R5 / C-1); kullanici = veto).

## ROL
ARCHITECT + BUILDER: Devin (bulut ajani), tek oturum; Faz A -> B arasi onay beklenmez (kullanici karari 2026-11-22).
VERIFIER: GitHub Actions. Bagimsiz review: korunan yolda `claude` ya da `human` (R5 / C-2; R1-R4 turlari ayri Devin oturumuyla yapildi). COMMITTER: kullanici, TUM PR'lar (R5 / C-1; R1'deki "guvenlik-disi PR Devin" hukmu KALDIRILDI).

## HEDEF
Kullanicinin elle kostugu Faz C'yi (verifier + commit) bagimsiz ve otomatik bir kapiya tasimak: her PR ve `master` push'unda
ubuntu-24.04 + windows-2025 uzerinde olcum; verifier'lara kayit yazmayan `-DryRun`; errata E2'nin kapatilmasi (FAIL olcumu kayda gecer);
sozlesmenin (AGENTS.md, ROLE_SEPARATION.md) otonom moda cekilmesi; `OFIS_AC`'nin guncellemeyi kendiliginden almasi.
Kanit: Actions run URL'si (iki job yesil), E2 testi E1-E12, kapi self-test'leri (G01-G35, U01-U12), bagimsiz review raporu + kaydi.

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
- TRAP-CI1: workflow'da `pull_request_target` YOK, `secrets.*` YOK, `persist-credentials: false`; `permissions: contents: read, actions: read`. R1: yazma izni YALNIZ `promote` job'unda (`contents: write`; repo kodu kosmaz, checkout yok); otomatik `github.token` yalniz karar kapisi adiminda (`GH_TOKEN`, salt okunur) ve `promote`'ta.
- TRAP-CI2: `${{ }}` ifadesi `run:` icine gomulmez (yalniz `env:`); dal adi regex ile dogrulanir.
- TRAP-CI3: E2 testi gercek `*-verify.jsonl`'a YAZMAZ (`-TestDir`, repo ici gecici dizin).

## LIMIT + HEDEF
| Dosya | Limit | Olculen |
|---|---|---|
| `.github/workflows/verify.yml` | <=125 (R1: 50->90, R2: ->110, R3: ->125) | 105 |
| `scripts/ci_verify.sh` | <=75 (R1: 45->75) | 61 |
| `scripts/ci_verify.ps1` | <=85 (R1: 65->85) | 74 |
| `scripts/office_verifier_d139.ps1` | <=115 | 105 |
| `scripts/office_verifier_e2_test.ps1` | <=65 (R1: 60->65) | 57 |
| `scripts/ofis_ac.ps1` | <=90 | 70 (onceki 54) |
| `scripts/ci_gate.py` | <=800 (R1: yeni 600, R2: ->720, R3: ->800) | 794 |
| `scripts/ofis_guncelle.py` | <=320 (R1: yeni 190, R2: ->240, R3: ->280, R4: ->320) | 300 |
| `AGENTS.md` | <16384 byte | 16275 byte (CI olcer) |
R1 = bagimsiz review sonrasi limit supersession (bulgularin kapatilmasi icin); DECISION_LOG D-139 satirinda beyan edilir.
D-129 kod limitleri (6 dosya) allowlist'te korunur; kod dosyasi degismez.

## ARTEFAKT LISTESI (tek tek sayili)
1. `.github/workflows/verify.yml` — YENI, CI tanimi.
2. `scripts/ci_verify.sh` — YENI, ubuntu olcumu.
3. `scripts/ci_verify.ps1` — YENI, windows olcumu.
4. `scripts/ci_regression.txt` — YENI, 13 modul listesi.
5. `scripts/office_verifier_d139.ps1` — YENI, `-DryRun` / `-BaseRef` / `-TestDir` + E2.
6. `scripts/office_verifier_e2_test.ps1` — YENI, E1-E12.
7. `scripts/ofis_ac.ps1` — acilista `scripts/ofis_guncelle.py` (R1: `master` yerine CI-yesil `stable`; kullanici talimatindan bilincli sapma, review O-2).
8. `AGENTS.md` — OTONOM MOD.
9. `superagent/00_charter/ROLE_SEPARATION.md` — §8 eklendi.
10. `superagent/00_charter/DECISION_LOG.md` — tek D-139 satiri.
11. `superagent/03_briefs/D-139_BRIEF.md` — bu dosya.
12. `superagent/03_briefs/D-139_allowlist.json`.
13. `superagent/03_briefs/D-139_REPORT.md`.
14. `superagent/04_docs_memory_context/qa_reports/D-139.json` — QA self-report.
15. `superagent/04_docs_memory_context/qa_reports/D-139-verify.jsonl` — CI yesilden SONRA, `verifier_actor="github-actions"`.
16. `agentos22-23.11.md` — saatlik calisma gunlugu (kullanici istegi).
17. `scripts/ci_gate.py` — R1 YENI, PR karar kapisi (stdlib, fail-closed, G01-G35).
18. `scripts/ofis_guncelle.py` — R1 YENI, acilis guncellemesi (U01-U12).
19. `scripts/ci_protected_paths.txt` — R1 YENI, korunan yol listesi (CI base'den okur).
20. `.github/CODEOWNERS` — R1 YENI.
21. `superagent/00_charter/REVIEW_BRIEF_TEMPLATE.md` — R1 YENI, sabit review sablonu.
22. `superagent/03_briefs/D-139_INDEPENDENT_REVIEW.md` — bagimsiz review raporu (filtresiz).
23. `superagent/04_docs_memory_context/qa_reports/D-139-review.json` — review kaydi.

## SELF-TEST LISTESI
- C1 ubuntu: 13 modul `--self-test` exit 0. - C2 ubuntu: CORS testi exit 0. - C3 ubuntu: her `office3d/*.js` AYRI `node --check` exit 0 (>=4 dosya).
- C4 ubuntu: AGENTS.md <16384 byte. - C5 ubuntu + windows: journal SHA once=sonra; calisma agaci temiz.
- W1 windows: PS surumu 5.x. - W2: tum `scripts/*.ps1` `Parser::ParseFile` hata 0 (>=16 dosya). - W3: 13 self-test + CORS Windows'ta exit 0.
- W4: `office_verifier_d139.ps1 -DryRun -BaseRef origin/master` exit 0 (limitler, `frozen_src_m=0`, testler, journal SHA).
- E1 PASS olcum -> 1 PASS kaydi. - E2 PASS tekrar -> yeni kayit yok. - E3 `-DryRun` + FAIL -> exit 1, dosya degismez.
- E4 PASS varken FAIL olcum -> FAIL kaydi eklenir, son kayit FAIL. - E5 FAIL kaydinda `pass=false` check var. - E6 ilk kayit korunur.
- E7 `-DryRun` + PASS -> kayit sayisi ayni. - E8 FAIL sonrasi PASS -> PASS eklenir. - E9 repo disi `-TestDir` -> exit 2.
- R1: E10 frozen ihlali -> FAIL. - E11 `-VerifierActor github-actions` elle verilemez -> exit 2. - E12 cozulemeyen `-BaseRef` -> exit 2.
- R1 `ci_gate.py --self-test` G01-G35 (ubuntu + windows): SKIP-yesil yok, eski verifier sahte PASS yok, kapanmis karar, unfrozen disi, rename, harf farki, journal, verify append-only, korunan yol + review kaydi, YUKSEK>0, delta review, kapanis yollari, dal guncelligi, regresyon zayiflatma, CI kanitli verify kaydi (run sonucu / head_sha / agac / ozet / aktor), fail-closed run kontrolu.
- R1 `ofis_guncelle.py --self-test` U01-U12 (ubuntu + windows): guncel, ileri-sarma, onceki surum ref'i, liste ciktisi, kirli agac, runtime journal, ileri-sarilamaz, veto, dal, stable yok, promote edilmemis master cekilmez.
- R1 ubuntu: regresyon modullerinde asgari `[OK]` sayisi tabani; python >=3.9, node >=18; journal yoksa FAIL.

## CAPABILITY GAPS
- Ayrinti ve telafiler: ROLE_SEPARATION §8. [CAPABILITY_GAP: branch_protection_yok] (ajan ayarlayamaz; kullanici ayari) · [CAPABILITY_GAP: ci_tanimi_pr_icinden] · [CAPABILITY_GAP: review_kaydi_builder_yazar] · [CAPABILITY_GAP: verify_kaydi_imzasiz] · [CAPABILITY_GAP: otonom_committer_equals_builder] · [CAPABILITY_GAP: ofis_ac_stable_guveni]
- [CAPABILITY_GAP: windows_masaustu_dogrulanmadi] — `ofis_ac.ps1` gercek masaustunde kosulmadi; CI parse eder, `ofis_guncelle.py` self-test'ini iki OS'ta kosar; sunucu/tarayici/kisayol baslatilmaz. `promote` job'u yalniz `master` push'unda kosar: merge oncesi OLCULEMEZ.
- [CAPABILITY_GAP: eski_verifierlar_dryrun_yok] — d116..d135 verifier'lari donmus; CI bunlari ARTIK KOSMAZ (`-DryRun/-BaseRef` tanimayan verifier = FAIL, G05) ve kapanmis karar ID'li dal reddedilir (G04).

## REDDEDILENLER
- `role_gate.py` degisikligi (kosul 5'i gevsetmek): REDDEDILDI; guvenlik cekirdegi, ayri karar gerekir.
- Eski verifier'lara (d116..d135) `-DryRun` eklemek: REDDEDILDI; kapanmis kararlarin donmus dosyalari.
- Sahte kimlik ayrimi (`devin-builder` / `devin-committer`): REDDEDILDI.
- Branch protection ayarini degistirmek: ajan YAPAMAZ (API 403, olculdu); kullanici ayari. `.github/CODEOWNERS` hazirlandi.

## REVIZYON R1 — bagimsiz review (commit `5b4d410`, YUKSEK=1 ORTA=7 DUSUK=6) sonrasi
Kullanici karari (2026-11-22): "tüm bulguları kapat düzelt ondan sonra push et" + "bulguları kapatmadan ilerleme hiçbir zaman".
| Bulgu | Kapatma | Kanit (test) |
|---|---|---|
| Y-1 dry-run kapisi fail-open | `ci_gate.py`: karar ID'siz PR yalniz `*.md`; `-DryRun/-BaseRef` tanimayan verifier FAIL; kapanmis karar FAIL; `ci_verify.ps1` "dryrun KOSULDU" satiri | G01-G06 |
| O-1 kapinin girdileri BUILDER'dan | korunan yol listesi BASE'den okunur; korunan yola dokunan PR review kaydi olmadan yesil olmaz; sablondan sapan verifier korunan yoldur | G12-G14, G18 |
| O-2 auto-pull CI'a bagli degil, sessiz | `ofis_guncelle.py`: yalniz CI-yesil `stable` (`promote` job'u), liste ekrana, `refs/ofis/onceki`, veto ayari; guncellemede pencere 45 sn | U01-U11 |
| O-3 rename gorunmez, FAIL yolu testsiz | `--no-renames`; ihlal ve rename vakalari | G07, G08, E10 |
| O-4 runtime jsonl muafiyeti | PR'da journal degisikligi ihlal; verify kaydi yalniz kendi karari + append-only | G10, G11 |
| O-5 verify kaydini BUILDER yazar | kayit satirini CI uretir; sonraki kosu run sonucu + SHA'lari olcer; CI kanitsiz PASS eklenemez; yerel verifier `github-actions` aktorunu reddeder | G22-G29, E11 |
| O-6 review commit'e bagli degil | `reviewed_sha` + delta review kurali + sabit sablon + filtresiz rapor (`report_sha256`); review sonrasi DECISION_LOG yeniden yazimi da delta ister (Devin Review 603af23 bulgusu) | G14-G17, G35 |
| O-7 platform zorlamasi yok | AJAN KAPATAMAZ (API 403). `.github/CODEOWNERS` hazir; kullanici ayari bekliyor -> PARK | — |
| D-1 `ci_verify.sh` zayifliklari | journal yoksa FAIL; newline'siz son satir okunur; asgari `[OK]` tabani; regresyon ust kume sarti; ozet log'da | G20, G21 |
| D-2 sozlesme celiskileri | AGENTS.md:5 ustunluk notu; roller/T6/Faz C otonom-yerel ayrimiyla yeniden yazildi; ROLE_SEPARATION §8 | — (dokuman) |
| D-3 harf duyarsiz karsilastirma | frozen olcumu Python'da (harf duyarli); ps1'de `-c` operatorleri | G09 |
| D-4 `Guncelle` hic kosulmadi | mantik `ofis_guncelle.py`'ye tasindi, iki OS'ta self-test; acik servis uyarisi | U01-U12 |
| D-5 workflow sertlestirme | imaj pin (ubuntu-24.04, windows-2025), surum tabani, yorum duzeltildi, dal guncelligi sarti, checkout v5.0.0 (SHA `git ls-remote` ile dogrulandi) | G19 |
| D-6 verifier parametreleri | `-BaseRef` `rev-parse --verify` + secenek reddi; aktor izinli listeleri | G32, E11, E12 |
| Devin Review SEC_0001 / BUG_0001 | Y-1 ve D-4 ile ayni kapatma | yukaridaki |

## REVIZYON R2 — delta review (commit `5ecc9cc`, YUKSEK=0 ORTA=7 DUSUK=3) sonrasi
Ayni kullanici karari gecerli: acik bulgu varken ilerleme yok. Rapor: `D-139_INDEPENDENT_REVIEW.md` (delta bolumu sonda).
| Bulgu | Kapatma | Kanit (test) |
|---|---|---|
| N-1 harf farkli yol korunan yolu atlar, harf duyarsiz diskte ustune yazar | kapi: head agacinda harf cakismasi FAIL, base yolunun harf varyanti FAIL, korunan yol eslesmesi harf duyarsiz; `ofis_guncelle.py` cakismali agaci almaz, kod sayimi harf duyarsiz | G30, G36-G38, U14, U16 |
| N-2 korunan liste viewer/skill/talimat dosyalarini kapsamiyor; docs-only = her `*.md` | liste + CODEOWNERS: `office3d/**`, `superagent/05_skills/**`, `CLAUDE.md`/`AGENTS.md`/`GEMINI.md`/`SKILL.md` (her dizinde), `.kilocode/**`, `.claude/**`, `.cursor/**`, `.devin/**`, `.agents/**`; karar ID'siz PR yalniz dokuman dizinlerinde `*.md`; symlink/gitlink FAIL | G01, G39-G41, G50 |
| N-3 `stable` ⊆ `master` olculmuyor | `ofis_guncelle.py` uzak `master`'i da ceker, `stable` atasi degilse guncelleme yok; `promote` yalniz merge edilmis PR'a ait commit'i terfi ettirir; `stable`'a push YASAK (AGENTS.md); `stable` dal korumasi kullanici ayarina eklendi | U13 (`promote` UNVERIFIED: merge oncesi kosulamaz) |
| N-4 review sonrasi geri alma / yeni dosya silme gizli | `contributed()`: yol yalniz PR review anina kadar hic dokunmadiysa VE head = base ise atlanir | G42-G44 |
| N-5 kapi PR'in kendi koduyla, PR kodunun kostugu job'da | ayri `gate` job'u: PR kodu kosmaz, `ci_gate.py` BASE daldan okunur (`--root`); `GH_TOKEN` yalniz bu job'da; belgelerdeki garanti cumlesi daraltildi | CI (`gate` job log'u: "kapi kodu BASE daldan okundu" / BOOTSTRAP) |
| O-6 (kalan) review kaydini BUILDER yazar | ara onlem: `session_url` Devin oturumu bicimi + rapor `reviewed_sha`'yi icerir; asil kapatma O-7 | G45, G46 |
| O-7 platform zorlamasi yok | AJAN KAPATAMAZ; kullanici ayari (ROLE_SEPARATION §8'de tam liste, `gate` ve `stable` dahil) -> ACIK / PARK | — |
| O-5 (kalan) run bu PR'a bagli degil | `gh api`: run olayi `pull_request` ve PR base dali esit | G47, G48 |
| N-6 guncelleme ekrani yaniltabilir | kod dosyalari once ve kesilmeden, sayim harf duyarsiz + `.github/` + kok dosyalar. Enter onayi EKLENMEDI: kullanici karari "guncelleme kendiliginden, manuel adim yok" ile celisir (veto + geri donus ref'i var) -> beyanli KISMEN | U15, U16 |
| N-7 self-test artiklari, gercek liste testi, `init -b`, DECISION_LOG satiri | `.gitignore` desenleri; gercek korunan liste testi; `init` + `symbolic-ref`; karar PR'inda head DECISION_LOG'da `D-NNN` satiri sarti | G49, G50 |

## REVIZYON R3 — 2. delta review (commit `b1f7153`, YUKSEK=0 ORTA=2 DUSUK=7) sonrasi
Iterasyon notu: bu, AGENTS.md §2.6'daki "iterasyon tavani 3"un USTUNDE 4. turdur. Gerekce: kullanicinin acik kurali "bulgulari kapatmadan ilerleme hicbir zaman"; kalan DUSUK bulgular ajanin kapatabilecegi turdendi. Bu turdan sonra yeni kapatilabilir bulgu cikarsa PARK edilir ve kullaniciya birakilir.
| Bulgu | Kapatma | Kanit (test) |
|---|---|---|
| O-7 platform zorlamasi yok | AJAN KAPATAMAZ. Yeni olcum: repo private, `rulesets` API 403 "Upgrade to GitHub Pro or make this repository public" -> ayar mevcut planda buyuk olasilikla acilamaz. ROLE_SEPARATION §8'e yazildi; KULLANICI KARARI (Pro / public / riski kabul) -> ACIK | `gh api` ciktisi |
| O-6 review kaydini BUILDER yazar / yeniden yazabilir | AJAN KAPATAMAZ (kayit repoda durur, yazan BUILDER'dir). Telafi: kullanici merge oncesi rapor SHA256 + `reviewed_sha`'yi review oturumunun son mesajiyla karsilastirir -> ACIK | — |
| N-2 (kalan) liste "bilinen adlar" | `scripts/**`, nokta ile baslayan her kok girdi (`.*`), kok dizindeki `*.md` olmayan her dosya (kod kurali), `tools/approvals.py`, `tools/exec_policy.json`, `QWEN.md` korunan yol. `tools/**`'in tamami varsayilan korumali YAPILMADI (Devin'in kod merge yetkisini tumuyle kaldirir; kullanici karari) -> beyanli KISMEN | G50, G57 |
| N-3 (kalan) `promote` kapi sonucunu olcmuyor; fail-open bicim | terfi icin merge edilmis PR + o PR head'inin `gate`/`ubuntu`/`windows` check'lerinin ucu de `success`; kosullar "saglanmiyorsa cik" biciminde | okuma tarafi gercek API'ye karsi olculdu (0/3 ve 2/3 -> terfi yok; bos deger -> cikis); yazma tarafi UNVERIFIED |
| N-5 (kalan) kapisiz base dalda PR'in kendi kapisi | kapi kodu + listeler once `origin/master`'dan; yoksa base, o da yoksa head (bootstrap) | CI `gate` log'u; `trusted()` |
| O-5 (kalan) `pull_requests` tetikleyen PR degil | TEK acik PR + base esit + `head_branch` esit + kosudaki `gate` job'u `success` (jobs API) | G47, G48, G51-G53 |
| N-6 (kalan) commit konusu filtresiz | kontrol karakterleri ayiklanir; "+N commit". Enter onayi yok (kullanici talimati) -> beyanli | U18, U19 |
| N-8 `.gitignore`'lu yol / NTFS takma adlari | kapi: yeni eklenen yol `.gitignore` desenine uyuyorsa FAIL; Windows'ta guvensiz ad FAIL. `ofis_guncelle.py`: izlenmeyen yerel dosyanin ustune yazacak ya da guvensiz adli surumu almaz | G54-G56, U17, U19 |
| **R4 — 3. delta review (`d1c3d98`) N-8 kalani: SESSIZ SILME (YUKSEK sayildi; kullanici karari 2026-11-22)** | `7c259d6`'nin "dizin sayilmaz" istisnasi `.gitignore`'lu yerel dizinin sessizce silinmesine yol aciyordu. Yeni `yerel_cakisma()`: gelen surumun ekledigi yol (ya da ust bileseni) diskte yerel icerikle cakisiyorsa HATA + exit 1, hicbir sey silinmez. Tek izin: onceki commit'te izlenen, icinde izlenmeyen / ignore'lu dosya OLMAYAN gercek dizinin dosyaya donusmesi. Olculemeyen durum = cakisma | U21-U24 (negatif; denetim devre disi birakilinca 4'u de FAIL), U17, U20 |
| Devin Review (cfc762a) 2 bug | `ofis_guncelle.py`: izlenen dizinin dosyaya donusmesi "ustune yazma" sayilmaz; `ci_gate.py`: regresyon tabani `origin/master` ile base dalin birlesimi | U20, G58 |
| N-9 belge/kod tutarsizligi | `AGENTS.md` §1b (gate job'u, dokuman dizinleri, terfi kosulu, "3D gorsel" artik korunan yol), `verify.yml` basligi ve mesaji kodla esitlendi | — (dokuman) |

## REVIZYON R5 — Claude bagimsiz denetimi (CHANGES_REQUESTED, 2026-11-23) sonrasi
Bu tur icin review / kapanis kaydi BUILDER tarafindan YAZILMADI; delta denetimi Claude yapar, kaydi kullanici commit eder.
| Bulgu | Kapatma | Kanit (test) |
|---|---|---|
| C-1 (YUKSEK) otonom merge platform zorlamasi olmadan acik | `AGENTS.md` §1 tablosu + §1b, `ROLE_SEPARATION.md` §8 (tablo, kosul 6, kosul 5 aciklamasi, gap'ler), bu brief'in KARAR ID / ROL satirlari: "Platform zorlamasi (branch protection) aktif olana kadar TUM merge'ler kullanicinindir; Devin hicbir PR'i merge etmez." Otonom merge yalniz branch protection acildiktan sonra AYRI bir kararla geri acilir. R3 tablosundaki "Devin'in kod merge yetkisi" ifadesi bu satirla GECERSIZ | — (dokuman; kural platformca zorlanmaz, O-7: ACCEPTED_RISK + process controls) |
| C-2 (YUKSEK) review kaydi reviewer kimligini tasimiyor; builder kendi review'unu yazabilir | `ci_gate.py` `check_review`: zorunlu `reviewer` (`claude` \| `human` \| `devin-separate-session`) ve `builder`; `reviewer != builder` (alt kimlik dahil); korunan yolda reviewer yalniz `claude` \| `human`; `session_url` deseni reviewer turune gore (`claude`: `https://claude.ai/code/session_<id>`; `human`: bos olabilir; `report_sha256` her turde zorunlu). Korunan yola dokunmayan kararli PR'daki istege bagli kayit da olculur. KALAN: alanlar beyandir, kapi kimligi dogrulayamaz (ROLE_SEPARATION §8 `review_kaydi_builder_yazar`) | G59-G68 (G61: reviewer == builder -> FAIL; G63: guvenlik-kritik + `devin-separate-session` -> FAIL); G14/G45/G46 yeni semayla |
| C-4 `ofis_guncelle.py` limiti | limit 320'de BIRAKILDI; karar kullanicida; `DECISION_LOG`'a YAZILMADI | allowlist `limits` |

## CIKTI
`superagent/03_briefs/D-139_REPORT.md` (yollar + satir + SHA256 + CI run URL'si + TRAP raporu) ve `qa_reports/D-139.json`.
D-139 guvenlik-kritiktir: CI + review kaydi + `needs-independent-review` etiketi; Devin MERGE ETMEZ (kullanici emri 2026-11-22, kural b). Verify kaydi CI satirindan eklenir.
