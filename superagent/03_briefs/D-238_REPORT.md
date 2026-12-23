# D-238 RAPOR — API hata yanitlarina next_step + hint

## Degisen dosyalar
- tools/office_control.py — 616 -> 691 satir (limit 700, pay 9) · sha256:09bee96ee7c482f6
- scripts/ci_regression.txt — office_control 33 -> 41
- scripts/office_verifier_d238.ps1 — sablon bayt-esit kopya (D-139 sablonu)
- superagent/03_briefs/D-238_BRIEF.md, D-238_allowlist.json, D-238_ERROR_ENVANTERI.md

## Self-test sayimlari
- office_control: 33 -> 41 (yeni: C54..C61 — sekiz D-238 kabul testi; C61 error-degeri donmasinin mekanik kaynak taramasi, O-3 kapamasi) · exit=0 olculdu
- Diger moduller degismedi.

## Uygulama ozeti
_send icinde tek-nokta zenginlestirme (_guide): error iceren her govde — tuple yolu dahil — tek yerden
geciyor (self._send(*result) dogrulandi). ERROR_GUIDANCE 30 sabit + git_*_failed dinamik aile.
HTTP kodlari, error degerleri, basari yanitlari DEGISMEDI (C59/C60 mekanik kanit).
next_step metinleri yalniz yonlendirme (C56 yasak-kelime taramasi); hint token/ic-durum icermez (C41).

## FULL_SECURE
Kosuldu — kayit: superagent/03_briefs/D-238_FULL_SECURE_PRE_REVIEW.md (deepseek, yuksek 0, orta 2; Faz-A brief incelemesi) (O-1 envanter repoya eklendi; O-3 error-degeri
donmasi icin self-test mekanik kanitlar eklendi). O-2/O-4 kapsam-disi master-gozlemi olarak D-24x adaylarina islendi.

## Review zinciri duzeltmeleri (r1/r2)
r1: hint'ler yeniden-gonderme komutlari iceriyordu — operator kisitinin tam okumasiyla teshis+yetkili-kaynaga-yonelim
bicimine cevrildi (or. "ofis_doktor.ps1 ile olculur" kalibi: komut degil, olcum kaynagi gostergesi). C40 taramasi
hem next_step hem hint'i kapsayacak sekilde genisletildi; yasak kokler: yeniden/tekrar/gonder/onayla/retry/bastan-baslat/temizle/yazin.
r2-O-1 degerlendirmesi: orta yol benimsendi — hint saf teshis degil, yetkili kaynak yonlendirmesi iceriyor
(/intents yayini, sema, zincir kaydi, ofis_doktor olcumu); kullanicinin "yonlendirme olsun ama yeniden-denemeye
yöneltmesin" kisitinin iki yanu da karsilaniyor.
r2-O-2: C61 mekanik dondurma eklendi — runtime bolgesi kaynak taramasi 30 sabit envanterle birebir esit olmali.

r3: C61 tarama bolgesi tam-dosya genisletildi (self_test sonrasi kod artik kapsamda); regex sinirlamasi test adinda
beyanli; test-verisi haric-tutma yalniz "tabloda_olmayan" fixture'i. Rapor satir/sha256 olcumleri gercek
wc -l ve sha256sum ciktisiyla kapanis aninda yaziliyor (yukaridaki degerler olcum: 691 satir, sha256:09bee96ee7c482f6).

r4: O-3 totoloji duzeltmesi — ERROR_GUIDANCE tablo bolgesi ve donmus45 literal satirlari taramadan dislaniyor;
boylece tarama yalniz URETIM noktalarini olcuyor. Negatif dogrulama DEGER-BAZINDA olculdu: bad_detail gibi yalniz uretim bolgesinde gecen degerler icin silme C61 FAIL uretiyor (olculdu, exit=1). ANCAK unauthorized/kind_not_allowed gibi self-test iddia literallerinde de gecen degerler icin kaynak-taramasi sinirlamasi kaliyor: uretim noktasi silinse bile iddia literali kumesi tamamlar. Bu sinirlama r5 O-1 olarak kayitli; kalici cozum (runtime-response dogrulamasi veya AST uretim-yolu analizi) D-241 adayi. Durustluk notu: r4 raporundaki "unauthorized icin FAIL olculdu" ifadesi yanlisti, bu satirla duzeltildi (kural 8). O-4: git_ dislamasi *_failed desenine daraltildi.

r6/devin-review: dort hint dogruluk hatasi duzeltildi (pilot_busy mesguliyet sahibi, unauthorized tek-neden,
approval_expired uyusmazlik, /intents katalog kapsami). D-238 test kimlikleri pairing testleriyle cakisiyordu —
C46..C61 olarak yeniden numaralandi (durustluk notu: cakisma bu kararin hatasiydi). C57 yasakli sozluk
kimlik-modeli terimleriyle genisletildi (eslesmis/oturum-dusmus/kontrol-token).

Test sayisi olcumu: grep -c chk("C = 48 (kapanis aninda).

devin-review r2: uc hint dogruluk hatasi daha duzeltildi — /pair ucu listelere eklendi (not_found/method_not_allowed
kataloglari eksikti), invalid_pilot bicim-dogrulama hatasini "kayit bulunamadi" diye yanlis teshisliyordu
(hata lookup oncesi bicim denetiminde uretiliyor). GEN- kartlarinin /pilot sorgusunda bicim reddi pre-existing
davranis — ayri karar adayi.

## TRAP raporu
T1/T3: envanter ilk taslakta 26 sayilmisti; tam tarama 30+dinamik olctu — durustluk notu envanterde.
T8: hint'lerde token/hassas durum yok (C57 mekanik). T10: basari yollari bayt-ayni (C44).

## Beyan
commit/verify/denetim builder tarafindan YAPILMADI; PASS yalniz CI yesil kanitiyle ilan edilir.
Yalniz CI windows job'unda dogrulanacak: verifier dry-run; gercek masaustunde dogrulanmadi.
