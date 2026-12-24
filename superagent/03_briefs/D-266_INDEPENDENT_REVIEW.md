# D-266 BAGIMSIZ GUVENLIK INCELEMESI

## Gercek Durum (kanita bagli)
Incelenen commit: e2fc6be95062bc09c59d8ee5951f64e27b046210 (base 4312786d9c439fac37210d1b7b7e802d5bc0c97c). Degisen 7 dosya `git diff --name-status --no-renames` ile olculdu: 2 M (scripts/ci_regression.txt, tools/agent_loop.py), 5 A (verifier, brief, report, allowlist, qa json). Rename/silme/harf varyanti YOK.

Olculen ana sonuclar:
- Iz maskelemesi TEK huniden gecer: `tools/agent_loop.py:143` `MaskeliTracer` kurar; `MaskeliTracer.log` (`tools/agent_loop.py:22-26`) `mask_value(data, keep=IZ_KIMLIK)` cagirip `Tracer.log`'a verir. `Tracer.log` (`tools/tracing.py:60-70`) tum olay yaziminin tek kapisi; `start/model/tool/end/compaction` hepsi `self.log`'a delege eder (`tools/tracing.py:72-86`). `compaction.py:117` `log = tracer.log`, `approvals.py:260` `tracer.tool(...)` — yani compaction ve politika engeli olaylari da ayni maskeden gecer. Urun kodunda `Tracer(` kuran baska satir YOK (yalniz `tools/tracing.py:107` kendi testi).
- Kimlik/sayi/SHA korunuyor: `mask_value` sayi/bool/None'u aynen dondurur (`tools/redaction.py:76`), `keep` yalniz EN DIS sozlukte devre disi birakir (`tools/redaction.py:77`). `run_id`, `timestamp`, `event_type` `data` disinda uretilir (`tools/tracing.py:63`), dolayisiyla maske onlara dokunmaz.
- `_duraklat` (`tools/agent_loop.py:28-35`) yazim basarisizsa `clear_checkpoint()` cagirip eski kaydi siler ve hata metni dondurur; `run_once` bu metni `err`'e atar (`tools/agent_loop.py:186`).
- Verifier `scripts/office_verifier_d266.ps1` D-265 sablonunun bayt kopyasi: `diff` yalniz 2 satir fark verdi (baslik + `$did`). Limitler ve test listesi PR'in KENDI allowlist'inden okunur (`$al.limits`, `$al.tests`).
- Rapor SHA tablosu `tools/agent_loop.py` icin `906354c0...` yaziyor; olculen `b6c2fe2e...`. Satir sayisi da 390 degil 396 (limit 400, asim yok). Talimat geregi kapanis kaydi sayildi, bulgu sayilmadi.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Iz dosyasina gizli deger/e-posta sizmasi | tools/agent_loop.py:22-26, 143 | `MaskeliTracer.log` -> `mask_value`; `Tracer.log` icinde `scrub` ikinci kat | Kimlik alanlari (`skill`,`arm`,`name`,`hook_type`) `keep` ile maskeden muaf; yalniz `scrub` deseni |
| Yeni kodun maskeyi atlamasi | tools/agent_loop.py:143 | Tek kurulum noktasi | Gelecekte dogrudan `Tracer` kuran kod maskeyi atlar (beyanli gap) |
| Yazilamayan checkpoint -> yanlis devam | tools/agent_loop.py:28-35, 186 | Basarisiz yazimda eski kayit silinir + hata doner | Baska kosuya/plana ait gecerli devam noktasi sessizce yok edilir |
| Kapi girdilerini PR'in yazmasi | superagent/03_briefs/D-266_allowlist.json:1-47; scripts/office_verifier_d266.ps1:20-24 | `ci_gate.py --frozen-only` degisen yollari `unfrozen` ile karsilastirir | `unfrozen`/`limits`/`tests` listesini PR kendisi yazar (onceden var olan mimari sinir) |
| Verifier'in olcmeden yesil vermesi | scripts/office_verifier_d266.ps1:44-52, 78-96 | `MISSING` -> FAIL, bos cikti -> FAIL, journal sentinel -> FAIL, `ci_gate` exit!=0 -> FAIL | Self-test `[OK]` SAYISI verifier'da olculmuyor; sayim kapisi PR'in yazdigi `ci_verify.sh`'te |
| Donmus dosyanin gorunmeden degismesi | git diff --name-status | `--no-renames`, harf duyarli frozen olcumu | Yok (olculdu: rename/silme yok) |
| Kullanici makinesinde istenmeyen kod | tools/agent_loop.py (tam dosya) | stdlib-only, ag/LLM cagrisi yok, subprocess yok | Yok (olculdu) |
| Kayit butunlugu (verify/review/DECISION_LOG) | bu commit'te yok | — | Review kaydi, DECISION_LOG satiri ve verify kaydi kapanista gelir; talimat geregi bulgu sayilmadi |

## B) Bulgular

**O-1 · ORTA · tools/agent_loop.py:28-35 (cagri: :186)**
Senaryo: A kosusu onay bekleyip `checkpoint.json`'a gecerli bir devam noktasi yazar. Ayni `rep`/`arm` ile B kosusu onay noktasina gelir, yazim basarisiz olur (`save_checkpoint` -> False, orn. dizin salt-okunur). `_duraklat` kosulsuz `clear_checkpoint()` cagirir ve A'nin kaydini siler. Brief'teki gerekce ("silinen kayit, yazim basarili olsaydi zaten uzerine yazilacak olandir") bu durumda GECERSIZ: yazim basarisiz oldugu icin A'nin kaydi uzerine yazilmayacakti, silindi. Sonuc: A'nin devam noktasi kaybolur, silinen icerigin hicbir kaydi tutulmaz (yalniz hata adi doner). Bu bir yetki yukseltmesi/kapi atlatma degil; devam-kaybi ve denetlenebilirlik kaybi. Onlem: silmeden once kaydin `rep`/`arm`/`step` kimligini oku ve yalniz ayni kosuya aitse sil; farkli kosuya aitse silme, hata adini `checkpoint_yazilamadi_yabanci_kayit` yap ve kaydin ozetini (SHA256) raporla. (Kosulmadi — UNVERIFIED: davranis kod okumasindan cikarildi, D266-3 testi yalniz ayni kosu senaryosunu olcuyor.)

**O-2 · ORTA · tools/agent_loop.py:186-190, 239-240 · tools/eval_runner.py:41,68**
Senaryo: `_duraklat` hata dondurunce `err` dolu kalir ama `paused` sozlugu yine de kurulur ve `row["paused"]=True` ile birlikte `row["ok"]=False` disari cikar. `eval_runner` basariyi `r["ok"]` uzerinden sayar (`tools/eval_runner.py:41`) ve `measurement_status`'u `all(r["ok"])` ile belirler (`:68`). Yani checkpoint yazilamayan bir DURAKLAMA kosusu artik "basarisiz olcum" olarak sayilir; onceki davranista `ok=True` idi. Rapor bunu "davranis degisikligi" olarak beyan ediyor, ancak brief'in CAPABILITY_GAP listesinde olcum semantigi degisikligi yok ve `paused=True` + `ok=False` kombinasyonunu tuketen bir kural yok. Risk: olcum tablolarinda duraklama ile gercek hata ayirt edilemez; "paused" goren bir cagiran kosuyu yeniden baslatilabilir sanabilir. Onlem: `row["paused"]` varken `ok`'u ayri bir alanla (`checkpoint_error`) tasi ve `eval_runner`'da paused kosulari basari/hata disinda ucuncu kategori olarak say; gap listesine ekle. (Kosulmadi — UNVERIFIED.)

**D-1 · DUSUK · tools/agent_loop.py:20, 22-26, 257-262**
`IZ_KIMLIK = ("skill","arm","name","hook_type")` ve `mask_value`'nin `keep` semantigi (`tools/redaction.py:77`) geregi bu anahtarlarin DEGERLERI `mask_value` tarafindan hic maskelenmez; yalniz `Tracer.log` icindeki `scrub` deseni uygulanir. Test bunu kanitliyor: `skill_id="5320001122"` (telefon benzeri) izde AYNEN kaliyor (`tools/agent_loop.py:257-262`). Sizinti yuzeyi dar (kimlik alanlari spec'ten gelir) ve `[CAPABILITY_GAP: iz_kimlik_alani]` ile beyan edilmis; ancak gap metni "yalniz scrub'in bildigi dort bicim kapanir" diyerek dogru siniri cizse de, `keep`'in maskeyi TAMAMEN devre disi biraktigi (scrub'in da yalniz `_SENSITIVE` desenini uyguladigi, `tools/tracing.py:17-27`) raporda acik degil. Onlem: gap metnine "keep alanlari mask_value'dan gecmez, yalniz scrub uygulanir" cumlesini ekle; `skill`/`arm` degerlerini yazmadan once `mask_strict` ile tek gecis yap.

**D-2 · DUSUK · tools/agent_loop.py:22-26 · tools/redaction.py:73-87**
`mask_value` derin ic ice yapida `RecursionError`'i yalniz JSON dali icinde yutuyor (`tools/redaction.py:86`); sozluk/liste ozyinelemesinde yakalanmiyor. `MaskeliTracer.log` bu istisnayi yakalamadigi icin cok derin `data` ile iz yazimi kosuyu dusurebilir. Ayni risk `scrub` icin de onceden vardi (`tools/tracing.py:21-24` sinirsiz ozyineleme), yani exposure artmiyor. Onlem: `MaskeliTracer.log` icinde `RecursionError` yakalayip `data`'yi `{"mask_failed": True}` ile degistir ve yaz. (Kosulmadi — UNVERIFIED.)

**D-3 · DUSUK · scripts/office_verifier_d266.ps1:78-96**
Verifier self-test icin yalniz `exit=0` + bos olmayan cikti olcuyor; `[OK]` SAYISINI olcmuyor. Sayim kapisi `scripts/ci_verify.sh:30-35` icinde ve o betik PR'in kendi surumudur. Bu PR regresyon listesine `agent_loop 26` ekliyor (dogru yon, liste kuculmuyor), ancak verifier tek basina "26 test gecti" iddiasini kanitlamaz. Onlem: verifier'da `[OK]` sayisini allowlist'teki asgari ile karsilastir (regresyon dosyasindan oku). (Kosulmadi — UNVERIFIED; `python3 tools/agent_loop.py --self-test` calistirma izni verilmedi.)

## Kapsam-disi mimari gozlemler (D-24x karar adayi)
1. **Allowlist'i PR kendisi yaziyor** (D-24x aday): `unfrozen`, `limits`, `tests` alanlari `superagent/03_briefs/D-266_allowlist.json` icinde PR tarafindan belirleniyor; `ci_gate.py --frozen-only` yalniz "degisen yol bu listede mi" olcuyor. Master'da zaten mevcut (AGENTS.md `[CAPABILITY_GAP: ci_tanimi_pr_icinden]`), bu PR exposure'i artirmiyor. ORTA.
2. **Verifier sablonu bayt kopya** (D-24x aday): `diff scripts/office_verifier_d265.ps1 scripts/office_verifier_d266.ps1` yalniz 2 satir fark verdi; AGENTS.md geregi bu "korunan yol sayilmaz" kuralina uygun, ancak sablonun kendisi `ci_gate.py`'ye delege ettigi icin verifier'in bagimsiz olcum degeri sinirli. DUSUK.
3. **Rapor SHA tablosu bayat**: `tools/agent_loop.py` icin yazilan `906354c0...` ile olculen `b6c2fe2e...` uyusmuyor; satir sayisi 390 yerine 396. Talimat geregi kapanis kaydi sayildi, bulgu sayilmadi; kapanista duzeltilmeli. DUSUK.
4. **Squash-merge yapisal notu**: bu commit'in `reviewed_sha`'si master tarihinde bulunmayacaktir; zincir isleyisinin olcumu, bulgu degil.

## C) Sonuc
YUKSEK: 0 ORTA: 2 DUSUK: 3
Incelenen tam SHA: e2fc6be95062bc09c59d8ee5951f64e27b046210
Merge tavsiyesi: YUKSEK bulgu yok; kapi atlatma, yetki yukseltme, gizli deger sizmasi veya kullanici makinesinde istenmeyen kod tespit edilmedi. O-1 ve O-2 kapanis oncesi duzeltilmeli ya da DECISION_LOG'da acikca kabul edilmeli (O-1 icin "yabanci kayit silinmez" kurali onerilir). D-1/D-2/D-3 gap metnine eklenmeli. Review kaydi, DECISION_LOG satiri ve SHA tablosu duzeltmesi kapanista geldiginde merge edilebilir; kosul: `gate` job'u ve `ubuntu`/`windows` yesil.

## D) KANIT
komut: git diff --name-status --no-renames 4312786d9c439fac37210d1b7b7e802d5bc0c97c...e2fc6be95062bc09c59d8ee5951f64e27b046210 | exit: 0
komut: grep -n "def mask_value" -A 45 tools/redaction.py | exit: 0
komut: grep -n "def pause_checkpoint" -A 25 tools/approvals.py; grep -n "def clear_checkpoint" -A 12 tools/approvals.py; grep -n "def checkpoint_path_default" -A 8 tools/approvals.py | exit: 0
komut: grep -n "class Tracer" -A 40 tools/tracing.py | exit: 0
komut: sed -n 175,235p tools/agent_loop.py | exit: 0
komut: grep -n "def save_checkpoint" -A 30 tools/approvals.py | exit: 0
komut: grep -n "add_argument\|frozen-only\|frozen_only" scripts/ci_gate.py | head -40 | exit: 0
komut: grep -n "agent_loop" scripts/ci_protected_paths.txt scripts/ci_regression.txt; grep -n "regression" -A 14 scripts/ci_verify.sh | head -45 | exit: 0
komut: ls scripts/office_verifier_d*.ps1 | tail -4; diff scripts/office_verifier_d265.ps1 scripts/office_verifier_d266.ps1 | head -40 | exit: 0
komut: grep -rn "Tracer(" tools/ scripts/ | grep -v "NullTracer\|MaskeliTracer\|class Tracer"; grep -n "tr\.log\|tr\.compaction" tools/compaction.py | head -20 | exit: 0
komut: grep -rn "paused" tools/agent_loop.py tools/eval_runner.py scripts/*.py | head -30 | exit: 0
komut: grep -n "def scrub" -A 18 tools/tracing.py; grep -n "agent_loop" .github/CODEOWNERS tools/independent_audit.py scripts/ci_protected_paths.txt | exit: 0
komut: grep -rn "resume_state" tools/eval_runner.py tools/agent_loop.py scripts/ | head -20 | exit: 0
komut: sed -n 140,175p tools/agent_loop.py | exit: 0
komut: grep -n "tr\.\(log\|tool\|compaction\|start\|end\)" tools/approvals.py tools/compaction.py | head -20 | exit: 0
komut: grep -n "def policy_block" -A 22 tools/approvals.py | exit: 0
komut: grep -n "paused\|\"ok\"\|row\[" tools/eval_runner.py | head -25 | exit: 0
komut: grep -n "tracer" tools/compaction.py | head -20 | exit: 0
komut: wc -l tools/agent_loop.py scripts/ci_regression.txt scripts/office_verifier_d266.ps1 | exit: 0
komut: sha256sum tools/agent_loop.py scripts/ci_regression.txt scripts/office_verifier_d266.ps1 superagent/03_briefs/D-266_BRIEF.md superagent/03_briefs/D-266_allowlist.json superagent/04_docs_memory_context/qa_reports/D-266.json | exit: 0
komut: grep -n "^def R(\|CHECKPOINT_PATH\|ckp = \|ckp=" tools/agent_loop.py | head -20 | exit: 0
komut: python3 tools/agent_loop.py --self-test 2>&1 | tail -6 | exit: REDDEDILDI (salt-okunur kapi; self-test kosulmadi -> UNVERIFIED)

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
