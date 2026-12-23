# D-244 BAGIMSIZ ON-INCELEME (FULL_SECURE, tasarim asamasi)

## Gercek Durum (kanita bagli)

- Incelenen commit: `b5214982ea7696dcf1c095938c0b2cd3a26f0eee` (base `origin/master`). Diff yalniz 3 dosya, +249 satir:
  `scripts/office_verifier_d244.ps1` (yeni, 121 satir), `superagent/03_briefs/D-244_BRIEF.md` (yeni, 89),
  `superagent/03_briefs/D-244_allowlist.json` (yeni, 39). Kod/test/rapor YOK — bu tur FULL_SECURE on-inceleme oldugu icin
  eksik artefakt bulgu SAYILMADI; inceleme BRIEF'in TASARIM + TEHDIT ANALIZI + SELF-TEST LISTESI'sine yapildi.
- **Kok neden iddiasi DOGRU (olculdu, kod okumasi).** `tools/office_control.py:461` her `--serve`'de
  `TOKEN = secrets.token_urlsafe(24)` uretir; `:447` `cls.pairing = office_pairing.Pairing(cls.token)`; oturum index'i
  `tools/office_pairing.py:121` (`redeem`), `:137` (`active`), `:154` (`_slide`) hep `store_index(self.key, session)`.
  Yani store anahtari her acilista doner -> restart'ta oturum 401. Brief'in teshisi kodla birebir tutuyor.
- **Test boslugu iddiasi DOGRU.** `tools/test_pairing_store.py:19` `Pairing(self.key, ...)`; `tools/test_office_pilot.py:31,120`
  ve `tools/test_pilot_genel.py:46` de tek `key` verir. Iki ornege ayni anahtar verildigi icin gercek restart temsil edilmiyor.
- **Konsol iddiasi DOGRU (kod okumasi, tarayicida olculmedi).** `office3d/office3d_console.js:357-370` `checkIntents`
  yalniz `401/403`'te `session=""` yapar, ag hatasinda korur; `:515` `setInterval(checkIntents, 5000)`.
- **Verifier deseni onayli:** `scripts/office_verifier_d244.ps1`, `D-139`->`D-244` degisimi sonrasi d139 ile **bayt-esit**
  (olculdu: IDENTICAL). AGENTS.md Faz A adim 5'in istedigi kopya; korunan yol sayilmaz. Fail-closed davranislar
  (bos cikti + exit 0 -> FAIL, journal SHA sentinel, `FROZEN_VIOLATIONS` yoksa FAIL) d139'dan miras ve yerinde.
- **Yeni yetki siniri acilmiyor:** `pairing.key`'i okuyabilen aktor ayni dizindeki `control.token`'i da okur
  (`office_control.py:98-99` ayni `token_dir()`), yani T-2'de yazildigi gibi "yeni yetki siniri asilmaz". Bu yuzden
  kalici anahtar tek basina YUKSEK degil. D-233 zaten "oturum restart'ta yasar" sozunu vermisti; D-244 o sozu gerceklestiriyor.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| T-1 store tek basina calinir | `tools/office_pairing.py:31,121` | yalniz HMAC index saklanir, ham session diske yazilmaz | DUSUK — oturum uretilemez |
| T-2 `pairing.key` + store yazma -> sahte oturum | `office_pairing.py:31` + `office_control.py:98` | ayni kullanici `control.token`'i da okur; yeni sinir yok | ORTA — etki artik restart'la SIFIRLANMAZ, telafi yok (B-2) |
| T-3 onceden yerlestirilmis anahtar (symlink/0644/bozuk) | `office_control.py:209-231` (`_persist`), brief madde 2 | symlink reddi + 0600/ACL + bicim kontrolu, aksi halde yeni anahtar | DUSUK — sessiz toplu logout (B-4) |
| T-4 calinan session id restart'tan sag cikar | `office_pairing.py:14-15` | IDLE 8s / CAP 7g | ORTA — D-233 kabulu, D-244 penceresi buyutuyor |
| T-5 toplu iptal | brief T-5 | servisi durdur + dosya sil | ORTA — canli serviste iptal yok, komut yok (B-2) |
| T-6 es zamanli iki `--serve` | brief T-6 | "port tek sahipli + ofis_servis kilidi" | ORTA — iddia UNVERIFIED, TOCTOU (B-3) |
| T-7 `_persist` hedef-yol refaktoru token yazimini bozar | `office_control.py:209-231` | R9 "mevcut testler gevsetilmeden gecer" | ORTA — kontrol duzleminin en kritik fonksiyonu (B-1) |
| T-8 `AGENT_OS_TOKEN_DIR` senkron klasore isaret eder | `office_control.py:98` | yok | DUSUK — kalici sir bulut yedegine duser (B-5) |
| T-9 anahtar bicim kontrolu gevsek kalir | brief madde 2 ("bicim tam uyuyor") | somut desen brief'te YOK | DUSUK (B-6) |

## B) Bulgular

**B-1 · ORTA · `tools/office_control.py:209-231` + brief TASARIM madde 3**
Senaryo: `_persist(tok)` bugun hedef yolu kendi icinde `token_path()` ile sabitler ve `if p.is_symlink(): raise` ile
token yolunu korur. Tasarim bunu "hedef-yol parametresi alir" diye degistiriyor. Parametre yanlis baglanirsa (varsayilan
arg, symlink kontrolunun yanlis yola uygulanmasi, ACL dogrulamasinin atlanmasi) kontrol duzleminin en kritik yazma yolu
sessizce zayiflar; C24-C33 testleri (`office_control.py:588-645`) bunu yakalar ama brief bunu acik bir kabul kriteri
olarak yazmiyor. Oneri: brief'e "token yolu icin symlink/0600/ACL kontrolleri refaktor SONRASI da ayni sirada kosar;
C24-C33 degismeden gecer" maddesi ve `_persist(tok, path=None)` imzasinda `None -> token_path()` sozlesmesi eklensin.

**B-2 · ORTA · brief TEHDIT T-2/T-5, `tools/office_pairing.py:14-15`**
Senaryo: `pairing.key` artik surec omru degil, kurulum omru boyunca yasayan bir sir. Bir kez sizarsa (yedek, senkron
klasor, hatali log) saldirgan store'a yazabildigi surece SINIRSIZ sure oturum uretebilir; `control.token`'in aksine
servisi yeniden baslatmak bunu iptal ETMEZ. Brief bunu T-2'de kabul ediyor ama **donme (rotation) ve iptal yolu
tanimlamiyor**; T-5 "servisi durdur + dosya sil" diyor, canli serviste iptal yok ve operator icin komut yok.
Oneri: `pairing.key` icin (a) operator komutu (`--rotate-store-key` / `--revoke-all-sessions`), (b) istege bagli
periyodik donme (orn. 30 gun, eski store tek seferde gecersiz), (c) T-5'i operator notuna + rapora yazma zorunlulugu.

**B-3 · ORTA · brief T-6, `tools/office_control.py:446-448`**
Senaryo: iki surec ayni anda anahtar yokken baslarsa ikisi de uretir, son yazan kazanir; diger surec bellekteki eski
anahtarla servis vermeye devam eder ve store'a yazilan index'ler uyusmaz -> oturumlar sessizce duser. Brief'in telafisi
("port tek sahipli, `ofis_servis` kilidi var") bu repoda **UNVERIFIED (kosulmadi)**; `make_server` (`:446-448`) kilit
icermiyor. Oneri: anahtar uretimi `O_EXCL` ile yarisa kapali olsun ve kaybeden surec kazananin anahtarini OKUSUN
(uretip ezmesin); T-6'ya bu kabul testi eklensin.

**B-4 · DUSUK · brief TASARIM madde 2/4**
Senaryo: anahtar dosyasi gecici olarak okunamazsa (Windows'ta kilit, ACL kontrolu titremesi) tasarim "yenisi uretilir"
diyor; bu tum oturumlari dondurur ve eski dosyanin uzerine yazar — yani gecici bir ariza kalici toplu logout'a donusur.
Guvenlik acisindan fail-closed dogru, ama kullanilabilirlik riski ve "sessiz" davranis. Oneri: okunamayan ama VAR OLAN
anahtar icin once yeniden uretme degil, servisi kalici olmayan modda ac + stderr'e deger icermeyen uyari; uzerine yazma
yalniz operator onayi/`--force-new-key` ile.

**B-5 · DUSUK · `tools/office_control.py:98`**
Senaryo: `AGENT_OS_TOKEN_DIR` kullanici tarafindan senkron bir klasore (OneDrive/Dropbox) yonlendirilirse kalici
`pairing.key` bulut yedegine duser; token her acilista dondugu icin bu risk D-244 ile YENI olarak doguyor.
Oneri: brief'e "token_dir senkron klasor olamaz" kontrolu/uyarisi ve rapora operator notu.

**B-6 · DUSUK · brief TASARIM madde 2**
Senaryo: "bicim tam uyuyor" soyut; `token_urlsafe(32)` icin beklenen desen `^[A-Za-z0-9_-]{43}$`. Gevsek kontrol
(orn. yalniz bos olmayan) kesilmis/yerlestirilmis anahtari kabul eder. Oneri: desen brief'e ve R4'e birebir yazilsin.

**B-7 · ORTA · brief SELF-TEST LISTESI R1 vs `D-244_allowlist.json` `tests`**
Senaryo: allowlist `tests` yalniz `office_pairing`, `test_pairing_store`, `office_control` kosuyor; verifier testleri
bu listeden okuyor (`scripts/office_verifier_d244.ps1:76-95`). R1 "GERCEK `--serve` sureci: pair -> durdur -> baslat ->
ayni oturum 200" bir alt-surec/restart testi ve **hangi dosyada yasayacagi brief'te yazmiyor**. `test_pairing_store.py`
limiti 200->260 (+60) R1..R8'in tamamini tasimaya dar olabilir; R1 oraya girmezse CI ana duzeltmeyi HIC olcmez.
Ayrica `make_server` varsayilani degismedigi icin (brief madde 7) mevcut self-test'ler uretim `--serve` baglantisini
kullanmaz — yani store_key baglantisi yalniz R1 ile kanitlanabilir. Oneri: R1'in dosyasini (tercihen
`tools/test_pairing_store.py` icine subprocess'li tek test) ve limit artisini brief'te acikca yaz; R1 yoksa
`office_control` self-test'ine `--serve` benzeri bir baglanti testi ekle.

**B-8 · DUSUK · brief KANIT bolumu**
"Gercek servis olcumu (linux VM, `f5c3425` ...)" bir SHA'ya atif yapiyor; bu SHA bu PR'in agacinda degil ve olcum
komutu/URL yok. Iddia makul (kok neden kodla dogrulandi) ama kayit olarak tekrar uretilebilir degil. Oneri: olcum
komutunu (env + iki `--serve` + `curl /intents`) rapora yaz.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)

- **D-24x-a (ORTA, pre-existing):** Verifier'in test listesi PR'in KENDI `allowlist.json`'undan okunur
  (`office_verifier_d244.ps1:76-95`); yani PR hangi testin kosacagini kendi yazar. Telafi `scripts/ci_regression.txt`
  tabanidir (base'den okunur, kuculemez) — bu yuzden exposure ARTMIYOR. AGENTS.md'de `ci_tanimi_pr_icinden` olarak
  beyan edilmis; D-244 bunu zayiflatmiyor. Karar adayi: allowlist `tests` alaninin base'deki regresyon listesiyle
  kesisim zorunlulugu.
- **D-24x-b (DUSUK, pre-existing):** Verifier sablonunun bayt-esit kopya deseni (olculdu: IDENTICAL) surdurulebilir;
  ancak d139'daki bir hata tum kararlara kopyalanir. Karar adayi: ortak `office_verifier_ortak.ps1` + ince sarmalayici.
- **D-24x-c (bilgi):** Squash-merge sonrasi `reviewed_sha`'nin master tarihinde bulunmamasi yapisal sonuctur; bulgu degil.
- **D-24x-d (bilgi):** Zincir review'larinda agactaki onceki tur kayitlari gecicidir; kapanis commit'inde son turla degisir.

## C) Sonuc

YUKSEK: 0 ORTA: 4 DUSUK: 3

Incelenen tam SHA: `b5214982ea7696dcf1c095938c0b2cd3a26f0eee` (base `origin/master`).

**Uygulamaya gecilebilir mi?** Tasarim yonu DOGRU ve kok neden kanitli; yeni bir yetki siniri acmiyor, D-233'un zaten
beyan ettigi davranisi gerceklestiriyor. Ancak **oldugu gibi degil, B-1, B-2, B-3 ve B-7 kapatildiktan sonra**:
(a) `_persist` refaktorunun token yolunu zayiflatmadigi acik kabul kriteri olsun, (b) kalici anahtar icin donme/iptal
yolu tanimlansin, (c) anahtar uretimi yarisa kapali olsun, (d) R1'in hangi dosyada kosacagi ve limit artisi yazilsin.
B-4/B-5/B-6 brief metnine tek paragraf eklenerek kapanir. Bu dort madde yazilmadan uygulamaya gecilirse, duzeltmenin
kendisi CI'da olculmeden yesil alma riski (B-7) ve kontrol duzlemi regresyon riski (B-1) tasinir.

## D) KANIT

komut: sed -n '1,140p' tools/office_pairing.py | exit: 0
komut: grep -n "TOKEN\|store_index\|Pairing(\|_persist\|pairing.key\|token_dir" tools/office_control.py | head -60 | exit: 0
komut: sed -n '200,300p' tools/office_control.py | exit: 0
komut: sed -n '440,470p;680,700p' tools/office_control.py | exit: 0
komut: grep -rn "store_index\|Pairing(" tools/ scripts/ | head -30 | exit: 0
komut: wc -l tools/office_pairing.py tools/office_control.py tools/test_pairing_store.py scripts/ci_regression.txt scripts/office_verifier_d139.ps1 | exit: 0
komut: cat scripts/ci_regression.txt | exit: 0
komut: python3 -c "import re;a=open('scripts/office_verifier_d139.ps1').read().replace('D-139','D-244');b=open('scripts/office_verifier_d244.ps1').read();import difflib;print(''.join(list(difflib.unified_diff(a.splitlines(1),b.splitlines(1)))[:60]) or 'IDENTICAL')" | exit: 0
komut: grep -n "checkIntents\|401\|403\|session" office3d/office3d_console.js | head -40 | exit: 0
komut: diff <(sed 's/D-139/D-244/g' scripts/office_verifier_d139.ps1) scripts/office_verifier_d244.ps1 | head -40 | exit: 2

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
