# D-213 · Günlük Ofis görünüm seçimi · Builder raporu

## Kapsam

Rubi, 16 Aralık 2026 tarihinde v1 tasarımını onayladı. Taban master ve stable
1f818426c0e1907c988c8595229ada0d32ea8f77. Ayrı dal d-213-office-view-switch.
D-212 a5e90ba149accbd902901ab3c55cba12ccab8876 iç mekânı ve kamera davranışı
yerel görüntüleyiciye uyarlandı. OFIS_AC başlangıç sayfası Klasik ile açılır.
İzometrik görünüm, D-205 özet denetimli 11 model ve üç modülü kullanır.
Klasik düğmesi ağdan bağımsız çalışır. Model veya çizim hatasında Klasik etkin kalır.

Bridge /snapshot aynı okumadan pano, karakter, kuyruk ve panel seçimini besler.
Son başarılı geçiş ile pano görevi, karar, rol ve durum karşılaştırılır. Eksik veya
çelişkili bağ panoda pasif görünür. Çoklu görevde liste açılır. Devirde eski seçim
temizlenir. Görev, görünüm ve bağlantı değişiklikleri bekleyen onayı geçersiz kılar.
Görünüm değiştirmek mevcut oturumu ve çizim döngüsünü kullanır.

D-210 e65ef020026dc733d1e36812656133101179aa3d ayrı dalda.
O sürümün izole harness sonucu 70/70, çıkış 0. İki ortak dosya 467 ve 332 satır.
D-213 sınırları 430 ve 285. #63 önce tabana girerse sınır ve davranış incelemesi
yenilenir. D-213 adayı D-210 kapanışını içermez.

## Linux · Builder ölçümleri

Node v24.22.1 ve Python 3. Aşağıdaki komutların her biri çıkış 0 verdi.

| Komut | Ölçüm |
|---|---|
| node --check (office3d içindeki her JS için ayrı) | 9/9 |
| node scripts/office3d_astar_test.mjs | 33/33 |
| node --import ./scripts/_three_register.mjs scripts/office3d_harness.mjs | 58/58 |
| node scripts/office3d_d213_test.mjs | 53/53 |
| python3 scripts/office3d_d205_test.py (kaynaklı izole kopya) | 3/3, atlanan 0 |
| python3 scripts/office_binding_check.py | 21 kontrol, 0 hata |
| python3 scripts/office_control_cors_test.py | 7 OK |
| python3 tools/test_office_pilot.py --self-test | 14/14, test sağlayıcısı |
| python3 tools/office_control.py --self-test | 52 OK |
| python3 tools/office_chat.py --self-test | 31 OK |
| python3 tools/office_dispatch.py --self-test | 29 OK |
| python3 tools/office_pairing.py --self-test | 24/24 |
| python3 tools/office_stream.py --self-test | 22 OK |
| python3 tools/office_bridge.py --self-test | 27 OK |

İlk bash scripts/ci_verify.sh çalışması çıkış 1 verdi. R24 ve kirli çalışma ağacı
başarısızdı. Klasik sahnede geçişi ve durum kümesini tekrar doğrulayan R24 düzeltildi.
Tam temiz ağaç ve bağımsız CI sonuçları PR üzerinden izlenir. Mevcut harness sahte
pano verisini ortak alıcıya aktarıyor. HTTP testi üç yeni JS yolunu da okuyor.

İzole kaynak provasında 14/14 SHA-256 doğrulandı. 14 eksiltme, 14 tek bayt bozma,
iki yarım kök, farklı hedef ve bağlantılı yol reddedildi. Kesintiden sonra eksik
dosyalar yeniden hazırlandı. Ana günlük SHA-256 önce ve sonra
6d196e4addbca732bd8f1461f77daec3675d05fece76d5720baefe4e780b4f4c.

## Ek tarayıcı kanıtı · Linux

[İlk Chrome kaydı](https://app.devin.ai/sessions/421ba50bea254216af7d8d8ed84eee35?testRecording=4fe95619-9157-412e-b90d-b57dbd4f6fd7)
commit öncesi izole kopyada gerçek Bridge, Control ve 14 doğrulanmış girdi ile alındı.
Klasik açılış, beş aktör, tek oturumda geçiş, iki BUILDER görevi, VERIFIER devri,
Bridge dururken Klasik dönüşü gözlendi. Olay 6 WIN-B17 / D-232 görevini
IN_PROGRESS durumundan WAITING_DECISION durumuna taşıdı. Erkek analist sarı halka
ve soru işareti aldı. Chat durum ve Konsol status çıkışları 0. CTRL denetim satırı
panoda pasif kaldı. Linux portları test sonunda serbestti.
Bu kayıttan sonra Klasik durum kontrolü, kimlik doğrulama, zamanlayıcı ve kaynak
temizliği güncellendi. Son adayın testleri ayrıca PR ile ilişkilendirilir.

## TRAP ve açık ölçümler

- T1–T6 · 17 Builder yolu, QA 5/3/0, ölçülmüş dosya sınırları. Devin kendi dalına
  aday commit atar. Bağımsız verify kaydı ve operatör kapanışı yazılmadı.
- T7–T11 · Ayrı test günlüğü, mevcut Control yolu, korunan regresyonlar ve içeriden ölçüm.
- T12–T15 · Git dışı özel modeller, yerel bağımlılıklar ve bellekteki oturum kullanıldı.
- T16 · İlk Linux eşleştirme denemesinde erişilebilirlik aracı tek kullanımlık test
  biletini araç çıktısına yansıttı. Kullanılmadan süresi doldu. Sonraki açılışta
  kayıt öncesi URL temizliği yalnız mantıksal sonuç ile kontrol edildi.
- [CAPABILITY_GAP: windows] W01–W15 tamamı NOT_RUN. Windows 11 masaüstü,
  OFIS_AC_TEST kısayolu ve özel arşivle kabul açık. CI Windows ölçümü ayrı.
- [CAPABILITY_GAP: review] Korunan aday yolları için insan veya Claude incelemesi
  ve operatörün üç kapanış kaydı bekleniyor. Tasarım PASS kararı aday kabulü vermez.
- Canlı kurulum, merge ve gerçek Builder pilotu yapılmadı.

## Aday düzeltmeleri

17 Aralık · Rubi'nin isteğiyle İzometrik görünümde yalnız özgün karakter modelleri
kullanılıyor. 1a6eae7 ile yeni sahneyi Node 24 ve Three.js ile karşılaştırdım.
Yerel 11 GLB'nin geometrisi gerçek, tuval ve doku çözümü testte taklit edildi.
Kodla oluşturulan figür sayısı 19'dan 0'a indi. Beş rol ve bir misafir yine birer
kez yerleşti. D-213 53/53, harness 58/58 ve A* 33/33. Önceki tarayıcı ve Windows
kanıtları önceki adaya ait. Yeni adayın masaüstü ve bağımsız incelemesi açık.

İlk aday ab5852b için Windows CI pilot testi başarısızdı. Commit öncesi pilot testi
tabanı okumuştu. Git kanıtı, 47 ve 49. satırdaki eşlemelere bağlıdır. Yeni modül
satırı bu iki satırı kaydırdı. 561a521 sürümünde eşlemeler tekrar 47 ve 49. satırda.
Git içeriğinden 14 kaynak ve 14/14 pilot deneyi doğrulandı.
Aynı kimlikle tekrar deneme, onaylı geçişte alıcı role devir, menüden vazgeçince
seçimi koruma ve Klasik sahnede engel kontrolü eklendi. Three.js ışın testi üç
durumda doğru karakteri veya boş sonucu verdi. Bridge B23 sözleşmesine göre
eksik günlük işlem engelidir. İlk işlem için sağlıklı boş günlük kullanılabilir.

## Dosya ölçümleri

Raporun kendi SHA-256 değeri ve satır sayısı adayın Git içeriğinden ölçülür.

| Yol | Satır | Sınır | SHA-256 |
|---|---:|---:|---|
| office3d/index.html | 78 | 80 | c37eeb31ca8d0f2c69806494f44802e15a932c379226909374b22c0adead10f2 |
| office3d/office3d.js | 314 | 315 | f0f036675b5c876cb62eb37bccd6ec270d4fb9a9c9c223b5fd1d59670158ea2d |
| office3d/office3d_console.js | 427 | 430 | 6a9b391f5e7a772a1fc597b647e01c81a7ec4c50b2daf5e04178fe015f7dca58 |
| office3d/office3d_chat.js | 140 | 150 | 5f425530e29a46d6612248a189a1d4de348e0dcf0402a310f11f63a42e783a8e |
| office3d/serve.py | 125 | 160 | 1b2a76cb083576e05fa4ef402a6a18b5174f7b77545f182595ef8d432d236cec |
| office3d/office3d_interior.js | 355 | 520 | 5768722018475053f490783cc3c840fb57213f7c126a0e4eaabafce2bce1e01e |
| office3d/office3d_isometric.js | 189 | 360 | d08aa08ebc28fbbe912cf64f7f227bd6d2ebb5df5421107d3d7fdf88f87c378a |
| office3d/office3d_tasks.js | 205 | 260 | 57eaa776305b2f9f85ce5c7ce05852661e7089ef61c7bbefb900751f921191e0 |
| scripts/office3d_d205_test.py | 136 | 200 | 042ad96564d30092f711c8fbe7fc6a75e96439b079f60b296cd40b1acc935e57 |
| scripts/office3d_harness.mjs | 284 | 285 | 0b28e58876d10e299f34e8cb1287d244e8f5989df15a7af6ecfe84ec7d5ebfd5 |
| scripts/office3d_d213_test.mjs | 265 | 320 | 0c1645a9208731c8aac669e7644bb9e324c2c9edaf763b64ef586e7f6e576300 |
| scripts/office3d_d213_assets.py | 154 | 230 | 0e12b8817e11ab06aca8902b2112edbd30e7d6582fd0bf44b22bd16cb2876d43 |
| superagent/03_briefs/D-213_BRIEF.md | 136 | 200 | 2e60905f9356e75d4b041ef892df8a95ba620e2940f358210a8387d6442565f4 |
| superagent/03_briefs/D-213_allowlist.json | 86 | 140 | 2175eed4bf88fe5b3340b4413e546c32d7527da907cf0ec0d69c98f1603fc950 |
| scripts/office_verifier_d213.ps1 | 113 | 135 | 3ac513f770595dc3bbf157ca170768dfdb4942905fd93afce2cb0f77420d696b |
| superagent/04_docs_memory_context/qa_reports/D-213.json | 16 | 32 | bca0decdb8cf636311a7462769bac7c2a011829b8f5bdc47ce8f5d8162f63970 |

## 19 Aralık 2026 · Güncel master ile uyarlama (Codex)

Taban `7be5c7997937bdf0a951de165100ff7200484a91`. Konsol çakışması iki davranış korunarak giderildi. Güncel olmayan veya çelişkili panoda pilot kapanış düğmesi gizlenir ve kapanış isteği gönderilmez. Önceki tablolar eski adayın ölçümleridir.

- `node scripts/office3d_d213_test.mjs`: 57/57 (dört yeni kontrol). Birleşim tek başına eski pano kontrolünde başarısızdı. Düzeltme sonrası dört kontrol de geçti.
- `node --import ./scripts/_three_register.mjs scripts/office3d_harness.mjs`: 70/70. D-209 ve D-210 kontrolleri dahil.
- `node scripts/office3d_astar_test.mjs`: 33/33. `python3 -B scripts/office3d_d205_test.py`: 2 başarılı, özel 8901 arşiv testi atlandı.
- D-212 standart derlemesi bu Konsol ile iki kez aynı baytları verdi. Sekiz gömülü modül sözdizimi kontrolünü geçti. Tarayıcı ve varsayılan portlar ile W01–W15 bu uyarlamada çalıştırılmadı.
- Konsol 487/490, test düzeneği 332/335, D-213 test dosyası 290/320. Operatörün satır sınırı kararı karar günlüğünde. Aday bağımsız incelemesi bekleniyor.

## 19 Aralık 2026 · Windows Sandbox kabulü (aday bc91db4)

Ortam: Windows Sandbox (Windows NT 10.0.26100, izole ağ ve masaüstü), Python 3.11.9 ve Git eşlenmiş klasörden salt okunur.
Test klonu `bc91db4` (GitHub, tam checkout) sandbox içine kopyalandı; model arşivi salt okunur eşlendi.
Sandbox içinde varsayılan 8765/8767/8899 portları boştu. Test kısayolu `OFIS_AC_TEST.lnk` sandbox masaüstünde,
hedef `scripts\ofis_ac.ps1`; ana makinedeki `OFIS_AC.lnk` ve kullanıcı servisleri değişmedi (PID ve son yazma ölçüldü).
Güncelleme adımı (`ofis_guncelle`) private repo kimliği olmadığından fetch'te başarısız oldu; ofis tasarım gereği devam etti.
Tarayıcı vakaları ana makinedeki Chrome 158 klasörü salt okunur eşlenerek headless + DevTools protokolüyle (yalnız stdlib) koşuldu; bilet ve token yazdırılmadı. W08–W10 için test klonu içinde ayrı bir günlük (`_kabul_journal.jsonl`) kullanıldı; gerçek günlüğe yazılmadı. Konsol hatası tüm tarayıcı koşularında 0.

| W | Sonuç | Gözlenen |
|---|---|---|
| W01 | PASS | Başlatıcı exit 0 (32 sn); 3/3 servis; health 200/200/200. Headless Chrome (CDP) ile bilet URL'si açıldı: hash temizlendi, Klasik seçili, rozet `BRIDGE ONLINE`, tek canvas, konsol hatası 0. |
| W02 | KISMİ | İkinci açılış exit 0; üç PID aynı. İkinci sayfa ve İzometrik seçimi ölçülmedi. |
| W03 | KISMİ | Tam arşivden `--prepare` exit 0, hedefte doğrulama. Arşiv kökü ve tarihli yedek varyantları NOT_RUN. |
| W04 | KISMİ | Tek bayt bozulmada `complete=False`, geri alınınca `True`. 28 denemenin tamamı ve tarayıcı etkisi ölçülmedi. |
| W12 | KISMİ | Bridge kesikken viewer 200, control 200, bridge yok. Arayüzdeki "Güncel değil" ve kurtarma ölçülmedi. |
| W15 | KISMİ | Kapanış sonrası üç port boş; aday SHA sabit. |
| W05 | PASS | İzometrik tıklanıp hemen Klasik seçildi; 10 sn sonra Klasik etkin, İzometrik pasif (geç sonuç ezmedi). |
| W06 | KISMİ | İzometrik etkin, "Kamerayı sıfırla" görünür, ipucu metni doğru, konsol hatası 0. 11 GLB, kadraj ve referans görüntü ölçülmedi. |
| W14 | KISMİ | 10/10 döngüde tek tıkla Klasik geri geldi; canvas sayısı sabit 1; konsol hatası 0. Çizim döngüsü ve sorgu sayısı ölçülmedi. |
| W08 | KISMİ | Sentetik test günlüğünde WIN-B17 `IN_PROGRESS → WAITING_DECISION`: pano sütunu değişti, onay kuyruğunda göründü; WIN-V41 sabit. Halka rengi, karar balonu ve Chat/Konsol yanıtı ölçülmedi. |
| W09 | KISMİ | WIN-B30 beş durumda: pano sütunu her adımda doğru; onay kuyruğu yalnız WAITING_DECISION'da. Karakter halkası ölçülmedi. |
| W10 | KISMİ | Panodan WIN-B17 seçildi; yeni görev (WIN-B29) eklenince seçim korundu; Konsol görev seçicisi WIN-B17. Karakterden seçim ve görev devri ölçülmedi. |
| W07, W11, W13 | NOT_RUN | 3B karakter tıklaması, çelişki/bozuk olay senaryoları ve onay akışı bu koşuda kurulmadı. |

Koşucu `accept.ps1` ve ham kayıt `accept.jsonl` repo dışı geçici alanda; bu tablo onların özetidir. Bu kabul operatör gözlemi yerine geçmez.

## 20 Aralık 2026 · DeepSeek inceleme bulgularına yanıt (982303d incelemesi, Y0/O5/D4)

| Bulgu | Karar | Kanıt |
|---|---|---|
| O-1 yeni testler CI'da koşmuyor | AÇIK, ayrı karar | Düzeltme `scripts/ci_verify.sh` (D-213 allowlist dışı, donmuş) gerektirir. Kapsam genişletilmedi. [CAPABILITY_GAP: d213_tests_ci_disi] |
| O-2 kapanış satırı biçimi | Değişiklik yok | Gate `| **D-213** |` dışını kabul etmiyor (fail-closed, doğru). Kapanış satırı operatör tarafından tam biçimde eklenir. Satır şeması denetimi `ci_gate.py` (donmuş) için ayrı karar. |
| O-3 `provider_verified: true` sabit | Reddedildi | Gövde yalnız `office3d/office3d_console.js:104` onayından ("kesin sağlayıcı kaydını doğruladınız mı?") sonra gönderilir; değer açık operatör onayına bağlı. |
| O-4 `--source` serbest yol | Reddedildi (risk yok) | `scripts/office3d_d213_assets.py:106` yalnız envanterdeki SHA256 ile eşleşen dosyayı kopyalar; kaynak seçimi hedef içeriği değiştiremez. Yazma yalnız test klonu. |
| O-5 kısmi kabul | Kabul edildi | [CAPABILITY_GAP: d213_w07_w11_w13] W07, W11, W13 NOT_RUN; KISMİ satırlar operatör kabulüne bağlı. |
