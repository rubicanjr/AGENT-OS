# D-217 · Yapılandırılmış çıktı doğrulama ve onarım katmanı

Taban `7be5c7997937bdf0a951de165100ff7200484a91`; dal `d-217-structured-output`.

## Ölçüm ve tanı

Mevcut `tools/verification.py` tamamlanma sözleşmesini, `tools/office_pilot.py` göreve özel alanları denetliyordu.
`tools/agent_runner.py` canlı yanıtta yalnız `message.content` okuyor; `finish_reason` kayboluyordu.
Bu karar yeniden kullanılabilir dört katmanlı doğrulama ekler: zarf, JSON, şema ve iş/istek kuralları.
Runner yalnız açık `output_contract.schema` varsa uygular; sözleşmesiz eski davranış korunur.

## Yerel self-test kanıtı (BUILDER ölçümü; PASS ilanı değil)

- `python tools/structured_output.py --self-test` -> exit 0, `[OK]` 28/28 (20 Aralık delta sonrası).
- `python tools/test_agent_runner.py --self-test` -> exit 0, `[OK]` 22/22.
- `python -m py_compile tools/structured_output.py tools/agent_runner.py tools/test_agent_runner.py` -> exit 0.
- `python scripts/verifier_copy_check.py` -> exit 0, `COPY_CHECK PASS`, `esit_kopya=41`.
- `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/office_verifier_d217.ps1 -DryRun -BaseRef origin/master` -> exit 0, `DRYRUN PASS`, checks 13. Bu yalnız yerel BUILDER ölçümüdür; verify kaydı yazılmadı.
- `review_precheck` yerel zincirde zaman aşımına takıldı; bu kararla ilgisi ölçülmedi, CI windows işi ayrıca çalıştırır.

## Davranış kanıtı

- finish_reason `length/max_tokens` layer0 fallback, `refusal/content_filter` ve boş içerik layer0 reject üretir.
- Bozuk JSON layer1; eksik alan, yanlış tip, enum, ek alan ve iç içe `items` hatası layer2 üretir.
- İş kuralı layer3, isteğe özgü doğrulayıcı layer4 olarak ayrılır. Hata metni `loc/type/msg` içerir, URL içermez.
- Runner ilk geçersiz canlı yanıtı kısa hata ayrıntısıyla bir kez onarır; ikinci başarısızlıkta deterministik fallback döner.
- Fallback metni ham model çıktısını içermez. Guardrail bloklanırsa validation value history/result içinde None yapılır; yalnız şema hataları kalır.
- Taşıma taklit edildi; gerçek ağ çağrısı yapılmadı.

## 19 Aralık 2026 · güvenlik düzeltmesi (TDD)

3008ec4 üzerinde yerel testte dört açık bulundu; önce regresyon testleri yazıldı ve FAIL gözlendi (5 + 2), sonra düzeltildi.
- NaN/Infinity: `parse_constant` ile `json_nonfinite`; programatik float için `number` tipi sonlu olmayanı reddeder (R6a/R6b/R6e).
- Taşan sayı: `1e400` tipsiz alanda `inf` oluyordu; `parse_float` ile şemadan bağımsız `json_nonfinite` (R6g, d98e975 sonrası).
- Yinelenen alan: `object_pairs_hook` ile `json_duplicate`; son değer sessizce kabul edilmez (R6c).
- Ham değer sızıntısı: enum mesajı değeri, `additional` konumu ve duplicate mesajı model anahtar adını taşımaz (R6d/R6f, runner R12 işaretçiyle onarım isteği/fallback/history/result).
- Bozuk `output_contract` (schema obje değil) artık doğrulamayı sessizce kapatmaz; layer2 `schema_type` reject + fallback (R11).
- Fallback'te validation `value` None yapılır.
- Brief/kod farkı: brief R6 tek onarım der; kod paket `max_attempts=3` ile iki onarıma izin veriyordu. Tavan 2 toplam çağrıya indirildi (R9 artık 3 isteyen pakette 2 çağrı ölçer).
- Brief satır 18 hata mesajında iki karşılaştırılan değeri ister; operatörün 19 Aralık talimatı ham model değerini yasaklar. Enum/şema mesajı değeri taşımaz; çağıranın verdiği iş kuralı metni (R4a) korunur. Operatör onayı gerekir.
- Runner düzeyinde ayrı testler: sağlayıcı reddi ve kesik yanıt onarımsız tek çağrı (R13), hak tükenmesi (R9), onarım sırasında taşıma hatası infra_fail ve ham değer yok (R14).
- `semantic`/`validators` istisna metni 20 Aralık deltasında kapatıldı (aşağıda D-2).

## 20 Aralık 2026 · bağımsız inceleme deltası (`1e3c2a5` → bu commit)

DeepSeek incelemesi (YÜKSEK 1, ORTA 3, DÜŞÜK 3) allowlist içindeki bulgular için uygulandı; yalnız `tools/structured_output.py` ve `scripts/ci_regression.txt` değişti.
- O-2: derin iç içe JSON `RecursionError` artık yakalanır → layer1 `json_depth`, onarımsız fallback (R7a; 3000 seviye ölçüldü).
- O-3: zarf allowlist'e çevrildi: yalnız `stop/eos/end_turn/stop_sequence` tamam; eksik/bilinmeyen `finish_reason` layer0 fallback (R7b). Doğrudan API varsayılanı `"stop"`; runner sağlayıcı değerini taşır.
- D-2: `semantic_error`/`request_error` mesajı yalnız istisna tipini taşır (R7c işaretçiyle).
- Satır payı için yalnız biçimsel sıkıştırma: fonksiyonlar arası çift boş satır teke indirildi. Regresyon tabanı 25 → 28.
- Açık (allowlist dışı, ayrı karar): Y-1 review kaydı provenance'ı ve O-1 korunan yol listesi (`scripts/ci_gate.py`, `scripts/ci_protected_paths.txt`), D-3 workflow (`verify.yml`). Y-1 D-217 diff'inden doğmaz; D-218 `reviewer_provenance` açığıyla aynıdır. D-1 operatör onayı bekler.

## Sınırlar ve TRAP

Yeni paket, CDN, localStorage, token çıktısı, keyfi subprocess/path/egress yok. Journal'a yazılmadı.
`structured_output.py` JSON Schema'nın yalnız type/required/properties/items/enum/additionalProperties alt kümesini destekler.
Desteklenmeyen şema anahtarı fail-closed reject üretir. İş kuralları JSON pakette taşınamaz; embedding uygulama callable verir.
Builder commit yalnız karar dalına yapılır; verify kaydı CI'ya, bağımsız review kaydı kullanıcıya, merge operatöre aittir.

## CAPABILITY GAP

[CAPABILITY_GAP: constrained_decoding] Sunucu tarafı grammar/token masking yok.
[CAPABILITY_GAP: live_provider_validation] Gerçek sağlayıcı çağrısı ve canlı finish_reason dağılımı doğrulanmadı.
[CAPABILITY_GAP: independent_review] `1e3c2a5` için DeepSeek incelemesi var (YÜKSEK 1); delta için yeni inceleme son head SHA'ya bağlanmalı.
[CAPABILITY_GAP: declarative_business_rules] İş kuralları taşınabilir JSON DSL olarak henüz ifade edilmiyor.

## Dosyalar

Rapor kendi özetini içermez. Satır ve SHA-256 ham dosyalar üzerinden ölçüldü.

| Yol | Satır / sınır | SHA-256 |
|---|---:|---|
| superagent/03_briefs/D-217_BRIEF.md | 67/120 | 6adbfca7bc6be9db4b1bf84e908d0ff8fbf7d44e8784a3137c81f5d9c1d35591 |
| superagent/03_briefs/D-217_allowlist.json | 50/90 | 9b3956dfda29da9cfc09d4f9e0cd5098e38e37c8b17eaa993682b422e2df3be7 |
| scripts/office_verifier_d217.ps1 | 113/125 | 74accf57c96d622ee6df9b33a57aa49d0a434b9497eac9b44f2d7d1402c351de |
| tools/structured_output.py | 222/230 | add598e0e69207258f7b16fbf418dd7578bb53029a7e958c397ae317c34e3a43 |
| tools/agent_runner.py | 282/285 | fbf1e67b1473bf564f531584ce5330caea31981b2de549fe46980473c37f85d0 |
| tools/test_agent_runner.py | 164/165 | c69c1fad4abb39e4b842877e1dfbdf034ad8cc8992421ef07137f3d18753cdcf |
| scripts/ci_regression.txt | 22/30 | e344e75aae48c9ff2ecf69d177542b7522408e1d81f22234d5158327f837a47a |
| superagent/04_docs_memory_context/qa_reports/D-217.json | 16/30 | 7e12a7010580cc73d5f74e6f4c659b6c03b7a0188b9609a96da479686adb902a |

## Kapanış durumu

Bu rapor yazıldığında commit, PR, CI verify kaydı, bağımsız review ve merge yapılmamıştı.
PASS yalnız GitHub Actions `ubuntu`, `windows` ve `gate` işlerinin aynı head SHA'da yeşil olmasıyla ilan edilebilir.
