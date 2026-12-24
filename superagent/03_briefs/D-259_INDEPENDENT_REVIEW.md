# D-259 DELTA BAGIMSIZ GUVENLIK INCELEMESI

## Gercek Durum (kanita bagli)

Incelenen commit: 175a0af0173d2b9d25772cd54ee53358e1bdda1c (base 7405d09b634c594b49725dc3e50b4918e1b9f79f). Delta tabani c35ec30.

`git diff --stat c35ec30 HEAD` dort dosya gosteriyor: `scripts/ofis_guncelle.py` (+82), `D-259_BRIEF.md`, `D-259_REPORT.md`, `D-259_allowlist.json`. Urun kodundaki tek davranis eklemesi `scripts/ofis_guncelle.py:232-233`:

    neden = acik_kart(repo) if geri else None
    if neden: return dur(neden)

Bu cagri `git switch` (`:234`) cagrisindan ONCE ve `dur()` hicbir sey yazmadan cikis 1 veriyor. `guncelle()` ve `git()` govdeleri delta'da DEGISMEDI (ilgili grep bos cikti, KANIT D). Yani acilis guncelleme yolu aynen korunuyor.

Olculen okuma zinciri (dosya:satir):
- `acik_kart` (`scripts/ofis_guncelle.py:175-205`) `agentos.pilot` ayarini `git config --local --list -z` ile okur, ayar gecersizse durur; pilot klasoru yoksa hic kontrol etmez (R14 ile beyanli); varsa `KART_OKU` betigini AYRI surecte `timeout=120` ile kosar ve `AGENT_OS_PILOT_SYNC` degiskenini ortamdan SILER (`:196`).
- `KART_OKU` (`:164-172`) `office_pilot.locked()` kullanir; `locked()` (`tools/office_pilot.py:373-397`) journal'i `r+b` acar, `lock_file` ile flock/LockFileEx alir, `sync.pull(path)` cagirir. `sync.pull` (`tools/office_pilot_sync.py:71-95`) yalniz `enabled()` yani `AGENT_OS_PILOT_SYNC == "1"` iken yazar; `acik_kart` bu degiskeni sildigi icin cagri no-op. `scan` (`tools/office_pilot.py:302-360`) yalniz okur.
- `receipts(jid, proof=None)` (`tools/office_pilot.py:186-232`): `if proof and not directory.exists(): mkdir` kosulu proof None iken kapali; dizin yoksa `require(not proof)` ile bos doner. Dizin/kilit/makbuz YAZILMIYOR.
- Journal yok + makbuz var: `locked()` `scan(None, path, jid, receipts(jid))` cagirir, `receipts` var olan makbuzlari dondurur, `scan` sonundaki `require(not proofs)` (`:359`) patlar -> alt surec exit != 0 -> `acik_kart` "gorev kartlarinin durumu okunamadi" -> cikis 1. Fail-closed.
- Journal yok + `.claim` var: `scan` icindeki `claims.keys() - {task+".claim" ...}` (`:360-362`) `FileExistsError("orphan_claim")` atar -> fail-closed (R13).
- Import hatasi (eski/bozuk `office_pilot`): alt surec exit != 0 -> fail-closed. `d205_evidence` importunun yan etkisi okunmadi: UNVERIFIED (kosulmadi).

`--guncele-don` kartlara bakmiyor (`:232` `if geri else None`) — brief'te gerekceli beyan; hedef `master` yani kapanis kapisi daha guclu surum oldugu icin yon guvenli.

R12-R16 testleri gercekten olcuyor: `ret()` yardimcisi (`:390-392`) `rc == 1`, `iz(w)` (HEAD, master ref, index, izlenen dosya, journal baytlari, kilit listesi) degismemis ve mesajda beklenen sozcuk var kosullarini birlikte ariyor; R12 uc kart durumunu, R13 bozuk/silinmis gunluk + gecersiz ayari, R14 klasorsuz/bos klasoru, R15 iki yonu, R16 stable ilerlemesini ayri ayri olcuyor. Testlerin kendisi `portlar=[]` ile port kontrolunu atliyor (test amacli, urun yolunda degil). Bu degerlendirme KOD OKUMASINA dayanir; `--self-test` bu turda KOSULMADI (komut reddedildi) -> testlerin gecisi UNVERIFIED (kosulmadi).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma (fail-open yesil) | scripts/office_verifier_d259.ps1 (bu PR'da yeni), scripts/ci_gate.py (degismedi) | limit/frozen/journal olcumleri; bos cikti + exit 0 FAIL; frozen olcumu base ci_gate.py'de | verifier `tests` listesi BUILDER yazar; bos liste fail-open (beyanli gap) |
| Kapinin girdilerini PR'in yazmasi | D-259_allowlist.json:38-41, office_verifier_d259.ps1:78-100 | gate allowlist'i base'den okur, `-DryRun`/`-BaseRef` zorunlu | allowlist/verifier icerigi beyan (CAPABILITY_GAP: ci_tanimi_pr_icinden) |
| Donmus dosyanin gorunmeden degismesi | scripts/ofis_guncelle.py (unfrozen) | `--no-renames`, harf duyarli frozen, journal yasagi, verify append-only | tools/ altindaki diger moduller varsayilan korunmaz (beyanli) |
| Kullanici makinesinde istenmeyen kod | scripts/ofis_guncelle.py:175-205, 234 | temiz agac, port kapali, kilit/bitmemis islem, harf cakismasi, guvensiz ad, yerel ezme; `reset --hard`/`--force`/`clean` yok | kart kontrolu ile switch arasinda atomiklik yok (O-1) |
| Journal'in yanlislikla yazilmasi | tools/office_pilot.py:393-395, office_pilot_sync.py:71-95 | `AGENT_OS_PILOT_SYNC` ortamdan silinir -> pull no-op; `receipts(proof=None)` mkdir etmez | `r+b` acilis yazma izni ister (D-2) |
| Kayit butunlugu (verify/review/DECISION_LOG) | qa_reports/D-259-review.json, DECISION_LOG.md | gate: journal degisemez, verify append-only, DECISION_LOG yalniz append | review kaydinin kokeni mekanik dogrulanamaz (beyanli gap) |

## B) Bulgular

O-1 · ORTA · scripts/ofis_guncelle.py:232-234
Senaryo: `acik_kart()` journal kilidini alip biraktiktan SONRA `git switch` kosuyor; arada baska bir yerel surec kart acarsa `--geri` acik kartla eski surume gecer ve P-2'nin engellemek istedigi durum olusur. Pencere dar (ofis portlari kapali olmak zorunda, yerel yazici yok) ve master'a gore exposure ARTMIYOR (once hic kontrol yoktu), ancak yeni koruma atomik degil.
Oneri: kart kontrolunu `git switch` ile ayni kritik bolume almak pratikte mumkun degil; en azindan switch sonrasi `acik_kart()` tekrar kosulup kart gorulurse "gecis yapildi ama kart acildi" uyarisi verilmesi ya da `--geri` icin journal kilidini switch boyunca tutan bir yol.

D-1 · DUSUK · scripts/ofis_guncelle.py:346-350 (`iz()`)
Senaryo: test yardimcisi hala tum `.git` agacindaki `*.lock` dosyalarini dolasiyor; arka plan bakimi kapatildigi icin simdilik kararli, ileride baska bir arka plan islemi ayni sinifta ara sira dusen test uretebilir. Urun kodu etkilenmez.
Oneri: `iz()` kilit taramasini `yarim_durum()` kapsamina (`.git` koku + `refs/**`) daralt.

D-2 · DUSUK · tools/office_pilot.py:393
Senaryo: `locked()` journal'i `r+b` acar; journal salt-okunur ise `--geri` hicbir sey yapmadan cikis 1 verir. Fail-closed oldugu icin guvenli, ama "hicbir sey degistirmeyen" bir komut icin gereksiz yazma izni bagimliligi.
Oneri: kart okuma icin `rb` + paylasimli kilit kullanan ayri bir giris noktasi.

D-3 · DUSUK · scripts/ofis_guncelle.py:222-224
Senaryo: `refs/ofis/onceki` silinmisse ayrik HEAD'deki operator `--guncele-don` kullanamaz; ekran `git switch master` onerir ve bu elle gecis kart denetiminden gecmez (beyanli: CAPABILITY_GAP: elle_gecis, D2). Yon master oldugu icin risk dusuk.
Oneri: yok; beyan yeterli.

D-4 · DUSUK · scripts/office_verifier_d259.ps1:78-100 + D-259_allowlist.json:38-41
Senaryo: kararin kendi verifier'i `tests: ["office_view", "journal_sha_unchanged"]` kosuyor; yeni `--self-test` vakalari bu listede YOK, yalniz `ci_verify.sh` uzerinden kosuyor. `tools/office_view.py` var mi diye olcmedim: UNVERIFIED (kosulmadi). Yoksa verifier FAIL verir (fail-closed, merge bloklanir; atlatma degil).
Oneri: `tests` listesine `ofis_guncelle` eklenmesi ya da `ci_regression.txt` icinde oldugunun kanitlanmasi.

D-5 · DUSUK · scripts/ofis_guncelle.py:175-205 + tools/office_pilot.py:104
Senaryo: `WAITING_DECISION`/`operator_review` durumundaki kart `UNCERTAIN | {"pending"}` kumesinde olmadigi icin `--geri`'yi engellemez (R15 bunu bilerek dogruluyor). Eski surum review kapanis semasini bilmiyorsa kart eski kurallarla kapanabilir; `[CAPABILITY_GAP: eski_surumde_acilan_kart]` bunu kismen beyan ediyor.
Oneri: beyan satirina "operator_review kartlari da eski surumde kapanir" cumlesinin eklenmesi.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari, ORTA)

- G-1 (D-24x aday): verifier `tests` listesi bos ya da ilgisiz olursa kapi yalniz frozen+journal olcer; sablon fail-open. Onceden var, beyanli (CAPABILITY_GAP: ci_tanimi_pr_icinden); bu PR exposure'i artirmiyor.
- G-2 (D-24x aday): review kaydinin gercekten bagimsiz oturumdan geldigi mekanik dogrulanamiyor (CAPABILITY_GAP: review_kaydi_builder_yazar; D-220 operator guven capasi).
- G-3 (D-24x aday): branch protection yok (CAPABILITY_GAP: branch_protection_yok); merge disiplini ajan + operator denetiminde.
- G-4 (D-24x aday): `tools/` altindaki moduller varsayilan olarak korunmaz (CAPABILITY_GAP: docs_only_dizinleri kalan kismi).
- G-5 (yapisal, bulgu degil): squash-merge sonrasi `reviewed_sha` master tarihinde bulunmaz; `tree_sha` + `run_url` kalici kanittir.
- G-6 (zincir isleyisi, bulgu degil): `qa_reports/D-259-review.json` icindeki `reviewed_sha` 300d4f4 hala HEAD'i kapsamiyor ve `DECISION_LOG.md` satiri "self-test 24 -> 36" diyor (gercek 41); kapanis commit'inde yenilenecegi beyan edildi, gecici durum.

## C) Sonuc

YUKSEK: 0 ORTA: 1 DUSUK: 5

Incelenen tam SHA: 175a0af0173d2b9d25772cd54ee53358e1bdda1c (base 7405d09b634c594b49725dc3e50b4918e1b9f79f).
Onceki tur sayimlari: yuksek=0 orta=0 dusuk=2 (300d4f4).
Merge tavsiyesi: YUKSEK bulgu yok. Delta urun kodunda yalniz `acik_kart()` cagrisini ekliyor, `guncelle()` ve `git()` degismedi, journal yazilmiyor, journal yok + makbuz var durumu fail-closed. O-1 (kontrol ile switch arasi yaris) merge'i bloklamaz; kapanis commit'inde (a) bu raporun `superagent/03_briefs/D-259_INDEPENDENT_REVIEW.md` olarak girmesi, (b) `qa_reports/D-259-review.json` icindeki `reviewed_sha`/`report_sha256`/bulgu sayilarinin bu turla yenilenmesi, (c) `DECISION_LOG.md` D-259 satirinin self-test 41 olarak duzeltilmesi ve uc job (ubuntu, windows, gate) yesil olduktan sonra operator tarafindan merge edilmesi gerekir. Windows canli gidis-donus, eski surumun yeni gunlugu okumasi, `tools/office_view.py` varligi ve `--self-test` gecisi UNVERIFIED (kosulmadi).

## D) KANIT

komut: git diff --stat c35ec30 HEAD | exit: 0
komut: git diff c35ec30 HEAD -- scripts/ofis_guncelle.py | head -220 | exit: 0
komut: sed -n 145,215p scripts/ofis_guncelle.py | exit: 0
komut: grep -n "def locked\|def journal\|UNCERTAIN\|def append_card\|def _lock\|open(" tools/office_pilot.py | head -60 | exit: 0
komut: sed -n 25,60p tools/office_pilot.py; sed -n 360,420p tools/office_pilot.py | exit: 0
komut: grep -n "AGENT_OS_PILOT_SYNC\|def sync\|claim\|def load\|def read_cards" tools/office_pilot.py | head -40 | exit: 0
komut: grep -n "def stream_path\|def pull\|def push\|AGENT_OS_PILOT_SYNC\|AGENT_OS_OFFICE_STREAM" tools/office_stream.py tools/office_pilot.py | head -30 | exit: 0
komut: grep -n "def lock_file\|def receipts\|def regular\|def scan" tools/office_pilot.py | exit: 0
komut: sed -n 140,200p tools/office_pilot.py | exit: 0
komut: sed -n 200,240p tools/office_pilot.py | exit: 0
komut: grep -n "def token_dir" -A 14 tools/office_control.py | exit: 0
komut: grep -n "def pull" -A 30 tools/office_sync.py | head -45 | exit: 1
komut: sed -n 302,360p tools/office_pilot.py | exit: 0
komut: grep -n "^import\|^from\|sync\b" tools/office_pilot.py | head -20 | exit: 0
komut: grep -rn "def pull" tools/ | head | exit: 0
komut: sed -n 1,110p tools/office_pilot_sync.py | exit: 0
komut: grep -n "AGENT_OS_PILOT_SYNC\|def push\|def pull\|write\|open(" tools/office_pilot_sync.py | head -30 | exit: 0
komut: sed -n 1,40p tools/office_stream.py | exit: 0
komut: git diff c35ec30 HEAD -- scripts/ofis_guncelle.py | grep -n "^[-+].*def guncelle\|^[-+].*merge\|^[-+].*ff-only" | head | exit: 0
komut: grep -n "def yerel_cakisma" -A 18 scripts/ofis_guncelle.py | exit: 0
komut: grep -n "^def git" -A 14 scripts/ofis_guncelle.py | exit: 0
komut: grep -n "WATCH\s*=\|UNCERTAIN\s*=\|builder_stopped" tools/office_pilot.py | head | exit: 0
komut: grep -n "def journal_id" -A 12 tools/office_pilot.py | exit: 0
komut: grep -n "port_acik\|acik_kart(repo)\|switch" scripts/ofis_guncelle.py | sed -n 1,20p | exit: 0

Not: `sed -n 1,60p tools/office_stream.py; grep -n "def pull" -A 25 tools/office_sync.py ...` ve `python3 scripts/ofis_guncelle.py --self-test ...` komutlari kapi tarafindan REDDEDILDI, kosulmadi; bu yuzden self-test sonucu UNVERIFIED.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
