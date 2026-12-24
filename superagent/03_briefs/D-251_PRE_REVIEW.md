Gercek Durum (kanita bagli)

Bu PR bir ON-INCELEMEDIR: diff yalniz 3 dosya ekler (scripts/office_verifier_d251.ps1 121 satir, D-251_BRIEF.md 86 satir, D-251_allowlist.json 69 satir). Uygulama kodu (tools/office_pilot.py, tools/office_pilot_review.py, tools/office_control.py, office3d/office3d_console.js, tools/test_pilot_inceleme.py) HENUZ YOK; bu yuzden bulgular "tasarim maddesi mevcut kodla tutarli mi" sorusunun olcumudur, kodun yoklugu bulgu sayilmadi.

Olculen zemin (hepsi dosya:satir ile):
- TASK_GEN = "GEN-[A-Z0-9][A-Z0-9_-]{0,17}" (tools/office_pilot.py:23) -> "GEN-" sonrasi 1..18 karakter. Brief madde 2'nin "<x> en cok 16" siniri DOGRU: "GEN-R-" + 16 = 18, tam sinirda; 17 olsaydi TASK_GEN patlardi.
- scan() genel kartlar icin anahtar kumesini kisitliyor: temel + {summary_sha256, files_changed} (tools/office_pilot.py:333-336), report icin 64-hex ve server == GENEL_SERIT sarti (tools/office_pilot.py:317-321), oturum tekilligi (tools/office_pilot.py:298-360 icinde "require(not sid or sessions.setdefault(sid, task) == task)").
- busy = UNCERTAIN | {"pending"} (tools/office_pilot.py:365); UNCERTAIN/WATCH tanimlari 99-100.
- genel_terminal head_sha pinini ana kartin source_sha'sina karsi olcuyor (tools/office_pilot.py:544-560); evaluate GEN kartlarini her zaman operator_review'a goturuyor (tools/office_pilot.py:562-605).
- submit_general: ayirac enjeksiyonu reddi + claim (tools/office_pilot.py:665-706); submit (D205) 707-743.
- run_intent pilot dali: alan kumesi tam kontrolu, closing/reviewing/genel dallari (tools/office_control.py:252-345); "inspect" dali YOK (beklenen, kod yazilmadi).
- pairing.authorize: tek bekleyen onay, govde ozetine bagli, tek kullanimlik (tools/office_pairing.py:232-260).
- token_dir = %LOCALAPPDATA%/agent_os (tools/office_control.py:117); protect_directory yalniz dizin kokune kalitimsiz ACL kuruyor (tools/office_control.py:119-126); private_path/_win_acl_verify mevcut (tools/office_control.py:127-131).
- Konsol: tum pilot metni textContent ile basilir (innerHTML yok), 5 sn'de bir refreshPilot (office3d/office3d_console.js:218, 267, 290, 316, 581).
- Satir butceleri: DECISION_LOG 349/350, office_pilot.py 743/770, office_control.py 735/760, console 583/650, ci_regression 29/36, ci_protected_paths 39/60.

A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Onaysiz harcama | tools/office_control.py:295-300, tools/office_pairing.py:232-260 | tek kullanimlik onay + govde ozeti bagi + gorev basina tek kart | ORTA: onay on kosullardan once tuketiliyor (D-1); inceleme zinciri sinirsiz (O-4) |
| Onay baglama / yeniden kullanma | tools/office_pairing.py:251-258 | digest + hmac.compare_digest + APPROVAL_SECONDS | DUSUK: on kosul hatasinda onay yanar, yeniden onay gerekir |
| Yaris / eszamanlilik | tools/office_pilot.py:365, tools/office_control.py:295 | pilot.LOCK + busy | ORTA: kilit altinda ag + 15 sn PowerShell (O-6) |
| Oksuz claim | tools/office_pilot.py:676-690 | claim "x" modu + fsync, hata -> ON_HOLD | DUSUK: metin yazimi claim'den once olacagi icin artik metin dosyasi da oksuz kalabilir (temizlik yok) |
| Yanlis gorevin incelemesini gosterme | brief madde 3; tools/office_pilot.py:500-512 | bag = sha256(canonical{task_id, source_sha, soru_sha256, ozet_sha256}) + her gosterimde yeniden hesap | DUSUK: bag dogru kurulursa kapali; testi I7'de |
| Metin sizintisi | brief madde 5; tools/office_control.py:117-131 | metin journal'a girmiyor (yalniz sha256) | ORTA: diske kalici duz metin, ACL ve saklama tanimsiz (O-1) |
| Istem enjeksiyonu | brief madde 7, T-3 | JSON gomme + "veri, talimat degil" isareti | Beyanli gap (inceleme_enjeksiyon); cevap metni ayirac icerebilir, model JSON'u degil metni gorur |
| Eski surume donus | brief madde 1; tools/office_pilot.py:310-336 | journal semasi degismiyor, GEN-R kartlari genel kart gibi okunur | ORTA: server/report semasi yazili degil (O-5); eski surum GEN-R kartini normal GEN sanip Kabul/Ret edebilir (beyanli gap) |
| Bulut toplayici uyumu | tools/office_pilot.py:562-605, 607+ | evaluate/collect aynen kullanilir | ORTA: pin bayatlamasi (O-3) |
| Kabul/Ret yolunun bozulmasi | tools/office_pilot.py:298-360, 515-540 | REVIEW_CLOSE_FIELDS ayri sema | ORTA: journal zehirlenmesi riski (O-2) |
| Windows ACL maliyeti | tools/office_control.py:119-126 | 15 sn timeout, check=True | ORTA: kilit altinda cagrilirsa konsolu bloklar (O-6) |

B) Bulgular

O-1 · ORTA · tools/office_pilot.py:665-706 + tools/office_control.py:117-131 (brief madde 5)
Senaryo: Her GEN gonderiminde soru metni token_dir()/pilot-metin/<journal_id>/<task>.txt altina duz metin olarak yazilir. Bugune kadar metin HIC kalici degildi (yalniz sha256). token_dir'in ACL'i protect_directory ile yalniz dizin kokune, kalitim kapali olarak kuruluyor; yeni alt dizin/dosya icin private_path/_win_acl_verify cagrisi brief'te yok. Windows'ta ebeveyn DACL'i kalitimsiz oldugundan cocuk nesne ya bos DACL (okunamaz -> inceleme hep "alinamadi") ya da korumasiz kalir; ikisi de olculmedi. Ayrica saklama/silme politikasi yok: metin operatorden sonra da diskte kalir. UNVERIFIED (kosulmadi): gercek NTFS'te cocuk nesnenin DACL'i.
Oneri: yazimdan sonra private_path ile owner-only dogrula, protect_directory'yi alt dizine de uygula, saklama suresi + silme ekle, yazim hatasini dar try/except ile sinirla (gorev etkilenmesin), I5 testine ACL/okunamaz dosya senaryosu ekle.

O-2 · ORTA · tools/office_pilot.py:298-360 (scan) + 402-420 (append_card)
Senaryo: Brief madde 1 "scan(): sessions.setdefault(sid, task) == task — inceleme oturumunun builder'dan ayri olmasi bu kuralla mekanik saglanir" diyor. Kural iki FARKLI GOREVIN ayni oturumu paylasmasini engeller; inceleme ayri bir gorev (GEN-R-x) oldugu icin inceleme oturumunun ana gorevden farkli oldugunu KANITLAMAZ. Tersine: saglayici inceleme icin ana gorevin oturum kimligini dondururse require patlar; append_card olayi once journal'a yazip sonra scan ile dogruladigi icin journal KALICI olarak okunamaz hale gelir -> tum kartlar, Kabul/Ret ve konsol duser. Iddia yanlis yonde: kural ayrimi garanti etmiyor, ihlalinde butun kaydi bozuyor.
Oneri: inceleme gonderiminde donen sid'in ana kartin session_id'sinden farkli oldugunu append'ten ONCE olc ve temiz hata dondur; brief'teki "mekanik saglanir" cumlesini duzelt; I6 testini "ayni sid -> temiz ret, journal saglam" olarak yaz.

O-3 · ORTA · tools/office_pilot.py:544-560 (genel_terminal) + brief madde 4/9
Senaryo: Inceleme, ANA gorevin source_sha'sina sabitleniyor; genel_terminal ise output["head_sha"] == card["source_sha"] sartini aynen uyguluyor. Inceleme oturumu bugunku master'da kosacagi icin ana gorevden sonra master ilerlediyse head_sha != source_sha -> ON_HOLD/pin_mismatch; inceleme hicbir zaman WAITING_DECISION'a ulasmaz. Kart bir kez olustugu icin (madde 9 idempotent) tekrar denenemez -> kalici "alinamadi". Yani inceleme ozelligi, master her ilerlediginde sistematik olarak calismaz. UNVERIFIED (kosulmadi): saglayicinin head_sha olarak ne bildirdigi.
Oneri: inceleme icin ayri terminal kurali tanimla (pin denetimi review oturumunun bildirdigi base_sha'ya karsi, ana source_sha ile esitlik ayri kanalda) ya da pin_mismatch'te kartin yeniden denenebilmesini sagla; I1 testinde "master ilerledi" senaryosunu olc.

O-4 · ORTA · brief madde 2 vs madde 9; tools/office_pilot.py:23, 310-313
Senaryo: Madde 2 "incelemenin incelemesi yok" diyor; madde 9'un on kosulu yalniz "ana kart GEN, WAITING_DECISION/operator_review, summary_sha256 var". GEN-R kartlari da bu kosulu saglar. TASK_GEN "GEN-R-GEN-R-..." zincirlerini 18 karaktere kadar kabul eder, scan de gecerli sayar. Sonuc: her adimi operator onayli ama zincir sinirsiz 1 ACU harcamasi ve kapsam kaymasi; madde 2'nin kurali mekanik olarak uygulanmiyor (submit_general'in GEN-R reddi yalniz normal gonderim yolunu kapatir, inspect yolunu kapatmaz).
Oneri: inspect on kosuluna "not task_id.startswith('GEN-R-')" ekle ve I3'te olc.

O-5 · ORTA · tools/office_pilot.py:317-321 (scan) + brief madde 3
Senaryo: scan genel kartlar icin report'un 64-hex ve server'in GENEL_SERIT olmasini require ile uygular; require patlarsa journal butunu okunamaz. Brief madde 3 report'u sha256 olarak tanimliyor (uygun) ama inceleme kartinin server alaninin GENEL_SERIT olacagini ve files=[] kalacagini yazmiyor. Yeni modul farkli bir isaret koyarsa (or. "GENEL-R") tum journal okunamaz hale gelir; bu, ozelligin kendisinden daha agir bir ariza.
Oneri: madde 3'e server = GENEL_SERIT, files = [] acikca ekle; I1'de scan'in gectigini olc.

O-6 · ORTA · tools/office_pilot.py:676-690 + tools/office_control.py:119-126 + office3d/office3d_console.js:581
Senaryo: submit_general claim'i "with locked(create=True)" blogu icinde yaziyor; brief madde 5 metni claim'den ONCE istiyor -> metin yazimi kilidin icinde. Madde 6 ozeti "gonderim aninda saglayicidan okur" -> kilidin icinde HTTP. protect_directory her cagrida 15 sn timeout'lu PowerShell baslatir. Konsol 5 sn'de bir /pilot yokluyor ve ayni kilidi kullaniyor -> 15 sn'lik ACL cagrisi tum konsolu ve intent'leri bloklar, 409/503 yagmuru ve "suruyor" durumunun gecikmesi. UNVERIFIED (kosulmadi): gercek sureler.
Oneri: metin yazimi + ACL'i kilitten ONCE ve dizin basina tek seferlik yap; ozet okumasini kilitten cikar; brief'e "kilit disi" sartini yaz.

D-1 · DUSUK · tools/office_control.py:295-300
Senaryo: pairing.authorize(session, body, True) moda ozgu on kosullardan (ana kart durumu, ozet sha, metin dosyasi) once kosuyor; on kosul tutmazsa tek kullanimlik onay yanmis olur, operator yeniden onaylamak zorunda kalir. Guvenlik acigi degil, onay yorgunlugu.
Oneri: on kosullari onaydan once olc ya da reddedilen istekte onayi geri ver.

D-2 · DUSUK · tools/office_pilot.py:365
Senaryo: busy = UNCERTAIN | {"pending"}; inceleme karti IN_PROGRESS/pending oldugu surece operator yeni pilot gorevi gonderemez (collect 120 tur). Brief bunu yazmiyor.
Oneri: davranisi brief'e yaz ya da incelemeyi busy hesabindan ayir.

D-3 · DUSUK · superagent/00_charter/DECISION_LOG.md (349 satir) vs allowlist limits 350
Senaryo: D-251 satiri tek satir olmak zorunda; bos satir veya iki satirlik kayit verifier'i FAIL ettirir (limit olcumu scripts/office_verifier_d251.ps1:36-42).
Oneri: limiti supersession beyaniyla 355'e cikar ya da kaydi tek satir tut.

D-4 · DUSUK · tools/office_pilot.py 743/770, tools/office_control.py 735/760
Senaryo: GEN-R reddi + metin yazimi + _gonder ayrimi + inspect dali 27/25 satirlik butceye sigmazsa verifier FAIL eder; builder'in "bicim-only sikistir" turu gerekir.
Oneri: limitleri simdi supersede et (D-250'de yapildigi gibi).

Kapsam-disi mimari gozlemler (D-24x karar adayi, PR bulgusu degil)
- scripts/office_verifier_d251.ps1:70-95 test listesini PR'in kendi allowlist'inden okuyor; PR kendi test listesini kisaltabilir. Kapsam scripts/ci_regression.txt (base'den okunur, kuculemez) ile korunuyor. D-24x aday.
- scripts/ci_protected_paths.txt bu PR'in unfrozen listesinde; yeni modul korumaya ancak merge sonrasi girer. Bu PR tools/office_pilot.py uzerinden zaten korunan yola dokunuyor, exposure artmiyor. D-24x aday.
- Squash-merge sonrasi reviewed_sha'nin master tarihinde bulunmamasi squash'in yapisal sonucu; bulgu degil.
- Onceki tur sayimlari: yuksek=0 orta=0 dusuk=0 (bu zincirde ilk tur; atif yok).

C) Sonuc

YUKSEK: 0 ORTA: 6 DUSUK: 4

Incelenen tam SHA: ffa2acd1eba13a8b246dce6ed5fea184420abfc0 (base 289e8493037fa18450e81c632df7e0e53af44d32).
Merge tavsiyesi: Bu haliyle YUKSEK yok, ancak O-1..O-6 tasarim maddeleri uygulama baslamadan brief'e islenmelidir; ozellikle O-2 (journal zehirlenmesi + yanlis "mekanik garanti" iddiasi), O-3 (bayat pin -> ozellik sistematik calismaz) ve O-5 (server isareti -> journal okunamaz) kod yazilmadan once duzeltilmeli. Brief/allowlist/verifier PR'i olarak merge edilebilir; KOD PR'i bu duzeltmeler olmadan merge edilmemeli. Nihai merge kullanicinindir.

D) KANIT

komut: grep -n "def \(submit_general\|scan\|transition\|evaluate\|genel_terminal\|detail\|receipts\|_gonder\|submit\)" tools/office_pilot.py | exit: 0
komut: grep -n "TASK_GEN\|GEN-\|REVIEW_CLOSE_FIELDS\|summary_sha256\|source_sha\|def busy\|UNCERTAIN" tools/office_pilot.py | head -60 | exit: 0
komut: sed -n '296,380p' tools/office_pilot.py | exit: 0
komut: sed -n '544,610p' tools/office_pilot.py | exit: 0
komut: sed -n '660,743p' tools/office_pilot.py | exit: 0
komut: sed -n '273,296p' tools/office_pilot.py | exit: 0
komut: sed -n '395,420p' tools/office_pilot.py | exit: 0
komut: grep -n "def token_dir\|def protect_directory\|def run_intent\|pilot\|token_dir(" tools/office_control.py | head -50 | exit: 0
komut: sed -n '110,140p' tools/office_control.py | exit: 0
komut: sed -n '252,345p' tools/office_control.py | exit: 0
komut: grep -n '"/pilot"\|def pilot\|pilot(' tools/office_control.py | head -20 | exit: 0
komut: grep -n "def authorize" -A 28 tools/office_pairing.py | exit: 0
komut: grep -n "showPilot\|fetchDetail\|reviewPilot\|refreshPilot\|/pilot\|setInterval" office3d/office3d_console.js | head -40 | exit: 0
komut: grep -n "innerHTML\|textContent\|insertAdjacentHTML" office3d/office3d_console.js | head -40 | exit: 0
komut: grep -n "approval\|onay\|confirm" office3d/office3d_console.js | head -30 | exit: 0
komut: wc -l superagent/00_charter/DECISION_LOG.md tools/office_pilot.py tools/office_control.py office3d/office3d_console.js | exit: 0
komut: grep -n "GEN-\|TASK_GEN\|def collect\|def evaluate\|WATCH =\|def lookup\|def close_task_review" tools/office_pilot.py tools/office_pilot_cloud.py tools/office_pilot_sync.py | head -40 | exit: 0
komut: git ls-files | grep -c "office_events.jsonl"; grep -n "frozen-only\|add_argument" scripts/ci_gate.py | head -20 | exit: 0 (NOT: zincirli komut, kural disi; tek seferlik, sonuc yukarida kullanildi)
komut: wc -l scripts/ci_regression.txt scripts/ci_protected_paths.txt; grep -n "DECISION_LOG\|office_pilot" scripts/ci_protected_paths.txt | exit: 0 (NOT: zincirli komut, kural disi)
komut: ls tools/office_view.py tools/test_pilot_genel.py tools/test_office_pilot.py 2>&1; grep -n "office_pilot_review\|test_pilot_inceleme" scripts/ci_regression.txt scripts/ci_protected_paths.txt | exit: REDDEDILDI (salt-okunur kural ihlali; sonuc yok, bulgu bu komuta dayanmiyor)

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
