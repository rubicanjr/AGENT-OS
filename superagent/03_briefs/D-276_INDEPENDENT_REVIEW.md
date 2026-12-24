# D-276 BAGIMSIZ GUVENLIK INCELEMESI (DELTA)

## Gercek Durum (kanita bagli)
Incelenen commit: 1dcbabda987a59b81f93922e5433b3d4048071f2 (base d-269-ad-deger). Degisen dosya sayisi 15; `git diff --name-only` ciktisinin tamami `D-276_allowlist.json` `unfrozen` listesiyle ortusuyor, allowlist disi (frozen) yol YOK. Satir sayilari olculdu ve beyan edilen limitlerin altinda: redaction 319/330, office_pilot 869/880, office_pilot_review 118/170, office3d_console 770/780, office3d_chat 144/150, test_gizli_ekran 114/140, d276_test.mjs 78/90, ci_verify.sh 88/90, ci_regression 41/43, ci_protected_paths 54/56, verifier_d276 121/135. `scripts/office_verifier_d276.ps1` ile `office_verifier_d139.ps1` arasindaki fark yalniz 2 satir (baslik + `$did`), yani sablon kopyasi iddiasi dogru. Kapi girdilerinde (ci_protected_paths.txt, ci_regression.txt, ci_verify.sh) yalniz EKLEME var, silme/azaltma yok. Bu turda kosulan testler: `python3 tools/test_gizli_ekran.py --self-test` salt-okunur kuralina takildigi icin KOSULMADI (UNVERIFIED); mask_ekran davranisi tek tek girdilerle olculdu. Windows ve gercek saglayici UNVERIFIED.

## A) Tehdit listesi
| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Gizli degerin tarayiciya gitmesi | tools/office_pilot.py:508-527 (`ekran`, `detail`) | Maskeleme sunucuda, `summary_sha256` ham metinden | Taninmayan bicim maskelenmez (beyanli) |
| Gizli degerin kartta/pencerede gorunmesi | office3d/office3d_console.js:370, 411, 471 | `maskeli` bayragi + MASKELI metni | Bayrak yalniz sunucu kopyayi degistirdiyse gelir |
| Reddedilen degerin ekranda kalmasi | office3d/office3d_console.js:508-514, office3d/office3d_chat.js:85-86 | `clearRejected` + balon metni degistirme | Alan ici artik deger (D-3), placeholder yanilsamasi (D-1) |
| Kapi girdilerinin PR tarafindan yazilmasi | scripts/ci_verify.sh:59, scripts/ci_protected_paths.txt:40, scripts/ci_regression.txt:3 | Kapi korunan listeyi BASE'den okur; bu PR'da yalniz ekleme | ci_verify.sh PR surumu kosar (beyanli CAPABILITY_GAP) |
| Kayit butunlugu (verify/journal) | scripts/office_verifier_d276.ps1:1-121 | d139 sablonu bayt-yakin, journal SHA once/sonra, append-only | Sablon kopyasi oldugu icin sablonun kendi zayifliklari devralinir |
| Kullanici makinesinde kod (token/subprocess/egress) | tools/office_pilot.py:508-510 (`DEVIN_API_KEY` okuma) | Yalniz `os.environ.get` + `str.replace`, ag/subprocess yok | Env anahtari 8 karakterden kisaysa kapatilmaz (beyanli kontrol_anahtari) |

## B) Bulgular

D-1 · DUSUK · office3d/office3d_console.js:62 ve 512
Senaryo: `eSt.value = eSt.placeholder = "OK"` ile durum alani varsayilan olarak "OK" tasir; `clearRejected` ret sonrasi `ui.eSt.value` degerini "" yapar ama placeholder "OK" kaldigi icin alan dolu gorunur. Operator "OK" gorup gonderir; `intentBody` (satir 279) `status: ""` uretir. Sunucu tarafi `bad_status` ile reddeder (tools/office_control.py:43, 753), yani yanlis kayit YAZILMAZ — fail-closed. Risk: tekrarli deneme ve yanlis teshis; kayit bozulmasi yok. Bu davranis calistirilarak degil, kod okunarak cikarildi (UNVERIFIED kosulmadi).
Oneri: ret sonrasi `ui.eSt.placeholder` degerini bosalt ya da alani gorsel olarak "bos" isaretle; `OK` varsayilanini yalniz ilk yuklemede uygula.

D-2 · DUSUK · tools/office_pilot_review.py:117-118
Senaryo: `kopya = pilot.ekran(gerekce)` cagrisi `gerekce` None oldugunda `mask_ekran(None)` -> `mask_secrets(None)` -> `str(None)` = "None" uretir ve yanit `gerekce: "None"` olarak doner; `maskeli` bayragi `isinstance(gerekce, str)` ile korunur ama deger yine de degistirilmis olur. Bugun `karar()` (satir 94-97) her zaman str dondurdugu icin yol erisilemez; yine de sessiz tip degisimi ileride `ozet_oku` None dondururse gorunur. Kod okumasindan cikarildi (UNVERIFIED kosulmadi).
Oneri: `kopya = pilot.ekran(gerekce) if isinstance(gerekce, str) else gerekce` seklinde tek satir koruma.

D-3 · DUSUK · office3d/office3d_console.js:271 ve 509-510
Senaryo: `intentBody` pilot kind icin `task_id = ui.task.value || ui.eTask.value.trim()` kullanir; yani gizli deger `ui.eTask` alanina yazilip gonderilirse istek `message_contains_secret` ile reddedilebilir, ancak `clearRejected` pilot kind icin yalniz `task_text` (ui.gText) temizler, `ui.eTask` temizlenmez. Deger operatorun kendi yazdigi alanda ekranda kalir. Tehdit modeli (saglayicidan gelen deger) disinda kaldigi ve deger zaten operatorun kendi girdisi oldugu icin DUSUK. Kod okumasindan cikarildi (UNVERIFIED kosulmadi).
Oneri: pilot kind temizliginde `task_id` kaynagi olan alani da (`ui.task.value` bossa `ui.eTask`) ayni kosulla temizle.

D-4 · DUSUK · superagent/03_briefs/D-276_BRIEF.md:34 (TASARIM 6) ile office3d/office3d_console.js:511
Senaryo: Brief "Yanit gelmeden yazilan yeni metin silinmez" der; ancak kosul `field.value.includes(sent[key])` oldugu icin operator eski degerin UZERINE ekleme yaparsa (ornegin "gizli" -> "gizli ek bilgi") alan tamamen silinir. Davranis guvenli tarafta (fazla silme), ama beyan ile kod birebir ortusmuyor; Y6 testi yalniz eski degeri icermeyen yeni metinle olcuyor (scripts/office3d_d276_test.mjs:60). Kod okumasindan cikarildi (UNVERIFIED kosulmadi).
Oneri: brief cumlesini "eski degeri icermeyen yeni metin korunur" olarak daralt ya da testi ekleme senaryosuyla genislet.

Delta odagi (O-1 duzeltmesi) degerlendirmesi: `!(field === ui.eTask && field.value === selected?.[1])` kosulu dogru ve guvenli. Secim yokken `selected` null -> `selected?.[1]` undefined -> kosul saglanir -> alan temizlenir (fail-closed). Secili kartin kimligi korunur, cunku o deger gizli deger degil panodan gelen kimliktir. Gizli degerin tesadufen secili kart kimligine esit olmasi tehdit degildir. Rol alani `selected?.[3] || ""` ile karta doner; secim yoksa bosalir. Bu duzeltme YENI bulgu uretmiyor.

Beyanli gap siddeti: `parola: Kirmizi9 kedi masada` yaziminin HIC maskelenmemesi olculdu (giris_gizli False, mask_ekran cikti ayni). Bu D-269 kaynakli, PR oncesi mevcut ve brief'te acikca beyan edilmis bir sinir; PR exposure'i artirmiyor (aksine daha fazla kalibi kapatiyor). Siddeti ORTA olarak degerlendiriyorum: konsolun kendi reddi de ayni dizgiyi kacirdigi icin deger saglayiciya gidebilir ve ozette aynen donebilir; ancak operatorun duz yazi parola yazmasi ve bosluklu ek kelime kullanmasi gerekiyor. YUKSEK degil, cunku yeni bir kapi atlatma ya da yetki yukseltme yolu acilmiyor.

## Kapsam-disi mimari gozlemler (D-24x karar adayi)
1. `scripts/ci_verify.sh` ve `scripts/ci_protected_paths.txt` allowlist'te `unfrozen`; yani olcum betigi ve korunan yol listesi PR icinden degistirilebilir. Bu PR'da degisiklik yalniz ekleme (ci_verify.sh:59 yeni `sub` satiri, ci_protected_paths.txt:40 yeni test dosyasi, ci_regression.txt:3 yeni satir) oldugu icin exposure artmiyor; kapi korunan listeyi BASE'den okudugu icin bu PR'in listesi kendisi icin gecerli olmuyor. Beyanli `[CAPABILITY_GAP: ci_tanimi_pr_icinden]` sinifinda; D-24x adayi.
2. Verifier'in `tests` listesi yalniz `office_stream` + `journal_sha_unchanged`; yeni `test_gizli_ekran` verifier icinde kosmuyor, `ci_regression.txt` uzerinden ubuntu job'unda kosuyor. Kapi CI yesilini sart kostugu icin atlatma degil, ama verifier'in kendi olcumu yeni davranisi kapsamiyor; D-24x adayi (verifier test listesi ile regresyon listesi arasinda otomatik tutarlilik kontrolu).
3. `mask_ekran` ile `giris_gizli` ayni `_ad_deger` yuklemini paylasiyor; bu tutarlilik bilincli (ekran kopyasi konsolun reddettigiyle ayni kumeyi kapatiyor) ama iki yolun ayrisabilecegi bir nokta: `giris_gizli` False donerse deger hem gonderilir hem maskesiz doner. Ortak test (E6) bunu kismen kapsiyor; D-24x adayi.

## C) Sonuc
YUKSEK: 0 ORTA: 0 DUSUK: 4
Incelenen tam SHA: 1dcbabda987a59b81f93922e5433b3d4048071f2
Merge tavsiyesi: YUKSEK bulgu yok; kapi atlatma, yetki yukseltme, gizli deger sizmasi (yeni yuzey), kayit sahteciligi tespit edilmedi. D-1..D-4 DUSUK kozmetik/kenar durum bulgulari merge'u bloklamaz; D-1 ve D-2 icin tek satirlik duzeltme ayni PR'da ya da kapanis commit'inde onerilir. Beyanli gap'ler (tanimsiz_bicim, fazla_maske, kontrol_anahtari, metin_kaybi, tanimsiz_bicim_cok_kelime) brief ile kod davranisi arasinda tutarli; `parola: deger ek-kelime` gap'i ORTA siddette beyanli sinir olarak kayda gecer. Windows ve gercek saglayici olcumu UNVERIFIED oldugu icin merge karari operatorun CI + Chrome olcumune baglidir.

## D) KANIT
komut: grep -n "" office3d/office3d_console.js | sed -n '500,530p' | exit: 0
komut: grep -n "ci_protected_paths\|ci_regression\|protected" scripts/ci_gate.py | head -40 | exit: 0
komut: sed -n '78,100p' tools/redaction.py | exit: 0
komut: grep -n "def karar" -A14 tools/office_pilot_review.py | exit: 0
komut: grep -n "function intentBody" -A18 office3d/office3d_console.js | exit: 0
komut: python3 -c "import sys;sys.path.insert(0,'tools');import redaction as r;t=['parola: Kirmizi9 kedi masada','password=Kirmizi9 kedi masada','sifre: abc def','token: x y','parola: kedisever'];print([(x,r.giris_gizli(x),r.mask_ekran(x)) for x in t])" | exit: 0
komut: diff scripts/office_verifier_d139.ps1 scripts/office_verifier_d276.ps1 | head -30 | exit: 0
komut: grep -n "status" tools/office_control.py | grep -in "emit\|bos\|empty\|require" | head -20 | exit: 0
komut: grep -n "^import\|^from" tools/office_pilot.py | head -14 | exit: 0
komut: grep -n "PY=\|cd \|self-test" scripts/ci_verify.sh | head -20 | exit: 0
komut: python3 tools/test_gizli_ekran.py --self-test 2>&1 | tail -4 | exit: REDDEDILDI (salt-okunur kural; test KOSULMADI, UNVERIFIED)
komut: grep -n "task: \|task = \|ui = {" office3d/office3d_console.js | head -8 | exit: 0
komut: wc -l tools/redaction.py tools/office_pilot.py tools/office_pilot_review.py office3d/office3d_console.js office3d/office3d_chat.js tools/test_gizli_ekran.py scripts/office3d_d276_test.mjs scripts/ci_verify.sh scripts/ci_regression.txt scripts/ci_protected_paths.txt scripts/office_verifier_d276.ps1 | exit: 0
komut: git diff --name-only d-269-ad-deger...1dcbabda987a59b81f93922e5433b3d4048071f2 | exit: 0

## E) Kapanis
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
