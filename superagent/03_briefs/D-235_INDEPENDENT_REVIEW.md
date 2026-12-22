# D-235 DELTA REVIEW — 5a927129a7c6fe2f9451902ae08f7ae89e6c551a..2e229770e782401c36a93b9ba9689cceae7799c8

## Gercek Durum (kanita bagli)

Delta 4 dosyadan olusuyor (`git diff --name-status`): `scripts/office_verifier_d235.ps1` (M), `superagent/00_charter/DECISION_LOG.md` (M), `superagent/03_briefs/D-235_INDEPENDENT_REVIEW.md` (M), `superagent/04_docs_memory_context/qa_reports/D-235-review.json` (M). `scripts/ci_gate.py`, `scripts/ci_regression.txt`, `tools/*` bu turda DEGISMEDI.

Zincir geometrisi olculdu: `2cd1a3d..HEAD` farki TAM OLARAK uc kapanis yoludur (`DECISION_LOG.md`, `D-235_INDEPENDENT_REVIEW.md`, `D-235-review.json`) ve `closing()` (`scripts/ci_gate.py:209-212`) bu uc yolu iceriyor. `2cd1a3d` HEAD'in atasidir (`ancestor_ok`). Yani review sonrasi yalniz kapanis yollari degismis — kapi `contributed()` semantigi ile tutarli, tasarlanmis kapanis akisi.

Verifier deltasi: `scripts/office_verifier_d235.ps1` icerigi `origin/master:scripts/office_verifier_d139.ps1` sablonunun `D-139`->`D-235` degisimiyle BAYT-ESIT kopyasidir (`tmpl_eq True`). Uc davranis tasinmis: (a) `:17` `DirectorySeparatorChar` tabanli repo-disi TestDir kontrolu, (b) `:73` `tools\` yoksa `scripts\` fallback'i, (c) `:76-80` self-test icin "exit 0 VE cikti bos degil" (`exit0+output`). (c) bir SERTLESTIRMEDIR (bos cikti + exit 0 fail-open'unu kapatir); (b) olcum yuzeyini genisletir ama master sablonunda zaten mevcut.

Sablon-pini muafiyeti (`scripts/ci_gate.py:521-523`) yalniz `blob(root, base, p) is None` kosulunda gecerli. Olculdu: dosya `origin/master`da YOK (`not_in_master`), `5a92712`de VAR (`in_prev`). Yani muafiyet mesru sekilde uygulaniyor; mevcut bir verifier'i degistirmek korunan yol olmaya devam ediyor. Sablon okunamazsa `tmpl = b""` -> yalniz bos dosyada eslesir -> fail-closed (`:516`).

Kayit butunlugu: `D-235-review.json` `report_sha256=5672f8a9f51f4af51f66aff4c97fdf3155d73f3c2452b790474bce9c363e14f6` = rapor dosyasinin `sha256sum` ciktisi (AYNI). `reviewed_sha=2cd1a3d...` HEAD'in atasi. `reviewer=deepseek` != `builder=devin`. Verdict satiri raporda TAM BIR KEZ (`D-235_INDEPENDENT_REVIEW.md:63`), `D-235_REPORT.md` icinde SIFIR. Kayit sayilari (yuksek 0 / orta 0 / dusuk 3) rapor satiriyla tutarli.

Kosulmayan: `python3 scripts/ci_gate.py --self-test` ve `bash scripts/ci_verify.sh` salt-okunur kisit nedeniyle KOSULMADI; brief'teki self-test sayim iddialari bu turda UNVERIFIED (kosulmadi).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Olcum aracini review sonrasi yumusatma | `scripts/office_verifier_d235.ps1:1-118` | `ci_gate.py:209-212` `closing()` + `2cd1a3d..HEAD` yalniz kapanis yolu (olculdu) | Kapanis commit'i disinda degisiklik yapilirsa DELTA REVIEW zorunlu (mekanizma calisiyor) |
| Sablon-pini muafiyetiyle korunan yoldan kacma | `ci_gate.py:521-523` | Muafiyet yalniz YENI dosya + bayt-esit sablon; sablon `origin/master`dan | Sablonun kendi zayifligi devralinir (pre-existing) |
| Self-test'in kosmadan gecmesi | `office_verifier_d235.ps1:76-80` | exit 0 + cikti uzunlugu > 0 (bu turda EKLENDI) | Tek karakter cikti yeterli (pre-existing, master sablonunda ayni) |
| Test adinin `scripts/` altina yonlendirilmesi | `office_verifier_d235.ps1:73` | `^[a-z0-9_]+$` ad filtresi + regresyon tabani | `scripts/*.py` icinde self-test'i olmayan dosya secilebilir (pre-existing) |
| Kapi girdisini PR'in yazmasi | `ci_gate.py:457` (`hreg` HEAD'den) | regresyon listesi kuculemez | Taban PR elinde (pre-existing, delta disi) |
| Sahte/tutarli review kaydi | `qa_reports/D-235-review.json` | sha256 + atalik + reviewer!=builder + tek verdict satiri | `[CAPABILITY_GAP: review_provenance]` — beyanli, D-220 operator capasi |
| Kullanici makinesinde kod / token / egress | Delta'da YOK (yalniz .ps1 olcum betigi + .md/.json) | — | Delta bu yuzeyi degistirmiyor |
| Donmus dosya gizli degisimi | Delta'da frozen dosya yok | `--no-renames`, harf duyarli | — |

## B) Bulgular

### Onceki tur bulgularinin durumu (drill11, reviewed_sha 1141435; onceki tur sayimlari: yuksek=0 orta=0 dusuk=3)

| Onceki bulgu | Durum | Kanit |
|---|---|---|
| D-1 (drill11): self-test cikti kontrolu UNVERIFIED | KAPANDI (kod duzeyinde) | `office_verifier_d235.ps1:76-80` `exit0+output` kosulu bu turda eklendi; davranis master sablonuyla bayt-esit |
| D-2 (drill11): kayit HEAD'i kapsamiyor | KAPANDI | `reviewed_sha=2cd1a3d`; `2cd1a3d..HEAD` yalniz 3 kapanis yolu (olculdu) |
| D-3 (drill11): DECISION_LOG ekleme mi | KAPANDI | Delta tek satir ekleme; `append_only` kapsaminda (`ci_gate.py:274`) |
| r2 Y-1 / O-1: tests tabani PR-kontrollu | ACIK (pre-existing) | `ci_gate.py` bu turda DEGISMEDI; delta bu bulguyu ne kapatir ne agirlastirir |
| r2 Y-2: verifier sablon-pini | KAPANDI | `ci_gate.py:521-523` muafiyet kodu mevcut; `tmpl_eq True` olculdu |
| r5/r6: korunan test dosyasi unfrozen | ACIK (tasarim) | allowlist unfrozen listesi; mekanik kapanis yok, brief'te gerekcelendirilmis |
| drill9 Y-1: review_provenance | ACIK / pre-existing | `AGENTS.md` §1b beyanli gap; bu PR exposure'i AZALTIYOR |

### Yeni bulgular (bu delta)

**D-1 — DUSUK — `scripts/office_verifier_d235.ps1:73`**
Senaryo: `$mod = 'tools\' + $t + '.py'`; dosya yoksa `scripts\` altina dusuyor. Allowlist `tests` girdisi `scripts/` altindaki bir betige cozulebilir; `scripts/` korunan yol oldugu icin yeni betik eklemek review gerektirir, ancak mevcut bir `scripts/*.py` (self-test'i zayif olan) test adi olarak secilebilir. Bu PR'in allowlist `tests` girdileri (`test_pilot_genel`, `test_office_pilot`) `tools/` altinda oldugundan bu PR icin fiili etkisi YOK; davranis master sablonundan bayt-esit devralindi.
Durum: UNVERIFIED (kosulmadi) — `scripts/` fallback'inin gercekte devreye girdigi bir senaryo bu turda kosulmadi.
Oneri: `scripts\` fallback'ini kaldir ya da `scripts/` cozumlemesini yalniz regresyon tabaninda BASE'de kayitli adlara izin verecek sekilde sinirla; negatif test ekle.

**D-2 — DUSUK — `scripts/office_verifier_d235.ps1:76-80`**
Senaryo: `exit0+output` kontrolu cikti UZUNLUGUNA bakiyor, test SAYISINA bakmiyor. `--self-test` cagrisinda tek satir basan (ya da stderr'e tek satir yazan, `2>&1` ile yakalanan) bir modul kosulsuz PASS alir. Yon fail-closed oldugu icin kapi atlatma degil, olcum kalitesi siniri.
Durum: UNVERIFIED (kosulmadi) — modul ciktilarinin gercek uzunlugu bu turda olculmedi; CI windows job'u `-DryRun` gorecektir.
Oneri: cikti icinde beklenen self-test sayisini (`N/N PASS` deseni) dogrula; negatif test: tek satir basan modul -> FAIL.

**D-3 — DUSUK — `superagent/03_briefs/D-235_INDEPENDENT_REVIEW.md:63` + `qa_reports/D-235-review.json:5`**
Senaryo: Kayit `reviewed_sha=2cd1a3d` gosteriyor, HEAD `2e22977`. Bu, zincirin TASARLANMIS ara durumudur ve kapanis commit'i tam olarak kapanis yollarini degistirdigi icin kapi bunu kabul eder (olculdu). Ancak kapanis commit'i bu raporun bayt-ayni haliyle yazilmazsa `report_sha256` uyusmaz ve gate kirmizi kalir.
Durum: Bulgu degil, kapanis kosulu. UNVERIFIED (kosulmadi): kapanis sonrasi gate kosusu.
Oneri: kapanis commit'inde `report_sha256` bu raporun sha256'si, `reviewed_sha` bu turun commit'i olsun; CI `ubuntu`+`windows`+`gate` uc job yesil gorulmeden merge edilmesin.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari, PR verdict'ine SAYILMAZ)

1. **ORTA — `scripts/ci_gate.py:240-242`**: `verifier_ok()` yalniz `-DryRun` ve `-BaseRef` alt-dizgilerinin varligina bakiyor; verifier'in bu davranisi gercekten uyguladigini olcmuyor. Master'da mevcut, bu PR exposure'i artirmiyor. D-24x adayi.
2. **ORTA — `scripts/ci_gate.py:457` + `:478-493`**: regresyon tabani HEAD surumunden (`hreg`) okunuyor; PR tabani genisletebilir. Onceki tur O-1 olarak kayitli, bu delta `ci_gate.py`'ye dokunmadigi icin degismedi. D-24x adayi.
3. **ORTA — `scripts/office_verifier_d139.ps1:76-80` (sablon)**: "cikti bos degil" kontrolu tek karakterle saglanir; self-test sayisi olculmuyor. Pre-existing; d235 bu turda sablona hizalandigi icin ayni sinir devralindi. D-24x adayi.
4. **ORTA — `[CAPABILITY_GAP: review_provenance]`**: tutarli sahte review kaydi mekanik olarak engellenemez; `report_sha256`/`reviewed_sha`/`reviewer != builder` yalniz tutarsiz sahteciligi yakalar. `AGENTS.md` §1b'de beyanli, D-220 ile operator merge kararina capali. Bu PR exposure'i AZALTIYOR (G-1/G-2/G-6 tutarsizlik sinifini kapatti). D-241 adayi.
5. **DUSUK — squash-merge yapisal izi**: `reviewed_sha`'nin master tarihinde bulunmamasi squash'in dogal sonucudur; PR bulgusu degil.

## C) Sonuc

YUKSEK: 0 ORTA: 0 DUSUK: 3

Incelenen tam SHA: `2e229770e782401c36a93b9ba9689cceae7799c8` (delta tabani `5a927129a7c6fe2f9451902ae08f7ae89e6c551a`, base `origin/master`).

Merge tavsiyesi: **Kosullu EVET.** Delta yeni yetki/token/egress yuzeyi acmiyor; olcum aracini guvenilen master sablonuyla bayt-esit hizaliyor ve self-test fail-open'unu KAPATIYOR (sertlestirme). Kapi bu degisikligi dogru sekilde DELTA REVIEW'a tabi tuttu ve kapanis yolu disiplini olculdu. Kapanis icin zorunlu: (a) bu raporun bayt-ayni hali `D-235_INDEPENDENT_REVIEW.md` olarak yazilsin, (b) `qa_reports/D-235-review.json` `report_sha256` bu raporla esitlensin ve `reviewed_sha` kapanis oncesi HEAD'e cekilsin, (c) CI `ubuntu`+`windows`+`gate` uc job kapanis commit'inde YESIL olsun, (d) D-2 icin windows log'unda `outlen>0` kaniti gorulsun. Merge operatorundur (C-1).

## D) KANIT

komut: git diff --name-status 5a927129a7c6fe2f9451902ae08f7ae89e6c551a..2e229770e782401c36a93b9ba9689cceae7799c8 | exit: 0
komut: git log --oneline -6 2e229770e782401c36a93b9ba9689cceae7799c8 | exit: 0
komut: git diff 5a927129a7c6fe2f9451902ae08f7ae89e6c551a..2e229770e782401c36a93b9ba9689cceae7799c8 -- scripts/office_verifier_d235.ps1 | exit: 0
komut: sha256sum superagent/03_briefs/D-235_INDEPENDENT_REVIEW.md | exit: 0
komut: grep -cE "YUKSEK: [0-9]+ ORTA: [0-9]+ DUSUK: [0-9]+" superagent/03_briefs/D-235_INDEPENDENT_REVIEW.md superagent/03_briefs/D-235_REPORT.md; grep -nE "YUKSEK: [0-9]+ ORTA: [0-9]+ DUSUK: [0-9]+" superagent/03_briefs/D-235_INDEPENDENT_REVIEW.md | exit: 0
komut: python3 -c "a=open('scripts/office_verifier_d139.ps1',encoding='utf-8-sig').read();b=open('scripts/office_verifier_d235.ps1',encoding='utf-8-sig').read();print('tmpl_eq',a.replace('D-139','D-235')==b)"; grep -n "def closing" -A12 scripts/ci_gate.py | exit: 0
komut: git diff --stat origin/master -- scripts/office_verifier_d139.ps1; sed -n '505,530p' scripts/ci_gate.py | exit: 0
komut: git merge-base --is-ancestor 2cd1a3d49665df84db6b9708d76488082dedd038 HEAD && echo ancestor_ok; git diff --name-only 2cd1a3d49665df84db6b9708d76488082dedd038..HEAD | exit: 0
komut: git cat-file -e origin/master:scripts/office_verifier_d235.ps1 && echo in_master || echo not_in_master; git cat-file -e 5a927129a7c6fe2f9451902ae08f7ae89e6c551a:scripts/office_verifier_d235.ps1 && echo in_prev || echo not_in_prev | exit: 0
komut: grep -n "reviewed_sha\|yuksek\|orta\|dusuk\|report_sha256\|reviewer\|builder" superagent/04_docs_memory_context/qa_reports/D-235-review.json | head -20 | exit: 0

Not: `python3 scripts/ci_gate.py --self-test` ve `bash scripts/ci_verify.sh` salt-okunur kisit nedeniyle KOSULMADI; ilgili iddialar UNVERIFIED (kosulmadi).

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
