Gercek Durum (kanita bagli)

Incelenen commit: b2c3d471e3644e597f8493c386c35680645e36f3 (base 4976c7efdf8b45bbd1d320776603363196b25ee8). Diff 8 dosya, +956 satir; silme/rename yok. Yeni arac `tools/office_pilot_kilit.py` (315 satir) varsayilan olarak yalniz teshis eder; `--kurtar <ONAY SHA>` ile yazar. Yazi yolu gercek `pilot.append_card`'tir (elle satir uretimi yalniz bellekte dogrulama icin, `ekle`), `append_card` kendi yazimini `scan` ile yeniden dogrular ve `sync.push` basarisizsa geri alir (tools/office_pilot.py:410-431). Onay SHA duruma baglidir ve `--kurtar` kilidi aldiktan sonra yeniden hesaplanir (tools/office_pilot_kilit.py:236-243). Kilit `pilot.LOCK` + `pilot.lock_file` + samestat ile ayni sirada alinir (tools/office_pilot_kilit.py:66-84). Esitleme acikken yazma reddedilir (tools/office_pilot_kilit.py:161). Dosya silme/tasima/ag yok; tek `subprocess` cagrisi `git config --local --get agentos.pilot` (tools/office_pilot_kilit.py:57-63). Kapi tarafi: `scripts/ci_gate.py --frozen-only` gercekten var (scripts/ci_gate.py:558,589,594), CI verifier'i `-DryRun -BaseRef origin/<base>` ile kosuyor (scripts/ci_verify.ps1:74), yeni test `ci_regression.txt` uzerinden CI'da kosuyor (scripts/ci_regression.txt:30, scripts/ci_verify.ps1:35). Allowlist limitlerinin hepsi sinir altinda olculdu (asagida D bolumu). Kapi atlatma, yetki yukseltme, gizli deger sizmasi, kullanici makinesinde istenmeyen kod, kayit sahteciligi bulunmadi.

A) Tehdit listesi tablosu

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Onaysiz/bayat onayla yazma | tools/office_pilot_kilit.py:236-243 | ONAY SHA durumun tamamina bagli; kilit altinda yeniden hesaplanir; farkliysa `onay_eski` | DUSUK: onay sureye bagli degil, duruma bagli (beyan edildi) |
| Canli POST'un belirsiz isaretlenmesi | tools/office_pilot_kilit.py:181-201; tools/office_pilot.py:771-805 | `_gonder` claim+append_card'i kilit altinda yapar; arac kilidi bekler | ORTA: POST kilit disinda; pencere test edilmedi (O-2) |
| Ikinci ucretli gorev | tools/office_pilot.py:774-776 | Ayni task `cards`'ta varsa yeni POST yok; belirsiz kart pilotu mesgul tutar | DUSUK: operatore "saglayicida ara" uyarisi var |
| Veri silme | tools/office_pilot_kilit.py:246-256 | Yalniz sona ekleme; `unlink`/`rename` yok | YOK |
| Makbuzdaki kararin yanlis goreve yazilmasi | tools/office_pilot_kilit.py:139-152 | `task in cards` + `scan` hedef dogrulamasi | YOK |
| Uydurma kaynak SHA (0 doldurma) | tools/office_pilot_kilit.py:120,131,135-136 | Teshis notu + iz kaydi; kart `submission_uncertain` | ORTA: journal satirinda kalici isaret yok (O-1) |
| Esitleme acikken yazma | tools/office_pilot_kilit.py:161; tools/office_pilot_sync.py:18-19 | `sync.enabled()` reddi | ORTA: yalniz env degiskeni (O-3, beyanli) |
| D-252 bekcisi/servisle yaris | tools/office_pilot_kilit.py:66-84 | Ayni journal kilidi | DUSUK: K12 kilitli pencereyi olcuyor, POST penceresini degil |
| pilot.jsonl kilidi | tools/office_pilot_kilit.py:66-84 | `pilot.LOCK` + `lock_file` + samestat | YOK |
| Windows ACL/dosya kilidi | tools/office_pilot_kilit.py:210-233 | `private_path` + `_win_acl_write`; K14 gercek surec | DUSUK: Windows olcumu CI'ya bagli (beyanli) |
| Hata yolunda sir/yol sizintisi | tools/office_pilot_kilit.py:26-45,210-233 | `RET` sabit kodlar; izde gorev metni/anahtar/yol yok; K11 | YOK |
| Yarim satirda fail-closed | tools/office_pilot_kilit.py:163 | `raw.endswith(b"\n")` sarti | YOK |
| Operator adimlarinin yanlis anlasilmasi | superagent/10_operations_runbooks/D-210_PILOT.md:76-89 | Uc adim + "oturum acilmis olabilir" uyarisi | DUSUK: kismi yazim sonrasi "KILIT YOK" (D-1) |
| Test gucu | tools/test_pilot_kilit.py:1-341 | K1-K15; K10 hata enjeksiyonu; K14 gercek ACL | DUSUK: POST penceresi test edilmiyor (D-3) |
| Limit/allowlist | superagent/03_briefs/D-258_allowlist.json:1-56 | Tum limitler sinir altinda; yeni dosyalar korunan listede | YOK |

B) Bulgular

O-1 · ORTA · tools/office_pilot_kilit.py:120,131,135-136
Senaryo: Yarim/eksik claim'de kaynak SHA eksik haneleri `0` ile doldurulur (`sha = bilinen + "0" * (40 - len(bilinen))`); GEN soru metni diskte yoksa `report` sabit `SORU_YOK` olur. `scan` yalniz `[0-9a-f]{40}` ve `[0-9a-f]{64}` desenini olcer (tools/office_pilot.py:325,331), dolayisiyla uydurma deger journal'a gercek degerden ayirt edilemez bicimde yazilir. Kart `submission_uncertain` oldugu ve teshis notu basiligi icin sessiz sahtecilik degil; ancak journal satirinda kalici isaret yok, sonraki denetim uydurma SHA'yi ayirt edemez. Brief bunu beyan ediyor (D-258_BRIEF.md "Yarim rezervasyonda alanlar"), iz kaydi (`eski_claim`, `claim_eki`) orijinal baytlari koruyor.
Onerilen duzeltme: Kart semasina `source_sha_padded: true` benzeri bir alan eklemek `scan`'in `temel` kumesini degistirmeyi gerektirir (frozen); bu yuzden en azindan iz kaydina `padded: true` alanini ekleyip runbook'ta "journal'daki SHA 0 ile doldurulmus olabilir, iz kaydina bak" adimini belirtmek. (Kod degisikligi onerisi, bu PR'da uygulanmadi.)

O-2 · ORTA · tools/office_pilot_kilit.py:181-201; tools/office_pilot.py:771-805
Senaryo: `_gonder` claim'i ve `append_card`'i kilit altinda yazar, ancak POST'u kilit DISINDA yapar (tools/office_pilot.py:789-790). POST surerken operator `--kurtar` calistirirsa arac kilidi alir, claim'i sahipsiz gorur ve `SCHEDULED/pending` + `ON_HOLD/submission_uncertain` yazar. POST donunce canli surec `record(card, "IN_PROGRESS", ...)` cagirir; `record` onceki durumun `SCHEDULED` olmasini ister (tools/office_pilot.py:415-417), artik `ON_HOLD` oldugu icin `ValueError` alir; `_gonder`'in `except` blogu `record(card, "ON_HOLD", "submission_uncertain")` cagirir, o da ayni sarttan duser ve `ValueError` `_gonder` disina cikar. Sonuc: canli gonderimin sonucu kaybolur, kart belirsiz kalir. Brief bunu K-5 olarak beyan ediyor ve arac "Saglayicida oturum acilmis OLABILIR" uyarisi basiyor; ancak canli surecin `ValueError` ile dusmesi ve bu pencerenin test edilmemesi (K12 yalniz kilitli pencereyi olcuyor) UNVERIFIED (kosulmadi).
Onerilen duzeltme: `_gonder`'in `except` blogundaki ikinci `record` cagrisini `contextlib.suppress` ile sarmak ya da `record`'un onceki durumu `ON_HOLD/submission_uncertain` ise sessizce donmesini saglamak (frozen dosya; D-259 adayi). En azindan K12'ye POST penceresini kaplayan bir test eklemek.

O-3 · ORTA · tools/office_pilot_kilit.py:161; tools/office_pilot_sync.py:18-19
Senaryo: Esitleme tespiti yalniz `AGENT_OS_PILOT_SYNC == "1"` ortam degiskenine bakar. Servis esitleme acik calisirken aracin kendi penceresinde degisken yoksa arac yerel (bayat olabilecek) journal'a yazar. Brief bunu `[CAPABILITY_GAP: esitleme_tespiti]` olarak beyan ediyor ve runbook "araci esitleme ayari olmayan pencerede calistirma" diyor; telafi operator disiplini, mekanik degil.
Onerilen duzeltme: Esitleme durumunu servisin yazdigi bir isaret dosyasindan (or. `token_dir()/pilot-sync.state`) okumak; bu D-253 kapsaminda ayri karar.

D-1 · DUSUK · tools/office_pilot_kilit.py:186-191,300-310
Senaryo: `kurtar` iki kayittan yalniz birincisini yazip olurse (SCHEDULED yazildi, ON_HOLD yazilmadi), journal'da `pending` kart kalir; `teshis` `scan`'i basarili bulur ve "KILIT YOK" basar. Pilot aslinda `busy` (tools/office_pilot.py:369-371) oldugu icin yeni gonderim engellenir. D-252 bekcisi bu durumu devralir (K10 bunu olcuyor), ancak runbook bu ara durumu ve "KILIT YOK" ciktisinin bu durumda yaniltici olabilecegini yazmiyor.
Onerilen duzeltme: `teshis` `scan` basarili oldugunda `window[2]` (busy) ise "KILIT YOK · bekleyen kart var, D-252 bekcisini calistir" gibi ayri bir cikis kodu/mesaji basmak; runbook'a tek cumle eklemek.

D-2 · DUSUK · tools/office_pilot_kilit.py:118
Senaryo: `claim_eski` denetimi claim mtime'i ile son journal satirinin `ts` degerini karsilastirir (`>= son - 2`). Journal kopyalanir/geri yuklenirse mtime degisir; brief bunu "kesin kanit degildir" diye beyan ediyor. Fail-closed yonde (supheli claim reddedilir), veri kaybi yok.
Onerilen duzeltme: Ek bir sinyal (claim iceriginin journal'daki son `source_sha` ile iliskisi) eklemek; zorunlu degil.

D-3 · DUSUK · tools/test_pilot_kilit.py:test_k12
Senaryo: K12 canli gonderimi `pilot.append_card` icinde (kilit altinda) bloklayarak aracin kilidi bekledigini olcuyor; POST'un kilit disinda surdugu pencereyi kaplamiyor. O-2'nin gerceklesme kosulu bu penceredir. Test gucu bu tek noktada eksik.
Onerilen duzeltme: `fetch`'i bloklayan bir test eklemek (POST penceresi) ve aracin bu durumda ne yaptigini belgelemek.

D-4 · DUSUK · scripts/office_verifier_d258.ps1:38-44
Senaryo: Verifier allowlist'teki her dosyanin var olmasini ister; `D-258_REPORT.md`, `D-258_INDEPENDENT_REVIEW.md`, `D-258.json`, `D-258-review.json` kapanista eklenecegi icin bu dosyalar yokken verifier FAIL verir. Bu tasarim geregi fail-closed; hata degil, ancak PR kapanis dosyalari eklenmeden CI'dan gecemez.
Onerilen duzeltme: Yok (beklenen akis).

Kapsam-disi mimari gozlemler (D-24x karar adaylari, bu PR'in exposure'ini artirmiyor)

A-1 · ORTA · scripts/ci_gate.py:233-237
`--decision` modu allowlist'i `head`'den okur; korunan liste, regresyon tabani ve verifier sablonu `origin/master`'dan okunur (scripts/ci_gate.py:35). Bir PR kendi `unfrozen` listesine donmus bir dosyayi ekleyerek kapsamini genisletebilir; korunan yollarda review kaydi sarti bunu kismen dengeler. Master'da zaten mevcut (D-139), bu PR artirmiyor. D-24x adayi.

A-2 · ORTA · scripts/ci_verify.ps1:33-35
Windows job'u regresyon sayisini yalniz log'a yazar; asgari OK tabani ubuntu job'unda zorlanir. Master'da mevcut, bu PR artirmiyor. D-24x adayi.

A-3 · ORTA · zincir kayitlari
Squash-merge edilmis kararlarin `reviewed_sha`'si master tarihinde bulunmaz; yapisal sonuc, PR bulgusu degil. D-24x adayi.

C) Sonuc

YUKSEK: 0 ORTA: 3 DUSUK: 4

Incelenen tam SHA: b2c3d471e3644e597f8493c386c35680645e36f3
Merge tavsiyesi: Kapi atlatma, yetki yukseltme, gizli deger sizmasi, kullanici makinesinde istenmeyen kod ve kayit sahteciligi bulunmadi; arac fail-closed ve yalniz operator onayiyla yaziyor. O-1/O-2/O-3 beyan edilmis sinirlar ve telafileri (teshis notu, iz kaydi, runbook uyarisi, D-252 bekcisi) gercek. Kapanis dosyalari (rapor, bagimsiz inceleme, QA, review kaydi, DECISION_LOG satiri) eklendikten ve CI uc job yesil olduktan sonra merge edilebilir; O-2 icin D-259 adayi acilmasi onerilir.

D) KANIT

komut: grep -n "def \(scan\|locked\|append_card\|receipts\|journal_id\|metin_yolu\|card_for\|lookup\|close_task\|close_task_review\|issue_nonce\|journal\|regular\|lock_file\|require\)" tools/office_pilot.py | exit: 0
komut: grep -n "ENV\|ROOT\|def _now\|TRANS\|def sha16\|def bag" tools/office_stream.py tools/office_pilot_review.py | exit: 0
komut: sed -n 380,470p tools/office_pilot.py | exit: 0
komut: sed -n 180,240p tools/office_pilot.py | exit: 0
komut: grep -n "^ERRORS\|ERRORS =\|def _gonder\|def submit" -A 6 tools/office_pilot.py | exit: 0
komut: grep -n "def emit" -A 22 tools/office_stream.py | exit: 0
komut: sed -n 771,806p tools/office_pilot.py | exit: 0
komut: grep -n "def push\|def enabled\|def pull" -A 12 tools/office_pilot_sync.py | exit: 0
komut: sed -n 302,375p tools/office_pilot.py | exit: 0
komut: grep -n "def append" -A 30 tools/office_stream.py | exit: 0
komut: grep -n "def validate_close\|def validate_review_close\|def matches" -A 16 tools/office_pilot.py | exit: 0
komut: wc -l scripts/ci_regression.txt scripts/ci_protected_paths.txt superagent/10_operations_runbooks/D-210_PILOT.md tools/office_pilot_kilit.py tools/test_pilot_kilit.py scripts/office_verifier_d258.ps1 superagent/03_briefs/D-258_BRIEF.md superagent/03_briefs/D-258_allowlist.json | exit: 0
komut: grep -n "frozen.only\|frozen_only\|add_argument" scripts/ci_gate.py | exit: 0
komut: grep -n "office_verifier\|DryRun\|BaseRef" scripts/ci_verify.ps1 scripts/ci_verify.sh | exit: 0
komut: grep -n "_LENIENT_CLOSE\|^def transition" -A 14 tools/office_pilot.py | head -60 | exit: 0
komut: sed -n 30,45p tools/office_pilot.py; sed -n 685,700p tools/office_pilot.py | exit: 0
komut: grep -n "ci_regression" scripts/ci_verify.ps1 scripts/ci_verify.sh | exit: 0
komut: grep -n "verifier\|DryRun\|BaseRef\|sablon\|template" scripts/ci_gate.py | head -40 | exit: 0
komut: grep -n "^UNCERTAIN\|UNCERTAIN =\|^CLOSE_FIELDS\|^REVIEW_CLOSE_FIELDS" -A 3 tools/office_pilot.py | exit: 0
komut: grep -n "class Event" -A 12 tools/office_stream.py | exit: 0
komut: grep -n "kalan\|bagli\|sahipsiz\|gunluk_bozuk" tools/office_pilot_kilit.py | exit: 0
komut: grep -n "0\" \* (40\|bilinen\|SORU_YOK\|claim_eski" tools/office_pilot_kilit.py | exit: 0
komut: sed -n 277,302p tools/office_pilot.py | exit: 0
komut: grep -n "def token_dir" -A 12 tools/office_control.py | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
