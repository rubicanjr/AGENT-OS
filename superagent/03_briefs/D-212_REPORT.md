# D-212 · İzometrik Office 3D önizlemesi

Taban 1f818426c0e1907c988c8595229ada0d32ea8f77. Dal d-212-office-isometric.

## Açılış

Repo kökünde Node.js 24 ile aşağıdaki komut tek HTML üretir. Çıktıyı Chrome'da açın.
Windows PowerShell 5.1 kullanılıyorsa UTF-8 çıktıyı korumak için komutu cmd.exe içinde çalıştırın.

```sh
node superagent/09_visualization/isometric/build.mjs > Office-3D.html
```

Sürükleyin veya tekerlekle yakınlaşın. Dairesel ok referans açısına döner.
Sahne düğmesi panelleri gizler, Esc geri getirir. Görev seçimi ile durum listesi açılır.
Ofis Chat'te “durum” ve Konsol'da Status seçili rolün son örnek durumunu gösterir.
Yenileme başlangıç verilerine döner. Ekrandaki HTTP kodları bellek içi örnek yanıtlardır.

## Özel model derlemesi · #65

D-205 arşiv kökünde yukarıdaki komutu build.mjs için mutlak yol ve --models seçeneğiyle çalıştırın.
Bu sürümde --models tam envanteri gerektirir. Seçeneksiz derleme standart sahneyi üretir.
superagent/09_visualization altında 11 GLB, AGENT_OS_3D_YERLESIM altında layout.js,
vendor/loaders/GLTFLoader.js ve vendor/utils/BufferGeometryUtils.js gerekir. Bu girdiler Git dışındadır.

- R8 · 14/14 D-205 SHA-256 eşleşti. 455f874 sürümündeki dokuz kaynağa beş özgün dosya eklendi.
  Önceki arşivde yükleyicinin göreli import yolu D-205 klasörlerine uyarlandıktan sonra doğrulandı.
  Kaynak oturum 11444b7c4f6b4b15972cd333a5c9ce63. Yeni beş ek olay kimliği event-01a27ebe50f8791ab73e1f4786a97e39.
  Her kaynak ayrı ayrı bir bayt değişince 14/14 özel derleme durdu, stdout 0 bayt.
  HTML içindeki 11 GLB özgün dosyalarla birebir aynı. İkinci üretimde aynı HTML SHA-256 alındı.
  fe4164d20a20ec4c3b8521c6de99c710b65fb6a70f3cf869c121ad4e22372ad8
- R9 · layout.js MODELS dosyayı role, D-212 sample.js rolü karta bağlar. GUEST kartsızdır.
  Modeller statik, görev işaretleri halka ve balon. Beş kişi kendi istasyonunun arkasında durur.
  İlk ölçümde resepsiyon bölmesi SYSTEM seçimini engelledi. Aynı adanın koridora açılan yerine alındı.
  Node ile gerçek geometri, taklit resim çözücü ve Three.js Raycaster üzerinden 5/5 seçim.
  Standart görünümde de 5/5 seçim ve bölme arkasında 0/8 yanlış seçim. A* 33/33, sahne ve Konsol
  58/58, office_view 13/13. Tarayıcı ve CI kanıtları #65 üzerinde aday SHA ile izlenir.

| GLB | Adet | Konum veya rol ve kart |
|---|---:|---|
| 0.glb | 43 | 24 çalışma, 18 cam oda, 1 resepsiyon |
| 0 (1).glb | 24 | Dört çalışma adasında 8 + 8 + 4 + 4 masa |
| 0 (2).glb | 24 | Her çalışma masasında sandalyeye dönük ekran |
| 0 (3).glb | 4 | Ortadaki iki oturma grubunda karşılıklı ikişer kanepe |
| 05.glb | 25 | 9 zemin, 8 ada, 2 sehpa, 6 dolap veya tezgâh |
| AGENTOS_YONETICI.glb | 1 | ARCHITECT · T-01 |
| AGENT_OS_ERKEK_ANALIST.glb | 1 | BUILDER · T-02 |
| AGENT_OS_KADIN_TEKNIK_UZMAN.glb | 1 | VERIFIER · T-03 |
| AGENT_OS_KADIN_YONETICI.glb | 1 | COMMITTER · T-04 |
| AGENT_OS_CHARACTER_FEMALE_01.glb | 1 | SYSTEM · T-05 |
| AGENT_OS_CHARACTER_MALE_01.glb | 1 | GUEST · resepsiyon yanı, kart yok |

## İlk sürümün yerel kanıtı · 2bfc0de

- R1 · Sunucu tablosundaki 11 GLB ve 3 JS girdisi diskte yok. D-205 raporundaki Windows yerleşimi bu kopyada doğrulanamadı.
- R2 · Node v24.22.3 ile 10 JS/MJS sözdizimi, A* 33/33, sahne ve Konsol 58/58, Python office_view 13/13. Çıkışlar 0.
- Harness için ilk doğrudan çağrıda three bulunamadı. Belgelenen --import ./scripts/_three_register.mjs ile çalıştı.
- R3 · Chrome, 2592 × 1736. Kamera yatayda 44,1°, yükseliş 35°. İlk kadrajda kesilen ön köşe düzeltildi.
- Dört adada 24 makeDesk ve ekranı, toplam 43 makeChair, beş rol ve 20 ek makeCharacter.
- Üç cam oda, iki oturma grubu, mutfak ve resepsiyon aynı açıda görüldü. Sabit öğeler InstancedMesh ile gruplanır.
- R4 · Döndürme, yakınlaşma, başlangıca dönüş ve Sahne/Esc tarayıcıda doğrulandı.
- R5 · T-02 BUILDER için IN_PROGRESS → WAITING_DECISION. Kart, sarı soru işareti ve kuyruk güncellendi.
- R5 ek kontrol · Three.js Raycaster ile 10° yükselişte 85°–110° arası altı yatay açıda resepsiyon bölmesi arkasındaki sekiz yanlış seçim düzeltme sonrası 0. Başlangıç açısında beş rol de seçildi.
- R6 · Chat durum ve Konsol Status aynı değişikliği gösterdi. Seçiciden T-03'e geçildi. Chat yazma isteği durumu değiştirmedi.
- R7 · Ağ kapalı Chrome'da yalnız file ve data kaynakları, HTTP(S) 0. Yapıdaki sekiz gömülü modül denetlendi.
- Brief ön kontrolü 0 bulgu, 0 uyarı. Doğrulayıcı D-139 kimlik ikamesiyle bayt eşit.

## Sınırlar ve TRAP

Standart derlemede oturma pozu ve karar balonu kullanılır. Özel derlemede D-205 kaynakları gerekir.
[CAPABILITY_GAP: offline_only] Bağlantı yerine arayüz modülleri yerel örnek cevapları alır. Canlı uçtan uca test yapılmadı.
T1–T6 izin listesi, limitler ve QA. T7–T11 günlük yazımı, yerel gate ve bağımsız denetim yok.
T12–T16 repo içi Three.js, dış çağrı veya kalıcı depolama yok. Gerçek anahtar kullanılmadı.
Scope Ladder 2–4. Mevcut arayüzler ve modeller, Node standart modülleri ve yerel Three.js.
Builder yalnız karar dalına commit eder. Verify CI'ya ve merge operatöre ait. Bağımsız kod incelemesi yapılmadı.
Session Insights 0,0 ACU gösterdi. D-212'ye özgü tüketim doğrulanamadı.

## Dosyalar

Rapor kendi özetini içermez. Satır sayısı ve SHA-256 ham dosyalar üzerinden hesaplandı.

| Yol | Satır / sınır | SHA-256 |
|---|---:|---|
| superagent/03_briefs/D-212_BRIEF.md | 73/85 | d0bb35febfcd6a730c8c590564bd8868b1af684f9de1cbdd209276075fc7bcec |
| superagent/03_briefs/D-212_allowlist.json | 50/80 | 004480782ab63f5eada549aa6081daed82619cb2c585af9222fc6c98de5561aa |
| scripts/office_verifier_d212.ps1 | 113/135 | 3b4ba9d567d3d47096a193da9ad61a1c6b52c42b47fcf33a54488bf903edc0ed |
| superagent/09_visualization/isometric/index.html | 81/180 | 59cee9c7cdc8f21e7fb7f5f8fd48ca35c458cf3d09d8dc6446e9e24e8134fc00 |
| superagent/09_visualization/isometric/build.mjs | 72/110 | 20a4a591f4ea2ad28739531ece0da54501c727c5d6ae9c3c62b22047624532e1 |
| superagent/09_visualization/isometric/interior.js | 463/480 | 3e635bb8ffa0ec40a0c21f3caf9b194e4f3d71463e6cd9ec5e3d4d389c52ffd1 |
| superagent/09_visualization/isometric/office.js | 252/360 | d848e6c72d8be4b5ac561ad45ad4470fc723c618c9391b9ba604e9be6e1ea226 |
| superagent/09_visualization/isometric/sample.js | 39/120 | 94ab57ce21885130ca6c74f3c0595ced97ec7e1c93eae6dbac3e2c929eca8b6d |
| superagent/04_docs_memory_context/qa_reports/D-212.json | 16/32 | 59e5f5cbc6b370ca826d6c70fc6828fd66c023114d23808c6d100b35eb4abd61 |
| superagent/00_charter/DECISION_LOG.md | 286/320 | 60453c8361f9d383bc8382d776cfe2d47dedbbebfc91519f60b09a953d9c5695 |
