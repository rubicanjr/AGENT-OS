# D-225 · Pilot harness v3 oturum kimliği biçimi düzeltmesi

## KARAR ID
D-225 · FULL_SECURE (kontrol düzlemi: egress + sağlayıcı kimliği doğrulaması) · 21 Aralık 2026

## ROL
Devin ARCHITECT ve BUILDER. GitHub Actions VERIFIER. Rubi operatör ve COMMITTER.

## HEDEF
İlk canlı pilot (21 Aralık, D205-809EB0BE-91D) fonksiyonel olarak başardı ama harness takip
zinciri kırıldı: v3 API `session_id` alanını `devin-` öneki OLMADAN çıplak 32 hex döndürüyor
(ölçüldü: probe create 200, len=32, prefix yok), harness `devin-[a-f0-9]{32}` bekliyor
(office_pilot.py:18) → `missing_session` ile ON_HOLD. GET endpoint'i her iki biçimi de kabul
ediyor (ölçüldü: bare 200, prefixed 200). Düzeltme: SESSION regex'i öneki isteğe bağlı kılar.

## KANIT
Probe ölçümleri (21 Aralık, api.devin.ai): create yanıtı session_id len=32 prefix'siz;
GET bare=200, GET devin-prefixed=200. Canlı pilot kanıtı: builder oturumu
202284242d2840dd8c2faee718f46be6 finished, structured output harness evidence.verify'dan
geçti (verified, 14/14 dosya, blobs_match=True) — işlev doğru, yalnız kimlik ayrıştırma uyumsuz.
v3 dokümanı yanıt şemasında session_id zorunlu string diyor, önek biçimi belirtmiyor.

## DONDURULMUS
İzin dışındaki tüm yollar. Son üç yol (INDEPENDENT_REVIEW, review.json, DECISION_LOG) yalnız operatör.

## TRAP LISTESI
T1–T6 kapsam, QA 5/3/0, mutlak yollar, iç kanıt, limit payı, CI rol ayrımı.
T7–T11 izole günlük, yetki genişletme yok, tam regresyon, iç kanıt, ayrı betikler.
T12–T16 yeni varlık/lisans/paket/CDN yok; kalıcı oturum yok; sır çıktısı yok.
Regex genişlemesi yalnız isteğe bağlı önek: uzunluk/alfabe sabit kalır, başka alan gevşemez.

## TEHDITLER (FULL_SECURE)
1. Regex gevşemesi sahte/yanlış kimlik kabulü → hayır: önek dışında biçim aynı, 32 hex sabit.
2. collect() tutarlılığı: GET yanıtındaki session_id create ile aynı biçimde (bare) döner;
   kart create'den gelen değeri aynen saklar, karşılaştırma verbatim — tutarlı.
3. Kapanış akışı: operatör sağlayıcı kaydından kimliği kopyalar; iki biçim de kabul,
   matches() karttakiyle verbatim eşler — devin- önekli kayıt ilk pilotta zaten işlendi.
4. Geriye uyumluluk: mevcut testler devin- önekli fixture kullanıyor, geçmeye devam etmeli.

## TESTLER
Yeni: test_bare_session_id — sağlayıcı çıplak hex döndürdüğünde verified/WAITING_DECISION.
Mevcut: test_office_pilot --self-test tamamı PASS (regresyon).
