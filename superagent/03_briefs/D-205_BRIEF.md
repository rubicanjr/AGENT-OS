# D-205 · Canlı ofiste yerel yerleşim

## KARAR ID
D-205 · FULL_SECURE · PR tabanı D-206 #57 (0fb67d2). Yerel D-204 ek düzeltmesi cc2fba0 bu dalda.

## ROL
Devin ARCHITECT ve BUILDER. Bağımsız inceleme ayrı, merge kullanıcıda.

## HEDEF
8901 yerleşimini 8899 üzerinde beş canlı role, hareket ve durum kartlarına bağlamak. Önizleme modüllerini ve modelleri yerinde kullanmak.

## KANIT
Windows tabanında A* 33/33, sahne 30/30 ve JS 5/5. 11 gömülü GLB 2.0, iki Three.js dosyası eşit. Önizleme statik aktörlerle rig gruplarını gizliyor. 8899 yalnız viewer kökünü sunuyor.

## DONDURULMUS
İzin listesi dışı tüm yollar, günlük, başlatıcılar, Bridge ve CI korumaları.

## TRAP LISTESI
T1–T6 kapsam, 5/3/0, gerçek yollar, ölçüm, satır payı ve bağımsızlık. T7–T11 ayrı test günlüğü, salt okuma, mevcut testler, yerel kanıt ve dosyadan çalıştırma. T12–T16 yerel varlıklar, CDN, depolama, serbest yol ve gizli veri aktarımı yok.
Tehditler: klasör ifşası, bağlantı yönlendirmesi, değişmiş yerel JavaScript, kısmi yükleme, yanlış rol, gerçek günlüğe test yazma. Sabit rota, içerik özeti, hazır sahneye dönüş, rol eşleme ve ayrı günlükle denetle.

## LIMIT + HEDEF
Sırasıyla üst sınır ve hedef satır sayısı aşağıda.

## ARTEFAKT LISTESI (tek tek sayili)
- superagent/03_briefs/D-205_BRIEF.md · Karar, tehditler ve kabul ölçümleri · 65 / 58
- superagent/03_briefs/D-205_allowlist.json · İzinler ve sınırlar · 85 / 76
- scripts/office_verifier_d205.ps1 · D-139 doğrulayıcı şablonu · 135 / 121
- office3d/serve.py · Sabit viewer kaynakları ve doğrulanmış yerel yerleşim bağımlılıkları · 160 / 144
- office3d/office3d.js · Mevcut olay, hareket, kart ve durum akışına GLB bağlama · 320 / 288
- office3d/office3d_layout.js · Önizleme yükleme, role göre model ve durum gösterimi · 180 / 162
- scripts/office3d_d205_test.py · HTTP kaynak ve canlı karakter regresyonu · 200 / 180
- superagent/03_briefs/D-205_REPORT.md · Aday kanıtları ve sınırlar · 95 / 85
- superagent/04_docs_memory_context/qa_reports/D-205.json · Sekiz ölçütlü öz değerlendirme · 32 / 28

## SELF-TEST LISTESI
R1 A* ve sahne testlerinde 33 ve 30 kontrol, JS sözdizimi çıkış 0.
R2 Yalnız sabit kaynaklar 200, liste dışı kaynaklar 404, dosya içerikleri eşit.
R3 Kısayol ile 8899, Bridge çevrimiçi, 11 GLB ve 24 yerleşim.
R4 Ayrı günlükte tek rolün durum geçişi, bilgi kartı ve pano tutarlı. MAIN günlük özeti aynı.

## CAPABILITY GAPS
[CAPABILITY_GAP: yerel_varliklar] Git dışındaki doğrulanmış 8901 varlıkları gerekir. Tek parça karakterlerde iskelet animasyonu yok.
[CAPABILITY_GAP: bagimsiz_inceleme] Bağımsız inceleme ve CI ayrı aşamalar.

## REDDEDILENLER
YOK

## CIKTI
D-205 raporu, QA, yerel aday commit ve Windows ekran görüntüsü. Verify ve review kayıtları bağımsızdır.
