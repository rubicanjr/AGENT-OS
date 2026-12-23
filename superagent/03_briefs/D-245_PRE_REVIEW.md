# D-245 FULL_SECURE ON-INCELEME (uygulama oncesi tasarim incelemesi)

## Gercek Durum (kanita bagli)

Incelenen SHA: `01528e18c6e385ae16ec358fa6f4903fd23b67d3` (base: `d-244-kalici-oturum-anahtari`).
PR farki yalniz 3 yeni dosya: `scripts/office_verifier_d245.ps1` (121 satir), `superagent/03_briefs/D-245_BRIEF.md` (69), `superagent/03_briefs/D-245_allowlist.json` (39). Kod, test ve rapor henuz BILEREK yok; bu turda olculen sey TASARIM metnidir.

Olculen mevcut taban (D-244):
- `revoke_all` bugun "once sil, sonra yayinla": `os.unlink(store_key_path())` + `os.unlink(default_store())` -> gecici damga -> `os.replace` (`tools/office_pairing.py:83-95`). Brief'in N-3 kok neden iddiasi DOGRU.
- Damga olcumu `_stamp` = `(st_mtime_ns, st_ino, st_size)`, yalniz `os.lstat` (`tools/office_pairing.py:51-56`); icerik okunmuyor -> brief T-2/T-4 iddialari bugun icin dogru.
- `Pairing.__init__` `revoke_path=None` varsayilani (`tools/office_pairing.py:98-102`); `make_server` parametreyi tasiyor (`tools/office_control.py:447-449`); tek gercek cagri acikca veriyor (`tools/office_control.py:692`).
- `_check_revoked` damga degisince `sessions` + `store_key` rotasyonu yapiyor (`tools/office_pairing.py:185-190`); `redeem`/`active`/`authorize` ucluyor da cagiriyor (170, 204, 222).
- `office_control.py:281` `pairing.sessions`'a `with pairing.lock` altinda dogrudan erisiyor, `_check_revoked` cagirmadan.
- Verifier d245, d139'un kopyasi: `diff` yalniz 2 satir (baslik + `$did`) -> "bayt-esitse korunan yol sayilmaz" kuraliyla uyumlu, kapida zayiflatma YOK.
- `scripts/ci_regression.txt` 29 satir (limit 50); `office_pairing`, `test_pairing_store`, `office_control` tabanda. Satir sayilari: `office_pairing.py` 307 (limit 320), `office_control.py` 699 (limit 700), `test_pairing_store.py` 324 (limit 370) -> pay birakilmis, limit artirimi yok.
- Uc kod dosyasi da korunan yolda (`scripts/ci_protected_paths.txt:7,38,39`) -> nihai bagimsiz review kaydi zorunlu; bu tur on-incelemedir.

Yon dogru: D-245 exposure'i ARTIRMIYOR, azaltiyor (iptal varsayilan acik, yarim kalma penceresi daraltiliyor). Asagidaki bulgular "tasarim metni kusuru" sinifindadir; PR yeni yetki yukseltmesi ya da sizma yolu ACMIYOR.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| T-1 iptal basarili gorunup etkisiz kalir | `tools/office_pairing.py:83-95` | damga `os.replace` ile yayin; `_check_revoked` esitlik karsilastirir | ORTA: yayin adimi hata verirse dosyalar silinmis, damga yayinlanmamis olur (O-1) |
| T-2 damga mtime'i gelecege kayar | `tools/office_pairing.py:51-56` | yalniz esitlik; sure hesabinda kullanilmaz | DUSUK: art arda iptallerde mtime sinirsiz ileri kayar (O-3) |
| T-3 token dizinine yazan aktor damgayi degistirir/siler | `tools/office_pairing.py:47-56` | damga silinirse `None != onceki` -> rotasyon (fail-closed) | Kabul: ayni aktor store key'i de okur; yeni yetki yok |
| T-4 varsayilan denetim testleri gercek dizine baglar | `tools/office_control.py:447-449`, `tools/test_office_pilot.py:624`, `scripts/office_control_cors_test.py:49` | yalniz `lstat`, yazma yok | ORTA: iddia "yazma yok" icin dogru ama testler gercek kullanici dizinini OKUR; izolasyon ve determinizm kaybi (O-2) |
| T-5 iptal sonrasi ayni surecte acilan oturum kalici sanilir | `tools/office_pairing.py:185-190` | `store_key` gecici rastgele degere doner, diske yazilmaz | Kabul: N-6 beyani dogru, restart'ta duser (fail-closed) |
| T-6 iptal damgasi DoS/zorla cikis araci | `tools/office_pairing.py:47-56` | yalniz oturum dusurur | Kabul: T-3 kapsaminda beyan edilmis |
| T-7 yarim iptalde canli servis store'u yeniden yaratir | `tools/office_pairing.py:83-95` + `132-158` | anahtar dosyasi silindigi icin restart'ta indeks uyusmaz | ORTA: brief'in siralama gerekcesi bu pencereyi kapsamiyor (O-5) |

## B) Bulgular

### O-1 · ORTA · `tools/office_pairing.py:83-95`
Senaryo: tasarim "once gecici damga, sonra silme, en son `os.replace`" diyor ve "dizin yazilamazsa hicbir dosya silinmeden hata verir" iddiasini kuruyor. Bu iddia yalniz GECICI YAZMA hatasi icin dogru. Gecici yazma basarili, iki `unlink` basarili, sonra `os.replace` basarisiz olursa (hedefte dizin, AV/OneDrive tutamaci, Windows paylasim ihlali) anahtar ve store SILINMIS, damga YAYINLANMAMIS olur; komut hata verir ama acik servis damga degisimini gormedigi icin bellekteki oturumlarla calismaya devam eder. "Iptal basarili gorunup etkisiz kalir" tehdidi tam bu pencerede acik kalir ve R1 testi bunu yakalamaz.
Duzeltme: `os.replace` basarisizsa damgayi ikinci yolla yayinlamayi dene (ayni dizinde farkli ad + `os.utime` ile mtime ilerletme); olmuyorsa "anahtar silindi, damga yayinlanamadi, ACIK SERVISI KAPAT" mesajini zorunlu kilarak exit != 0 ver. R1'e bu ikinci hata enjeksiyonunu ekle. UNVERIFIED (kosulmadi).

### O-2 · ORTA · `tools/office_control.py:447-449` · `tools/test_office_pilot.py:624` · `scripts/office_control_cors_test.py:49`
Senaryo: N-4 `make_server`'in `revoke_path` parametresini kaldirip varsayilani `"auto"` yapiyor. `make_server`'i parametresiz cagiran iki test yolu var (`test_office_pilot.py:624`, `office_control_cors_test.py:49`) ve `office_control.py:480` self-test'i `make_server(0)`. Bunlar artik gercek kullanici dizinindeki `pairing.revoked` dosyasina baglanir: (a) testler kullanicinin makine durumuna gore farkli davranir (determinizm kaybi), (b) gelistirici makinesinde gercek bir iptal damgasi varsa test sirasinda `_check_revoked` store_key'i dondurur ve test nedensiz kirmizi olur, (c) testler kullanici dizinini okur (izolasyon ihlali). Brief T-4 "yalniz lstat, yazma yok" diyerek riski kapatmis sayiyor; okuma da izolasyon sorunudur.
Duzeltme: testlerde acik `revoke_path=None` (ya da `AGENT_OS_TOKEN_DIR` ile gecici dizin) zorunlu kil; `make_server`'a test icin ayri bir `revoke_path` gecisi birak (kaldirma yerine varsayilani `"auto"` yap). R2'ye "test cagiranlari gercek dizine dokunmaz" kontrolu ekle. UNVERIFIED (kosulmadi).

### O-3 · DUSUK · `tools/office_pairing.py:51-56` · brief R3
Senaryo: R3 "damga mtime'i 2 sn'ye yuvarlansa ve inode/boyut ayni kalsa da art arda iki iptal gorulur" diyor. Ama `os.replace` her iptalde YENI inode uretir; `_stamp` inode'u zaten iceriyor, yani mtime artirma fonksiyonel olarak gereksiz ve R3 gercek kod yolunda ULASILAMAZ bir senaryoyu test ediyor (inode ayni kalamaz). Test gecse bile kod yolunu kanitlamaz; ayrica mtime her iptalde 2 sn ileri kayar (sinirsiz drift).
Duzeltme: R3'u "ayni canli `Pairing` nesnesi art arda iki `revoke_all` sonrasi damgayi farkli gorur ve store_key'i iki kez doner" seklinde yaz; mtime artirmayi gerekce olarak koruyorsan drift'i brief'te sinirla (or. `min(prev+2, now+60)`). UNVERIFIED (kosulmadi).

### O-5 · ORTA · `tools/office_pairing.py:83-95` + `132-158`
Senaryo: silme ile yayin arasindaki pencerede ACIK servis `_save` cagirirsa (redeem her zaman yazar, sliding en cok 60 sn'de bir) store dosyasini ESKI `store_key` indeksleriyle yeniden yaratir. Damga yayinlandiktan sonra servis bellekte yeni anahtara doner ama diskte eski anahtarla indekslenmis store kalir; restart'ta anahtar dosyasi yok -> yeni anahtar -> indeksler uyusmaz -> oturumlar duser (fail-closed, kabul edilebilir). Ancak brief'in gerekcesi ("silme ile yayin arasinda acilan servis zaten yeni anahtar uretir") yalniz YENI ACILAN servisi kapsiyor; ZATEN ACIK servisin store'u geri yazmasini kapsamiyor ve komutun "tum oturumlar iptal edildi" ciktisi diskte dogru olmayabilir.
Duzeltme: brief T-1'e bu pencereyi ekle; `revoke_all` sonunda store dosyasinin yeniden olusup olusmadigini olcup cikti metnini kosullu yaz ("store yeniden olusturuldu, restart gerekli"). UNVERIFIED (kosulmadi).

### O-6 · DUSUK · `tools/office_pairing.py:98-102` · brief madde 2
Senaryo: "tum cagiranlar denetimli olur" iddiasi yalniz `make_server` icin dogru. `Pairing(revoke_path=None)` hala acik bir kapatma anahtari ve `office_control.py:449` `Pairing`'i dogrudan kuruyor; ileride biri `None` gecirirse iptal sessizce devre disi kalir ve bunu hicbir kapi olcmez.
Duzeltme: `None` yalniz `store is None` (saf test modu) iken kabul edilsin, aksi halde `ValueError`; self-test'e "uretim yapilandirmasinda revoke_path kapali olamaz" kontrolu ekle. UNVERIFIED (kosulmadi).

### O-7 · DUSUK · `superagent/03_briefs/D-245_allowlist.json:20-28`
Senaryo: `limits` icinde `scripts/office_verifier_d245.ps1: 400` yaziyor ama dosya 121 satir; `D-245_BRIEF.md: 90` iken brief 69. Limitler fiilen tavansiz; verifier ileride sessizce 3 katina cikabilir ve limit kontrolu bunu yakalamaz. Ayrica `unfrozen` icinde `D-245-verify.jsonl` var; gate append-only olcuyor, sorun yok.
Duzeltme: limitleri gercek boyuta yakin ver (or. verifier 130, brief 75) ve pay birakma kuralini (INC-06) limit satirinda gorunur kil. UNVERIFIED (kosulmadi).

### O-8 · DUSUK · `superagent/03_briefs/D-245_BRIEF.md:60-63` (CAPABILITY GAPS)
Senaryo: brief "CAPABILITY GAPS: YOK (yeni)" diyor. Oysa tasarim yeni bir platform bagimliligi getiriyor: iptalin gecerliligi kullanicinin dosya sistemi `os.replace`/mtime davranisina bagli (OneDrive senkron repo, Windows, FAT olasi) ve `_check_revoked` yalniz istek aninda olcuyor — hic istek almayan servis iptali ancak bir sonraki istekte gorur. Bunlar beyan edilmemis.
Duzeltme: `[CAPABILITY_GAP: iptal_damgasi_dosya_sistemi]` ve "iptal, istek aninda olculur; bos servis bir sonraki istege kadar bellekte yasar" beyanini ekle. UNVERIFIED (kosulmadi).

## Kapsam-disi mimari gozlemler (D-24x karar adayi)

- **G-1 (ORTA, D-246 adayi)** · `tools/office_control.py:281-285`: `pairing.sessions` ve `pairing.store_key` `with pairing.lock` altinda okunuyor ama `_check_revoked()` cagrilmiyor. Iptalden sonra bu yol eski oturum listesini/anahtarini gorebilir. Bosluk D-244'te de var; D-245 iptali VARSAYILAN acik yaptigi icin rotasyon yolunun tetiklenme sikligi artiyor (exposure sinirli artis, yeni sinif degil). Oneri: kilit altinda once `_check_revoked()` cagir.
- **G-2 (DUSUK, D-246 adayi)**: `revoke_all` coklu es-zamanli cagrida iki gecici dosya + iki `os.replace` uretir; son yazan kazanir, iki servis de doner. Davranis dogru ama test edilmemis.
- **G-3 (DUSUK, D-247 adayi)**: `load_store_key` anahtar okunamazsa yalniz `[WARN]` basip gecici kipe dusuyor (`tools/office_pairing.py:72-80`). Fail-closed ama operator fark etmez; iptal/anahtar kaybi ile karisabilir. Sessiz gecis yerine tek satir neden kodu onerilir.

## C) Sonuc

YUKSEK: 0 ORTA: 3 DUSUK: 4

Incelenen tam SHA: `01528e18c6e385ae16ec358fa6f4903fd23b67d3` (base `d-244-kalici-oturum-anahtari`).
Uygulamaya gecilebilir mi: **EVET, O-1 ve O-2 kapatildiktan sonra.** Tasarim yonu dogru ve exposure azaltiyor; YUKSEK bulgu yok, kapi atlatma/yetki yukseltme/sizma yolu yok. Ancak O-1 (yayin hatasinda yarim iptal) ve O-2 (testlerin gercek kullanici dizinine baglanmasi) tasarim metninde duzeltilmeden kod yazilirsa, R1/R2 kabul testleri kusuru YAKALAMAZ — bu iki madde brief'e yama olarak girmeli. O-5 ve O-6 beyan duzeltmesi, O-3 test yeniden yazimi, O-7/O-8 kucuk duzeltmeler. Bu bir on-incelemedir; nihai bagimsiz review kaydi (`qa_reports/D-245-review.json`) uygulama sonrasi ayrica gerekir (uc kod dosyasi korunan yolda).

## D) KANIT

komut: grep -n "revoke\|_stamp\|_check_revoked\|def \|mtime" tools/office_pairing.py | head -80 | exit: 0
komut: grep -n "revoke\|make_server\|Pairing(" tools/office_control.py | head -40 | exit: 0
komut: sed -n '40,200p' tools/office_pairing.py | exit: 0
komut: grep -rn "make_server(\|revoke_path" --include=*.py . | grep -v "office_pairing.py" | head -30 | exit: 0
komut: sed -n '1,40p' tools/office_pairing.py | exit: 0
komut: grep -n "limits\|tests\|allowlist\|unfrozen" scripts/ci_gate.py | head -40 | exit: 0
komut: sed -n '45,60p;240,320p' tools/office_pairing.py | exit: 0
komut: diff scripts/office_verifier_d139.ps1 scripts/office_verifier_d245.ps1 | exit: 1
komut: sed -n '41,47p' tools/office_pairing.py | exit: 0
komut: grep -n "self-test\|unittest.main\|__main__\|def main" tools/test_pairing_store.py | head -20 | exit: 0
komut: cat scripts/ci_regression.txt | exit: 0
komut: grep -rn "test_office_pilot\|office_pilot" scripts/ci_verify.sh scripts/ci_verify.ps1 | head -20 | exit: 0
komut: wc -l tools/office_pairing.py tools/office_control.py tools/test_pairing_store.py scripts/ci_regression.txt; grep -n "office_pairing\|test_pairing\|office_control" scripts/ci_protected_paths.txt | exit: 0
komut: grep -n "pairing\.\|_check_revoked\|with self.lock" tools/office_control.py | head -40 | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
