# D-201 BRIEF — REVIEW_PREP: insan reviewer icin review hazirlama/dogrulama araci

## Hedef
Korunan-yol PR'larinda insan review kaydinin hazirlanmasi bugun elle: sha kopyalama, hash hesaplama,
kanit listesi, LF/CRLF, sema alanlari. Her adim hata uretiyor (D-199'da yanlis dal + yanlis hash +
eksik sema alanlari + eksik sha metni — hepsi yasandi). Bu karar, hazirlik mekanigini tek araca
indirger: `tools/review_prep.py`.

## Sinir (ne DEGIL)
- Arac hukum YAZMAZ: scaffold'da INSAN_HUKUM_TODO birakir; isaret dururken finalize FAIL.
- Arac commit/push YAPMAZ; reviewer kaydini insan commitler (kural aynen).
- ci_gate, registry, korunan-yol listesi DEGISMEZ; gate gevsetilmez. Arac kapinin istemci aynasi.
- Reviewer kimligine burunmez: reviewer her zaman `human`; arac kimlik secmez/degistirmez.

## Kapsam [TARIHSEL — baslangic tasarimi, delta-0; guncel olcum icin en sondaki bolume bak]
- `tools/review_prep.py` (yeni, 254 satir): --prepare / --finalize / --self-test.
- Dogrulama cekirdegi ci_gate.py D-175 kurallarinin istemci aynasi: decision_id, yuksek int-0,
  reviewer defteri + kritik, builder formati + alt-kimlik yasagi, session_url url_tipi,
  reviewed_sha md'de metin, modeller md'de metin, kanit >=3 + komutlar md'de + exit'ler 0.
- Git dogrulamalari: yanlis dal tespiti, reviewed_sha bayatlik/degisim tespiti.
- Hash git blob semantigiyle (LF) — CRLF tuzaGi kapali.
- Kanit komutlari GERCEKTEN kosulur, exit kodlari oldugu gibi yazilir; exit!=0 -> finalize FAIL.
- Idempotent: prepare var olan dosyanin uzerine yazmaz (--force haric).

## Test [TARIHSEL — baslangic tasarimi; guncel test sayisi 66, en sondaki bolume bak]
16 self-test: 1 pozitif + 15 negatif (TODO, yanlis id, float yuksek, sahte reviewer, alt-kimlik,
eksik alan, sha metni yok, kanit<3, exit!=0, komut md'de yok, CRLF/LF hash, yanlis dal, url ihlali).

## Risk
- Arac insanin yerine dusunmez; yanlis kullanim riski scaffold'un acik uyarisina ve TODO fail-closed'a bagli.
- Kalan risk: insan TODO'yu silip gercek inceleme yapmadan hukum yazabilir — bu aracla engellenemez,
  yalnizca mekanik hatalar kapanir; durustluk yukumlulugu insanda kalir (beyan).

## TRAP
T2 (olcumden once hukum yok), T6 (builder kendi olcumunu PASS sayamaz — PASS yalniz CI), T8 (fail-closed).

## Guncel Kapsam (Delta-9 — olculen gercek durum; onceki delta kapsamlari TARIHSELdir)
- `tools/review_prep.py`: **480/480 satir** (limit degismedi; delta-9'da yalniz bicim-only sikistirma), **66/66 self-test** (`ci_regression.txt`: `review_prep 66`).
- CLI: `--prepare|--finalize D-NNN [--force] [--reviewer=human] [--builder=...] [--builder-model=...] [--kanit='...'] [--kanit-file=external-evidence.json]`.
- Execution kalici kapali: kanit komutlari kosulmaz, `NOT_RUN`; dis kanit `--kanit-file` ile strict-schema + commit/hash bagli + run-binding zorunlu (numerik id tek basina ret).
- Kritik-yol tespiti: korunan yol + kok-dizin non-md parity (ci_gate root-rule aynasi); kanit kapsami transitif + coklu-import bagimlilik kapamli; unicode yol sessiz atlanmaz (fail-closed).
- Lock: O_EXCL + token sahipligi + `O_NOFOLLOW`/`O_NONBLOCK`; stale/foreign otomatik SILINMEZ (manuel kurtarma); **delta-9 (B-4): lock_dir olusturma hatasi kontrollu durma** (traceback yok, `lock_dir_unavailable` + False — T69).
- Ozel dosya yollari fail-closed: aygit (NUL/devnull) olculur; symlink/fifo yoksa `NOT_RUN` test adinda basilir (uydurma PASS yok — delta-8 B-1).
- Delta-8 kayit duzeltmeleri: DECISION_LOG delta-6/7 + regression erratum (63->65 gercek), master adayin tam bayt-prefix'i (append-only).
- [TARIHSEL Delta-3 — F01..F07]: sys.executable+argv, whitelist --kanit, scaffold/parser ayri, kritik=True+--builder, fd-safe Lock, blob-only export. Detay: DECISION_LOG delta satirlari.
