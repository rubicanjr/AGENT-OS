# D-236 BAGIMSIZ GUVENLIK REVIEW — 6a035f724b6847eaf73a49b251e4ddcc1ff5b1c6

## Gercek Durum (kanita bagli)

Kapsam `git diff --name-status origin/master...6a035f7` ile olculdu: yalniz iki YENI dosya —
`superagent/03_briefs/D-236_BRIEF.md` (A) ve `superagent/03_briefs/D-236_allowlist.json` (A).
Bu commit'te **uygulama kodu YOK**: `scripts/ci_gate.py` (895 satir) ve
`scripts/office_verifier_d139.ps1` (113 satir) degismemis; allowlist'te `unfrozen` olarak
BEYAN edilmis, henuz yazilmamis. Yani brief'in R1-R6 self-test iddialari bu SHA icin
UNVERIFIED'dir; inceleme "plan + on-yetkilendirilmis kapsam" uzerinedir.

Olculen mevcut durum (base = origin/master):
- `scripts/ci_gate.py` icinde `tests` anahtari HIC gecmiyor (`grep -n "tests" scripts/ci_gate.py` exit 1) → brief'in 1. gerekcesi (allowlist `tests` olculmuyor) DOGRU.
- `scripts/office_verifier_d139.ps1:64-79` test dongusu yalniz `tools\<ad>.py --self-test`, `cors_H18_H23`, `journal_sha_unchanged` destekliyor; `scripts/` altindaki bir modulu kosma yolu YOK (`$mod = 'tools\' + $t + '.py'`, satir 73).
- `scripts/ci_regression.txt` 27 satir, tamami `tools/` modulleri; `cors_H18_H23`/`journal_sha_unchanged` tabanda YOK (`grep -c` exit 1) → bu iki ozel ad "taban" kuralinin disinda kaliyor.
- Sablon pin kurali mevcut gate'te YOK; yalniz korunan-yol muafiyeti var (`ci_gate.py:459-460`): kararin kendi verifier'i BASE d139 sablonuyla bayt-esitse korunan sayilmiyor.
- `ci_verify.sh:37` her kosuda `scripts/ci_gate.py --self-test` kosuyor (ubuntu job) — yani yeni kurallarin tek olcumu PR'in KENDI yazdigi self-test blogu.
- `DECISION_LOG.md`'de D-235 ve D-236 satiri YOK (`grep -n "D-235\|D-236"` exit 1); D-235 yalniz D-236_BRIEF.md icinde aniliyor.
- `tools/test_ci_gate.py` / `scripts/test_ci_gate.py` mevcut degil (`ls` exit 2).
- Frozen modullerin self-test'leri calisiyor (`role_gate` 553 bayt cikti, `office_control` 2419 bayt) — yani "bos cikti" senaryosu bu modullerde bugun gerceklesmiyor, ancak sablon bunu genel olarak kontrol etmiyor.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Olcum aletinin kendini olcmesi (gate + sablon degisikligi) | `D-236_allowlist.json:3-4` (unfrozen), `:24` (`tests: []`), `office_verifier_d139.ps1:73` | Gate BASE'den kosar (beyanli gecikme); ubuntu job'u `ci_gate.py --self-test` kosar | Verifier `scripts/` modulunu olcemedigi icin D-236'in verify kaydi yalniz `journal_sha_unchanged` ile PASS olur; kapi kendini sertlestirirken sifir test kanitiyla merge edilebilir |
| Sablon pin kuralinin kendini muaf tutmasi | `D-236_BRIEF.md:19-22` (TASARIM 2) | `scripts/**` korunan yol → bagimsiz review kaydi | Sablonu degistiren her PR turev pinini atlar; kontrol kalici olarak delik, yalniz review disiplinine bagli |
| `tests`-in-regression kuralinin ozel adlari kirpmasi | `D-236_BRIEF.md:12-13`, `office_verifier_d139.ps1:66-70`, `ci_regression.txt` (27 satir) | Yok | Naif uygulama 35 mevcut allowlist'teki `cors_H18_H23`/`journal_sha_unchanged` girislerini gecersiz kilar → CORS testi allowlist'ten dusurulur (sessiz gate zayiflamasi) |
| Bos-cikti kontrolunun zayifligi | `D-236_BRIEF.md:23-25`, `office_verifier_d139.ps1:73-75` | exit kodu + cikti uzunlugu | Herhangi bir cikti + exit 0 PASS; `[OK]` deseni yok; `python` (PY degil) cagrisi |
| Negatif test harness'inin allowlist disinda olmasi | `D-236_BRIEF.md:44` (ARTEFAKT 3) vs `D-236_allowlist.json:3-12` | Gate `frozen_src_m` olcer | Yeni test dosyasi yazilirsa allowlist ihlali → FAIL; yazilmazsa T13 (negatif test sart) karsilanmaz |
| Gerekce dayanaginin repoda olmamasi | `D-236_BRIEF.md:4-8` (D-235 atiflari) | Yok | "D-235 r1 O-1 canli kanit" UNVERIFIED; kayit butunlugu zayif |
| Kullanici makinesinde kod | `office_verifier_d139.ps1:66-75` (python subprocess) | Yerel verifier yalniz `-DryRun`/kayit; ag yok | Yeni harness eklenirse subprocess yuzeyi buyur (bu commit'te yok) |
| Token/CORS/egress | Kapsamda degil (diff'te yok) | — | Yok |

## B) Bulgular

**Y-1 — YUKSEK — Olcum aleti kendini olcuyor: gate + sablon `tests: []` ile unfreeze**
Dosya:satir: `superagent/03_briefs/D-236_allowlist.json:3-4` ve `:24`; `scripts/office_verifier_d139.ps1:73`.
Senaryo: D-236 hem karar kapisini (`scripts/ci_gate.py`) hem de olcum aletini (`scripts/office_verifier_d139.ps1`) unfreeze ediyor, `tests` listesi bos. Verifier'in test kosucusu yalniz `tools\<ad>.py` cozebildigi icin `scripts/ci_gate.py --self-test` allowlist'e YAZILAMAZ — yani bu bir tercih degil, yapisal bir kor nokta. Sonuc: D-236'in `qa_reports/D-236-verify.jsonl` kaydi yalniz `journal_sha_unchanged` kontrolu ile PASS olur; yeni iki kural (tests-in-regression, sablon-pini) ve bos-cikti fail-closed davranisi verifier tarafindan HIC olculmez. Gate BASE surumuyle kostugu icin yeni kurallar da bu PR'da olculmez. Tek kanit, PR'in kendi yazdigi `ci_gate.py --self-test` blogudur (PR-kontrollu kod). Bu, "kapi atlatma" tanimina giren bir kendini-sertifikalandirma yoludur; brief'in SINIRLAR bolumu gecikmeyi beyan ediyor ama D-236'in KENDI degisikligi icin telafi uretmiyor.
Onerilen duzeltme: (a) verifier test kosucusuna `scripts/<ad>.py --self-test` cozumlemesi ekle ve allowlist `tests`'e `ci_gate` gibi bir giris koy (bu, ayni kararda sablon degisikligi gerektirir → sirali iki PR), ya da (b) gate/sablon degisikligini iki ayri karara bol: once yalniz `ci_gate.py` (verifier sablonu sabit kalir, `tests` dolu), sonra sablon. Her iki halde `tests: []` kabul edilmemeli.

**O-1 — ORTA — ARTEFAKT listesi allowlist ile celisiyor (negatif test harness'i)**
Dosya:satir: `D-236_BRIEF.md:44` ("tools/test_ci_gate.py ya da scripts/ altinda negatif test harness'i") vs `D-236_allowlist.json:3-12` (bu yol unfrozen'da YOK).
Senaryo: Builder brief'e uyup yeni test dosyasi yazarsa `frozen_src_m` ihlali → gate FAIL; yazmazsa T13'un istedigi negatif testler (R1-R6) hicbir yerde kosmaz. Iki secenek de brief'in kendi sartlariyla celisir. Ayrica `tools/test_ci_gate.py` mevcut degil (`ls` exit 2), yani "varsa mevcut doku" ifadesi bos.
Onerilen duzeltme: Testlerin nerede yasayacagini tek cumlede sabitle (ornek: yalniz `ci_gate.py --self-test` icine gomulu) ve ARTEFAKT 3'u kaldir; ya da harness yolunu allowlist `unfrozen`'a ekle.

**O-2 — ORTA — `tests`-in-regression kurali ozel test adlarini kiriyor**
Dosya:satir: `D-236_BRIEF.md:12-13`; `scripts/office_verifier_d139.ps1:66-70`; `scripts/ci_regression.txt` (27 satir).
Senaryo: `cors_H18_H23` ve `journal_sha_unchanged` verifier'in ozel adlari; tabanda YOK (`grep -c` exit 1) ama 35 mevcut allowlist bunlari kullaniyor (`grep -l | wc -l` = 35). Kural "her eleman ci_regression.txt'de bulunmali" seklinde naif uygulanirsa, CORS testini isteyen her yeni PR FAIL alir; builder cozum olarak CORS girisini allowlist'ten cikarir → CORS olcumu sessizce kaybolur (gate zayiflamasi).
Onerilen duzeltme: Kurala acik istisna yaz (`cors_H18_H23`, `journal_sha_unchanged` taban disi kabul) ve bunu R2/R6 negatif testleriyle olc.

**O-3 — ORTA — Sablon pin kuralinin kendini muaf tutmasi**
Dosya:satir: `D-236_BRIEF.md:19-22`.
Senaryo: "bu kararda yalniz sablon degisir, turev kontrolu sablon degismiyorsa uygulanir" cumlesi kalici bir kapi deligi tanimliyor: d139 sablonunu degistiren her PR, turev verifier pin kontrolunu kendisi icin devre disi birakir. Sablonu 1 satir degistirip (ornek: bos-cikti kontrolunu kaldirip) ayni PR'da turev verifier gonderen bir degisiklik, pin kontrolune hic carpmaz. Tek fren `scripts/**` korunan yol oldugu icin bagimsiz review kaydidir.
Onerilen duzeltme: Muafiyeti kaldir; sablon degisikligini ayri karara/PR'a tasi ve turev pinini HER PR'da uygula (sablon degisimi kendi PR'inda turevleri de guncellemek zorunda kalsin).

**D-1 — DUSUK — Bos-cikti kontrolu zayif ve `python` cagrisi tasinabilir degil**
Dosya:satir: `D-236_BRIEF.md:23-25`; `scripts/office_verifier_d139.ps1:73-75`.
Senaryo: "bosluk kontrolu yeterli" karari, cikti ureten ama hicbir sey olcmeyen bir self-test'i (ornek: yalniz `print("ok")`) PASS sayar; `[OK]` deseni bilincli olarak aranmiyor. Ayrica `python` (PY degil) cagrisi Windows'ta `py`/`python3` yoklugunda exit != 0 ile FAIL'e dusebilir (fail-closed, ama gurultulu). Bu davranis CALISTIRILMADI (UNVERIFIED (kosulmadi)) — yalniz statik okuma.
Onerilen duzeltme: En az bir "kontrol sayisi > 0" sinyali (ornek: cikti satir sayisi >= 1 VE `--self-test` cikisinda test adedi) iste; `python` yerine mevcut `$PY` degiskenini kullan.

**D-2 — DUSUK — Gerekce zinciri repoda dogrulanamiyor**
Dosya:satir: `D-236_BRIEF.md:4-8`; `DECISION_LOG.md` (D-235/D-236 satiri yok, grep exit 1).
Senaryo: Brief, D-235 review zincirine ve "r1 O-1 canli kanit"a dayaniyor; ancak D-235 ne DECISION_LOG'da ne briefs dizininde var (`ls | grep D-23[0-9]` → D-230..D-232, D-236). Gerekce UNVERIFIED; ileride "hangi ariza kapatildi" izlenemez.
Onerilen duzeltme: D-235 kapanis satirini (veya review kaydini) merge oncesi DECISION_LOG'a yaz; D-236 satirini kapanista ekle (allowlist `DECISION_LOG.md`'yi zaten unfreeze ediyor).

## C) Sonuc

`YUKSEK: 1 ORTA: 3 DUSUK: 2`

Incelenen tam SHA: `6a035f724b6847eaf73a49b251e4ddcc1ff5b1c6` (base `origin/master`, kapsam 2 dosya / +71 satir).

Merge tavsiyesi: **MERGE YOK** (AGENTS.md §1b: YUKSEK bulgu → merge yok). Bu commit yalniz brief+allowlist olsa da, allowlist'in onayladigi kapsam (`ci_gate.py` + `office_verifier_d139.ps1` birlikte, `tests: []`) Y-1'i dogrudan mumkun kiliyor; allowlist bu haliyle onaylanirsa sonraki builder commit'i sifir test kanitiyla kapiyi sertlestirebilir. Oneri: Y-1 ve O-1 allowlist duzeltmesiyle (tests dolu + harness yolu ya da iki PR'a bolme), O-2/O-3 brief metin duzeltmesiyle kapatilsin; sonra yeniden bagimsiz review.

## D) KANIT

komut: git log --oneline -3 6a035f724b6847eaf73a49b251e4ddcc1ff5b1c6 | exit: 0
komut: git diff --name-status origin/master...6a035f724b6847eaf73a49b251e4ddcc1ff5b1c6 | exit: 0
komut: grep -n "tests" scripts/ci_gate.py | exit: 1
komut: wc -l scripts/ci_gate.py scripts/office_verifier_d139.ps1 scripts/ci_regression.txt | exit: 0
komut: grep -n "tests\|allowlist\|Allowlist" scripts/office_verifier_d139.ps1 | exit: 0
komut: cat scripts/ci_protected_paths.txt | exit: 0
komut: grep -n "office_verifier\|verifier\|d139" scripts/ci_gate.py | exit: 0
komut: sed -n '55,95p' scripts/office_verifier_d139.ps1 | exit: 0
komut: grep -n "ci_gate\|self-test" scripts/ci_verify.sh | exit: 0
komut: grep -n "D-235\|D-236" superagent/00_charter/DECISION_LOG.md | exit: 1
komut: grep -n "workflow\|\.github\|unfrozen\|limits\|frozen" scripts/ci_gate.py | head -50 | exit: 0
komut: cat superagent/00_charter/REVIEWER_REGISTRY.json | exit: 0
komut: sed -n '240,262p' scripts/ci_gate.py | exit: 0
komut: sed -n '425,440p' scripts/ci_gate.py | exit: 0
komut: ls tools/test_ci_gate.py scripts/test_ci_gate.py | exit: 2
komut: cat scripts/ci_regression.txt | exit: 0
komut: ls superagent/03_briefs/ | grep -E "D-23[0-9]" | exit: 0
komut: grep -n "D-23" superagent/00_charter/DECISION_LOG.md | exit: 0
komut: sed -n '448,470p' scripts/ci_gate.py | exit: 0
komut: grep -rn "D-235" --include=*.md --include=*.json --include=*.py . | head -20 | exit: 0
komut: python3 tools/role_gate.py --self-test | wc -c | exit: 0
komut: python3 tools/office_control.py --self-test | wc -c | exit: 0
komut: grep -l "cors_H18_H23\|journal_sha_unchanged" superagent/03_briefs/*allowlist.json | wc -l | exit: 0
komut: grep -c "cors_H18_H23\|journal_sha_unchanged" scripts/ci_regression.txt | exit: 1
