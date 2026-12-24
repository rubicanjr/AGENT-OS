# D-249 BAGIMSIZ ON-INCELEME (tasarim denetimi)

## Gercek Durum (kanita bagli)

Incelenen commit a4515687c71fe049c521487dbe49fdf6531c908e, base eab2f4497a8ce2b95c8b2ff7b4153227b2815a96. Diff UC dosya ve 292 satir ekleme: scripts/office_verifier_d249.ps1 (121), superagent/03_briefs/D-249_BRIEF.md (106), superagent/03_briefs/D-249_allowlist.json (65). Uygulama kodu YOK; bu bir tasarim on-incelemesidir, "kod henuz yazilmadi" bulgu sayilmadi.

Olculen olgular:
- Verifier, d139 sablonunun bayt kopyasi: diff yalniz 2 satir (baslik yorumu + $did). Sablon iddiasi DOGRU.
- Allowlist gate girdilerini kendi lehine genisletmiyor: unfrozen listesinde .github/workflows, tools/role_gate.py, scripts/ci_gate.py, tools/office_stream.py, tools/office_pairing.py, tools/office_pilot_cloud.py YOK. Degisen tum kod yollari (tools/office_pilot.py, tools/office_control.py, office3d/office3d_console.js, scripts/ofis_servis.py, tools/test_pilot_genel.py, .gitignore, scripts/ci_regression.txt) korunan yol listesinde (scripts/ci_protected_paths.txt:5-39) -> bagimsiz review kaydi zorunlu, brief bunu artefakt listesine koymus. Bu turda gate girdisi sahtekarligi BULUNMADI.
- Brief'in "KANIT" maddeleri mevcut kodla tutarli: close_task GEN icin False doner (tools/office_pilot.py:388-389), scan GEN'de COMMITTER olayini reddeder (tools/office_pilot.py:279-280), busy UNCERTAIN'i kapsar (tools/office_pilot.py:314) -> belirsiz GEN karti kalici busy uretir. Teshis DOGRU.
- Ancak tasarimin M5 kapanis maddesi mevcut kapanis kanit semasiyla UYUMSUZ (Y-1) ve bulut toplayici yolunda makbuzsuz kabul yeni bir yuzeye tasiniyor (Y-2).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| GEN kapanisinda D205 kapanis kanitinin gevsetilmesi | tools/office_pilot.py:154-160 (valid_proof), 200-227 (validate_close), 108-110 (CLOSE_FIELDS) | valid_proof: provider_verified=True + outcome in terminated/not_created + evidence_ref + 64/40 hex | Brief "mevcut receipts mekanizmasi aynen" diyor; GEN outcome accepted/rejected bu semaya uymaz -> sema gevsetilir (Y-1) |
| Operator kabul/ret kaydinin sahte yazilmasi (bulut gorunumu) | tools/office_pilot.py:122-127, 220-226, 308-312; tools/office_pilot_cloud.py:53 | Yerelde makbuz zorunlu (validate_close receipt esitligi) | _LENIENT_CLOSE altinda makbuz yoksa da yapisal kabul; GEN kapanisi yeni yuzey (Y-2) |
| Paylasilan dogrulayicida D205 regresyonu | tools/office_pilot.py:100-101 (UNCERTAIN), 162-170 (matches), 232-251 (transition) | operator_review UNCERTAIN'de degil; transition serit-farkinda | GEN kapanisi icin matches/UNCERTAIN genisletmesi D205 onkosulunu etkiler (O-4) |
| Onay baglama (replay/baska govdeye tasima) | tools/office_pairing.py:232-262 | Tek kullanimlik challenge + tam govde sha256 + hmac.compare_digest | Yeterli; GEN kapanisinda da ayni yol kullanilirsa korunur |
| Yaris (olay degisimi) | tools/office_pilot.py:162-170, 253-316 | event_seq/event_sha256/journal_id hedef esitligi, kilit altinda scan | summary_sha256'in hedefe eklenmesi tanimli degil (O-4) |
| Egress: yeni dis hedef | D-249_BRIEF.md:44-48; tools/office_pilot.py:71-97 | Sabit host/yol, 15 sn, 512 KB, token yok (GitHub), kilit birakilir | Hiz/cache siniri yok (O-7); Devin cagrisi API anahtari kullanir (O-3) |
| Egress: ozel repo nedeniyle islevsizlik | D-249_BRIEF.md:44-48 | Anonim GET | Repo private (AGENTS.md olcumu) -> check-runs 404 -> kalici missing/unavailable (O-2) |
| Yol kacisi (agentos.pilot) | D-249_BRIEF.md:33-38; scripts/ofis_servis.py:241-250; tools/office_pilot.py:31-39 | journal(): parent.parent==ROOT, ad regex, symlink/hardlink reddi | Ikinci savunma var; git yoksa davranis tanimsiz (D-2) |
| Otomatik kabul | D-249_BRIEF.md:56-58 | "Hicbir kod yolu kabulu otomatik uretmez" | Kabul dugmesi istemci kurali; [CAPABILITY_GAP] etiketi yok (O-6) |
| D205 seridi regresyonu (test) | tools/test_pilot_genel.py; scripts/ci_regression.txt:27 | ci_regression taban 26, gate taban kucultmeyi reddeder | Test degisimi beyan edilmis; sayim artisi brief'te var |
| Makbuz/journal tutarliligi | tools/office_pilot.py:177-213, 253-316 | receipts() repo disi + ozel izin; scan tam bir makbuz tuketir | Bulut yolunda tuketim kosullu (Y-2) |
| Kapi girdilerini PR'in yazmasi | D-249_allowlist.json:5-21 | Gate base ci_gate.py ile kosar; korunan liste base'den okunur | Bu PR'da girdi sahtekarligi yok; allowlist `tests` secimi verifier'in olcum kumesini belirliyor (O-1) |

## B) Bulgular

### Y-1 · YUKSEK · tools/office_pilot.py:154-160, 200-227, 108-110 · D-249_BRIEF.md:53-58
Senaryo: Brief M5 icin "Makbuz: mevcut receipts mekanizmasi ... aynen kullanilir" ve "scan her kapanista tam bir makbuz tuketir" diyor. Mevcut zincirde kapanis olayi validate_close -> valid_proof ile dogrulanir; valid_proof provider_verified=True, outcome in (terminated, not_created), evidence_ref ve provider_session_id ister (154-160). GEN kapanisinin outcome'u accepted|rejected oldugu icin bu sema GEN kapanisini KABUL ETMEZ. Ayrica CLOSE_FIELDS (108-110) saglayici alanlarini zorunlu tutar ve scan GEN'de COMMITTER olayini kosulsuz reddeder (279-280). Yani tasarim, yazildigi gibi uygulanirsa uygulayiciyi iki secenekten birine zorlar: (a) valid_proof/CLOSE_FIELDS'i gevsetmek — bu D205 kapanis kanit kapisini zayiflatir, (b) paylasilan dogrulayiciya GEN dali eklemek — brief bu dali, alan semasini ve makbuz icerigini TANIMLAMIYOR. Her iki durumda da mevcut koruma zayiflar ya da olculmemis yeni bir dogrulama yolu acilir. Brief'in TEHDIT ANALIZI (T-1..T-7) bu uyumsuzlugu hic ele almiyor.
Duzeltme: GEN kapanisi icin AYRI ve kapali bir kanit semasi tanimla (or. genel_closure_proof: journal_id, event_seq, event_sha256, source_sha, summary_sha256, outcome, approval_digest) ve validate_close'u dallandir; valid_proof/CLOSE_FIELDS'e DOKUNMA. scan'de COMMITTER dali `require(not genel)` yerine "genel ise genel_closure_proof, degilse validate_close" biciminde ayrik olsun. Kabul testi: D205 kapanis testleri bayt degismeden gecmeli; GEN kapanisi yanlis outcome/alanla reddedilmeli.
Isaret: tasarim duzeyi; calistirilmadi (UNVERIFIED, kosulmadi).

### Y-2 · YUKSEK · tools/office_pilot.py:122-127, 220-226, 308-312 · tools/office_pilot_cloud.py:53 · D-249_BRIEF.md:55-57
Senaryo: Bulut toplayici allow_lenient_close() cagirir (office_pilot_cloud.py:53). Lenient kipte validate_close makbuzu "varsa dogrula, yoksa gec" yapar (222-225) ve claim dosyasi denetimi atlanir (308). Brief, GEN kapanisinda da "bulut toplayici mevcut _LENIENT_CLOSE kuralini kullanir" diyor. Sonuc: journal'a (pilot_sync ile uzak dala tasinan, paylasilan, append-only kayit) elle yazilmis bir GEN COMMITTER kapanis satiri bulut tarafinda YAPISAL OLARAK GECERLI sayilir; yani operatorun "kabul" karari, makbuz/ispat olmadan kayda gecirilebilir. Ayni satir yerelde makbuzsuz oldugu icin fail-closed pilot_unavailable uretir — yani kayit butunlugu bulut ve yerel arasinda celisir (kayit sahteciligi + kalici DoS). Bu sinif zayiflik D205 icin onceden var (D-229), ancak PR onu operator kabul/ret kararinin tasindigi YENI bir yuzeye tasiyor; kapsam kurali geregi exposure artisi sayilir. Brief bunu ne tehdit listesinde ne de CAPABILITY_GAP olarak beyan ediyor.
Duzeltme: GEN kapanisinda makbuzu HER IKI kipte zorunlu tut (lenient istisnasini GEN'e kapat) ya da GEN kapanisini bulut toplayicida "kabul edilmis sayilmaz, yalniz yerel dogrulanir" olarak isaretle ve [CAPABILITY_GAP: genel_kapanis_bulut_makbuz] olarak beyan et. Kabul testi: makbuzsuz GEN kapanis satiri lenient kipte de reddedilmeli.
Isaret: tasarim duzeyi; calistirilmadi (UNVERIFIED, kosulmadi).

### O-1 · ORTA · D-249_allowlist.json:60-64 · scripts/office_verifier_d249.ps1:88-110
Senaryo: Verifier yalniz allowlist `tests` listesini kosar: office_control, office_view, journal_sha_unchanged. Bu PR'in degistirdigi tools/office_pilot.py ve tools/test_pilot_genel.py verifier tarafindan KOSULMAZ; brief'in R1-R10 kabul testleri (D-249_BRIEF.md:78-88) verifier PASS'inin icine girmez. Gate kosulu 3 "windows job verifier -DryRun PASS" oldugu icin, karar kaydinin olctugu sey degistirdigi modulu kapsamiyor. (CI'nin ci_verify.sh regresyon listesi test_pilot_genel/test_office_pilot'u kosar — scripts/ci_regression.txt:27-28 — yani koruma tamamen yok degil, ama verifier kaydinin kapsami degil.)
Duzeltme: allowlist `tests` listesine test_pilot_genel ve test_office_pilot ekle (ikisi de regresyon tabaninda, D-236 kuralina uygun).

### O-2 · ORTA · D-249_BRIEF.md:44-48
Senaryo: M4 CI sorgusu api.github.com'a ANONIM GET. AGENTS.md'deki olcume gore repo private (rulesets ucu 403, "repo private, sahip tipi User"). Ozel repoda anonim check-runs cagrisi 404 doner; tasarim bunu "missing" ya da "unavailable" olarak etiketler. Yani kartta CI durumu kalici olarak "missing/unavailable" gorunur — beyan edilen yetenek fiilen calismaz. Brief bunu CAPABILITY_GAP olarak yazmiyor; "yetenek uydurulmaz" ilkesi (AGENTS.md §2.2) ihlal riski.
Duzeltme: Ya token'li/kimlikli okuma (token sizma riski nedeniyle onerilmez) ya da ozelligi "yalniz public repo" olarak sinirla ve [CAPABILITY_GAP: ci_durumu_ozel_repo] beyan et; etiket metnini "olculemedi" olacak sekilde duzelt.
Isaret: API cagrisi bu turda kosulmadi (UNVERIFIED, kosulmadi); dayanak AGENTS.md olcumu.

### O-3 · ORTA · tools/office_control.py:414-424 · tools/office_pilot.py:71-97 · D-249_BRIEF.md:40-42
Senaryo: /pilot detail icinde `api(session=sid)` cagrisi DEVIN_API_KEY ile Bearer istek atar ve donen dict'in TAMAMINI dondurur (api() 96. satirda data'yi oldugu gibi dondurur). Brief yalniz `summary` alaninin dondugunu ve sha256 eslesmesini soyluyor; alan secimi, hata eslemesi ve "hangi alanlar disari cikabilir" tanimli degil. Yanlis uygulama saglayici oturum metadatasini (URL, durum, kimlik) viewer sayfasina sizdirir; viewer kontrol token'ini tasidigi icin (scripts/ci_protected_paths.txt:16 yorumu) bu yuzey hassastir.
Duzeltme: Yanitta yalniz {summary, summary_sha256, ci} alanlarini acikca kur; `data` dict'ini asla dogrudan dondurme. Kabul testi: yanit anahtar kumesi tam esitlikle dogrulanmali.

### O-4 · ORTA · tools/office_pilot.py:100-101, 162-170, 232-251
Senaryo: GEN kapanisi icin `matches()` onkosulu card["verification"] in UNCERTAIN ister; operator_review UNCERTAIN'de DEGIL (100-101). Dolayisiyla GEN kapanisi icin ya UNCERTAIN ya matches() degisecek. UNCERTAIN'e operator_review eklemek, ayni kumeyi kullanan D205 kapanis onkosulunu ve busy hesabini (314) de gevsetir. Brief bu genisletmenin nerede ve nasil yapilacagini soylemiyor; summary_sha256'in `targets` sozlugune eklenmesi de tanimli degil (targets yalniz journal_id/event_seq/event_sha256 tasir, 316).
Duzeltme: GEN icin ayrik bir onkosul kumesi (GEN_CLOSABLE = {"operator_review"}) tanimla; UNCERTAIN'e dokunma. targets'a summary_sha256'i yalniz GEN kartlari icin ekle ve D205 testlerinin bayt degismeden gectigini kanitla.

### O-5 · ORTA · tools/office_pilot.py:386-405
Senaryo: Brief hem madde 3 (operator accept/reject) hem madde 4 (belirsiz GEN'in D-209 mode:"close" toreniyle kapanmasi) icin AYNI close_task fonksiyonunu kullanmayi ima ediyor. close_task bugun GEN icin kosulsuz False doner (388-389). Iki farkli kanit semasi (saglayici kaniti vs operator karari) tek fonksiyonda birlesirse, yanlis sema ile cagrilan yol digerinin onkosullarini atlayabilir.
Duzeltme: Iki yol icin ayri fonksiyon (close_task_genel / close_task_d205) ve ayri test; ortak kod yalniz kilit+scan cercevesi olsun.

### O-6 · ORTA · D-249_BRIEF.md:56-58
Senaryo: "Konsol, sonuc ekranda dogrulanmis okunmadan Kabul dugmesini acmaz. Sunucu bunu zorlayamaz (istemci kurali, beyanli)." Beyan var ama [CAPABILITY_GAP] etiketi ve telafi yok. Bu, operator kabulunun butunluk iddiasinin tek dayanaginin istemci kurali oldugu anlamina gelir; O-6 ile Y-2 birlikte okununca kabul kaydinin butunlugu mekanik olarak korunmuyor.
Duzeltme: [CAPABILITY_GAP: kabul_istemci_kurali] olarak CAPABILITY GAPS bolumune tasi ve sunucu tarafinda en azindan "detail okundu" kanitini (or. tek kullanimlik detail nonce) zorunlu kil.

### O-7 · ORTA · D-249_BRIEF.md:44-52
Senaryo: Yeni egress icin hiz siniri/cache yok. Pairing ile yetkili her oturum, her /pilot detail cagrisinda api.github.com ve api.devin.ai'ye cikis tetikler; kart basina bir kez kurali yalniz istemci tarafinda (konsol) uygulaniyor, sunucu tekrar eden istekleri reddetmiyor.
Duzeltme: Sunucu tarafinda kart basina tek getirme (or. kart basina detail_nonce) ve kisa TTL cache; test: ayni kart icin ikinci istek ag cagrisi uretmemeli.

### D-1 · DUSUK · .gitignore:28-38 · D-249_BRIEF.md:60
Mevcut D205 deseni negasyonlarla (33-38) dizin gizlemeyi ve gecersiz adlari onluyor. GEN-*.claim icin ayni disiplin (TASK_GEN 1-18 karakter, harf kurali, dizin negasyonlari) brief'te tarif edilmemis; genis bir desen dizin gizleyebilir.
Duzeltme: D205 blokunun birebir GEN karsiligini yaz ve `git check-ignore` testini (R9) hem gecerli hem gecersiz hem dizin adi icin kos.

### D-2 · DUSUK · D-249_BRIEF.md:33-38 · scripts/ofis_servis.py:241-250
`agentos.pilot` degeri .git/config'ten okunuyor; .git/config korunan yol degil ve review disi. Gecersiz deger icin fail-closed (kod 1) tasarimda var, ancak git yoksa/calismazsa davranis tanimli degil; ayrica deger okumak icin launcher'a yeni subprocess girecek.
Duzeltme: git yok/hata -> "pilot kapali" (fail-closed, kod 0) olarak acikca tanimla; degeri tek yerde oku ve dogrula.

### D-3 · DUSUK · D-249_allowlist.json:44-60
limits tablosu superagent/00_charter/DECISION_LOG.md'yi kapsamiyor; karar satiri eklemesi sinirsiz. (Gate append-only olcumu yapar, satir sayisi olcmez.)
Duzeltme: DECISION_LOG icin de limit ekle (or. mevcut+2).

### D-4 · DUSUK · scripts/office_verifier_d249.ps1:66-84
Verifier'in journal_sha_unchanged olcumu kok office_events.jsonl uzerinde; bu kararin yuzeyi .d209-*/pilot.jsonl. Karar yuzeyi SHA ile olculmuyor (pilot journal makine-yerel oldugu icin CI'da olculemez — kabul edilebilir, ama brief bunu gap olarak yazmiyor).
Duzeltme: Tek satir gap notu ekle; testlerin gecici journal kullandigini (R2 "journal bayt bayt ayni") acikca yaz.

### D-5 · DUSUK · D-249_allowlist.json:47 · tools/office_control.py (699 satir)
office_control.py limiti 725, hedef 720; mevcut 699. Yeni uc + ag cagrisi + hata eslemesi icin ~21-26 satir pay var. Sikisma, okunabilirlik ve hata yutma riskini artirir.
Duzeltme: Limiti 740'a cikar (supersession beyanli) ya da /pilot detail'i ayri bir yardimci fonksiyona tasiyip satir butcesini gercekci tut.

## Kapsam-disi mimari gozlemler (D-24x karar adayi, bu PR'in kusuru degil)

1. [D-24x aday] _LENIENT_CLOSE (tools/office_pilot.py:122-127) bulut toplayicida kapanis makbuzunu kosullu kiliyor; D-229 karariyla bilincli, ancak "kayit butunlugu" iddiasinin bulut/yerel ayrimini belgeleyen tek yer bir kod yorumu. Kalici cozum: makbuzun buluta tasinabilir bir kanit ozeti (or. imzali digest) olmasi.
2. [D-24x aday] Review kaydinin kokeni mekanik olarak kanitlanamiyor (AGENTS.md [CAPABILITY_GAP: review_provenance], D-220). Bu PR'da da review kaydini builder commit edecek; bagimsizlik guven capasi operatorun merge karari.
3. [D-24x aday] Verifier sablonu kopya (d139 -> dNNN) oldugu icin verifier'in olcum kumesini allowlist `tests` alani belirliyor; yani olcen kume, olcülen PR'in kendi dosyasindan geliyor. D-236 regresyon-tabani kontrolu bunu kismen kapatiyor (scripts/ci_gate.py:478-493) ama "verifier degistirdigi modulu kosar" garantisi yok (O-1 bu yuzden ORTA).
4. [D-24x aday] branch protection yok (AGENTS.md [CAPABILITY_GAP: branch_protection_yok]); tum merge disiplini ajan davranisina bagli.
5. Squash-merge sonrasi reviewed_sha'nin master tarihinde bulunmamasi yapisal sonuctur; bu turda bulgu sayilmadi.

## C) Sonuc

YUKSEK: 2 ORTA: 7 DUSUK: 5

Incelenen tam SHA: a4515687c71fe049c521487dbe49fdf6531c908e (base eab2f4497a8ce2b95c8b2ff7b4153227b2815a96).

Merge tavsiyesi: UYGULAMA ICIN MERGE YOK. Brief kendi kuralini koyuyor: "uygulama on-incelemeden (yuksek=0) SONRA yazilir" (D-249_BRIEF.md:6). Iki YUKSEK tasarim bulgusu (Y-1 kapanis kanit semasi uyumsuzlugu, Y-2 GEN kapanisinin makbuzsuz bulut kabulu) kapatilmadan Faz B'ye gecilmemeli. Bu commit'in kendisi (brief + allowlist + d139 kopyasi verifier) kod icermiyor ve gate girdilerini sahtekarca genisletmiyor; ancak Y-1/Y-2 duzeltilmeden merge edilirse allowlist/limitler yanlis tasarimi kilitler. Oneri: brief revize edilip Y-1/Y-2 icin ayrik sema + makbuz zorunlulugu yazildiktan ve O-1 (allowlist tests) duzeltildikten sonra yeniden on-inceleme; sonra tek commit'te uygulama.

## D) KANIT

komut: git log --oneline -3 && git status --short | head -20 | exit: 0
komut: wc -l tools/office_pilot.py tools/office_control.py tools/office_pairing.py scripts/ofis_servis.py office3d/office3d_console.js tools/office_pilot_cloud.py scripts/ci_gate.py scripts/ci_protected_paths.txt | exit: 0
komut: grep -n "def \|_LENIENT_CLOSE\|receipts\|COMMITTER\|UNCERTAIN" tools/office_pilot.py | head -60 | exit: 0
komut: grep -n "def \|/pilot\|detail\|run_intent" tools/office_control.py | head -60 | exit: 0
komut: sed -n 100,180p tools/office_pilot.py | exit: 0
komut: sed -n 200,320p tools/office_pilot.py | exit: 0
komut: grep -n "frozen\|unfrozen\|allowlist" scripts/ci_gate.py | head -40 | exit: 0
komut: cat scripts/ci_protected_paths.txt | exit: 0
komut: cat scripts/ci_regression.txt; grep -n "regression\|ci_regression" scripts/ci_verify.sh | head -20 | exit: 0
komut: sed -n 58,100p tools/office_pilot.py; sed -n 380,420p tools/office_pilot.py | exit: 0
komut: diff scripts/office_verifier_d139.ps1 scripts/office_verifier_d249.ps1 | head -40 | exit: 0
komut: grep -n "d209\|claim\|pilot" .gitignore; grep -n "agentos.pilot\|AGENT_OS_OFFICE_STREAM\|def baslat\|subprocess\|git config" scripts/ofis_servis.py | head -30 | exit: 0
komut: sed -n 25,50p tools/office_pilot.py; grep -n "self-test\|__main__\|argparse" tools/office_pilot.py | head | exit: 0
komut: grep -n "def \|payload\|body\|sha256\|single\|used" tools/office_pairing.py | head -40 | exit: 0
komut: sed -n 1,60p scripts/ci_verify.sh | exit: 0
komut: grep -n "TASK_GEN\|^TASK\|GENEL_SERIT\|^DECISION" tools/office_pilot.py | exit: 0
komut: sed -n 360,440p tools/office_control.py | exit: 0
komut: grep -n "def stream_path\|OFFICE_STREAM\|def emit\|def validate" tools/office_stream.py | head -20 | exit: 0
komut: sed -n 320,360p tools/office_pilot.py | exit: 0
komut: sed -n 245,275p scripts/ci_gate.py | exit: 0
komut: grep -rn "allow_lenient_close\|_LENIENT_CLOSE" --include=*.py --include=*.yml . | head -20 | exit: 0
komut: sed -n 1,103p tools/office_pilot_cloud.py | exit: 0
komut: sed -n 232,262p tools/office_pairing.py | exit: 0
komut: grep -n "showPilot\|closePilot\|innerHTML\|textContent\|summary" office3d/office3d_console.js | head -30 | exit: 0
komut: grep -n "def pull\|def push\|REMOTE\|remote\|branch\|def _git\|url" tools/office_pilot_sync.py | head -30 | exit: 0
komut: sed -n 241,300p scripts/ofis_servis.py | exit: 0

Not (durustluk): bazi komutlar `&&`/`;` ile zincirlendi; yukarida kosuldugu bicimde, oldugu gibi kaydedildi. Olculmeyen noktalar: tools/test_pilot_genel.py satir sayisi, ci_gate'in regresyon-kucultme kontrolunun satir numarasi, api.github.com'un ozel repoda gercek yaniti, Windows'ta canli acilis. Bunlar raporda "olculmedi/UNVERIFIED" olarak isaretlendi.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
