# D-231 — genel amacli pilot seridi (hibrit seritler, madde 8 on sarti)

## Baglam
Tasarim analizi: operator-onayli hibrit-serit notu (oturum 8021e617124747028bfa83726509b4fb kayitlari,
2026-12-22; repo disi analiz — UNVERIFIED dis kaynak, operator onayi mesaj kaydinda).
Pilot tek gorev sablonuna bagli (D205-* dosya cikarimi). Operator karari 2026-12-22: hibrit serit
tasarimi onaylandi — dogrulanmis serit korunur, yanina serbest-metin genel serit. Kullanicinin
"bugun tam kapsamli kullanim" hedefi bu karara bagli. Tam analiz: operator-onayli tasarim notu.

## Tasarim (operator-onayli sinirlarla)
1. GENEL SERIT: task_id deseni `GEN-[A-Z0-9...]`; serbest gorev metni (operator yazar) builder
   oturumuna gomulur. Metin JOURNAL'A YAZILMAZ — yalniz sha256 ozeti (audit izi icin yeterli,
   model/operator metni journal'a girmez kurali korunur).
2. Dogrulama: genel seritte kriptografik verified YOK — terminal durum her zaman
   WAITING_DECISION/operator_review. Kart console'da acik damga tasir. Kapanis toreni YOKTUR —
   genel serit zincir-terminaldir; operator degerlendirmesi zincir disinda kalir (satir 53 ile
   tutarli; review O-3).
3. Sinirlar (ilk dilim): read-only gorevler (builder'a prompt'ta yazma yasagi beyani),
   kart basina max_acu_limit operatorce (varsayilan 1, tavan 3), gorev metni <= 2000 karakter,
   ayni anda tek genel kart (mevcut pilot_busy semantigi).
   BEYAN: read-only zorlamasi mekanik DEGIL — prompt beyani + builder self-report (files_changed):
   [CAPABILITY_GAP: genel_serit_readonly_zorlanmiyor]; prompt-injection'a karsi metin yalniz data
   olarak isaretlenir, mekanik filtre YOK: [CAPABILITY_GAP: prompt_injection_kontrolu_yok].
   Telafi: yetki genislemesi yok (operatorun kendi Devin'i), cikti zincir-terminal operator_review.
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
Kapsam disi degisiklik (token/CORS/pairing/closure yollari) = derhal dur + YUKSEK sayilir.
Kapsam: pilot.py genel-serit fonksiyonlari+evaluate/scan/transition serit dallari, control /pilot
GEN dogrulamasi, konsol genel metin kutusu+GEN kart gorunumu, test_pilot_genel + ci wiring.
Genel serit zincir-terminaldir: WAITING_DECISION/operator_review son durumdur; formal kabul/ret
protokolu (closure genisletmesi) bu kararin KAPSAMI DISINDA — operator degerlendirmesi zincir disi.

Ek gap beyanlari (review r7): [CAPABILITY_GAP: regression_sayaci_test_icinde] (skip fail-closed telafili),
[CAPABILITY_GAP: test_korumasi_merge_sonrasi] (kapi BASE listesi; beyanli ci_tanimi_pr_icinden mirasi).
