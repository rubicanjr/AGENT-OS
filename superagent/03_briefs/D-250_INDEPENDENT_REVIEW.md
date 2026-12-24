## Gercek Durum (kanita bagli)

Incelenen tam SHA: `4d26a3d12c7b859927c94b7a4ce46777f5490c75`. Base: `66ca9285fd0ca0f770d5689d0e080159490c8a5a`.

Delta (name-status, olculdu) tam olarak 3 dosya: `superagent/03_briefs/D-250_INDEPENDENT_REVIEW.md` (M), `superagent/04_docs_memory_context/qa_reports/D-250-review.json` (M), `tools/test_pilot_genel.py` (M). Delta disinda kalan hicbir yol bu turda degismedi; `git rev-parse HEAD` = `4d26a3d12c7b859927c94b7a4ce46777f5490c75` (klon basi incelenen commit).

Deltanin TEK kod degisikligi `tools/test_pilot_genel.py:543-544` icinde 2 satir: kume esitligi assert'i `set(yollar) == beklenen` yerine `{realpath(y)} == {realpath(b)}` karsilastirmasina cevrilmis (gerekce: Windows CI temp kokunun 8.3 kisa adli gelmesi). Uretim kodu (`tools/office_control.py`, `tools/office_pilot.py`, `office3d/office3d_console.js`) bu deltada DEGISMEDI; yani ACL toplu dogrulama davranisi, timeout ve konsol degismezi bu turda exposure degisikligi uretmiyor.

Kapi girdileri (`.github/workflows/*`, `scripts/ci_gate.py`, `scripts/ci_protected_paths.txt`, `scripts/ci_verify.*`, `scripts/ci_regression.txt`) bu deltada degismedi. `scripts/ci_regression.txt:27` asgarisi `test_pilot_genel 42`; gercek test metodu sayisi `grep -c "def test_"` = 42 — sifir pay, kucultme yok, sayi degismedi.

Kayit butunlugu (olculdu): `sha256sum superagent/03_briefs/D-250_INDEPENDENT_REVIEW.md` = `72e51a999c00969adbbb36c473ab105359db3cdcbd27918c479c22cb07a836dd`; `D-250-review.json` icindeki `report_sha256` alani bu degerle BAYT-ESIT. Yani review kaydi ile rapor dosyasi ayni agacta tutarli. Onceki turun O-2 sinifi kusuru (kaydin kendi blokaj kosulunu "kapandi" gibi gostermesi) bu turda duzeltilmis: `D-250-review.json` `not` alani artik "ACIK KOSUL: O-250-1 — windows CI job test_r13_gercek_esdegerlik PASS + run URL rapora eklenecek" diyerek kosulu ACIK beyan ediyor (fail-closed yon).

Zincir isleyisi (bulgu degil, olcum): review kaydinin `reviewed_sha` = `66ca9285fd0ca0f770d5689d0e080159490c8a5a`, yani bu deltanin ebeveyni; deltadaki realpath degisikligi henuz bir review kaydi tarafindan kapsanmiyor. Bu, kapanis akisinin ara durumudur (kayit bu raporla birlikte yenilenecek) ve tek basina bulgu sayilmaz; ancak nihai kaydin `reviewed_sha`'si bu agaci kapsamali ve rapor metni realpath degisikligini anmalidir.

Kapi atlatma, yetki yukseltme, gizli deger sizmasi, kullanici makinesinde istenmeyen kod veya kayit sahteciligi kaniti BULUNMADI. Tek bulgu, test assert'inin hafifce gevsetilmesi sinifindadir ve DUSUK'tur.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma / fail-open | delta disi (`scripts/ci_gate.py` degismedi) | Kapi BASE'den okunur, fail-closed; bu delta kapi girdilerine dokunmuyor | Yok (bu delta icin) |
| Kapinin girdilerini PR yaziyor | `scripts/ci_regression.txt:27` (delta disi) | Asgari sayi yalniz artar; bu deltada degismedi, 42 = gercek 42 | Yok |
| Donmus dosya gizli degisimi | `66ca9285fd0ca0f770d5689d0e080159490c8a5a..4d26a3d12c7b859927c94b7a4ce46777f5490c75` name-status | 3 yol, rename/silme yok, hepsi allowlist `unfrozen` icinde | Yok |
| Test assert'inin zayiflatilmasi | `tools/test_pilot_genel.py:543-544` | Kume esitligi hala 3 yolu karsilastiriyor; tek surec + `owner=True` iddialari korunuyor | `realpath` normalizasyonu alias (symlink/8.3/kasa) farkini maskeleyebilir — D-1 |
| Kullanici makinesinde kod | delta disi (`tools/office_control.py` degismedi) | Yollar stdin JSON, `-LiteralPath`, `-NoProfile -NonInteractive`, timeout 15 | Yok (bu delta icin) |
| Kayit butunlugu | `qa_reports/D-250-review.json:5,8,12` | `report_sha256` bayt-esit (olculdu), `reviewer != builder`, kosul ACIK beyan | `reviewed_sha` bu deltayi henuz kapsamiyor (zincir ara durumu, bulgu degil) |
| ACL dogrulama zayiflamasi | delta disi (`tools/office_pilot.py` degismedi) | Her taramada dogrulama, onbellek yok | Yok (bu delta icin) |
| Anim/determinizm | — | Bu deltada anim/pozisyon kodu yok | Uygulanamaz |

## B) Bulgular

**D-1 · DUSUK · `tools/test_pilot_genel.py:543-544`**
Senaryo: Kume esitligi assert'i `{realpath(y) for y in yollar} == {realpath(b) for b in beklenen}` bicimine cevrilmis. `realpath` symlink, 8.3 kisa ad ve (Windows'ta) gercek kasa adini cozer. Sonuc: uretim kodu beklenen yollardan birinin ALIAS'ini (or. ayni hedefe isaret eden bir symlink, ya da farkli kasa yazimi) gecirse test yine PASS verir; oysa `-LiteralPath` ile ACL dogrulanan nesne alias'in kendisidir, hedefi degil. Yani test, korumakla yuklu oldugu "kume = eski per-path kumesi" degismeZini artik tam-string duzeyinde degil, cozulmus-hedef duzeyinde olcuyor. Guvenlik yonu: test-only, uretim davranisi degismedi; mevcut uretim yolu `journal_id`'den deterministik kuruldugu icin pratikte alias uretilemez.
Durum: UNVERIFIED (kosulmadi — testler bu turda kosulmadi; cikarim kod okumasi ve `realpath` semantiginden).
Onerilen duzeltme: Iki kademeli assert — once tam-string kume esitligi, yalniz Windows'ta ve yalniz 8.3 farki icin `os.path.normcase`/`GetLongPathName` tabanli normalizasyon; ya da `realpath` yerine yalniz kisa-ad cozen dar bir yardimci. En azindan yorumda "alias farki maskelenir" sinirlamasi yazilsin.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari, PR bulgusu degil)

1. **Test assert'lerini ayni PR zayiflatabilir.** `tools/test_pilot_genel.py` allowlist `unfrozen` icinde; kapi "test sayisi azalmadi" olcer (`ci_regression.txt` asgarisi) ama "assert gucu azalmadi" olcmez. Bu deltada sayi sabit (42) kaldigi icin kapi gormez. Pre-existing; bu PR exposure'i artirmiyor (yalniz 2 satir normalizasyon). -> D-24x aday: test dosyalari icin ayri kategori tavani ya da assert-diff denetimi.
2. **`[CAPABILITY_GAP: review_provenance]`** (D-220): review kaydinin kokeni mekanik kanitlanamaz; `report_sha256` yalniz tutarlilik olcer. Bu turda kayit/rapor bayt-esit cikti, yani tutarlilik korunuyor. Pre-existing. -> D-24x aday: review kaydinin CI tarafindan uretilmesi.
3. **`[CAPABILITY_GAP: branch_protection_yok]`**: master'da pre-existing; bu delta workflow/kapi dosyalarina dokunmuyor, exposure artmiyor.
4. **Squash-merge sonrasi `reviewed_sha` master tarihinde bulunmaz** — yapisal sonuc, bulgu degil. Zincirdeki ara kayitlarin (on inceleme / kod incelemesi turlari) eski SHA tasimasi durenksiz ara durumdur; nihai kayit kapanis commit'inde son tur raporuyla degisir.
5. **`realpath` normalizasyonunun gerekcesi (8.3 kisa ad) dogrulanabilir bir olcumdur** ancak bu turda Windows CI kosulmadi; gerekce metni `[ESTIMATED]` degil "olculdu" diyor ve olcum ciktisi repoda yok. Kucuk kayit disiplini notu; bulgu degil.

## C) Sonuc

YUKSEK: 0 ORTA: 0 DUSUK: 1

Incelenen tam SHA: `4d26a3d12c7b859927c94b7a4ce46777f5490c75` (base `66ca9285fd0ca0f770d5689d0e080159490c8a5a`).
onceki sayimlar: yuksek=0 orta=2 dusuk=3 (kayitli onceki tur, `66ca9285fd0ca0f770d5689d0e080159490c8a5a` agaci). Bu turda onceki iki orta madde kapandi: O-1 (kapanis-disi degisiklik) bu deltada yalniz kapanis artefaktlarina dokunuldugu icin ortadan kalkti; O-2 (kaydin kosulu kapali gostermesi) `D-250-review.json` `not` alaninda kosul ACIK beyan edilerek giderildi.

Merge tavsiyesi: **YUKSEK/ORTA bulgu yok; bloklayici engel yok.** Kosullar (bloklayici degil): (1) nihai review kaydinin `reviewed_sha`'si bu agaci (`4d26a3d12c7b859927c94b7a4ce46777f5490c75`) kapsamali ve rapor metni `tools/test_pilot_genel.py:543-544` realpath degisikligini anmali; (2) `D-250-review.json` icindeki ACIK KOSUL (windows CI `test_r13_gercek_esdegerlik` PASS + run URL) merge oncesi kapatilmali ya da acik kalacaksa operator bunu bilerek kabul etmeli; (3) D-1 duzeltmesi sonraki tura birakilabilir. Merge kullanicinindir (C-1).

## D) KANIT

komut: git rev-parse HEAD && git diff --name-status 66ca9285fd0ca0f770d5689d0e080159490c8a5a..4d26a3d12c7b859927c94b7a4ce46777f5490c75 | exit: 0
komut: sha256sum superagent/03_briefs/D-250_INDEPENDENT_REVIEW.md && git show 66ca9285fd0ca0f770d5689d0e080159490c8a5a:superagent/03_briefs/D-250_INDEPENDENT_REVIEW.md | sha256sum | exit: 0
komut: sed -n '525,560p' tools/test_pilot_genel.py | exit: 0
komut: grep -c "def test_" tools/test_pilot_genel.py && grep -n "test_pilot_genel" scripts/ci_regression.txt && grep -n "realpath" tools/test_pilot_genel.py tools/office_pilot.py | head -20 | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
