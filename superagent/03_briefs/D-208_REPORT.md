# D-208 · FULL_SECURE · BUILDER ölçümleri

Taban `master` · `f52b435fa5ba2833ede80a464896925cbf0abb79`
[Tasarım ön incelemesi](https://app.devin.ai/sessions/4bcb30fbd7cf414dab441a88a90bbdfb) sonrasında oturum süresi ve yeniden onay koşulları netleştirildi.

## Uygulama

OFIS_AC kayıtlı üç dinleyiciyi denetler. Yerel yardımcı anahtarı kullanıcı ACL'si altında doğrular.
30 saniyelik tek kullanımlık HMAC bileti URL parçasıyla aktarılır. Konsol parçayı silip Control'e JSON POST yapar.
Control tam Host ve Origin arar. Yanıtlar önbelleğe alınmaz. Oturum modül belleğinde 30 dakika yaşar.
İşlem gövdesine ve oturuma bağlı onay 60 saniye geçerlidir. Yeni işlem önceki onayın yerini alır.
Arayüz değişim sayacı, eski kartları ve geç dönen gate sonuçlarını geçersiz kılar. Commit kendi gate denetimini de yapar.
Seçim Bridge satırından kararı alır. Kimliksiz health ve status, hayali karar veya olay üretmez.

Sohbet yazmalarında Control, seçili görevin güncel kararını hem onay isterken hem de onayı işlerken denetler.
Görevsiz sohbette komuttaki karar önceliklidir. C48–C50 düzenlenen kararı, yeniden atamayı ve açık kararı sınar.

## Linux ölçümleri

| Kontrol | Sonuç |
|---|---|
| office_pairing --self-test | 24/24, sekiz eşzamanlı tüketimde bir kazanan, süre, yeniden başlatma modeli, kapasite, tekrar |
| office_control --self-test | 52/52, loopback HTTP, yanlış Host ve Origin, boş ve bozuk kimlik, değişen işlem, tek onay, gate DENY/ALLOW |
| office_chat --self-test ve CORS | 31/31 ve 7/7 |
| ofis_servis --self-test | 40/40, S31 gerçek üç servisin logunda tam anahtar ve maskeli önek kontrolü |
| office_binding_check | 76/76, 15 kontrol ve sıfır hata |
| Node office3d_harness | 44/44, görev, karar, işlem, eski kart tıklaması ve gecikmiş gate yanıtı |
| D-205 statik sunucu | 2 geçti, 8901 yerel varlıkları gerektiren test atlandı |
| ci_verify.sh ilk koşu | Tek hata commit öncesi çalışma ağacındaki 14 yol. Son SHA için GitHub Actions sonuçları esas alınır. |

## Windows · ayrı test kısayolu

Test dizini D208-929bbbed. Ürün kaynakları test paketine alındı. Yalnız test kopyasında portlar
18765, 18767 ve 18899 olarak uyarlandı. Bridge için geçici Origin, Viewer için port argümanı,
başlatıcı için ortam denetimi ve sayfada gerçek DOM olaylarını çalıştıran geçici ölçüm kodu kullanıldı.
Kısayol OFIS_AC_TEST.lnk, ayrı LOCALAPPDATA, PID dosyası, log dizini ve AGENT_OS_OFFICE_STREAM kullandı.
İlk denemede PowerShell alt süreçleri de bekledi ve zaman aşımına uğradı. Sonraki koşular yalnız başlatıcıyı bekledi.
İlk adayda 13/13 geçti. İki sohbet düzeltmesi sonrası ca92dd4 kaynaklarıyla aşağıdaki 15 kontrol tekrar ölçüldü.

| Tarayıcı ve servis kontrolü | Soğuk | Sıcak |
|---|---|---|
| Toplam ve kısayol çıkışı | 15/15, 0 | 15/15, 0 |
| Konsol, Bridge, elle yapıştırma | çevrimiçi, otomatik | çevrimiçi, otomatik |
| Parça ve sorgu temiz, parola alanı yok, iki Web Storage alanı boş | evet | evet |
| Görev listesi ISOLATED-A, pano ISOLATED-B | D-208, D-205 | D-208, D-205 |
| Boş kararla health ve status | HTTP 200, exit 0 | HTTP 200, exit 0 |
| Görev, karar, işlem değişiminde eski kart kalktı, commit kilitli | 3/3 | 3/3 |
| Seçili görev A ile D-205 için gate | reddedildi | reddedildi |
| Görev seçilmeden alanda D-205, komutta D-208 | D-208 onayı istendi | D-208 onayı istendi |
| Test günlüğü satırı ve pano değişim sayacı | 2, aynı | 2, aynı |

Sıcak açılışta üç servis PID'si korundu. Üç test logunda hassas değer deseni veya traceback saptanmadı.
Test servisleri kapandı ve portları boşaldı. MAIN dalı, HEAD ve üç canlı PID ilk ölçümle eşleşti.
MAIN günlük SHA256 `190bfa64f7d52b5eb4de880415e943f97f29f86cb89486d9d0740c3513392f47`.

## TRAP ve açık kontroller

T1–T6 izin listesi ve rol ayrımı. T7–T11 ayrı test günlüğü, sunucu onayı ve regresyonlar.
T12–T16 stdlib, yerel varlıklar, sabit niyetler, anahtar ve bilet içermeyen test çıktıları.
[CAPABILITY_GAP: gerçek_kısayol] Masaüstü OFIS_AC ve sabit portlar için canlı servis kesintisi operatör onayı bekliyor.
[CAPABILITY_GAP: bağımsız_inceleme] İnsan veya Claude raporu, inceleme kaydı ve karar kapanışı bekleniyor.
İlk adayın GitHub Ubuntu ve Windows işleri geçti. Karar kapısı kapanış ve inceleme kaydını bekliyor. BUILDER yerel rol kapısı ve bağımsız denetim çalıştırmadı, verify kaydı yazmadı.

## Dosya envanteri

Raporun kendi özeti Git ağacında. Diğer 15 dosyanın SHA256 değerleri Git içeriği üzerinden ölçüldü.

| Yol | Satır | SHA256 |
|---|---:|---|
| superagent/03_briefs/D-208_BRIEF.md | 81 | 71ad3cc1c5c33a130d85959ad36a946ceab6d3a838a2cd4973025e58f3ea9313 |
| superagent/03_briefs/D-208_allowlist.json | 74 | b52aa60800ed8c14c711cad0df5ce9baa43ae26f3ad8c6c8c5a0f1ae9b3a9b05 |
| scripts/office_verifier_d208.ps1 | 113 | c1e8182b8ee4d18189de6eb45c72b06f1f1ec0c9dcdc6728e973df5416d3868b |
| tools/office_pairing.py | 143 | 632f66216ce7a713ed5323488fb22d924277fe8f3d3d6cd4906b41035f6cb5a4 |
| tools/office_control.py | 509 | fc14f7859be220b6e6316d835ae91e05fd11b9187b734c62565a07cec914d47d |
| scripts/ofis_ac.ps1 | 91 | bcaea5580b23523a694b31264b46035781a54d4926ecf4bda8a1c9fb88962eb0 |
| scripts/ofis_servis.py | 744 | 215aa190be79eb1408b12fc91fb6bb724edaa58789ebb7d0355f29f781e4484d |
| scripts/ofis_bootstrap.ps1 | 75 | f6e05df049c1f39a7f1959bafe46e1f3cf452d30a3a048ca9ebe4a56f3b97c20 |
| scripts/ofis_doktor.ps1 | 30 | 981eeffdcc9f6430aea3b78224536792069acda5d0b8d34b6c9f99fbf3338d87 |
| office3d/office3d_console.js | 316 | 701e578fa13f7c53d012ef837bf85e01aef1b3b4ab92a7b13bfe00cdb599e184 |
| office3d/office3d_chat.js | 124 | edb97aa973e7309760cd27233c152ee1e6a6c666f66ae23a6cf30053883a662c |
| office3d/office3d.js | 292 | 6898f0a5a0e1f4b506d671df8e53f60e534c91758c6da955a0698f5f43ed2b67 |
| office3d/index.html | 61 | bc69cd1032007325b52484e637513281306f4f0ac3dcd1f4a5794657f347412c |
| scripts/office3d_harness.mjs | 218 | 31e8513a1123f3797974ca9210005ea2f8385ef3cd10aa2b3d3ff15ffde7d5a5 |
| superagent/04_docs_memory_context/qa_reports/D-208.json | 16 | a160e6ffec3327e9d4e524465c02cb8eb8c50c2442409b4ec7d6ac33ab24e953 |
