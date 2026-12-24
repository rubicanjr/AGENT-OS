# D-254 KISA DELTA INCELEMESI (allowlist tests daraltmasi)

## Gercek Durum (kanita bagli)

Incelenen commit: 1e60c59cf96de2dfb4440305e2205d5eb24ab8d3. Base: 7bfe484180dc70e21fae02f2e8855f0eb4243d63. Onceki tur: 161fd69 (onceki tur sayimlari: yuksek=0 orta=2 dusuk=3).

1) DEGISIKLIK KAPSAMI — dogrulandi. `git diff --name-only 358eb9b..HEAD` yalniz iki yol dondurdu: `superagent/03_briefs/D-254_REPORT.md` ve `superagent/03_briefs/D-254_allowlist.json`. Urun kodu, testler, CI betikleri, korunan yol listesi ve regresyon listesi bu turda DEGISMEDI. Yani onceki turun urun-kodu bulgu tabani aynen gecerli.

2) ALLOWLIST `tests` — beyan dogru. Diff'te net degisiklik: `test_pilot_kurtarma` ve `test_pilot_durdur` listeden cikti; `test_pilot_inceleme` kaldi. Kalan liste: `office_control`, `office_view`, `journal_sha_unchanged`, `test_pilot_inceleme`. Raporun "iki test listeden cikarildi" ifadesi birebir tutuyor.

3) IKI TEST HALA KOSUYOR — dogrulandi. `scripts/ci_regression.txt` :29 `test_pilot_kurtarma 30`, :30 `test_pilot_durdur 23` satirlari yerinde (dosya bu commit'te hic degismedi). `scripts/ci_verify.sh` :26-34 dongusu her satir icin `tools/<m>.py --self-test` kosup `rc==0` VE `ok >= min` (`grep -c '[OK]'`) sartini ariyor; yani ubuntu isinde iki test hem kosuyor hem asgari OK tabani zorlaniyor. Biri dusunce `chk` FAIL uretir ve is kirmizi olur. `scripts/ci_verify.ps1` :35-45 dongusu ayni iki testi windows isinde kosuyor, ancak yalniz `rc -eq 0` denetliyor (asgari OK sayisi log'a yazilir, zorlanmaz) — bu, dosyadaki :33 yorumunda beyan edilmis MEVCUT tasarim, bu PR'in degisikligi degil.

4) KAYBOLAN DENETIM — yok. Verifier (`scripts/office_verifier_d254.ps1` :70-84) allowlist testleri icin `exit 0` + bos-olmayan cikti ariyor, asgari OK sayisi ARAMIYOR. Yani verifier'in olctugu sey, regresyon dongusunun olctugunden ZAYIF; iki testin allowlist'ten cikmasi olcum gucunu azaltmiyor, aksine guclu olcum (asgari OK) regresyon dongusunde kaliyor. Bos cikti + exit 0 fail-open'i verifier'da zaten kapatilmis (`stlen -gt 0`), regresyon dongusunde ise `ok >= min` bunu zaten disliyor.

5) KAPI (ci_gate.py) — zayiflamadi. :481-493 denetimleri: `tests` liste tipi, bos olmamasi (G-7), en az bir OZEL-disi modul icermesi (G-9), ve her girisirin regresyon tabaninda bulunmasi (D-236). Kalan dort giris de ozel-disi modul iceriyor (`office_control`, `office_view`, `test_pilot_inceleme`), liste bos degil, ve girisler cikarildigi icin `tabansiz` kumesi yalniz KUCULEBILIR — yani kapi sonucu bu degisiklikle kotulesemez.

6) RAPOR BEYANI — dogru. "Testler ve ci_regression.txt tabanlari (30 ve 23) degismedi" ifadesi diff ile tutarli (ci_regression.txt bu commit'te yok). "ubuntu asgari sayiyi, windows cikis kodunu denetler" ifadesi de ci_verify.sh/ps1 okumasiyla birebir ortusuyor.

7) UNVERIFIED: windows isinin 25 dakikada iptal edildigi ve yeni surenin sinirin altina indigine dair CI log kaniti bu turda okunmadi (job 159484065179 iddiasi beyandir). Ayrica `ci_gate.py`'nin "regresyon listesi kuculemez" kontrolunun asgari OK DEGERLERINI mi yoksa yalniz modul SAYISINI mi karsilastirdigini bu turda satir duzeyinde dogrulamadim.

## A) Tehdit listesi

| Tehdit | Yuze (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kararin kendi testinin olculmemesi | superagent/03_briefs/D-254_allowlist.json:64-68 | test_pilot_durdur `ci_regression.txt`:30 uzerinden ubuntu isinde asgari 23 OK ile kosuyor | Olcum artik PR'in kendi duzenleyebildigi dosyaya bagli (bkz. D-1) |
| Asgari OK tabaninin dusurulmesi | scripts/ci_regression.txt:29-30 | Kapi "regresyon listesi kuculemez" kurali (AGENTS.md §1b) | Kuralin asgari DEGERINI de kapsayip kapsamadigi bu turda UNVERIFIED |
| Windows isinde zayif denetim (yalniz exit kodu) | scripts/ci_verify.ps1:35-45 | Ubuntu isi asgari OK sayisini zorluyor | Mevcut tasarim; bu PR exposure'i artirmiyor (kapsam-disi gozlem O-1) |
| Verifier'in allowlist'i daraltarak "olcum kapisi"ni bosaltmasi | scripts/office_verifier_d254.ps1:70-84 | Kapi G-7 (bos liste) + G-9 (ozel-disi modul) + D-236 (taban) | Liste 4 girisli ve ozel-disi modul iceriyor; bosaltma yok |
| Kayit butunlugu (review/verify) | superagent/03_briefs/D-254_REPORT.md:79-81 | Rapor degisikligi beyan ediyor, test tabanlari degismedi | Bu tur review kaydi yenilenecek; bulgu sayilmadi |

## B) Bulgular

D-1 · DUSUK · superagent/03_briefs/D-254_allowlist.json:64-68
Senaryo: `test_pilot_durdur` ve `test_pilot_kurtarma` allowlist `tests` listesinden cikarildi. Bu iki test artik yalniz `scripts/ci_regression.txt` asgari degerleriyle olculuyor. `ci_regression.txt` allowlist gibi "kararin olcum sozlesmesi" degil, global tabandir ve PR tarafindan duzenlenebilir bir dosyadir. Gelecekte bir PR asgari degeri 23'ten 1'e dusururse, test yine "kosar" ama anlamli bir sey olcmez. Bu PR'in kendisi tabanlari degistirmiyor (diff'te ci_regression.txt yok), dolayisiyla mevcut durumda kayip yok; risk yalniz gelecekteki bir degisiklikte ortaya cikar.
Durum: davranis UNVERIFIED (kosulmadi) — kapi `ci_gate.py`'nin regresyon tabaninin DEGERINI de koruyup korumadigini satir duzeyinde dogrulamadim.
Onerilen duzeltme: `ci_gate.py`'ye "regresyon tabanindaki asgari OK degeri base'e gore dusemez" kontrolu eklenmesi (varsa bu bulgu kapanir; yoksa D-24x adayi).

Acik kalan onceki tur bulgulari (bu turda degismedi, urun kodu ayni): O-1 (D-210_PILOT.md icinde D-252 "builder_stopped -> kapat" metni ile D-254 kapanis kapisi celiskisi; sunucu 409 verir, operator yonlendirmesi yaniltir) ve O-2 (beyan vaka-onek eslesmesinin gevsekligi). Ikisi de onceki turda ORTA olarak kayda gecti; bu turun diff'i onlara dokunmuyor.

## Kapsam-disi mimari gozlemler (D-24x karar adayi)

O-1 · ORTA · scripts/ci_verify.ps1:35-45 — Windows isi regresyon dongusunde yalniz `rc -eq 0` denetleniyor, asgari `[OK]` sayisi zorlanmiyor (dosyada :33 yorumuyla beyanli). Bir modul testlerini sessizce silip exit 0 dondurse windows isi yesil kalir; yakalayan tek yer ubuntu isi. Bu bosluk master'da zaten var ve bu PR exposure'i artirmiyor (hatta allowlist'ten cikarma ile windows isinin yuku azaliyor), bu yuzden verdict sayimina dahil edilmedi. D-24x adayi: windows dongusune de `ok >= min` kosulu.

O-2 · ORTA · scripts/ci_gate.py:478-493 — Kapi, allowlist `tests` girislerinin regresyon tabaninda BULUNMASINI denetliyor, ancak taban DEGERININ dusurulmemesini bu satirlarda denetlemiyor. D-1'in kok nedeni budur; ayri karar adayi.

## C) Sonuc

YUKSEK: 0 ORTA: 0 DUSUK: 1

Incelenen tam SHA: 1e60c59cf96de2dfb4440305e2205d5eb24ab8d3
Merge tavsiyesi: MERGE EDILEBILIR. Bu turda kapi atlatma, yetki yukseltme, gizli deger sizmasi veya kayit sahteciligi bulunmadi. Iki test hala ubuntu isinde asgari OK tabaniyla kosuyor; windows isinde de kosuyor (exit kodu denetimiyle). Tek DUSUK bulgu gelecege donuk bir taban-erimesi riskidir ve mevcut PR'da somut kayip uretmiyor. Onceki turdan acik O-1/O-2 (kilavuz celiskisi, onek eslesmesi) kapanis oncesi kullanici karari gerektirir; bunlar bu delta ile degismedi.

## D) KANIT

komut: git diff --name-only 358eb9b..HEAD | exit: 0
komut: git diff 358eb9b..HEAD -- superagent/03_briefs/D-254_allowlist.json | exit: 0
komut: grep -n "test_pilot_durdur\|test_pilot_kurtarma" scripts/ci_regression.txt | exit: 0
komut: grep -n "ci_regression" scripts/ci_verify.sh scripts/ci_verify.ps1 | exit: 0
komut: sed -n '20,45p' scripts/ci_verify.sh | exit: 0
komut: sed -n '30,60p' scripts/ci_verify.ps1 | exit: 0
komut: git diff 358eb9b..HEAD -- superagent/03_briefs/D-254_REPORT.md | exit: 0
komut: grep -n "tests" scripts/ci_gate.py | head -20 | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
