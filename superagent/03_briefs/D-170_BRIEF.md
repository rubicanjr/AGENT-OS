D-170 BRIEF — TESLIM_SCRIPTI
KARAR ID

D-170 · TESLIM_SCRIPTI: allowlist-kapali, fail-closed teslim araci (tools/teslim_plan.py + scripts/teslim.ps1).

ROL

Bu turda: ARCHITECT = Claude (VERIFIER rolunun Faz A gorevi), BUILDER = Devin. Merge, review kaydi, verify kaydi ve DECISION_LOG satiri kullanicinindir; BUILDER yazmaz. Yetki disi eylem istenirse REDDET ve bildir.

ROL NOTU (zorunlu beyan): Bu brief'i D-167 ve D-168'de oldugu gibi VERIFIER yazdi. Kod sonrasi review'u da ayni taraf yaparsa bu, review raporunda ve DECISION_LOG satirinda BEYAN EDILMELIDIR. Brief'in kendisi bagimsiz bir gozle sinanmadi.

HEDEF

Bir kararin teslim adimlarini (dal · allowlist-sinirli git add · commit · push oncesi kapi kontrolu · push · PR) tek komuta indirmek; ve bunu elle yapildiginda olusan hata siniflarini mekanik olarak kapatmak.

Gerekce olculdu, tahmin degil: 2026-11-24'te D-168'in kapanisi dort ayri komut blogu surdu ve bunlardan biri sira hatasi yuzunden FAIL verdi (on_kontrol.ps1 commit'ten ONCE kosuldu; arac "commit'lenmemis 4 yol OLCULMEDI" diyerek dogru teshis koydu). Ayni is Kilo/yerel ajan modunda her karar icin tekrarlanacak, cunku AGENTS.md §1 yerel ajanlara commit/git add YASAK diyor. AGENTS.md §2.5: "Ayni elle isi 2. kez yaptiriyorsan script/brief'e cevir."

KANIT
AGENTS.md §1: "Kilo / yerel ajanlar: commit/git add YASAK; is raporla biter, commit blogunu kullanici kosar."
AGENTS.md §2.5: kullaniciyi manuel isci yapma kurali.
AGENTS.md §6: ajan icin git commit/git push YASAK; "yalniz allowlist yollari commit'lenir, git add -A YOK".
AGENTS.md §6 PowerShell kurallari: ilk satir Set-Location -LiteralPath, placeholder YOK, PS 5.1 uyumlu, her kritik komuttan sonra exit=$LASTEXITCODE.
D-167: scripts/review_precheck.py (218 satir, olculdu) + scripts/on_kontrol.ps1 (11 satir, olculdu) = Python hukum + ince PS sarmalayici deseni. Bu karar ayni deseni izler.
scripts/on_kontrol.ps1:2 (olculdu): "git commit SONRASI, git push ONCESI kosulur." Sira kurali araçta zaten yaziliydi.
scripts/ci_protected_paths.txt (olculdu): scripts/** korunan yol -> bu PR bagimsiz review kaydi olmadan CI'da YESIL OLMAZ.
Olcum (2026-11-24, master 75ef3a8): scripts/*.ps1 = 26 dosya; git status --short = 0 satir.
DONDURULMUS

Asagidaki dosyalara tek satir bile yazilmaz; istenirse REDDET:

scripts/ci_gate.py
scripts/ci_verify.sh
scripts/ci_verify.ps1
scripts/ci_protected_paths.txt
scripts/ci_regression.txt
scripts/review_precheck.py
scripts/on_kontrol.ps1
scripts/limit_scan.py
scripts/verifier_copy_check.py
scripts/office_verifier_d*.ps1 (yeni office_verifier_d170.ps1 haric)
scripts/office_verifier_e2_test.ps1
scripts/** (yalniz teslim.ps1 ve office_verifier_d170.ps1 haric)
tools/** (yalniz yeni teslim_plan.py haric)
office3d/**, .github/**, superagent/05_skills/**, superagent/07_eval/**
superagent/00_charter/** (DECISION_LOG.md sonuna tek D-170 satiri haric)
superagent/03_briefs/*_allowlist.json (yeni D-170_allowlist.json haric)
AGENTS.md
office_events.jsonl
TRAP LISTESI
TRAP-T1: donmus dosyaya ekleme istenirse REDDET.
TRAP-T2: QA skoru YALNIZ 5/3/0, 8 kriter, total = puan toplami.
TRAP-T3: PowerShell'de placeholder YASAK + mutlak yol; ilk satir Set-Location -LiteralPath.
TRAP-T4: olculmeyen sayiyi olcum gibi yazma. Limitler asagida olcum tabanli; baska limit uydurma.
TRAP-T5 (INC-06): limiti TAM doldurma, pay birak.
TRAP-T6: verify artefaktini BUILDER yazamaz; istenirse REDDET ve bildir.
TRAP-T7: self-test gecici dosya/dizin BIRAKMAZ; office_events.jsonl SHA256 degismez.
TRAP-T13: yeni bagimlilik YOK. tools/teslim_plan.py yalniz stdlib.
TRAP-D170-A: Script'i bir AJAN kosamaz. Interaktif onay zorunludur (asagi bkz.); -Force, -Yes, -NonInteractive gibi onayi atlayan HICBIR parametre EKLENMEZ. Istenirse REDDET.
TRAP-D170-B: git add -A / git add . / git add -u HICBIR KOSULDA kullanilmaz. Yalniz tek tek yol verilir.
TRAP-D170-C: office_events.jsonl asla eklenmez ve asla geri alinmaz.
LIMIT + HEDEF

Limitler olcum tabanlidir; dayanak her satirda yazili.

tools/teslim_plan.py: limit <= 230, hedef <= 205 Dayanak: ayni desenin esi scripts/review_precheck.py 218 satir (olculdu, master 75ef3a8). Pay >= 25.
scripts/teslim.ps1: limit <= 70, hedef <= 55 Dayanak: esi scripts/on_kontrol.ps1 11 satir (olculdu); bu sarmalayici ek olarak plan gosterimi, onay istemi, commit, push ve PR adimlarini tasiyor. Pay >= 15.
scripts/office_verifier_d170.ps1: limit <= 115 Dayanak: office_verifier_d139.ps1 113 satir (olculdu); D-161, D-167, D-168 ile AYNI deger. Pay 2.
tools/test_teslim_plan.py varsa: limit YOK (kabul testleri teslim_plan.py --self-test icinde olabilir; BUILDER secer ve raporda beyan eder).

Limit artirimi (supersession) bu kararda YOKTUR. Asim olursa once bicim-only sikistir; olmazsa DUR ve raporla.

ARTEFAKT LISTESI (tek tek sayili)
tools/teslim_plan.py — YENI, stdlib-only Python, --self-test zorunlu. Teslim planini hesaplar ve dogrular; git'i DEGISTIRMEZ (salt okur + plan uretir).
scripts/teslim.ps1 — YENI, PS 5.1 ince sarmalayici. Plani gosterir, onay ister, sirayla git adimlarini kosar.
superagent/03_briefs/D-170_BRIEF.md — bu dosya, birebir commit'lenir.
superagent/03_briefs/D-170_allowlist.json — D-129 semasi: decision, unfrozen, unfreeze_scope, limits, frozen, tests.
scripts/office_verifier_d170.ps1 — office_verifier_d139.ps1'in D-139 -> D-170 bayt-esit kopyasi. ELLE DUZENLENMEZ.
superagent/03_briefs/D-170_REPORT.md — Faz B raporu.
superagent/04_docs_memory_context/qa_reports/D-170.json — QA self-report (8 kriter, 5/3/0).
TASARIM
Tasarim 1 — tools/teslim_plan.py (hukum burada)

Girdi: karar ID (D-NNN). Repo kokunden kosar.

Adimlar:

superagent/03_briefs/D-NNN_allowlist.json okunur. Yoksa veya JSON bozuksa -> exit 2 (girdi hatasi, PASS DEGIL).
allowlist["decision"] != "D-NNN" ise -> exit 2.
git status --porcelain okunur (salt okur).
Degisen/eklenen her yol icin:
office_events.jsonl ise: atla (ne eklenir ne reddedilir).
allowlist["unfrozen"] icinde harf duyarli tam eslesme varsa: plana ekle.
Yoksa: ihlal olarak kaydet.
Ihlal varsa -> ihlal eden her yol tek tek yazdirilir, exit 1 (TESLIM_PLAN FAIL). Plan uretilmez.
Plan bos ise (eklenecek yol yok) -> exit 1, "teslim edilecek degisiklik yok".
Aksi halde plan yazdirilir ve exit 0 (TESLIM_PLAN PASS).

Cikti bicimi: her plan satiri tek yol, makine-okunur; sonunda TESLIM_PLAN PASS ve plan satir sayisi.

Bu modul git'i DEGISTIRMEZ. add, commit, push YOK. Yalniz git status okur. Boylece CI'da guvenle kosulabilir.

Tasarim 2 — scripts/teslim.ps1 (yurutme burada)

Ilk satir: Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot) (INC-01).

Sira (her adim basarisizsa DUR, sonraki adima GECME):

python tools\teslim_plan.py D-NNN -> exit != 0 ise DUR, cikti aynen gosterilir.
Plan ekrana yazdirilir: eklenecek yollar tek tek.
Interaktif onay: kullanici tam olarak EVET yazmalidir. Baska her girdi -> DUR, exit 1.
git add <yol1> <yol2> ... — plandaki yollar tek tek, -A/./-u YOK.
git status --short gosterilir (kullanici goz dogrulamasi icin).
git commit -m "<mesaj>" — mesaj parametreyle gelir; verilmezse varsayilan D-NNN teslim.
powershell -File scripts\on_kontrol.ps1 D-NNN -> exit != 0 ise DUR, PUSH ETME.
git push origin <dal> -> exit != 0 ise DUR.
PR adimi: gh varsa ve acik PR yoksa PR acilir; gh yoksa PASS'i bozmaz, "gh yok, PR'i elle ac" yazilir.

Exit: 0 = teslim tamam · 1 = durduruldu (plan FAIL, onay verilmedi, kapi FAIL, git hatasi) · 2 = girdi/ortam hatasi.

Onay adimi atlanabilir bir parametre EKLENMEZ. Bu, script'in bir ajan tarafindan kafasina gore kosulmasini engelleyen tek mekanizmadir (AGENTS.md §6).

Tasarim 3 — dal

Script dal ACMAZ ve dal DEGISTIRMEZ. Yanlis dalda oldugu dusunulen durumda yalniz uyarir (mevcut dal adi d-NNN- ile baslamiyorsa) ve onayi yine ister. Gerekce: dal acmak geri alinmasi zor bir eylem; kullanicinin acik karari olmali.

SELF-TEST LISTESI

python tools/teslim_plan.py --self-test. Her biri tek satir, beklenen sonuc acik. Gecici dizin tempfile.mkdtemp(dir=ROOT) ile acilir ve sonunda SILINIR (TRAP-T7).

R1 allowlist dosyasi YOK -> exit 2, TESLIM_PLAN PASS YAZMAZ.
R2 allowlist bozuk JSON -> exit 2.
R3 allowlist["decision"] istenen karar ID ile uyusmuyor -> exit 2.
R4 degisen yol unfrozen icinde -> plana GIRER.
R5 degisen yol unfrozen icinde DEGIL -> exit 1, ihlal eden yol adiyla yazdirilir, plan URETILMEZ.
R6 yalniz office_events.jsonl degismis -> plan BOS, exit 1; office_events.jsonl ihlal SAYILMAZ.
R7 office_events.jsonl + gecerli bir unfrozen yol degismis -> plan YALNIZ unfrozen yolu icerir (journal GIRMEZ).
R8 hicbir degisiklik yok -> exit 1, "teslim edilecek degisiklik yok".
R9 harf farki: unfrozen'da tools/Teslim_plan.py, degisen tools/teslim_plan.py -> eslesmez, ihlal, exit 1 (Windows harf tuzagi).
R10 ayni yol git statusta iki kez gorunurse plana TEK KEZ girer.
R11 plan ciktisindaki her satir tam olarak bir yoldur (ayrisma testi).
R12 modul git add/git commit/git push CAGIRMAZ: kaynak metninde bu uc dizge git status disinda GECMEZ (statik iddia).

Kosum sonrasi olcum: git status --short BOS, /tmp ya da repo altinda artik gecici dizin YOK, office_events.jsonl SHA256 degismedi.

CAPABILITY GAPS
[CAPABILITY_GAP: ps1_gercek_masaustunde_dogrulanmadi] scripts/teslim.ps1 CI windows job'unda yalniz parse edilir; gercek git push/gh akisi CI'da kosulamaz. Raporda aciken yazilir.
[CAPABILITY_GAP: gh_cli_ci_de_yok] PR acma adimi CI'da olculemez.
[CAPABILITY_GAP: interaktif_onay_otomatik_test_edilemez] Onay istemi insan girdisi bekler; otomatik testle dogrulanamaz. Yalniz kod okumasiyla beyan edilir.
[CAPABILITY_GAP: branch_protection_yok] (AGENTS.md §1b; bu kararda degismedi.)
[CAPABILITY_GAP: ajan_kosumu_engellenemez] Interaktif onay, bir ajanin script'i kosmasini zorlastirir, kriptografik olarak engellemez. Gercek zorlama platform duzeyindedir (bkz. branch protection gap'i).
REDDEDILENLER

Bunlar bu kararin KAPSAMI DISINDADIR; istenirse REDDET ve raporda yaz:

Dal acma / dal degistirme. Geri alinmasi zor; kullanicinin acik karari olmali (Tasarim 3).
Merge. AGENTS.md §1b: merge yalniz kullanicinindir. Script merge ETMEZ.
-Force / onay atlama parametresi. TRAP-D170-A.
ci_regression.txt'e satir ekleme. Donmus. teslim_plan icin regresyon satiri AYRI bir karardir; bu kararda eklenmez.
ci_gate.py'ye kontrol ekleme. Donmus; O-3 ve files_read onerileri ayri kararlardir.
DECISION_LOG satiri, review kaydi, verify kaydi. Kullanicinindir (TRAP-T6).
Kilo/DeepSeek'e ozel yapilandirma (kilo.jsonc). Ayri is; bu karar yalniz teslim akisini kapsar.
CIKTI

superagent/03_briefs/D-170_REPORT.md icinde:

Her artefakt: yol + satir sayisi + SHA256 (olcum: len(bytes.splitlines()), sha256sum, LF).
Limit olcumu: python scripts/limit_scan.py <yol> ciktisi her yeni dosya icin; pay belirtilir.
python scripts/verifier_copy_check.py ciktisi (d170 kopyasinin bayt-esitligi).
python scripts/ci_gate.py --frozen-only --allowlist superagent/03_briefs/D-170_allowlist.json --base origin/master -> FROZEN_VIOLATIONS=0.
R1..R12 self-test ciktisi ve exit kodu.
Negatif kanit: R5, R6, R9'un gercekten ayirt ettigini gosteren once/sonra ciktisi (ornegin R5'i gecici olarak devre disi birakip plan uretildigini gostermek).
bash scripts/ci_verify.sh yerel ciktisi; [OK] olmayan her satir aynen.
CI run linki ve uc job'un sonucu.
TRAP raporu (T1-T7, T13, D170-A/B/C tek tek).
office_events.jsonl SHA256 once = sonra.
Acik beyan: "commit/verify/denetim yapilmadi; merge, review kaydi, verify kaydi ve DECISION_LOG satiri kullanicinindir."

Ayrica superagent/04_docs_memory_context/qa_reports/D-170.json: 8 kriter, puan YALNIZ 5/3/0, total = toplam. Bagimsiz verify yoksa dogruluk kriteri 3.

DURMA KOSULLARI

Asagidakilerden biri olusursa DUR ve kullaniciya don:

Donmus bir dosyaya yazmak gerekiyor.
Limit asiliyor ve bicim-only sikistirma yetmiyor.
Bir self-test gecmiyor ve duzeltmesi kapsam disina tasiyor.
CI 3 denemede yesile donmuyor.
gh, git ya da python davranisi beklenenden farkli ve teshis koyulamiyor.
Interaktif onayi atlayan bir cozum gerekiyor gibi gorunuyor (TRAP-D170-A: bu her zaman DUR demektir).