# D-167 BAGIMSIZ REVIEW (Claude, VERIFIER) - 2026-11-24

reviewer: claude
builder: devin
reviewed_sha: 6a50aa38142448ac3f260b62b38d6c173c057bfd
dal: d-167-surec-onleyici-araclar | base: master 6fa6fb4 (D-150 merge'i sonrasi; bu head master'i merge eder)
kaynak: dort aracin TAM metni (head blob'lari), ci_verify.sh, CI kosu #77, VERIFIER makinesinde kosulan uc self-test
karar: APPROVE (YUKSEK 0, ORTA 1, DUSUK 3)

## 1. KENDI OLCUMLERIM (beyan degil, kosum)

Uc self-test'i kullanicinin diskindeki gercek dosyalarla, bu oturumda kostum:
- `review_precheck.py --self-test` -> `SELFTEST PASS (20/20)`, exit 0
- `limit_scan.py --self-test` -> `SELFTEST PASS (14/14)`, exit 0
- `verifier_copy_check.py --self-test` -> `SELFTEST PASS (12/12)`, exit 0
BUILDER'in bildirdigi sayilarla ayni. `on_kontrol.ps1` kosulmadi (PowerShell yok).

Dosya butunlugu (LF'e normalize edilmis SHA256, REPORT 1. bolum ile karsilastirma):
| Dosya | Satir | SHA256 (ilk 16) | REPORT ile |
|---|---|---|---|
| scripts/review_precheck.py | 218 | d4e7954c66fa605c | ESIT |
| scripts/on_kontrol.ps1 | 11 | d1fc13b916ea575c | ESIT |
| scripts/limit_scan.py | 135 | d8174f0a41e328ee | ESIT |
| scripts/verifier_copy_check.py | 141 | 7ee03ed91d8f6bc8 | ESIT |
Sonuc: REPORT'un hash ve satir beyanlari dogru; master merge'i (6fa6fb4) arac dosyalarini DEGISTIRMEDI.

## 2. TASARIM (dort dosyanin tamami okundu)

- **A1 hukmu kendisi vermiyor.** `review_precheck.py` kontrol mantigini TEKRARLAMIYOR; `scripts/ci_gate.py --event local` kosar ve hukum onun exit kodudur. Ayrica kapi kodunun `origin/master` surumuyle bayt-esit oldugunu olcer (yoksa base'den; CI `verify.yml` ile ayni sira). Kapi kodu farkliysa yerel hukum gecersiz sayilir. Ikili mantik riski YOK.
- **Fail-closed.** Dordunde de girdi/ortam hatasi exit 2 ve cikti `PRECHECK/LIMIT_SCAN/COPY_CHECK FAIL`; PASS DEGIL. `on_kontrol.ps1` `$rc` varsayilani 2, catch'te 2, `$null` kontrolu var. A1 kapi beklenmeyen bicimde biterse (cikti ile exit celisirse) hukum vermez (P06, P07).
- **Dal dogrulamasi.** A1, dal adinin `d-NNN-...` desenine uymasini sart kosar; yanlis dalda bos fark gorup PASS vermez.
- **Negatif testler gercek olaylarin kopyasi.** P08 = D-152'nin 1 karakterlik SHA hatasi (ve TESHIS dogru commit'i gosteriyor), P12 = D-152'nin eksik DECISION_LOG satiri, L02 = D-161'in 65/96 limit asimi (O3), C12 = kopyada yer tutucu kalmasi.
- **A3 uretim yonunde calisiyor:** kopya = sablonun `D-139` -> `D-NNN` ciktisi. `ci_gate.py`'nin ters yonlu indirgemesinden SIKI (bkz. O-1).
- **Kalici kontrol CI'a bagli.** `ci_verify.sh`'ye dort satir eklenmis; bunlardan `verifier_copy_check (repo)` D-161'de acik birakilan H14 bosluğunu (kopyalarin sablondan ayrisma olcumu yok) KAPATIR. `limit_scan` repo olcumu bilerek baglanmadi (bugun D-139/D-145'teki 65 limiti yuzunden FAIL verirdi; Secenek A karari).
- Salt okurluk: A1'in P02 testi kosumdan sonra calisma agaci, ref'ler ve stash'in ayni kaldigini olcer. A2/A3'te subprocess yok.

## 3. CI (kosu #77, head 806f3a2)
ubuntu BASARILI, windows BASARILI, gate FAIL (tek hata: gate), promote atlandi. BUILDER beyanina gore gate'teki iki eksik DECISION_LOG satiri ve review kaydidir; gate log'u satir satir OKUNMADI (UNVERIFIED). Merge sonrasi head (6a50aa3) icin CI sonucu bu review yazilirken HENUZ GORULMEDI.

## 4. BULGULAR

### YUKSEK: yok

### ORTA
O-1 - `ci_gate.py`'nin sablon karsilastirmasi yer tutucu kalmis kopyayi esit sayar (D-167'nin KAPSAMI DISI; ayri karar gerekir)
`scripts/ci_gate.py:409`: yeni verifier, `(head blob).replace("D-<num>", "D-NNN") == tmpl.replace("D-139", "D-NNN")` ile olculur. Kopyada karar kimligi yerine yer tutucu `D-NNN` KALMISSA iki taraf da ayni metne indirgenir, esitlik saglanir ve dosya korunan yol sayilmaz -> o PR icin bagimsiz review ZORUNLU OLMAZ. A3 bu durumu yakalar (C12) ve CI'da repo olcumu kosar, ancak kapinin kararini DEGISTIRMEZ. `ci_gate.py` dondurulmus; bu kararda duzeltilemez.

### DUSUK
D-1 - Self-test gecici dizinleri repo ICINDE olusturuluyor
Ucunde de `tempfile.mkdtemp(dir=ROOT)`. Sureç oldurulurse `_precheck_tmp_*`, `_limitscan_tmp_*`, `_copychk_tmp_*` kalir. `ci_verify.sh`'deki "calisma agaci temiz" kontrolu bunu CI'da yakalar; yerelde kullanicinin temizlemesi gerekir. D-161'in D-2 bulgusuyla ayni aile.
D-2 - `limit_scan`: yol hicbir allowlist'te limitli degilse PASS
Beyanli davranis (L03) ve dogru: limitlenmemis yolda asim olamaz. Ancak var olan ama yanlis yazilmis bir yol (ornegin yanlis dizin) sessizce PASS alir; yalniz "limitleyen allowlist yok" bilgi satiri cikar. Dosya hic yoksa exit 2 verildigi icin etki sinirli. Oneri: `OZET limitleyen_allowlist=0` durumunda cikti satirinin daha gorunur olmasi.
D-3 - REPORT'taki SHA256'lar git blob (LF) ozetleridir; Windows calisma agacinda CRLF
Kullanicinin deposu CRLF ile checkout ediyor (merge ciktisindaki `LF will be replaced by CRLF` uyarisi). Diskteki dosyalari dogrudan hash'leyen biri REPORT ile eslesme goremez (ben de ilk olcumde gormedim); LF'e normalize edince dordu de esitti. REPORT bu ayrimi belirtmiyor. Kusur degil, dogrulanabilirlik notu.

## 5. OLCULMEYENLER (DURUSTLUK)
- `on_kontrol.ps1` KOSULMADI (PowerShell yok). Metni okundu; CI'da yalniz parse ve argumansiz exit 2 ile olculdugu BUILDER tarafindan beyan edildi.
- `scripts/ci_verify.ps1` degisikligi OKUNMADI (yalniz `ci_verify.sh` okundu).
- `D-167_BRIEF.md`, `D-167_allowlist.json`, `D-167_REPORT.md` ve `D-167.json` tam okunmadi; REPORT'un yalniz 1. bolumu (dosya/satir/SHA256 tablosu) olculdu ve dogrulandi. Kapsam icin gate'in `frozen_src_m=0` kontrolune dayanildi.
- Gate log'u ve merge sonrasi CI (bkz. 3. bolum).
- A1'in gercek bir kapanmis karar uzerindeki kosumu (BUILDER repo disi klonda yaptigini bildirdi) tekrarlanmadi.
