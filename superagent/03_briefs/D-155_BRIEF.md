# D-155 BRIEF — DECISION_LOG kapanis yolu kapsami: review sonrasi eklenen ILGISIZ satirlar delta review'a girmiyor (KAYIT; duzeltme YOK)

## KARAR ID
D-155 · Karar kapisi (`scripts/ci_gate.py`) `DECISION_LOG.md`'yi dosya butunuyle kapanis yolu sayiyor; review'dan sonra dosyanin sonuna eklenen HER satir (kararin kendi satiri olmasa da) delta review'suz geciyor. Bu brief bulguyu AYRI karar olarak KAYDA ALIR.
ID: kullanici karari 2026-11-23 09:44 TR ("ayri bir karar olarak D-155 adiyla kayda al; simdi duzeltme"). Dal `d-155-decision-log-closure-scope`, taban `master @ 29095fb`.
Durum: ACIK / UYGULANMADI. Bu PR'da kod, allowlist, verifier YOK.

## ROL
Kaydi yazan: Devin (ARCHITECT, yalniz bu brief). Bulgu kaynagi: Devin Review, PR #8 (D-149). BUILDER: ATANMADI. VERIFIER: CI. COMMITTER: kullanici.
Uygulama acildiginda: `scripts/ci_gate.py` korunan yol -> FULL_SECURE + bagimsiz review (reviewer `claude` ya da `human`).

## HEDEF
1. Riski kayitli hale getirmek ki unutulmasin (bu brief).
2. (Uygulama, AYRI onayla) Review sonrasi `DECISION_LOG.md`'ye yalniz kararin KENDI satiri delta review'suz eklenebilsin; baska her ekleme DELTA REVIEW istesin.

## KANIT
Hepsi `master @ 29095fb`, `scripts/ci_gate.py`:
- `:21` `LOG = "superagent/00_charter/DECISION_LOG.md"`.
- `:189` `is_closing(path, num)`: yol `closing(num)` icindeyse kapanis yoludur; satir ICERIGINE bakmaz.
- `:158-161` `append_only`: yalniz "yeni icerik eski icerikle BASLIYOR mu" diye bakar; eklenen satirlarin sayisini ya da hangi karara ait oldugunu OLCMEZ.
- `:245` `contributed`: `if is_closing(p, num) and (p != LOG or append_only(root, since, head, p)): continue` -> review'dan sonra `DECISION_LOG.md`'ye yapilan her EKLEME atlanir.
- `:637-638` self-test G17 bu davranisi BEKLENEN olarak olcer: review'dan sonra `| **D-200** | ...` ile birlikte ilgisiz `| **D-200b** | ek satir | ...` satiri eklenir ve sonuc PASS'tir.
- Kapsam: `DECISION_LOG.md` allowlist'te `unfrozen` olan her karar PR'i (D-139, D-149, D-150, D-151 allowlist'leri bu yolu acar).
Etki (olculmedi, kod okumasindan): bagimsiz review'dan gecmis bir PR'a, review sonrasinda baska bir kararin kapanis / supersession / limit beyani satiri eklenebilir ve `gate` yesil kalir. Satir yalniz metindir (kod calistirmaz); ama `DECISION_LOG` "kapanmis karar yeniden kullanilamaz" (`:371`) ve limit supersession beyanlarinin kaynagidir -> sahte kapanis ya da beyan incelenmeden `master`'a girebilir. `[ESTIMATED]` onem: ORTA (dogrulayiciyi kismen atlatma; politika geregi belirsizse bir ust seviye = YUKSEK sayilabilir, karar kullanicida).
Sinir: eski satirin YENIDEN YAZILMASI zaten yakalaniyor (G18, G35 -> FAIL). Acik olan yalniz EKLEME.

## DONDURULMUS
Bu PR'da her sey donmus; yalniz bu dosya eklenir. `scripts/ci_gate.py`: 0 satir.

## TRAP LISTESI
T1 donmus=0 satir · T4 olculmeyen sayi yok (etki `[ESTIMATED]` olarak isaretli) · T6 BUILDER verify/commit/denetim YAPMAZ · T9 test gevsetilmez (G17 uygulama sirasinda DEGISECEK: beyan gerekir) · T10 kanit iceriden.

## LIMIT + HEDEF
YOK (bu PR). Uygulama icin not: `scripts/ci_gate.py` 794 / 800 satir (D-139 limiti); duzeltme buyuk olasilikla limit supersession ister.

## ARTEFAKT LISTESI (tek tek sayili)
1. `superagent/03_briefs/D-155_BRIEF.md` — bu dosya.

## SELF-TEST LISTESI
YOK (kod yok). Uygulama icin ONERILEN kabul testleri (yazilmadi, kosulmadi):
- N1 review'dan sonra `DECISION_LOG`'a kararin kendi satiri + ilgisiz ikinci satir -> FAIL (DELTA REVIEW). (Bugun G17: PASS.)
- N2 review'dan sonra yalniz baska bir kararin satiri -> FAIL.
- N3 review'dan sonra kararin kendi satiri IKI kez -> FAIL.
- P1 review'dan sonra yalniz kararin kendi TEK satiri -> PASS.
- P2 base ilerledi, `master`'daki yeni `DECISION_LOG` satirlari dala merge edildi -> PASS (G44 ile ayni mantik; PR'in katkisi degil).

## CAPABILITY GAPS
- `[CAPABILITY_GAP: decision_log_ekleme_kapsami_olculmuyor]` — bu brief'in konusu; ACIK.
- Ayni soru diger kapanis yollari icin OLCULMEDI: `D-NNN_REPORT.md`, QA json, gunluk (`LOGBOOK_RE`) serbest metindir ve review sonrasi icerikleri de incelenmez. Bu bilincli tasarim (kapanis kaydi review'un ciktisidir); D-155 kapsamina alinip alinmayacagi karar gerektirir.
- Kapi BASE'deki `ci_gate.py` ile kosar: duzeltme `master`'a girene kadar acik PR'lar eski davranisla olculur.

## REDDEDILENLER
- Simdi duzeltmek: kullanici karari "simdi duzeltme".
- D-149 / D-150 / D-151 allowlist'lerinden `DECISION_LOG.md`'yi cikarmak: kapanis satiri eklenemez, `gate` hic yesil olmaz.
- `DECISION_LOG` satiri, QA kaydi, review kaydi: YAZILMADI (Devin yazmaz).

## CIKTI
Yalniz bu brief. Uygulama icin kullanicidan ayri ONAY gerekir. Merge: kullanici.
