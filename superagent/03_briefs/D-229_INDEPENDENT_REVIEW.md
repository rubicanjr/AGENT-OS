# D-229 BAGIMSIZ GUVENLIK REVIEW — lenient-close

## Gercek Durum (kanita bagli)

Incelenen commit: `88e121ccf828166c43152370f6165f6eff7afae2` (base `origin/master`). Kapsamdaki 7 dosyanin
tamami okundu; PR aciklamasina ve builder raporuna guvenilmedi, iddialar ayri ayri olculdu.

Olculen gercekler:

- `tools/office_pilot.py` = **445 satir** (allowlist limiti 460 → uyumlu), sha256
  `564f1cca23e78f182fa37b25fdcb0da1ff975b97c29bf961d7ed2df5b8550790`. REPORT'un `564f1cca23e78f18`
  iddiasi **DOGRU**.
- `tools/test_office_pilot.py` = **726 satir** (limit 750 → uyumlu), sha256 `521b421eff7ac7ad...`.
  REPORT iddiasi **DOGRU**.
- `tools/office_pilot_cloud.py` = 56 satir (limit 90), `D-229_BRIEF.md` 63 (limit 90),
  `D-229_REPORT.md` 41 (limit 90), `D-229.json` 14 (limit 30). **Tum limitler uyumlu.**
- Degisen uc kod dosyasi da BASE korunan yol listesinde: `scripts/ci_protected_paths.txt:16`
  (`tools/office_pilot.py`), `:32` (`tools/test_office_pilot.py`), `:34` (`tools/office_pilot_cloud.py`).
  → Bu PR **guvenlik-kritik**; bagimsiz review kaydi zorunlu.
- `scripts/office_verifier_d229.ps1` agacta **YOK** (yalniz `d139` ve `d227` mevcut) → `ci_gate.py:424`
  `verifier_ok()` basarisiz, `:442` "karar D-229 icin allowlist ya da verifier yok" → kapi **kirmizi**.
- `qa_reports/D-229-review.json` diff'te **YOK** → `ci_gate.py:468` korunan yol icin review kaydi ister →
  kapi **kirmizi**.
- Lenient aktivasyonunun tek cagirani `tools/office_pilot_cloud.py:30`; `git grep` ile dogrulandi, baska
  cagiran yok. Windows yollari (`office_control.py:229`, `:359`) yalniz `pilot.lookup` cagiriyor, aktivasyon yok.
- Bulut closure satiri **YAZAMIYOR**: `record()` → `transition()` (`office_pilot.py:219-234`) COMMITTER rolunu
  hicbir dalda kabul etmiyor; `close_task` yalniz `office_control` tarafindan cagriliyor. Brief'in
  "bulut hic closure yazmaz" iddiasi **mekanik olarak DOGRU**.
- `matches()` strict dali davranis degistirmiyor: `keys = set(target)` iken `all(data[k]==target[k] for k in keys)`
  eski `all(data[k]==v for k,v in target.items())` ile **esdeger** (`office_pilot.py:153-160`).
- `validate_close` strict dali: `receipts.pop(receipt(data), None) == canonical(data)`; `canonical()` asla
  `None` dondurmedigi icin kabul kumesi eski `KeyError` surumuyle **ayni** (`:213-217`).
- `require(not proofs)` iki modda da kosuyor (`:275`) — iddia **DOGRU**.
- Diff'te allowlist disi yol, journal degisikligi, DECISION_LOG degisikligi, workflow/verifier degisikligi
  **YOK**. D-229 base `DECISION_LOG.md`'de kayitli degil (yalniz D-227 satiri var) — kapi kuralina uygun.
- **Testler KOSULAMADI** (salt-okunur kisit). "30/30 yesil", "gercek journal kopyasinda lenient PASS"
  iddialari **UNVERIFIED (kosulmadi)**.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: korunan yolda review'suz yesil | `ci_gate.py:457-468`; `ci_protected_paths.txt:16,32,34` | Review kaydi yoksa gate FAIL; bu SHA'da kayit yok → kirmizi | **Yok** (fail-closed calisiyor); PR bu SHA'da merge edilemez |
| Kapi atlatma: verifiersiz karar | `ci_gate.py:424,442`; `scripts/` (d229 yok) | `verifier_ok()` + `-DryRun/-BaseRef` zorunlu | **Yok** (fail-closed); teslim eksigi |
| Lenient modun Windows'a sizmasi | `office_pilot.py:113-118`, `:211`, `:279` | Modul-global bayrak + `GITHUB_ACTIONS=="true"` + tek cagiran `cloud.py:30` | DUSUK: bayrak process-global, geri alma API'si yok |
| Env ile dogrulama gevsetme (AGENTS.md 2.4) | `office_pilot.py:115-118` | Env tek basina yetmiyor, acik cagri gerekiyor | DUSUK: `GITHUB_ACTIONS` duz env; "imkansiz" iddiasi fazla guclu |
| Sahte closure satirinin buluta sokulmasi | `office_pilot.py:205-217`, `:236-259` | Lenient'te de alan/operator/zaman/`event_seq`+`event_sha256` zinciri dogrulanir | DUSUK: `journal_id` muaf → baska makine closure'i kabul; beyanli gap |
| Cift-gonderim rezervasyonunun kaldirilmasi | `office_pilot.py:276-283` | Orphan-claim kontrolu iki modda kosar | DUSUK: claim **icerik** dogrulamasi lenient'te tamamen atlanir |
| Bulutun journal'i geri push edip Windows'u kilitlemesi | `office_pilot.py:326-345`; `office_pilot_sync.py:98-132` | Windows strict re-scan fail-closed | DUSUK: DoS yonu (ofis kullanilamaz) beyan edilmemis |
| Token/egress sizmasi | `office_pilot_cloud.py:16-30`; `pilot_collect.yml:24-28` | Secret'lar `environment: pilot`; yeni egress yok | **Yok** (yeni yuzey eklenmiyor) |
| Kayit butunlugu: QA self-score | `qa_reports/D-229.json:5-13` | 8 kriter, 5/3/0 | ORTA: `dogruluk=5` bagimsiz verify yokken kural ihlali |
| Donmus dosya gizli degisimi | `ci_gate.py:245-259` | `--no-renames`, harf duyarli, journal yasak | **Yok**: diff'te allowlist disi yol yok (olculdu) |

## B) Bulgular

### O-1 — ORTA — D-229 verifier scripti yok, karar kapisi bu SHA'da kirmizi
`scripts/office_verifier_d229.ps1` agacta yok (yalniz `d139`, `d227`). `ci_gate.py:424` `verifier_ok()` ile
`-DryRun`/`-BaseRef` destekli verifier arar; yoksa `:442` uzerinden docs-only dalina duser ve kod dosyalari
icin FAIL verir. AGENTS.md §3 Faz A.5 verifier kopyasini zorunlu kiliyor.
Senaryo: PR acilir, `gate` job'u kirmizi, merge bloke. Guvenlik acigi degil (fail-closed dogru calisiyor),
teslim eksigi. **Duzeltme:** `office_verifier_d139.ps1`'in `D-139`→`D-229` kopyasi eklenmeli ve allowlist
`unfrozen`'ina yazilmali.

### O-2 — ORTA — Bagimsiz review kaydi yok (merge'i bloke ediyor)
`qa_reports/D-229-review.json` diff'te yok; uc degisen dosya da korunan yolda. `ci_gate.py:468` review kaydi
olmadan yesil vermiyor. Bu review'in ciktisi (bu rapor + `report_sha256`) kayda islenmeden merge edilemez.
**Duzeltme:** bu rapor `superagent/03_briefs/D-229_INDEPENDENT_REVIEW.md` olarak eklenmeli;
`D-229-review.json` `reviewer=claude`, `builder=devin`, `reviewed_sha=88e121c...`, `yuksek=0`,
`report_sha256` ile yazilmali.

### O-3 — ORTA — QA kaydinda `dogruluk=5`, bagimsiz verify yokken kural ihlali
`qa_reports/D-229.json:5-13`: `bagimsizlik=3` (dogru) ama `dogruluk=5`. AGENTS.md §3 Faz B.5:
"Bagimsiz verify yoksa dogruluk kriteri 3." Bu SHA'da bagimsiz verify yok (CI kosmadi, review kaydi yok).
Kayit butunlugu ihlali; kapi bu alani okumadigi icin merge'i mekanik etkilemiyor ama self-score sisirilmis.
**Duzeltme:** `dogruluk` 3'e cekilmeli, `total` 36 olmali.

### D-1 — DUSUK — Lenient modda `journal_id` karsilastirmasi tamamen dusuyor
`office_pilot.py:157`: `keys = set(target) - {"journal_id"} if lenient else set(target)`. `journal_id` =
`sha256(normcase(journal yolu))` (`:103-104`) — yola bagli anti-kopya kaniti. Lenient'te bu kanit **tamamen**
kaldiriliyor; alan `CLOSE_FIELDS` icinde kaldigi icin satirda bulunmak zorunda ama degeri denetlenmiyor.
Brief bunu beyan ediyor (`[CAPABILITY_GAP: closure_provenance_bulutta_yapisal]`), ancak sonuc su: baska bir
makinenin/journal'in closure satiri bulutta yapisal olarak kabul edilir. Bulut closure yazamadigi ve Windows
strict re-scan yaptigi icin yetki yukseltme yok; etki state-karismasi/DoS ile sinirli.
**Duzeltme (opsiyonel):** lenient modda `journal_id`'yi "bos degil + 64 hex" olarak dogrula; tamamen atlama.

### D-2 — DUSUK — Claim icerik dogrulamasi lenient'te tamamen atlaniyor (beyanla uyumsuz)
`office_pilot.py:279-283`: `if not _LENIENT_CLOSE:` blogu **tum** donguyu atliyor — hem `regular()` hem
`read_bytes()` icerik kontrolu. Brief ise "Claim muafiyeti **yalniz zorunlulugu** kaldirir" diyor. Yani var
olan bir claim dosyasinin icerigi lenient'te denetlenmiyor; beyan kodun yaptigindan daha dar.
GHA'da dizin bos oldugu icin pratik etki ~0. **Duzeltme:** dongu korunup yalniz `FileNotFoundError` muaf
tutulmali; ya da brief metni kodun gercek davranisina gore duzeltilmeli.

### D-3 — DUSUK — `_LENIENT_CLOSE` process-global, geri alma yok; "imkansiz" iddiasi fazla guclu
`office_pilot.py:113-118`: bayrak modul seviyesinde ve `allow_lenient_close()` sonrasi **kapatilamiyor**.
Kilit yalniz `os.environ.get("GITHUB_ACTIONS") == "true"` — GHA'da her adimda otomatik "true" oldugu icin
gelecekte repoda kosan herhangi bir GHA kodu tek satirla lenient modu acabilir. Brief'in "yanlislikla/devrederek
aktivasyon imkansiz" ifadesi bu nedenle fazla iddiali. **Duzeltme:** `disable_lenient_close()` ekle veya
bayragi `scan()`/`validate_close()` parametresine cevir (global durum yerine acik gecis).

### D-4 — DUSUK — Brief kapsam ongorusu bayat: workflow degisikligi diff'te yok
`D-229_BRIEF.md` "Kapsam (ongoru)" bolumu `.github/workflows/pilot_collect.yml: env AGENT_OS_PILOT_CLOUD=1
(+1 satir)` diyor; diff'te bu dosya **yok** (workflow zaten `AGENT_OS_PILOT_SYNC=1` kullaniyor,
`pilot_collect.yml:28`). "Ongoru" olarak etiketlendigi icin sahtecilik degil, ama kapsam raporu gercekle
uyusmuyor. **Duzeltme:** brief'te kapsam maddesini "degismedi" olarak isaretle.

### D-5 — DUSUK — Cloud roundtrip testi artik lenient modda kosuyor, strict kapsam kaybi
`test_office_pilot.py:230`: `patch.dict(os.environ, {"GITHUB_ACTIONS": "true"})` eklendi. Zorunlu (cloud artik
`allow_lenient_close()` cagiriyor), ancak bu test artik bulut yolunda **strict** closure dogrulamasini
kapsamiyor. `test_lenient_close_scan` strict dali yerel `lookup` uzerinden test ediyor, cloud yolu uzerinden
degil. **Duzeltme:** cloud yolunda receipt'li senaryoyu (strict) kosan ayri bir test ekle.

### D-6 — DUSUK — Beyan edilmemis DoS yolu: sahte closure buluta kabul, Windows'ta kilit
Zincir: repo-write yetkisi olan biri `pilot-state` dalina yapisal gecerli ama receipt'siz/yanlis `journal_id`'li
closure satiri koyar → bulut lenient scan'de kabul eder (`:213-215`) → `record()` ile VERIFIER satiri ekleyip
`sync.push` yapar (`:326-345`) → Windows `sync.pull` sonrasi strict scan fail-closed → **ofis kullanilamaz**
(manuel mudahale gerekir). Bu, Y3 provenance gap'inin bir sonucu ve yetki yukseltme degil, ama brief'te
"telafi: Windows strict re-scan" olarak sunulan sey aslinda bir DoS yuzeyi. **Duzeltme:** gap metnine
"strict re-scan reddi ofisi kilitler (DoS)" notu eklenmeli.

### UNVERIFIED (kosulmadi)
- "30/30 unittest yesil (exit=0)" — testler salt-okunur kisit nedeniyle kosulamadi.
- "Gercek pilot journal kopyasi (13 satir, 3 closure) lenient scan PASS" — kosulamadi.
- `test_lenient_guard`'in `GITHUB_ACTIONS=""` ile ValueError verdigi — kod okumasiyla tutarli
  (`:115-118`), ancak kosulmadi.

## C) Sonuc

`YUKSEK: 0 ORTA: 3 DUSUK: 6`

Incelenen tam SHA: `88e121ccf828166c43152370f6165f6eff7afae2`

**Merge tavsiyesi: HAYIR (bu SHA icin).** YUKSEK bulgu yok ve tasarim savunma derinligi (bulut closure
yazamaz + Windows strict re-scan + iki modda da zincir dogrulamasi) gercek; ancak iki mekanik blokaj var:
(1) `scripts/office_verifier_d229.ps1` yok → `gate` job'u fail-closed kirmizi; (2) `qa_reports/D-229-review.json`
yok → korunan yol PR'i review kaydi olmadan yesil olamaz. Ayrica O-3 kayit butunlugu ihlali duzeltilmeli.
Sira: verifier kopyasi + review kaydi + QA `dogruluk=3` → CI uc job yesil → kullanici merge eder.
D-1/D-2/D-3/D-6 icin brief metninin kodun gercek davranisiyla hizalanmasi onerilir (blokaj degil).

## D) KANIT

komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_pilot.py | grep -n "lenient\|proofs\|def \|require(not\|claim" | exit: 0
komut: git show origin/master:scripts/ci_protected_paths.txt | grep -n "pilot\|tools" | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_pilot.py | sed -n '160,220p' | exit: 0
komut: git show origin/master:superagent/00_charter/DECISION_LOG.md | grep -n "D-229\|D-228\|D-227" | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_pilot_cloud.py | cat -n | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_pilot.py | sed -n '236,290p' | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_pilot.py | grep -n "matches(\|_LENIENT_CLOSE\|allow_lenient" | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_pilot_sync.py | grep -n "def \|scan\|pull\|push\|journal" | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_pilot.py | grep -n "ERRORS\|^import\|^from" | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:.github/workflows/pilot_collect.yml | cat -n | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_pilot.py | sed -n '315,400p' | exit: 0
komut: git grep -n "sync.pull\|pilot.lookup\|office_pilot.lookup\|allow_lenient" 88e121ccf828166c43152370f6165f6eff7afae2 -- tools scripts .github | exit: 0
komut: git show origin/master:scripts/ci_gate.py | grep -n "review\|unfrozen\|allowlist\|qa_reports\|protected\|limits" | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/test_office_pilot.py | wc -l | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/test_office_pilot.py | grep -n "def test_\|def tearDown\|def setUp\|_LENIENT_CLOSE" | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_pilot.py | wc -l | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_pilot.py | sha256sum | exit: 0
komut: git show origin/master:scripts/ci_gate.py | grep -n "verifier\|unfrozen\|allowlist\|review.json\|_review" | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_pilot.py | grep -n "CLOSE_FIELDS\|token_dir\|^DECISION\|^TASK\|^SESSION" | exit: 0
komut: git ls-tree 88e121ccf828166c43152370f6165f6eff7afae2 scripts/ | grep -n "verifier_d229\|verifier_d227\|verifier_d139" | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/test_office_pilot.py | sed -n '96,120p' | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_control.py | grep -n "def token_dir" -A 10 | exit: 0
komut: git show origin/master:scripts/ci_gate.py | sed -n '240,262p' | exit: 0
komut: git show origin/master:superagent/03_briefs/D-227_allowlist.json | head -12 | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_pilot.py | sed -n '219,236p' | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/office_pilot.py | sed -n '96,120p' | exit: 0
komut: git show 88e121ccf828166c43152370f6165f6eff7afae2:tools/test_office_pilot.py | sha256sum | exit: 0
komut: python3 tools/test_office_pilot.py 2>&1 | tail -4 | exit: REDDEDILDI (salt-okunur kisit; test kosulmadi)

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu, tam+delta zinciri)
builder_model: devin/swe-2.1
