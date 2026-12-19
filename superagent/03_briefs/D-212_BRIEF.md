# D-212 · AGENT OS Office 3D izometrik önizleme

## KARAR ID
D-212 · d-212-office-isometric · 1f818426c0e1907c988c8595229ada0d32ea8f77
Faz B öncesi git fetch origin master stable, git merge-base --is-ancestor origin/master HEAD.
Taban ilerlerse git merge origin/master öncesi farkı incele. Çatışmada dur.

## ROL
Devin tasarım, Builder ve PR. CI ölçümü bağımsız, merge Rubi'de.

## HEDEF
Operatörün görseline göre çevrimdışı, ayrı açılan etkileşimli ilk sahne.
Üç cam oda, dört çalışma adası, iki oturma grubu, mutfak ve resepsiyon.
Mevcut masa, ekran, sandalye ve rol modellerini, Chat ile Konsol bileşenlerini kullan.

## KANIT
- Görsel SHA256 cf95e9e3d60f9512c64eacdded06d62b4cab2c845af927dd9ef70d89236ff6cf.
- superagent/ROADMAP_EXECUTION_PLAN.md L19–20. office3d/office3d.js L65–94 standart beş rol.
- office3d/serve.py L26–49 ve D-205 raporu. Git dışında 11 GLB ve 3 JS, yerel kopyada 0/14.
- Başlangıç A* 33/33, sahne ve Konsol 58/58. Scope Ladder 2–4, mevcut Three.js, modüller ve Node.
- STANDARD. Yalnız görselleştirme önizlemesi. Canlı viewer kaynaklarına yazma, yayın veya sunucu yok.
  Test düzeneğindeki örnek yanıtlar belgeye özel. Bağlantılar CSP ile kapalı. Kalıcı veri yok.

## DONDURULMUS
office3d, tools, .github, ana günlük, tüm diğer kararlar ve izin listesi dışı yollar.

## TRAP LISTESI
T1–T6 kapsam, QA, gerçek ölçüm, limit payı, CI ayrımı. T7–T11 günlük, yazma, test ve komut sınırları.
T12–T16 yerel Three.js, yeni bağımlılık, dış servis, depolama, komut veya anahtar yok.

## LIMIT + HEDEF
Aşağıdaki son sütunlar satır sınırı ve hedeftir.

## ARTEFAKT LISTESI (tek tek sayili)
| Yol | Kapsam | Sınır | Hedef |
|---|---|---:|---:|
| superagent/03_briefs/D-212_BRIEF.md | Önizlemenin kapsamı ve kabulü | 85 | 65 |
| superagent/03_briefs/D-212_allowlist.json | İzinler | 80 | 65 |
| scripts/office_verifier_d212.ps1 | D-139 kopyası | 135 | 115 |
| superagent/09_visualization/isometric/index.html | Bağımsız önizleme şablonu ve görünüm | 180 | 145 |
| superagent/09_visualization/isometric/build.mjs | Mevcut yerel modülleri çevrimdışı tek HTML olarak paketle | 110 | 90 |
| superagent/09_visualization/isometric/interior.js | İç mimari, cam odalar ve mobilyalar | 480 | 430 |
| superagent/09_visualization/isometric/office.js | İzometrik görünüm, rol, kart ve etkileşim | 360 | 310 |
| superagent/09_visualization/isometric/sample.js | Yalnız önizleme içi sabit örnek veri ve durumlar | 120 | 90 |
| superagent/03_briefs/D-212_REPORT.md | Ölçüm ve sınırlar | 100 | 80 |
| superagent/04_docs_memory_context/qa_reports/D-212.json | Öz değerlendirme | 32 | 20 |
| superagent/00_charter/DECISION_LOG.md | Yalnız D-212 satırı sona eklenir | 320 | 290 |

## SELF-TEST LISTESI
- R1 · Sabit D-205 envanterinin 14 yolunu kontrol et, eksikleri listele.
- R2 · JS sözdizimi, yerel HTML üretimi, A* 33 ve sahne/Konsol 58 kontrolü.
- R3 · İlk karede sol üç cam oda, dört çalışma adası, merkezde oturma, arka mutfak ve sağ resepsiyon.
- R4 · Yakınlaş, döndür, tekrar başlangıca dön ve panel içermeyen görüntü al.
- R5 · Görev seçimi karakter, kart ve Konsol'a yansır. Beş durumu ve karar balonunu kontrol et.
- R6 · Örnek durum sorgusu Chat ve Konsol'da aynı görevi gösterir. Durum değişince yeniden sorgula.
- R7 · HTML tek başına açılır. Ağ, gerçek intent, canlı günlük ve API erişimi yok.
- R8 · #65 tam teslimi. --models ile 11 GLB, özgün yerleşim ve iki yükleyici için
  D-205 özetlerini doğrula. Eksik veya farklı girdide özel derleme durur.
  Seçeneksiz derlemede R1–R7 sürer. GLB ve yükleyiciler Git dışında kalır.
- R9 · Beş mobilyayı aynı yerleşimde göster. Özgün MODELS tablosuna göre beş GLB'yi
  T-01–05 kartlarına rol adıyla bağla. Konuk kartsız. Her modeli seçerek eşlemeyi doğrula.
  T-02 durumunu değiştir, yalnız o modelin halkasını ve balonunu, Chat ve Konsol'u ölç.
  Yerel blob resimleri GLB dokularıdır. connect-src kapalıdır.

## CAPABILITY GAPS
[CAPABILITY_GAP: D205_local_assets] Özel eşleme tablosu ve GLB olmadan standart modeller.
[CAPABILITY_GAP: offline_only] Gerçek Control ve Bridge bağlantısı kapsam dışında.

## REDDEDILENLER
Canlı kurulum, harici model üretimi ve merge kapsam dışı.

## CIKTI
Tek HTML, ekran görüntüsü, varlık listesi, yollar, ölçümler, SHA256, QA ve PR. Verify CI'ya aittir.
