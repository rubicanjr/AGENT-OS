# MODEL-AGNOSTIC PORTABILITY CONTRACT

**Dosya:** `02_ai_gateway/model_agnostic_portability_contract.md` · **Versiyon:** 5.1.0-final.1 (REV-00) · **Track:** STANDARD (internal-spec) · **QA min:** 32/40
**Canonical dayanak:** TRANSLATION_RULES 587–702 — Temel Kurallar 592–598 · Claude→Qwen 600–609 · GPT→Qwen 610–619 · Codex→Qwen 620–628 · Grok→Qwen 629–636 · USF JSON Schema 637–681 · Çeviri Kalite Skorlaması 682–693 · Araç Capability Gap Çevirisi 694–702. Ayrıca `model_agnostic` ilkesi (bootloader madde 15), G10 (389–395), CR-018 (L0–L5 topoloji).
**Amaç:** Vendor lock-in'i ölçülebilir biçimde sıfıra yaklaştırmak: her yetenek **platform-bağımsız** tanımlanır, platforma özgü kısım yalnızca L4 adapter'da ve bayraklı yaşar.

---

## 1. Beş temel kural (canonical 592–598, birebir)

1. Semantic equivalence şart, literal kopyalama **YASAK**.
2. Her çeviri öncesi **pre-validation**, sonrası **post-validation**.
3. Capability gap varsa **fallback + kullanıcı uyarısı** zorunlu.
4. Platform-specific yapılar `[TRANSLATION_ADAPTATION]` ile flag'lenir.
5. QA Gate bu flag'leri **hallucination olarak puanlamaz**.

**Genişletme (bu sözleşme):** kural 4'ün uygulama sınırı = L4/L5. L0–L3'te vendor syntax tespit edilirse `COMPILE_ABORT` (`master_prompt_compiler_spec.md` §6, MPC-07).

## 2. Portability katman sözleşmesi

| Katman | İçerik | Vendor bağımlılığı | Taşınabilirlik testi |
|---|---|---|---|
| L0 Policy | track/confidence/deny/LOCKDOWN | **sıfır** | PT-01 |
| L1 Orchestrator | stage akışı, döngü, QA çağrısı | **sıfır** | PT-01 |
| L2 Internal adapters | consensus/fact-check/citation | **sıfır** (arayüz) | PT-02 |
| L3 Provider abstraction | `ModelRequest`/`ModelResponse` | **sıfır** (nötr alan adları) | PT-02 |
| L4 Vendor adapters | payload/syntax eşleme | **tam** — izole | PT-03 |
| L5 External gateway | transport (opsiyonel) | kısmi — değiştirilebilir | PT-04 |
| Skill katmanı | USF | **sıfır** (platform_specific bloğu ayrı) | PT-05 |

**Kural:** L0–L3 + USF toplamı, herhangi bir provider silindiğinde **değişmeden** çalışmalıdır. Değişmesi gereken tek yer L4 (+opsiyonel L5) ve `model_registry.yaml` entry'sidir.

## 3. Dört adaptasyon haritası (canonical 600–636 — içerik birebir korunmuştur)

### 3.1 Claude → Qwen
| Claude özelliği | Qwen karşılığı | Flag tipi |
|---|---|---|
| Native thinking block | CoT prompting: "Adım adım düşün" | `claude_thinking_to_cot` |
| XML output tags (`<review>`) | Markdown bölümleri (`## Review`) | `claude_xml_to_markdown` |
| Tool use (XML format) | Function calling (JSON format) | `claude_tools_to_qwen` |
| Artifacts | Tam kod blokları + bağlam | `claude_artifacts_to_blocks` |
| Constitutional AI guardrails | Güvenlik kuralları + etik ilkeler | `claude_constitutional` |

### 3.2 GPT → Qwen
| GPT özelliği | Qwen karşılığı | Flag tipi |
|---|---|---|
| Function calling (JSON) | Function calling (Qwen format) | `gpt_tools_to_qwen` |
| JSON mode | "Geçerli JSON'da yanıt ver" talimatı | `gpt_json_mode` |
| Vision | Görsel-metin ön işleme | `gpt_vision_to_text` |
| System prompt (developer) | System prompt (Qwen) | `gpt_system_mapping` |
| Response format | Çıktı format talimatı | `gpt_format_mapping` |

### 3.3 Codex → Qwen
| Codex özelliği | Qwen karşılığı | Flag tipi |
|---|---|---|
| Sandbox execution | Kod inceleme modu ("çalıştırma") | `codex_sandbox_to_review` |
| Code context window | Kod parçası enjeksiyonu | `codex_context_injection` |
| File operations | Dosya içeriği prompt içinde | `codex_file_ops` |
| Language detection | Dil tespiti + talimat | `codex_language` |

### 3.4 Grok → Qwen
| Grok özelliği | Qwen karşılığı | Flag tipi |
|---|---|---|
| Web access | RAG entegrasyonu + arama API | `grok_web_to_rag` |
| Real-time data | Context timestamp + "güncel bilgi" uyarısı | `grok_realtime` |
| Edgy humor | Dengeli, profesyonel ton | `grok_humor_adapt` |

**Genişletme kuralı:** yeni bir kaynak platform eklenecekse harita **aynı 3 sütunla** (özellik / karşılık / flag tipi) eklenir; flag adı `<src>_<feature>_to_<dst>` biçiminde olur. Haritasız adaptasyon yapılamaz (`[TRANSLATION_ADAPTATION]` bayrağı mapsiz → RED).

## 4. USF bağlama (canonical 637–681)

USF alanları: `skill_id` (`SKL-[KATEGORI]-[NUMARA]`), `name`, `version`, `source_platform` (claude|gpt|codex|grok|qwen), `target_platform`, `category` (coding|writing|analysis|creative|research), `description`, `input_schema{required,optional,constraints}`, `output_schema{format,structure}`, `instructions{system_prompt,user_prompt_template,examples,constraints,guardrails,tone}`, `platform_specific{claude,gpt,codex,grok,qwen}`, `quality_metrics{accuracy_threshold:95, translation_quality_score, semantic_equivalence_score}`, `translation_metadata{translated_from,translated_to,changes_applied,capabilities_lost,fallbacks_applied}`, `status` (draft|translated|validated|certified|deployed).

**Portability kuralı:** `platform_specific` bloğu **compiler'da hedef platform seçilene kadar okunmaz**; B0–B3'e sızarsa `COMPILE_ABORT`. `instructions.*` platform-nötr olmalıdır. `status=draft` üretimde bağlanamaz.

## 5. Çeviri kalite skorlaması (canonical 682–693, birebir)

| Boyut | Ağırlık | Geçme eşiği |
|---|---:|---:|
| Semantic Equivalence | %30 | ≥80 |
| Functional Equivalence | %30 | ≥75 |
| Structural Integrity | %15 | ≥70 |
| Platform Compatibility | %15 | ≥70 |
| Performance Equivalence | %10 | ≥60 |

**Toplam ≥70 → deploy edilebilir. Toplam <70 → REDDET, tekrar çevir.**

### 5.1 Semantic equivalence ölçüm yöntemi (uygulanabilir hâle getirme)

| Yöntem | Girdi | Çıktı | Runtime durumu |
|---|---|---|---|
| SE-1 Embedding cosine | kaynak + hedef prompt | 0–100 | ⛔ embedder yok (GAP-C1) |
| SE-2 Back-translation | kaynak → hedef → kaynak | 0–100 | ⛔ 2. model yok (FS-4) |
| SE-3 Golden-set davranış eşitliği | sabit girdi kümesi, iki platform çıktısı | 0–100 | 🟡 FAZ 8 golden set ile mümkün |
| SE-4 Kural tabanlı kontrol listesi | alan alan var/yok + anlam koruma soruları | 0–100 | ✅ **şu an uygulanabilir** (aşağıda) |

**SE-4 kontrol listesi (şu an kullanılan, deterministik):**
```text
+25  talimat niyeti korunmuş (aynı iş mi isteniyor?)
+20  tüm zorunlu input/output alanları mevcut
+15  guardrails listesi eksiksiz taşınmış (tek kural bile düşmemiş)
+15  kota/güvenlik/provenance alanları korunmuş
+10  örnekler (examples) anlamı bozmadan taşınmış
+10  ton/formality/verbosity korunmuş
+ 5  capabilities_lost + fallbacks_applied alanları DOLU
-30  literal kopyalama tespit edildi (kural 1 ihlali)
-20  bayraksız platform-specific yapı sızdı
```
Skor <80 → Semantic Equivalence boyutu FAIL → toplam <70 ise REDDET.
**Beyan:** SE-1/SE-2 çalıştırılamadığı için bu turda semantic equivalence skorları **SE-4 ile** üretilir ve `[METHOD: SE-4_RULE_BASED]` etiketi taşır; embedding tabanlı skor iddiası yapılmaz.

## 6. Araç capability gap çevirisi (canonical 694–702, birebir)

- Kaynak platformda native tool/event/web access varsa ve hedefte karşılığı yoksa `[CAPABILITY_GAP]` + fallback **zorunlu**.
- Çeviri sırasında `TOOLS.md`, `DOCUMENT_ANALYSIS.md`, `GUARDRAILS.md` güvenlik kuralları **düşürülemez**.
- `social_connector`, `fetch_transcript`, `doc_parser`, `github_file_fetch`, `web_extractor`, `web_search` referansları **uydurma yetenek olarak çevrilmez**; yalnızca canonical spec varsa taşınır.
- `translation_metadata.capabilities_lost` ve `fallbacks_applied` alanları doldurulur.

**Bu oturumun somut uygulaması:** `fetch_transcript`, `social_connector` bağlı değil; `doc_parser` PDF/OCR kısmi → çevirilerde bu üçü `[CAPABILITY_GAP]` + fallback ile taşınır, "var" gibi çevrilmez.

## 7. Vendor lock-in yönetim sözleşmesi

| Kontrol | Kural | Ölçüm |
|---|---|---|
| VL-1 Syntax izolasyonu | L0–L3'te vendor alan adı yasak | grep + PT-01/PT-02 |
| VL-2 Çift entry | `vendor_lock_in_score > 0.60` olan roller için ≥1 yedek entry | `model_registry.yaml` §4 |
| VL-3 Portability testi | her yeni adapter için PT-01..PT-06 koşulur | test raporu |
| VL-4 Veri formatı bağımsızlığı | cache/state/manifest şemaları vendor-nötr | şema incelemesi |
| VL-5 Çıkış maliyeti kaydı | `exit_cost_note` + prompt/format bağımlılığı | registry entry |
| VL-6 Aggregator bağımlılığı | L5 kullanılıyorsa L4'e doğrudan fallback yolu korunur | PT-04 |
| VL-7 Flag bütünlüğü | bayraksız adaptasyon = RED | QA Q4 |

## 8. Test senaryoları

| ID | Senaryo | Beklenen |
|---|---|---|
| MAP-01 | Claude XML output tag'i Qwen hedefinde | `## Bölüm` markdown + `claude_xml_to_markdown` bayrağı; QA bunu hallucination saymaz (kural 5) |
| MAP-02 | GPT JSON mode | "Geçerli JSON'da yanıt ver" talimatı + `gpt_json_mode` |
| MAP-03 | Codex sandbox execution | "kod inceleme modu (çalıştırma)" + `codex_sandbox_to_review`; **çalıştırıldı iddiası yok** |
| MAP-04 | Grok web access | RAG + arama API + `grok_web_to_rag`; hedefte araç yoksa `[CAPABILITY_GAP]` + fallback |
| MAP-05 | `platform_specific` bloğu B2'ye sızdı | `COMPILE_ABORT` (VL-1, MPC-07) |
| MAP-06 | Çeviri toplam skoru 68 | REDDET + yeniden çeviri (682–693) |
| MAP-07 | Embedder yokken semantic equivalence istendi | `[METHOD: SE-4_RULE_BASED]` ile skor; SE-1/SE-2 iddiası yok |
| MAP-08 | Guardrail listesi çeviride 1 kural eksildi | SE-4 -15 puan + post-validation FAIL → REDDET |
| MAP-09 | Literal kopyalama tespiti | SE-4 -30 → Semantic Equivalence FAIL |
| MAP-10 | L5 gateway devre dışı | L4 doğrudan çağrıya düşer; politika değişmez (VL-6, PT-04) |
| MAP-11 | `status=draft` skill bağlama | RED (USF status kapısı) |
| MAP-12 | Yeni kaynak platform haritasız eklendi | RED; harita (3 sütun) zorunlu |

## 9. Capability gap beyanı

| ID | Gap | Etki | Unblock |
|---|---|---|---|
| GAP-P1 | SE-1 embedding benzerliği | semantic equivalence yalnızca SE-4 kural tabanlı | embedder tanımı |
| GAP-P2 | SE-2 back-translation | çift model gerektirir → FS-4 | gateway + HALF_OPEN |
| GAP-P3 | SE-3 golden-set davranış eşitliği | FAZ 8 golden set üretilmeden koşamaz | GOLDEN_SET_REGISTRY (2485–2641) nüfusu |
| GAP-P4 | Canlı PT-01..PT-06 koşumu | portability testleri **tasarım düzeyinde**; gerçek provider çağrısı yok | gateway erişimi |
| GAP-P5 | Somut vendor listesi | VL-2/VL-5 kayıtları boş | `model_registry` nüfusu (OF-012) |

## 10. Sınırlılık

Bu dosya internal-spec'tir; hiçbir provider hakkında yetenek/fiyat/performans iddiası içermez. Adaptasyon haritaları canonical'dan birebir taşınmıştır (kaynak: satır 600–636); yeni harita uydurulmamıştır. Test senaryoları tasarım doğrulamasıdır; canlı koşum `[CAPABILITY_GAP]` olarak beyan edilmiştir (GAP-P4).
