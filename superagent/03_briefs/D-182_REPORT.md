# D-182 REPORT — BRIEF ON KONTROLU (`tools/brief_precheck.py`)

- **Karar:** D-182 · **BUILDER:** Devin · **Tarih:** 2026-11-26 (Faz A-2 errata birlestirildi)
- **Dal:** `d-182-brief-on-kontrolu` · **Durum:** Faz B tamam; verify kaydi/denetim yazilmadi (Faz C, kullanicinin)

## 1. Degisen yollar (satir + SHA256)

| Yol | Satir | Limit | Pay | SHA256 |
|---|---:|---:|---:|---|
| `tools/brief_precheck.py` | 266 | 280 | 14 | `b357f9eda919818f02bc4e1c9f4b4677da6cd67f3c250c15b5aca17d3c5c9872` |
| `scripts/office_verifier_d182.ps1` | 113 | 115 | 2 | `277aab33fd98280dafecc158b93b4a52b758b7612cdb8cb5344522a2577c94a9` |
| `superagent/03_briefs/D-182_REPORT.md` | bu dosya | - | - | kapanis yolu |
| `superagent/04_docs_memory_context/qa_reports/D-182.json` | yeni | - | - | kapanis yolu |

## 2. Kabul kriterleri olcumleri

| # | Olcum | Sonuc |
|---|---|---|
| 1 | `wc -l tools/brief_precheck.py` -> `266 tools/brief_precheck.py` | 266 < 280, pay 14 |
| 2 | `python3 tools/brief_precheck.py --self-test`; exit=0 | `BRIEF_PRECHECK SELFTEST PASS (30/30)` |
| 3 | K1..K6 yakalama + yanlis-alarm-vermeme testleri | S01-S24 + S30; her kontrol icin iki yonlu test var |
| 4 | cikis kodlari | S25 exit 0, S26 exit 1, S27 exit 2 |
| 5 | D-178 gercek kosu | exit=1; cikti §4'te aynen |
| 6 | D-175 gercek kosu | exit=1; cikti §5'te aynen |
| 7 | `git diff --name-only origin/master...HEAD` | exit=0; cikti yalniz izinli yollar ve `scripts/` altinda yalniz `scripts/office_verifier_d182.ps1`; tam cikti §6b |
| 8 | gap | `[CAPABILITY_GAP: brief_precheck_ci_disi]` beyanli (§8) |
| 9 | model kimligi | §7 |
| 10 | verifier bayt-esit + `python3 scripts/verifier_copy_check.py` | exit=0, `COPY_CHECK PASS`; cikti §6a |
| 11 | diff'te `scripts/` altinda yalniz verifier ve deletion=0 | merge-base exit=0, deletion_total=0; §6b |

## 3. Self-test ciktisi (aynen)

Komut: `python3 tools/brief_precheck.py --self-test` · exit=0

```text
[OK]   S01 K1 var olan yol yanlis alarm vermez
[OK]   S02 K1 eksik yolu yakalar
[OK]   S03 K1 YENI dosya istisnasi
[OK]   S04 K1 allowlist unfrozen istisnasi
[OK]   S05 K1 glob/dizin yanlis alarm vermez
[OK]   S06 K2 gecerli satir yanlis alarm vermez
[OK]   S07 K2 satir disini yakalar
[OK]   S08 K2 eksik dosyayi yakalar
[OK]   S09 K2 tek basnameyi cozer
[OK]   S10 K3 kod blogu yer tutucusunu yakalar
[OK]   S11 K3 yonlendirme suphesinde uyari verir
[OK]   S12 K3 HTML etiketi yanlis alarm vermez
[OK]   S13 K3 kod blogu disini taramaz
[OK]   S14 K4 git fetch eksigini yakalar
[OK]   S15 K4 merge-base eksigini yakalar
[OK]   S16 K4 tam taban blogu yanlis alarm vermez
[OK]   S17 K5 beyansiz donmus dosya icin uyari verir
[OK]   S18 K5 tarama beyani yanlis alarm vermez
[OK]   S19 K6 allowlist yoksa uyari verir
[OK]   S20 K6 bozuk JSON yakalar
[OK]   S21 K6 decision uyumsuzlugunu yakalar
[OK]   S22 K6 limits-unfrozen uyumsuzlugunu yakalar
[OK]   S23 K6 frozen/unfrozen cakismasini yakalar
[OK]   S24 K6 gecerli allowlist yanlis alarm vermez
[OK]   S25 bulgusuz kosu exit 0 ve TRAP-E cumlesini basar
[OK]   S26 bulgulu kosu exit 1 ve ozet basar
[OK]   S27 kullanim hatasi exit 2
[OK]   S30 K1 unfrozen basname eslesmesi yanlis alarm vermez
[OK]   S28 os.environ yok ve git alt komutlari okuma kumesinde
[OK]   S29 gecici dizin silindi
BRIEF_PRECHECK SELFTEST PASS (30/30)
```

## 4. D-178 gercek kosusu (aynen)

`superagent/03_briefs/D-178_BRIEF.md` bu dalda yok; D-178 henuz merge edilmemis. Bu nedenle dosya ve allowlist `origin/d-178-yordam-skilleri` ref'inden repo disi scratch'e salt-okur `git show` ile alindi; kosu scratch icinde ayni repo-ici goreli yolla yapildi:

```text
git show origin/d-178-yordam-skilleri:superagent/03_briefs/D-178_BRIEF.md > /tmp/d182_d178_repo/superagent/03_briefs/D-178_BRIEF.md
git show origin/d-178-yordam-skilleri:superagent/03_briefs/D-178_allowlist.json > /tmp/d182_d178_repo/superagent/03_briefs/D-178_allowlist.json
cd /tmp/d182_d178_repo && python3 /home/ubuntu/repos/AGENT-OS/tools/brief_precheck.py superagent/03_briefs/D-178_BRIEF.md --dal origin/d-178-yordam-skilleri
```

exit=1. Cikti:

```text
K3-BULGU <ad> :: kod blogunda yer tutucu kalibi var
K5-UYARI scripts/ci_gate.py :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI scripts/review_precheck.py :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI scripts/limit_scan.py :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI scripts/verifier_copy_check.py :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI scripts/ci_regression.txt :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI scripts/ci_verify.sh :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI scripts/ci_verify.ps1 :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI AGENTS.md :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI .gitattributes :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI .github/workflows/verify.yml :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI superagent/05_skills/skill_factory.md :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI superagent/05_skills/skill_template_v2.md :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI superagent/05_skills/SKILL_REGISTRY.md :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI superagent/00_charter/AGENTS_OPERATING_SPEC.md :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI superagent/00_charter/REVIEW.md :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI superagent/00_charter/ROLE_SEPARATION.md :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI superagent/00_charter/REVIEW_BRIEF_TEMPLATE.md :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI superagent/00_charter/TRAP_LIST.md :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI superagent/00_charter/PITFALLS.md :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
NOT brief_precheck :: Bu arac brief'i onaylamaz; cikis 0 'brief dogru' demek degildir.
BULGU=1 UYARI=19
```

## 5. D-175 gercek kosusu (aynen)

Komut: `python3 tools/brief_precheck.py superagent/03_briefs/D-175_BRIEF.md` · exit=1

```text
K4-BULGU git fetch :: Faz A taban blogu ogesi eksik
K4-BULGU guncelleme komutu :: Faz A taban blogu ogesi eksik
K4-BULGU merge-base kontrolu :: Faz A taban blogu ogesi eksik
K5-UYARI scripts/ci_verify.sh :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI scripts/ci_verify.ps1 :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI scripts/ci_regression.txt :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI scripts/office_verifier_d139.ps1 :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI scripts/on_kontrol.ps1 :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI scripts/limit_scan.py :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI scripts/verifier_copy_check.py :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI scripts/hook_kur.ps1 :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI .github/workflows/verify.yml :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI AGENTS.md :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI .gitattributes :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI office_events.jsonl :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI superagent/00_charter/REVIEW.md :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
K5-UYARI superagent/00_charter/ROLE_SEPARATION.md :: donmus dosya icin repo-geneli baglasim taramasi beyani bulunamadi
NOT brief_precheck :: Bu arac brief'i onaylamaz; cikis 0 'brief dogru' demek degildir.
BULGU=3 UYARI=14
```

## 6. Diger olcumler

```text
$ python3 scripts/limit_scan.py tools/brief_precheck.py
[BILGI] yol=tools/brief_precheck.py guncel_satir=266 yeni_limit=- taranan_allowlist=19
[OK]   D-182_allowlist.json limit=280 guncel=266 pay=14
OZET limitleyen_allowlist=1
LIMIT_SCAN PASS
exit=0

$ python3 -m py_compile tools/brief_precheck.py
exit=0

$ python3 scripts/limit_scan.py scripts/office_verifier_d182.ps1
[BILGI] yol=scripts/office_verifier_d182.ps1 guncel_satir=113 yeni_limit=- taranan_allowlist=19
[OK]   D-182_allowlist.json limit=115 guncel=113 pay=2
OZET limitleyen_allowlist=1
LIMIT_SCAN PASS
exit=0
```

### 6a. Verifier bayt-esitligi ve copy-check

Ikilik duzeyde ikame kontrolu:

```text
byte_equal_after_substitution=True bytes=6824 lines=113 d182=2 d139=0
```

Komut: `python3 scripts/verifier_copy_check.py` · exit=0

```text
[OK]   sablon okundu: scripts/office_verifier_d139.ps1
[OK]   scripts dizini listelendi
[OK]   sablon turev tanimina uyuyor ([switch]$DryRun + $TestDir)
[OK]   sablonla bayt-esit (sablon D-139 -> D-145): scripts/office_verifier_d145.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-149): scripts/office_verifier_d149.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-150): scripts/office_verifier_d150.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-151): scripts/office_verifier_d151.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-152): scripts/office_verifier_d152.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-160): scripts/office_verifier_d160.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-161): scripts/office_verifier_d161.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-167): scripts/office_verifier_d167.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-168): scripts/office_verifier_d168.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-170): scripts/office_verifier_d170.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-171): scripts/office_verifier_d171.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-172): scripts/office_verifier_d172.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-173): scripts/office_verifier_d173.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-174): scripts/office_verifier_d174.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-175): scripts/office_verifier_d175.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-182): scripts/office_verifier_d182.ps1
[KAPSAM DISI] scripts/office_verifier_d116.ps1 (-DryRun/-TestDir yok: sablon-turevi degil, karsilastirilmadi)
[KAPSAM DISI] scripts/office_verifier_d117.ps1 (-DryRun/-TestDir yok: sablon-turevi degil, karsilastirilmadi)
[KAPSAM DISI] scripts/office_verifier_d118.ps1 (-DryRun/-TestDir yok: sablon-turevi degil, karsilastirilmadi)
[KAPSAM DISI] scripts/office_verifier_d121.ps1 (-DryRun/-TestDir yok: sablon-turevi degil, karsilastirilmadi)
[KAPSAM DISI] scripts/office_verifier_d122.ps1 (-DryRun/-TestDir yok: sablon-turevi degil, karsilastirilmadi)
[KAPSAM DISI] scripts/office_verifier_d124.ps1 (-DryRun/-TestDir yok: sablon-turevi degil, karsilastirilmadi)
[KAPSAM DISI] scripts/office_verifier_d125.ps1 (-DryRun/-TestDir yok: sablon-turevi degil, karsilastirilmadi)
[KAPSAM DISI] scripts/office_verifier_d129.ps1 (-DryRun/-TestDir yok: sablon-turevi degil, karsilastirilmadi)
[KAPSAM DISI] scripts/office_verifier_d134.ps1 (-DryRun/-TestDir yok: sablon-turevi degil, karsilastirilmadi)
[KAPSAM DISI] scripts/office_verifier_d135.ps1 (-DryRun/-TestDir yok: sablon-turevi degil, karsilastirilmadi)
OZET sablon=office_verifier_d139.ps1 esit_kopya=16 kapsam_disi=10
COPY_CHECK PASS
```

### 6b. Merge ve diff dogrulamalari

```text
$ git merge-base --is-ancestor origin/d-182-brief-on-kontrolu HEAD
exit=0

$ git diff --name-only origin/master...HEAD
scripts/office_verifier_d182.ps1
superagent/03_briefs/D-182_BRIEF.md
superagent/03_briefs/D-182_REPORT.md
superagent/03_briefs/D-182_allowlist.json
superagent/04_docs_memory_context/qa_reports/D-182.json
tools/brief_precheck.py
exit=0

scripts/ satirlari:
scripts/office_verifier_d182.ps1

$ git diff --numstat origin/master...HEAD
113	0	scripts/office_verifier_d182.ps1
152	0	superagent/03_briefs/D-182_BRIEF.md
255	0	superagent/03_briefs/D-182_REPORT.md
57	0	superagent/03_briefs/D-182_allowlist.json
17	0	superagent/04_docs_memory_context/qa_reports/D-182.json
266	0	tools/brief_precheck.py
exit=0

deletion_total=0 files=6
```

## 7. Model kimligi beyani

- BUILDER modeli: `Devin (Cognition AI)`; oturumda model-degisim sinyali gozlenmedi.
- Kesin saglayici/backend surumu oturum arayuzunde gorunmuyor: `[UNVERIFIED: backend_model_surumu]`.

## 8. TRAP-A..H raporu

| TRAP | Sonuc |
|---|---|
| A | Faz A-2 errata disinda `scripts/**` degismedi: tek istisna `scripts/office_verifier_d182.ps1`; `scripts/ci_regression.txt`'e ekleme yapilmadi. `[CAPABILITY_GAP: brief_precheck_ci_disi]` |
| B | Normal calisma yolu repo dosyasi yazmaz/degistirmez; yalniz `--self-test` gecici fiksturleri repo icindeki gecici dizinde kurar ve siler (brief §3 geregi) |
| C | `ci_gate.py` karar/allowlist/regresyon mantigi tekrarlanmadi; bu arac brief metni ve allowlist tutarliligina bakar |
| D | Stdlib-only; ag erisimi yok; `os.environ` kullanimi yok; subprocess yalniz git okuma komutlari (`rev-parse`, `ls-tree`, `show`) |
| E | Her cikis sonunda "Bu arac brief'i onaylamaz" cumlesi basilir |
| F | Puan verilmez |
| G | K3'te kabuk yonlendirmesi suphesi BULGU degil UYARI; K5 tasarim geregi UYARI |
| H | `office_events.jsonl` degistirilmedi/stage edilmedi |

## 9. Gaps ve sinirlar

- `[CAPABILITY_GAP: brief_precheck_ci_disi]` — CI regresyon listesine bilincli olarak eklenmedi; baglantisi ayri mikro karara birakildi.
- `[CAPABILITY_GAP: acu_olculemiyor]` — bu oturumda ACU olcumu alinamadi.
- D-178 brief'i bu dalda olmadigi icin gercek icerik `origin/d-178-yordam-skilleri` ref'inden okundu; bu, arac kosusunu degistirmez fakat calisma agacinda dogrudan bulunmadigini beyan ederiz.
- `ci_gate.py`'nin yazdigi karar kapisi kontrolleri burada tekrar edilmedi; K6 yalniz brief <-> allowlist bicim tutarliligidir.
- Faz A-2 ile `scripts/office_verifier_d182.ps1` korunan yola girdigi icin PR guvenlik-kritiktir; reviewer yalniz `claude` ya da `human` olabilir. Bagimsiz review kaydi BUILDER tarafindan yazilmadi.

## 10. Yapilmayanlar

Bagimsiz review, verify kaydi, DECISION_LOG satiri ve merge yapilmadi. `DECISION_LOG`'a dokunulmadi.
