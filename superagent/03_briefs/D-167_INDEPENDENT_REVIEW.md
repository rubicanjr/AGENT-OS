# D-167 BAGIMSIZ REVIEW (Claude, VERIFIER) - 2026-11-24

reviewer: claude
builder: devin
reviewed_sha: 6a50aa38142448ac3f260b62b38d6c173c057bfd
dal: d-167-surec-onleyici-araclar | base: master 6fa6fb4 (D-150 merge'i sonrasi; bu head master'i merge eder)
karar: APPROVE (YUKSEK 0, ORTA 2, DUSUK 4)

## 0. KAPSAM VE BIR DUZELTME (durustluk)
Bu raporun ilk surumu diff'in 14 yolundan 5'ini okumadan APPROVE veriyordu (`ci_verify.ps1`, BRIEF, allowlist, REPORT'un tamami, QA kaydi); eksiklik beyan edilmisti ama `REVIEW_BRIEF_TEMPLATE.md` kapsami "diff icindeki HER dosya" diye tanimlar. Eksigi PR #17'nin otomatik Devin Review'u buldu; bulgu dogruydu. Bu surumde 14 yolun tamami okundu ve iki yeni bulgu (O-2, D-4) bu okumadan cikti. Beyan etmek okumanin yerine gecmez.

Okunanlar: dort aracin tam metni, `ci_verify.sh`, `ci_verify.ps1` (master surumuyle diff), `D-167_BRIEF.md` (119 satir), `D-167_allowlist.json`, `D-167_REPORT.md` (235 satir), `D-167.json`, `office_verifier_d167.ps1` (A3 ciktisi uzerinden).

## 1. KENDI OLCUMLERIM (beyan degil, kosum)
Uc self-test'i kullanicinin diskindeki gercek dosyalarla, bu oturumda kostum:
- `review_precheck.py --self-test` -> `SELFTEST PASS (20/20)`, exit 0
- `limit_scan.py --self-test` -> `SELFTEST PASS (14/14)`, exit 0
- `verifier_copy_check.py --self-test` -> `SELFTEST PASS (12/12)`, exit 0
BUILDER'in bildirdigi sayilarla ayni. `on_kontrol.ps1` kosulmadi (PowerShell yok).

Dosya butunlugu (LF normalize SHA256, REPORT §1 ile karsilastirma): `review_precheck.py` 218 satir `d4e7954c66fa605c`, `on_kontrol.ps1` 11 `d1fc13b916ea575c`, `limit_scan.py` 135 `d8174f0a41e328ee`, `verifier_copy_check.py` 141 `7ee03ed91d8f6bc8` -> 4/4 ESIT. REPORT'un hash ve satir beyanlari dogru; master merge'i (6fa6fb4) arac dosyalarini DEGISTIRMEDI.

`ci_verify.ps1` dogrulamasi: master surumunu GitHub'dan alip karsilastirdim. Eklenen UC satir (uc `Sub` tek satirda, A3 repo olcumu, `on_kontrol.ps1` argumansiz -> exit 2); `office_binding_check (D-151)` satiri master'da ZATEN VARDI (ilk olcumumde yerel kopyam bayatti, dort satir gorunmustu). Allowlist'in "YALNIZ ekleme (3 satir)" beyani DOGRU.

Allowlist: 14 unfrozen yol, 15 frozen desen, `unfreeze_scope` her yol icin yazili. Limitler mevcut degerlerle ayni (`ci_verify.sh` 75, `ci_verify.ps1` 85); supersession YOK ve bu A2'nin kendisiyle 5 allowlist uzerinde olculmus. Gate `frozen_src_m=0` verdi.

## 2. TASARIM
- **A1 hukmu kendisi vermiyor.** Kontrol mantigi TEKRARLANMIYOR; `ci_gate.py --event local` alt surec olarak kosar, hukum onun exit kodudur. Kapi kodunun `origin/master` surumuyle bayt-esitligi ayrica olculur (R1/0004; P19, P20). Ikili mantik riski YOK.
- **Fail-closed.** Girdi/ortam hatasi exit 2, cikti yine FAIL; kapi ciktisi ile exit kodu celisirse hukum verilmez (P06, P07). `on_kontrol.ps1` varsayilani 2.
- **Negatif testler gercek olaylarin kopyasi:** P08 = D-152'nin 1 karakterlik SHA hatasi, P12 = D-152'nin eksik DECISION_LOG satiri, L02 = D-161'in 65/96 limit asimi, C12 = kopyada kalan yer tutucu.
- **A3 uretim yonunde** calisir; `ci_gate.py`'nin ters yonlu indirgemesinden siki (bkz. O-1).
- **Kalici kontrol CI'da:** `verifier_copy_check (repo)` iki job'a da baglandi -> D-161'de acik kalan H14 (kopyalarin ayrismasini olcen kalici kontrol yok) KAPANDI.
- **BUILDER'in otomatik review'u ilk commit'te 4 bulgu verdi; ikisi sahte PASS uretiyordu** (0001 yol yazimi, 0003 yer tutucu). Dordu de olculup duzeltilmis, her birine negatif test eklenmis, ikinci turda 0 bulgu. REPORT §6'daki durustluk notu bunu aciklikla yaziyor.

## 3. CI
Kosu #92 (head 25dc9ab, bu review'un commit'i): ubuntu, windows, gate -> ucu de BASARILI. Onceki kosu #77 (806f3a2): ubuntu/windows PASS, gate FAIL (tek hata; beklenen iki eksik). REPORT §5'teki windows ayrintilari (parse 24 dosya, uc self-test, A3 repo, `on_kontrol` exit 2, `DRYRUN D-167 verdict=PASS`) CI log'undan satir satir DOGRULANMADI (UNVERIFIED); job durumlari ve annotation sayisi olculdu.

## 4. BULGULAR

### YUKSEK: yok

### ORTA
O-1 - `ci_gate.py`'nin sablon karsilastirmasi yer tutucu kalmis kopyayi esit sayar (D-167 KAPSAMI DISI)
`scripts/ci_gate.py:409`: yeni verifier `(head blob).replace("D-<num>", "D-NNN") == tmpl.replace("D-139", "D-NNN")` ile olculur. Kopyada kimlik yerine `D-NNN` KALMISSA iki taraf ayni metne iner, esitlik saglanir, dosya korunan yol sayilmaz -> o PR icin bagimsiz review ZORUNLU OLMAZ. A3 bunu yakalar (C12) ve CI'da kosar, ancak kapinin kararini degistirmez. `ci_gate.py` dondurulmus; ayri karar gerekir.

O-2 - VERIFIER bagimsizligi bu kararda kismi (yapisal; beyanli ama sonucu degistirmiyor)
`D-167_BRIEF.md:3,10` ve `D-167.json` `independent_review` alani: bu kararin gorev metnini (araclar, kabul testleri, kisitlar) VERIFIER yazdi ve "kod oncesi incelemenin yerine gecer" sayildi; kod sonrasi review'u da ayni taraf yapiyor. Sonuc: **spesifikasyonun kendisi bagimsiz bir gozle sinanmadi.** Uygulama hatasi iki turda yakalandi (BUILDER'in otomatik review'u + bu review), ama "araclarin kapsami dogru mu, yanlis seyi mi olcuyor" sorusuna bu karar icinde bagimsiz yanit yok. Track FULL_SECURE oldugu icin bu, AGENTS §3'un kod oncesi bagimsiz inceleme sartindan bilincli bir sapmadir (kullanici karari, beyanli). Oneri: VERIFIER'in spesifikasyon yazdigi kararlarda kod sonrasi review'u farkli bir taraf yapsin (ornegin ikinci bir model), ya da en azindan DECISION_LOG satirinda bu durum beyan edilsin.

### DUSUK
D-1 - Self-test gecici dizinleri repo ICINDE (`tempfile.mkdtemp(dir=ROOT)`)
Sureç oldurulurse `_precheck_tmp_*`, `_limitscan_tmp_*`, `_copychk_tmp_*` kalir. `ci_verify`'daki "calisma agaci temiz" kontrolu CI'da yakalar; yerelde kullanici temizler. D-161 D-2 ile ayni aile.
D-2 - `limit_scan`: yol hicbir allowlist'te limitli degilse PASS (beyanli, L03)
Dogru davranis (limitlenmemis yolda asim olamaz), ama var olan ama yanlis yazilmis bir yol sessizce PASS alir; yalniz `OZET limitleyen_allowlist=0` satiri uyarir. Dosya hic yoksa exit 2 verildigi icin etki sinirli.
D-3 - REPORT'taki SHA256'lar git blob (LF) ozetleridir; Windows calisma agacinda CRLF
Diskteki dosyalari dogrudan hash'leyen biri eslesme goremez (ben de ilk olcumde gormedim); LF'e normalize edince dordu de esitti. REPORT bu ayrimi belirtmiyor.
D-4 - `ci_verify.ps1`'deki iki yeni kontrol ciktiyi `| Out-Null` ile yutuyor
`verifier_copy_check (repo)` ve `on_kontrol.ps1` satirlari yalniz exit kodunu olcer. FAIL durumunda hangi kopyanin ayristigi CI log'unda GORUNMEZ; ayni dosyadaki `Sub` yardimcisi FAIL'de ayrintiyi basiyor, bu iki satir basmiyor. Hukum dogru (fail-closed), teshis zayif.

## 5. OLCULMEYENLER (DURUSTLUK)
- `on_kontrol.ps1` KOSULMADI (PowerShell yok); metni okundu, CI `windows` job durumuna dayanildi.
- CI log'lari satir satir okunmadi; job durumlari ve annotation sayisi olculdu.
- REPORT §4.1'deki A1'in D-161 uzerindeki uc kosumu (ozellikle repo disi klondaki PASS) TEKRARLANMADI; A1'i gercek bir karar uzerinde ben kosmadim.
- `office_verifier_d167.ps1`'in icerigi dogrudan okunmadi; sablona bayt-esitligi A3'un kendi ciktisi ve gate'in sablon kontrolu uzerinden kabul edildi.
- Gercek masaustunde (Windows, OneDrive yolu) hicbir arac kosulmadi.
