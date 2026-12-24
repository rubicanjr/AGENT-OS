# D-261 BAGIMSIZ GUVENLIK INCELEMESI (delta, tur 2)

## Gercek Durum (kanita bagli)
Incelenen SHA: f90b27b9563180c067a17f8de7bb59361a494056 (base 7bfe484180dc70e21fae02f2e8855f0eb4243d63). Delta kapsam: `git diff 6209b84 HEAD` = 10 dosya, +204/-85; tam kapsam base..HEAD = 15 dosya, +672/-37. Onceki tur sayimlari: yuksek=1 orta=5 dusuk=4 (6209b84). Bu turda O-1 (e-posta kalibi daralmasi) ve O-4 (anahtar onunde harf) icin iddia edilen duzeltme KOSULARAK olculdu: `redaction` self-test 37/37 OK, E1 anahtar 16863 metin / E1 e-posta 17314 metin / E2 telefon 5000 metin / E4 alti modul karsilastirmasi fark=0. `desk-abcdefgh` gercekten maskelenmiyor ama eski CRED onu yakaliyordu; bu brief'te beyanli istisna (dokuz sozcuk + kucuk harf) ve gercek anahtar bicimiyle cakismiyor. `token=1234567` (7 hane) genis kumede maskelenmiyor; base'de de maskelenmiyordu (base genis yollari yalniz CRED kullaniyordu), memory_recall hala CRED2 uyguluyor (tools/memory_recall.py:27) -> gerileme YOK. Kapi tarafinda zayiflama bulunmadi: verifier sablonu D-261->D-139 degisimiyle BAYT-ESIT, frozen=0, regresyon listesi yalniz buyudu, korunan listeye ekleme yapildi, workflow/ci_gate degismedi. Windows ve gercek saglayici kosusu YAPILMADI (UNVERIFIED).

## A) Tehdit listesi
| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: verifier olcmeden yesil | scripts/office_verifier_d261.ps1:1-121 | self-test exit0+output zorunlu (:88-96), journal SHA fail-closed (:66-84), frozen olcumu ci_gate --frozen-only (:57-64), DryRun kayit yazmaz (:104-107) | Dusuk: sablon bayt-esit, degistirilmemis |
| Kapinin girdilerini PR yazmasi | scripts/ci_protected_paths.txt:46, scripts/ci_regression.txt:1-34 | kapi listeyi/regresyonu BASE+origin/master'dan okur (scripts/ci_gate.py:35,457-460); bu PR yalniz ekleme yapiyor | Dusuk: bu PR icin base surumu gecerli |
| Donmus dosya gizli degisimi | tum diff | `--frozen-only --base 7bfe484` -> FROZEN_VIOLATIONS=0; rename/harf duyarliligi kapi tarafinda | Dusuk |
| Kullanici makinesinde kod: token/subprocess/egress | tools/redaction.py:1-186 | dosya/ag/durum yok, yalniz re+json+random+time; subprocess yok | Dusuk |
| Gizli deger sizmasi (giden metin) | tools/agent_runner.py:104-108,116 | sistem metni dar, kullanici mesaji genis maske; e-posta pii_redaction kosuluyla | Orta-dusuk: dar kumede ad=deger acik (beyanli) |
| Kayit butunlugu (verify/review/DECISION_LOG) | qa_reports/D-261.json:1-16 | verify kaydi yazilmadi (T6 beyanli); review/DECISION_LOG kapanista | Dusuk: sahte kayit yok |
| ReDoS / uzun girdi | tools/redaction.py:14-46 | B2 testi 15 zorlayici 100KB girdi 1.0 sn; bagimsiz olcum 7 girdi 0.42 sn | Dusuk |
| privacy_log katilasmasi | tools/privacy_log.py:33-45 | strict hala pii/cred'de BLOCKED; REDACTED kosulu genisledi (temiz != text) | Dusuk: zayiflama yok, guclenme var |

## B) Bulgular (yalniz bu PR'in degisikligi)
D-1 · DUSUK · tools/redaction.py:44-46 · Senaryo: genis kumede `_ASSIGN`/`_COLON` 1-7 haneli sayisal degeri bilerek atlar; `api_key=1234567` maskelenmez (olculdu: cikti aynen). Base'de de maskelenmiyordu, yani exposure artmiyor; ancak brief'in gap listesinde bu sayisal istisna adiyla yazmiyor ("rakamsiz parola: kelime" yaziyor). Oneri: gap listesine "1-7 haneli sayisal deger" satirini ekle ya da `_ASSIGN` istisnasini yalniz `token`/`max_tokens` gibi bilinen sayisal alanlara daralt.
D-2 · DUSUK · tools/redaction.py:26-30 · Senaryo: dokuz sozcuk istisnasi sifir-genislikli lookbehind zinciriyle (`_SOZCUK`) kurulmus; ikinci alternatifteki `(?!sk-...)` yalniz bir lookbehind dustugunde erisilebilir. `desk-abcdefgh` maskelenmiyor (olculdu), eski CRED yakaliyordu; beyanli ve gercek anahtar bicimiyle cakismiyor, ama yapi kirilgan: ileride bir sozcuk eklenirse sessizce genisler. Oneri: istisnayi tek bir acik `(?!...)` onek listesine indir ve E1 testine "beyanli istisna disi" negatif ornek ekle.
D-3 · DUSUK · tools/redaction.py:60-63,100-110 · Senaryo: E1/E4 farklari `beyanli()` suzgecinden gecer; suzgeci yazan kisi ile kalibi yazan ayni. Beyanli sinifa dusen gercek bir gerileme testten kacar. Oneri: beyanli istisnalari testte ayri sabit listeye al ve "bu listede olmayan her fark FAIL" kuralini acikca olc.
D-4 · DUSUK · tools/agent_runner.py:104-108 · Senaryo: kullanici mesaji genis maskeyle saglayiciya gidiyor; kullanicinin mesru kod/JSON parcasi (`password=` alani, `token=` ornegi) degistirilerek gonderilir, yanit kalitesi duser. Guvenlik acisindan sizinti degil, islevsel bozulma; hicbir test "mesaj diger yonlerden aynen korunur" iddiasini olcmuyor. Oneri: R16'ya "maskeleme disinda kalan govde bayt-esit" kontrolu ekle. (Calistirilmadan cikarilan davranis: UNVERIFIED (kosulmadi).)

## Kapsam-disi mimari gozlemler (D-24x karar adayi, verdict sayimina DAHIL DEGIL)
G-1 · ORTA · tools/tracing.py, tools/office_stream.py, tools/incident_log.py, tools/approvals.py — maskeleme hic yok; base'de de yoktu, bu PR exposure'i artirmiyor, brief'te gap olarak beyanli. D-24x adayi.
G-2 · ORTA · tools/redaction.py:44-46 sayisal deger istisnasi base davranisindan devralinan bir bosluk (yukarida D-1 olarak PR kapsaminda da kayda gecti). D-24x adayi.
G-3 · gozlem · `tools/agent_runner.py` zaten scripts/ci_protected_paths.txt:13'te; O-6 onerisi (memory, memory_recall, privacy_log, fleet, compaction_policy) hala acik, karar operatorun.

## C) Sonuc
YUKSEK: 0 ORTA: 0 DUSUK: 4
Incelenen tam SHA: f90b27b9563180c067a17f8de7bb59361a494056 (base 7bfe484180dc70e21fae02f2e8855f0eb4243d63).
Merge tavsiyesi: KAPANIS KAYITLARI TAMAMLANDIKTAN SONRA MERGE (YUKSEK yok; O-1/O-4 kapandi, kapi zayiflamasi yok, frozen=0, regresyon kuculmemis). Kosul: qa_reports/D-261-review.json + D-261_INDEPENDENT_REVIEW.md + DECISION_LOG D-261 satiri eklenmeli ve CI uc job yesil olmali; Windows ve gercek saglayici kosusu UNVERIFIED (kosulmadi).

## D) KANIT
komut: git diff --stat 6209b84 HEAD | exit: 0
komut: python3 tools/redaction.py --self-test | exit: 0
komut: wc -l tools/redaction.py tools/agent_runner.py tools/memory.py tools/memory_recall.py tools/privacy_log.py tools/fleet.py tools/compaction_policy.py tools/test_agent_runner.py scripts/ci_regression.txt scripts/ci_protected_paths.txt scripts/office_verifier_d261.ps1 | exit: 0
komut: python3 tools/fleet.py --self-test | exit: 0
komut: python3 tools/test_agent_runner.py --self-test | exit: 0
komut: sed -n '25,55p' tools/privacy_log.py | exit: 0
komut: python3 -c "import sys;sys.path.insert(0,'tools');import redaction as r;print([r.mask_strict(t) for t in ('node-sk-abcdefgh','code-sk-abcdefgh','desk-abcdefgh','token=1234567','token=12345678')])" | exit: 0
komut: python3 tools/redaction.py --self-test | grep -c '^\[OK\]' | exit: 0
komut: grep -n 'regression' -A8 scripts/ci_verify.sh | head -40 | exit: 0
komut: python3 -c "import sys;sys.path.insert(0,'tools');import redaction as r;print([r.mask_secrets(t) for t in ('api_key=1234567','api_key=12345678','password=1234567','token=1234567')])" | exit: 0
komut: python3 tools/privacy_log.py --self-test | grep -c '\[OK\]'; grep -n 'agent_runner' scripts/ci_protected_paths.txt | exit: 0
komut: python3 -c "import sys;sys.path.insert(0,'tools');import redaction as r;print([(t,r.mask_strict(t),bool(r.ESKI_CRED.search(t))) for t in ('sk-abcdefgh','sk-abc12345','sk-ABCDEFGH','desk-abcdefgh','sk-proj-abcdefgh')])" | exit: 0
komut: python3 -c "import sys;sys.path.insert(0,'tools');import redaction as r;print([(t,bool(r.ESKI_PHONE.search(t)),r.mask_phone(t)) for t in ('2125550100','3125550100','05320001122','+905320001122')])" | exit: 0
komut: grep -n 'frozen-only\|allowlist' scripts/ci_gate.py | head -20 | exit: 0
komut: python3 -c "import sys,time;sys.path.insert(0,'tools');import redaction as r;t0=time.perf_counter();[r.mask_phone(r.mask_email(r.mask_secrets(x))) for x in ('a@'*50000,'server=a;'*11000,'password:'+'a'*100000,'\"token\":\"'*10000,'a.b-'*25000,'-----BEGIN CERTIFICATE-----'*3000,'a://:'*20000)];print(round(time.perf_counter()-t0,3))" | exit: 0
komut: python3 -c "a=open('scripts/office_verifier_d261.ps1',encoding='utf-8').read().replace('D-261','D-139');b=open('scripts/office_verifier_d139.ps1',encoding='utf-8').read();import difflib;print(''.join(list(difflib.unified_diff(b.splitlines(1),a.splitlines(1)))[:40]) or 'IDENTICAL')" | exit: 0
komut: python3 tools/memory.py --self-test | grep -c '\[OK\]'; python3 tools/memory_recall.py --self-test | grep -c '\[OK\]'; python3 tools/compaction_policy.py --self-test | grep -c '\[OK\]' | exit: 0
komut: grep -n 'kucul\|shrink\|protected' scripts/ci_gate.py | head -25 | exit: 0
komut: python3 scripts/ci_gate.py --frozen-only --allowlist superagent/03_briefs/D-261_allowlist.json --base 7bfe484180dc70e21fae02f2e8855f0eb4243d63 | exit: 0
komut: grep -n 'regresyon\|regression' scripts/ci_gate.py | head -20 | exit: 0
komut: git rev-parse HEAD; sha256sum tools/redaction.py tools/agent_runner.py tools/memory.py tools/memory_recall.py tools/privacy_log.py tools/fleet.py tools/compaction_policy.py tools/test_agent_runner.py scripts/ci_regression.txt scripts/ci_protected_paths.txt scripts/office_verifier_d261.ps1 | exit: 0
komut: git diff --name-only 7bfe484180dc70e21fae02f2e8855f0eb4243d63...HEAD; git status --short | head -5 | exit: 0
komut: python3 -c "import sys;sys.path.insert(0,'tools');import memory_recall as m;print(m.redact('token=1234567 password=1234567'))"; diff <(sed 's/D-261/D-139/g' scripts/office_verifier_d261.ps1) scripts/office_verifier_d139.ps1 | head -20 | exit: 2 (kabuk /bin/sh process substitution desteklemedi; memory_recall.redact calistirilamadi -> UNVERIFIED (kosulmadi), kaynak okumasi tools/memory_recall.py:27 CRED2'yi hala uyguluyor)

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
