# D-249 BRIEF — normal ofisten gorev, sonuc kartta, operator kapanisi

## KARAR ID
D-249 · Tek tikla acilan ofisten genel gorev verilir, sonucu ve CI durumu kartta okunur, operator kabul/ret ile kapatir.

## ROL
ARCHITECT (Faz A). Kontrol duzlemi: FULL_SECURE — uygulama on-incelemeden (yuksek=0) SONRA yazilir.

## HEDEF
Gunluk Ofis MVP'sinin kismi uc kalemini (M2 gorev verme, M4 cikti/kanit, M5 kapanis) kod tarafinda tamamla.
Kabul bu PR ile ILAN EDILMEZ: Windows'ta operatorun yaptigi canli gorevle olculur.

## KANIT
- M2: `office_pilot.available()` yalniz `.d209-*/pilot.jsonl` ile dogru; `ofis_ac.ps1` bu ortami kurmuyor (`PILOT_D209_KABUL.md` acik gap).
- M4: `office3d_console.js` `showPilot` genel seritte ozet yerine sha256 on eki yazar, CI satiri yok.
- M5: `office_pilot.close_task` GEN icin `False` doner; `scan` GEN'de COMMITTER olayini reddeder.
- M5 yan etki: belirsiz GEN karti (`UNCERTAIN`) hic kapatilamaz, `busy` kalici olur ve yeni gorevi engeller.
- `.gitignore` D205 claim dosyalarini kapsar, `GEN-*.claim` dosyasini kapsamaz; agac kirli gorunur, `ofis_guncelle.py` guncellemez.

## DONDURULMUS
tools/office_stream.py, tools/office_bridge.py, tools/office_pairing.py, tools/office_pilot_sync.py, tools/office_pilot_cloud.py,
.github/workflows/**, office3d/office3d.js, office3d/office3d_layout.js, scripts/ofis_ac.ps1

## TRAP LISTESI
T1..T16 (`TRAP_LIST.md`) okundu. T5: pay birak. T6: PASS yalniz CI ile.

## TASARIM
1. **M2, acik secim:** `git config --local agentos.pilot <dizin>` ayarliysa `ofis_servis.py --baslat` her uc servise
   `AGENT_OS_OFFICE_STREAM=<ROOT>/<dizin>/pilot.jsonl` verir; pano ve konsol ayni journal'i okur.
   - Deger yalniz `\.d209-[a-z0-9_-]+`; gecersiz deger, sembolik bag ya da dizin yerine dosya -> hicbir servis baslamaz, kod 1.
   - Dizin ve bos `pilot.jsonl` yoksa olusturulur; var olan dosyaya dokunulmaz.
   - Ortamda `AGENT_OS_OFFICE_STREAM` zaten varsa ayar okunmaz (bugunku davranis). Ayar yoksa davranis bugunku gibidir.
   - API anahtari, org ve kota onayi buraya YAZILMAZ; mevcut ortam degiskeni sarti aynen kalir (yoksa `api_unavailable`).
2. **M4, sonuc:** yeni salt-okunur uc `POST /pilot` govdesinde `"detail": true`. Yalniz GEN karti ve
   (`operator_review` ya da GEN kapanisi) icin:
   - Ozet: `api(session=sid)` ile okunur; `sha256(summary)` karttaki `summary_sha256` ile esitse doner, degilse `summary_mismatch`.
     Metin journal'a, log'a ve diske yazilmaz; konsol `textContent` ile basar.
   - CI: `api.github.com` `/repos/rubicanjr/AGENT-OS/commits/<source_sha>/check-runs`, anonim GET, sabit host ve yol, yonlendirme yok,
     15 sn, en cok 512 KB. Sonuc `ubuntu`/`windows` icin `success|failure|pending|missing`; hata -> `unavailable`.
     Etiket: "Kaynak commit CI" (gorev kod uretmez, bu CI gorevin ciktisinin degil dayandigi surumun CI'idir).
   - Kilit ag cagrisi sirasinda TUTULMAZ: kart `lookup` ile okunur, kilit birakilir, sonra ag cagrisi yapilir.
   - Konsol bunu 5 sn'lik yoklamada DEGIL, kart basina bir kez ve "Sonucu getir" dugmesinde ister.
3. **M5, kapanis:** `mode: "review"`, yalniz GEN + `WAITING_DECISION/operator_review`.
   - Alanlar: `journal_id, event_seq, event_sha256, source_sha, summary_sha256, outcome(accepted|rejected)`; hepsi guncel olayla esit
     olmali, aksi 409. Mevcut iki adimli onay (`pairing.authorize`, tek kullanimlik) aynen kullanilir.
   - `accepted` -> `DONE/closed_accepted`, `rejected` -> `ON_HOLD/closed_rejected`; rol `COMMITTER`, kart `closure` alani tasir.
   - Makbuz: mevcut `receipts` mekanizmasi (repo disi, ozel izin). `scan` her kapanista tam bir makbuz tuketir; bulut toplayici
     mevcut `_LENIENT_CLOSE` kuralini kullanir. Kapanmis kart terminaldir, ikinci kapanis 409.
   - Hicbir kod yolu kabulu otomatik uretmez; konsol, sonuc ekranda dogrulanmis okunmadan `Kabul` dugmesini acmaz. Sunucu bunu
     zorlayamaz (istemci kurali, beyanli).
4. **Belirsiz GEN:** `UNCERTAIN` GEN karti mevcut D-209 `mode: "close"` toreniyle (saglayici kaniti, `terminated|not_created`) kapanabilir.
5. `.gitignore`: `GEN-*.claim` icin D205 kurallariyla ayni kapsam.

## TEHDIT ANALIZI
- T-1 sahte ozet: yalniz journal'daki sha256 ile eslesen metin gosterilir; metin HTML olarak islenmez.
- T-2 yaris: olay degisirse `event_seq`/`event_sha256` eslesmez, 409; onay baska govdeye tasinamaz.
- T-3 GEN yetki genislemesi: gorev hala repossuz ve salt-okunur; `verified` GEN'de hala yasak. Kapanis merge, commit, push tetiklemez.
- T-4 egress: tek yeni hedef `api.github.com`, sabit yol; `source_sha` `[0-9a-f]{40}` ile dogrulanmistir, token gonderilmez.
- T-5 yol kacisi: dizin adi regex + `journal()` icindeki mevcut kok/symlink/hardlink denetimi.
- T-6 makbuz yazilip journal eklenemezse: mevcut D-209 davranisi (yetim makbuz -> fail-closed `pilot_unavailable`), degismez.
- T-7 eski surum yeni journal'i okur: eski kod GEN kapanisini reddeder ve fail-closed olur; geri donuste ayar kapatilir.

## LIMIT + HEDEF
- tools/office_pilot.py: limit <=690, hedef <=680
- tools/office_control.py: limit <=725 (D-245'teki 700'un supersession'i), hedef <=720
- office3d/office3d_console.js: limit <=590, hedef <=580
- scripts/ofis_servis.py: limit <=800, hedef <=790
- tools/test_pilot_genel.py: limit <=470 (D-235'teki 330'un supersession'i), hedef <=450
- .gitignore: limit <=60; scripts/ci_regression.txt: limit <=35; brief <=125; rapor <=90

## ARTEFAKT LISTESI
1. `tools/office_pilot.py`
2. `tools/office_control.py`
3. `office3d/office3d_console.js`
4. `scripts/ofis_servis.py`
5. `tools/test_pilot_genel.py`
6. `.gitignore`
7. `scripts/ci_regression.txt`
8. `scripts/office_verifier_d249.ps1` — d139 kopyasi
9. `superagent/03_briefs/D-249_BRIEF.md`, `D-249_allowlist.json`, `D-249_PRE_REVIEW.md`, `D-249_REPORT.md`, `D-249_INDEPENDENT_REVIEW.md`
10. `superagent/04_docs_memory_context/qa_reports/D-249.json`, `D-249-review.json`
11. `superagent/00_charter/DECISION_LOG.md` — karar satiri (ekleme)

## SELF-TEST LISTESI
- R1: kabul ve ret; iki adimli onay, dogru durum, tek makbuz, ikinci kapanis 409.
- R2: yanlis `event_sha256`, `summary_sha256`, `source_sha`, `journal_id`, `outcome` ya da fazla alan -> yazma yok, journal bayt bayt ayni.
- R3: D205 kartina `review`, `IN_PROGRESS` GEN'e `review`, oturumsuz istek -> ret.
- R4: elle uydurulmus kapanis satiri (makbuzsuz) -> `scan` fail-closed; lenient kipte yapisal dogrulama surer.
- R5: belirsiz GEN D-209 toreniyle kapanir, sonra yeni gorev verilebilir.
- R6: ozet sha eslesmezse metin donmez; ozet journal'da ve yanit disinda hicbir dosyada yok; ag cagrisi sirasinda kilit bos.
- R7: CI yaniti basarili, basarisiz, eksik, bozuk JSON, asiri buyuk, HTTP hatasi -> dogru etiket, istisna yok.
- R8: `agentos.pilot` yok/gecerli/gecersiz/symlink; ortam degiskeni onceligi; var olan journal'a dokunulmaz.
- R9: `git check-ignore` GEN claim dosyasini kapsar, yabanci adi kapsamaz.
- R10: mevcut testler gevsetilmeden gecer; `test_gen_kapanis_reddedilir` yalniz yeni sozlesmenin izin verdigi kisimda degisir, beyan edilir.

## CAPABILITY GAPS
- [CAPABILITY_GAP: genel_kod_uretimi] — GEN salt-okunurdur; kod ureten gorev, PR'i ve o PR'in CI'i bu kararin disindadir.
- [CAPABILITY_GAP: cloud_branch_drift_olculmez] — D-234'ten devam.
- Windows'ta gercek acilis bu PR'da olculmez; CI windows job'u + operator denemesi.

## REDDEDILENLER
- Ozeti journal'a yazmak: journal acik ve append-only, metin gorev icerigini yankilayabilir (D-231 O-1).
- Otomatik kabul ve pilot kipini varsayilan acmak: operator secimi ve ucretli saglayici siniri korunur.

## CIKTI
Yollar + satir + SHA256 + self-test + QA + TRAP raporu; commit yalniz karar dalinda, merge operatorde.
