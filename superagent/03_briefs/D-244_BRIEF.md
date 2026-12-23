# D-244 BRIEF — oturum kaydi token'dan bagimsiz kalici anahtara baglanir (D-233 duzeltmesi)

## KARAR ID
D-244 · kontrol servisi yeniden baslayinca konsol oturumu yasar; D-233'un olculen kusuru kapanir.

## ROL
ARCHITECT (Faz A). Guvenlik-kontrol duzlemi: FULL_SECURE — uygulama, on-inceleme (yuksek=0) SONRASINDA yazilir.

## HEDEF
D-233 "servis restart'i oturumu OLDURMEZ" der; gercek serviste oturum her restart'ta 401 alir. Oturum
index'ini, her acilista yenilenen token yerine ayri ve kalici bir anahtarla hesapla. Bilet ve onay semantigi degismez.

## KANIT
- Gercek servis olcumu (linux VM, `f5c3425`, gecici AGENT_OS_TOKEN_DIR, `office_control.py --serve`): pair 200 ->
  /intents 200 -> restart -> /intents 401; store'da kayit 1, token onceki ile ayni DEGIL.
- Kok neden: `main` her `--serve`'de `TOKEN = secrets.token_urlsafe(24)` uretir; `make_server` bunu
  `Pairing(cls.token)` ile verir; `store_index(key, session)` HMAC anahtari olarak ayni degeri kullanir.
- Test boslugu: `test_restart_oturum_kalici` iki ornege AYNI `self.key`'i verir; gercek restart'i temsil etmez.
- D-233_INDEPENDENT_REVIEW "HMAC anahtari kaliciligi UNVERIFIED (kosulmadi)" diye isaretlemisti.
- Tarayici: `office3d_console.js` `checkIntents` ag hatasinda `session`'i korur, yalniz 401/403'te siler; 5 sn'de bir
  yoklar. Sunucu oturumu tanirsa konsol kendiliginden doner (kod okumasi; tarayicida olculmedi).

## DONDURULMUS
office3d/**, tools/office_pilot.py, tools/office_pilot_cloud.py, tools/office_pilot_sync.py, .github/workflows/**

## TRAP LISTESI
T1..T16 (`TRAP_LIST.md`) okundu. T5: pay birak. T6: PASS yalniz CI ile.

## TASARIM
1. Dosya: `token_dir()/pairing.key`, icerik `secrets.token_urlsafe(32)`. Repo disinda; log'a, HTTP'ye, panoya yazilmaz.
2. Okuma kosulu: symlink degil, normal dosya, bicim `[A-Za-z0-9_-]{43}`, izin ozel (posix: sahip uid + 0600; windows:
   `_win_acl_verify`). Biri tutmazsa anahtar KULLANILMAZ ve UZERINE YAZILMAZ; madde 4'teki gecici kip calisir (B-4, B-6).
3. Yazma: `_persist(tok, path=None)`; `None` = `token_path()`, davranis aynen. Symlink/0600/ACL kontrolleri iki yolda da ayni
   sirada kosar; C24-C33 DEGISMEDEN gecer (B-1). Anahtar yolunda yayin `os.link` ile yapilir: hedef varsa basarisiz olur,
   ezmez; kaybeden surec kazananin anahtarini okur (B-3).
4. Yazma basarisizsa servis bugunku davranisla acilir: index anahtari = o acilisin token'i (oturum restart'ta duser),
   stderr'e degersiz uyari. Korunmasiz anahtar asla kullanilmaz.
5. `Pairing(key, ..., store_key=None)`: `key` yalniz bilet imzasi, `store_key` yalniz oturum index'i. `None` -> `key`
   (mevcut cagiranlar ve testler degismez). Bilet anahtari her acilista yenilenmeye devam eder.
6. `office_control.py` pilot-pencere temizligindeki `store_index(pairing.key, ...)` cagrisi `store_key` kullanir;
   aksi halde acik onay pencereleri yanlislikla silinir.
7. `make_server` varsayilani degismez; kalici anahtari yalniz `--serve` yolu verir (self-test gercek dizine yazmaz).
8. Iptal/dondurme (B-2): `python tools/office_pairing.py --revoke-all` anahtari ve store'u siler. Sonra
   `pairing.revoked` damgasini yeniler; acik servis her oturum denetiminde damgaya bakar, degistiyse bellekteki tum
   oturumlari dusurur. Gecici kipte de gecerlidir (r1 O-2, r2 N-1). Damga yazilamazsa komut hata ile biter. Periyodik dondurme eklenmedi (REDDEDILENLER).

## TEHDIT ANALIZI
- T-1 store tek basina calinirsa: yalniz HMAC index; oturum uretilemez (D-233 ile ayni).
- T-2 `pairing.key` + store'a YAZMA erisimi: oturum sahte uretilebilir. Ayni kullanici `control.token`'i da okur;
  yeni yetki siniri asilmaz, ama etki artik restart'la SIFIRLANMAZ.
- T-3 onceden yerlestirilmis anahtar (symlink, gevsek izin, bozuk icerik): madde 2 reddeder.
- T-4 calinan oturum id'si restart'tan sag cikar: IDLE 8 saat, CAP 7 gun ile sinirli (D-233 kabulu).
- T-5 toplu iptal: `--revoke-all` tek adim; acik serviste aninda gecerli. Yalniz store dosyasini
  silmek bellekteki oturumu DUSURMEZ (olculdu: 200); rapora ve operator notuna yazilir.
- T-6 es zamanli iki `--serve`: madde 3'teki ezmeyen yayin; R10 olcer.
- T-7 senkron klasor (B-5): varsayilan `%LOCALAPPDATA%` senkron degildir. `AGENT_OS_TOKEN_DIR` senkron klasore
  yonlendirilmemeli; rapora operator notu yazilir, kod kontrolu eklenmez.

## LIMIT + HEDEF
- tools/office_control.py: limit <=700 (degismez), hedef <=699
- tools/office_pairing.py: limit <=320 (D-233'teki 245'in supersession'i), hedef <=310
- tools/test_pairing_store.py: limit <=345 (D-233'teki 200'un supersession'i), hedef <=330
- scripts/ci_regression.txt: limit <=50; bu brief <=125; rapor <=90

## ARTEFAKT LISTESI
1. `tools/office_pairing.py` — `store_key` + anahtar okuma/uretme.
2. `tools/office_control.py` — `_persist` hedef yolu, `--serve` baglantisi, pilot-pencere index'i.
3. `tools/test_pairing_store.py` — asagidaki testler.
4. `scripts/ci_regression.txt` — taban artisi.
5. `scripts/office_verifier_d244.ps1` — d139 kopyasi.
6. `superagent/03_briefs/D-244_BRIEF.md`, `D-244_allowlist.json`, `D-244_PRE_REVIEW.md`, `D-244_REPORT.md`,
   `D-244_INDEPENDENT_REVIEW.md`.
7. `superagent/04_docs_memory_context/qa_reports/D-244.json`, `D-244-review.json`.
8. `superagent/00_charter/DECISION_LOG.md` — karar satiri (ekleme).

## SELF-TEST LISTESI
R1-R8 ve R10 `tools/test_pairing_store.py` icindedir; CI tabani `ci_regression.txt` ile olculur (B-7).
- R1: GERCEK `--serve` sureci: pair -> durdur -> baslat -> ayni oturum /intents 200; token degismis olmali.
- R2: farkli `key` + ayni `store_key` -> oturum yasar; farkli `store_key` -> duser.
- R3: onceki acilisin bileti yeni acilista reddedilir (bilet anahtari donmeye devam eder).
- R4: anahtar symlink / 0644 / bozuk -> kullanilmaz, dosya degismez, servis gecici kipte acilir.
- R5: anahtar yazilamazsa servis acilir, oturum restart'ta duser, uyarida deger yok.
- R6: anahtar degeri store'da, HTTP yanitinda ve surec ciktisinda gecmez; dosya 0600 / windows ACL dogrulanir.
- R7: `--revoke-all` -> oturum acik serviste aninda ve restart sonrasi duser, gecici kip dahil; yeni eslestirme calisir.
- R8: ayri `store_key` ile pilot onay penceresi korunur.
- R9: mevcut office_pairing, test_pairing_store, office_control, test_office_pilot, test_pilot_genel testleri gevsetilmeden gecer.
- R10: es zamanli uretimde tum cagiranlar AYNI anahtari alir; var olan anahtar ezilmez.

## ON-INCELEME YANITI
`D-244_PRE_REVIEW.md` (deepseek, `b521498`, yuksek 0). B-1 madde 3 · B-2 madde 8 · B-3 madde 3 + R10 · B-4/B-6 madde 2 ·
B-5 T-7 · B-7 test yeri + limit · B-8 olcum adimlari raporda. Not: verdict satiri orta 4 / dusuk 3 der, govdede
dusuk etiketli 4 bulgu var (B-4, B-5, B-6, B-8); rapor bayt degismeden eklendi.

## CAPABILITY GAPS
- [CAPABILITY_GAP: tarayici_restart_olcumu] — konsolun kendiliginden donusu aktivasyonda gozle dogrulanacak.

## REDDEDILENLER
- 30 gunluk otomatik dondurme: oturum CAP'i zaten 7 gun; saat bagimli ek durum getirir, `--revoke-all` yeterli.
- Token'i kalici yapmak: tam yetkili kimlik bilgisinin omrunu uzatir.
- Oturum id'sini tarayici deposuna yazmak: D-233'te operator kararina birakildi, kapsam disi.

## CIKTI
Yollar + satir + SHA256 + self-test + QA + TRAP raporu; commit yalniz karar dalinda, merge operatorde.
