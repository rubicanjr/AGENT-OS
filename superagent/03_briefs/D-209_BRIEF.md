# D-209 · Ofisten tek Builder ile D-205 envanteri

## KARAR ID
D-209 · FULL_SECURE · master 2389c5840c2686fba73a8804af489a67bc722ebb · d-209-builder-pilot

## ROL
Devin ARCHITECT ve uygulama BUILDER. Görev işçisi yalnız kaynağı okur.
D-205 karşılaştırıcısı işçiden bağımsız çalışır. PR doğrulaması CI, inceleme insan/Claude, merge Rubi.

## HEDEF
“D-205’in temiz Windows kurulumu için gerekli dosyaları, her birinin repo içindeki yolunu ve dayandığı belge satırlarını çıkar.”
Ofis onayından tek atama. Aynı kartta görev, kaynak SHA, gerçek oturum, durum, çıktı ve doğrulama.
Pilot yalıtılmış günlükte çalışır. Başarısızlık ON_HOLD, doğrulanmış çıktı WAITING_DECISION.

## KANIT
- Başlangıç temiz. office_control 509 satır / 52 OK, office_stream 278 / 22, office_bridge 269 / 27.
- office_dispatch 268 satır, 50–88 doğrulama ve commit zinciri. agent_runner 217 / 13, 102–149 sohbet ve mock.
- fleet 24 OK, 255–278 çalışma alanı tanımı ve örnek akış. office3d_console 316 satır, harness 44/44.
- D-205_REPORT.md 39–69, office3d/serve.py 26–49, ROADMAP_EXECUTION_PLAN.md 23, 429–431.
- Scope Ladder 3. Python stdlib, Git ve mevcut konsol. Tek aday Devin v3 POST/GET organizations sessions.
- Tehditler ve sınırlar: tekrar/yarışta kalıcı tekil talep, belirsiz HTTP sonucunda ikinci POST yok.
- İstem, repo ve yollar sabit. Oturum kimliği sağlayıcıdan gelir. Sunucu SHA kaydını işçi çıktısıyla eşler.
- Aktif ofis ve ana günlük dışında çalış. Erişim veya ek harcamasız kota kanıtı eksikse atamayı durdur.
- Yalnız doğrulanan alanları göster. Kimlik bilgileri, ham sağlayıcı hataları ve serbest komut girmez.

## DONDURULMUS
İzin listesi dışında tüm yollar, özellikle canlı ofis, ana günlük, dispatcher ve runner.

## TRAP LISTESI
T1–T6 kapsam, 5/3/0, mutlak yol, ölçüm, pay, bağımsız CI. T7–T10 sunucu tek yazar, UI niyeti,
regresyonu koru, repo kanıtı. T11–T16 PS ayrımı, lisans, bağımlılık yok, tarayıcıda kalıcı veri yok,
sabit işlem ve gizli bilgi koruması. PITFALLS ve INC-01..10 okundu.

## LIMIT + HEDEF
Sınır / hedef satır olarak aşağıda. Doğrulayıcı izin JSON'unu okur.

## ARTEFAKT LISTESI (tek tek sayili)
- superagent/03_briefs/D-209_BRIEF.md · FULL_SECURE kapsamı, tehditler, kabul vakaları · 90 / 84
- superagent/03_briefs/D-209_allowlist.json · Yol ve test sınırları · 85 / 79
- scripts/office_verifier_d209.ps1 · D-139 kopyası, yalnız kimlik ikamesi · 125 / 117
- tools/office_control.py · D-208 oturumu ve onayı üzerinden sabit pilot isteği ve kart okuma · 570 / 535
- tools/office_bridge.py · D-209 pilot olaylarının yalnız ortak alanlarını yayınla · 300 / 285
- .gitignore · Kök .d209-* klasörlerinde pilot.jsonl ve D205-*.claim dosyaları · 60 / 54
- tools/office_pilot.py · İzole journal, tekil görev, sabit kaynak ve tek Devin v3 bağlantısı · 390 / 366
- tools/d205_evidence.py · Salt okunur kaynak ve çıktı karşılaştırması · 160 / 150
- tools/test_office_pilot.py · Ağsız bağlantı, kaynak, yarış ve hata testleri · 300 / 282
- office3d/office3d_console.js · D-205 görevi gönderme ve seçili kartın kanıtları · 430 / 404
- scripts/office3d_harness.mjs · Kart, görev seçimi ve onay regresyonları · 285 / 267
- superagent/03_briefs/D-209_REPORT.md · Dosya özetleri, pilot kanıtları ve sınırlamalar · 110 / 103
- superagent/04_docs_memory_context/qa_reports/D-209.json · Builder öz değerlendirmesi · 32 / 30
- superagent/00_charter/DECISION_LOG.md · Yalnız operatör kapanışı, sona ekleme · 320 / 300
- superagent/03_briefs/D-209_INDEPENDENT_REVIEW.md · Bağımsız inceleyen · BUILDER 0
- superagent/04_docs_memory_context/qa_reports/D-209-review.json · Operatör inceleme kaydı · BUILDER 0

## SELF-TEST LISTESI
- R1. Eşleştirilmiş ofiste tek onay, sabit görev ve kaynakla tek talep.
- R2. Yinelenen ve eşzamanlı teslim, yeniden başlatma ve belirsiz yanıtta ikinci oturum sıfır.
- R3. Kaynak SHA ve işçi oturumu aynı denemeye bağlı. Yanlış görev, SHA veya oturumda kabul yok.
- R4. 3 JS + 11 GLB tam tekil kümesi, klasörler, belge ve bildirim satırları eşleşir.
- R5. Bozuk yol/satır, eksik çıktı, erişimsizlik ve kesintide DONE yok, hata nedeni görünür.
- R6. Ayrı günlük, ana SHA korunması, kartın tekrar seçilmesi ve mevcut konsol testleri.
- R7. Gerçek oturum teslimi ancak kota ve erişim doğrulanırsa ölçülür. Test verisi ayrı raporlanır.

## PR #62 · Delta inceleme kapsamı
Başlangıç 96968774369d4d40f54f81b6c151a2229047d5db. Pilot ON_HOLD. Scope Ladder 3.
- R8. Bridge olay ve snapshot yanıtlarında D-209 kartının özel alanları görünmez.
  Eşleştirilmiş Control kartı tam döndürür. Normal olaylar ve durum satırları korunur.
- R9. Yerel kapsam denetiminde pilot günlük ve rezervasyonları ihlal üretmez.
  Aynı dizindeki ilgisiz dosya görünür kalır. CI ve doğrulayıcı şablonu korunur.
- R10. Otomatik kimlik, devam eden veya sonucu belirsiz isteğin tekrarında korunur. Kesin sonuçta yeni
  görev yeni kimlik alır. Seçili veya elle girilmiş görev tekrarı aynı kimliği kullanır.
Değişen kod için yeni bağımsız inceleme ve son adayda CI gerekir.

## CAPABILITY GAPS
[CAPABILITY_GAP: office_session_api] VM'de ofise bağlı v3 yetkisi ve sıfır ek harcama kanıtı bulunamadı.
[CAPABILITY_GAP: independent_review] Uygulama öncesi bağımsız ikinci göz ve kapanış incelemesi bekliyor.

## REDDEDILENLER
Canlı serviste deneme, kullanıcıdan ikinci istem, ek harcama, yapay oturumla gerçek başarı ilanı.

## CIKTI
Rapor, izin listesi, SHA256, ölçümler, iki görev kimliği, QA ve ayrı PR. CI ve inceleme kanıtları PR başına bağlanır.
