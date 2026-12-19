# D-210 · Belirsiz pilot oluşturma · BUILDER raporu

Taban master = stable = 1f818426c0e1907c988c8595229ada0d32ea8f77. Dal d-210-pilot-uncertain.
Rubi'nin aktardığı Claude ön incelemesi B1–B8 için UYGULAMAYA GEÇİLEBİLİR.
İlk brief'e yalnız tasarım farkı uygulanınca 263 satır ve
c5574f7b12b2c7151a9ff23c4da269ae3e4af5d7522a24fe6df8fd07c5127714 elde edildi.
Tam brief 266 satır. Çalışma kopyası açıklaması, brief limiti ve rapor kapsamı farklı.
K1–K8 ve R1–R10 bölümleri bayt bayt eşit. Brief'teki bekleme notları tasarım anına aittir.
Operatör Faz C'de brief sınırının 105'ten 290'a çıktığını beyan eder.

## Fark ve bağımsız inceleme noktaları

- B1/B2 · office_pilot.py L272–316, L373 ve office_control.py L187. D-209 kimliği,
  mevcut görevler ve claim biçimi korunur. İlk onayın günlük kimliği, son pilot sırası ve boşluk bilgisi
  tek kullanımlık onaya bağlıdır. Rezervasyon ve SCHEDULED diske yazılıp denetlenmeden çağrı yapılmaz.
- B3/B4/B7 · office_pilot.py L156–271 ve L328. Kilit altında tüm zincirler, claim'ler ve
  teyitlerin karşılıklı eşleşmesi denetlenir. Teyit önce, kapanış sonra yazılır. Yarım işlem 503 verir.
  B3/B4 için pilotta 2 ve Control'de 9 satır pay var. Ürün limiti değişmedi.
- B5/B6 · Yedi belirsizlikte yalnız aynı kart döner. D-208 onayı, tam gövde ve son olay eşleşir.
  Kontrol yerel kayda dayanır. Sağlayıcı belgesini tek kullanıcılı kurulumda Rubi doğrular.
- B8 · office3d_console.js L84 ve L196, test_office_pilot.py L164. Eski eksik Bridge örneği
  iki kapanış ve geçerli kart eşitliği sonrasına taşındı. Eski kontroller korunup 503 beklentisi eklendi.
  Test sağlayıcısı onay penceresini iletir. Gerçek izleme iş parçacığı D-209 testlerinde korunur.

## Yerel Linux ölçümü

Taban, iki ayrı süreç, sahte TimeoutError, soket 0. A +1 ON_HOLD/submission_uncertain, A tekrar +0.
B +1 ikinci ON_HOLD ve ikinci claim. pilot_busy beklentisi çıkış 1.
Adayda python3 -B tools/test_office_pilot.py --self-test çıkış 0, 14 eski ve 6 yeni metot.
R1–R9 soketsiz. R10 HTTP yalnız yalıtılmış loopback. Her + değer sahte oluşturma farkıdır.
Eski durumlar D-209 fixture'larıyla kurulduğunda kurulum çağrısı 0. B engelliyse kartı yoktur.

| Test | Beklenen | Ölçülen |
|---|---|---|
| R1 | Timeout ve boş yanıtta ayrı ayrı +1 | 200 ON_HOLD/submission_uncertain ve missing_session, birer claim, toplam 1/vaka |
| R2 | 7 belirsizlik ve 2 pending halinde A aynı, B engelli | A 200 +0 aynı kart, B 409 pilot_busy +0, tek claim |
| R3 | Yeni süreçte kilit sürer | A +0, B +0, SCHEDULED ve IN_PROGRESS kapanışı 409. R1 sonrasında toplam 1/vaka |
| R4 | Onaysız veya değişmiş istek yazmaz | 401/403/400/409, ilk onay 200, +0, ON_HOLD, içerik ve mtime aynı |
| R5 | 8 hücreden yalnız 3'ü onaya uygun | 4 eksik referans 400, bilinen oturumla not_created 409, 3 ilk onay 200. Onay öncesi B 409 +0 |
| R6 | Bozuklukta A/B/kapanış 503, +0 | 15/15, çağrı ve yazı 0. Hata sonrası bayt ve mtime aynı |
| R7 | 3 kabul, kapanış +0 | 200, tek teyit ve tek ON_HOLD/closed_terminated (2) veya closed_not_created (1), tekrar 409 |
| R8 | Yeni süreçte A +0, B +1 | 3/3 aynı kapalı A, B WAITING_DECISION/verified, önek ve claim aynı. Değişmiş teyit R6'da 503 |
| R9 | İki PID tek çağrı, tek görev | 21863 409, 21864 200 ON_HOLD/submission_uncertain. Toplam 1, bir claim, soket 0 |
| R9 hızlı | Önceden alınan ikinci onay engelli | 21875 verified, 21876 409, toplam 1 |
| R9 kesinti | SCHEDULED kalır, B 409 | Gönderim öncesi süreç çıktı, toplam 0. İki açık karttan biri kapanınca C 409 +0 |
| R10 | Kesin sonuçlarda B serbest, Bridge özel alanları gizler | A/B +1/+1 verified. Erişim ve kota ON_HOLD +0, 7 teslim hatası fixture, her B +1 verified. 5 rota, eksik kart sonrası 503 +0 |

R6 vakaları yarım JSON, seq boşluğu/tekrarı, özet, rol, oturum, eksik/yetim claim, SHA, sahte son olay,
kayıp/tek taraflı/değişmiş teyit, izin ve kesintidir. Kesintide tek taraflı teyit durur, önek korunur.
İlk test koşusunda sahte Thread sonuç kuyruğunu da etkiledi ve iki görev aynı sahte oturumu kullandı.
Taklit pilotla sınırlandı ve ayrı kimlikler verildi. R1 oluşturma süreci de okumadan önce sonlanır.
R10 artık yeni kullanıcı dizinini Control üzerinden oluşturur. Linux'ta ilk onay varsayılan
0755 ile 503 verirken düzeltme sonrası 0700 ile 200 verdi. Mevcut 0755 ve 0775 dizinlerde 503 korunur.

- Yerel Node v24.22.1, node --import ./scripts/_three_register.mjs scripts/office3d_harness.mjs
  sahte DOM, Three ve fetch ile 70/70, çıkış 0. Harness CI dışında. Bağlantı kontrolü 16/16.
- --self-test çıkışları 0. Pairing 24, Control 52, Stream 22 ve Bridge 27 OK satırı.
  CORS 7 OK. verifier_copy_check D-139 kimlik ikamesiyle bayt eşitliğini doğruladı.
- TRAP T1–T6 izin ve satır ölçümleri aşağıda, bağımsız doğrulama Faz C'de.
  T7–T10 yazma Control'de, eski 14 test ve Bridge korundu. T11–T16 yeni paket, tarayıcı
  kalıcılığı veya dış komut girdisi eklenmedi. Windows ACL ve LockFileEx ölçümü CI'a aittir.
- [CAPABILITY_GAP: provider_verification] Canlı Ofis ve gerçek sağlayıcı kullanılmadı.
  Yalnız aynı makine, sabit kullanıcı, günlük ve teyit yolu desteklenir. Eski eşzamanlı yazar desteklenmez.
  [CAPABILITY_GAP: candidate_review] Aday SHA için bağımsız inceleme ve operatör kaydı gerekir.
  Yerel gate, bağımsız denetim, verify kaydı, ana dala commit ve merge yapılmadı.

## Artefaktlar

Raporun kendi özeti ve aday SHA teslimde ayrıca ölçülür.

| Yol | Satır / sınır | SHA-256 |
|---|---:|---|
| superagent/03_briefs/D-210_BRIEF.md | 266 / 290 | 42f2ab0f3db8c253d2e0db4e5d858993213c27840b4329fa8550b6857c55cce0 |
| superagent/03_briefs/D-210_allowlist.json | 61 / 80 | 39b05e04212e130fa05203dc5952c6b2280f326fbde92ba8b09511fcbdbd6a6a |
| scripts/office_verifier_d210.ps1 | 113 / 125 | 189733dcd05bfc6798bad4f04381320414bde3bb77398cf4c7d54bf0d6504d02 |
| tools/office_pilot.py | 408 / 410 | bf7ce797ff0f19ef1c4776be115bf1c05cc824934474910d3332d881c81b7dfa |
| tools/office_control.py | 601 / 610 | bb8113bf45f70b2e750175a0381d26cd6572d3806bc2282bc2e7df243d207713 |
| tools/test_office_pilot.py | 545 / 545 | 5ed32db07e4e6b9d401bef109de507482f76694cc798ba9b58304809e960c364 |
| office3d/office3d_console.js | 467 / 480 | 2b9f2f153ab777949d9c96e6b68a30cdcf1cb278c9ea186d70c86aaef9d2fc61 |
| scripts/office3d_harness.mjs | 332 / 365 | b5353464cf3c62e247ffbfc3c09528c1ac32f554515a1ed9e2602da2590f0a98 |
| superagent/10_operations_runbooks/D-210_PILOT.md | 73 / 100 | 6ea79e4c4dfb9819cb7c3e2153f654f91994263fb1eb0a92a435cdc1cb4129cc |
| superagent/04_docs_memory_context/qa_reports/D-210.json | 16 / 30 | 7fe978d1546689313d9e890cc8a71c51997114966555723def68f384319dd834 |
