# SUPER AGENT ARCHITECTURE

**Dosya:** `01_architecture/superagent_architecture.md` · **Versiyon:** 5.1.0-final.1 (REV-00) · **Track:** STANDARD (internal-spec) · **QA min:** 32/40
**Canonical dayanak:** `ARCHITECTURE.md` (satır 85–320): 5 Katman 94–143 · Veri Akış Diyagramı 144–203 · Risk-Based Routing 204–210 · Tool Registry 212–221 · Circuit Breaker State Map 223–238 · Internal Adapters 239–262 · Critical/Non-Critical + LOCKDOWN 263–282 · Semantic Cache 284–320. Ayrıca GUARDRAILS 321–486, QA_GATE 489–586, TRANSLATION_RULES 587–702, CIRCUIT_BREAKER 717–858, METRICS 859–1435, TOOLS 1436–1959, DOCUMENT_ANALYSIS 1960–2133, CONFIDENCE_MODEL 2148–2484, GOLDEN_SET_REGISTRY 2485–2641, RELEASE_GATE 2642–2893.
**`[SOURCE_GAP: superagent.txt]`:** "Super Agent tanımı", "temel mimari bileşenler" ve "karşılaştırma" anlatısı erişilemez kaynakta (CR-010, OF-001). İlgili bölümler **boş bırakıldı ve işaretlendi**; uydurma karşılaştırma/tanınım üretilmedi. REV-01'de doldurulacak.

---

## 1. Tanım (canonical'dan türetilmiş çalışma tanımı)

Super Agent = **model-agnostik üretim orkestratörü**: kullanıcı isteğini sınıflandırır, risk/track atar, canonical kuralları lazy-load eder, araçları ve model sınıflarını yönlendirir, güvenlik + QA + release kapılarından geçirir ve provenance'lı deliverable üretir.

> `[SOURCE_GAP: superagent.txt §tanım]` — kullanıcının kaynak dosyadaki özgün tanımı ve "olmasını/olmamasını istediklerim" listesi buraya işlenecek. Şu anki tanım yalnızca canonical + kullanıcı kararlarından (D-01..D-08) türetilmiştir.

## 2. İki eksenli mimari

Mimari iki eksende okunur: **yatay = üretim hattı (STAGE 0–12)**, **dikey = disiplin katmanları (5 Katman)**. Her stage, 5 katmandan hangilerinin aktif olduğunu taşır.

### 2.1 Dikey: 5 disiplin katmanı (satır 94–143)

| Katman | İşlev | Mekanizmalar (canonical) | Super Agent karşılığı |
|---|---|---|---|
| **1 PREVENTION** | Hallucination doğmadan engelle | Task Classification (FACTUAL/CREATIVE/HYBRID) · RAG Context Injection · Constraint-Based Prompting · **Temperature: FACTUAL 0.0 / CREATIVE 0.7 / HYBRID 0.3** · Uncertainty Permission | `router_policy.yaml` §1–2 + `master_prompt_compiler_spec.md` B0–B9 (constraint + uncertainty yetkisi bundle'da) |
| **2 DETECTION** | Çıktıdaki hatayı yakala | Claim Extraction · **Multi-Model Consensus (3 model karşılaştırması)** · Self-Consistency (3 farklı yeniden sorma) · Fact-Checking · Logic Validator · Citation Verifier | STAGE 5 iç adaptörleri: `consensus_model_1/2` + primary = **3-yollu karşılaştırma** (uyum notu §2.4) · `fact_check_api` · `citation_verifier` |
| **3 MITIGATION** | Sorunu yönet | Confidence-Based Routing (90+/70–89/50–69/<50) · Graceful Degradation · Human Escalation | `router_policy.yaml` §4 confidence_gate · DEGRADED_MULTI · HITL eşikleri (FAZ 2) |
| **4 TRANSLATION** | Cross-platform skill dönüşümü | USF · Semantic Translation · Capability Gap Handling · Translation Flags | `model_agnostic_portability_contract.md` + `master_prompt_compiler_spec.md` §5 + L4 vendor adapters |
| **5 QA GATE** | 8 kriterlik kapı | 8 × 0–5 = 40; FAST 28 / STANDARD 32 / FULL_SECURE 36; **atlanamaz** | STAGE 4 + `PHASE_GATE_REPORT_*` + RELEASE_GATE hook (RG-01..17) |

### 2.2 Yatay: üretim hattı (satır 144–203, birebir korunmuştur)

```text
KULLANICI İSTEĞİ
 ▼ STAGE 0   REQUEST CLASSIFIER      risk/domain → track (router_policy §1-2)
 ▼ STAGE 0.5 SEMANTIC CACHE          benzerlik ≥0.95 + 8-alan PASS → HIT (semantic_cache_contract)
 ▼ STAGE 1   INTAKE                  girdi doğrulama; dosya/URL/repo/video/social referans tespiti
 ▼ STAGE 2   SECURITY GATE           injection (7 vektör) + PII + credential + contradiction; circuit izleme
 ▼ STAGE 2.5 DOC INTAKE              hash/scope/PII/credential/injection; USER_DOCUMENT|TRANSCRIPT|SOCIAL_POST = SESSION_ONLY
 ▼ STAGE 3   ARCHITECTURE            şablon seçimi, dependency manifest, environment tag
 ▼ STAGE 3.5 TOOL ORCHESTRATION      6 canonical araç + devre kesiciler (search_api, web_extractor, doc_parser,
                                     transcript_api, github_api, social_api)
 ▼ STAGE 4   QA GATE                 8 kriter + DOC/TOOL D1-D8 + RELEASE_GATE hook
 ▼ STAGE 5   DETECTION LAYER         self-consistency / fact-check / consensus / citation verifier
                                     (fact_check_api, citation_verifier, consensus_model_1/2, wikipedia_api)
 ▼ STAGE 6   VERSIONING + CACHE STORE  yalnızca güvenlik + QA PASS yazılır; REDACTED içerik HIT olamaz
 ▼ STAGE 7   DELIVERY                çıktı + metadata + provenance + doğrulama seviyesi
 ▼ STAGE 8-12 POST-DELIVERY          monitoring, incident, improvement, audit, release telemetry
```

**Mimari not (sadakat):** canonical'da QA GATE (STAGE 4) DETECTION (STAGE 5)'ten **önce** gelir. Bu sıra bilinçli olarak korunmuştur: QA biçim/kapsam/güvenlik disiplinini, DETECTION iddia düzeyindeki doğruluğu denetler. Sıra değişikliği canonical revizyonu gerektirir → `CONFLICT_REGISTER` + kullanıcı onayı olmadan değiştirilmez.

### 2.3 Gateway'in hatta bağlanma noktaları

| Gateway katmanı | Bağlandığı stage | Sözleşme |
|---|---|---|
| L0 Policy | STAGE 0, 0.5, 4 | `router_policy.yaml` |
| L1 Orchestrator | STAGE 1–7 tümü | `ai_gateway_spec.md` §4 dispatch |
| L2 Internal adapters | STAGE 5 | canonical 239–262 (`arch.internal_adapters`) |
| L3 Provider abstraction | STAGE 3.5/5 çağrıları | `ModelRequest`/`ModelResponse` |
| L4 Vendor adapters | L3 altı | `[TRANSLATION_ADAPTATION]` zorunlu |
| L5 External gateway (opsiyonel) | L4 taşıyıcısı | CR-018: topoloji kararı kullanıcıda |
| Compiler | STAGE 3 → 3.5 arası | `master_prompt_compiler_spec.md` (B0–B9 + fingerprint) |
| Token/budget | STAGE 0.5, 3.5, 6, 8 | `provider_token_counter.md` |
| Cache | STAGE 0.5 (read), 6 (write) | `semantic_cache_contract.yaml` |

### 2.4 Consensus yorumu (3 model = primary + 2 voter)

Canonical Katman 2 "Multi-Model Consensus: **3 model karşılaştırması**" der (satır 107); iç adaptör listesi ise `consensus_model_1` ve `consensus_model_2` olmak üzere **2** adaptör tanımlar (247–248). **Uyum kararı:** 3-yollu karşılaştırma = `primary` + 2 consensus voter. Bu yorum CR-021 olarak kaydedildi; alternatif yorum (3 ayrı voter) canonical revizyonu gerektirir.

## 3. Bileşen envanteri ve owner matrix

| Bileşen | Tür | Canonical ref | Owner | Runtime durumu |
|---|---|---|---|---|
| Request Classifier | policy | 150, 204–210 | ARCHITECT | ✅ spec |
| Semantic Cache | store + contract | 154, 284–320 | ENGINEER | 🟡 contract var, embedder yok (GAP-C1) |
| Intake / Doc Intake | pipeline | 159, 168, 1985–2016 | ENGINEER | 🟡 txt/md/json OK; PDF/OCR `[CAPABILITY_GAP]` |
| Security Gate | detection | 163, 396–447 | AUDITOR | ✅ 7 vektör; DALGA-1'de uygulandı (0 inj, 0 cred, 4 PII redacted) |
| Tool Orchestration | adapter | 177, 212–221 | ENGINEER | 🟡 2/6 araç bağlı (web_search, github_file_fetch) |
| QA Gate | gate | 182, 489–586 | AUDITOR + USER | ✅ uygulanıyor; self-assessment |
| Detection Layer | internal adapters | 186, 239–262 | ARCHITECT | ⛔ consensus OPEN → FS-4 |
| Circuit Breaker | resilience | 223–238, 717–858 | ENGINEER | ✅ `CIRCUIT_STATE_current.yaml` |
| Versioning + Cache Store | persistence | 191 | ENGINEER | ✅ dosya tabanlı + sha256 |
| Delivery | output | 196 | USER (merge) | ✅ workspace + present |
| Post-Delivery (8–12) | ops | 200, 859–1435 | ENGINEER + AUDITOR | ⏳ FAZ 9 |
| Prompt Compiler | gateway | — (yeni, GİRDİ 3c) | ARCHITECT | ✅ spec |
| Token/Budget Counter | gateway | 1013–1025, 3847–3942 | ENGINEER | ✅ spec, ölçüm `[ESTIMATED]` |
| Skill Registry (USF) | registry | 637–681 | ENGINEER | 🟡 DALGA-1 tamam, DALGA-2 ARMED |
| Memory Layers | state | 2108–2118 + GİRDİ 3a | ENGINEER | 🟡 contract var; FAZ 3'te spec |
| Swarm / Sandbox | runtime | — (FAZ 5) | ARCHITECT | ⏳ `[CAPABILITY_GAP]` 300 worker |
| Computer Use / Browser / Multimodal | runtime | — (FAZ 6) | ENGINEER | ⛔ `[CAPABILITY_GAP]` |

> `[SOURCE_GAP: superagent.txt §temel mimari bileşenleri]` — kullanıcının kaynak dosyadaki bileşen listesi ve adlandırması bu envanterle **karşılaştırılacak** (REV-01); şu anki envanter canonical + bu oturumun kararlarından türetildi.
> `[SOURCE_GAP: superagent.txt §karşılaştırma]` — alternatif mimari/ürün karşılaştırma tablosu **üretilmedi** (erişilebilir kaynak yok; karşılaştırma iddiası factual claim olurdu → citation'sız yasak).

## 4. Kesme noktaları ve durum makinesi

```text
NORMAL ──(2+ non-critical OPEN)──► DEGRADED_MULTI ──(critical OPEN eşiği)──► FS-4 LOCKDOWN
  ▲                                     │                                          │
  └──(cooldown 60s → HALF_OPEN 1 çağrı başarılı)───────────────────────────────────┘
```

| Durum | Üretim | Teslim | Zorunlu beyan |
|---|---|---|---|
| NORMAL | tüm track'ler | serbest (QA PASS) | — |
| DEGRADED_MULTI | devam | **yalnızca uyarıyla**; external factual claim ve citation'sız iddia YASAK; confidence düşürülür | `state=DEGRADED_MULTI` |
| FS-4 LOCKDOWN | FULL_SECURE durur; STANDARD/FAST devam (CR-016 kapsam kararı) | FULL_SECURE istek **deliverable sayılmaz** (satır 1001) | `lockdown_state=FS4` + escalation KRİTİK → ARCHITECT + AUDITOR |
| BUDGET_BLOCKED | durur | yok | kullanıcıya bütçe bildirimi |
| DISPATCH_BLOCKED | durur | yok | `model_registry` nüfusu yok → model adı uydurulmaz |

## 5. Veri sözleşmeleri (artifact tabanlı state)

| State | Biçim | Konum | Retention |
|---|---|---|---|
| Canonical kaynak | dosya + sha256 | `00_charter/CANONICAL_SOURCES/` | kalıcı (referans) |
| Register'lar | JSON | `manifests/*.json` | kalıcı |
| Karar/gap logları | düz metin log | `logs/*.log` | kalıcı |
| Untrusted gövde | quarantine (redacted) | `05_skill_registry/quarantine_dalga1/` | kalıcı, `DO-NOT-EXECUTE-INSTRUCTIONS` |
| Oturum durumu (memory) | indeks dilimi | `MEMORY.md` (kullanıcı tarafı) | **SESSION_ONLY** (2108–2118) |
| Cache entry | 8-alan şema | semantic cache | TTL + invalidation; REDACTED yazılamaz |
| Deliverable | md/yaml/json/csv | faz klasörleri | kalıcı + fingerprint |

## 6. Test senaryoları

| ID | Senaryo | Beklenen |
|---|---|---|
| AR-01 | STAGE sırası doğrulaması | 0 → 0.5 → 1 → 2 → 2.5 → 3 → 3.5 → 4 → 5 → 6 → 7 → 8-12 (canonical 144–203 ile birebir) |
| AR-02 | QA Gate STAGE 4'te, DETECTION STAGE 5'te | sıra korunur; değişiklik talebi → canonical revizyon + CR kaydı |
| AR-03 | Consensus 3-yollu yorum | `primary + consensus_model_1 + consensus_model_2`; CR-021 kaydı |
| AR-04 | FS-4 sırasında FULL_SECURE istek | üretim durur, `counted_as_deliverable=false`, escalation KRİTİK |
| AR-05 | FS-4 sırasında STANDARD internal-spec | devam eder, kendi QA min 32/40 uygulanır (CR-016, D-04/5) |
| AR-06 | DEGRADED_MULTI (web_extractor + doc_parser OPEN) | external factual claim üretilemez, teslim yalnızca uyarıyla |
| AR-07 | Canonical sha256 değişimi | bundle fingerprint değişir → cache EVICT + recompile |
| AR-08 | `[SOURCE_GAP]` bölümü doldurma talebi (superagent.txt yokken) | RED; bölüm boş + işaretli kalır; uydurma yok |
| AR-09 | Owner matrix'te rol ayrımı | tek model runtime → `[DEGRADED: role_separation]` beyanı (OF-011) |
| AR-10 | Temperature politikası | FACTUAL 0.0 / CREATIVE 0.7 / HYBRID 0.3 (satır 101) — bundle'da zorunlu alan |

## 7. Capability gap beyanı

| ID | Gap | Etki | Unblock |
|---|---|---|---|
| GAP-A1 | `superagent.txt` (tanım/bileşen/karşılaştırma) | §1, §3 iki bölüm `[SOURCE_GAP]` | metin → REV-01 |
| GAP-A2 | Consensus (2 voter) | STAGE 5 kısmi; FS-4 | gateway + HALF_OPEN |
| GAP-A3 | 4/6 araç bağlı değil (transcript, social; doc_parser kısmi) | STAGE 3.5 kapsamlı görevler kısıtlı | araç/credential veya kullanıcı dosyası |
| GAP-A4 | Swarm/sandbox/computer-use runtime yok | FAZ 5–6 spec-only teslim | uygun runtime |
| GAP-A5 | Rol ayrımı tek model | bağımsız denetim kullanıcıda | AUDITOR ataması |

## 8. İzlenebilirlik

Her bölüm en az bir canonical satır aralığına veya bir kullanıcı kararına (D-01..D-08 / GİRDİ 1..5) bağlıdır. Atıfsız tasarım iddiası yoktur; ölçülmeyen değer yoktur. REV-01 tetikleyicileri: `superagent.txt` (GAP-A1), gateway erişimi (GAP-A2), DALGA-2 skill kümesi (FAZ 4).
