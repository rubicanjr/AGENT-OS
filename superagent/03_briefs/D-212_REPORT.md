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

Arşiv kökünde yukarıdaki komutu build.mjs için mutlak yol ve --models seçeneğiyle çalıştırın.
superagent/09_visualization altında tablodaki yedi GLB ve AGENT_OS_3D_YERLESIM/vendor
altında loaders/GLTFLoader.js ile utils/BufferGeometryUtils.js gerekir. Git dışı dosyalardır.
Seçenek verilmezse beş standart kartlı sürüm üretilir.

- R8 · 14 kaynaktan 9'u D-205 SHA-256 ile eşleşti. Arşivdeki yükleyicinin tek göreli
  import yolu D-205 klasör yapısına uyarlandıktan sonra doğrulandı. Kaynak oturum 11444b7c4f6b4b15972cd333a5c9ce63.
  Eksik dosya ve bir bayt ilaveli sandalye ayrı ayrı çıkış 1, stdout 0 bayt.
- R9 · Gömülü 7 GLB'nin özgün SHA-256 değerleri doğrulandı. Node ile gerçek geometri ve
  taklit resim çözücü kullanılarak referans açısından 7/7 seçim, bölme arkasında 0/8 yanlış seçim.
  Tarayıcı ve CI sonuçları aday SHA üzerinden ayrıca izlenir.
- Windows'taki dört özel karaktere ve layout.js sürümüne erişim eksik. T-01–05 standarttır.
  M-01 ve M-02 statik model denemeleridir. Gerçek rol kabulü BLOCKED · #65.

| GLB | Adet | Konum veya örnek görev |
|---|---:|---|
| 0.glb | 43 | 24 çalışma, 18 cam oda, 1 resepsiyon |
| 0 (1).glb | 24 | Dört çalışma adasında 8 + 8 + 4 + 4 masa |
| 0 (2).glb | 24 | Her çalışma masasında sandalyeye dönük ekran |
| 0 (3).glb | 4 | Ortadaki iki oturma grubunda karşılıklı ikişer kanepe |
| 05.glb | 25 | 9 zemin, 8 ada, 2 sehpa, 6 dolap veya tezgâh |
| AGENT_OS_CHARACTER_FEMALE_01.glb | 1 | M-01 · cam odaların yanı · x −4,31 / z 2,46 |
| AGENT_OS_CHARACTER_MALE_01.glb | 1 | M-02 · asansör yanı · x 6,48 / z 0,65 |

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

[CAPABILITY_GAP: D205_local_assets] GLB eşleme tablosu eksik. Standart rollerde renk, oturma pozu ve karar balonu kullanıldı.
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
| superagent/03_briefs/D-212_BRIEF.md | 73/85 | 1334d1946012ae1e90031dc3fdee5d346fffe17a02c785ce66382fe79826e9d5 |
| superagent/03_briefs/D-212_allowlist.json | 50/80 | 004480782ab63f5eada549aa6081daed82619cb2c585af9222fc6c98de5561aa |
| scripts/office_verifier_d212.ps1 | 113/135 | 3b4ba9d567d3d47096a193da9ad61a1c6b52c42b47fcf33a54488bf903edc0ed |
| superagent/09_visualization/isometric/index.html | 81/180 | 59cee9c7cdc8f21e7fb7f5f8fd48ca35c458cf3d09d8dc6446e9e24e8134fc00 |
| superagent/09_visualization/isometric/build.mjs | 68/110 | 2c815fc11bcf99becd5946f48868ac2ce3f9d944b18ab3c8779c71e8fc5a7824 |
| superagent/09_visualization/isometric/interior.js | 456/480 | 3e3fac68b12fbe1a8351cc794bb21096eef1c5e2254dac11afec6a53508cb724 |
| superagent/09_visualization/isometric/office.js | 249/360 | ef47ab582fc2cf2bfe7d58176794829e3502d76d70efd0c8df374fcf0c757552 |
| superagent/09_visualization/isometric/sample.js | 39/120 | 94ab57ce21885130ca6c74f3c0595ced97ec7e1c93eae6dbac3e2c929eca8b6d |
| superagent/04_docs_memory_context/qa_reports/D-212.json | 16/32 | 7be84f517947e4f8c42c9e0457db63f66a4997f2847f5cab49a198b21c9294b0 |
| superagent/00_charter/DECISION_LOG.md | 286/320 | 60453c8361f9d383bc8382d776cfe2d47dedbbebfc91519f60b09a953d9c5695 |
