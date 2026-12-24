# D-249 BRIEF — normal ofisten gorev, sonuc kartta, operator kapanisi (r2)

## KARAR ID
D-249 · Tek tikla acilan ofisten genel gorev verilir, sonucu ve CI durumu kartta okunur, operator kabul/ret ile kapatir.

## ROL
ARCHITECT (Faz A). Kontrol duzlemi: FULL_SECURE — uygulama on-incelemeden (yuksek=0) SONRA yazilir.
r1 on-incelemesi (D-249_PRE_REVIEW.md): 2 yuksek + 7 orta; bu revizyon her bulguyu asagida kapatir.

## HEDEF
Gunluk Ofis MVP'sinin kismi uc kalemini (M2 gorev verme, M4 cikti/kanit, M5 kapanis) kod tarafinda tamamla.
Kabul bu PR ile ILAN EDILMEZ: Windows'ta operatorun yaptigi canli gorevle olculur.

## KANIT
- M2: `office_pilot.available()` yalniz `.d209-*/pilot.jsonl` ile dogru; `ofis_ac.ps1` bu ortami kurmuyor.
- M4: `office3d_console.js` genel seritte ozet yerine sha256 on eki yazar, CI satiri yok.
- M5: `office_pilot.close_task` GEN icin `False` doner; `scan` GEN'de COMMITTER olayini reddeder.
- M5 yan etki: belirsiz GEN karti (`UNCERTAIN`) hic kapatilamaz, `busy` kalici olur.
- `.gitignore` D205 claim dosyalarini kapsar, `GEN-*.claim` dosyasini kapsamaz.

## DONDURULMUS
tools/office_stream.py, tools/office_bridge.py, tools/office_pairing.py, tools/office_pilot_sync.py, tools/office_pilot_cloud.py,
.github/workflows/**, office3d/office3d.js, office3d/office3d_layout.js, scripts/ofis_ac.ps1.
Ayrica office_pilot icinde `valid_proof`, `CLOSE_FIELDS`, `matches`, `UNCERTAIN` ve D205 kapanis yolu DEGISMEZ (Y-1).

## TRAP LISTESI
T1..T16 okundu. T5: pay birak. T6: PASS yalniz CI ile.

## TASARIM (r2)
1. **M2:** `git config --local agentos.pilot <dizin>` ayarliysa `ofis_servis.py --baslat` uc servise
   `AGENT_OS_OFFICE_STREAM=<ROOT>/<dizin>/pilot.jsonl` verir.
   - Deger yalniz `\.d209-[a-z0-9_-]+`; gecersiz deger, sembolik bag, dosya -> hicbir servis baslamaz, kod 1.
   - git yoksa ya da config okunamazsa pilot kapali sayilir, servisler normal baslar, kod 0 (r1 D-2).
   - Dizin ve bos `pilot.jsonl` yoksa olusturulur; var olana dokunulmaz. `AGENT_OS_OFFICE_STREAM` ortamda varsa ayar okunmaz.
2. **M4, /pilot detail:** `POST /pilot` govdesinde `"detail": true` (oturum + pilot.available sarti ayni).
   - Yanit anahtar kumesi TAM olarak `{summary, summary_sha256, ci, detail_nonce}` ya da `{error}`; saglayici cevabinin
     ham dict'i asla dondurulmez (r1 O-3). Test: yanit anahtar kumesi esitligi.
   - Ozet: `api(session=sid)` ile okunur; sha256'i karttaki `summary_sha256` ile esitse doner, degilse `summary_mismatch`.
     Metin journal'a, log'a, diske yazilmaz; konsol `textContent` ile basar.
   - `detail_nonce`: ozet hash'i dogrulandiginda uretilen tek kullanimlik rastgele deger; bellekte (gorev, olay) basina tutulur.
     Kapanis bu degeri tasimak zorundadir (r1 O-6: "sonuc okunmadan kapanis" sunucuda da engellenir).
   - CI: `api.github.com` `/repos/rubicanjr/AGENT-OS/commits/<source_sha>/check-runs`, anonim GET, sabit host/yol,
     yonlendirme yok, 15 sn, en cok 512 KB. Repo public OLCULDU (api.github.com/repos/... `"private": false`, r1 O-2 curutuldu).
     Anonim sinir IP basina saatte 60 istek; bu yuzden sunucu bellek icinde source_sha basina tek sorgu + 60 sn cache
     uygular, kart basina tekrarli istekte yeni ag cagrisi yapilmaz (r1 O-7). Hata/limit -> `unavailable`.
   - Kilit ag cagrisi sirasinda TUTULMAZ.
3. **M5, operator kapanisi (Y-1: AYRI KAPALI SEMA):** `mode: "review"`, yalniz GEN + `WAITING_DECISION/operator_review`.
   - `REVIEW_CLOSE_FIELDS = {journal_id, event_seq, event_sha256, source_sha, summary_sha256, outcome, detail_nonce, approval}`;
     closure metadata alanlari `{v, operator, confirmed_at, decision_id, task_id}` D205 ile ayni bicimde.
   - `outcome` yalniz `accepted|rejected`; alanlar guncel olayla ve karttaki `summary_sha256` ile esit olmali, aksi 409.
   - `approval`: pairing'in bu govdeye verdigi tek kullanimlik challenge; journal'da TUM review kapanislari arasinda TEK olmali
     (scan olcer). Uzaktan journal'a yazma erisimi olan ama pairing duzlemine erisemeyen bir sahte-kayit uretemez.
   - `detail_nonce` bicimi scan'de yapisal dogrulanir; guncellik denetimi yalniz kapanis aninda (bellek) yapilir.
   - `scan` COMMITTER dalinda serit+outcome'a gore ayrim: GEN + accepted/rejected -> `validate_review_close`;
     GEN + terminated/not_created -> mevcut `validate_close` (belirsiz GEN'in D-209 toreni); D205 -> degismez.
     `valid_proof`, `CLOSE_FIELDS`, `matches`, `UNCERTAIN` bayt degismeden kalir; D205 testleri aynen gecer.
   - `accepted` -> `DONE/closed_accepted`, `rejected` -> `ON_HOLD/closed_rejected`; rol COMMITTER; ikinci kapanis 409.
   - Fonksiyonlar ayrik: `close_task_review` (operator) / `close_task` (saglayici toreni) (r1 O-5).
   - Makbuz: mevcut `receipts` mekanizmasi; yerel makinede makbuzsuz review kapanisi fail-closed.
   - approval tekilligi ve detail_nonce yapisal denetimi `_LENIENT_CLOSE` guard'inin DISINDA, her iki kipte zorunlu (r2 O-5).
   - Hicbir kod yolu kabulu otomatik uretmez.
4. **Belirsiz GEN:** `UNCERTAIN` GEN karti D-209 `mode: "close"` toreniyle kapanabilir: close_task icindeki kosulsuz GEN reddi
   kaldirilir; kapiyi `matches` zaten kuralina gore kapatir (verification UNCERTAIN degilse red). `matches` degismez.
5. **.gitignore:** D205 blokunun birebir GEN karsiligi (negasyonlar + dizin gizlememe) (r1 D-1).

## TEHDIT ANALIZI (r2)
- T-1 sahte ozet: yalniz hash eslesmesi; metin HTML islenmez.
- T-2 yaris: `event_seq`/`event_sha256`/`summary_sha256` eslesmezse 409.
- T-3 sahte kapanis kaydi: review kapanisi approval+detail_nonce ister; approval journal-capinda tek; yerelde makbuz zorunlu.
  Kalan: bulut toplayici lenient kipte makbuzu atlar (D-229'dan beri, D205 icin de boyle) -> [CAPABILITY_GAP: genel_kapanis_bulut_makbuz]
  olarak beyan edilir; yerel makine fail-closed kalir, kabul karari yalniz kapatilan makinede anlamlidir (r1 Y-2 kismi kapatma).
- T-4 egress: tek yeni hedef api.github.com, sabit yol, token yok, cache sinirli.
- T-5 yol kacisi: regex + mevcut journal() denetimi.
- T-6 GEN yetki genislemesi: gorev hala repossuz/salt-okunur; kapanis merge/commit/push tetiklemez.
- T-7 eski surum yeni journal'i okur: fail-closed; geri donuste ayar kapatilir.
- T-8 istemci kurali: kabul dugmesi ozet ekranda dogrulanmadan acilmaz; sunucu tarafinda detail_nonce mekanik kapi ->
  [CAPABILITY_GAP: kabul_istemci_kurali] kismen kapanir, kalan kisim beyanli.

## LIMIT + HEDEF
- tools/office_pilot.py: limit <=745 (r1'in 690'inin supersession'i — nonce/CI/detail ayri sema icin; DECISION_LOG'a beyan), hedef <=740
- tools/office_control.py: limit <=740 (D-245'teki 700'un ve r1'in 725'inin supersession'i; r1 D-5 gerekcesi), hedef <=735
- office3d/office3d_console.js: limit <=590, hedef <=580
- scripts/ofis_servis.py: limit <=800, hedef <=790
- tools/test_pilot_genel.py: limit <=520 (470'in supersession'i — R1-R8 + lenient + uctan-uca kontrol olcumu), hedef <=515
- .gitignore <=70; scripts/ci_regression.txt <=35; brief <=125; rapor <=90; DECISION_LOG <=349 (mevcut+2)

## ARTEFAKT LISTESI
r1 listesi aynen; ek yok.

## SELF-TEST LISTESI
- R1: kabul ve ret; iki adimli onay, dogru durum, tek makbuz, ikinci kapanis 409, approval teki journal'da tek.
- R2: yanlis event_sha256/summary_sha256/source_sha/journal_id/outcome/detail_nonce/approval/ekstra alan -> yazma yok,
  journal bayt bayt ayni (gecici journal ile olculur).
- R3: D205 kartina review, IN_PROGRESS GEN'e review, oturumsuz istek -> ret.
- R4: elle uydurulmus review kapanis satiri (makbuzsuz) yerelde -> scan fail-closed; lenient kipte yapisi bozuk satir -> red.
- R5: belirsiz GEN D-209 toreniyle kapanir, sonra yeni gorev verilebilir; operator_review GEN bu torenle KAPANAMAZ.
- R6: ozet sha eslesmezse metin donmez ve detail_nonce uretilmez; yanit anahtar kumesi tam esit; kilit ag cagrisi sirasinda bos.
- R7: CI success/failure/missing/bozuk JSON/asiri buyuk/HTTP hata -> dogru etiket; ikinci istek cache'ten (ag cagrisi sayisi 1).
- R8: agentos.pilot yok/gecerli/gecersiz/symlink; git hatasi -> pilot kapali kod 0; env onceligi; var journal'a dokunulmaz.
- R9: git check-ignore GEN claim kapsar; gecersiz ad ve dizin adi kapsamaz.
- R10: mevcut testler gevsetilmeden gecer; `test_gen_kapanis_reddedilir` yeni sozlesmeye uyarlanir, beyan edilir.
- R11: D205 kapanis testleri bayt degismeden gecer (Y-1 kabul kaniti).

## CAPABILITY GAPS
- [CAPABILITY_GAP: genel_kod_uretimi] — GEN salt-okunurdur.
- [CAPABILITY_GAP: cloud_branch_drift_olculmez] — D-234'ten devam.
- [CAPABILITY_GAP: genel_kapanis_bulut_makbuz] — bulut lenient kipte review kapanis makbuzunu yapay olcuyor (r1 Y-2);
  yerel fail-closed korunur, kalici cozum D-24x adayi.
- Verifier journal_sha olcumu kok journal'dadir; pilot journal makine-yerel oldugu icin CI'da olculemez (r1 D-4).
- Windows gercek acilis bu PR'da olculmez.

## HIPOTEZLER (varsayim yok — hepsi olculecek)
- H1: operator onayi olmadan hicbir gorev kapanamaz. Olcum: R1/R2 — onaysiz/bozuk her denemede journal bayt ayni.
- H2: agentos.pilot tek seferlik ayar yeterli, tek tik hedefini bozmaz. Olcum: Windows canli kabul (bu PR disi).
- H3: bulut makbuzsuz kabul etse bile yerel makine sahte kapanisi reddeder. Olcum: R4 — makbuzsuz satir scan'i fail-closed yapar.
- H4: ev IP'sinde anonim GitHub siniri CI okumaya yeter. Olcum: canli gorevde; kalici unavailable olursa yanlislanir.
- H5: sonuc okunmadan kapanis mekanik engellenir. Olcum: R5 — nonce'suz kapanis 409/False.
- H6: yanit anahtar kumesi tam ve kapali. Olcum: R6 — esitlik testi.

## REDDEDILENLER
- Ozeti journal'a yazmak; otomatik kabul; valid_proof/CLOSE_FIELDS gevsetmek; lenient kipi tumuyle kaldirmak (bulut
  toplayici donmus ve ilk GEN kapanisindan sonra okuma bozulurdu).

## CIKTI
Yollar + satir + SHA256 + self-test + QA + TRAP raporu; commit yalniz karar dalinda, merge operatorde.
