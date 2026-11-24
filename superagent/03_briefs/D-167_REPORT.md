# D-167 REPORT — SUREC_ONLEYICI_ARACLAR

> BUILDER: Devin. Taban `origin/master @ 587b28a08af14374ea68ded3b05416d239267df6`. Kod head'i (bu rapordan onceki son commit): `b90faa70f0e47e14a7c491549af1bf94516e11f3`. Bu rapor + QA kaydi ayri bir kapanis commit'idir; PR head'i `git rev-parse HEAD` ciktisindan PR aciklamasina ve kullaniciya bildirilir.
> **YAPILMADI beyani:** merge YOK; review kaydi (`D-167-review.json`), bagimsiz review raporu, verify kaydi ve DECISION_LOG satiri BUILDER tarafindan YAZILMADI. `role_gate --check`, `independent_audit` KOSULMADI. Kod sonrasi bagimsiz review (Claude) YAPILMADI.

## 1. Degisen dosyalar (yol | satir | limit | SHA256)

| Yol | Satir | Limit | SHA256 |
|---|---|---|---|
| `scripts/review_precheck.py` (YENI, A1) | 218 | 250 | `d4e7954c66fa605c6053b9298bd07e3d1209eaf1ea8a9a08544ac23245ed37cb` |
| `scripts/on_kontrol.ps1` (YENI, A1 sarmalayicisi) | 11 | 30 | `d1fc13b916ea575c7668bf549a499fbb3f44a601091cc529f5803277cb9437ad` |
| `scripts/limit_scan.py` (YENI, A2) | 135 | 150 | `d8174f0a41e328ee9b83e3060a625b2ce80865c96efee09ce4b52ba1e8a1edd2` |
| `scripts/verifier_copy_check.py` (YENI, A3) | 141 | 150 | `7ee03ed91d8f6bc81cdfe28b947b755e33d235cae6cacceabaa55b6650a32183` |
| `scripts/office_verifier_d167.ps1` (YENI, sablon kopyasi) | 113 | 115 | `ce4d96f8fd46c2f3c59aefd628cf290e736441de6ac1e268f59e0bf4dcf3bb8f` |
| `scripts/ci_verify.sh` (+4 satir) | 73 | 75 | `6acb8acc3516ad9cd66ea8ded0268227e93bd1ad69b517ec24802940f2757003` |
| `scripts/ci_verify.ps1` (+3 satir) | 84 | 85 | `79067ed1fee1c3854d322db335ba1a0e1eb38b3daedb180889b7eefbd62ea68b` |
| `superagent/03_briefs/D-167_BRIEF.md` (YENI) | 119 | - | `7536650ceae441d3501a3f2cc66126c41ff9aeb00db3ffdd2b7d6125588c026a` |
| `superagent/03_briefs/D-167_allowlist.json` (YENI) | 65 | - | `c75c69a0835a2acc486497c28b1c09fc1a334080d5b4d74d4d4e2827653fb1b1` |

Olcum: satir = `len(bytes.splitlines())` (verifier'in `Get-Content` sayimiyla ayni), SHA256 = `sha256sum` (LF, Linux calisma agaci). `git diff --stat origin/master...b90faa7`: 9 dosya, +809 / -0. Bu rapor ve `D-167.json` ayrica eklenir.
Limit payi dar olanlar (INC-06 uyarisi): `ci_verify.ps1` 1, `ci_verify.sh` 2, `office_verifier_d167.ps1` 2 (sablon), `verifier_copy_check.py` 9. Limit artisi (supersession) YOK: `limit_scan.py` ile olculdu, `ci_verify.sh` icin 5 allowlist (D-139, D-145, D-151, D-152, D-167) 73/75; `ci_verify.ps1` icin ayni 5 allowlist 84/85.

Commit'ler (`origin/master..b90faa7`):
- `9e69706e23ac36c35aaf459915289c3e0f0fc1fa` kod + brief + allowlist + verifier kopyasi + CI baglantisi
- `53ed30840599247bb4917f83782ca7cb95d175a5` R1 bulgu 0001 (`limit_scan` yol normalize)
- `88cfdbe4b526f71d06fcaf371c0598fe4f00bd7a` R1 bulgu 0002 (`verifier_copy_check` turev tanimi)
- `16537a6d474f1cea2a5d4d3939d2b442fae947db` R1 bulgu 0003 (`verifier_copy_check` uretim yonu)
- `7924a4817f0c8897e1aaf064d3a3283ceecb2230` R1 bulgu 0004 (`review_precheck` kapi kodu kaynagi)
- `b90faa70f0e47e14a7c491549af1bf94516e11f3` brief R1

## 2. Karar numarasi ve A1 on-olcumu
- **Numara:** D-167, `origin/master` + 11 uzak dalda `git grep -IE "D-167\b|d167\b|d-167\b"` 0 esleme (D-162..D-168 hepsi 0). Kullanici numarasi alindi; D-162..D-166 repoda kayitli degil (D-162 kullanicinin repo disi taslagina ayrildi).
- **`ci_gate.py` yerelde kosulabiliyor mu:** EVET (`scripts/ci_gate.py:6`, `:474-477`, `:487-488`, `:499`). A1 = ince sarmalayici; kapi fonksiyonlari import edilmedi, hicbir kontrol yeniden yazilmadi. Yalniz self-test, test iskelesi icin `ci_gate._Repo` ve `ci_gate._rmtree`'yi import eder (donmus dosyanin ozel yardimcilari: `ci_gate.py` bunlari degistirirse A1 self-test'i gurultulu sekilde kirilir, sessiz gecmez).

## 3. Self-test ciktilari (Linux, Python 3.10.12, head `b90faa7`)

### A1 `python3 scripts/review_precheck.py --self-test`
```
[OK]   P01 dogru kayit -> PRECHECK PASS, exit 0
[OK]   P02 salt-okur: kosudan sonra calisma agaci, ref'ler ve stash ayni
[OK]   P03 olculecek commit yok (head = base) -> exit 2, PASS DEGIL
[OK]   P04 karar kimligi dalla uyusmuyor (D-201, dal d-200-on) -> exit 2
[OK]   P05 kapi kodu okunamiyor -> exit 2
[OK]   P06 kapi ciktisi ile exit kodu celisiyor -> exit 2, PASS DEGIL
[OK]   P07 kapi sentinel basmadan exit 0 -> exit 2, PASS DEGIL
[OK]   P08 reviewed_sha 1 karakter farkli (O1: 5865bc8/5865bc0 deseni) -> FAIL, exit 1; TESHIS dogru SHA'yi gosterir
[OK]   P09 reviewed_sha repoda ama head'in atasi degil -> FAIL, exit 1
[OK]   P10 reviewed_sha 39 hane -> FAIL, exit 1
[OK]   P11 rapor 1 bayt farkli (report_sha256 uyusmuyor) -> FAIL, exit 1; TESHIS olculen ozeti basar
[OK]   P12 DECISION_LOG'da karar satiri yok (O2) -> FAIL, exit 1
[OK]   P13 review kaydi bozuk JSON -> exit 2, PASS DEGIL
[OK]   P14 kapi kodu base'dekinden farkli -> FAIL, exit 1
[OK]   P19 origin/master varsa kapi kodu ONDAN dogrulanir (base farkli olsa da; CI sirasi) -> kapi kodu [OK]
[OK]   P20 origin/master'daki kapi kodu yereldekinden farkli (base ayni olsa da) -> FAIL
[OK]   P15 argumansiz / gecersiz kimlik / taninmayan secenek -> exit 2
[OK]   P16 --root git deposu koku degil -> exit 2
[OK]   P17 cozulemeyen / secenek gibi baslayan ref -> exit 2
[OK]   P18 gecici dizin silindi
SELFTEST PASS (20/20)
exit=0
```

### A2 `python3 scripts/limit_scan.py --self-test`
```
[OK]   L01 tek allowlist, asim yok (96/100) -> PASS
[OK]   L02 ikinci allowlist eski limitle asim (D-161 O3: 65 vs 96) -> FAIL, allowlist adiyla
[OK]   L03 yol hicbir allowlist'te yok -> bilgi, PASS
[OK]   L04 --yeni-limit 100: guncel 60 satir asim yok ama 65 limitli allowlist supersession ister -> FAIL
[OK]   L05 bozuk allowlist JSON -> FAIL (limiti bilinmiyor)
[OK]   L06 limit tam sayi degil / `limits` nesne degil -> FAIL
[OK]   L07 dosya yok, --yeni-limit yok -> exit 2, PASS DEGIL
[OK]   L08 dosya yok + --yeni-limit 90 (limit 100) -> PASS
[OK]   L09 argumansiz / repo disi yol / gecersiz --yeni-limit / allowlist dizini yok -> exit 2
[OK]   L10 satir sayimi verifier ile ayni (CRLF, CR, son satir newline'siz = 4 satir; limit 3) -> FAIL
[OK]   L11 limit = guncel satir (sinir) -> PASS, pay=0
[OK]   L13 ayni dosyanin farkli yazimi (./, //, ters bolu) asimi GIZLEYEMEZ -> FAIL
[OK]   L14 allowlist anahtari yalniz harf farkiyla eslesiyor -> FAIL (sessiz PASS yok)
[OK]   L12 gecici dizin silindi
SELFTEST PASS (14/14)
exit=0
```

### A3 `python3 scripts/verifier_copy_check.py --self-test`
```
[OK]   C01 sablon + bes esit kopya -> PASS
[OK]   C02 bir kopyada tek bayt farki -> FAIL, dosya adiyla
[OK]   C03 eski desen dosyasi adiyla kapsam disi listelenir, FAIL degil
[OK]   C04 sablon yok -> FAIL (fail-closed)
[OK]   C05 sablon yolu dizin (okunamiyor) -> FAIL
[OK]   C06 sablon turev tanimina uymuyor -> FAIL (bos karsilastirma PASS sayilmaz)
[OK]   C07 kopyada degistirilmemis sablon kimligi (D-139) kalmis -> FAIL
[OK]   C08 scripts dizini yok -> FAIL
[OK]   C09 kopyada satir sonu farki (CRLF) -> FAIL (bayt esitligi)
[OK]   C12 kopyada kimlik yerine yer tutucu (D-NNN) kalmis -> FAIL
[OK]   C11 parametre yazimi degisti ([string] $TestDir / $testdir / [Switch] $dryrun) -> kapsam disi DEGIL, FAIL
[OK]   C10 gecici dizin silindi
SELFTEST PASS (12/12)
exit=0
```

## 4. Gercek repo kosumlari

### 4.1 A1, kapanmis karar D-161 (head `21a6524aca1dac4e93049ee1925616b107ec280a`)
Uc kosum; (b) ve (c) repo DISINDA atilabilir bir klonda (`/home/ubuntu/agentos_run/d167_scratch/klon`, Devin VM'i) yapildi, gercek repo/dal/PR degismedi.

**(a) Gercek repo, bugunku durum** (`origin/master = 587b28a`, D-161 zaten merge edilmis) — `review_precheck.py D-161 --base a926027b296864e7fa45bfc8a282bbdbe86c7e67 --head 21a6524aca1dac4e93049ee1925616b107ec280a --branch d-161-verifier-journal-missing` -> **exit 1**, tek kapi FAIL'i:
```
[FAIL] D-161 base DECISION_LOG'da kayitli DEGIL (kapanmis karar yeniden kullanilamaz)
CI_GATE FAIL
[FAIL] karar kapisi (ci_gate --event local; exit=1, FAIL satiri=1; CI run sonucu yerelde OLCULMEZ)
[TESHIS] reviewed_sha=9d9c235f9ee8f46eefef8e275bf03ff8f1e00fe2 uzunluk=40 hex40=True repoda=True head_atasi=True
PRECHECK FAIL
```
Neden: kapi, kapanmis karar listesini `--base`'den DEGIL once `origin/master`'dan okur (`ci_gate.py:121-126`, `:371`). Kapanmis bir karar bugunku repoda yeniden olculdugunde bu FAIL beklenen davranistir; A1 hatasi degildir. Sonuc: **A1 merge ONCESI icindir; merge edilmis karar uzerinde PASS vermez.**

**(b) Atilabilir klon, merge oncesi durum** (`origin/master` ref'i `a926027`'ye alindi, dal `d-161-verifier-journal-missing @ 21a6524`) — `review_precheck.py D-161 --root <klon>` -> **exit 0**, 30 `[OK]`, 0 `[FAIL]`:
```
[BILGI] karar=D-161 dal=d-161-verifier-journal-missing base=a926027b296864e7fa45bfc8a282bbdbe86c7e67 head=21a6524aca1dac4e93049ee1925616b107ec280a
[OK]   kapi kodu origin/master surumuyle ayni (scripts/ci_gate.py; ...)
[OK]   D-161 base DECISION_LOG'da kayitli DEGIL (kapanmis karar yeniden kullanilamaz)
[OK]   head DECISION_LOG'da D-161 satiri var (yoksa karar KAPANMAMIS; merge yok)
[OK]   bagimsiz review kaydi var: superagent/04_docs_memory_context/qa_reports/D-161-review.json (yoksa PR review BEKLIYOR)
[OK]   review raporu repoda ve report_sha256 uyusuyor (zorunlu, her reviewer turunde; rapor filtresiz)
[OK]   reviewed_sha 40 hane, repoda ve head'in atasi
[OK]   review'dan sonra yalniz kapanis yollari degisti; aksi halde DELTA REVIEW gerekli (ihlal=0)
CI_GATE PASS
[OK]   karar kapisi (ci_gate --event local; exit=0, FAIL satiri=0; CI run sonucu yerelde OLCULMEZ)
PRECHECK PASS
```
(Kisaltildi: 30 `[OK]` satirinin 8'i + 7 `[KRITIK] korunan yol degisti` satiri cikarildi.)

**(c) Ayni klon, O1'in kopyasi:** `D-161-review.json`'da `reviewed_sha`'nin 7. hanesi degistirildi (`9d9c235...` -> `9d9c230...`) ve klonda commit'lendi -> **exit 1**:
```
[FAIL] review raporu reviewed_sha'yi metin olarak iceriyor
[FAIL] reviewed_sha 40 hane, repoda ve head'in atasi
CI_GATE FAIL
[FAIL] karar kapisi (ci_gate --event local; exit=1, FAIL satiri=2; CI run sonucu yerelde OLCULMEZ)
[TESHIS] reviewed_sha=9d9c230f9ee8f46eefef8e275bf03ff8f1e00fe2 uzunluk=40 hex40=True repoda=False head_atasi=False
[TESHIS] yakin commit (bu PR'da): 9d9c235f9ee8f46eefef8e275bf03ff8f1e00fe2
PRECHECK FAIL
```
Not: (b) ve (c) R1 duzeltmelerinden ONCEKI A1 surumuyle (`9e69706`), (c) ayrica R1 sonrasi surumle (`7924a48`) kosuldu; sonuc ayni.

### 4.2 A2 `python3 scripts/limit_scan.py scripts/office_verifier_e2_test.ps1`
```
[BILGI] yol=scripts/office_verifier_e2_test.ps1 guncel_satir=96 yeni_limit=- taranan_allowlist=9
[FAIL] D-139_allowlist.json limit=65 guncel=96 ASIM=31
[FAIL] D-145_allowlist.json limit=65 guncel=96 ASIM=31
[OK]   D-161_allowlist.json limit=100 guncel=96 pay=4
OZET limitleyen_allowlist=3
LIMIT_SCAN FAIL
exit=1
```
D-139 ve D-145 asimi GORUNUYOR (beklenen: D-161 Secenek A, allowlist'ler geriye donuk degistirilmez). Bu yuzden A2'nin repo olcumu CI'a baglanmadi; yalniz self-test'i baglandi.

### 4.3 A3 `python3 scripts/verifier_copy_check.py` (dal = `master` + `office_verifier_d167.ps1`)
```
[OK]   sablon okundu: scripts/office_verifier_d139.ps1
[OK]   scripts dizini listelendi
[OK]   sablon turev tanimina uyuyor ([switch]$DryRun + $TestDir)
[OK]   sablonla bayt-esit (sablon D-139 -> D-145): scripts/office_verifier_d145.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-149): scripts/office_verifier_d149.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-151): scripts/office_verifier_d151.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-152): scripts/office_verifier_d152.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-161): scripts/office_verifier_d161.ps1
[OK]   sablonla bayt-esit (sablon D-139 -> D-167): scripts/office_verifier_d167.ps1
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
OZET sablon=office_verifier_d139.ps1 esit_kopya=6 kapsam_disi=10
COPY_CHECK PASS
exit=0
```
`master`'in kendisinde (D-167 kopyasi olmadan) esit kopya sayisi 5'tir (`d145`, `d149`, `d151`, `d152`, `d161`); bu dalda `d167` ile 6.

## 5. CI

| Commit | Run | ubuntu | windows | gate | Devin Review |
|---|---|---|---|---|---|
| `9e69706` | https://github.com/rubicanjr/AGENT-OS/actions/runs/45271361477 | PASS | PASS | FAIL (2 beklenen) | 4 bulgu (hepsi duzeltildi, §6) |
| `b90faa7` | https://github.com/rubicanjr/AGENT-OS/actions/runs/45275865853 | PASS | PASS | FAIL (2 beklenen) | 0 bulgu |

`gate`'in iki FAIL'i (iki kosuda da ayni, baska FAIL yok): `head DECISION_LOG'da D-167 satiri var` ve `bagimsiz review kaydi var: .../D-167-review.json`. Ikisi de kullanici/Claude kapanisini bekler.
`windows` (`b90faa7`): `parse:on_kontrol.ps1` OK, parse dosya sayisi 24; `review_precheck --self-test` 20/20; `limit_scan --self-test` 14/14; `verifier_copy_check --self-test` 12/12; `verifier_copy_check (repo)` OK; `on_kontrol.ps1 argumansiz -> exit 2` OK; `E2_TEST PASS`; `DRYRUN D-167 verdict=PASS checks=10`; `CI_VERIFY PASS`.
Bu raporun commit'inin CI sonucu rapora YAZILAMAZ (kendi commit'i); PR aciklamasinda bildirilir.

## 6. R1 — otomatik Devin Review bulgulari (ilk commit `9e69706`)
Dordu de olculdu, dogru cikti, duzeltildi; her biri icin negatif test eklendi. Ikinci tur (`b90faa7`): 0 bulgu.

| Bulgu | Yanlis sonuc veren girdi | Duzeltme | Commit | Test |
|---|---|---|---|---|
| 0001 | `limit_scan.py ./scripts/office_verifier_e2_test.ps1`: dosya sayiliyor, anahtar eslesmiyor -> asimda PASS | yol `posixpath.normpath`; harf/yazim farkli anahtar FAIL | `53ed308` | L13, L14 |
| 0002 | kopyada `[string] $TestDir` -> kapsam disi -> karsilastirilmadan PASS | turev tanimi regex (harf duyarsiz, bosluk toleransli) | `88cfdbe` | C11 |
| 0003 | kopyada `$did = 'D-NNN'` -> indirgeme sonrasi esit -> PASS | karsilastirma uretim yonunde (`D-139` -> `D-<num>`) | `16537a6` | C12 |
| 0004 | `--base <baska dal>`: kapi kodu o daldan dogrulaniyor; CI once `origin/master`'i kullanir | once `origin/master`, yoksa base | `7924a48` | P19, P20 |

Durustluk notu: 0001 ve 0003 sahte PASS ureten gercek hatalardi; ilk self-test'lerim bu girdileri icermiyordu. Onlem: her arac icin "ayni seyin farkli yazimi" ve "yer tutucu/varsayilan deger" negatif testleri eklendi.

## 7. Yorum kararlari (kullanici uyurken; ayrinti brief "YORUM KARARLARI")
1. A1 ince sarmalayici (import degil).
2. A1'de kimlik argumani zorunlu: `on_kontrol.ps1 D-NNN`. Argumansiz -> exit 2 (gorev metnindeki test). Sarmalayici argumanlarini aynen gecirir.
3. Bozuk review JSON'u -> exit 2 (gorev metni); kapi buna exit 1 verirdi. Iki yonde de PASS yok.
4. A1 kapi kodunu calisma agacindan kosar ve `origin/master` (yoksa base) surumuyle esitligini olcer; base surumunu gecici dosyaya yazip kosmak repo disina yazma gerektirdigi icin secilmedi.
5. `--yeni-limit N`: N'den kucuk limitli her allowlist FAIL (supersession beyani gerekir).
6. A3 satir sonu normalize etmez; R1 sonrasi karsilastirma uretim yonundedir (`ci_gate.py:409`'daki `D-NNN` indirgemesinden siki).
7. Limit artisi yok; `ci_verify.ps1`'de uc `Sub` cagrisi tek satirda (bicim-only).
8. A3'un repo olcumu CI'in iki job'una da baglandi (gorev metni "olabilir" diyor); A2'nin repo olcumu baglanmadi (§4.2).

## 8. TRAP raporu
T1 `ci_gate.py --frozen-only --allowlist superagent/03_briefs/D-167_allowlist.json --base origin/master` -> `FROZEN_VIOLATIONS=0` (exit 0). T2 QA 5/3/0. T3 PS'te placeholder yok. T4 olculmeyen sayi yok (limitler gorev metninde [ESTIMATED] olarak isaretli). T5 pay §1'de; `ci_verify.ps1` payi 1 (dar). T6 BUILDER verify/review/DECISION_LOG yazmadi, gate/denetim kosmadi (yerel `ci_gate --event local` yalniz OLCUM, kayit yazmaz). T7 journal SHA256 basta ve sonda `6d196e4addbca732bd8f1461f77daec3675d05fece76d5720baefe4e780b4f4c`; self-test'ler gecici dizinde, sonunda silindi (P18, L12, C10; `git status` 0 satir). T9 mevcut testler ve `ci_regression.txt` degismedi. T11, T13 uygun. T15 `shell=True` yok; `-` ile baslayan ref reddedilir (P17). T16 gizli deger yok.

## 9. Capability gap'ler ve kalan riskler
- [CAPABILITY_GAP: ps1_yerel_kosum_yok] `on_kontrol.ps1` yalniz CI `windows` job'unda olculdu: parse + argumansiz exit 2. Gercek bir review kaydiyla Windows'ta ve gercek masaustunde (OneDrive yolu, `Masaüstü`) KOSULMADI.
- [CAPABILITY_GAP: ag_yok_bayat_base] A1 `git fetch` yapmaz; yerel `origin/master` bayatsa hukum bayat tabana goredir.
- [CAPABILITY_GAP: ci_run_sonucu_yerelde_yok] Verify kaydinin run sonucu yerelde olculmez.
- [CAPABILITY_GAP: a3_turev_tanimi_atlatilabilir] `$TestDir`'i tamamen silinen kopya "kapsam disi" listelenir (adiyla gorunur, FAIL olmaz).
- [CAPABILITY_GAP: araclar_zorlanmiyor] A1 ve A2'yi kosmak disipline baglidir; CI yalniz self-test'leri ve A3'u kosar.
- A1, `ci_gate.py`'yi degistiren bir PR'da FAIL verir (yorum karari 4).
- A1 merge edilmis karar uzerinde PASS vermez (§4.1a).
- Node bu VM'de yok: yerel `ci_verify.sh`'te `node` satirlari FAIL (ortam); CI `ubuntu` job'unda PASS.
- `ci_verify.ps1` limit payi 1 satir: bu dosyaya satir ekleyecek sonraki karar supersession beyan etmek zorunda kalir (A2 bunu 5 allowlist icin gosterir).

## 10. Sonraki karar (YAPILMADI, kapsam disi)
`incident_log`'a olay kaydi ve kural terfisi (SKL-OPS-001; insan onayi) · D-162 onleyici skill kontrolleri · `ci_gate.py` degisikligi (or. A3'un kapiya tasinmasi) · T7 · A3 turev taniminin sikilastirilmasi.

## 11. DECISION_LOG satir onerisi (kullanici yazar; BUILDER YAZMADI)
`| **D-167** | SUREC_ONLEYICI_ARACLAR: uc salt-okur surec araci + CI baglantisi. A1 review_precheck.py + on_kontrol.ps1 (commit sonrasi/push oncesi ci_gate --event local sarmalayicisi; self-test 20/20), A2 limit_scan.py (bir yolu limitleyen tum allowlist'ler; 14/14), A3 verifier_copy_check.py (sablon-turevi verifier kopyalari bayt-esit; 12/12; repo: 6 esit, 10 kapsam disi). Limit artisi YOK (ci_verify.sh 73/75, ci_verify.ps1 84/85). Otomatik review R1: 4 bulgu duzeltildi. Bagimsiz review: <reviewer>, <sha>, YUKSEK <n> / ORTA <n> / DUSUK <n>. | ICRA | D-167 CLOSED |`
