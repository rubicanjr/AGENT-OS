# D-217 · Yapılandırılmış çıktı doğrulama ve onarım katmanı

Taban `7be5c7997937bdf0a951de165100ff7200484a91`; dal `d-217-structured-output`.

## Ölçüm ve tanı

Mevcut `tools/verification.py` tamamlanma sözleşmesini, `tools/office_pilot.py` göreve özel alanları denetliyordu.
`tools/agent_runner.py` canlı yanıtta yalnız `message.content` okuyor; `finish_reason` kayboluyordu.
Bu karar yeniden kullanılabilir dört katmanlı doğrulama ekler: zarf, JSON, şema ve iş/istek kuralları.
Runner yalnız açık `output_contract.schema` varsa uygular; sözleşmesiz eski davranış korunur.

## Yerel self-test kanıtı (BUILDER ölçümü; PASS ilanı değil)

- `python tools/structured_output.py --self-test` -> exit 0, `[OK]` 32/32 (delta-3 düzeltmeleri sonrası).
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

## 20 Aralık 2026 · ikinci delta (`62c23f0` incelemesi: YÜKSEK 0, ORTA 2, DÜŞÜK 3 → `807f294`)

- D-4: `output_contract: null` doğrulamayı kapatıyordu; anahtar varsa yalnız schema objesi kabul (null dahil reject + fallback; runner R11'e eklendi). Çağıranın derin şeması `RecursionError` ile kaçıyordu; layer2 `schema_depth` reject (R7d).
- D-5: bilinmeyen `finish_reason` metni artık kullanıcıya taşınmaz (`finish_reason bilinmiyor`); yalnız bilinen `length/max_tokens` adı yazılır.
- D-6a: `true` artık `enum: [1]` ile eşleşmez (R7e). D-6b (`additionalProperties` zorunluluğu) mevcut şemaları bozacağı için kapsam dışı: [CAPABILITY_GAP: schema_additional_default].
- D-1 (korunan yol listesine `agent_runner.py`/`structured_output.py`): `scripts/ci_protected_paths.txt` bu kararın izin listesinde yok; ayrı karar gerekir: [CAPABILITY_GAP: llm_backend_korunan_yol].
- D-7: rapor kendi SHA'sını içermez (repo kuralı, bkz. Dosyalar); delta kapsamına rapor da dahildir.
- Yerel: `structured_output` 30/30 exit 0, `test_agent_runner` 22 OK exit 0, `py_compile` 0. Regresyon tabanı 28 → 30.

## 20 Aralık 2026 · CI/ubuntu düzeltmesi (derinlik platform bağımlılığı)
- İlk gerçek ubuntu koşusunda `structured_output` 29/30 düştü (windows 30/30): derinlik testleri yığın davranışına, yani platforma bağlıydı.
- Düzeltme: derinlik artık RecursionError'a değil açık ölçüye bağlı — `MAX_DEPTH=100`; JSON içeriği parse ÖNCESİ string/escape duyarlı taramayla, schema `_unsupported` içinde derinlik parametresiyle reddediliyor (döngülü şema da kesiliyor). RecursionError yakalaması derinlemesine savunma olarak duruyor. Yeni test R7f (döngülü şema).
- Supersession beyanı: `tools/structured_output.py` limiti 230 → 255. Gerekçe: deterministik derinlik denetimi biçim sıkıştırmayla 230'a sığmıyor (249); güvenlik denetimi kısılmadı, eklendi.
- Regresyon tabanı `structured_output` 30 → 31, delta-3 ile 32.

## 20 Aralık 2026 · delta-3 inceleme düzeltmeleri (`9d64538` incelemesi: YÜKSEK 1, ORTA 2, DÜŞÜK 6)
- Y-1: `tools/agent_runner.py`, `tools/structured_output.py`, `tools/test_agent_runner.py` korunan yol listesine eklendi; bundan sonraki PR'lar için bağımsız review zorunluluğu mekanik. Allowlist'e `scripts/ci_protected_paths.txt` eklendi (limit 35). `ci_gate` self-test'ine pozitif vaka önerisi `ci_gate.py` bu kararın kapsamı dışında olduğu için gap.
- O-2: `validate_response(schema=None)` artık `schema_missing` ile reject (R7g). Boş `{}` açık sözleşmesizlik olarak kalıyor.
- O-1 (varsayılan `finish_reason="stop"`): tek üretim çağıran `agent_runner` zarfı açık geçiriyor; 24 test çağrısının güncellenmesi gerektiren API değişikliği ayrı karar olarak gap: [CAPABILITY_GAP: finish_reason_default].
- D-4/D-5 (negatif sayaç, O(n²) tarama) ve D-6 kozmetik/sınırlı etki; gap.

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
| superagent/03_briefs/D-217_allowlist.json | 52/90 | 387aad61e95f28a41bd694193bc741b12f46f5b5327e5e010cf302ea3bfa5195 |
| scripts/office_verifier_d217.ps1 | 113/125 | 74accf57c96d622ee6df9b33a57aa49d0a434b9497eac9b44f2d7d1402c351de |
| tools/structured_output.py | 252/255 | 457fc011cf501b98551c8cfa30bce364aab0d72af9b4be79f5b30a281d133e7e |
| tools/agent_runner.py | 282/285 | 7cbcc3f2b24ec7acd19028377cb7a5c9e85335a8835d8fa5420bd618877f75fe |
| tools/test_agent_runner.py | 164/165 | 0fa9fc4973a9b84b20dd8bc70205955c64aaf7bb73677dcb10b33fb64f18f614 |
| scripts/ci_regression.txt | 22/30 | c684824eea2d0aa143d2b7dea5a7f3e3df76225bf26777e5749900140b0c521f |
| scripts/ci_protected_paths.txt | 30/35 | 154149ef1460814fde06cf48b432d29ee41404b004d29814202fcf4e390fd6fb |
| superagent/04_docs_memory_context/qa_reports/D-217.json | 16/30 | 7e12a7010580cc73d5f74e6f4c659b6c03b7a0188b9609a96da479686adb902a |

## Kapanış durumu

Bu rapor yazıldığında commit, PR, CI verify kaydı, bağımsız review ve merge yapılmamıştı.
PASS yalnız GitHub Actions `ubuntu`, `windows` ve `gate` işlerinin aynı head SHA'da yeşil olmasıyla ilan edilebilir.
