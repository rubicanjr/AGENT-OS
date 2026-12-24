# D-259 BAGIMSIZ GUVENLIK INCELEMESI (COK KISA DELTA)

## Gercek Durum (kanita bagli)

Incelenen commit: 300d4f49192cc741bd5fea77a7380c44a75abdf8 (base 7405d09b634c594b49725dc3e50b4918e1b9f79f). Onceki tur d16e096abad8bf7ca34a61d22327435f4b275345 idi.

`git diff d16e096..HEAD -- scripts/ofis_guncelle.py` ciktisi TEK bir ekleme satiri gosteriyor: `scripts/ofis_guncelle.py:246` — `kur()` test yardimcisinda, `git clone` sonrasinda `g(work, "config", "maintenance.auto", "false")` ve `g(work, "config", "gc.auto", "0")`. Urun kodu (`guncelle()`, `gecis()`, `yarim_durum()`, `main()`) bu delta'da DEGISMEDI; diff'te baska huni yok. Yani degisiklik yalniz test ortami kurulumudur.

Neden gizlenen bir hata degil (olculdu):
- `yarim_durum()` (`scripts/ofis_guncelle.py:147-162`) yalniz `.git` kok dizinindeki `*.lock` dosyalarina ve `refs/**` altindaki `*.lock` dosyalarina bakiyor (`:153-154`); `objects/` altina BAKMIYOR. Yani `.git/objects/maintenance.lock` urun kodunun hicbir zaman olcmedigi bir yoldur.
- `gecis()` (`:164-205`) kilit taramasi yapmaz; `--no-optional-locks` ile `status` cagirir (`:186`).
- Asiri genis olan olcu TEST yardimcisi `iz()` (`:346-350`) idi: tum `.git` agacini `*.lock` icin dolasiyor, dolayisiyla git'in fetch sonrasi arka plan bakimi (`maintenance.lock`) testi ara sira dusuruyordu. Duzeltme bu test-olcusunu daraltmak yerine test depolarinda arka plan bakimini kapatiyor; urun davranisi ve guvenlik denetimleri aynen kaliyor.
- Ayar yalniz `work` klonunda (`g(work, ...)`) yapiliyor; kullanicinin gercek deposuna, `up` deposuna ya da `%LOCALAPPDATA%` tarafina yazilmiyor. Kullanici makinesinde kosan urun yolunda davranis degisikligi YOK.

Olcum: `python3 scripts/ofis_guncelle.py --self-test` -> SELFTEST PASS (36/36), exit 0 (R1-R11 dahil, R10 kilit blogu dahil).

Kapi atlatma yonu: delta allowlist, korunan yol listesi, workflow, `ci_gate.py`, verify kaydi veya DECISION_LOG'u degistirmiyor; yeni subprocess/token/egress/CORS yuzeyi yok. Exposure ARTMIYOR.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma (fail-open yesil) | scripts/office_verifier_d259.ps1 (degismedi), scripts/ci_gate.py (degismedi) | limit/frozen/journal olcumleri; bos cikti + exit 0 FAIL; frozen olcumu base'deki ci_gate.py'de | Kapi BASE'deki ci_gate.py ile kosar; verifier icerigi PR'dan gelir (beyanli gap) |
| Kapinin girdilerini PR'in yazmasi | D-259_allowlist.json (degismedi) | gate allowlist'i base'den okur | allowlist/verifier icerigi BUILDER beyanidir (CAPABILITY_GAP: ci_tanimi_pr_icinden) |
| Donmus dosyanin gorunmeden degismesi | scripts/ofis_guncelle.py (unfrozen) | `--no-renames`, harf duyarli frozen olcumu, journal yasagi, verify append-only | tools/ altindaki diger moduller varsayilan korunmaz (beyanli) |
| Kullanici makinesinde istenmeyen kod | scripts/ofis_guncelle.py:164-205 (degismedi) | temiz agac, port kapali, kilit/bitmemis islem, harf cakismasi, guvensiz ad, yerel ezme denetimi; `reset --hard`/`--force`/`clean` yok | ofis sabit uc port disinda aciksa gorulmez (beyanli sinir) |
| Test ortami ayarinin urun davranisini gizlemesi | scripts/ofis_guncelle.py:246 | ayar yalniz test klonunda; urun kodu `objects/` kilidine hic bakmiyor | yok (olculdu) |
| Kayit butunlugu (verify/review/DECISION_LOG) | qa_reports/D-259-review.json, DECISION_LOG.md (degismedi) | gate: journal degisemez, verify append-only, DECISION_LOG yalniz append | review kaydinin kokeni mekanik dogrulanamaz (beyanli gap) |

## B) Bulgular

YUKSEK bulgu YOK. Bu turda kapi atlatma, yetki yukseltme, gizli deger sizmasi, kullanici makinesinde istenmeyen kod veya kayit sahteciligi ureten bir degisiklik olculmedi.

D-259-D5 · DUSUK · scripts/ofis_guncelle.py:346-350
Senaryo: `iz()` hala tum `.git` agacindaki `*.lock` dosyalarini dolasiyor; arka plan bakimi kapatildigi icin simdilik kararli, ancak ileride baska bir arka plan islemi (commit-graph, fetch, fsmonitor) gecici kilit birakirsa ayni sinifta ara sira dusen test geri gelebilir. Urun kodu etkilenmez; yalniz test gurultusu.
Oneri: `iz()` kilit taramasini `yarim_durum()` ile ayni kapsama daralt (`.git` koku + `refs/**`), boylece test olcusu urun olcusuyle ayni seyi olcer.

D-259-D6 · DUSUK · superagent/03_briefs/D-259_REPORT.md (son bolum)
Senaryo: "Linux'ta dorderli paralel 120 kosunun 120'si 36/36" iddiasi bu turda benim tarafimdan kosulmadi; tek kosu 36/36 PASS olculdu. Iddia UNVERIFIED (kosulmadi) olarak isaretlenmeli.
Oneri: yok; rapor zaten olcum ortamini (yerel Linux, CI degil) beyan ediyor.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari, ORTA)

- G-1 (D-24x aday): allowlist + verifier sablonu PR'in kendisi tarafindan yaziliyor; gate yalniz `[switch]$DryRun` ve `$BaseRef` varligini olcuyor. Onceden var, beyanli (CAPABILITY_GAP: ci_tanimi_pr_icinden); bu PR exposure'i artirmiyor.
- G-2 (D-24x aday): review kaydinin gercekten bagimsiz oturumdan geldigi mekanik dogrulanamiyor (CAPABILITY_GAP: review_kaydi_builder_yazar; D-220 operator guven capasi).
- G-3 (D-24x aday): branch protection yok (CAPABILITY_GAP: branch_protection_yok); merge disiplini ajan + operator denetiminde.
- G-4 (D-24x aday): `tools/` altindaki moduller varsayilan olarak korunmaz (CAPABILITY_GAP: docs_only_dizini kalan kismi).
- G-5 (yapisal, bulgu degil): squash-merge sonrasi `reviewed_sha` master tarihinde bulunmaz; `tree_sha` + `run_url` kalici kanittir.
- G-6 (zincir isleyisi, bulgu degil): `qa_reports/D-259-review.json` icindeki `reviewed_sha` d16e096 hala HEAD'i (300d4f4) kapsamiyor; bu turun sonucuyla yenilenecegi beyan edildi, gecici (transient) durumdur.

## C) Sonuc

YUKSEK: 0 ORTA: 0 DUSUK: 2

Incelenen tam SHA: 300d4f49192cc741bd5fea77a7380c44a75abdf8 (base 7405d09b634c594b49725dc3e50b4918e1b9f79f).
Onceki tur sayimlari: yuksek=0 orta=0 dusuk=4 (d16e096; D1-D4 kararlari D-259_REPORT.md icinde).
Merge tavsiyesi: YUKSEK bulgu yok; delta yalniz test ortami ayaridir ve urun kodunu, kapilari, allowlist'i veya kayitlari degistirmiyor. Merge, kapanis commit'inde (a) bu raporun `superagent/03_briefs/D-259_INDEPENDENT_REVIEW.md` olarak girmesi, (b) `qa_reports/D-259-review.json` icindeki `reviewed_sha`/`report_sha256`/bulgu sayilarinin bu turla yenilenmesi ve (c) uc job (ubuntu, windows, gate) yesil olduktan sonra operator tarafindan yapilmalidir. Windows canli gidis-donus ve eski surumun yeni gunlugu okumasi UNVERIFIED (kosulmadi).

## D) KANIT

komut: git rev-parse HEAD | exit: 0
komut: git diff d16e096abad8bf7ca34a61d22327435f4b275345 HEAD -- scripts/ofis_guncelle.py | exit: 0
komut: grep -n "lock\|objects\|def iz\|def yarim_durum\|def gecis" scripts/ofis_guncelle.py | exit: 0
komut: python3 scripts/ofis_guncelle.py --self-test | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
