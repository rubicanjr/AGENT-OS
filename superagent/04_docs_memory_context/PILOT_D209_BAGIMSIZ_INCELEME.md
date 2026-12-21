# Pilot madde 6 bagimsiz inceleme (deepseek, tek tur)

[YÜKSEK] Üretim API çapraz doğrulaması, journal’daki “verified” kaydını doğrulamıyor: API’de session `status: suspended`, `status_detail: inactivity` görünüyor. `collect()` ise yalnızca `running/finished` veya `running/waiting_for_user` durumunda `verified` yazıyor; `suspended` durumunda `ON_HOLD/builder_stopped` yazması gerekirdi. Bu nedenle seq 13’teki `VERIFIER ... verification: verified` kaydı, mevcut API durumuyla çelişiyor ve manuel/sahte kayıt ihtimalini güçlendiriyor. Kanıt: KANIT 1 seq 13; KANIT 2; KANIT 3.

[YÜKSEK] Journal’daki `evidence_sha256` alanları 16 hex karakterden oluşuyor; SHA-256 için 64 hex beklenir. Eğer bu alan gerçekten bütünlük kanıtı olarak kullanılıyorsa, 64-bit’e düşürülmüş özet çakışma/oynama direncini zayıflatır ve journal manipülasyonunu kolaylaştırır. Kanıt: KANIT 1 seq 11-13.

[ORTA] Session kimliği formatı tutarsız: journal’da `8dc354...` (prefixsiz) geçerken API endpoint’i `devin-8dc354...` kullanıyor. `collect()` içinde `data.get("session_id") != card["session_id"]` kontrolü var; API dönen `session_id` alanı `devin-` prefixli ise bu kontrol `session_mismatch` üretir ve `verified` kaydı oluşamaz. API yanıtındaki `session_id` alanı açıkça gösterilmediği için bu çelişki kapanmıyor. Kanıt: KANIT 1 seq 12-13; KANIT 2; KANIT 3.

[ORTA] `collect()` içinde `running/waiting_for_user` durumu da başarılı doğrulama yoluna sokuluyor. Bu, builder’ın gerçekten işi bitirmediği bir bekleme durumunda dahi uygun `structured_output` varsa `WAITING_DECISION/verified` yazılmasına imkân verir; yani “tamamlanma” ile “kullanıcı bekliyor” ayrımı kanıt zincirinde kaybolur. Kanıt: KANIT 3.

[ORTA] `verify()` içinde `reference(sha)` fonksiyonunun kaynağı/bağımsızlığı kanıt setinde yok. Eğer `reference(sha)` aynı delivery veya aynı oturum çıktısından türetiliyorsa, `files` listesi kendi kendini doğrulayan bir döngüye dönüşür; beklenen dosya/satır listesinin güvenilir kaynaktan geldiği gösterilmelidir. Kanıt: KANIT 4.

[DÜŞÜK] `verify()` satırlarda `want` içindeki anahtarları kopyalarken fazladan alanları yok sayıyor; bu doğrudan sahtecilik değil, ancak doğrulanan kayıt ile ham delivery arasında birebir eşleme olmadığı için denetim izinde belirsizlik yaratır. Kanıt: KANIT 4.

[DÜŞÜK] `blobs_match()` yalnızca `report_blob` ve `server_blob` eşleşmesine bakıyor; `files` listesindeki 14 dosyanın içerik bütünlüğü ayrıca blob düzeyinde doğrulanmıyor. `verify()` satır/satır numarası eşleşmesi yapıyor, ancak dosya içeriklerinin gerçekten o commit’teki halleri olduğu ayrı kanıtlanmıyor. Kanıt: KANIT 4; KANIT 5.

SAYIM: yuksek=2 orta=3 dusuk=2