## Gercek Durum (kanita bagli)

Incelenen tam SHA: `66ca9285fd0ca0f770d5689d0e080159490c8a5a` (HEAD). Base: `8e057f2037d9f47bd34fb3392750b320a7608191` (istenen base) — ancak base'in kendisi de bu PR zincirinin parcasi (`3bfaca5` -> `8e057f2` -> `66ca928`), yani `8e057f2...HEAD` deltasi yalnizca KAPANIS commit'ini olcer. PR'in tamami `origin/master...HEAD` = 14 dosya, 626 ekleme / 9 silme.

Olculen gercekler (iddia degil, komut ciktisi):
- `8e057f2..HEAD` deltasi 7 dosya: `DECISION_LOG.md` (M), `D-250_BRIEF.md` (M), `D-250_INDEPENDENT_REVIEW.md` (A), `D-250_PRE_REVIEW.md` (A), `D-250_REPORT.md` (A), `qa_reports/D-250-review.json` (A), `qa_reports/D-250.json` (A).
- `scripts/ci_gate.py:211` kapanis kumesi = `{D-NNN_REPORT.md, D-NNN_INDEPENDENT_REVIEW.md, qa/D-NNN.json, qa/D-NNN-verify.jsonl, qa/D-NNN-review.json, DECISION_LOG.md}`. **`D-250_BRIEF.md` ve `D-250_PRE_REVIEW.md` bu kumede YOK.**
- `scripts/ci_gate.py:265-277` (`contributed`) + `:416-417`: review'dan (`reviewed_sha`) sonra kapanis yolu olmayan her degisiklik DELTA REVIEW ihlalidir. Review kaydi `reviewed_sha = 8e057f2` diyor; HEAD'de BRIEF.md degismis ve PRE_REVIEW.md eklenmis -> **kapi bu PR'i DELTA REVIEW ile FAIL verir** (fail-closed, atlatma degil).
- `D-250-review.json:12` (`not` alani) "windows CI run URL raporda" diyor; `D-250_REPORT.md:22` ise "windows job run URL: (CI tamamlaninca eklenecek)" — yani review kaydinin KENDI blokaj kosulu (1) kapatilmamis.
- `report_sha256` dogrulandi: `98192c4266f17390cf53592c9c687961522090d364d143fa32b5fab5588ca590` = `sha256sum D-250_INDEPENDENT_REVIEW.md` (bayt-esit).
- `reviewer=deepseek` `REVIEWER_REGISTRY.json:6` icinde `kritik: true`, `url_tipi: bos_ya_da_https`; `session_url` https -> desen uyumlu. `reviewer != builder` (deepseek vs devin) saglaniyor.
- Limitler: `office_control.py` 735/760, `office_pilot.py` 743/750, `office3d_console.js` 583/590, `test_pilot_genel.py` 569/580 — hepsi sinir icinde. `test_pilot_genel` gercek test sayisi 42, `ci_regression.txt:27` asgarisi 42 (siki yonde, kucultme yok).
- `win_acl_verify_many` (`tools/office_control.py:86-104`) kural metni `_win_acl_verify` (`:79-85`) ile ayni: `AreAccessRulesProtected`, `r.Count -eq 1`, SID esitligi, `FullControl`, `Allow`, `-not IsInherited`; `owner=True` ek sargisi `GetOwner` karsilastirmasi. Yollar stdin JSON (`:102`), script metnine gomulmuyor, `-LiteralPath` (wildcard kapali), `-NoProfile -NonInteractive`, timeout 15, `except (OSError, SubprocessError) -> False`.
- `receipts()` (`tools/office_pilot.py:182-231`) Windows'ta tek toplu cagri (`:199` erken donus, `:225` icerik oncesi), `owner=True` her iki yerde; icerik dogrulamasi (`:227`) ve `regular()` (`:139-142`, reparse/nlink) korunuyor; Linux dali bayt-esit.
- Konsol: `office3d/office3d_console.js:322` `AbortSignal.timeout(10000)` (D-250 yorumuyla), diger timeout'lar degismemis.
- `scripts/office_verifier_d250.ps1` = d249 kopyasi, fark 2 satir (baslik + `$did`); `:10` `github-actions` etiketini reddediyor (yerel sahte PASS kaydi yolu kapali).

Kapi atlatma, yetki yukseltme, gizli deger sizmasi veya kullanici makinesinde istenmeyen kod kaniti BULUNMADI. Iki ORTA bulgu kayit butunlugu sinifindadir ve ikisi de fail-closed yonde kalir.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma / fail-open | `tools/office_control.py:100-104` | `returncode==0` sarti; `OSError`/`SubprocessError` -> False; bos liste surecssiz True; `$ErrorActionPreference='Stop'` | `runner` beklenmedik istisna atarsa istisna yukari firlar (sessiz gecis yok, yon fail-closed) — D-1 |
| Kapinin girdilerini PR yaziyor | `scripts/ci_regression.txt:27` | asgari sayi yalniz ARTAR (37->42), silme yok; kapi listeyi BASE'den okur | Degisiklik yonu guvenli; sayi = gercek test sayisi (42) |
| Donmus dosya gizli degisimi | `8e057f2..HEAD` name-status | rename/silme yok; `--no-renames`, harf duyarli; journal degismedi | `tools/office_control.py` korunan yol -> review kaydi sart; kayit VAR ama gecersiz (O-1) |
| Kullanici makinesinde kod | `tools/office_control.py:93-102` | Yollar stdin JSON (script metnine gomulmez), `-LiteralPath`, `-NoProfile -NonInteractive`, timeout 15 | Yeni egress/token yuzeyi yok; `runner` parametresi yalniz test seam'i |
| Kayit butunlugu (review kaydi) | `qa_reports/D-250-review.json:5,12` | `report_sha256` bayt-esit, `reviewed_sha` ata, `reviewer != builder`, defter deseni | Review sonrasi kapanis-disi degisiklik -> kapi DELTA REVIEW FAIL (O-1); kaydin kendi kosulu kapatilmamis (O-2) |
| ACL dogrulama zayiflamasi | `tools/office_pilot.py:199,225` | Her taramada dogrulama surer (onbellek yok), icerik dogrulamadan okunmaz, `regular()` korunur | Toplu/tekli esdegerligi Linux CI'da olculmuyor (yalniz windows job + kullanici makinesi) |
| Path enjeksiyonu | `tools/office_control.py:102` | JSON stdin + `-LiteralPath`; test `test_pilot_genel.py:513-515` script'te yol olmadigini olcer | Yok |
| Anim/determinizm | — | Bu deltada anim/pozisyon kodu yok | Uygulanamaz |

## B) Bulgular

**O-1 · ORTA · `superagent/03_briefs/D-250_BRIEF.md:21` + `superagent/03_briefs/D-250_PRE_REVIEW.md:1` (kapi: `scripts/ci_gate.py:211,265-277,416-417`)**
Senaryo: Review kaydi `reviewed_sha = 8e057f2` diyor, fakat kapanis commit'i (`66ca928`) review sonrasi IKI kapanis-disi degisiklik getiriyor: BRIEF.md TASARIM maddesi 1 duzeltmesi (D-250-1) ve yeni `D-250_PRE_REVIEW.md`. `closing()` kumesi bunlari icermez; `contributed()` bu yollari ihlal olarak dondurur -> `gate` job'u "review'dan sonra yalniz kapanis yollari degisti" kontrolunde FAIL verir. Yani review kaydi bu agac icin GECERSIZDIR; PR bu haliyle yesil olamaz. Yon fail-closed oldugu icin kapi atlatma degil, kayit butunlugu kusuru.
Durum: UNVERIFIED (kosulmadi — `ci_gate.py` bu turda kosulmadi; cikarim `closing()`/`contributed()` kodu ve name-status'tan).
Onerilen duzeltme: (a) BRIEF.md duzeltmesi ve PRE_REVIEW.md review ONCESINE tasinsin (reviewed_sha son hali kapsasin), ya da (b) `closing()` kumesine `D-NNN_BRIEF.md`/`D-NNN_PRE_REVIEW.md` eklenmesi AYRI bir kararla degerlendirilsin (bu, kapanis yuzeyini genisletir — dikkatli yapilmali), ya da (c) kapanis commit'inde bu iki dosya geri alinip duzeltme bir sonraki tura birakilsin. En guvenlisi (a).

**O-2 · ORTA · `superagent/04_docs_memory_context/qa_reports/D-250-review.json:12` vs `superagent/03_briefs/D-250_REPORT.md:22`**
Senaryo: Review kaydinin `not` alani "O-250-1 kapanisi: ... + windows CI run URL raporda" diyor; `D-250_INDEPENDENT_REVIEW.md:56` ise merge icin "(1) windows job'unda `test_r13_gercek_esdegerlik` PASS + run URL'si raporda" sartini koyuyor. Raporda bu URL yok: `D-250_REPORT.md:22` "windows job run URL: (CI tamamlaninca eklenecek)". Yani review kaydi, kendi blokaj kosulu kapatilmadan "kapanis" olarak sunuluyor; `DECISION_LOG.md` D-250 satiri da "gercek Windows dogrulamasi kullanici makinesinde ... 0,56 sn" diyerek CI kanitini kullanici makinesi olcumuyle ikame ediyor. Bu, beyan-edilen-ile-artefakt uyusmazligidir (kayit butunlugu), guvenlik degismezi ihlali degil.
Durum: UNVERIFIED (kosulmadi — Windows CI bu turda kosulmadi; R13 `tools/test_pilot_genel.py:549-556` `os.name != "nt"` iken hicbir sey olcmuyor).
Onerilen duzeltme: Ya windows job run URL'si + `test_r13_gercek_esdegerlik` PASS satiri rapora eklenip review kaydi yenilensin, ya da review kaydinin `not` alanindan "windows CI run URL raporda" ifadesi cikarilip kosul ACIK olarak beyan edilsin (fail-closed: kosul acikken kayit "kapanis" sayilmamali).

**D-1 · DUSUK · `tools/office_control.py:89,103`**
Senaryo: Docstring "Hata/zaman asimi/parse bozuklugu -> False (fail-closed)" diyor, ancak `except` yalniz `(OSError, subprocess.SubprocessError)`. `runner` beklenmedik bir istisna atarsa (or. `ValueError`) fonksiyon False degil istisna uretir. Guvenlik yonu hala fail-closed (cagiran `require` ile duser), fakat iddia koddan genis.
Durum: UNVERIFIED (kosulmadi).
Onerilen duzeltme: Docstring daraltilsin ("surec hatalari ve zaman asimi -> False"); genis `except Exception` yeni sessizlik yuzeyi acar, tercih edilmemeli.

**D-2 · DUSUK · `tools/office_control.py:86`**
Senaryo: `runner=subprocess.run` varsayilani tanim aninda baglaniyor; `subprocess.run` monkeypatch'i bu varsayilani etkilemez. Test edilebilirlik notu; guvenlik etkisi yok (testler `runner`i acikca geciriyor, `test_pilot_genel.py:503-521`).
Durum: UNVERIFIED (kosulmadi).
Onerilen duzeltme: `runner=None` + govdede `runner = runner or subprocess.run` deseni.

**D-3 · DUSUK · `superagent/00_charter/DECISION_LOG.md` D-250 satiri**
Senaryo: Satir "gercek Windows dogrulamasi kullanici makinesinde: pozitif/negatif/karisik/bos/yok senaryolari dogru, 0,56 sn" ve "test_pilot_genel 42/42, test_office_pilot 42/42, office_control 62/62" diyor; bu olcumlerin komut ciktisi repoda yok (yalniz `D-250_REPORT.md` anlatisi). Sayilar benim olcumumle celismiyor (test sayisi 42 dogrulandi) ama 62/62 ve 42/42 kosulmadi.
Durum: UNVERIFIED (kosulmadi).
Onerilen duzeltme: Kapanis satirina olcum kaynagi (CI run URL / komut) eklensin; kullanici makinesi olcumleri `[ESTIMATED]`/kaynak etiketiyle ayrilsin.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari, PR bulgusu degil)

1. **Review kaydinin kokeni mekanik kanitlanamaz** (`[CAPABILITY_GAP: review_provenance]`, D-220). Allowlist `D-250-review.json` ve `D-250_INDEPENDENT_REVIEW.md`'i `unfrozen` yaparak kaydin BUILDER tarafindan yazilmasina izin veriyor; kapi yalniz `reviewer != builder` + `report_sha256` + `reviewed_sha` ataligini olcer. Pre-existing; bu PR exposure'i artirmiyor. -> D-24x aday: review kaydinin CI tarafindan uretilmesi (`--emit-record` deseninin review'a uygulanmasi).
2. **Allowlist'i PR'in kendisi yazar.** `unfrozen` kumesi PR beyanidir; kapi "degisen her yol unfrozen'da mi" olcer, "unfrozen listesi mesru mu" olcmez. Pre-existing, bu PR'da genisleme yok. -> D-24x aday: `unfrozen` icin operator onayi ya da kategori tavani.
3. **Kapanis yolu kumesi dar** (`ci_gate.py:211`): `BRIEF.md`/`PRE_REVIEW.md` kapanis sayilmadigi icin review sonrasi dokuman duzeltmesi DELTA REVIEW tetikliyor (O-1'in kok nedeni). Bu bir tasarim tercihi; genisletme karari D-24x adayi.
4. **TOCTOU:** toplu dogrulama ile `read_bytes()` arasinda ACL degisebilir; eski tekli akista da ayni pencere vardi, PR bunu BUYUTMUYOR (tek fark: dogrulama toplu, okuma sonra). D-24x adayi: degil.
5. **`root` dizini Windows'ta hic ACL dogrulanmiyor** (`tools/office_pilot.py:202` kosulu `directory != root`); eski kodda da ayniydi — pre-existing, PR degistirmiyor. D-24x adayi: evet (kucuk, ayri karar).
6. **Squash-merge sonrasi `reviewed_sha` master tarihinde bulunmaz** — yapisal sonuc, bulgu degil. Zincir ara kayitlari (`D-250_PRE_REVIEW.md` reviewed_sha `3bfaca5`, icinde "win_acl_verify_many repoda HIC YOK") durenksiz ara durumdur; nihai kayit kapanis commit'inde son tur raporuyla degisir.

## C) Sonuc

YUKSEK: 0 ORTA: 2 DUSUK: 3

Incelenen tam SHA: `66ca9285fd0ca0f770d5689d0e080159490c8a5a` (base `8e057f2037d9f47bd34fb3392750b320a7608191`; zincir `3bfaca5` -> `8e057f2` -> `66ca928`).
Onceki tur sayimlari: yuksek=0 orta=1 dusuk=3 (final inceleme `8e057f2`); on-inceleme turu: yuksek=0 orta=3 dusuk=4 (`3bfaca5`). O-1/O-1a/O-1b/O-3 maddeleri kodda karsilanmis (kume esitligi `test_pilot_genel.py:542-543`, `owner=True` `office_pilot.py:199,225`, stdin JSON `office_control.py:102`).

Merge tavsiyesi: **YUKSEK bulgu yok; ancak bu haliyle merge ONERILMEZ.** Gerekce: O-1 nedeniyle `gate` job'u DELTA REVIEW ile FAIL verecek (review kaydi bu agac icin gecersiz), O-2 nedeniyle review kaydi kendi blokaj kosulu kapatilmadan kapanis sayilmis. Kosullar: (1) BRIEF.md duzeltmesi + PRE_REVIEW.md review ONCESINE tasinsin (reviewed_sha son agaci kapsasin) ya da bu iki dosya kapanis commit'inden cikarilsin; (2) windows job run URL'si + `test_r13_gercek_esdegerlik` PASS satiri rapora eklensin, aksi halde review kaydinin `not` alani kosulu ACIK gostersin; (3) D-1 docstring daraltmasi (bloklayici degil). Merge kullanicinindir (C-1).

## D) KANIT

komut: git log --oneline -8 | exit: 0
komut: git rev-parse HEAD | exit: 0
komut: git diff --name-status 8e057f2037d9f47bd34fb3392750b320a7608191..HEAD | exit: 0
komut: sha256sum superagent/03_briefs/D-250_INDEPENDENT_REVIEW.md superagent/03_briefs/D-250_PRE_REVIEW.md | exit: 0
komut: git diff --stat origin/master...HEAD | exit: 0
komut: grep -n "run URL\|run_url\|CI tamamlan\|R13" superagent/03_briefs/D-250_REPORT.md superagent/03_briefs/D-250_INDEPENDENT_REVIEW.md | exit: 0
komut: grep -n "win_acl_verify_many" -A 22 tools/office_control.py | exit: 0
komut: grep -n "test_pilot_genel" scripts/ci_regression.txt | exit: 0
komut: grep -n "def _win_acl_verify" -A 14 tools/office_control.py | exit: 0
komut: grep -n "def receipts" -A 40 tools/office_pilot.py | exit: 0
komut: grep -n "CLOSE\|kapanis\|closure\|delta" scripts/ci_gate.py | head -30 | exit: 0
komut: sed -n '222,250p' tools/office_pilot.py | exit: 0
komut: git show 8e057f2 -- tools/office_pilot.py | exit: 0
komut: wc -l tools/office_control.py tools/office_pilot.py office3d/office3d_console.js tools/test_pilot_genel.py | exit: 0
komut: grep -n "def private_path" -A 18 tools/office_control.py | exit: 0
komut: grep -n "_is_nt" -A 3 tools/office_control.py | head -20 | exit: 0
komut: grep -n "def test_r1[123]\|def test_r1[0-3]" -A 18 tools/test_pilot_genel.py | exit: 0
komut: grep -c "def test_" tools/test_pilot_genel.py | exit: 0
komut: git diff --no-index --stat scripts/office_verifier_d249.ps1 scripts/office_verifier_d250.ps1 | exit: 1
komut: grep -n "deepseek" -A 6 scripts/REVIEWER_REGISTRY.json | exit: 2
komut: grep -n "BRIEFS\|qa_reports\|KAPANIS\|kapanis_yollari\|def _closure" scripts/ci_gate.py | head -25 | exit: 0
komut: git ls-files | grep -i "REVIEWER_REGISTRY" | exit: 0
komut: sed -n '205,220p' scripts/ci_gate.py | exit: 0
komut: grep -n "deepseek" -A 8 superagent/00_charter/REVIEWER_REGISTRY.json | exit: 0
komut: git diff --no-index scripts/office_verifier_d249.ps1 scripts/office_verifier_d250.ps1 | exit: 1
komut: grep -n "github-actions\|VerifierActor\|did =" scripts/office_verifier_d250.ps1 | head | exit: 0
komut: grep -n "AbortSignal.timeout" office3d/office3d_console.js | exit: 0
komut: git diff 8e057f2..HEAD -- superagent/03_briefs/D-250_BRIEF.md | head -14 | exit: 0
komut: git show 8e057f2 -- tools/office_control.py | exit: 0
komut: sed -n '542,548p' tools/test_pilot_genel.py | exit: 0
komut: sed -n '260,285p' scripts/ci_gate.py | exit: 0
komut: grep -n "def regular" -A 8 tools/office_pilot.py | exit: 0
komut: git diff --name-only 8e057f2..HEAD | exit: 0
komut: git diff 8e057f2..HEAD -- scripts/ci_regression.txt | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
