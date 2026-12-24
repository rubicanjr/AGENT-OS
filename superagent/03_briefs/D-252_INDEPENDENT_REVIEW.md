Gercek Durum (kanita bagli)

Incelenen commit: be0dcfba1a07cff8b204c258770a4a764ce3b987 (base 70faf989b827b9dfb93e0d6161211626c236ca47). Kapsam: 11 dosya, +1479/-8. Olculen satir sayilari (allowlist limitleriyle karsilastirildi): tools/office_pilot.py 842/850, tools/office_pilot_kurtarma.py 164/190, tools/test_pilot_kurtarma.py 601/640, tools/office_control.py 752/760, scripts/ci_regression.txt 31/36, scripts/ci_protected_paths.txt 43/45, superagent/10_operations_runbooks/D-210_PILOT.md 93/100, superagent/00_charter/DECISION_LOG.md 351/358. Hicbir limit asilmamis.

Test olcumu (ben kosdum, Linux): python3 tools/test_pilot_kurtarma.py --self-test -> 30 test, 37.450s, OK, exit 0. Test dosyasinda 30 adet test_ metodu var (grep -c = 30), ci_regression.txt satiri 30 ile tutarli. Testler sahte saglayici + sanal saat kullaniyor; gercek ag yok (setUp'ta http.client.HTTPSConnection AssertionError'a baglaniyor).

Kapi girdileri PR'in kendi lehine degismiyor: ci_gate.py:510 korunan listeyi BASE'den (trusted) okuyor, ci_gate.py:456-460 regresyon tabanini origin/master + base birlesimi uzerinden olcuyor ve kuculmeyi reddediyor, ci_gate.py:520 DECISION_LOG'u yalniz append-only ise korunan saymiyor, ci_gate.py:521-523 yeni verifier dosyasini ancak sablonla bayt-esitse korunan saymiyor. scripts/office_verifier_d252.ps1 ile d139 sablonu arasindaki fark yalniz 2 satir (baslik + $did) — diff ile dogrulandi; yani sablon eslesmesi gercek, gizli davranis eklenmemis. tools/office_pilot.py ve tools/office_control.py BASE listesinde zaten korunan (ci_protected_paths.txt:7, :16), dolayisiyla bagimsiz review kaydi zorunlu kaliyor. Kapi atlatma yolu bulunmadi.

Verifier'in kendi fail-closed davranisi: frozen olcumu ci_gate.py --frozen-only cagrisina devredilmis; cagri exit!=0 ise frozen_src_m FAIL (scripts/office_verifier_d252.ps1:57-63). Self-test icin "exit 0 + bos olmayan cikti" sarti var (:88-96) — eski bos-cikti fail-open'u kapatilmis. Journal SHA iki okumada da 64-hex ve esit olmali (:70-84, :99-100). TestDir repo disina cikamiyor (:20-24). Hepsi fail-closed.

On inceleme (D-252_PRE_REVIEW.md) bulgularinin kapanma durumu:
- O-1 (thread baslatma hatasi karti submission_uncertain yapar, soru metnini siler): KAPANDI. _izle ve _surdur ayni _izleyici_hatasi() contextmanager'i ile sariliyor (tools/office_pilot.py:753-769) ve bu contextmanager TUM Exception'i yutuyor; _izle cagrilari try blogunun icinde olsa da istisna disari cikmiyor. test_r20_izleyici_baslatilamaz (tools/test_pilot_kurtarma.py:512-525) RuntimeError, OSError("gizli") ve yazma da basarisiz olan OSError varyantlarini olcuyor; kart IN_PROGRESS/pending kaliyor ve metin_oku SORU donduruyor.
- O-2 (D205 verified'in "normal bitti" anlamina gelmedigi operator-yuzu belgede yok): KAPANDI. D-210_PILOT.md:33-35 adim 7 "D205 karti verified olsa bile yalniz teslim edilen satirlar dogrulanmistir, gorev tamamlanmis sayilmaz" diyor.
- O-3 (dondurulmus test artik collect'i olcuyor, uretim yolu kapsamsiz): KAPANDI. Brief §3(a) "Olcum devri" paragrafi eklendi; test_r16_gercek_gonderim_zinciri_ve_aralik (tools/test_pilot_kurtarma.py:442-467) gercek _izle -> _surdur -> surdur zincirini gercek is parcaciginda kosuyor, collect.call_count == 0 ve bekleme dizisi [5]*120+[30]*10 olarak assert ediliyor.
- O-4 (90 sn olculmedi, yanlis not_created ikinci ucretli oturum acar): KISMEN KAPANDI / beyanli. D-210_PILOT.md:24-26 adim 1 "saglayicida gorev kimligini aramadan not_created secme" diyor; brief §4b "Kapanisa 'saglayicida arandi' beyani eklemek D-254/D-253 adayidir" diyerek mekanik telafiyi bu karara almiyor. [CAPABILITY_GAP: yanlis_kapanis_beyani] beyanli. Mekanik engel yok — kabul edilen risk olarak dogru beyan edilmis.
- O-5 (ayar/ag sinifinda tavan yok, sonsuz 30 sn tarama): KAPANDI (beyan olarak). Brief §1 tablosunda "tavan Yok" korunuyor ama [CAPABILITY_GAP: sinirsiz_bekleme] "Kabul edilen risk" olarak ayri satirda beyan edilmis ve D-210_PILOT.md:36-38 adim 8 operator adimi eklenmis. Asagida ORTA-2'de bu kararin beyan edilmemis bir yan etkisi var.
- D-1 (exit + taninmayan detail tabloda yok): KAPANDI. Brief §4 tablosunda "exit + error veya taninmayan detail -> builder_stopped + uyari" satiri var; kodda erken_bitti False donuyor (tools/office_pilot.py:569-571) ve evaluate son guard'i builder_stopped yaziyor (:625-627).
- D-2 / D-3 (d205_evidence ve json/organization ValueError'inin sinifi): KAPANDI. test_r04_value_error_bozuk_yanittir (tools/test_pilot_kurtarma.py:220) "json, organization ve git/kaynak ValueError'i ayni sinif" diye olcuyor; sinif() ValueError'u "bozuk" sayiyor (tools/office_pilot_kurtarma.py:33-39).
- D-4 (IZLENEN kumesi budanmiyor): KAPANDI. surdur finally icinde IZLENEN.discard(sid) var (tools/office_pilot_kurtarma.py:44-52); test her cikis yolunda kume bos assert ediyor (tools/test_pilot_kurtarma.py:180).

A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Ikinci ucretli oturum acilmasi | tools/office_pilot_kurtarma.py:41-52 (surdur), :126-131 (tara); tools/office_pilot.py:771-800 (_gonder) | Kurtarma modulunde POST yolu yok; fetch yalniz session= ile ve SESSION.fullmatch sonrasi cagriliyor; claim dosyasi + kilit altinda "task in cards" erken donus | ORTA: 90 sn sonra SCHEDULED otomatik submission_uncertain; sid/etiket yok, operatorun tek dayanagi saglayici ekrani (beyanli) |
| Canli gonderimin yarim sanilmasi | tools/office_pilot_kurtarma.py:126-131; tools/office_pilot.py:277-300 (transition), :430-439 (record) | record onceki durumu kilit altinda denetler; gec kalan yazar ValueError alir | ORTA: 90 sn'yi asan POST'ta kart belirsiz olur, kimlik yazilmaz, soru metni silinir (ORTA-1) |
| Iki toplayicinin ayni karti yazmasi | tools/office_pilot.py:430-439, :277-300 | record + transition; test R6 (ayni surec) ve R9 (iki surec, multiprocessing) | Kabul edilebilir; eski kodla acik servis yarisi beyanli [CAPABILITY_GAP: eski_servis_yarisi] |
| Yanlis oturumdan sonuc | tools/office_pilot.py:583-586 (session_id esitligi), :573-581 (cikti_gecerli) | evaluate ilk satirda session_id karsilastirmasi; SESSION kalibi; R11 | Kabul edilebilir |
| Yarim ciktinin basari sayilmasi | tools/office_pilot.py:566-581, :588-591 | GEN yalniz operator_review; D205 verify() kaynaktan yeniden turetir; R5 tablo testi | Kabul edilebilir; D205 verified "gorev tamam" demek degil, runbook adim 7 |
| Sonuc kaybi (ag hatasi) | tools/office_pilot_kurtarma.py:33-39 (sinif), :75-100 (_dongu) | Ag hatasi sayilmiyor, sayac degismiyor; R3/R4/R17 | Kabul edilebilir |
| Sonsuz dongu / istek baskisi | tools/office_pilot_kurtarma.py:75-100, :103-121 (bekci) | 120 turdan sonra 30 sn; bos gunlukte tarama atlanir; 429'da 60-300 katlanma | ORTA-2: ayar/ag sinifinda tavan yok, kart basina kalici is parcacigi |
| Iplik sizintisi | tools/office_pilot_kurtarma.py:44-52, :126-131 | IZLENEN kumesi + finally discard; tara IZLENEN kontrolu | Kabul edilebilir (kume sinirli buyur) |
| Servisin acilamamasi / kilitte takilmasi | tools/office_control.py:745-746; tools/office_pilot.py:753-769 | baslat() try/except icinde; _izle kilit DISINDA cagriliyor (with locked blogu :772-789'da kapaniyor) | Kabul edilebilir; R12 gercek main() alt surecinde olcuyor |
| Sir / yol / hata metni sizintisi | tools/office_pilot_kurtarma.py:20-30 (yaz), :54-63 (_bitis_notu) | Sabit metin + gorev kimligi; hata ayrintisi yazilmiyor; R13 | Kabul edilebilir |
| Journal bozulmasi | tools/office_pilot.py:410-428 (append_card), :33-42 (journal) | LOCK + fsync + scan yeniden dogrulama; kurtarma yalniz record uzerinden yaziyor | Kabul edilebilir; R10 yarim satir/bozuk makbuzda yazma 0 olcuyor |
| Kabul/Ret ve D-251 regresyonu | tools/office_pilot_review.py:14-19, :100-115; tools/office_pilot.py:583-627 | GEN-R TASK_GEN kalibina uyuyor, genel_terminal -> operator_review; R16 GEN-R, R19 inceleme karti | Kabul edilebilir |
| Windows (kilit, ACL, subprocess) | tools/office_pilot.py:148-161 (lock_file), :410-428; tools/office_control.py:101-105 | Mevcut kilit/ACL disiplini degismedi; kurtarma yeni subprocess acmiyor | UNVERIFIED (kosulmadi): Windows'ta cok iplikli kilit davranisi ve ACL suresi olculmedi |
| Bulut toplayici etkisi | tools/office_pilot.py:583-591; tools/office_pilot_cloud.py | Kural evaluate icinde oldugu icin bulut da ayni; R24 | Kabul edilebilir |

B) Bulgular

ORTA-1 · ORTA · tools/office_pilot_kurtarma.py:126-131 (tara, SCHEDULED -> submission_uncertain) + tools/office_pilot.py:771-800 (_gonder) + tools/office_pilot.py:730-746 (submit_general)
Senaryo: canli gonderim POST'u 90 saniyeden uzun surerse (api() her soket adiminda 15 sn sinir kullaniyor, toplam birkac adim + DNS + TLS ile 90 sn'yi asabilir; brief bunu kabul ediyor), bekci ayni karti SCHEDULED gorup ON_HOLD/submission_uncertain yazar. POST sonunda donen sid ile _gonder record(card, "IN_PROGRESS", "pending", "BUILDER") cagirir; record onceki durumu ON_HOLD buldugu icin transition False doner ve ValueError firlatir. Bu ValueError _gonder'in kendi except listesine (:797-799) duser ve orada record(card, "ON_HOLD", "submission_uncertain") tekrar cagrilir; onceki durum artik ON_HOLD oldugu icin transition yine False doner ve bu ikinci ValueError yakalanmaz — _gonder'dan disari cikar. submit_general'in except BaseException dali (:744-746) metin_sil calistirir, yani soru metni diskten silinir, ve istisna HTTP katmanina kadar gider. Sonuc: (a) kart belirsiz, (b) soru metni kayboldu, (c) operator ham hata goruyor. Brief'in [CAPABILITY_GAP: soru_metni_kaydi] beyani yalniz "IN_PROGRESS yazildiktan sonra dogrulama hatasi" tetikleyicisini kapsiyor; bu yeni tetikleyici (kurtarma one gecmesi) beyan edilmemis ve hicbir test bu yolu olcmuyor (R8 yalniz "gec gelen kimlik karta yazilmaz" diyor, metin kaybini ve ikinci record hatasini olcmuyor). Davranis UNVERIFIED (kosulmadi) — cikarim transition/record ve except kapsamindan; 90 sn'yi asan gercek POST uretilmedi.
Onerilen duzeltme: _gonder'in except dalindaki record cagrisini kendi try/except'ine almak (record basarisizsa sessizce cikmak) ve submit_general'de metin_sil'i yalniz kart hic yazilmadiysa calistirmak; R8'e "POST 90 sn'yi asti, kurtarma one gecti -> metin korunur, istisna disari cikmaz" vakasini eklemek.

ORTA-2 · ORTA · tools/office_pilot_kurtarma.py:75-100 (_dongu), :44-52 (surdur), :103-121 (bekci)
Senaryo: "ayar" (PermissionError api_unavailable/quota_unconfirmed) ve ag siniflarinda ardisik tavan yok; surdur her 30 sn'de bir okuma yapar ve toplam sure siniri yoktur. Brief bunu [CAPABILITY_GAP: sinirsiz_bekleme] olarak beyan ediyor, ancak beyan edilmeyen yan etki kaynak tuketimi: bekleyen her kart icin surec basina KALICI bir daemon is parcacigi acilir (IZLENEN yalniz ayni sid'in ikinci izleyicisini engeller, izleyiciyi sonlandirmaz) ve her biri 30 sn'de bir saglayiciya istek atar. Anahtar hic yoksa veya ag kalici olarak yoksa bu durum servis kapanana kadar surer; operator-yuzu tek sinyal 24 saatte bir yinelenen gunluk satiri ve runbook "uyarilar konsolda gorunmez" diyor (D-210_PILOT.md:20). R21 yalniz 50 sanal saatlik uyari sayisini ve 10 denemeli yerel hata sinifini olcuyor; "ayar hic duzelmez" yolunun istek/thread maliyeti olculmuyor. Davranis UNVERIFIED (kosulmadi) — gercek saglayici/anahtar yok.
Onerilen duzeltme: ayar/ag siniflarina da bir ust tavan (ornegin 24 saatte bir yeniden uyari + kart basina tek izleyici garantisi) tanimlamak ya da bu iki sinifin sinirsizligini ve kart-basina-kalici-thread sonucunu "kabul edilen risk" olarak ayri satirda beyan etmek; R21'e coklu bekleyen kartta thread sayisi assert'i eklemek.

D-1 · DUSUK · tools/office_pilot_kurtarma.py:126-131
Senaryo: tara()'nin kart basina govdesi genis except Exception ile sarili. Canli gonderim arada IN_PROGRESS'e gectiyse record ValueError firlatir ve bu "yerel_hata, sonraki taramada denenecek" olarak loglanir; dogru teshis "kart artik SCHEDULED degil" olurdu. Islevsel zarar yok (kart dogru durumda), ama gunluk yaniltici ve ayni mesaj gercek yerel hatayla karisiyor.
Onerilen duzeltme: record cagrisini ayri try/except'e alip yarisi sessizce yutmak, genis except'i yalniz beklenmeyen hatalar icin birakmak.

D-2 · DUSUK · tools/office_pilot_kurtarma.py:20-30 (UYARI), :103-121 (gorulen)
Senaryo: UYARI ve gorulen sozlukleri hic budanmiyor. Buyume gorev basina bir giris ile sinirli oldugu icin dusuk, ama uzun omurlu kontrol servisinde beyan edilmemis sinirli buyume.
Onerilen duzeltme: kart terminal oldugunda gorulen/UYARI girisini silmek veya brief'te sinirli buyume oldugunu beyan etmek.

D-3 · DUSUK · tools/test_pilot_kurtarma.py:25 (KOTA_KABUL = True), :237
Senaryo: Test dosyasi "ana yama / ana+kota" iki yamayi tek bir modul duzeyi bayrakla ayiriyor. Bu PR'da kota yamasi da dahil oldugu icin True dogru; ancak bayrak False yapilirsa testler kodun diger varyantini degil, sadece kirmizi olur. Yani "kota yamasi tek basina cikarilabilir" iddiasi mekanik olarak olculmuyor, yalniz elle bayrak cevirmeye bagli.
Onerilen duzeltme: iki beklenti kumesini ayri test metotlarina bolmek (kota yamasi yokken de anlamli olacak sekilde) veya bayragi kaldirip tek davranisi sabitlemek.

D-4 · DUSUK · tools/office_pilot_kurtarma.py:54-63 (_bitis_notu)
Senaryo: Terminal yazimdan sonra _bitis_notu, D205 kartlari icin pilot.cikti_gecerli -> evidence.verify cagirir; bu git subprocess'i tetikler ve izleyici is parcaciginda kosar. Hata sessizce yutuluyor (except Exception: pass), yani not uretilemezse operator "cikti_kartta_degil" uyarisini hic gormez. Windows'ta subprocess maliyeti ve davranisi UNVERIFIED (kosulmadi).
Onerilen duzeltme: not uretiminin basarisiz oldugunu en az bir kez sabit metinle loglamak (sonucu etkilemeden) ve Windows'ta subprocess maliyetini olcmek.

Kapsam-disi mimari gozlemler (D-24x karar adayi, bu PR'in exposure'ini artirmiyor)

G-1 · ORTA (mimari) · scripts/ci_protected_paths.txt bu PR'da degisiyor ama ci_gate.py:510 listeyi BASE'den okuyor. Sonuc: tools/office_pilot_kurtarma.py ve tools/test_pilot_kurtarma.py bu PR'da korunan yol DEGIL; koruma merge sonrasinda basliyor. Bu PR zaten korunan iki dosyaya (office_pilot.py, office_control.py) dokundugu icin review zorunlulugu doguyor, yani exposure artmiyor. D-24x adayi: yeni modulun korunan listeye eklenmesini ayni PR'da zorunlu kilan kapi kurali.
G-2 · ORTA (mimari) · [CAPABILITY_GAP: ci_tanimi_pr_icinden] yururlukte: pull_request olayinda workflow ve ci_verify.* PR surumudur; gate job'unu etkisizlestiren bir PR'i mekanik olarak yalniz CODEOWNERS durdurur ve branch protection yok (AGENTS.md §1b). Bu PR bunu degistirmiyor.
G-3 · DUSUK (mimari) · Squash-merge edilmis kararlarin reviewed_sha'si master tarihinde bulunmaz; kayit butunlugu tree_sha + run_url uzerinden tutuluyor. Yapisal sonuc, bulgu degil.
G-4 · DUSUK (mimari) · superagent/00_charter/DECISION_LOG.md'de D-252 satiri bu commit'te yok (grep yalniz D-251 satirini :350'de buldu). Bu, kapi kurali geregi dogru (karar ID'si base'de kayitli OLMAMALI); satir kapanis commit'inde eklenecek. Bulgu degil, kapanis artefakti.

C) Sonuc

YUKSEK: 0 ORTA: 2 DUSUK: 4

Incelenen tam SHA: be0dcfba1a07cff8b204c258770a4a764ce3b987 (base 70faf989b827b9dfb93e0d6161211626c236ca47).

Merge tavsiyesi: YUKSEK bulgu yok; kapi atlatma, yetki yukseltme, gizli deger sizmasi veya kayit sahteciligi bulunmadi. On incelemenin O-1, O-2, O-3, D-1, D-2, D-3, D-4 maddeleri kodda/runbook'ta/testte kapanmis; O-4 ve O-5 dogru sekilde beyanli kabul edilen risk olarak kalmis. Iki ORTA bulgu (ORTA-1: 90 sn'yi asan POST'ta kart belirsiz + soru metni kaybi + yakalanmayan ikinci record hatasi; ORTA-2: ayar/ag sinifinda tavan yok ve kart basina kalici izleyici is parcacigi) merge'u bloklamaz ama ORTA-1'in duzeltmesi kucuk ve ayni PR'da yapilabilir; yapilmazsa D-253/D-254 adaylarina acikca yazilmali. Windows ve gercek saglayici olcumleri hala UNVERIFIED; canli kabul adimlari (brief "Canli kabul") merge sonrasi operatorun isi. Merge kullanicinindir.

D) KANIT

komut: git rev-parse HEAD | exit: 0
komut: grep -n "^def \|^KOTA\|^SESSION\|^TASK_GEN\|^UNCERTAIN" tools/office_pilot.py | exit: 0
komut: sed -n '430,445p;548,645p' tools/office_pilot.py | exit: 0
komut: sed -n '730,850p' tools/office_pilot.py | exit: 0
komut: python3 tools/test_pilot_kurtarma.py --self-test | exit: 0
komut: grep -n "main(\|--serve\|baslat" tools/test_office_control.py tools/office_control.py | head -30 | exit: 0
komut: sed -n '33,60p' tools/office_pilot.py | exit: 0
komut: grep -c "def test_" tools/test_pilot_kurtarma.py; grep -n "def test_" tools/test_pilot_kurtarma.py | head -40 | exit: 0
komut: grep -n "regresyon\|regression\|asgari\|count" scripts/ci_gate.py | head -30 | exit: 0
komut: wc -l tools/office_pilot.py tools/office_pilot_kurtarma.py tools/test_pilot_kurtarma.py tools/office_control.py scripts/ci_regression.txt scripts/ci_protected_paths.txt superagent/10_operations_runbooks/D-210_PILOT.md superagent/00_charter/DECISION_LOG.md | exit: 0
komut: sed -n '277,302p;430,441p' tools/office_pilot.py | exit: 0
komut: grep -n "D-252" superagent/00_charter/DECISION_LOG.md; grep -rn "completed" superagent/03_briefs/D-252_BRIEF.md | head -5; ls tools/office_view.py tools/office_control.py | exit: 0
komut: grep -n "INCELEME_ONEK\|def sonuc\|def submit\|def kimlik" tools/office_pilot_review.py; sed -n '100,130p' tools/office_pilot_review.py | exit: 0
komut: grep -n "KOTA_KABUL" tools/test_pilot_kurtarma.py; sed -n '121,135p' tools/office_pilot.py | exit: 0
komut: sed -n '505,530p' scripts/ci_gate.py | exit: 0
komut: diff scripts/office_verifier_d139.ps1 scripts/office_verifier_d252.ps1 | head -40 | exit: 0
komut: grep -n "frozen-only\|frozen_only" scripts/ci_gate.py | head -10 | exit: 0
komut: sed -n '558,590p' scripts/ci_gate.py | exit: 0
komut: sed -n '442,470p;512,526p' tools/test_pilot_kurtarma.py | exit: 0

Not: "python3 tools/test_pilot_kurtarma.py --self-test 2>&1 | tail -15" bicimi ortam tarafindan REDDEDILDI (yalniz salt-okunur komut kurali); ayni olcum boru olmadan kosuldu ve exit 0 alindi.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
