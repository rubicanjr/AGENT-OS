# D-264 RAPOR — düğme kayması, durdurma izi, gönderim metni

## Gerçek Durum (kanıta bağlı)
Bağımsız inceleme `66d6f92` için tamamlandı: yüksek 0, orta 5, düşük 8 (O-1 açık risk). Sonraki kod değişikliği (son bölüm) yeni bağımsız inceleme ister. FULL_SECURE ön incelemesi, verify kaydı ve merge YAPILMADI. Ölçümler Linux'ta ve sahte sağlayıcıyla yapıldı; Windows ölçülmedi.
İlk ölçüm tabanı: `490999822a6891c7494b512d8507463b4da7a525`. Güncel taban `master` `56b7d3e`; son bölüme bakın.

## P-1: düğme koordinatları (gerçek Chrome, gerçek Control; piksel, x aralığı)

| Geçiş | Eski | Yeni |
|---|---|---|
| Sonuç geldi | Kabul 943-993, Ret 993-1030 | Aynı |
| İnceleme durumu geldi (1,3-2,5 sn sonra) | **İncelet 943-1092**, Kabul 1092-1142, Ret 1142-1179 | Kabul 943-993, Ret 993-1030, İncelet 1030-1179 |
| İnceleme başladı | Kabul İncelet'in yerine geldi (943-993) | Kabul ve Ret yerinde |
| Kart kendiliğinden durdu | **kapat 1008-1168**, Durdur'un yerine (1102-1159) geldi | Durdur 943-1000 yerinde, kapat 1000-1160 |
| Durdurma bitti, Durdur kayboldu | kapat 943-1103 | kapat 943-1163, Durdur'un yerine (943-1000) geldi: **açık, düşük** |

Ölçüm: her karede görünen düğmelerin yeri kaydedildi; bir düğmenin görülmüş yerine sonradan başka düğme gelirse kayma sayıldı. Yeni sürümde Kabul ve Ret için kayma 0. Durdur ve kapat, Kabul görünürken hiç görünmez (kart durumları ayrı). Düğme satırı metin uzayınca dikey oynar; eski yerine metin gelir, düğme gelmez.
Son satırdaki açık kaymanın sonucu: kapatma iki bilgi ve iki onay ister, tek tıklama kart kapatmaz.

## P-3: yanıt gelmeden ofis kapanıp açılırsa (gerçek Chrome, servis `DELETE` sürerken kapatıldı)

| Sağlayıcı | Yeniden açılışta eski (prova) | Yeni |
|---|---|---|
| `running` | "Görev çalışıyor", iz yok | "Durdurma isteğinin sonucu belirsiz… bittiğini görmeden kapatmayın" |
| `suspended` | "geçmişi bilinmiyor" | Aynı belirsiz metni |
| `exit`, çıktısız | "geçmişi bilinmiyor" | Aynı belirsiz metni |
| `exit`, geçerli çıktı | Kabul/Ret, uyarı yok | "Durdurma istendi… Çıktı yarım olabilir", Kabul/Ret |

Yeniden açılışta kendiliğinden ikinci `DELETE` gitmedi. Eski sütun, prova raporundandır (`7bfe484` + D-254/D-255 yamaları).
Kalıcı kayıt olmadan çözüm yok; yanlış alarm sayımı ve seçenekler brief'te. Günlük şeması değişmedi.

## P-5: ağsız gönderim (gerçek Chrome)

| Durum | Ekran | Sağlayıcıya ulaşan POST |
|---|---|---|
| GitHub ve sağlayıcı kesik | "GEN-AG1 · Gönderilmedi: sağlayıcıya istek gitmedi…"; kart ve claim yok | 0 |
| Ağ döndü, 30 sn | Kendiliğinden gönderim yok; elle yeniden gönderince tek oturum | 1 |
| GitHub açık, sağlayıcı kesik | Kart `submission_uncertain`: "Gönderimin sonucu belirsiz; oturum açılmış olabilir" | 0 |

Hatanın yerine göre kesin/belirsiz tablosu brief'in TASARIM bölümündedir. Yanıtın kaybolması ve 5xx yalnız Node testinde ölçüldü (B1-B5).

## Testler (Linux)

| Ölçüm | Yeni kod | Eski kod |
|---|---|---|
| `test_pilot_iz` | 11/11 | 8'i düşüyor: I1, I3, I4, I5, I6, G1, G2, G3 |
| `office3d_d264_test` | 12/12 | 8'i düşüyor: Q2, Q3, Q5, B1-B5 |
| Bilerek konan 14 hata | 13'ü yakalandı | - |

Yakalanmayan hata İncelet ile Durdur'un yerini değiştirir; ikisi aynı anda görünmediği için davranış aynıdır. Eski kodda düşmeyen I2, G4, G5, Q1, Q4, B6 ve B7 korunması gereken davranışı ölçer.
`scripts/ci_verify.sh`, yama atılacak bir yerel klonda commit edilerek koşuldu: karar kapısı dışındaki bütün denetimler geçti (`test_office_pilot` 42, `genel` 42, `kurtarma` 30, `durdur` 23, `kilit` 15, `tekrar` 11, `inceleme` 16, `durum` 13, `pairing_store` 23, `office_control` 62, CORS, office3d testleri). İlk koşuda `test_office_pilot` R6 düştü: D-205 yanıtına metin eklenmişti. Test değiştirilmedi, kod düzeltildi.
Karar kapısında yalnız iki eksik var: DECISION_LOG satırı ve bağımsız inceleme kaydı. Chrome ölçümleri bu D-205 düzeltmesinden önce alındı; genel (GEN) yol o düzeltmeyle değişmedi.

**Değişen mevcut test:** `test_pilot_durdur.py` R15 ve R21'de `unut` yerine `izsiz` çağrılır. Beklenen değerler aynıdır; bu testler artık izi olmayan durdurmayı ölçer, izli durum `test_pilot_iz.py`'dedir.

**Verifier `tests`:** kapı en az bir regresyon modülü ister; en kısası `office_stream` yazıldı. 2026-12-26: `test_pilot_iz` de eklendi (P6-1).

## İnceleyicinin bakması gereken yer
- `office_pilot_durdur.py` `kayit`: okunamayan iz "var" sayılır. Sonuç fazladan uyarıdır, eksik uyarı değil.
- `iz_birak` başarısızsa durdurma yine gider. O durumda yeniden açılıştan sonra P-3 geri döner; tek belirti servis günlüğündeki `iz_yazilamadi` satırıdır.
- Bitişi görülmüş durdurma da yeniden açılışta "belirsiz" görünür. Durdur'a basmak bitişi okur, ikinci `DELETE` gitmez.

## Ölçülmeyenler (UNVERIFIED)
Windows (iz klasörünün izin ayarı süresi, yazı tipiyle düğme genişlikleri), gerçek sağlayıcı, elektrik kesintisinde izin diske inmesi, eşitleme açıkken davranış.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/office_pilot_durdur.py` | 416/440 | `64305485b0a0b3a44199d6cf67f4050ba8fda50809ee7b8ef2c52f777322f1b0` |
| `tools/office_pilot.py` | 848/855 | `0813c399e9065407dff6f01c3f0bb32a28195d259ab1e1bf8c929ddd6fcd1a15` |
| `tools/office_control.py` | 775/785 | `ed9d6f6bfaa01e43a58f595c513626f1923772fb89852555cfe2ea5c544e40d5` |
| `office3d/office3d_console.js` | 764/770 | `048d4df8a2c8f2e3917a30bffe705ef641036ce8d1987a57c2c83adac223cb35` |
| `tools/test_pilot_iz.py` | 455/455 | `0b252f8b428743587cd9c831370205ffe1d7b42395834cb0f3f989959012b153` |
| `tools/test_pilot_durdur.py` | 612/630 | `aa13c58999dcc87b548b4aec6eb76e2528295629193da850b36772443031c708` |
| `scripts/office3d_d264_test.mjs` | 98/120 | `49cea0b169a67909b27de4c92ff44327d473672e6f7b5a12675e3730312647c3` |
| `scripts/ci_verify.sh` | 87/95 | `46a5c8e1ab9986bb9d1a87def248d58c6391e981237fccabe03e35dbe1bf322e` |
| `scripts/ci_regression.txt` | 35/45 | `ff51ef8a172a01200275233540e6e67a3f4816893d0f916c16cd90955c548be6` |
| `scripts/ci_protected_paths.txt` | 50/60 | `228f09611f384e183556d0e62572db34f91a30fd139b1d2b9bb5cfd3b45f1e60` |
| `scripts/office_verifier_d264.ps1` | 121/135 | `78b97d063a0d6eb7b88132a2432bea47e4c5cdff503599aeec37c130f2d78077` |
| `superagent/10_operations_runbooks/D-210_PILOT.md` | 150/165 | `cdea07cee16b14d2db71b239053cf50aca73db5393540111cbfcfaf2b1f96e62` |
| `superagent/03_briefs/D-264_BRIEF.md` | 83/130 | `2e1b3788261e067e5d856ddb00956286151d8620be7148b36731ca8f57e34e2e` |
| `superagent/03_briefs/D-264_allowlist.json` | 74/80 | `c1a33c5be7e157d8a8bc5bb913053d2ab7f77776f6b18ae005b0c8d0fbc8e33e` |
| `superagent/04_docs_memory_context/qa_reports/D-264.json` | 16/32 | `e4fe3945687b471c8811a9efa6d005f168ea24c59fc8d62c20cea7901a04a92e` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-264** | 2026-12-24 · prova bulgulari P-1, P-3, P-5: gec gelen dugme sona eklenir, Kabul ve Ret'in yerine dugme gelmez; durdurma denemesi DELETE'ten once gunluk disinda iz dosyasina yazilir ve yeniden acilista kartta gorunur; ekran "gonderilmedi" sozunu yalniz rezervasyondan onceki hatada soyler, digerinde "gonderildi mi bilinmiyor" · gunluk semasi degismedi · LIMIT SUPERSESSION: office_pilot_durdur 300->355, office_control 775->785, office3d_console 760->770 · gercek Chrome + gercek Control + sahte saglayici (Linux); Windows ve gercek saglayici olculmedi · bagimsiz inceleme: <SONUC> |
```
Satır eklenince `DECISION_LOG.md` 365/375 olur (mevcut 364/375).

## TRAP raporu
T1: allowlist dışı dosya değişmedi. T4: ölçülmeyen sayı yok. T5: en dar paylar `test_pilot_iz.py` 0, `office3d_console.js` 6 satır. T6: Linux sonucu PASS sayılmadı, commit ve verify kaydı yok. T9: test gevşetilmedi. Açık gap'ler brief'teki dokuz maddedir.

## Kapanış: bağımsız inceleme (deepseek, `2f49149`: yüksek 0, orta 2, düşük 5)
- O-1 kabul: durdurma kilidi altındaki iz okuması kart başına 0,18 ms sürdü (Linux, 500 okuma); Windows süresi UNVERIFIED. Geçersiz günlük yolu bu okumadan önce de hata verir.
- O-2 kabul: yeni testler `ci_regression.txt` ve `ci_verify.sh` ile koşar; verifier'a eklemek aynı testi iki kez koşturur (D-262).
- D-1 açık: iz dosyaları temizlenmez; durdurulan görev başına bir küçük dosya kalır.
- D-2, D-4 kabul: fazla uyarı yönündedir, durdurmayı ya da kapanışı atlatmaz.
- D-3 beyanlı; D-5 Windows'ta canlı ölçülecek.

## İnceleme sonrası düzeltme (2026-12-25, Devin Review)
- Onaylanan gönderimin HTTP 200 gövdesi okunamazsa ekran uyarı vermiyordu. Artık "Gönderildi mi bilinmiyor" yazar. B8 düzeltmesiz kodda düşer; `office3d_d264_test` 13/13.

## Yeniden kurulum ve ikinci inceleme doğrulaması (2026-12-25, d-264-bagimsiz)
Dal `de162030` (yeni D-260) üstünde yalnız D-264 değişiklikleriyle kuruldu; `git diff de162030..HEAD` 16 dosya, tamamı allowlist'te, D-259/D-278 içeriği yok. cb96534 incelemesinin (yüksek 0, orta 3, düşük 3) karar tablosu:

| bulgu | karar | kanıt |
|---|---|---|
| O-1 review sha bayat | DOĞRU, moot: eski kapanış (dae73be) yeni dala taşınmadı; taze inceleme her şeyi kapsar | dal yapısı |
| O-2 verifier testleri çağırmıyor | RED: testler ci_verify.sh/ci_regression.txt ile CI'da koşuyor (`[OK] selftest:test_pilot_iz 13/13`); verifier'a eklemek çift koşu (D-262) — kapanışta beyanlı | scripts/ci_regression.txt; ci_verify çıktısı |
| O-3 journal() ValueError → /pilot 503 | DOĞRU, DÜZELTİLDİ: kayit() artık ValueError'u iz-yok sayar; test I7; mutasyon (fixsiz kod) ERROR | office_pilot_durdur.py kayit; test_pilot_iz.py test_i7 |
| D-1 girdi reddi yanlış 503 + "bilinmiyor" | DOĞRU, DÜZELTİLDİ: bad_general_submission 400 + "Gönderilmedi" tail (yalnız `gonderilmedi` işaretliyse, P2-1), sağlayıcı çağrılmaz; test G6; mutasyon (fixsiz kod) FAIL | office_control.py:360-362; office_pilot.py bad_general_submission; test_g6 |
| D-2 BELIRSIZ kapatma/incelemede yanlış | RED: kapatma/durdurma/inceleme akışları kendi nötr metinlerini kullanır (console "Durdurma sonucu bilinmiyor"/note); BELIRSIZ yalnız GÖNDERİM yolunda, orada doğru | office3d_console.js stopPilot/kayip akışı |
| D-3 düğme yerleşimi | RED: brief'te beyanlı UX tercihi | D-264_BRIEF.md |

Mutasyon ölçümü: fixsiz ağaçta `test_pilot_iz` FAIL (g6) + ERROR (i7); fixli ağaçta 13/13 PASS. office_control C61 envanteri `bad_general_submission` ile 31'e güncellendi (kayıt mekanizması amacına uygun). LIMIT SUPERSESSION: office_pilot.py 870→876 (ölçülen 871, pay 5) — girdi-reddi gonderilmedi işareti için. Windows UNVERIFIED; node yok, .mjs testleri UNVERIFIED.

## DUSUK duzeltmeleri (2026-12-25, curutme dusuk 1-4)
- DUSUK-1 DOGRU, duzeltildi: kayit() gecici OSError'da artik fail-closed "belirsiz" donuyor ama SONUC'a yazmiyor; uygula() yeni denemenin olculen sonucunu yine kalici yazar. Test I8; mutasyon (fixsiz kod) FAIL. i3 (yazilamayan iz yolu) regression'i PASS.
- DUSUK-2 RED: journal surec icinde degismez — stream_path() env'i her cagrida okur ama uretim kodu env'i hic yazmaz; yazan tek yerler self-test fiksturleri (office_control.py:536/550, office_stream.py:215/229). Kanit: grep os.environ yazimlari.
- DUSUK-3 DOGRU, duzeltildi: inspectPilot'ta confirmed() kopmasi/bos yanit artik BELIRSIZ uyarisi yazar (post() deseni). mjs C1/C2 testleri yazildi; node bu ortamda yok, UNVERIFIED.
- DUSUK-4 DOGRU, duzeltildi: allowlist control kapsami gercek kapsamla yazildi (400 + kesin tail + envanter kaydi).

## Durustluk notu ve ikinci tur duzeltmeleri (2026-12-25, ikinci curutme)
- DUZELTME: ilk RED gerekcesi ("uretim kodu env yazmaz") YANLISTI — office_pilot_cloud.py:47-49 AGENT_OS_OFFICE_STREAM'i yazar. Yeniden olcum: yazim pilot_cloud'un KENDI main() surecinde ve yalniz env henuz yokken; office_pilot_cloud'u uretimde yalniz .github/workflows/pilot_collect.yml:39 ayri surec olarak kosar; office_control hizmeti (SONUC'un yasadigi surec) pilot_cloud'u hic import/in-process cagirmiyor (grep: yalniz test_office_pilot/test_pilot_kurtarma import eder). Sonuc: ayni surecte SONUC dolduktan sonra journal degisemez — RED KORUNDU, gerekce bu satirlarla duzeltildi.
- uygula() ikinci bosluk KAPANDI: gecici lstat hatasindan miras gonderildi=True artik yeni denemeye tasimiyor; yalniz gercekten gonderilen DELETE ya da var olan iz kalici. Test I9: gecici hata + GET hic donmezse (DELETE hic gitmedi) SONUC'ta gonderildi yazmiyor. Once-FAIL: fixsiz kodda i9 FAIL; sonra-PASS; mutasyon = fixsiz kalip (olculu).
## Ucuncu tur: ters-yon boslugu (gecici-kokenli erken deneme)
- OLCUM ONAYLANDI: iz VAR + gecici lstat hatasi + DELETE'ten once biten deneme, girdiyi gonderildi=False ile kalici birakiyordu; hata gecse bile kayit() diski bir daha okumadigindan gonderilmis DELETE unutulup kart "ulasilamadi" (fail-open) gorunuyordu.
- Kapatildi: gecici-kokenli deneme DELETE gondermeden biterse SONUC girdisi finally'de dusurulur; sonraki kayit() diski yeniden okur. DELETE gittiyse ya da deneme gecici degilse girdi korunur; deneme sirasindaki gorunum ve es zamanli okuma degismedi.
- Testler: i10 (iz VAR + erken bitis -> hata gecince belirsiz/gonderildi=True), i11 (iz YOK -> temiz, kilit yok), i12 (DELETE gercekten gitti -> kalici; iz VAR/YOK). Once-FAIL: fixsiz kodda i10+i11 FAIL (mutasyon ile ayni olcum); sonra-PASS; i7/i8/i9 aynen gecer.

Limit beyani (supersession): durdur.py 335->345 (gecici-dusurme blogu), test_pilot_iz.py 240->290 (i9-i12 girdi); paylar 6/12. Digerleri tablodaki gibi.
## Dördüncü tur (ORTA-1 + DÜŞÜK-1)
- ORTA-1 (`office_pilot_durdur.py`): `uygula()` deneme sözlüğünü döner; `niyet()` `gorunum(card)` `None` olduğunda gerçek `durum` ile 200 döner (`SONUC` kalıcı bırakılmaz; diskte iz varsa `gonderildi=True`/`belirsiz` korunur). DÜŞÜK-1: `alanlar()` inceleme oturum kimliğini `SURUYOR` içinde de denetler (`stop_review` düşmez). `I13`/`I14` önce-FAIL/sonra-PASS (`test_pilot_iz` 20/20), 3/3 mutasyon KILLED.
## Dorduncu tur: son DeepSeek bulgulari (380627d incelemesi)
- O-1 KANITLA ERISILEMEZ: sahipsiz claim scan'de journal'i okunamaz yapar, istek sha_al'a ulasmaz (G7: 503 "bilinmiyor", sha_al call_count=0); kartli claim'de erken donus sha_al'dan once. Her erisilebilir yolda gonderilmedi=True dogru; savunma kodu olu kod oldugundan ve dosya tam limitte (880/880) oldugundan geri alindi, scan davranisi G7 ile sabitlendi.
- D-1 KAPANDI: allowlist scope + brief test listesi guncel envanterle esitlendi (I1-I14, G1-G7, Q1-Q5, B1-B8, C1-C2).
- D-2 KAPANDI: DECISION_LOG satir sayisi duzeltildi (o dalda 367/375; güncel `master` tabanında 364/375, eklenince 365/375).
- D-3 KAPANDI: izsiz() yalniz ilgili gorevin izini siler; gercek token_dir yolu kalmadi, cagrilar PASS. D-4 beklenen; dokunulmadi.

## Güncel `master` üzerinde bağımsız aday (2026-12-26)
- D-264 farkı `master` `56b7d3e` üstüne taşındı; D-259 ve D-260 kodu yok. Tek kod bağı `pilot.metin_dizini` idi (D-260); yerine `office_pilot_durdur.py` içinde `iz_dizini` yazıldı. `task_text_conflict` yanıtı D-260'a aittir, burada yoktur.
- `office_pilot.py` 848 satır: D-260 olmadan eski 880 limiti gerekmez, 855'e indirildi. FULL_SECURE ön incelemesi YAPILMADI; bu eksik kapanmış sayılmaz.
- Devin Review (PR #124): geçersiz görev metni 400 alırken ekran "aynı numarayla yeniden gönderebilirsiniz" diyordu; metin değişmeden her deneme yine 400 olur. Artık metni değiştirmeyi söyler (G6; eski kodda düşer).
- Parçalı inceleme (`9119aca`, 16/16 dosya) sonrası: P2-1 `bad_general_submission` yalnız işaretli hatada 400 olur (G6). P1-6 anlatıldığı gibi erişilemez, ama aynı satırda oturum zaten bitmişken geçici iz okuma hatası `bitti=False` döndürüyordu; düzeltildi (I13). İkisi de eski kodda düşer. P1-1: iz yazılamasa da DELETE gider (brief kararı); izsiz yeniden açılışta `suspended`, `exit`, `error` için kapanış 409 kalır (I3, `onceki_surec`; bu denetim kaldırılınca I3 düşer). P4-2/P4-3: `except: pass` kaldırıldı, G6 metni birebir ölçülür. P6-1..P6-4, P6-6, P6-7: belge ve kapsam metni düzeltildi.

## Telafi incelemesinin üç riski (operatör kararı B, 2026-12-27)
| Risk | Düzeltme | Test |
|---|---|---|
| İz yazılamadı, ekran susuyordu | `iz_yok` uyarısı; kart her okunduğunda iz yeniden yazılır | I17, S1-S3 |
| Dizin izni bir kez deneniyordu | `iz_izni`: süreç başına denetim, başarısızsa sonraki durdurmada yeniden; `DELETE`'ten sonra | I18, I19 |
| 401/403/429 yeniden açılışta "belirsiz" oluyordu | Kesin red izde saklanır; belirsiz bir deneme varsa yine "belirsiz" | I15, I16, I20 |

- Mutasyon: 9 bozuk sürümün 9'u `test_pilot_iz` ile yakalandı. `test_pilot_iz` 28/28, `test_pilot_durdur` 23/23, `office3d_d264_test` 18/18 (Linux). I19 gerçek Windows iznini yalnız Windows'ta ölçer.
- Devin Review (deneme PR #8) iki hata buldu, düzeltildi: izsiz ya da okunamayan önceki denemeden sonra gelen red "kesin" görünebiliyordu (I20); tanınmayan red kodu kabul ediliyordu (I16).
- Bağımsız inceleme (`262a067`, P1.b-1): ilk durdurmada klasör izni `DELETE`'ten önce kuruluyor, isteği Windows'ta geciktirebiliyordu. Artık her durumda sonra kurulur (I18).
- Bağımsız inceleme (`6bc54e2`, yüksek 1): "iz yazılamaz ve ofis yeniden açılırsa beyansız kapanış açılır" iddiası kodda doğrulanmadı. `engel()` `onceki_surec()` ile 409 verir. I21, `DELETE` sırasında iz gerçekten yazılamazken beş son durumu, arıza sürerken ve geçtikten sonra ölçer; `onceki_surec` kaldırılınca I3 ve I21 düşer. Bu, BUILDER kontrolüdür. Sınır: karar görevin başlangıç saatini ofisin açılış saatiyle karşılaştırır; sistem saatinin geri alınması ölçülmedi.
- Aynı inceleme (O-5): kaydedilemeyen durdurma uyarısı durdurma sürerken görünmüyordu; düzeltildi (S3).
- Kalan: disk hiç yazılamazken ofis de kapanırsa durdurmanın denendiği görünmez (`iz_ve_surec_birlikte_kaybi`). FULL_SECURE ön incelemesi YAPILMADI.
- Son inceleme (`0802160`: yüksek 0, orta 7, düşük 8). BUILDER kontrolü: O-1 `is_closing` yalnız kapanış yollarını ve günlük dosyasını kapsar; O-3 görev kimliği `TASK`/`TASK_GEN` tam eşleşmesinden geçer; O-5 `RED` deseni art arda redleri kabul eder, belirsizlikte "belirsiz" gösterir; O-6 yarış "belirsiz" yönüne düşer, ölçülmedi. O-2 bu kayıtla kapandı. O-4, O-7 ve düşükler açık takip.
