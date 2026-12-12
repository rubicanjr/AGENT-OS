# D-203 REPORT — ofis_servis bayat-kayit kilidi fix

## Canli kanit (olay)
Bridge oldu; Windows PID'i WUDFHost sistem surecine verdi. ofis_servis --baslat: pid erisim-reddi + port KAPALI olmasina ragmen servis hic baslatilmadi — kullanici terminal acmadan kurtulamiyordu. Elle arsivleme sonrasi bridge basladi (sistem su an CANLI: 8765/8767/8899 up).
## Fix
scripts/ofis_servis.py _baslat: ERISIM + port ACIK -> eski temkin aynen (cift-baslatma yok). ERISIM + port KAPALI -> kayit ofis_pids_stale.jsonl'e arsivlenir, servis baslatilir. Port-kapali olcum surecin canli/olu durumunu KANITLAMAZ; ERISIM'de mevcut surecin durumu belirsizdir ve kayit ancak "bayat sayildi" diye siniflanir. Arsiv yazimi basarisizsa guncel davranis FAIL-CLOSED'dir: kayit korunur, servis baslatilmaz. KAPATMA tarafi DEGISMEDI (S24 yabanci surece dokunmama korumasi canli dogrulandi: WUDFHost hayatta kaldi).
## Testler
- S27 orijinali KORUNDU (senaryosu zaten port-acikmis — yabanci p3'u tutuyor, bu oturumda kesfedildi).
- S33 yeni: ERISIM+port ACIK cift-baslatma yok. - S34 yeni: ERISIM+port KAPALI gercek olay senaryosu.
- RED-GREEN: fix oncesi S34-senaryosu FAIL (servis baslatilmadi), fix sonrasi PASS.
- SELFTEST 34/34 PASS exit=0 (Windows).
## Test tuzaklari (ders)
1) global surec_zamani=ERISIM patch'i yeni servisin canlilik kontrolunu zehirliyor — secici patch sart. 2) yabanci test sureci p3 portunu TUM suıte boyunca acik tutuyor — port-kapali senaryo icin taze port gerekir. 3) dizin/port isim cakismasi FileExistsError.
## Gaps
Gercek Linux kosusu yapilmadi (ARM64 deployment'ta). KAPATMA tarafindaki erisim-reddi kilidi bilincli korunuyor: yabanci surec asla olmez ama bayat kayitli servis ancak OFIS_AC ile temizlenir — kabul edilen tradeoff. commit/verify/denetim yapilmadi; BUILDER_SELF_TEST.
## CI duzeltme (delta-2)
- Windows CI FAIL kok-neden: sablon verifier yalniz tools/ modullerini cozer; ofis_servis scripts/ altinda -> MISSING. Red: CI 47130447568 + yerel repro. Delta-2 scripts/ fallback denemesi D-167 verifier_copy_check'e takildi (sablon-turevi bayt-esitlik zorunlu, sapma mekanizmasi YOK) -> geri alindi. Kalici cozum (delta-3): verifier byte-esit sablon + allowlist tests=[]; ofis_servis self-test kaniti zaten CI'in dedicated `ofis_servis --self-test` adiminda ubuntu+windows'ta zorlaniyor (ci_verify.sh:39 / ci_verify.ps1) -> zayiflama YOK, duplikasyon kaldirildi. Green: copy_check PASS + dry-run PASS checks=9.
- DERS: scripts/ modulleri verifier tests listesine GIREMEZ (sablon sozlesmesi); kanit CI dedicated adimindan gelir. Sablona scripts/ destegi eklemek ayri karar gerektirir (korunan yol).

## Adversarial review delta-4 (6 bulgu siniflandirmasi)
- B1 DOGRULANDI+düzeltildi: arsiv OSError yutulup 'arsivlendi' deniyordu (sahte kanit). Red: S35 FAIL -> fix (durust mesaj) -> S35 OK, 35/35 PASS. Limit 640->660 supersession beyanli.
- B2 KISMEN DOGRULANDI: ERISIM+port-kapali kanit degil, bilincli tradeoff (kod yorumunda beyanli). Ek sinyal yok: ERISIM'de olusturma zamani sorgulanamaz. Kullanici-prosesi normalde sorgulanabilir -> ERISIM pratikte yabanci/sistem pid'i demektir; kabul edilen risk olarak belgelendi.
- B3 KISMEN: yavas-baslatma korumasi zaten var (canli+port-henuz-kapali -> 'yeniden BASLATILMADI', S-testli); paralel baslatma Kilit ile korunuyor (S19 6-es-zamanli testi mevcut); bind yarisi sonrasi olu surec kaydi temizleniyor (satir ~311). Yeni bosluk bulunamadi.
- B4 DOGRULANDI (GAP): baslatma sonrasi readiness dogrulamasi YOK — surec canliligi != servis hazirligi. Kapsam disi birakildi (ayri karar adayi: baslat-sonrasi /health probe).
- B5 DOGRULANDI (belgelendi): tests=[] verifier artefaktinda kanit boslugu yaratir; CI dedicated adimi (ubuntu+windows) kapatir, role_gate yerel akisi etkilenmez (verifier -DryRun CI'da kosar). Kabul edilen taviz, sablon degisikligi ayri karar.
- B6 DOGRULANDI (CAPABILITY_GAP: otomatik_recovery_tetikleme_yok): D-203 recovery FONKSIYONUNU duzeltti; tetikleyici (watchdog) YOK — kullanici hala OFIS_AC kosmali. Ayri karar adayi.

## delta-5 — kayit butunlugu sozlesmesi (adversarial R3)
- B1-devami PARTIALLY_FIXED idi: arsiv OSError'de bayat kayit hicbir yerde saklanmadan dusuyordu -> sahiplik kaniti kaybi.
- TARIHSEL sozlesme (delta-6'da gecersiz/kaldirildi): arsiv basarili -> kayit jsonl'de; arsiv BASARISIZ -> bayat kayit yeni servis kaydina onceki_bayat olarak gomulurdu, ofis_pids.json'da dayanikli kalirdi. Hicbir senaryoda sessiz kayip yoktu.
- Belirsizlik durustlugu: mesaj 'bayat sayildi (sorgulanamadigi icin durumu belirsizdi)' — kesinlik iddiasi yok. S34 esdeger-sart guncellemesi beyanli.
- Red-green: S36+S36b FAIL -> fix -> 37/37 PASS exit=0. Yabanci surece dokunulmuyor (S36b olcmu).
- Limit 660->700 supersession beyanli. Kapsam disi birakilan testler: disk-dolu/kismi-yazma enjeksiyonu (dizin-yolu yontemi erisim/hata sinifini kapsiyor; kismi yazma OS-seviyesinde ek enjeksiyon gerektirir — aday backlog).

## delta-6 — dayanikli kayit sozlesmesi (adversarial R4, 4 bulgu)
- 4 bulgu DOGRULANDI: bayatlar sozlugu yalniz bellekteydi; Popen-hatasi/erken-olum/port-yarisi/baslatici-cokmesinde kanit kayboluyordu.
- Yeni sozlesme: ARSIV-FIRST + FAIL-CLOSED. Kanit once dayanikli yazilir; arsiv yazilamazsa kayit KORUNUR ve servis BASLATILMAZ (kullanici direktifi: belirsizlikte fail-closed). onceki_bayat gomme gereksizlesti, kaldirildi.
- Red-green: S35/S36/S36b FAIL -> fix + test-akisi duzeltmesi -> 37/37 PASS exit=0. Test tasarim hatasi da bulundu: S35-S36 arasi stray pid_yaz kaydi siliyordu (izole repro implementasyonun dogru oldugunu kanitladi).
- Kapsam: 37/37 regresyon korundu, hicbir test zayiflatilmadi; S36 placeholder yerine gercek iyilesme-aki testi yazildi.
## delta-7 — DSH O-1/O-2 duzeltmeleri
- O-1: erisim+port-kapali yolunda kayitlar.pop KALDIRILDI — basarisizlikta (Popen OSError/erken olum) eski kayit dosyada kalir, OFIS_KAPAT kaybi yok; basarili baslatmada yeni kayit uzerine yazar. Erken-olum dogrulama yolunda eski kayit geri yazilir. RED: pop geri konunca S38 FAIL; GREEN: 38/38.
- O-2: self-test icinde asgari taban 38 — test sayisi sessizce duserse FAIL. (ci_verify.sh protected: workflow/sub degisikligi AYRI KARAR onerisi.)
- D-1: stale arsiv yaziminda fsync eklendi.
- KNOWN_RESIDUAL: O-3 erisim/port-kapali karari dogasi geregi TOCTOU — port ile pid olcumleri atomik degil; arsiv-first + temkin zaten mevcut, kapatma tarafi degismedi. D-2: stale jsonl buyume siniri yok (dusuk: yalniz erisim-yarisi senaryosunda satir eklenir).

## delta-8 — windows S16 kok neden analizi ve cift fix
- KOK NEDEN (olculdu, ps kaniti): S38 fixture'i pid_yaz ile canli S36 servis kaydini eziyordu -> kapat() sahipsiz kaldi -> servis+pompa yetim (ubuntu'da 4 yetim surec gozlendi) -> Windows'ta acik log dosyasi temp dizin silmeyi engelledi.
- URETIM HATASI (ayni analizde bulundu): servis Popen'i pompa basariliyken reddedilirse pompa.stdin hic kapanmaz -> yetim pompa. Fix: except yolunda stdin close (EOF pompayi serbest birakir).
- S38 artik secici-boom: yalniz servis Popen'i reddeder, pompa gercekten baslar — sahiplik koruma + yetim-pompa yolu tek testte. 38/38 PASS; yeni koşudan yetim surec YOK (ps ile olculdu).

## delta-9 — belirsizlik beyani + port-yarisi/bind kaniti
- Kod yorumu ve Fix sozlesmesi netlesti: ERISIM+port-kapali olcum mevcut surecin canli/olu durumunu KANITLAMAZ; kayit ancak "bayat sayilir". delta-5 `onceki_bayat` davranisi TARIHSEL; guncel arsiv-first FAIL-CLOSED'dir.
- Kanit boslugu vardi: S38 Popen reddini olcuyordu ama port degisimiyle gercek bind/erken-olum yolu ayrica olculmuyordu. S39 eklendi: ikinci kapali olcumden sonra port doluyor, cocuk gercek bind hatasiyla cikiyor.
- S39 sonucu: `baslatildi` mesaji YOK, rapor kodu 1, olu cocuk PID'i kayda girmez, belirsiz bayat kayit `ofis_pids.json`'a geri yazilir; kanit `ofis_pids_stale.jsonl`'de kalir. Linux olcum: 39/39 PASS exit=0.
- Limit 700->720 supersession (olculen 718); test/kontrol gevsetilmedi.

## delta-10 — erken port yarisi FAIL-CLOSED duzeltmesi
- RED: S40 gosterdi — port ikinci kontrolden once dolarsa kod kaydi `kayitsiz` sayip aktif PID dosyasindan dusuruyor ve rapor kodu 0 kaliyordu (sahiplik belirsizligi kaybi).
- FIX: `ad in eski` yolu eklendi — port baslatma sirasinda acilirsa kayit KORUNUR, yeni servis BASLATILMAZ, rapor kodu 1 olur; kayit `kayitsiz` sayilmaz. GREEN: 40/40 PASS exit=0.
- Limit 720->750 supersession (olculen 742); test/kontrol gevsetilmedi.
