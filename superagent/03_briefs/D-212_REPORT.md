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

## Yerel kanıt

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
| superagent/03_briefs/D-212_BRIEF.md | 66/85 | fb94e7fa896d355aa52e6731e51b71ea0e65c1c7c761094b2467580644d031df |
| superagent/03_briefs/D-212_allowlist.json | 50/80 | 004480782ab63f5eada549aa6081daed82619cb2c585af9222fc6c98de5561aa |
| scripts/office_verifier_d212.ps1 | 113/135 | 3b4ba9d567d3d47096a193da9ad61a1c6b52c42b47fcf33a54488bf903edc0ed |
| superagent/09_visualization/isometric/index.html | 81/180 | 8c7d223b226f605a3f774a0b6bc7b95c36b9f17516b4ef7d69cc1753624abc3a |
| superagent/09_visualization/isometric/build.mjs | 31/110 | aa4e48031dcda742e009f79eaba1526664fb13991df38e0070d635a5f4fd301f |
| superagent/09_visualization/isometric/interior.js | 395/480 | 70ee153d2825e60b4bfda05787c8a959962d40ca1b6e3c24fb068c7fe3a7eced |
| superagent/09_visualization/isometric/office.js | 227/360 | 21460b77f4de477e3b937e8b804f690a5e84adb4437030d499d0041f5339926e |
| superagent/09_visualization/isometric/sample.js | 39/120 | 4db02b80f9eaea1baa5941f64331e0cabe6c8d9afc707c0ade7ed4039513b8a4 |
| superagent/04_docs_memory_context/qa_reports/D-212.json | 16/32 | 7dfc142b506e302cf50f9d84d65091282ed1812e2885c9c0cbb79c9ba6b2735a |
| superagent/00_charter/DECISION_LOG.md | 286/320 | 60453c8361f9d383bc8382d776cfe2d47dedbbebfc91519f60b09a953d9c5695 |
