# D-209 · Pilot hazırlık ölçümü

Kaynak master `2389c5840c2686fba73a8804af489a67bc722ebb`. Yalıtılmış Linux çalışma alanı, 15 Aralık 2026.
Uygulama taslağı bellekte yüklendi. Gerçek Builder oturumları 0. Uçtan uca kabul açık.

## Ofisten erişim

| Kaynak | Gözlem |
|---|---|
| office3d/office3d_console.js 113–156 | Sunucunun niyetleri, POST ve görev onayı |
| tools/office_control.py 18–27, 88, 166–201 | Dokuz niyet ve sabit dispatcher komutu |
| tools/office_dispatch.py 50–88 | Doğrulayıcı, commit kapısı, denetim ve journal |
| tools/agent_runner.py 102–149 | Sohbet, mock ve hata durumunda mock yanıt |
| tools/agent_loop.py 37–61 | Kilo dışarıdan cevap okur, Respan sohbet çağrısı yapar |
| tools/fleet.py 255–278 | Çalışma alanı tanımı ve örnek koordinatör |
| tools/office_stream.py 53–64, 134–158 | JSONL append ve durum türetme |

VM'de Devin, Claude, Kilo, Codex, Copilot CLI bulunamadı. Kayıtlı sır listesi boş, DEVIN_API_KEY tanımlı değil.
Bu sohbetin alt oturum aracı Control sürecine açık değil. Windows bilgisayarındaki yetkiler ölçülmedi.
Tek bağlantı adayı [Devin v3 oluşturma](https://docs.devin.ai/api-reference/v3/sessions/post-organizations-sessions).
Kendi oturumunu [okumak](https://docs.devin.ai/api-reference/v3/sessions/get-organizations-session) için oluşturucu hesap yeterlidir.
Sunucu için DEVIN_ORG_ID ile UseDevinSessions yetkili DEVIN_API_KEY gerekir. Değerler UI veya journal'a girmez.
Ek harcama engelinin sağlayıcıda açık olduğunu operatör doğrulamalı. AGENT_OS_PILOT_QUOTA_ONLY=confirmed yalnız bu beyanı taşır.
Oturum sınırı 1 ACU seçildi. Bu sınır ücret garantisi vermez. Testte sağlayıcıya dış istek 0.
Pilot yalnız AGENT_OS_OFFICE_STREAM repo altında ayrı .d209- ile başlayan doğrudan alt klasörde pilot.jsonl mutlak yoluna ayarlıysa sunulur.
Kontrol ve Bridge aynı ayrı günlüğü kullanır. Eşleştirilmiş konsolda “D-205 dosyalarını çıkar” düğmesi ve görev onayı.
İşçi isteğinde ayrı VM, kaydedilen SHA ile detached worktree, iki Git blob kimliği ve yapılandırılmış çıktı istenir.
İşçi alanında gerçek checkout henüz gözlenmedi. Karşılaştırıcı özgün commit nesnelerini okur.
Tekillik aynı pilot dizininde kalıcı görev rezervasyonuna dayanır. Kesintide yeniden gönderim ikinci oturum açmaz.
Control kapanırsa arka plan sorgusu otomatik sürmez. Belirsiz oluşturma ve eksik teslim operatör incelemesi gerektirir.

## Ölçümler

Tüm satırlarda kaynak yukarıdaki SHA. Başarı ve bozuk teslimde sağlayıcı yanıtı test verisi.
Test kimliği hiçbir gerçek oturumla ilişkilendirilmedi. Doğrulayıcı kaynak olarak D-205_REPORT.md 49–52 ve serve.py 26–49 kullanır.

| Görev | Tür | Durum | Sonuç |
|---|---|---|---|
| D205-OK | Sözleşme | WAITING_DECISION | verified, 14/14 |
| D205-BAD | Sözleşme | ON_HOLD | document_line_mismatch, 52 yerine 53 |
| D205-BLOB | Sözleşme | ON_HOLD | source_blob_mismatch |
| D205-SESSION | Sözleşme | ON_HOLD | session_mismatch |
| D205-ACCESS | Erişimsiz | ON_HOLD | api_unavailable |
| D205-HTTP | Geçici localhost HTTP, /pair → /intent → /pilot | ON_HOLD | api_unavailable |

- Python pilot testleri 11/11, çıkış 0. Altı eşzamanlı gönderimde tek test çağrısı, zaman aşımında ON_HOLD.
- Node v24.22.1, yerel Three stub ile konsol harness 48/48, çıkış 0. UI bağlantı denetimi 15 kontrol, 0 hata.
- Önce ve sonra izole kök günlüğü SHA256 6d196e4addbca732bd8f1461f77daec3675d05fece76d5720baefe4e780b4f4c.
- Canlı Windows kabulü, gerçek harici oturum, aday commit, PR ve CI ölçümleri bekliyor. Bağımsız review YAPILMADI.
- TRAP T1–T16. Yalnız izin listesi kapsamında taslak, QA 32/40. Commit/verify/denetim yapılmadı.
- Kontrolün standart niyet testi dokuz türü ve şemayı denetler. Pilot yalnız ayrı günlük ve eşleştirilmiş oturumda görünür.

## PR #62 · Düzeltmeler

96968774369d4d40f54f81b6c151a2229047d5db üzerinden iki yeni izin, tools/office_bridge.py ve .gitignore.
İlk taslak ölçümleri yukarıda. Son yerel testlerde kaynak verisi 4290986 üzerinden okundu.

- R8. HTTP üzerinden Bridge'in beş rotasında eski ve yeni kartların özel verileri gizli.
  Pano, bekleyenler ve normal olay korundu. Control eşleştirmeyle tam kart, oturumsuz 401, yalnız token ile 403.
- R9. Yerel kapsam ölçümünde kök pilot günlüğü ve geçerli görev rezervasyonları atlandı.
  Aynı dizinde other.py, other.claim, hatalı adlar, alt dizindeki günlük ve kaynak değişiklikleri görüldü.
- Geçersiz klasör adı iki Git harf ayarında da görünür. core.ignorecase=true altında yalnız
  harf büyüklüğünde ayrışan dosya adları aynı kurala uyar. Kapsam denetimi bu Git ayarını kullanır.
- R10. WAITING_DECISION ve kesin ret sonrasında otomatik kimlik yenilendi. Bekleyen veya elle
  belirtilen kimlik tekrarda korundu. Altı eşzamanlı istek tek test sağlayıcısı çağrısı üretti.
- Beş belirsiz sonuçta otomatik kimlik korundu. Pilot 14/14, konsol 58/58, bağlantılar 15/15.
  Bridge self-test çıkış 0. Gerçek pilot ON_HOLD.
- R06 için mevcut POST çağrı biçimi korundu. Bağlantı denetleyicisi self-test 76/76.
- TRAP T1–T16. Önceki Claude raporu yalnız 6364087 için. Yeni fark için bağımsız review YAPILMADI.
  CI ve operatörün yeni inceleme kaydı bekleniyor. Control yeniden başlatma riski sürüyor.

## Düzeltme sonrası içerik özeti

Raporun kendi özeti hariç UTF-8 LF ölçümü.

| Yol | Satır / sınır | SHA256 |
|---|---|---|
| .gitignore | 52 / 60 | 27ae05167198ec0cc9bb32b26f3927ceb4d421f0536bc04d2aaf45f069c4b00a |
| office3d/office3d_console.js | 408 / 430 | 98e010f019fead16634984e3a056f84482268f66439e563f21c5324df8aa2afc |
| scripts/office3d_harness.mjs | 284 / 285 | c97c87e0563220ae5c9361c4c45fab2315ddbf0ed7f5f758e99e9594857d4d07 |
| scripts/office_verifier_d209.ps1 | 113 / 125 | a5a8d4286941943e590acc2dfda6c1a26c9f5e47905eb6ea5c98537cc75b8ee2 |
| superagent/03_briefs/D-209_BRIEF.md | 82 / 90 | 5f32544921660f3d0aaff7396b04c6c76e9c116bc59f5a3c40699f4ee51062e3 |
| superagent/03_briefs/D-209_allowlist.json | 67 / 85 | 3d241bbe348eecd5c4755a2aca29833f723847938694c4c101bcfde5fb9a3357 |
| superagent/04_docs_memory_context/qa_reports/D-209.json | 16 / 32 | a78cca73e7b3c3071152ac5532933cdc5fdfdea0988940d8bcf73f6e40718e7f |
| tools/d205_evidence.py | 99 / 160 | 9b4e19aa47820fb94bac18997d1733a31cd960a1c0a4d4f0bae6f56ccd5104f4 |
| tools/office_bridge.py | 277 / 300 | 091f62e389ae530efa86182d75be10991d04d17682ba6b47d8b12194582e0a1a |
| tools/office_control.py | 545 / 570 | e700afcff8c8f0c879a3cfe9dfbba52d6e45ce9f4d318745f225fe606bf35552 |
| tools/office_pilot.py | 191 / 390 | 71552bd51b0445662e850443dd642a72511001a84406821a6aacfebdfc651a4d |
| tools/test_office_pilot.py | 282 / 300 | 83e70f3bcbffb5c41274c188718dabc2e35f04225194e7caf0c2e29a6d6f89e4 |
