# D-275 BAGIMSIZ GUVENLIK INCELEMESI

## Gercek Durum (kanita bagli)
Incelenen commit: d5d858435e0fa112e9843f169ffb1be8362d4dc8 (base d-269-ad-deger). Kapsam: 7 dosya, +379/-9.
Olculen (Linux, salt-okunur, sentetik veri): `tools/fleet.py --self-test` 31 OK / exit 0; `output_digest` sira bagimsiz,
bos kume ve str/bytes disi icerik icin None; yanlis `output_rev` -> `output_rev_mismatch`, kabul izi YOK, gorev
`dispatched` kalir, ayni denemede dogru ozet -> `ok: True` / `completed`; 4. atama `ValueError: ... deneme_siniri:3/3`
ile reddedilir, gorev `failed` kalir, yeni olay uretilmez. `scripts/office_verifier_d275.ps1` d269 sablonunun yalniz
karar kimligi degismis kopyasidir. `scripts/ci_regression.txt` 40 satir, `fleet 25 -> 31` (azalma yok).
`accept`/`dispatch` cagiran urun kodu yalniz `tools/fleet.py` icidir (fleet_demo + self-test); baska cagiran yok.
Windows ve PowerShell yolu: UNVERIFIED (kosulmadi). PR korunan yol (`scripts/**`) dokundugu icin
`qa_reports/D-275-review.json` yokken `gate` job'u KIRMIZI kalir — bu fail-closed davranistir, atlatma degil.

## A) Tehdit listesi
| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Sahte/uyumsuz cikti ozeti ile kabul | tools/fleet.py:232-233 | `output_rev != output_digest(dosyalar)` -> `output_rev_mismatch`, iz yok | Cagiran icerigi ve ozeti birlikte uretirse gecer (beyanli gap) |
| Ozet denetiminin diger bag denetimlerini golgelemesi | tools/fleet.py:214-233 | Denetim en sonda, `test_fn`'den once; F25 dokuz bozumu tek tek sabitler | Dusuk: neden onceligi degisirse teshis bulaniklasir |
| Sonsuz yeniden atama (kaynak tuketimi) | tools/fleet.py:150-158 | `MAX_ATTEMPTS=3`, `attempts()` dispatched olgularini sayar | Yeni gorev acarak sayac sifirlama (beyanli gap) |
| Sinir asiminda kilitlenme | tools/fleet.py:150-158 | Gorev `failed` kalir, `ValueError` acik neden yazar, bagli gorevler acilmaz | Sifirlama yolu yok (bilerek; operator yeni gorev acar) |
| Kapi girdilerini PR'in yazmasi | scripts/office_verifier_d275.ps1:44-56 | frozen olcumu `ci_gate.py --frozen-only`; korunan liste BASE'den | `tools/fleet.py` varsayilan korunmaz (beyanli gap, PR artirmiyor) |
| Verify kaydi sahteciligi | scripts/office_verifier_d275.ps1:12-13, 96-108 | `github-actions` etiketi yerel verifier'da RED; `-DryRun` kayit yazmaz | Kaydin kokeni mekanik kanitlanamaz (beyanli gap) |
| Journal butunlugu | scripts/office_verifier_d275.ps1:60-77, 88-90 | Iki SHA256 okumasi, MISSING/UNREADABLE -> FAIL | Yok (fail-closed) |
| Kullanici makinesinde kod | tools/fleet.py:1-8 | Yeni ag/egress/token yok; yalniz `hashlib` eklendi | Yok |

## B) Bulgular

### O-1 (ORTA) — Ozet denetimi yalniz kendi kendine tutarlilik olcer
Dosya:satir: tools/fleet.py:42-48 (`output_digest`), tools/fleet.py:232-233.
Senaryo: Cagiran `dosyalar` icerigini ve ona uyan `output_rev` degerini birlikte uretir; denetim gecer, kabul kaydina
"gercekten sinanan baytlarin ozeti" yazilir ama bu baytlarin kaynagi (isci, worktree, git rev) kanitlanmaz. Eski
davranista `output_rev` hic denetlenmiyordu; PR denetimi EKLER, kaldirmaz — yani exposure artmiyor, azaliyor.
Brief bunu `[CAPABILITY_GAP: kotu_niyetli_dogrulayici]` olarak dogru beyan ediyor.
Onerilen duzeltme: D-24x karar adayi — ozeti `dispatch` anindaki beklenen cikti kumesine ya da worktree git blob
SHA'sina baglamak; en azindan `output_digest` sonucunu `dispatch` kaydinda saklayip `accept` icinde onunla karsilastirmak.

### D-1 (DUSUK) — `output_digest` docstring'i ile davranis tam ortusmuyor
Dosya:satir: tools/fleet.py:42-48.
Senaryo: Docstring "Icerik str/bytes degilse None" der; uygulama `memoryview(i)` kullandigi icin `bytearray` ve
`memoryview` gibi buffer-protokol nesnelerini de kabul eder (olculdu: `{'a':5}` -> None, `bytes` -> ozet).
Guvenlik etkisi yok; yalniz sozlesme metni eksik. UNVERIFIED: Windows/PowerShell tarafi.
Onerilen duzeltme: docstring'i "str ya da buffer-protokol (bytes/bytearray/memoryview)" olarak duzelt.

### D-2 (DUSUK) — Deneme butcesi yalniz basarisizlikla degil, her atamayla tuketiliyor
Dosya:satir: tools/fleet.py:112-113 (`attempts`), tools/fleet.py:150-152.
Senaryo: `blocked -> ready -> dispatch` gibi basarisizlik uretmeyen yeniden atamalar da sayaci artirir; uc atamadan
sonra gorev, yalniz bir kez basarisiz olmus olsa bile 4. atamada reddedilir. Brief "ayni gorev en cok 3 kez atanir"
dedigi icin bu beyanla tutarli; ancak "1 ilk + 2 onarim" yorumuyla gerilim var. UNVERIFIED: gercek isci akisinda
blocked/ready donusu olup olmadigi (bugun urun kodu yok).
Onerilen duzeltme: sayaci `failed` ile sonuclanan denemelerle sinirlamak ya da brief'te "atama sayisi" ifadesini
"basarisiz deneme sayisi" olarak netlestirmek.

### Beyan edilen gap'lerin dogrulugu
`kotu_niyetli_dogrulayici`, `accept_tekrari`, `yeni_gorevle_asma`, `sozlesme_belgesi` gap'leri kodla tutarli:
`accept` icinde ret sayaci yok (olculdu: ayni denemede art arda ret sinirsiz), sayac gorev kimligine bagli,
`FLEET_CONTRACT.md` diff'te yok. Eksik beyan bulunmadi.

### Davranis degisikligi beyani
Brief "DAVRANIS DEGISIKLIGI" bolumu `output_rev` serbest adinin artik gecmedigini, 4. atamanin istisna verdigini ve
uc eski test girdisinin ozetle degistigini beyan ediyor; diff bununla birebir tutarli (tools/fleet.py:298, :398, :443, :472).
`fleet_demo` ozeti kendisi uretiyor (tools/fleet.py:298) ve F16/F17 hala OK — mevcut akis kirilmadi.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)
- `tools/fleet.py` korunan yol listesinde degil (AGENTS.md `[CAPABILITY_GAP: docs_only_dizinleri]`); filo sozlesmesi
  guvenlik-kritik hale gelirse liste genisletilmeli. Bu PR exposure'i artirmiyor.
- `scripts/**` korunan yol oldugu icin bu PR `qa_reports/D-275-review.json` olmadan `gate` job'unda yesil olamaz;
  mevcut durum beklenen ara durumdur, bulgu degil.
- Squash-merge sonrasi `reviewed_sha`'nin master tarihinde bulunmamasi yapisal sonuctur; bulgu sayilmadi.

## C) Sonuc
YUKSEK: 0 ORTA: 1 DUSUK: 2
Incelenen tam SHA: d5d858435e0fa112e9843f169ffb1be8362d4dc8
Merge tavsiyesi: YUKSEK bulgu yok; O-1 beyanli gap olarak kabul edilebilir. Ancak `gate` job'u korunan yol
(`scripts/**`) nedeniyle review kaydi olmadan kirmizi kalacagi icin merge'den once `qa_reports/D-275-review.json`
ve `D-275_INDEPENDENT_REVIEW.md` kapanis kayitlari eklenmeli, `DECISION_LOG.md` satiri yazilmali ve rapordaki SHA
tablosu yenilenmelidir. Bu inceleme bir YUKSEK bulgu uretmedi; operator onayi ile ilerlenebilir.

## D) KANIT
komut: git rev-parse HEAD && git diff --stat d-269-ad-deger...HEAD && git diff --name-status --no-renames d-269-ad-deger...HEAD | exit: 0
komut: python3 -B tools/fleet.py --self-test; echo "EXIT=$?" | exit: 0
komut: python3 -B -c "import sys;sys.path.insert(0,'tools');import fleet;print(fleet.output_digest({'a':'1','b':'2'})==fleet.output_digest({'b':'2','a':'1'}));print(fleet.output_digest({}));print(fleet.output_digest({'a':5}));print(fleet.output_digest({'a':'1'})!=fleet.output_digest({'a':'2'}))" | exit: 0
komut: python3 -B -c "import sys;sys.path.insert(0,'tools');import fleet;g=fleet.Fleet();g.create_run('r');t=g.create_task('t');d=g.dispatch(t['task_id'],'w');CIK={'x.py':'v=1'};print('bad',g.accept(t['task_id'],d['dispatch_id'],verifier='V',base_rev='B',output_rev='R-9',dosyalar=dict(CIK),test_id='T',test_sha='ab',test_fn=lambda ds:True,taban_dosyalar={'x.py':'v=0'}));print('status',g.status(t['task_id']));print('good',g.accept(t['task_id'],d['dispatch_id'],verifier='V',base_rev='B',output_rev=fleet.output_digest(CIK),dosyalar=dict(CIK),test_id='T',test_sha='ab',test_fn=lambda ds:True,taban_dosyalar={'x.py':'v=0'}).get('ok'))" | exit: 0
komut: grep -n "AT = \|def accept\|def dispatch\|atama" tools/fleet.py | head -40 | exit: 0
komut: python3 -B -c "import sys;sys.path.insert(0,'tools');import fleet;g=fleet.Fleet();g.create_run('r');t=g.create_task('t');d=g.dispatch(t['task_id'],'w');print('d',d.get('ok'));print('st',g.status(t['task_id']))" | exit: 0
komut: python3 -B -c "import sys;sys.path.insert(0,'tools');import fleet;AT={'base_rev':'B1','izinli_yollar':['x.py'],'test_id':'T-x','test_sha':'ab12','dogrulayici':'V-1'};g=fleet.Fleet();g.create_run('r');t=g.create_task('t');d=g.dispatch(t['task_id'],'w',atama=dict(AT));C={'x.py':'v=1'};k=lambda **o:g.accept(t['task_id'],d['dispatch_id'],verifier='V-1',base_rev='B1',output_rev=o.get('rev',fleet.output_digest(C)),dosyalar=dict(C),test_id='T-x',test_sha='ab12',test_fn=lambda ds:True,taban_dosyalar={'x.py':'v=0'});print('bad',k(rev='R-9'));print('st',g.status(t['task_id']),'acc',len([f for f in g.facts[t['task_id']] if f['kind']=='accepted']));print('good',k().get('ok'),g.status(t['task_id']))" | exit: 0
komut: python3 -B -c "import sys;sys.path.insert(0,'tools');import fleet;AT={'base_rev':'B1','izinli_yollar':['x.py'],'test_id':'T-x','test_sha':'ab12','dogrulayici':'V-1'};g=fleet.Fleet();g.create_run('r');t=g.create_task('t');n=0 | exit: 2
komut: python3 -B -c "import sys;sys.path.insert(0,'tools');import fleet;g=fleet.Fleet();g.create_run('r');t=g.create_task('t');exec('for i in range(4):\n d=g.dispatch(t[\"task_id\"],\"w\")\n g.send(\"worker_done\",\"coord\",task_id=t[\"task_id\"],dispatch_id=d[\"dispatch_id\"],outcome=\"failed\")')" | exit: 1
komut: sed -n '196,262p' tools/fleet.py | exit: 0
komut: grep -rn "\.accept(" --include=*.py . | grep -v "def accept" | head -20 | exit: 0
komut: grep -n "frozen-only\|add_argument" scripts/ci_gate.py | head -20 | exit: 0
komut: python3 -B -c "import sys;sys.path.insert(0,'tools');import fleet as F;A=dict(base_rev='B',izinli_yollar=['x'],test_id='T',test_sha='s',dogrulayici='V');g=F.Fleet();g.create_run('r');t=g.create_task('t');d=g.dispatch(t['task_id'],'w',atama=A);C={'x':'1'};f=lambda ds:ds.get('x')=='1';a=lambda r:g.accept(t['task_id'],d['dispatch_id'],verifier='V',base_rev='B',output_rev=r,dosyalar=C,test_id='T',test_sha='s',test_fn=f,taban_dosyalar={'x':'0'});print(a('R-9'),a(F.output_digest(C)),g.status(t['task_id']))" | exit: 0
komut: ls scripts/office_verifier_*.ps1 | tail -6 | exit: 0
komut: diff scripts/office_verifier_d269.ps1 scripts/office_verifier_d275.ps1 | head -30 | exit: 0
komut: wc -l scripts/ci_regression.txt && git diff d-269-ad-deger...HEAD -- scripts/ci_regression.txt | grep -c "^[-+][a-z]" | exit: 0

Not: 8. satirdaki komut (n=0 ile baslayan cok satirli deneme) kabukta tirnak kacisi nedeniyle sozdizimi hatasi verdi (exit 2);
ayni olcum 10. satirdaki exec tabanli komutla tekrarlandi ve beklenen `deneme_siniri:3/3` reddi olculdu (exit 1 = beklenen
ValueError). 4. satirdaki komut atamasiz dispatch kullandigi icin `atama_yok` dondu; ayni senaryo 7. ve 13. satirlarda
atamali olarak yeniden olculdu.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
