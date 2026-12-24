# D-266 BAGIMSIZ GUVENLIK INCELEMESI (delta turu 2)

## Gercek Durum (kanita bagli)
Incelenen commit: 84879b06f706922922845bd88141f3d9d0210861 (`git rev-parse HEAD` ile dogrulandi). Onceki incelenen: e2fc6be95062bc09c59d8ee5951f64e27b046210. Base: d-265-kayit-maskeleme.

Delta kapsami `git diff --name-status --no-renames e2fc6be..HEAD` ile olculdu: 8 dosya, 3 M + 5 A, rename/silme/harf varyanti YOK. Kod degisikligi TEK dosyada ve TEK satirda: `tools/agent_loop.py:266-267` (D266-2 test ifadesi). Kalan 7 dosya kapanis kaydidir (D-265/D-266 review md + review json + REPORT + DECISION_LOG).

Olculen ana sonuclar:
- Determinizm iddiasi DOGRULANDI: `python3 tools/agent_loop.py --self-test` 5 kez kosuldu, besi de exit 0. Onceki turda D266-2'nin iki ayri `budget.snapshot()` cagrisindaki `elapsed` milisaniye farkiyla dustugu teshisi bu turda dogrulandi (gevsetme oncesi kod `son["budget"] == x["budget"]` idi, `tools/agent_loop.py:266`).
- Gevsetmenin siniri dar: yeni ifade `type(son["budget"]["elapsed"]) is float` + `{**son["budget"], "elapsed": 0} == {**x["budget"], "elapsed": 0}`; yani `elapsed` DISINDAKI tum butce alanlari (iterations, tokens, searches, limits) hala birebir karsilastiriliyor. `elapsed` degeri artik hic karsilastirilmiyor (negatif/asiri deger de gecer).
- Kayit butunlugu: `sha256sum` ile olculdu — `D-266_INDEPENDENT_REVIEW.md` = `03d13370c5c9c920364fd5e602047259667db11ae1d62b101eaf6972e3afd394`, `D-266-review.json:8` `report_sha256` ile BIREBIR; `D-265_INDEPENDENT_REVIEW.md` = `112833406ff6a1c7fb04609396c3311c7ef1061dbff745a7b727580586f34497`, `D-265-review.json` ile BIREBIR. Rapor baytlari degismemis.
- `git merge-base --is-ancestor e2fc6be HEAD` -> ANCESTOR_OK; `reviewed_sha` head'in atasi (kapi kosulu 4'un ilk yarisi saglanir).
- DECISION_LOG D-266 satiri onceki tur sayimlariyla tutarli: `deepseek e2fc6be yuksek 0 orta 2 (gerekceli kabul) dusuk 3`.
- Dondurulmus yol: `tools/tracing.py`, `tools/compaction.py`, `tools/approvals.py`, `tools/redaction.py`, `office_events.jsonl`, workflow ve `scripts/ci_protected_paths.txt` bu delta'da DEGISMEDI (name-status ile olculdu).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: test gevseterek yesil gorme | tools/agent_loop.py:266-267 | Gevsetme yalniz `elapsed` alaninda; diger butce alanlari birebir; self-test 5/5 exit 0 | `elapsed` degeri hic olculmuyor (negatif deger de gecer) — D-1 |
| Review kaydinin kapsami yanlis beyan etmesi | superagent/04_docs_memory_context/qa_reports/D-266-review.json:5,13 | `reviewed_sha` atalik olcumu + `ci_gate.py:413` + delta kurali (`ci_gate.py:272,826`) | Kayit "review sonrasi yalniz D-265 kapanis kaydi" diyor; `tools/agent_loop.py` de degisti — O-1 |
| Kapi girdilerini PR'in yazmasi | D-266_allowlist.json:1-47; scripts/office_verifier_d266.ps1 | `ci_gate.py --frozen-only` degisen yolu `unfrozen` ile karsilastirir | Delta'da D-265 kapanis dosyalari D-266 allowlist'inde YOK — O-2 |
| Donmus dosyanin gorunmeden degismesi | tum delta | `--no-renames`, harf duyarli frozen olcumu | Yok (olculdu: 8/8 yol gorunur, rename yok) |
| Kayit sahteciligi (review/verify/DECISION_LOG) | review json + DECISION_LOG | `report_sha256` bayt ozeti iki kayitta da tuttu; verify kaydi bu PR'da yok | Yok (olculdu) |
| Kullanici makinesinde istenmeyen kod | tools/agent_loop.py (delta: 1 satir) | stdlib-only, ag/LLM/subprocess yok | Yok (olculdu) |
| Iz kaydina gizli deger sizmasi | tools/agent_loop.py:22-26,143 | `MaskeliTracer` -> `mask_value`; `Tracer.log` icinde `scrub` | Kimlik alanlari `keep` ile maskeden muaf — D-2 |

## B) Bulgular

### Onceki tur bulgularinin durumu

**O-1 (onceki tur) · ORTA · tools/agent_loop.py:28-35, 186 — KISMEN KAPANDI (gerekceli kabul)**
`D-266_REPORT.md:44` gerekcesi: "dosya tektir ve basarili her yazim onceki kosunun kaydini zaten siler. Yazilamadiginda silmek, devam noktasini kaybettirir ama yanlis adimdan devamı onler." Gerekce fail-closed yonde ve kabul edilebilir: yabanci kaydin silinmesi veri kaybi uretir, yanlis devam ise yanlis is uretir; ikincisi agir basar. ANCAK gerekce yalniz REPORT'ta; `D-266_BRIEF.md` gap listesinde "yabanci/gecerli kayit silinir" sinifi YOK (yalniz `[CAPABILITY_GAP: silinemeyen_eski_kayit]` var). Yeniden acmak icin yeni kanit yok; kalan is beyan eksikligi.

**O-2 (onceki tur) · ORTA · tools/agent_loop.py:186-190 · tools/eval_runner.py:41,68 — KISMEN KAPANDI (beyan edildi)**
`D-266_REPORT.md:45` "kaydı yazılamayan duraklama `ok: false` döner ve `eval_runner` onu başarısız ölçüm sayar; `error` alanı nedeni ayırır" diyerek olcum semantigi degisikligini beyan ediyor. Beyan dogru ve yeterli; ancak `paused=True` + `ok=False` kombinasyonunu tuketen bir kural yok ve bu gap listesine eklenmemis. Yeniden acmak icin yeni kanit yok.

**D-1 (onceki tur) · DUSUK · tools/agent_loop.py:20,22-26,257-262 — ACIK**
`IZ_KIMLIK` alanlari `mask_value`'dan muaf; `skill_id="5320001122"` izde aynen kaliyor. Bu delta'da degismedi. `[CAPABILITY_GAP: iz_kimlik_alani]` beyanli; "keep maskeyi tamamen devre disi birakir" nuansi hala gap metninde yok.

**D-2 (onceki tur) · DUSUK · tools/agent_loop.py:22-26 · tools/redaction.py:73-87 — ACIK**
`mask_value` sozluk/liste ozyinelemesinde `RecursionError` yakalamiyor; `MaskeliTracer.log` de yakalamiyor. Onceki `scrub` da ozyinelidir, yani exposure artmiyor. Bu delta'da degismedi.

**D-3 (onceki tur) · DUSUK · scripts/office_verifier_d266.ps1:78-96 — ACIK**
Verifier self-test icin yalniz exit=0 + bos olmayan cikti olcuyor, `[OK]` SAYISINI olcuyor degil; sayim kapisi PR'in kendi `ci_verify.sh` surumunde. Bu delta'da degismedi.

### Yeni bulgular (bu delta)

**O-1 · ORTA · superagent/04_docs_memory_context/qa_reports/D-266-review.json:5,13**
Senaryo: Kayit `reviewed_sha = e2fc6be...` ve `"not": "Inceleme sonrasi yalniz D-265 kapanis kaydi birlestirildi."` diyor. Olculen gercek: review'dan sonra `tools/agent_loop.py` de degisti (`git diff --name-status e2fc6be..HEAD` -> `M tools/agent_loop.py`). Yani kaydin kapsam beyani EKSIK. Kapi tarafi fail-closed: `ci_gate.py:413` `reviewed_sha` ataligini olcer, `ci_gate.py:272,826` (G16) "review'dan sonra kod degisti -> DELTA REVIEW" kuralini uygular; `tools/agent_loop.py` kapanis yolu degildir, dolayisiyla bu PR mevcut kayitla `gate` job'unda KIRMIZI kalir. Kapi atlatma YOK; kayit beyaninin dogrulanabilirligi zayif. (Kosulmadi — UNVERIFIED: `ci_gate.py` bu dalda kosulmadi, davranis koddan okundu.)
Onerilen duzeltme: `not` alanini "review sonrasi D-265 kapanis kaydi + D266-2 test determinizm duzeltmesi" olarak duzelt ve `reviewed_sha`'yi yeni HEAD'e tasiyan bir delta review kaydi ekle (ya da D266-2 degisikligini geri al).

**O-2 · ORTA · superagent/03_briefs/D-266_allowlist.json:1-47 (delta: D-265_* dosyalari)**
Senaryo: Delta 5 yeni dosya ekliyor; bunlardan `superagent/03_briefs/D-265_INDEPENDENT_REVIEW.md`, `superagent/04_docs_memory_context/qa_reports/D-265-review.json` ve `superagent/03_briefs/D-265_REPORT.md` degisikligi D-266 allowlist `unfrozen` listesinde YOK (liste yalniz D-266_* ve DECISION_LOG tasiyor). AGENTS.md kurali "degisen her yol `unfrozen`'da olmali" oldugu icin kapi bu yollari frozen ihlali sayabilir. Kapi muafiyeti (kapanis yolu istisnasi) bu dalda `grep -n "KAPANIS|closure|_CLOSURE" scripts/ci_gate.py` ile BULUNAMADI; yani muafiyet yoksa sonuc FAIL'dir (fail-closed, atlatma degil). (Kosulmadi — UNVERIFIED: `ci_gate.py --frozen-only` kosulmadi.)
Onerilen duzeltme: D-265 kapanis dosyalarini ayri PR'a tasi ya da D-266 allowlist'ine D-265 kapanis yollarini gerekcesiyle ekle; kapi davranisini `python3 scripts/ci_gate.py --frozen-only --base-ref origin/d-265-kayit-maskeleme` ile olc.

**D-1 · DUSUK · tools/agent_loop.py:266-267**
Senaryo: D266-2 testi gevsetildi: once `son["budget"] == x["budget"]` (tam esitlik) idi, simdi `elapsed` disindaki alanlar esit + `elapsed` yalniz `float` tipinde. Gevsetme determinizm icin MESRU (duvar saati milisaniyesi iki snapshot arasinda degisir; 5/5 exit 0 bunu dogruluyor) ve diger butce alanlari hala birebir. Ancak `elapsed` degeri artik hic olculmuyor: negatif ya da absurt bir deger de testi gecirir. Ayrica bu degisiklik `D-266_REPORT.md` Kapanis bolumunde BEYAN EDILMEMIS (yalniz "maskelenemeyen durum da yazilamadi sayilir" eklenmis). T9 ("mevcut test degismedi") ihlali degildir: D266-2 bu PR'da eklenen yeni testtir.
Onerilen duzeltme: `0 <= son["budget"]["elapsed"]` alt sinirini ekle ve degisikligi REPORT Kapanis bolumunde beyan et.

**D-2 · DUSUK · tools/agent_loop.py:20,22-26 (onceki tur D-1 ile ayni yuzey)**
`keep` alanlari maskeden muaf; gap metni "yalniz scrub'in bildigi dort bicim kapanir" diyerek siniri dogru ciziyor ama "keep mask_value'yi tamamen atlar" cumlesi yok. Bu delta'da degismedi.

**D-3 · DUSUK · scripts/office_verifier_d266.ps1:78-96**
Verifier `[OK]` sayisini olcmuyor; "26 test gecti" iddiasinin kaniti PR'in kendi `ci_verify.sh` surumunde. Bu delta'da degismedi.

**D-4 · DUSUK · superagent/03_briefs/D-266_REPORT.md:26**
DECISION_LOG satirinda `bagimsiz inceleme: <inceleyici> <sha> yuksek <n> orta <n> dusuk <n>` gibi DOLDURULMAMIS yer tutucular var (REPORT icindeki kopya). Gercek `DECISION_LOG.md` satiri dolu ve tutarli; yalniz REPORT kopyasi yer tutucu tasiyor. Kayit butunlugu acisindan risk yok, kapanista temizlenmeli.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)
1. **Allowlist'i PR kendisi yazar** (D-24x aday, ORTA): `unfrozen`/`limits`/`tests` PR'in kendi dosyasinda; master'da zaten mevcut (`[CAPABILITY_GAP: ci_tanimi_pr_icinden]`), bu PR exposure'i artirmiyor.
2. **Verifier sablonu bayt kopya** (D-24x aday, DUSUK): `office_verifier_d266.ps1` D-265 sablonunun kopyasi; olcum degeri `ci_gate.py`'ye delege oldugu icin sinirli.
3. **Review provenance** (D-24x aday, ORTA): `report_sha256` bayt ozeti iki kayitta da tuttu (bu turda olculdu, olumlu), ancak kaydin gercekten bagimsiz oturumdan geldigini kapi mekanik kanitlayamiyor (`[CAPABILITY_GAP: review_provenance]`).
4. **Squash-merge yapisal notu**: `reviewed_sha`'nin master tarihinde bulunmamasi squash'in sonucudur; bulgu sayilmadi.
5. Onceki tur sayimlari: yuksek=0 orta=2 dusuk=3 (e2fc6be). Bu turda O-1/O-2 gerekceli kabul olarak KISMEN kapandi; D-1..D-3 acik kaldi.

## C) Sonuc
YUKSEK: 0 ORTA: 3 DUSUK: 4
Incelenen tam SHA: 84879b06f706922922845bd88141f3d9d0210861
Merge tavsiyesi: Kapi atlatma, yetki yukseltme, gizli deger sizmasi artisi, kullanici makinesinde istenmeyen kod veya kayit sahteciligi bulunmadi; `report_sha256` ozetleri iki review kaydinda da baytlarla birebir tuttu ve self-test 5/5 deterministik. Ancak bu haliyle merge edilmemeli: (a) O-1 — review kaydinin `not` alani review sonrasi `tools/agent_loop.py` degisikligini gizliyor ve `reviewed_sha` HEAD'i kapsamiyor, kapi bunu DELTA REVIEW ile kirmizi yakar; (b) O-2 — D-265 kapanis dosyalari D-266 allowlist'i disinda, kapi muhtemelen frozen ihlali verir. Ikisi de fail-closed yonde oldugu icin YUKSEK degil. Kosul: O-1 icin yeni delta review kaydi (veya D266-2 geri alimi), O-2 icin allowlist/kapsam duzeltmesi, ardindan `ubuntu`/`windows`/`gate` yesil.

## D) KANIT
komut: git diff --name-status --no-renames e2fc6be95062bc09c59d8ee5951f64e27b046210..84879b06f706922922845bd88141f3d9d0210861 | exit: 0
komut: git diff --stat e2fc6be95062bc09c59d8ee5951f64e27b046210..84879b06f706922922845bd88141f3d9d0210861 | exit: 0
komut: git diff e2fc6be95062bc09c59d8ee5951f64e27b046210..84879b06f706922922845bd88141f3d9d0210861 -- tools/agent_loop.py | exit: 0
komut: python3 -c "import subprocess as s;[print(i,s.run(['python3','tools/agent_loop.py','--self-test'],capture_output=True,text=True).returncode) for i in range(5)]" | exit: 0
komut: sha256sum superagent/03_briefs/D-266_INDEPENDENT_REVIEW.md superagent/03_briefs/D-265_INDEPENDENT_REVIEW.md | exit: 0
komut: git merge-base --is-ancestor e2fc6be95062bc09c59d8ee5951f64e27b046210 HEAD && echo ANCESTOR_OK; git rev-parse HEAD | exit: 0
komut: grep -n "reviewed_sha\|\"not\"" superagent/04_docs_memory_context/qa_reports/D-266-review.json | exit: 0
komut: grep -n "delta\|reviewed_sha" scripts/ci_gate.py | head -20 | exit: 0
komut: grep -n "KAPANIS\|closure\|_CLOSURE" scripts/ci_gate.py | head -15 | exit: 0
komut: grep -n "budget" tools/agent_loop.py | head -20 | exit: 0
komut: grep -n "D266-2\|degismedi\|T9" superagent/03_briefs/D-266_BRIEF.md superagent/03_briefs/D-266_REPORT.md | exit: 0
komut: python3 tools/agent_loop.py --self-test 2>&1 | grep -c "[OK]" | exit: REDDEDILDI (salt-okunur kapi; [OK] sayimi kosulmadi -> UNVERIFIED)

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
