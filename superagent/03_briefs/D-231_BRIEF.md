# D-231 — genel amacli pilot seridi (hibrit seritler, madde 8 on sarti)

## Baglam
Pilot tek gorev sablonuna bagli (D205-* dosya cikarimi). Operator karari 2026-12-22: hibrit serit
tasarimi onaylandi — dogrulanmis serit korunur, yanina serbest-metin genel serit. Kullanicinin
"bugun tam kapsamli kullanim" hedefi bu karara bagli. Tam analiz: operator-onayli tasarim notu.

## Tasarim (operator-onayli sinirlarla)
1. GENEL SERIT: task_id deseni `GEN-[A-Z0-9...]`; serbest gorev metni (operator yazar) builder
   oturumuna gomulur. Metin JOURNAL'A YAZILMAZ — yalniz sha256 ozeti (audit izi icin yeterli,
   model/operator metni journal'a girmez kurali korunur).
2. Dogrulama: genel seritte kriptografik verified YOK — terminal durum her zaman
   WAITING_DECISION/operator_review. Kart console'da acik damga tasir. Operator kapanis toreni
   (mevcut cift-asama) ile sonuclandirir.
3. Sinirlar (ilk dilim): read-only gorevler (builder'a prompt'ta yazma yasagi beyani),
   kart basina max_acu_limit operatorce (varsayilan 1, tavan 3), gorev metni <= 2000 karakter,
   ayni anda tek genel kart (mevcut pilot_busy semantigi).
4. evaluate(): genel serit kartlarinda finished/waiting_for_user -> WAITING_DECISION/operator_review
   (structured_output serbest-form; schema zorunlulugu YOK — cikti ozeti kartta gosterilir).
   builder_stopped fail-closed aynen. suspended/inactivity dali genel seritte de kosar.
5. Konsol UI: gorev metni kutusu + acu alani; genel kart rozeti "OPERATOR INCELEMESI".
6. Dogrulanmis serit (D205-*) AYNEN korunur — regression testleri degismez.

## Guvenlik yuzeyi (FULL_SECURE gerekli — kontrol duzlemi)
- Serbest metin zaten operatorun kendi Devin'ine gidiyor — yetki genislemesi YOK.
- Yeni yuzey: konsol enjeksiyonu — metin yalniz prompt'a gomulur, journal/stream'e HAM METIN yazilmaz.
- pairing/approval penceresi semantigi genel seritte aynen (cift-asamali onay).
- ACU tavani hard limit — operator kota kontrolu.
- Metin uzunluk+karakter sinirlari: kontrol duzleminde enforce, fail-closed.

## Kabul testleri
- unittest: genel submit -> IN_PROGRESS, metin journal'da YOK (hash var).
- unittest: genel finish -> operator_review, verified yazilmaz.
- unittest: metin >2000 -> reject; acu >3 -> reject; hatali karakter -> reject.
- unittest: D205 serit regression 37/37 yesil.
- unittest: genel builder_stopped fail-closed.

## Riskler
- Operator review yuklulugu artar — kabul edildi (madde 8 olcumunun parcasi).
- Schema'siz cikti: kart gosterimi snippet sinirli.

## Durma kosulu
Yuksek review bulgusu; journal semasinda geriye-donuk uyumsuzluk gereksinimi.
