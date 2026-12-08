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
