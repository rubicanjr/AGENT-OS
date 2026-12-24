## Gercek Durum (kanita bagli)

Delta kapsami 7 dosya (name-status ile sabit): `office3d/office3d_console.js`, `scripts/ci_regression.txt`, `superagent/03_briefs/D-250_BRIEF.md`, `superagent/03_briefs/D-250_allowlist.json`, `tools/office_control.py`, `tools/office_pilot.py`, `tools/test_pilot_genel.py`. `scripts/office_verifier_d250.ps1` bu deltada YOK (onceki commit 3bfaca5'te eklenmis) — bu turda incelenmedi.

Kapi girdileri (`.github/workflows/*`, `scripts/ci_gate.py`, `scripts/ci_protected_paths.txt`, `scripts/ci_verify.*`) bu deltada degismedi; `ci_regression.txt` yalniz asgari sayiyi 37→42 yapiyor (satir 27). Yani "kapinin girdilerini PR kendisi yaziyor" sinifinda yeni bir exposure yok.

Limit uyumu olculdu: `office_control.py` 735/760, `office_pilot.py` 743/750, `office3d_console.js` 583/590, `test_pilot_genel.py` 569/580, `ci_regression.txt` 29/36 — hepsi sinir icinde. `test_pilot_genel.py` icindeki gercek test metodu sayisi 42, regresyon asgarisi 42 (sifir pay, siki yonde).

Onceki tur maddeleri (D-250_PRE_REVIEW O-1/O-1a/O-1b/O-3) kodda karsilanmis: O-1/O-1a kume esitligi `tools/test_pilot_genel.py:534-536`, O-1b `owner=True` `tools/office_pilot.py:199,226` + test `:533`, O-3 yol tasima stdin JSON `tools/office_control.py:96-97` (ortam degiskeni yok). Bu maddeler KAPANDI (testler kosulmadi → UNVERIFIED).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma / fail-open | `tools/office_control.py:86-99` | `returncode==0` sarti; `OSError`/`SubprocessError` → False; bos liste surecssiz True | Python tarafi diger istisnalar (or. `ValueError`) yutulmaz, yukari firlar — sessiz gecis yok |
| Kapinin girdilerini PR yaziyor | `scripts/ci_regression.txt:27` | asgari sayi yalniz ARTAR (37→42), silme yok; kapi listeyi BASE'den okur | Degisiklik yonu guvenli; sayi = gercek test sayisi (42) |
| Donmus dosya gizli degisimi | delta name-status | `--no-renames` kapsaminda rename/silme yok; 7 dosya da allowlist `unfrozen` icinde | `tools/office_control.py` korunan yol → review kaydi sart (kapanis artefakti) |
| Kullanici makinesinde kod | `tools/office_control.py:86-99` | Yollar script metnine gomulmez (stdin JSON), `-LiteralPath` (wildcard enjeksiyonu kapali), `-NoProfile -NonInteractive`, timeout 15 | Yeni egress/token yuzeyi yok; `runner` parametresi yalniz test seam'i |
| Kayit butunlugu | `superagent/00_charter/DECISION_LOG.md` | D-250 satiri henuz yok (kapanis artefakti) | Limit artirimi supersession beyani kapanis satirina bagli (bkz. D-250-3) |
| ACL dogrulama zayiflamasi | `tools/office_pilot.py:198-206,225-228` | Her taramada dogrulama surer (onbellek yok), icerik dogrulama gecmeden okunmaz, `regular()` reparse kontrolu korunur | Toplu/tekli esdegerligi Linux CI'da olculmuyor (bkz. O-250-1) |
| Anim/determinizm | — | Bu deltada anim/pozisyon kodu yok | Uygulanamaz |

## B) Bulgular

**O-250-1 · ORTA · `tools/test_pilot_genel.py:558-566`**
Senaryo: R13 "gercek esdegerlik" testi `if os.name != "nt": return` ile Linux'ta hicbir sey olcmuyor; bu delta'nin Linux CI kosusunda `win_acl_verify_many` ile `_win_acl_verify` esdegerligi ve gercek ACL davranisi dogrulanmiyor. Deltanin ana guvenlik iddiasi ("tek surecte ayni kural kumesi") yalniz windows job'una ve kullanici makinesine bagli. Beyanli gap (`win_acl_olcum_ci`) dogru, ancak bu turda telafi kaniti (windows run URL'si) elimde yok.
Durum: UNVERIFIED (kosulmadi).
Oneri: PR kapanisinda windows job run URL'si + `test_r13_gercek_esdegerlik` PASS satiri rapora eklensin; alternatif olarak Linux'ta sahte runner ile "ayni kural metni" (script string esitligi) karsilastirmasi R11'e eklenebilir.

**D-250-1 · DUSUK · `superagent/03_briefs/D-250_BRIEF.md:21` vs `:22`**
Senaryo: TASARIM maddesi 1 hala "yollar base64(JSON) ortam degiskeniyle tasinir" diyor; madde 2 ve kod (`tools/office_control.py:96-97`) stdin JSON kullaniyor. Brief kendi icinde celisiyor; ileride bir uygulayici madde 1'i esas alirsa O-3 sinifi sizinti geri gelir.
Oneri: Madde 1 metni stdin olarak duzeltilsin (kod dogru, dokuman yanlis).

**D-250-2 · DUSUK · `tools/office_control.py:86-99`**
Senaryo: Docstring "Hata/zaman asimi/parse bozuklugu → False (fail-closed)" diyor, ancak `except` yalniz `(OSError, subprocess.SubprocessError)`. `runner` beklenmedik bir istisna atarsa (or. `ValueError`) fonksiyon False degil istisna uretir. Guvenlik yonu hala fail-closed (cagiran `require`/istisna ile duser), fakat iddia koddan genis.
Durum: UNVERIFIED (kosulmadi).
Oneri: Ya docstring daraltilsin ya da `except Exception` ile acikca False'a cevrilsin (tercih: docstring daraltmak, genis `except` yeni sessizlik yuzeyi acar).

**D-250-3 · DUSUK · `superagent/03_briefs/D-250_allowlist.json:40`**
Senaryo: `test_pilot_genel.py` limiti ayni PR icinde 560→580 yukseltilmis. AGENTS.md §Faz B.3 "limit artirimi = supersession, DECISION_LOG'a beyan" diyor; gerekce brief'te var, `DECISION_LOG.md`'de D-250 satiri henuz yok (grep bos dondu). Kapanis satirinda beyan edilmezse kayit butunlugu eksik kalir.
Oneri: D-250 DECISION_LOG satirina "test_pilot_genel limit 560→580 (supersession, gerekce: R11-R13)" ifadesi eklensin.

**Kapsam-disi mimari gozlemler (D-24x karar adayi, PR bulgusu degil)**
- `tools/office_control.py` korunan yol; review kaydi (`qa_reports/D-250-review.json`) bu deltada yok — kapanis artefakti olarak bekleniyor, gate bunu mekanik ister. D-24x adayi degil, surec hatirlatmasi.
- `[CAPABILITY_GAP: branch_protection_yok]` master'da pre-existing; bu PR exposure'i artirmiyor (kapi dosyalarina dokunmuyor). D-24x adayi: degil.
- TOCTOU: toplu dogrulama ile `read_bytes()` arasinda ACL degisebilir; eski tekli akista da ayni pencere vardi, PR bunu BUYUTMUYOR. D-24x adayi: degil.
- `win_acl_verify_many(..., runner=subprocess.run)` varsayilaninin tanim aninda baglanmasi `subprocess.run` patch'ini etkisiz kilar; yalniz test edilebilirlik notu.

## C) Sonuc

YUKSEK: 0 ORTA: 1 DUSUK: 3

Incelenen tam SHA: `8e057f2037d9f47bd34fb3392750b320a7608191` (base `origin/master`, onceki inceleme `3bfaca520a411298307d2db797019b26ef8b6bf6`).
Onceki tur sayimlari: yuksek=0 orta=0 dusuk=0 (onceki commit on-inceleme iskeletiydi; O-1/O-1a/O-1b/O-3 maddeleri bu deltada KAPANDI).

Merge tavsiyesi: **YUKSEK bulgu yok → merge yolu acik, ancak O-250-1 kapanmadan merge onerilmez.** Kosul: (1) windows job'unda `test_r13_gercek_esdegerlik` PASS + run URL'si raporda, (2) D-250-1 brief duzeltmesi, (3) D-250-3 supersession beyani DECISION_LOG D-250 satirinda. Merge kullanicinindir (C-1).

## D) KANIT

komut: git diff --name-status 3bfaca520a411298307d2db797019b26ef8b6bf6..8e057f2037d9f47bd34fb3392750b320a7608191 | exit: 0
komut: git log --oneline -3 8e057f2037d9f47bd34fb3392750b320a7608191 && git rev-parse HEAD | exit: 0
komut: grep -n "_is_nt\|def private_path" -A 10 tools/office_control.py | head -50 | exit: 0
komut: grep -n "^import\|^from" tools/office_control.py tools/test_pilot_genel.py tools/office_pilot.py | exit: 0
komut: grep -n "control" tools/office_pilot.py | head -20 | exit: 0
komut: grep -n "D-250" superagent/00_charter/DECISION_LOG.md | tail -4 | exit: 0
komut: wc -l tools/office_control.py tools/office_pilot.py office3d/office3d_console.js tools/test_pilot_genel.py scripts/ci_regression.txt | exit: 0
komut: grep -c "def test_" tools/test_pilot_genel.py && grep -n "ci_regression" scripts/ci_verify.sh | head -5 | exit: 0
komut: sed -n '60,70p' tools/office_pilot.py | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
