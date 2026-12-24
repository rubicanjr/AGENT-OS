Gercek Durum (kanita bagli)

PR icerigi: yalniz iki yeni dosya — superagent/03_briefs/D-252_BRIEF.md (350 satir) ve superagent/03_briefs/D-252_allowlist.json (70 satir). Uygulama kodu YOK; bu bir tasarim on incelemesidir. Taban ab24b94 uzerinde olculen gercekler: tools/office_pilot.py 802 satir, tools/office_control.py 750, scripts/ci_regression.txt 30, scripts/ci_protected_paths.txt 41, superagent/00_charter/DECISION_LOG.md 351, superagent/10_operations_runbooks/D-210_PILOT.md 73. Brief'in LIMIT tablosundaki "Simdi" sutunu bu degerlerle tutarli; planlanan ekler limitlerin altinda kaliyor (en dar pay: office_pilot.py 802+29=831 <= 845).

Kapi girdileri PR'in kendisi tarafindan yazilmiyor: ci_gate.py:510 korunan yol listesini BASE'den (trusted) okur, ci_gate.py:457-460 regresyon tabanini BASE ile origin/master birlesimi uzerinden olcer ve kuculmeyi reddeder, ci_gate.py:520 DECISION_LOG'u yalniz append-only ise korunan yol saymaz, ci_gate.py:521-523 yeni verifier dosyasini ancak sablonla bayt-esitse (D-NNN ikamesi disinda) korunan yol saymaz. Bu PR'in degistirdigi iki kapi girdisi (ci_protected_paths.txt, ci_regression.txt) bu PR icin yetki uretmiyor; tools/office_pilot.py ve tools/office_control.py zaten BASE listesinde (ci_protected_paths.txt:7, :16) oldugu icin bagimsiz review kaydi zorunlu kaliyor ve allowlist bu kayitlari (D-252-review.json, D-252_INDEPENDENT_REVIEW.md) iceriyor. Kapi atlatma yolu bulunmadi.

A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Bekleyen kartin ikinci kez ucretli gonderimi | tools/office_pilot.py:731-765 (_gonder), :766-802 (submit), :168-175 (matches) | claim dosyasi + kilit altinda "task in cards" erken donus + kurtarma modulunde POST yolu yok (brief T-A) | ORTA: 90 sn sonra otomatik submission_uncertain, sid yok, etiket yok (S10 kapsam disi) -> operator not_created beyan edip yeniden gonderebilir (O-4) |
| Iki toplayicinin ayni karti yazmasi | office_pilot.py:427-436 (record), :274-297 (transition) | record onceki durumu kilit altinda denetler; gec kalan yazar ValueError alir | Kabul edilebilir; brief §4b ve R6/R9 bunu olcuyor |
| SCHEDULED kartin gonderim surerken belirsiz yapilmasi | brief §1.4 (90 sn), office_pilot.py:295-297 (SCHEDULED->ON_HOLD/submission_uncertain) | 90 sn sessiz sure + kilit altinda yeniden okuma + record'un onceki-durum denetimi | Kabul edilebilir: POST penceresi api() timeout=15 (office_pilot.py:80) ile sinirli; 90 sn tasarim degeri, olculmedi |
| exit / 9 kota nedeninde gecerli ciktinin incelemeye veya verified'a gitmesi | brief §4; office_pilot.py:563-607 (evaluate), :545-561 (genel_terminal), tools/d205_evidence.py:78-105 (verify) | GEN yalniz operator_review (basari sayilmaz); D205 verified kaynaktan yeniden turetilir; D-230 siniri DECISION_LOG'da SUPERSESSION olarak beyan edilecek | ORTA: D205 verified'in "normal bitti" anlamina gelmedigi yalniz servis gunlugunde; runbook'ta karsiligi yok (O-2) |
| 401/403/404/429/ag hatasi ayrimi ve sinirsiz deneme | brief §1 hata tablosu; office_pilot.py:72-98 (api) | 288/60/360/10 tavanlari; ag hatasi sayilmaz | ORTA: ayar eksik ve ag siniflarinda tavan yok, 30 sn'de sonsuz tarama (O-5) |
| Servis kapanisi ve arka plan is parcacigi | tools/office_control.py:735-748 (main), brief §2 | daemon thread, make_server sonrasi baslat() | ORTA: _izle yalniz RuntimeError icin guvenli; diger istisnalar genis except'e dusuyor (O-1) |
| GEN-R inceleme karti | tools/office_pilot_review.py:14-19, :79-81, :114-115; office_pilot.py:571-583 | kimlik tekilligi, ON_HOLD inceleme yeniden istenemez, bag() SHA bagi | Kabul edilebilir; §5'teki uc kosul ab24b94 uzerinde tutuyor |
| pilot.jsonl kilidi / Windows | office_pilot.py:370-394 (locked), :407-425 (append_card) | LOCK + lock_file + samestat + fsync + scan ile yeniden dogrulama | Kabul edilebilir; win_acl_verify_many maliyeti ve cift port W5 kapsam disi beyanli |
| Limit ve allowlist yeterliligi | D-252_allowlist.json:5-21, :23-40 | gate frozen_violations + regresyon kuculme yasagi + tests taban kontrolu (ci_gate.py:493) | Kabul edilebilir; tum artefaktlar listede, limitler olculen tabanin ustunde |

B) Bulgular

O-1 · ORTA · tools/office_pilot.py:757 ve :795 (yeni _izle cagrilari), :761-763 ve :799-801 (genis except), :722-724 (metin_sil)
Senaryo: brief §3(a) "_izle ... RuntimeError olursa karti belirsiz yapmaz" diyor ve R20(e) "is parcaciginin baslamamasi -> karti belirsiz yapmaz" diye sinaniyor. Ama _izle, _gonder/submit'in try blogunun ICINDEN cagriliyor; thread acilirken RuntimeError disinda bir istisna (ornegin TypeError, OSError) cikarsa satir 761-763 / 799-801 yakalar ve record(card, "ON_HOLD", "submission_uncertain") yazar. Yani oturum basariyla olusmus olsa bile kart "gonderim belirsiz" olarak etiketlenir; ardindan submit_general'in except BaseException dali (:722-724) soru metnini diskten siler. Sonuc: hem yanlis etiket hem de inceleme icin gereken metnin kaybi. R20(e) yalniz RuntimeError yolunu olcecegi icin bu yol test edilmemis kalir.
Onerilen duzeltme: _izle'yi try blogunun disina almak ya da _izle icinde TUM istisnalari yutup yalniz uyari yazmak; brief'e "thread baslatma hatasi hicbir kosulda submission_uncertain yazmaz ve metni silmez" kuralini ve R20(e)'ye RuntimeError-disi bir vaka eklemek. (Davranis UNVERIFIED (kosulmadi) — kod henuz yazilmadi; cikarim taban kodun except kapsamindan.)

O-2 · ORTA · superagent/10_operations_runbooks/D-210_PILOT.md:15-17 (brief §6 ile degisecek), brief §4 "Belirsizlik" ve §6
Senaryo: §4 kurali D205 kartini exit veya kota nedeninde gecerli ciktiyla "verified" yapabiliyor. Brief bunun "oturumun normal bittigini gostermedigi"ni kabul ediyor ve uyarinin yalniz servis gunlugunde oldugunu yaziyor. Ancak §6'daki alti operator adiminda D205 verified icin karsilik yok; adim 2 yalniz operator_review'i kapsiyor. Operatorun "verified"i tamamlanma sanmasi tam olarak bu kararin actigi yeni risktir ve operator-yuzu belgede telafisi yok.
Onerilen duzeltme: §6'ya "D205 verified ama oturum exit/kota ile bittiyse teslim tamdir, gorev tamamlanmis sayilmaz; saglayici kaydini kontrol et" adimini eklemek ve D-210_PILOT.md limitini buna gore (100 icinde) tutmak.

O-3 · ORTA · tools/test_office_pilot.py:71-72 ve :146-149; tools/office_pilot.py:757, :795
Senaryo: Dondurulmus test, yakaladigi Thread'in args'ini alip dogrudan pilot.collect(*args) cagiriyor. _izle, Thread'i args=(card.copy(), fetch) ile actigi icin bu cagri collect(card, fetch) olur; yani 42 testlik regresyon yesil kalirken URETIM yolu artik surdur()'dur ve dondurulmus test onu hic olcmuyor. Brief §3(a) "mevcut testler ... bu args bicimiyle bekledigi icin bicim korunur" diyerek bunu bir uyumluluk garantisi gibi sunuyor; gercekte testin kapsami sessizce degisiyor. Yeni yolun tek kaniti R16/R20 olur.
Onerilen duzeltme: brief'e acik bir "olcum devri" notu eklemek (dondurulmus test artik collect'i olcer; surdur yalniz R16/R20 ile olculur) ve R16'yi gercek _izle -> surdur zincirini kosacak sekilde tanimlamak. Aksi halde regresyon sayisi yesilken yeni toplayici kapsamsiz kalir.

O-4 · ORTA · brief §1.4, §4b "Iki servis, canli SCHEDULED", T-N; office_pilot.py:168-175 (matches), :295-297
Senaryo: 90 sn sonra SCHEDULED kart otomatik ON_HOLD/submission_uncertain olur. sid None oldugu icin matches() kapanisi yalniz outcome=not_created ile mumkun olur. POST aslinda basarili olup yanit kaybolduysa oturum saglayicida vardir; kartta kimlik ve etiket yok (S10 kapsam disi), dolayisiyla operatorun tek dayanagi saglayici ekraninda elle arama. Yanlis not_created beyani ikinci ucretli oturum acar. Brief bunu [CAPABILITY_GAP: yanlis_kapanis_beyani] ve T-N olarak beyan ediyor, ama 90 sn degeri olculmedi ve tek telafi bir runbook satiri.
Onerilen duzeltme: 90 sn'yi olculmus POST penceresine baglamak (api timeout=15 -> en az 3-4 kat pay) ve kapanis oncesi "saglayicida arama yapildi" beyanini kapanis govdesine zorunlu alan olarak eklemeyi D-253/D-254 adaylarina yazmak. (Mekanik engel yok; bu bilincli bir operator karari ise brief'te "kabul edilen risk" olarak ayrica isaretlenmeli.)

O-5 · ORTA · brief §1 hata tablosu (Ayar eksik: tavan Yok; Ag: tavan Yok), §7 gunluk
Senaryo: surdur() toplam sure siniri olmadan 30 sn'de bir okuma yapar; ayar hic duzeltilmezse veya ag kalici olarak yoksa kart sonsuza kadar izlenir. Kontrol servisi kullanicinin makinesinde arka planda calisir; tek gorunurluk servis gunlugudur (uyari_ekranda_degil). "Calisan goreve sure siniri yok" operator karari olarak beyan edilmis, ancak "ayar/ag kalici bozuk" durumu icin ne tavan ne test var (R21 yalniz 10 denemeli yerel hata sinifini olcuyor).
Onerilen duzeltme: ayar-eksik ve ag siniflarina da bir ust tavan (ornegin 24 saatte bir kez yeniden uyari + operatore gorunur isaret) tanimlamak ya da bu siniflarin sinirsizligini "kabul edilen risk" olarak ayri satirda beyan etmek.

D-1 · DUSUK · brief §4 kosul blogu ile §4 tablosu
Kosul "status == 'exit' or status == 'suspended' and detail in KOTA" oldugu icin detail'i kota listesinde olmayan bir exit (ornegin exit/error) de gecerli ciktida operator_review'e gider; tablo ise yalniz "exit, listedeki kota nedenleri" satirini tanimliyor. Fail-closed iddiasi bu kombinasyon icin zayif.
Onerilen duzeltme: tabloya "exit + taninmayan detail" satirini eklemek veya kosulu detail'e gore daraltmak.

D-2 · DUSUK · tools/d205_evidence.py:33-77 (reference), :78-105 (verify); brief §1 "Islenemeyen yanit"
cikti_gecerli D205 icin verify/reference cagirir; reference document_changed, manifest_count, manifest_name, manifest_entry, manifest_incomplete ValueError'lari uretir. Brief bu istisnalari ayri siniflandirmiyor; "Islenemeyen yanit" (10 deneme) altina duser. Kabul edilebilir ama sinif adi yaniltici.
Onerilen duzeltme: cikti_gecerli'nin istisna-guvenli oldugunu ve ValueError'un hangi sinifa sayildigini brief'te tek satirla yazmak.

D-3 · DUSUK · tools/office_pilot.py:78-84 (api)
json.loads hatasi ve ValueError("organization") OSError degildir; hata tablosunda adi gecmiyor, yalniz "Yanit cozulemedi" ifadesi org uyusmazligini ortuyor. 401/403/404/429 ayrimi kod alanina bagli oldugu icin bu iki yolun hangi sinifa dustugu belirsiz.
Onerilen duzeltme: tabloya "ValueError (json/organization) -> Islenemeyen yanit" satirini eklemek.

D-4 · DUSUK · brief §1 surdur madde 2 ("izlenen oturumlar" kumesi)
Kume hic budanmiyor; uzun omurlu kontrol servisinde kapanan kartlarin oturum kimlikleri birikir. Sinirli buyume (oturum basina bir giris) oldugu icin dusuk, ama beyan edilmemis.
Onerilen duzeltme: kume girisini kart terminal oldugunda silmek veya brief'te sinirli buyume oldugunu beyan etmek.

Kapsam-disi mimari gozlemler (D-24x karar adayi, bu PR'in exposure'ini artirmiyor)

G-1 · ORTA (mimari) · scripts/ci_protected_paths.txt bu PR'da degisiyor ama ci_gate.py:510 listeyi BASE'den okuyor. Sonuc: tools/office_pilot_kurtarma.py ve tools/test_pilot_kurtarma.py bu PR'da korunan yol DEGIL; koruma merge sonrasinda basliyor. Bu PR zaten korunan iki dosyaya (office_pilot.py, office_control.py) dokundugu icin review zorunlulugu doguyor; ancak yeni modulun ilk hali yalniz bu dolayli yolla denetleniyor. D-24x adayi: yeni modulun korunan listeye eklenmesini ayni PR'da zorunlu kilan bir kapi kurali.
G-2 · ORTA (mimari) · [CAPABILITY_GAP: ci_tanimi_pr_icinden] yururlukte: pull_request olayinda workflow ve ci_verify.* PR surumudur; gate job'unu etkisizlestiren bir PR'i mekanik olarak yalniz CODEOWNERS durdurur ve branch protection yok (AGENTS.md §1b). Bu PR bunu degistirmiyor, exposure artirmiyor.
G-3 · DUSUK (mimari) · Squash-merge edilmis kararlarin reviewed_sha'si master tarihinde bulunmaz; kayit butunlugu tree_sha + run_url uzerinden tutuluyor. Yapisal sonuc, bulgu degil.
G-4 · DUSUK (mimari) · Brief "d7a290b ile arasinda urun kodu farki yok" diyor; bu iddia bu incelemede olculmedi (UNVERIFIED (kosulmadi)). Brief'in kendi TRAP-T4 kurali geregi olculmemis iddialarin isaretlenmesi onerilir.

C) Sonuc

YUKSEK: 0 ORTA: 5 DUSUK: 4

Incelenen tam SHA: b94867538c771e43bf6b5afca7a50fb3cfb8537d (base ab24b94f3bde26ea47991764e9fe6f6cbf7c687e).

Merge tavsiyesi: bu PR yalniz brief + allowlist ekliyor, kod icermiyor ve kapi girdilerini kendi lehine degistirmiyor; YUKSEK bulgu yok. Ancak O-1, O-2, O-3 uygulama baslamadan brief'e yazili olarak eklenmeli (O-1 ve O-3 dogrudan uygulama sekline, O-2 runbook'a bagli). Bu uc madde brief'e islenmeden D-252 kod PR'i acilirsa, dondurulmus testin yeni toplayiciyi olcmedigi ve thread baslatma hatasinin karti yanlis etiketleyip soru metnini sildigi bir uygulama merge edilebilir. Oneri: brief revizyonu (v5) sonrasi tekrar on inceleme; kod PR'i icin bagimsiz review kaydi zorunlu (korunan yol: tools/office_pilot.py, tools/office_control.py).

D) KANIT

komut: sed -n '60,110p;160,180p;270,300p' tools/office_pilot.py | exit: 0
komut: sed -n '360,440p' tools/office_pilot.py | exit: 0
komut: sed -n '560,640p;700,800p' tools/office_pilot.py | exit: 0
komut: sed -n '60,100p' tools/office_pilot_cloud.py; sed -n '720,760p' tools/office_control.py | exit: 0
komut: grep -n "^def \|^class \|^[A-Z_]* = " tools/office_pilot.py | exit: 0
komut: sed -n '1,60p' tools/office_pilot_review.py | exit: 0
komut: sed -n '545,620p' tools/office_pilot.py | exit: 0
komut: sed -n '60,130p' tools/office_pilot_review.py | exit: 0
komut: grep -n "Thread\|collect\|_gonder\|baslat" tools/test_office_pilot.py tools/test_pilot_genel.py | head -40 | exit: 0
komut: grep -n "protected\|regresyon\|regression\|kucul" scripts/ci_gate.py | head -40 | exit: 0
komut: sed -n '470,500p' scripts/ci_gate.py | exit: 0
komut: sed -n '60,80p;140,155p' tools/test_office_pilot.py | exit: 0
komut: grep -n "except (OSError\|threading.Thread\|submission_uncertain" tools/office_pilot.py | exit: 0
komut: cat scripts/ci_regression.txt | exit: 0
komut: git rev-parse HEAD && git branch --show-current && git log --oneline -3 | exit: 0
komut: grep -n "PROTECTED\|pats =\|is_protected(" scripts/ci_gate.py | head -20 | exit: 0
komut: wc -l tools/office_pilot.py tools/office_control.py superagent/00_charter/DECISION_LOG.md scripts/ci_protected_paths.txt superagent/10_operations_runbooks/D-210_PILOT.md; grep -n "office_pilot\|office_control" scripts/ci_protected_paths.txt | exit: 0
komut: sed -n '100,160p' tools/test_office_pilot.py; sed -n '40,60p' tools/test_pilot_genel.py | exit: 0
komut: grep -n "def verify\|def blobs_match\|def source_sha\|def reference" tools/office_evidence.py; sed -n "$(grep -n 'def verify' tools/office_evidence.py | cut -d: -f1),+40p" tools/office_evidence.py | exit: 1
komut: grep -n "verifier\|ps1\|DryRun\|d139\|sablon" scripts/ci_gate.py | head -30 | exit: 0
komut: sed -n '505,535p' scripts/ci_gate.py | exit: 0
komut: grep -rn "def verify\|def blobs_match\|def source_sha" tools/ | head -10 | exit: 0
komut: sed -n '20,110p' tools/d205_evidence.py | exit: 0
komut: sed -n '10,40p' scripts/ofis_ac.ps1 | exit: 0

Not: tools/office_evidence.py diye bir dosya yok (exit=1 ile dogrulandi); kanit modulu tools/d205_evidence.py, ardindan dogru dosya okundu.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
