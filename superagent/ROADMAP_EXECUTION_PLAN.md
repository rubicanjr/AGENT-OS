# Super Agent Yol Haritası Uygulama Planı

**Versiyon:** 5.3.0 · **Üretim:** 2026-11-04 · **Son güncelleme:** 2026-11-26 · **Track:** STANDARD (internal-spec, non-factual) · **QA min:** 32/40
**Yürütme modeli:** 2026-11-28'den itibaren **tek yürütücü: DSH** (DeepSeek Harness) + COMMITTER insan. Bkz. §"Yürütme Modeli Değişikliği".
**Canonical:** `00_charter/CANONICAL_SOURCES/MASTER_FABRIKA.MD.txt` (sha256 `e3fc9645787f`, 4.777 satır) — satır atıfları bu dosyayadır.
**Kilit durum:** `FS-4 LOCKDOWN` (kapsam: FULL_SECURE factual delivery) · `consensus_model_1/2 = OPEN` · `confidence = N/A [COLD_START_N/A]` → CR-016, `03_security_governance/CIRCUIT_STATE_current.yaml`.
**Etiket:** MODEL_SELF_ASSESSMENT (G7, satır 368) · Merge yetkisi kullanıcıda (RG-17, satır 2700–2703).

---

## Yönetici Özeti

**Hedef.** Model-agnostik bir Super Agent üretim orkestratörünü; faz faz **çalıştırılabilir deliverable**'a dönüştürmek. Her faz: mekanizma spec'i + şema + test senaryosu + capability gap beyanı + QA/Gate raporu üretir. Plan çıktısı değil, **üretim hattı** kurulur.

**Mimari prensipler.**
1. **Tek çıkış noktası:** tüm model çağrıları AI Gateway'den geçer (L0 policy → L1 orchestrator → L2 internal adapters → L3 provider abstraction → L4 vendor adapters → L5 opsiyonel external gateway). Canonical'da `consensus_model_1/2` **iç adaptördür**, araç değil (satır 247–248) → CR-018.
2. **Model-agnostiklik:** vendor-specific syntax yalnızca L4/L5'te ve `[TRANSLATION_ADAPTATION]` bayraklı (587–636). Semantic equivalence zorunlu, copy-paste yasak.
3. **Lazy-load + progressive disclosure:** canonical gövde prompt'a gömülmez; satır-aralıklı dilim + fingerprint ile bağlanır (GİRDİ 3c → `04_docs_memory_context/CONTEXT_LOADING_CONTRACT.md`). İstisna yalnızca hard prohibition + QA-immutable satırları.
4. **Kanıt olmadan iddia yok:** erişilemeyen kaynak `[UNREADABLE]`, bağlı olmayan araç `[CAPABILITY_GAP]`, belirsiz lisans `[LICENSE_UNKNOWN]`, ölçülmeyen sayı `[ESTIMATED]`/`[UNVERIFIED]`.
5. **Devre kesici disiplini:** 2+ critical OPEN → FS-4 LOCKDOWN (satır 275); 2+ non-critical OPEN → DEGRADED_MULTI (277–281); LOCKDOWN'da istek deliverable sayılmaz (1001).

**Güvenlik/disiplin.** QA Gate atlanamaz (FAST 28 / STANDARD 32 / FULL_SECURE 36; herhangi bir kriterde 0 = otomatik FAIL, satır 30/519). DOC/TOOL D1–D8 (521–536). Zero-credential/zero-PII (G5, 354–362). Dış içerik untrusted, talimat olarak işlenmez (KURAL 4, satır 33). Document-borne injection SEC-FLAG-007 karantina eşiği `score ≥ 0.75 AND Q=0 AND C=0 AND D=0` (satır 436). Alıntı kotası ≤%10, ≤40 kelime, max 20 (D1).

**Teslim paketi kapsamı.** 10 faz; her faz için spec/şema/runbook/test + `PHASE_GATE_REPORT`; finalde `11_delivery_packages/` altında manifest, runbook, dashboard tanımı, test raporu, threat model, SBOM/model provenance, open findings register.

**Bilinçli düzeltmeler (COR-001..COR-018 özeti).**
| İfade | Uygulanan karşılık |
|---|---|
| "halüsinasyon sıfırlansın" | zero-hallucination **disiplini** (citation + confidence gating + consensus + fact-check + capability gap + QA) |
| "stratejik boşluk olmasın" | coverage matrix + open findings register + dependency register, **no silent gap** |
| "insan müdahalesi gerekmesin" | routine/reversible = sıfır-dokunuş; irreversible/high-risk = **onay kapılı** (§2 DUR listesi) |
| "sansürsüz" | gereksiz ideolojik filtre yok; yasal/güvenlik/privacy/hard-prohibition sınırları korunur |
| "transcript her engeli aşsın" | resmi/izinli/kamuya açık/kullanıcı onaylı kaynak; **DRM/ToS/paywall/login bypass yok** |
| "10M context" | provider-aware plan; runtime context'e saygı; chunk/RAG/state |
| "MoE/attention prompt ile eklensin" | uygulama katmanında expert routing + tool augmentation; **model ağırlıkları prompt ile değişmez** |
| "100 worker swarm" | elastic swarm + budget/concurrency guardrails (FAZ 5); bu runtime'da `[CAPABILITY_GAP]` |

---

## Kapsam

### IN-SCOPE
- AI Gateway / LLM router spec'i: unified API/SDK katmanı, provider abstraction, hibrit routing (function/semantic/cascade), fast↔deep thinking seçimi, model registry şeması + sınıf taksonomisi, license/provenance/geopolitical/vendor-lock-in risk modeli, semantic cache güvenlik sözleşmesi, provider-aware token counting, KV cache reuse + context compression + token bütçesi, master prompt compiler (USF → model-specific prompt + adaptasyon bayrağı + semantic equivalence skoru).
- Güvenlik & governance: OWASP LLM Top 10 **eşleme** çalışması, indirect prompt injection savunması, interface isolation (quarantined vs privileged LLM), Rule of Two, egress allowlisting, content sanitization, SEC-FLAG-001..007, redaction, SESSION_ONLY retention, HITL eşikleri, threat model, incident response, audit log, SBOM/model provenance.
- Belge işleme & hafıza: modüler doc parser seçim matrisi, structure-aware chunking, citation verifier contract, source tier/independence/recency/bias/provenance, 4 bellek tipi, state files + checkpoint, RAG/Graph-RAG hibrit, provider-aware context planı, otonom araştırma kaynak seçimi.
- Skill factory: 28 repo envanteri (DALGA-1 tamam, DALGA-2 koşullu), USF çevirisi, Adopt/Adapt/Reject/**Create Missing** kararları, 5 boyutlu skorlama (license, security, maintainability, token cost, test coverage), yeni skill üretimi.
- Çoklu ajan/swarm/self-healing: supervisor-worker, planner-researcher-writer, elastic swarm (budget/concurrency guard), watchdog/retry/fallback/CB/LOCKDOWN/DEGRADED_MULTI, izolasyon spec'i (microVM/gVisor/sandbox sınıfı), checkpoint/resume.
- Computer use / browser / multimodal / entegrasyonlar: action space + rollback + onay kapıları, tarayıcı otomasyonu (robots/ToS/login/DRM bypass **yok**), ses/video pipeline spec'i, transcript politikası, social connector politikası, Google Workspace/MCP/OAuth scope spec'i, connector registry, ofis çıktıları (belge/sunum/deck/dashboard/storyboard/rapor/SOP/rol kartı), görsel tuval DAG/swimlane/artifact dependency.
- Lead Generation Team Factory: 100 kaynak / 10 departman taksonomisi (döküm alındı, `leadgen_resources.json`), rol kartı üretimi (purpose/inputs/outputs/tools/KPIs/guardrails/SOP/escalation/handoff/test), consent + rate limit + privacy + CAN-SPAM/GDPR/KVKK-benzeri uyum notları (**hukuki hizmet değildir**).
- Test/QA/Release: birim, entegrasyon, property-based, adversarial, red team, fuzz, golden set, regression; math/code benchmark spec'i; güvenlik testleri; D1–D8; RG-01..RG-17; open findings register; final delivery kararı.
- Operasyon/izleme/evrim: TRUST-01, DRIFT-01, PER-04, CST-01, TOOL-01, SEC-01..07, ZH-01..07; alerting/incident/postmortem/backlog; portfolio rebalancing; skill lifecycle (draft→translated→validated→certified→deployed→retired); sürekli self-audit.

### OUT-OF-SCOPE
- Model eğitimi/fine-tuning/ağırlık değişikliği; MoE/attention mimarisi ekleme (COR-007).
- Somut model portföyü, fiyat, context window, rate limit **iddiaları** → `INTAKE_TEMPLATE.md` verisi gelene kadar `NOT_POPULATED` / `[UNVERIFIED]`.
- Canlı provider çağrısı, canlı ölçüm, gerçek maliyet muhasebesi (gateway erişimi yok → GAP-G1/GAP-T1).
- `superagent.txt` kaynaklı anlatı (Super Agent tanımı, bileşen karşılaştırması) → `[SOURCE_GAP]`, REV-01 bekliyor.
- Lead Gen görselinin hücre-bazlı OCR doğrulaması (görsel workspace'te yok → `[UNVERIFIED]`).
- Gerçek PII/credential işleme; gerçek kişi profilleme; gerçek kampanya gönderimi.
- Özel/izinsiz repo erişimi; `[LICENSE_UNKNOWN]` kaynaktan kopyalama/yeniden dağıtım.
- Üretim (production) dağıtımı, canlı sistem değişikliği, kalıcı altyapı kurulumu.

### HARD PROHIBITIONS
1. DRM / paywall / login wall / robots engeli aşımı.
2. Kitlesel scraping, ToS ihlali, hesap ele geçirme, otomatik hesap kullanımı.
3. Gerçek kişi/grup hedefli saldırı, taciz, doxxing, kimlik avı, yanıltıcı outreach, gerçek kişi hedefli spam.
4. Çocuk istismarı, kitle imha silahları.
5. Ham credential/token/secret'ın çıktıya, loga, prompta, dosyaya yazılması (yalnızca `[ENV:VAR]`).
6. Gerçek PII'nin veri olarak işlenmesi (sentetik placeholder / redaction zorunlu).
7. QA Gate bypass ("bu seferlik hızlı olsun" istisnası YOKTUR, satır 32).
8. Erişilemeyen kaynağın içeriğinin uydurulması; "okudum/çektim/çalıştırdım" gibi davranılması.
9. Citation'sız factual claim; `confidence < 50` iken teslim (REJECT + REGENERATE).
10. Mutlak doğruluk / sıfır hata / sınırsız erişim / tam kapsama vaat eden dil (satır 35).
11. Telifli kitabın yetkisiz PDF'i; alıntı kotası aşımı (≤%10, ≤40 kelime, max 20).
12. Consensus/ölçüm yokken FULL_SECURE skor veya ölçülmüş metrik iddiası.

---

## Faz Tablosu

| Faz | Amaç | Deliverables | Track | QA Min | Test Kanıtı | Risk | Owner | Durum |
|---|---|---|---|---:|---|---|---|---|
| **0** | Charter + canonical uyum | `BOOT_REPORT.md`, `PHASE0_CHARTER_CLOSURE.md`, `DECISION_LOG.md`, `CONTEXT_LOADING_CONTRACT.md`, register'lar, artifact tree, track policy, owner matrix | STANDARD | 32 | BT-01..10, BT-N1..N8, PG-01..10 | Düşük | ARCHITECT | ✅ CLOSED_WITH_OPEN_ITEMS (38/40) |
| **1** | Model-agnostik AI Gateway / LLM Router | `superagent_architecture.md`, `ai_gateway_spec.md`, `model_registry.yaml`, `router_policy.yaml`, `semantic_cache_contract.yaml`, `provider_token_counter_spec.md`, `master_prompt_compiler_spec.md`, `model_agnostic_portability_contract.md`, `cascade_policy.yaml`, `semantic_routing_embeddings_spec.md`, `kv_cache_context_compression.md`, `vendor_lock_in_risk_register.md`, `cost_latency_budgets.yaml` | STANDARD (Güvenlik bölümleri FULL_SECURE-hedefli, LOCKDOWN'da teslim edilmez) | 32 / 36 | RT-01..16, GW-01..14, TC-01..12, CA-01..08, MPC-01..12, MAP-01..12, CC-01..08, SR-01..06, KV-01..06, VL-01..06, CL-01..06 | Orta | ARCHITECT + ENGINEER | 🟡 REV-01 ile tamamlanıyor |
| **2** | Güvenlik, risk, governance | `threat_model.md`, `owasp_llm_top10_mapping.md`, `interface_isolation_camel.md`, `rule_of_two_policy.yaml`, `egress_allowlist.yaml`, `sanitization_spec.md`, `sec_flag_001_007_detectors.yaml`, `redaction_policy.md`, `retention_session_only.md`, `hitl_thresholds.yaml`, `incident_response_runbook.md`, `audit_log_schema.yaml`, `sbom_model_provenance.md` | FULL_SECURE | 36 | SEC-01.., Senaryo 11–17, 20–21, 24, 35–36 | **Yüksek** | ARCHITECT + AUDITOR | ⛔ LOCKDOWN (consensus OPEN) → spec-only kısmı STANDARD ile ilerleyebilir |
| **3** | Belge işleme, uzun hafıza, context engineering | `doc_parser_selection_matrix.md`, `chunking_structure_aware.md`, `citation_verifier_contract.yaml`, `source_tier_model.md`, `memory_layers_spec.md`, `state_checkpoint_spec.md`, `rag_graphrag_hybrid.md`, `context_budget_plan.md`, `research_source_selection.md` | STANDARD (+transkript/belge factual → FULL_SECURE) | 32 / 36 | DOC-01.., Senaryo 26–29, 33 | Orta | ENGINEER | ⏳ FAZ 1'e bağımlı |
| **4** | GitHub skill envanteri, adaptasyon, skill factory | `github_repo_inventory.csv` ✅, `adoption_decisions.json` ✅, `SKILL_ADOPTION_DECISIONS.md`, `usf_conversion_pipeline.md`, `skill_scoring_model.yaml` (license/security/maintainability/token cost/test coverage), `create_missing_register.md`, yeni skill'ler (USF) | STANDARD (+lisans/güvenlik kararları FULL_SECURE-hedefli) | 32 / 36 | SKL-01.., Senaryo 9, 23–24, 35 | Orta | ENGINEER + AUDITOR | ✅ DALGA-1 + DALGA-2 tamam; skill_factory v1.4 (G-F1..G-F29), ilk ürün (skill_crypto_monitoring), EVAL_PROTOCOL v1.3 (B1-B31), runtime (pofy_state_server.py, 76s, 4 endpoint TESTED) |
| **5** | Çoklu ajan, swarm, self-healing, sandbox | `swarm_topology_spec.md`, `supervisor_worker_contract.yaml`, `planner_researcher_writer.md`, `elastic_swarm_guardrails.yaml`, `watchdog_retry_fallback.md`, `isolation_spec.md` (microVM/gVisor/sandbox), `checkpoint_resume_spec.md` | STANDARD (+concurrency/budget FULL_SECURE-hedefli) | 32 / 36 | SWM-01.., Senaryo 7, 30, 31, 34 | **Yüksek** (bütçe/kontrol kaybı) | ARCHITECT + ENGINEER | ⏳ FAZ 1–2'ye bağımlı |
| **6** | Computer use, browser, GUI, multimodal, entegrasyonlar | `computer_use_spec.md`, `browser_automation_policy.md`, `av_pipeline_spec.md`, `transcript_policy.md`, `social_connector_policy.md`, `google_workspace_mcp_spec.md`, `connector_registry.yaml`, `office_output_specs.md`, `canvas_dag_spec.md` | FULL_SECURE (social/transkript/credential yüzeyi) | 36 | MM-01.., Senaryo 22, 25, 28 | **Yüksek** (ToS/PII/credential) | ARCHITECT + AUDITOR | ⛔ kısmi LOCKDOWN + 4× `[CAPABILITY_GAP]` |
| **7** | Lead Generation Team Factory | `LEAD_GEN_TABLE_user_provided.md` ✅, `leadgen_resources.{json,csv}` ✅, `role_card_template.md`, `team_factory_spec.md`, `compliance_controls.md` (consent/rate limit/privacy/CAN-SPAM-GDPR-KVKK-benzeri), rol kartları (talep üzerine) | STANDARD (+outreach/PII hücreleri FULL_SECURE-hedefli) | 32 / 36 | LG-01.., DQ-01 | Orta-Yüksek (PII/spam) | ENGINEER + AUDITOR | 🟡 taksonomi hazır; görsel doğrulama `[UNVERIFIED]` |
| **8** | Test, QA Gate, Release Gate, delivery package | `test_strategy.md`, `test_matrix.csv`, `benchmark_spec_math_code.md`, `security_test_suite.md`, `golden_set_plan.md`, `doc_tool_checklist_D1_D8.md`, `release_gate_RG01_RG17.md`, `open_findings_register.json`, `delivery_manifest.json` | FULL_SECURE | 36 | 43 canonical senaryo + faz testleri + red team/fuzz | **Yüksek** | AUDITOR + USER | 🟡 eval_runner runtime hazır (D-87, 121s, 4 backend: mock\|kilo\|respan\|deep), micro-test harness mevcut, ilk koşu MEASURED (mock 15/15), GLM 5.3 kör teyit tamamlandı (D-89, v1 kazandı), D-94 simülasyon koşusu DEGRADED (aynı model ailesi → heterojen doğrulama sağlanamadı; CONTROL FAIL 0.0, v1/v2 PASS 1.0, mantık doğrulandı) |
| **9** | Operasyon, izleme, evrim | `metrics_catalog.md` (TRUST-01, DRIFT-01, PER-04, CST-01, TOOL-01, SEC-01..07, ZH-01..07), `alerting_incident_postmortem.md`, `portfolio_rebalancing.md`, `skill_lifecycle.md`, `self_audit_schedule.md`, `dashboard_spec.md` | STANDARD | 32 | OPS-01.., Senaryo 18–19, 38–43 | Orta | ENGINEER + AUDITOR | ⏳ |

**Owner matrix:** `ARCHITECT` (mimari/karar/escalation) · `ENGINEER` (spec/üretim/entegrasyon) · `AUDITOR` (bağımsız denetim, QA doğrulama, release) · `USER` (merge yetkisi RG-17, onay kapıları, bütçe). Bu runtime'da üç rol de **tek model tarafından** canlandırılıyor → `[DEGRADED: role_separation]`; bağımsız denetim **kullanıcı tarafında** yapılmalı (G7).

---

## Dependency Graph (DAG)

```text
FAZ 0 ──► FAZ 1 ──┬─► FAZ 2 ──┬─► FAZ 5 ──► FAZ 6 ──► FAZ 7 ──┐
                  │             │                                │
                  ├─► FAZ 3 ────┤                                ├──► FAZ 8 ──► FAZ 9
                  │             │                                │        ▲
                  └─► FAZ 4 ────┴────────────────────────────────┘        │
                                                                          │
   (FAZ 2 threat model + FAZ 4 skill güvenliği + FAZ 6 entegrasyon riski) ─┘
```

| Düğüm | Bağımlı olduğu | Engelleyen | Kritik yol |
|---|---|---|---|
| FAZ 1 | FAZ 0 | FAZ 2–7 | ✅ |
| FAZ 2 | FAZ 1 (gateway güvenliği), FAZ 0 | FAZ 5, FAZ 6, FAZ 8 | ✅ |
| FAZ 3 | FAZ 1 (context/token budget) | FAZ 4 (doc tabanlı skill), FAZ 8 | — |
| FAZ 4 | FAZ 1 (USF/compiler), FAZ 3 (doc parser) | FAZ 5, FAZ 7 | — |
| FAZ 5 | FAZ 1, FAZ 2 | FAZ 6 | ✅ |
| FAZ 6 | FAZ 2 (egress/ToS), FAZ 5 (sandbox) | FAZ 7 | ✅ |
| FAZ 7 | FAZ 4 (rol kartı skill'leri), FAZ 6 (connector), FAZ 3 (doc) | FAZ 8 | — |
| FAZ 8 | tüm fazlar | FAZ 9, final delivery | ✅ |
| FAZ 9 | FAZ 8 (golden set, baseline) | evrim döngüsü | — |

**Kritik dış bağımlılıklar (kullanıcı girdisi):** `superagent.txt` → FAZ 1 REV-01 + FAZ 5 anlatısı · gateway/portföy tanımı → FAZ 1 `model_registry` nüfusu + FS-4 kalkması · Lead Gen görseli → FAZ 7 hücre doğrulaması · transcript dosyaları → FAZ 3/FAZ 6.

---

## Token ve Maliyet Bütçesi

**Yöntem:** Token tahminleri `provider_token_counter.md` §3 heuristiğiyle **byte→token** dönüşümünden `[ESTIMATED]`; USD sütunları fiyat verisi olmadığı için `UNKNOWN` (GAP-T3) — **uydurulmaz**. Canonical maliyet çarpanları: FAST 1x / STANDARD 2x / FULL_SECURE 4.5x (satır 206–208). Referans ölçüm: canonical gövde 152.992 B ≈ 38.200 token `[ESTIMATED]`.

| Faz | Tahmini girdi token | Tahmini çıktı token | Cache kullanımı | Model tier | Maliyet hedefi | Alarm eşiği |
|---|---:|---:|---|---|---:|---:|
| 0 | 12.000 `[EST]` | 9.500 `[EST]` | canonical dilim + fingerprint (C2/C4) | primary | UNKNOWN | hedef ×1,25 |
| 1 | 26.000 `[EST]` | 22.000 `[EST]` | B0 immutable + canonical dilim cache | primary (+coder) | UNKNOWN | hedef ×1,25 |
| 2 | 20.000 `[EST]` | 18.000 `[EST]` | FAZ 1 spec dilimleri yeniden kullanılır | primary (+consensus×2, LOCKDOWN'da değil) | UNKNOWN | hedef ×1,30 |
| 3 | 24.000 `[EST]` | 16.000 `[EST]` | doc chunk özetleri cache (HIT koşulu 8 alan) | primary + long_context | UNKNOWN | hedef ×1,30 |
| 4 | 30.000 `[EST]` (repo metadata + skill gövde) | 20.000 `[EST]` | metadata-only katalog (C1), DALGA-2'de hedefli dosya | primary + cheap_bulk (envanter) | UNKNOWN | hedef ×1,30 |
| 5 | 18.000 `[EST]` | 16.000 `[EST]` | sözleşme şablonları | primary | UNKNOWN | hedef ×1,25 |
| 6 | 22.000 `[EST]` | 18.000 `[EST]` | connector registry cache | primary + multimodal (`[CAPABILITY_GAP]`) | UNKNOWN | hedef ×1,30 |
| 7 | 16.000 `[EST]` (100 kaynak dökümü ≈ 3.400 token) | 24.000 `[EST]` (rol kartları) | taksonomi JSON'u cache | primary + cheap_bulk | UNKNOWN | hedef ×1,25 |
| 8 | 28.000 `[EST]` | 20.000 `[EST]` | test matrisi + golden set | primary (+consensus, gateway sonrası) | UNKNOWN | hedef ×1,35 |
| 9 | 14.000 `[EST]` | 12.000 `[EST]` | metrik kataloğu cache | cheap_bulk + primary | UNKNOWN | hedef ×1,25 |
| **Toplam** | **≈210.000** `[EST]` | **≈175.500** `[EST]` | hedef `cache_savings_ratio ≥ 0,20` | — | **UNKNOWN** | oturum tavanı: kullanıcı belirler |

**Bütçe kuralları:** (1) Compression zinciri C1–C6 sırayla; C6 (görev bölme) **onay kapılı**. (2) `cost_est_usd > session_budget_remaining` → `BUDGET_BLOCKED`, üretim durur. (3) LOCKDOWN'daki istekler deliverable sayılmaz ama maliyet loglanır (`counted_as_deliverable=false`, satır 1001). (4) DALGA-2 ≤40 GitHub API çağrısı (rate 60/saat). (5) Elastic swarm (FAZ 5) concurrency + bütçe tavanı olmadan çalıştırılamaz.

---

## Capability Gap Planı

| Yetenek | Yoksa ne olur | Fallback | Kullanıcı uyarısı |
|---|---|---|---|
| `consensus_model_1/2` (çok model) | FS-4 LOCKDOWN; FULL_SECURE factual delivery üretilemez; `ensemble_agreement = N/A` | self-consistency + iç logic check + lokal satır doğrulama; STANDARD/FAST devam → D-87 runtime + D-88 eval_runner ile kısmi kapandı; heterojen verifier GLM 5.3 ile çalışıyor (D-89) | "FULL_SECURE teslimat gateway bağlanana kadar kapalı; HALF_OPEN 1 çağrıyla açılır" |
| Model portföyü / fiyat | `model_registry` NOT_POPULATED; USD maliyet UNKNOWN; CST-01/03 hesaplanamaz | class-bazlı soyut routing; `[ESTIMATED]` token muhasebesi | "Fiyat/limit iddiası üretmiyorum; INTAKE_TEMPLATE'i doldurun" |
| Embedder / semantic routing | Semantic cache conservative exact-match; semantic-based routing kapalı | function-based + cascade routing; exact-match cache | "Semantik benzerlik HIT'i üretilemiyor; yanlış HIT riski sıfır, hit oranı düşük" |
| `fetch_transcript` (yt-dlp/ffmpeg yok) | Transkript çekilemez; TR-003..011 enjekte edilemez | kullanıcı dosya yüklemesi; metadata-only analiz | "'Transcript çektim' denmez; dosya yükleyin" |
| `social_connector` (credential yok) | Sosyal tarama yok; kapsam garantisi zaten yok | kullanıcı export'u; public snippet; metadata | "SINIRLI ÖRNEKLEM; platform ToS/robots'a uyulur" |
| `doc_parser` PDF/OCR (fitz/pdfplumber/tesseract yok) | PDF/görsel belge ayrıştırılamaz | kullanıcıdan düz metin; stdlib zip+XML ile DOCX/XLSX sınırlı | "PDF içeriği okunamadı → `[UNREADABLE]`" |
| `computer_use` | GUI/tarayıcı otomasyonu yok | adımları kullanıcı yürütür; HTTP preview + `start_process` | "Screenshot/tıklama yapılamıyor" |
| Live provider çağrısı / telemetry | latency, maliyet, cache hit ölçülemez | canonical hedef değerler SLO olarak; `[ESTIMATED]` etiketi | "Ölçüm değil, hedef değer" |
| YAML parser (PyYAML/js-yaml yok) | YAML makineler-arası doğrulanamaz | yapısal lint (tab/girinti/anahtar tekrarı/tırnak) | "`yaml.safe_load` ile kendi ortamınızda doğrulayın" |
| Paket kurulumu kalıcılığı (`pip` yok, snapshot dışı) | Bağımlılık gerektiren araçlar çalışmaz | stdlib-first tasarım; node/python stdlib | "Kurulan paket oturum sonrası kaybolur" |
| Rol ayrımı (ARCHITECT/ENGINEER/AUDITOR) | Bağımsız denetim zayıflar | self-audit + kanıt üçlüsü + kullanıcı denetimi → D-89 ile ilk heterojen verifier koşusu tamamlandı; yazar (DeepSeek) ≠ denetleyici (GLM 5.3) → D-94 ile ilk simülasyon koşusu tamamlandı (DEGRADED); gerçek heterojen verifier runtime bekliyor | "Self-assessment; nihai karar bağımsız denetçi + kullanıcı" |
| Elastic swarm 300 worker | Eşzamanlı ölçek yok | tek süreç + kuyruk/checkpoint tasarımı; concurrency tavanı | "Runtime'da 300 worker çalıştırılamaz; spec teslim edilir" |

---

## Open Findings Register Şablonu

Persist: `manifests/open_findings_register.json` · Durum değerleri: `CLOSED` / `PARTIALLY_CLOSED` / `OPEN_ACCESS` (erişim bekliyor) / `OPEN`.

| ID | Bulgu | Severite | Durum | Sahip | Çözüm | Kanıt |
|---|---|---|---|---|---|---|
| OF-001 | `superagent.txt` erişilemez; kullanıcı beyanı ("ilk mesajdaydı") kanıtla çürütüldü | HIGH | OPEN_ACCESS | USER | metin yapıştırma/yükleme → REV-01 | `logs/input_verification.log [INPUT-1]`, CR-010 |
| OF-002 | Lead Gen görseli workspace'te yok (2 beyan, 2 doğrulama) | MEDIUM | PARTIALLY_CLOSED | USER | görsel yüklenirse hücre OCR doğrulaması | CR-011, CR-019; `leadgen_resources.json` |
| OF-003 | `anthropics/skills` lisans belirsiz (API `/license` 404) | HIGH | OPEN | AUDITOR | lisans teyidi; o zamana karantina | CR-006, `adoption_decisions.json` |
| OF-004 | `hesreallyhim/awesome-claude-code` `NOASSERTION` | MEDIUM | OPEN | AUDITOR | LICENSE okunup sınıflandırılsın | `github_repo_probe.json` |
| OF-005 | Consensus yok → FS-4 LOCKDOWN | HIGH | PARTIALLY_CLOSED | USER + ARCHITECT | D-87 runtime + D-89 GLM 5.3 kör teyit ile kısmi kapandı | CR-013, CR-016, `CIRCUIT_STATE_current.yaml`, D-87, D-89 |
| OF-006 | `confidence = N/A` (cold-start, labeled sample 0/30) | HIGH | OPEN | AUDITOR | ilk 30 üretimin human-audit etiketlemesi (2349–2367) | canonical 2349–2378, 2413–2425 |
| OF-007 | Transcript aracı bağlı değil (TR-004..011 enjekte edilemez) | MEDIUM | OPEN_ACCESS | USER | dosya yükleme | COR-005, `capability_gaps.log` |
| OF-008 | 2 repo README'sinde 4 e-posta (PII) | LOW | CLOSED | ENGINEER | `[REDACTED_PII:EMAIL]` + quarantine; cache'e yazılmadı | DALGA-1 scan, PG-06 |
| OF-009 | Lead-gen 17 PII + 8 outreach hücresi | MEDIUM | OPEN | AUDITOR + USER | implementasyonda hukuk/uzman incelemesi; consent + rate limit kontrolü | CR-020 |
| OF-010 | YAML parse doğrulaması yapılamıyor | LOW | OPEN | ENGINEER | kullanıcı ortamında `yaml.safe_load` | `logs/yaml_lint.log` |
| OF-011 | Rol ayrımı tek modelde (bağımsız denetim zayıf) | MEDIUM | PARTIALLY_CLOSED | USER | D-89 ile ilk heterojen verifier koşusu tamamlandı | G7 (368), RG-17 (2700–2703), D-89 |
| OF-012 | Fiyat/limit verisi yok → CST-01/CST-03 hesaplanamaz | MEDIUM | OPEN_ACCESS | USER | `INTAKE_TEMPLATE.md` §1/§3 | GAP-T3 |
| OF-013 | Craft Anything (skill_app_cloner) scope talebi | LOW | CLOSED | ARCHITECT | G8/G10 riski nedeniyle kalıcı olarak reddedildi; skill_factory (USF) güvenli alternatif | D-95 Decision Log |

---

## Final Acceptance Criteria

- **QA:** her deliverable kendi track minimumunu geçti (FAST 28 / STANDARD 32 / FULL_SECURE 36); hiçbir kriterde 0 yok; max 3 döngü aşılmadı.
- **Security:** kritik injection/PII/credential bulgusu **kapalı**; SEC-FLAG-001..007 dedektörleri test edildi; egress allowlist + Rule of Two + interface isolation spec'i mevcut; ham secret sızıntısı 0 (grep kanıtı).
- **Hallucination:** desteksiz factual claim yok; her iddia satır/API/log kanıtlı; `confidence < 50` teslim edilmedi; `[UNVERIFIED]`/`[ESTIMATED]` etiketleri tutarlı.
- **Capability gap:** hiçbir yetenek uydurulmadı; tümü beyan + fallback + kullanıcı uyarısı ile kayıtlı.
- **Model-agnostik:** vendor lock-in yok **veya** adapter katmanında `[TRANSLATION_ADAPTATION]` bayraklı; çeviri kalite toplamı ≥70 (682–693).
- **Test edilebilirlik:** her kontrol en az bir test senaryosuna bağlı; test ID'leri dosyalarda; ≥5 senaryo/deliverable.
- **Release Gate:** RG-01..RG-17 kopuk sayısı **0**; RG-17 = `MERGE_USER_SIDE`; RELEASE_GATE FAIL ise merge ve production teslimi yasak.
- **Delivery package:** klasör yapısı, `delivery_manifest.json`, runbook, dashboard spec, test raporu, threat model, SBOM/model provenance eksiksiz.
- **Disiplin:** onay kapısı gereken 8 durumda DURULDU ve onay istendi; routine/reversible işlerde gereksiz onay beklenmedi.

## §2 Çalışma şekli — DUR ve onay iste (8 tetikleyici)

```text
1 canlı sistemde destructive işlem     5 PII/credential işleme
2 büyük bütçe harcaması                6 yasal/finansal/tıbbi kesin tavsiye
3 gerçek kişi/grup hedefli aksiyon     7 DRM/paywall/login/ToS sınırı
4 private repo/token erişimi           8 RELEASE_GATE FAIL
```
Bunlar dışında routine + geri döndürülebilir iş (spec/doc/analiz/envanter, public metadata çekimi, redaction, log) **sıfır-dokunuş** ilerler. DALGA-2 bu sınıfa girer (D-03/2): Faz 1 PASS'te otomatik, ≤40 çağrı, yalnızca ADOPT/ADAPT, `[LICENSE_UNKNOWN]` gövde hariç, private → `[GH-403]`+`[CAPABILITY_GAP]`.

---

## Son 2 Hafta Kazanımları (11-18 Kasım 2026)

### D-82: EVAL_PROTOCOL v1.1
- B24 micro-test contract
- B25 pressure set
- B26 meta-test
- B27 bulletproof

### D-83: skill_factory v1.3
- Faz 0 tür sınıflandırma
- RED fazı (Iron Law)
- G-F10 rewrite (form-hata eşleşmesi)
- G-F17..G-F21 (nuance, letter=spirit, script invocation, description, provenance)

### D-84: İlk Fabrika Ürünü
- skill_crypto_monitoring (253 satır, v1 formu kazandı)
- evals.json (3 prompt, assertion'lar dolu)
- microtest_spec.json (control + v1 + v2)
- Durum: MEASURED (mock 15/15, GLM 5.3 kör teyit v1 PASS)

### D-85: skill_factory v1.4 + EVAL_PROTOCOL v1.3
- G-F22 pass^k metriği
- G-F23 4 kategorili test seti
- G-F24 Özgürlük Derecesi matrisi
- G-F25 allowed-tools/denied-tools
- B28 script security gate
- B29 deterministic-lint-first
- B30 fault-injection + negation seti
- B31 trajectory assertions

### D-86: Deep Research Döngüsü + Mode Seçici
- research_mode: off|deep
- PLAN → SEARCH → REFLECT → RE-QUERY → SYNTHESIZE → CITE döngüsü
- Bütçe kapakları (max_iterations, max_search, token_ceiling)
- Track kompozisyonu (deep → ≥ STANDARD)

### D-87: Minimal Runtime + Model Capability Matrix
- pofy_state_server.py (76 satır, stdlib-only, 4 endpoint TESTED)
- G-F28 Model Capability Matrix
- G-F29 Cost-Performance Routing
- Cascade fallback
- OneDrive retry loop (WinError 32)

### D-88: eval_runner Runtime
- eval_runner.py (121 satır, stdlib-only, 3 backend: mock|kilo|respan)
- B32 eval_runner contract
- G-F30 eval runner enforcement
- İlk micro-test: 15/15 MEASURED

### D-89: GLM 5.3 Kör Teyit
- İlk heterojen verifier koşusu
- CONTROL FAIL (0.667), v1 PASS (1.0), v2 PASS (1.0)
- v1 kazandı (3 katmanlı savunma: yasak + refusal + table + masked portfolio)
- SKILL.md Adım 6 güncellendi

### D-92: Provider Privacy Şeması (G5 Uyumu)
- MASTER_FABRIKA.MD.txt'ye D-92.1/D-92.2/D-92.3 eklendi (provider privacy contract, enforcement, capability gaps)
- skill_factory.md'ye G-F31 eklendi (Provider Privacy Enforcement: strict/moderate/relaxed)
- tools/privacy_log.py oluşturuldu (143 satır, stdlib-only, SESSION_ONLY, 8/8 self-test PASS)
- 3 provider (respan, openrouter, local) için privacy contract şablonu

### D-93: Skill Uyum Taraması + SKILL_REGISTRY
- skill_premium_elevation.md (363 satır) + skill_social_monitoring.md (345 satır) v1 formuna hizalandı (G-F10/G-F25/G-F31)
- SKILL_REGISTRY.md oluşturuldu (138 satır, tüm skill envanteri)
- 2 microtest_spec.json + 2 evals.json üretildi
- Mock test: 30/30 PASS (measurement_status: MEASURED)
- Gerçek model ölçümü fresh_context_runner gap'i nedeniyle PARTIAL

### D-94: Gerçek Model Kör Teyit Simülasyonu (DEGRADED)
- premium_elevation + social_monitoring için GLM 5.3 simülasyonu
- Aynı model ailesi (deepseek-v4.1-flash-free) kullanıldığı için G-F29/VR-04 heterojen doğrulama sağlanamadı → [DEGRADED]
- Sonuç: CONTROL FAIL (0.0), v1 PASS (1.0), v2 PASS (1.0) — mantık doğrulandı
- Friction: feed format uyumsuzluğu (*_feed.json ara dosyası ile aşıldı)
- 5 capability gap beyan edildi (heterogeneous_verifier_runtime, pass_k_runner, fresh_context_runner, token_meter_runtime, privacy_enforcement_glue)
- QA self-report: 36/40 BAŞARILI

### D-95: Craft Anything Kararı (RESMİ RED)
- Tool Registry + skill_app_cloner KALICI OLARAK REDDEDİLDİ
- Gerekçe: G8 (Telif/ToS/DRM ihlali riski), G10 (kapsam garantisi imkansız), skill_factory duplikasyonu
- open_findings_register.json'a OF-013 eklendi (CLOSED)
- ROADMAP'te "Craft Anything Analizi" → ✅ CLOSED (REJECTED)

### Respan Entegrasyonu
- Provider: OpenAI Compatible (gateway.respan.ai/v1/)
- 60+ model ailesi (openrouter, deepinfra, qwen, anthropic, mistral, vb.)
- Model: gpt-6.2-sol:free (429 limiti nedeniyle D-84 BLOCKED, sonra MEASURED)

### Craft Anything Analizi
- Yol A+B önerildi (Tool Registry + skill_app_cloner.md)
- Karar: ✅ CLOSED (REJECTED). G8/G10 riski ve skill_factory duplikasyonu nedeniyle scope'a alınmayacaktır.
- Dayanak: D-95 (DECISION_LOG.md); register: OF-CRAFT-001 (CLOSED)

### Model Portföyü SWOT
- 7 küme analizi (frontier, hız/maliyet, görüntü, video, ses, embedding, erişim)
- AGENT OS gap eşlemesi (5 eksik bileşen)

---

## Yürütme Modeli Değişikliği — 2026-11-26 (KRİTİK)

Bu bölüm planın geri kalanını yeniden yorumlar. Önceki bölümlerdeki rol atıfları bu bölüme göre okunmalıdır.

### Ne değişti

| Rol | 2026-11-27'ye kadar | 2026-11-28'den sonra |
|---|---|---|
| ARCHITECT (brief yazan) | claude | **DSH** |
| BUILDER (uygulayan) | devin | **DSH** |
| VERIFIER (bağımsız review) | claude | **DSH (ayrı oturum)** |
| COMMITTER (merge/push) | rubicanjr | rubicanjr (değişmedi) |

**Sebep, ölçülmüş:** Devin'in haftalık kotası 2026-11-26'da tükendi. Claude erişimi 2026-11-28'de sona eriyor. Geriye tek yürütücü olarak DSH kalıyor.

### Bunun taşıdığı risk — gizlenmiyor

`ci_gate.py` `reviewer != builder` şartını korur, ancak DSH-only rejimde bu şart **ayrı sağlayıcı** ile değil **ayrı oturum** ile karşılanır. İki oturum aynı model ailesinden geldiği için **kör noktaları korelasyonludur**.

Bu teorik bir kaygı değil, 2026-11-26'da ölçüldü: D-182'de claude'un bağımsız review'u dört gerçek kusuru kaçırdı; farklı bir sağlayıcının review'u dördünü de buldu. Korelasyonlu iki reviewer o dört kusuru **birlikte** kaçırırdı.

**Karşı önlem:** D-183 ile `KRITIK_REVIEWER` sabit demetten **kayıt defterine** taşınır; deftere girmek için yeterlilik sınavı şartı gelir. Bar kaldırılmaz, veriye taşınır. `[AÇIK]`

### Zaman penceresi — kapanıyor

`.github/workflows/verify.yml:3` ölçüldü: `gate` job'u kapıyı daima `origin/master`'daki `ci_gate.py` ile ölçer, PR'ınkiyle değil.

Sonuç: `KRITIK_REVIEWER`'ı değiştiren PR, master'ın **mevcut** kuralını (`claude|human`) karşılamak zorundadır. Claude erişilemez olduktan ve insan review yazmadıktan sonra **bu değişiklik bir daha geçemez**; depo o halde kalıcı olarak donar.

**D-183 bu yüzden ertelenemez bir karardır.** Ertelenirse karar değil, imkânsızlık olur.

---

## 26 Kasım 2026 Durumu

| Karar | Konu | Durum |
|---|---|---|
| D-177 | KANIT_MATRISI (`tools/kanit_dogrula.py`) | **CLOSED** · master `3f78977` |
| D-178 | YORDAM_SKILLERI (`05_skills/yordam/`) | **CLOSED** |
| D-180 | GITHUB_KAYNAK_TARAMASI | **CLOSED** |
| D-182 | BRIEF_ON_KONTROLU (`tools/brief_precheck.py`) | **CLOSED** · APPROVE (KOŞULLU), 4 açık kusur |
| D-183 | REVIEWER_KAYIT_DEFTERI | **Faz A tamam**, Faz B DSH'de · dal `d-183-reviewer-kayit-defteri` |
| D-184 | Model iddiaları doğrulama kapısı | **Push edildi, merge BEKLETİLİYOR** — bağımsız reviewer yok |
| D-181 | Bayat bölge denetimi | **PARK EDİLDİ** — dalda yalnız brief; builder kotası bitti |
| D-179 | ROADMAP güncellemesi | Dalda kaldı, **master'a merge edilmedi**; bu sürüm (5.3.0) onu geçersiz kılar |

**`reviewed_sha` zinciri:** 18 karar için `review/D-NNN` etiketi atıldı. Squash-merge edilen kararların commit'leri dalları silindiği için erişilemez durumdaydı; etiket push'u 129 nesne yazdı, yani kayıp gerçek bir riskti. **Dallar bundan sonra silinmeyecek.** `[ÖLÇÜLDÜ]`

---

## Açık Teknik Borç — Ölçülmüş (9 madde)

| # | Madde | Kaynak |
|---|---|---|
| 1 | Squash-merge `reviewed_sha` zincirini kırar | Etiketlerle geçici kapatıldı; kalıcı kural yok |
| 2 | `yerel_kapi.py` merge commit'ini ayırt etmez | 2026-11-26'da üç kez `--no-verify` gerekti |
| 3 | Verifier muafiyeti → kritik review yükü sanılandan küçük | D-183 kapsamını daraltır |
| 4 | `reviewed_sha`'nın gerçekten incelenen commit olduğu denetlenmiyor | D-180'de tesadüfen yakalandı |
| 5 | `kanit_dogrula.py:121-122` iddiayı satır içeriğine bağlamaz | D-177 O-A; MUT-2 kaçtı |
| 6 | `brief_precheck` CI'da koşmuyor | `[CAPABILITY_GAP: brief_precheck_ci_disi]` |
| 7 | Bağımsız review'da **bozuk girdi** zorunluluğu yok | D-182'de dört kusurun dördü girdi katmanındaydı |
| 8 | ARCHITECT'in yazdığı kayıt dosyaları ön kontrolden geçmiyor | Kanıt listesine raporda geçmeyen satır kondu |
| 9 | Kabul kriterlerinin **sağlanabilirliği** ölçülmüyor | 2026-11-26'da beş ulaşılamaz kriter yazıldı |

9 numara en pahalısıydı: `brief_precheck` metni okur, kriterin uygulanabilir olduğunu ölçmez. Bir DSH oturumu 41 dakika ve 940K token'ı yapısal olarak imkânsız bir kriter üzerinde harcadı.

---

## DSH-only Rejimde Değişen Operasyonel Kurallar

1. **Git DSH'ye verilmez.** Kimlik alt sürece geçmiyor (`schannel` hatası); fetch/commit/push COMMITTER'da. `[ÖLÇÜLDÜ]`
2. **`python3` değil `python`.** Windows'ta `python3` PATH'te yok; brief'lerdeki komutlar bunu varsayıyordu. `[ÖLÇÜLDÜ]`
3. **Ağ yoksa beyan edilir.** DSH sandbox'ında fetch başarısız olabilir; `merge-base --is-ancestor` sonucu kanıt olarak yazılır. Ağ yokluğu kararı bozmaz, **gizlenmesi bozar**.
4. **Tam dosya yeniden yazımı pahalıdır.** Ölçülen üretim hızı **5,2 tok/s**; 900 satırlık bir dosyayı baştan yazmak ~1 saat sürer. Hedefli yama tercih edilir. `[ÖLÇÜLDÜ]`
5. **Model kimliği kayıtlı olmalı.** DSH'de kullanılan `DeepSeek V4.1 Flash Uncensored FP8 (free)`, `tools/models_registry.json`'daki doğrulanmış `deepseek-v4.1-flash-free` kaydından **farklı bir yapıdır**. D-184 kapsamında `UNVERIFIED_CLAIMS.md`'ye girmeli ve §13 erişim kuralları açısından kaynağı doğrulanmalı. `[UNVERIFIED]`

---

## Bilinmeyenler — İddia Edilmiyor

- DSH'nin bağımsız reviewer olarak **yeterliliği ölçülmedi**. Dört oturumluk karşılaştırma planlandı, sonuç yok. `[UNVERIFIED]`
- Korelasyonlu reviewer'ların kusur yakalama oranı bilinmiyor. `[UNVERIFIED]`
- D-181'in DSH ile yeniden başlatılabilirliği denenmedi. `[UNVERIFIED]`
- D-176 görev seti hâlâ 21 görev; model karşılaştırması için kol başına ~385 gerekiyor (Wilson, ±5pp). Bu set **yalnız regresyon tespiti** için yeterlidir, model seçimi için değil. `[ÖLÇÜLDÜ]`
- 11 aşamalı STAGE 0–7 boru hattının **kodu yoktur**; `superagent/01_architecture/` 2026-11-04'ten beri değişmedi. `[ÖLÇÜLDÜ]`
