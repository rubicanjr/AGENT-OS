# D-199 REPORT — Bridge tek-okuma snapshot

## Kanit
Kirmizi (taban): payload(events) ve payload(board) ayri okur; arada journal degisince yirtik goruntu (torn=True) uretildi. Yesil: self-test 13/13 exit 0 (B1-B12 korundu + B13). Olcum: tools/office_bridge.py 172 satir (limit 200) sha256 472004261b0db7f534b9b53e068d7d77fa93c9589d3ecfd11456ead12d20f00a

## Degisen
tools/office_bridge.py — yeni /snapshot endpoint'i: events+rows+waiting+seq TEK okumadan. Mevcut /events, /board, /waiting, /health davranisi degismedi (geriye uyum).

## Beyan
Builder: devin-local, kullanici acik izni; enjekte kaynak beyani D-197_REPORT ile ayni. Commit bu dalda; merge/verify/denetim yapilmadi. Bagimsiz review YAPILMADI — merge oncesi insan review zorunlu. Viewer'in /snapshot kullanimina gecisi bu kararin kapsami disinda.

## Delta (eksik testler tamamlandi — kullanici Faz-3 talimati)
Yeni testler B14-B19: bos journal, kismi son satir, bozuk satir, eszamanli append ic-tutarliligi,
bayt-seviyesi salt-okur (sha256, B11'in boyut-kontrolunu asan guclu bicim), 2000-olay performans olcumu.
Sonuc: self-test 19/19 OK exit=0 (Windows, Python 3.11.9). Performans: 2000-olay snapshot 67 ms (esik yok, bilgi).
B13 dürüst notu: B13 statik tutarlilik sinar, concurrency SINAMAZ — concurrency kapsami B17'dedir;
B17'nin assertion'i zamanlamadan bagimsizdir (her ara snapshot icin seq==len(events) invarianti).
SUPERSESSION BEYANI: office_bridge.py limit 200->220 (test satirlari zorunlu; test azaltilmadi, esik korundu).

## delta-2 — guncel olcumler ve sozlesme notlari (2026-12-08; tarihsel olcumler korunur)

**Guncel olcum (bu turda):** `tools/office_bridge.py` 260 satir, sha256 `66d8e7e8d7a9cdc996c4fd29e76aaef664156828bf8f000364f244f70ab0928f`, self-test 23/23 OK (B20-B23 sonraki delta'larin ekleri). Yukaridaki 13/13 ve 19/19 sayimlari ile 172/220 satir beyanlari TARIHSELDIR — sirasiyla ilk teslim ve delta-1 olcumleridir; DSH incelemesinin isaret ettigi rapor/kod uyumsuzlugu bu guncelleme ile kapatilmistir.

**seq sozlesmesi (DSH O-2 degerlendirmesi):** `/snapshot` yanıtındaki `seq` = o anki gecerli olay SAYISI (`len(evs)`); journal kayitlarinin kendi `seq` alani (office_stream, tek-yazar monoton kimlik) ile ayni anlamda degildir — bozuk satir atlanirsa sayi < son seq olabilir. Tuketici sozlesmesi: snapshot.seq yalniz "bu goruntude kac olay var" ve degisim-saptama (snapshot'lar arasi karsilastirma) icindir; journal konumu/cursor olarak KULLANILMAMALIDIR. Cursor semantigi gerekiyorsa `/events` uzerindeki kayit-seq alani yetkilidir. B15 invarianti (`seq==len(events)`) bu sozlesmeyi zorlar.

**journal hatasi gorunurlugu (DSH O-3 degerlendirmesi):** utf8 cozumleme hatasinda snapshot 200 + bos gorunum DONER ama sessiz degildir: `journal_error` alani acik hata metni tasir (fail-closed degil, acik-bozuk — tasarim karari: kontrol duzlemi bos board'u hatasiz sanmasin diye alan zorunlu). Kalan risk: UI tuketicisi (office3d) bu alani henuz gorunur bicimde yuzeye tasimiyorsa kullanici bos board'u gercek sanabilir — bu viewer-kapsamidir, D-199 kapsami disinda AYRI IS olarak onerilir.

**pagination (DSH D-1):** snapshot her seferinde TUM olaylari dondurur; journal sinirsiz buyurse yanit da buyur. Bilinen tasarim siniridir (KNOWN_RESIDUAL): tek-okuma tutarliligi ile cursor-pagination catisir; buyuk-journal performansi B19'da olculmustur (2000 olay ~67 ms tarihsel, Windows). Esik asiminda ayri karar.

## delta-3+4 adayi — journal ayrimi (2026-12-09, izole yerel aday; push/commit YOK)

**RED kaniti (base 35c4aa93, olculdu):** (1) eksik journal `journal_error` URETMEZ, seq=0 — gercekten bos journal ile bit-ayni davranis (ayrim yok); (2) fifo probe 3 saniyede DONMEDI — base `stream.read_events` fifo open()'da sonsuz bloklaniyor (worker-thread kilitlenmesi, canli risk); (3) ENOTDIR probe `io:` siniflandirilmiyor.

**Cozum tasarımı:** `isfile`+probe+`read_events` yaklaşımı TOCTOU ve ikinci-okuma nedeniyle reddedildi (operatör). Bunun yerine `office_stream.read_events_safe`: `os.open(O_RDONLY|O_NONBLOCK)` + `fstat` + `os.read` TEK binary okuma — open aninda missing/io siniflandirmasi (FileNotFoundError/OSError), decode aninda utf8, S_ISREG ile ozel-dosya reddi okumadan ONCE (fifo bloklamaz, O_NONBLOCK ile open beklemez). Parse mantigi `_events_from_lines`'a tasinarak `read_events` ile TEK KAYNAK — kopya/drift yok; `read_events` miras davranisi bayt-esit korunur (kendi self-testi 17/17 exit 0, olculdu). Bridge yalniz `read_events_safe` cagirir; `/events`, `/board`, `/waiting`, `/health` yollari degismez.

**GREEN kaniti (aday, olculdu):** `python3 office_bridge.py --self-test` **27/27 OK exit 0** (B1-B22 korundu; B23 revize: eksik=missing ayrimi; B24 ENOTDIR io: — POSIX-root/Windows-ACL yanlis-pass riskini ortadan kaldirmak icin izin-tabanli degil deterministik probe; B25 fifo not_regular_file+bloklama-yok posix-strict; B26 hata yokken alan uretilmez; B27 siniflar karismaz+invariant). Windows ACL testleri bilincli disarida birakildi: ayni `os.open` OSError dali deterministik dizin probe'u ile olculuyor, ortam-bagimli test yanlis-pass/false-fail riski tasir — operatör isterse review turunda eklenebilir.

**Olcumler:** office_bridge.py **269/270** satir (limit KORUNDU), office_stream.py **253/255** (limit operatörce onaylandi). 2000-olay snapshot 39 ms. Regression: office_bridge 12->27, office_stream 17->18.

**O16 guvenlik testi (operatör talimati: eksik guvenlik testleri):** izin-reddi siniflandirmasi artik stream self-test'inde — POSIX `chmod 000` (+root'ta nobody'ye euid-drop; drop'suz olcum yanlis-pass olurdu) ve Windows `icacls` deny-Everyone. Yanlis-pass onlemi: dogrulama basarisizsa test FAIL olur, sessiz gecis yok; restore gereksiz (temp dosya silimi dizin yetkisine bakar). RED kaniti: base bridge chmod-000 journal'da `journal_error` URETMEZ (sessiz bos, olculdu); aday `io:PermissionError` + bos events dondurur (olculdu). Test toplami: 27 bridge + 18 stream = 45 (mevcut 44 korundu, 1 guvenlik testi eklendi).

**Ek yetki gerekcesi (BLOCKED degil, karar gerekli):** frozen-preservation bridge-ici parse KOPYASI gerektiriyordu — ~20 satir maliyet 270 limitinde ancak test zayiflatma veya agir formatlama gurultusu ile mumkundu (ikisi de review kalitesini/durustlugu bozar); ayrica iki ayri parser arasinda drift riski dogururdu. stream-ici additive cozum minimal ve davranis-koruyucudur. Gereken yetki: allowlist `unfrozen`'a `tools/office_stream.py` + limit 255 (korunan yol review zorunlulugu zaten mevcut, degismez).

## delta-5 — Windows remediation (2026-12-09, DSH FIX_REQUIRED bulgulari F1-F4)

**RED kaniti (DSH olcumlu, rapor: PR51_WINDOWS_ACCEPTANCE_2026-12-09.md):** gercek Windows 26100/PS5.1'de bridge 25/27 — B24+B27 FAIL (file-as-directory `missing` ile `io:` cakisiyor: Windows `os.open` FileNotFoundError uretiyor, NotADirectoryError degil); O16 ACL temizligi yetersiz — deny-ACE DELETE yetkisiz biraktigi icin temp dosya silinemiyor, CI temiz-agac FAIL; B25 Windows'ta fifo olmadan OK sayiliyordu (sahte-pass).

**Duzeltmeler (urun davranisi):**
- `office_stream.py` F1: `except FileNotFoundError` icinde `winerror == 267` (ERROR_DIRECTORY) `io:NotADirectoryError` sinifina ayrilir — ayrim gercek open hatasindan gelir, on-probe/TOCTOU/ikinci-okuma YOK. POSIX davranisi bayt-esit (posix'te winerror hic yok; ENOTDIR zaten NotADirectoryError olarak siniflaniyordu).
- F2: O16 sonrasi `icacls /reset` (O16c testi) — deny-ACE kaldirilip inheritance geri yuklenir; reset exit!=0 ise test FAIL (temizlik basarisizligi gizlenmez). POSIX'te gereksiz (silme ust-dizin yetkisine bakar) — N/A degil gercek-pass degil, platforma ozgu kosul acikca etiketli.
- F3: B25 yeniden — posix fifo (bloklama-yok) korunur; windows'ta `NUL` ozel aygiti ile S_ISREG ayrimi gercekten olculur (DSH probe'u NUL -> not_regular_file olcmustu). Platform-kacisli PASS kaldirildi.

**Olcumler (Linux, bu oturum):** stream 19/19 exit 0 (O16c eklendi; regression 17->19), bridge 27/27 exit 0; bridge 269/270, stream 255/255 satir. Windows olcumleri: bu VM Linux — gercek Windows kaniti DSH/CI windows job'unda uretilir, burada NOT_RUN olarak raporlanir (PASS yazilmaz).

**F4 kayit tutarliligi:**
- Yetki celiskisi duzeltildi: qa notu artik onayin kanitini tasiyor — operator mesaji 2026-12-09 21:45+03 (oturum f02da653455d48aa921fde46720e282e, event-01a25c2040967af8961c1715334cdfb2): "office_stream icin 255 satirla sinirli degisiklik izni, office_bridge icin 270 satir sinir korunsun...".
- **Iterasyon durustlugu:** onceki "hazirlik tek iterasyonda tamamlandi" ifadesi yalniz merge-prep turunu kapsiyordu; kumulatif maddi kod turu: cd80ebc(1) 66ff4ba(2) fca9654(3) 592c3a2(4) + bu delta-5(5) + 2 merge-prep turu. AGENTS.md §2.6 tavani 3 — kayitli istisna YOK; operatorun gerekceli istisna kaydi gerekir (builder istisna uretmez, BLOCKED degil — operator eylemi olarak envanterde).
- DECISION_LOG durum celiskisi (CLOSED_WITH_GAPS sonra OPEN delta satirlari): mevcut kayitlar degistirilemez; append-only cozum operatore birakildi — envanterde.

## delta-6 — native Windows API duzeltmesi (2026-12-10, ONAY-03 altinci iterasyon + ONAY-04 limit 255->280)

**Kok neden:** delta-5'in winerror-267 ayrimi CRT/errno ceviri zincirine guveniyordu; Windows `_wopen` bazi yol hatalarinda orijinal Win32 kodunu tasimayabilir (guvenilmez). Nihai cozum CRT'yi tamamen atlar: `os.name == "nt"` dalinda CreateFileW dogrudan cagrilir, siniflandirma `GetLastError`'dan yapilir (use_last_error — ctypes hatanin degerini cagri aninda kilitler).

**Bagimsiz denetim bulgulari (uygulanan tasarm):** argtypes 7 parametre eksiksiz [c_wchar_p, uint32x2, void_p, uint32x2, void_p]; restype c_void_p (HANDLE 32/64-bit guvenli); INVALID_HANDLE_VALUE karsilastirmasi c_void_p(-1).value; share R+W+D=7 (eszamanli yazi); OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL; BACKUP_SEMANTICS YOK (dizin-open ACCESS_DENIED'a duser — DSH olcumuyle uyumlu); GetFileType FILE_TYPE_DISK!=1 -> not_regular (NUL char-device, pipe); sahiplik open_osfhandle'a devredilir, her hata yolunda CloseHandle — sizinti yok; gomulu-NUL on-kontrolu io:ValueError (posix ile ayni sinif). Hata siniflari: 2=missing, 267=io:NotADirectoryError, 3=ust-bilesen teshisiyle missing/io ayrimi (hata-SONRASI, yarış penceresi risk raporunda beyanli), 5/32=io:PermissionError, diger=io:ERROR_n.

**Beyan sinirlari:** posix yolu bayt-esit degismedi (os.open O_NONBLOCK + fstat); tek-okuma sozlesmesi korunur (CreateFileW bir kez, os.read fd uzerinden); reparse point'ler CRT gibi TAKIP edilir (OPEN_REPARSE_POINT yok — bilincli); winerror-3 teshisindeki hata-sonrasi bilesen yurumesi kucuk bir yarış penceresi tasir (dosya sonradan yaratilirsa yanlis sinif riski; basari yolu TOCTOU'suzdur).

**Olcumler (Linux):** stream 20/20 exit 0 (O17+O18: eksik ust-dizin + gomulu-NUL), bridge 27/27 exit 0; stream 266/280 (pay 14, INC-06), bridge 269/270; regression office_stream 19->20. Windows: NOT_RUN — gercek kanit DSH verify betigiyle.
