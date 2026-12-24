# D-265 BAGIMSIZ GUVENLIK INCELEMESI (delta turu)

## Gercek Durum (kanita bagli)
Incelenen commit: 4312786d9c439fac37210d1b7b7e802d5bc0c97c (HEAD, `git rev-parse HEAD` ile dogrulandi). Base: bce3ae8b0e3fe2e213d4c4bdb037957bd0498fd8.
`git diff --name-only base...HEAD` tam 10 dosya dondurdu; hepsi `D-265_allowlist.json` `unfrozen` listesinde. Dondurulmus yol, `office_events.jsonl`, `DECISION_LOG.md`, workflow ve `scripts/ci_protected_paths.txt` degismemis.
Satir limitleri olculdu: redaction 215/225, incident_log 168/170, approvals 320/330, test_approvals 189/200, ci_regression 34/38, verifier 121/135 — hepsi sinir altinda.
Regresyon tabani olculen self-test sayilariyla birebir: incident_log 17, approvals 36, redaction 40 (ucu de artti, azalma yok).
Delta iddiasi DOGRULANDI: `save_checkpoint` yalniz `OSError` yakaliyor (tools/approvals.py:121); `_maskeli` cagrisi try blogunun ilk satiri (tools/approvals.py:114) oldugu icin maskeleme hatasi (TypeError/ValueError/RecursionError) cagirana cikiyor, `.tmp` dosyasi ve hedef dosya yazilmadan once akis duruyor. Onceki tur O-1/O-2 kapandi; D265-5 testi bu davranisi olcuyor ve geciyor.
Kabul edilen, yeniden bulgu sayilmayanlar: D-1 sys.path, D-2 ic ice touched_files, D-3 record() maskeli kayit dondurur, D-4 anahtar maskeleme, D-5 verifier tests. `OSError` -> `False` donusunun okunmamasi D-265 oncesinden vardir (D-266'da duzeltiliyor), sayilmadi.
Eksik review kaydi, DECISION_LOG satiri ve rapordaki eski SHA tablosu kapanista gelecek; bulgu sayilmadi.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Gizli degerin olay/devam kaydina duz yazilmasi | tools/incident_log.py:34-36, tools/approvals.py:97-106 | `mask_value` dort serbest metin alani + `messages` icerigi | Anahtar-adli kural container degerde ve 4 karakterden kisa degerde devreye girmiyor (O-1) |
| Maskeleme hatasinin sessizce yutulup maskesiz yazmasi | tools/approvals.py:107-121 | Yalniz `OSError` yakalaniyor; digerleri cagirana cikiyor | Yok (fail-closed); ancak cagiran tarafta yakalayici yok (D-1) |
| Karar kapisinin olcmeden yesil vermesi | scripts/office_verifier_d265.ps1:1-121 | Limit/frozen/journal/self-test dort olcum; bos cikti + exit 0 artik FAIL; `FROZEN_VIOLATIONS` satiri yoksa FAIL | Karar-kapsamli `tests` listesi tek modul (D-2) |
| Kapinin girdilerini PR'in yazmasi | D-265_allowlist.json:52-55, scripts/office_verifier_d265.ps1 | Kapi `ci_gate.py --frozen-only` BASE'den; allowlist `tests` regresyon tabaninda olmali (ci_gate.py:493) | Beyanli [CAPABILITY_GAP: ci_tanimi_pr_icinden] — verifier dosyasi PR'in surumu |
| Donmus dosyanin gorunmeden degismesi | tum diff | `--no-renames`, harf duyarli frozen olcumu; 10/10 dosya allowlist icinde | Yok (olculdu) |
| Kayit butunlugu (verify/journal/DECISION_LOG) | diff | Bu PR hicbirini yazmadi/degistirmedi | Yok (olculdu) |
| Kullanici makinesinde istenmeyen kod | tools/redaction.py, tools/approvals.py | stdlib-only, ag/LLM/subprocess yok; yeni import yalniz `redaction` | Yok |

## B) Bulgular

**O-1 · ORTA · tools/redaction.py:73-88 (ve brief gap listesi)**
Senaryo: `mask_value` icinde anahtar-adli kural (`_KEYNAME` + `_REFVAL`) yalnizca *metin* degerlerde ve yalnizca `len(s) >= 4` iken calisiyor; `isinstance(v, dict)` / `isinstance(v, (list, tuple))` dallari anahtar kontrolunden ONCE donuyor. Olculdu: `mask_value({'token':'abc','password':'xy','api_key':'123'})` girdiyi **degistirmeden** dondurdu; `mask_value({'token':'abcd'})` ise `[ENV:REDACTED]` verdi. Yani `{"token": {"v": "..."}}` gibi container degerli ya da 4 karakterden kisa gizli degerler, desen tabanli maskelemeye takilmadiklari surece diske acik yazilir. `D-265_BRIEF.md` gap listesinde `sayisal_deger` ve `ham_kalan_alanlar` var ama "container degerli anahtar" ve "4 karakterden kisa deger" yok — yani gap beyani bu sinif icin eksik. PR exposure'i artirmiyor (once hic maskelenmiyordu), bu yuzden YUKSEK degil; ancak "gizli deger tasimasin" hedefi beyan edilenden dar.
Onerilen duzeltme: anahtar-adli kurali container dallarindan once uygula (container ise ya tumunu `[ENV:REDACTED]` yap ya da alt anahtarlara `key` tasi) ve `len(s) >= 4` esigini kaldir ya da gap listesine `[CAPABILITY_GAP: kisa_ve_container_deger]` olarak ekle.

**D-1 · DUSUK · tools/approvals.py:107-121 + tools/agent_loop.py:169**
Senaryo: Maskeleme hatasi artik cagirana cikiyor (istenen, fail-closed). Ancak tek cagiran `pause_checkpoint` (tools/agent_loop.py:169) try/except'siz; dongulu bir mesaj yapisinda `RecursionError` tum kosuyu duraklatma yerine cokertir. Guvenlik acisindan dogru yon (maskesiz yazim yok), isletim acisindan davranis degisikligi. UNVERIFIED (kosulmadi; koddan okundu).
Onerilen duzeltme: `agent_loop` tarafinda yakalayip `PAUSED` yerine acik `MASK_FAILED` durumu ile DUR; ya da brief'te bu davranis degisikligini beyan et.

**D-2 · DUSUK · D-265_allowlist.json:52-55 + scripts/office_verifier_d265.ps1:88-105**
Senaryo: Karar-kapsamli verifier yalniz `incident_log` modulunu olcuyor; davranisi gercekten degisen `approvals.py` ve `redaction.py` yalniz global `ci_regression.txt` uzerinden (ci_verify.sh) kosuyor. Kapi en az bir modul istedigi icin bu gecerli, ama karar verifier'i tek basina approvals/redaction regresyonunu yakalamaz. Rapor bunu beyan ediyor.
Onerilen duzeltme: `tests` listesine `approvals` ve `redaction` ekle (ikisi de regresyon tabaninda, ci_gate.py:493 engellemez).

**D-3 · DUSUK · tools/redaction.py:80-87**
Senaryo: JSON tasiyan metinde herhangi bir maskeleme oldugunda sonuc `json.dumps(m, ensure_ascii=False)` ile yeniden uretiliyor; orijinal bosluk/girinti kayboluyor. Maskeleme yoksa `s` bayt-ayni donuyor (V2 testi bunu olcuyor, gecti). Bugun `evidence_sha256` karsilastiran pilot yolu bu PR'da degistirilmedigi icin etki yok; ileride ham icerik karsilastiran bir tuketici eklenirse kirilir. UNVERIFIED (pilot akisi kosulmadi).
Onerilen duzeltme: maskeleme yapilan JSON metinlerinde de bicimi korumak (orijinal ayraclarla yeniden serilestirme) ya da bu siniri gap olarak yaz.

**D-4 · DUSUK · tools/approvals.py:97-106**
Senaryo: `_maskeli` yalniz `messages` alanini maskeliyor; `pause_checkpoint` ayni sozlukte `tool` alanini da yaziyor (tools/approvals.py:137-139). Brief'in `ham_kalan_alanlar` gap metni yalniz `rep`/`arm` ve kimlik alanlarini sayiyor, `tool` adini saymiyor. Arac adi bir sir taşırsa maskesiz kalir.
Onerilen duzeltme: gap metnine `tool` alanini ekle ya da `tool` degerini de `mask_value` ile gecir.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)
- [CAPABILITY_GAP: ci_tanimi_pr_icinden] — `scripts/office_verifier_d265.ps1` PR'in kendi surumu; `gate` job'u BASE'deki `ci_gate.py` ile kosuyor ama verifier'i PR'dan okuyor. Bu PR'da verifier gercek olcum yapiyor (sabit PASS yok, `FROZEN_VIOLATIONS` satiri zorunlu, bos cikti FAIL), yani exposure artmiyor. D-24x adayi.
- [CAPABILITY_GAP: review_provenance] — `tools/approvals.py` korunan yolda (scripts/ci_protected_paths.txt:30); review kaydi kapanista gelecek, kapi kaydin kokenini mekanik kanitlayamiyor. D-24x adayi.
- [CAPABILITY_GAP: branch_protection_yok] — merge kosulu 6 mekanik olculmuyor; ajan disiplini. D-24x adayi.
- Squash-merge sonrasi `reviewed_sha`'nin master tarihinde bulunmamasi yapisal sonuctur; PR bulgusu sayilmadi.
- Onceki tur sayimlari: yuksek=0 orta=2 dusuk=5 (50564c1). Bu turda O-1/O-2 kapandi; kalan riskler yukarida.

## C) Sonuc
YUKSEK: 0 ORTA: 1 DUSUK: 4
Incelenen tam SHA: 4312786d9c439fac37210d1b7b7e802d5bc0c97c
Merge tavsiyesi: Kapi atlatma, yetki yukseltme, gizli deger sizmasi artisi veya kayit sahteciligi bulunmadi; PR iki yazma yolunda maskeleme ekleyerek exposure'i azaltiyor ve dondurulmus yol/limit/regresyon kurallarina uyuyor. O-1 (mask_value anahtar kurali bosluklari ve eksik gap beyani) merge oncesi gap listesine eklenerek ya da kucuk bir duzeltmeyle kapatilmali; D-1..D-4 takip karari olarak birakilabilir. Bu haliyle merge edilebilir, ancak O-1'in en az gap olarak beyan edilmesi sartiyla.

## D) KANIT
komut: git diff --stat bce3ae8b0e3fe2e213d4c4bdb037957bd0498fd8...4312786d9c439fac37210d1b7b7e802d5bc0c97c | exit: 0
komut: sed -n '90,135p' tools/approvals.py | exit: 0
komut: sed -n '1,70p' tools/redaction.py | exit: 0
komut: grep -n "frozen-only\|allowlist\|add_argument" scripts/ci_gate.py | head -30 | exit: 0
komut: python3 -c "import subprocess as s;[print(m,s.run(['python3','tools/'+m+'.py','--self-test'],capture_output=True,text=True).stdout.count('[OK]')) for m in ('redaction','incident_log','test_approvals')]" | exit: 0
komut: ls scripts/office_verifier_d*.ps1 | exit: 0
komut: sed -n '120,180p' tools/agent_loop.py | exit: 0
komut: wc -l tools/redaction.py tools/incident_log.py tools/approvals.py tools/test_approvals.py scripts/ci_regression.txt scripts/office_verifier_d265.ps1 office_events.jsonl | exit: 0
komut: sed -n '135,175p' tools/approvals.py | exit: 0
komut: grep -n "DECISION_LOG\|incidents\|checkpoint\|tools/" scripts/ci_protected_paths.txt | head -20 | exit: 0
komut: grep -n "incident_log\|redaction\|approvals" scripts/ci_regression.txt | exit: 0
komut: python3 -c "import json;d=json.load(open('superagent/03_briefs/D-265_allowlist.json'));print(d['tests'],d['limits']['tools/incident_log.py'])" | exit: 0
komut: grep -n "def dump_state" -A 8 tools/approvals.py | exit: 0
komut: grep -rn "mask_value\|_maskeli" tools/*.py | grep -v test_ | head -20 | exit: 0
komut: diff <(sed 's/D-265/D-139/g;s/d265/d139/g' scripts/office_verifier_d265.ps1) scripts/office_verifier_d139.ps1 | head -40 | exit: 2
komut: grep -n "FROZEN_VIOLATIONS\|def frozen_only" -A 12 scripts/ci_gate.py | sed -n '1,40p' | exit: 0
komut: python3 -c "import sys;sys.path.insert(0,'tools');from redaction import mask_value as m;print(repr(m({'token':'abc','password':'xy','api_key':'123'})),repr(m({'token':'abcd'})))" | exit: 0
komut: git rev-parse HEAD | exit: 0
komut: git diff --name-only bce3ae8b0e3fe2e213d4c4bdb037957bd0498fd8...4312786d9c439fac37210d1b7b7e802d5bc0c97c | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
