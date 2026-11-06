# USER REQUIREMENTS — Super Agent Mimari ve Yetenek Talepleri (Canonical Provenance Kaydı)

**Dosya:** `00_charter/CANONICAL_SOURCES/USER_REQUIREMENTS.md` · **Versiyon:** 1.0 (REV-00)
**Oluşturulma Zamanı:** 2026-11-05T12:12:00+00:00 · **Faz / Kalem:** ADIM-2 / KALEM-1b (İŞ-1)
**Provenance (G9/D5):** `source_type=USER_REQUIREMENT` · `source_id=ANTIGRAVITY_SESSION_KALEM1b` · `channel=user_prompt_explicit` · `verified=true` (kullanıcı yazılı talimatı)
**Amaç (G3 No Silent Gap):** `superagent.txt` üzerinde yapılan TR+EN grep-teyidi (`DECISION_LOG.md` §D-10), kaskad yönlendirme, semantik yönlendirme ve AI Gateway gibi temel vizyon taleplerinin `superagent.txt` dosyasında değil, kullanıcının sohbet/prompt talimatlarında yer aldığını kanıtlamıştır. Bu dosya, kullanıcının açık mimari gereksinimlerini (`UR-01..UR-20`) kalıcı, satır-atıflı canonical kaynak haline getirir.
**Kapsam Sınırı (G1/G10):** Doğrulanmamış sayısal/pazarlama iddiaları ("DeepSeek %40/%75", "SpaceXAI Grok Bot", "1M-10M context", "sıfır halüsinasyon", "rakiplerden açık ara") bu dosyaya **ALINMAMIŞTIR**; tamamı `[UNVERIFIED]` etiketiyle `00_charter/CANONICAL_SOURCES/UNVERIFIED_CLAIMS.md` dosyasına ayrılmıştır.

---

## Kullanıcı Talep Maddeleri (UR-01 .. UR-20)

| ID | Gereksinim Başlığı | Teknik Kapsam ve Zorunlu Mekanizmalar | Hedef Faz / Modül |
|---|---|---|---|
| **UR-01** | Model-Agnostik AI Gateway / LLM Router | Unified provider abstraction (L0–L5), otomatik failover, vendor lock-in azaltma, tek çıkış noktası disiplini. | FAZ 1 (`02_ai_gateway/`) |
| **UR-02** | Çok Katmanlı Hibrit Routing | Function-based + Semantic (embedding) + Cascade (ucuz→güçlü, confidence-gated) + Hybrid + Risk-based routing (FAST / STANDARD / FULL_SECURE). | FAZ 1 (`router_policy.yaml`, `cascade_policy.yaml`, `semantic_routing_embeddings_spec.md`) |
| **UR-03** | Fast / Deep-Thinking Otomatik Seçimi | Ambiguity, dependency, citation zorunluluğu, code, math, multimodal, risk, latency, cost, context boyutu ve tool sinyallerine göre deterministik mod seçimi. | FAZ 1 (`router_policy.yaml`) |
| **UR-04** | Master Prompt Engineering Compiler | Her hedef model için USF (Universal Skill Format) → model-specific prompt derlemesi, `[TRANSLATION_ADAPTATION]` bayrağı ve semantic equivalence (≥80, toplam ≥70) doğrulaması. | FAZ 1 (`master_prompt_compiler_spec.md`, `model_agnostic_portability_contract.md`) |
| **UR-05** | Token Ekonomisi, KV Cache ve Semantic Cache | Provider-aware token counting (T0–T3) + KV cache reuse (stable prefix ordering B0–B9) + context compression (C1–C6) + semantic cache (canonical 8-alan + CACHE HIT koşulu + REDACTED politikası). | FAZ 1 (`provider_token_counter_spec.md`, `kv_cache_context_compression.md`, `semantic_cache_contract.yaml`) |
| **UR-06** | Zero-Hallucination Üretim Disiplini | Heterojen 2-model consensus (`consensus_model_1/2`) + `fact_check_api` + `citation_verifier` + `confidence < 50` REJECT+REGENERATE (kritik alanlarda `<80` human review / DOĞRULANAMADI). | FAZ 1–2–8 (`03_security_governance/`, STAGE 5) |
| **UR-07** | Modüler Doküman Ayrıştırma ve Chunking | Unstructured / Docling-local / VLM-first ayrıştırma seçim matrisi + structure-aware chunking (başlık/tablo/kod bloğu bütünlüğü). | FAZ 3 (`04_docs_memory_context/`) |
| **UR-08** | Hibrit Uzun Hafıza ve RAG / Graph-RAG | 4 bellek katmanı (kısa/epizodik/semantik/organizasyonel) + deterministik state files / checkpoint + RAG / Graph-RAG hibrit bağlam enjeksiyonu. | FAZ 3 (`04_docs_memory_context/`) |
| **UR-09** | Çoklu Ajan (Swarm) ve Self-Healing | Supervisor-Worker, Planner-Researcher-Writer, elastic swarm (bütçe/eşzamanlılık tavanlı) + self-healing watchdog + circuit breaker (`CLOSED/OPEN/HALF_OPEN/DEGRADED_MULTI/FS-4 LOCKDOWN`). | FAZ 5 (`06_multi_agent_swarm/`) |
| **UR-10** | Güvenli Sandbox ve IPI Savunması | Firecracker microVM / gVisor / E2B / Modal sınıfı izolasyon + egress allowlist + content sanitization + Indirect Prompt Injection (IPI) savunması (CaMeL/FIDES arayüz izolasyonu, Rule of Two, SEC-FLAG-007). | FAZ 2 & FAZ 5 (`03_security_governance/`, `06_multi_agent_swarm/`) |
| **UR-11** | Computer Use, Browser/GUI ve Multimodal | Screenshot + accessibility tree + DOM tabanlı GUI aksiyon uzayı, rollback, HITL onay kapısı + gerçek zamanlı ses/video + lawful transcript/social (DRM / ToS / paywall / login bypass **YOK**). | FAZ 6 (`07_multimodal_integrations/`) |
| **UR-12** | Ekosistem Entegrasyonu ve Görsel Tuval | Google ekosistemi kişisel temsilci + Canva/Notion/Drive/GitHub connector + ofis çıktı çeşitliliği (belge/sunum/dashboard/video/SOP/rol kartı) + görsel tuval paralel iş akışı (DAG / swimlane). | FAZ 6 (`07_multimodal_integrations/`) |
| **UR-13** | Lead Generation Team Factory | 10 departman / 100 rol taksonomisi, ihtiyaç halinde dinamik rol/ekip instantiation + outreach compliance guard (consent, rate limit, privacy, anti-spam). | FAZ 7 (`08_lead_generation_teams/`) |
| **UR-14** | Bounded Autonomy / HITL Kapıları | Rutin ve geri alınabilir (reversible) işlemlerde sıfır-dokunuş otonomi; geri alınamaz (irreversible) veya yüksek riskli işlemlerde zorunlu insan onay kapısı (DUR listesi). | Tüm Fazlar (`ROADMAP_EXECUTION_PLAN.md` §2) |
| **UR-15** | Local-First Veri Gizliliği ve Retention | PII/credential zero-leak (`[ENV:VAR]` zorunluluğu, redaction) + `SESSION_ONLY` retention (`persistent_write_allowed=false, ttl=0, purge=SESSION_CLOSE`) + capability gap/sınır durumunda kullanıcıyı baştan uyarma. | FAZ 0–2 (`03_security_governance/`, `04_docs_memory_context/`) |
| **UR-16** | QA Gate, Release Gate ve Teslimat Disiplini | QA Gate immutable (FAST 28 / STANDARD 32 / FULL_SECURE 36; herhangi bir kriterde 0 = otomatik FAIL), Release Gate `RG-01..RG-17` (RG-17 merge yetkisi kullanıcıda), open findings register, tam delivery package. | FAZ 0–8 (`09_tests_qa_release/`, `11_delivery_packages/`) |
| **UR-17** | Model Portföy Stratejisi ve Risk Mitigasyonu | Açık ağırlıklı / local temel modeller + frontier last-resort/peak modeller + lisans, provenance, jeopolitik ve vendor lock-in risk kaydı ve mitigasyonu. | FAZ 1 (`model_registry.yaml`, `vendor_lock_in_risk_register.md`) |
| **UR-18** | Otonom Araştırma ve Kaynak Doğrulama | Doğru/objektif kaynak seçimi (source tiering) + zorunlu kaynak gösterme (citation) + yüksek riskli iddialarda bağımsız kaynak doğrulaması. | FAZ 3 (`04_docs_memory_context/`) |
| **UR-19** | Skill Factory (Yetenek Üretim Hattı) | Kullanıcı bir yetenek istediğinde doğrudan "hayır" demek yerine önce güvenli skill/tool oluşturma veya uyarlama (Adopt/Adapt/Reject/Create Missing) + runtime sınırı varsa açık `[CAPABILITY_GAP]` beyanı. | FAZ 4 (`05_skill_registry/`) |
| **UR-20** | Math / Code Agresif Mühendislik | Çalışır kod + formal adım + birim/sınır/stability kontrolü + property-based / fuzz / benchmark harness (stub ve pseudocode yasağı). | FAZ 8 (`09_tests_qa_release/`) |

---

## Provenance Bağlama Tablosu (FAZ 1 Deliverable Eşlemesi)

| Deliverable | Birincil Canonical Dayanak (`MASTER_FABRIKA.MD.txt`) | Kullanıcı Gereksinim Dayanağı (`USER_REQUIREMENTS.md`) | Ek Kaynak (`superagent.txt`) | Tasarım Sınıfı |
|---|---|---|---|---|
| `01_architecture/superagent_architecture.md` | §3 ARCHITECTURE (85–320) | UR-01, UR-06, UR-09, UR-14 | §1–§5 (mimari sentez, L17 Router/Worker) | `CANONICAL_DERIVED` + `USER_REQUIREMENT` |
| `02_ai_gateway/ai_gateway_spec.md` | ROUTING (37–55, 204–210), Internal Adapters (239–262) | UR-01, UR-02, UR-06 | L17/L65 (Router/Worker) | `MODEL_DESIGN` + `USER_REQUIREMENT` (UR-01, UR-02) |
| `02_ai_gateway/model_registry.yaml` | Tool Registry (212–221), METRICS (1414–1421), G9/G10 (382–395) | UR-01, UR-17 | — | `CANONICAL_DERIVED` + `USER_REQUIREMENT` (UR-17) |
| `02_ai_gateway/router_policy.yaml` | Domain/Risk/Confidence Routing (43–55, 204–210, 2299–2320) | UR-02, UR-03 | L17/L65 | `CANONICAL_DERIVED` + `USER_REQUIREMENT` (UR-02, UR-03) |
| `02_ai_gateway/cascade_policy.yaml` | Circuit Breaker (717–858 — yalnızca hata/fallback sınırı) | **UR-02, UR-03, UR-06** | — | **`MODEL_DESIGN` + `USER_REQUIREMENT` (UR-02)** (consensus doğrulamalı) |
| `02_ai_gateway/semantic_routing_embeddings_spec.md` | Semantic Cache (284–320 — yalnızca cache kontratı) | **UR-02, UR-05** | L17/L65 (Router), L22/L55 (vektör RAG) | **`MODEL_DESIGN` + `USER_REQUIREMENT` (UR-02, UR-05)** (consensus doğrulamalı) |
| `02_ai_gateway/semantic_cache_contract.yaml` | Semantic Cache Security Contract (284–320, Senaryo 8: 3076) | UR-05, UR-15 | — | `CANONICAL_EXACT` + `USER_REQUIREMENT` (UR-05) |
| `02_ai_gateway/provider_token_counter_spec.md` | PER-04 (3847), CST-01/03 (3881–3942), Maliyet (1013–1025) | UR-05 | L34, L54–56 | `CANONICAL_DERIVED` + `USER_REQUIREMENT` (UR-05) |
| `02_ai_gateway/kv_cache_context_compression.md` | PER-04 (3847), bootloader m.16 | **UR-05, UR-08** | L22, L55 | `MODEL_DESIGN` + `USER_REQUIREMENT` (UR-05) |
| `02_ai_gateway/master_prompt_compiler_spec.md` | TRANSLATION_RULES (587–702), USF (637–681) | UR-04 | L47 (USF zorunluluğu) | `CANONICAL_DERIVED` + `USER_REQUIREMENT` (UR-04) |
| `02_ai_gateway/model_agnostic_portability_contract.md` | TRANSLATION_RULES (587–702) | UR-01, UR-04 | — | `CANONICAL_EXACT` + `USER_REQUIREMENT` (UR-04) |
| `02_ai_gateway/vendor_lock_in_risk_register.md` | G9/G10 (382–395), DRIFT-01 (1257–1332) | **UR-01, UR-17** | — | `MODEL_DESIGN` + `USER_REQUIREMENT` (UR-01, UR-17) |
| `02_ai_gateway/cost_latency_budgets.yaml` | Risk-Based Routing (204–210), TOOL-02 (1047–1057), CST-01/03 | **UR-02, UR-05, UR-17** | L34 | `CANONICAL_DERIVED` + `USER_REQUIREMENT` (UR-05) |

