# Super Agent Yol Haritası Uygulama Planı

**Versiyon:** 5.4.5 · **Üretim:** 2026-11-04 · **Son güncelleme:** 2026-12-20 · **Track:** STANDARD (plan; uygulama onayı değildir) · **QA min:** 32/40
**Güncel öncelikler:** [20 Aralık durum ölçümü](#durum-ölçümü--20-aralık-2026) ve [14 Aralık yürütme sırası](#güncel-yürütme-sırası--14-aralık-2026). Alttaki D-191 ve faz kayıtları tarihsel dayanak olarak korunur.
**Canonical:** İlk planın satır atıfları o günkü metne aittir (`e3fc9645787f`, 4.777 satır); [sabit repo tabanındaki metin](https://github.com/rubicanjr/AGENT-OS/blob/3d8b332154f945a06f84d9b72ac9a4330dabc5c3/superagent/00_charter/CANONICAL_SOURCES/MASTER_FABRIKA.MD.txt) 5.720 satır, SHA256 `f2a3298e6b474f12b0031c65d49d677e26a0afa7400dd410966b50e0d5ed6311`. Eski satır numarası tek başına yeni metin için kanıt değildir.
**Devre durumu:** İlk plandaki FS-4 LOCKDOWN, [5 Kasım kaydında](03_security_governance/CIRCUIT_STATE_current.yaml#L72-L89) ilgili ortam için kaldırılmıştır. Bu geçmiş kayıt bugünkü ofisin sağlığını veya harici olgusal teslim yetkisini göstermez; soğuk başlangıçtaki güven puanı ayrı koşuldur.
**Etiket:** MODEL_SELF_ASSESSMENT (G7, satır 368) · Merge yetkisi kullanıcıda (RG-17, satır 2700–2703).

---

## Durum ölçümü — 20 Aralık 2026

Ölçüm Devin oturumunda `gh` ve `git` ile yapıldı. Merge ve karar satırları operatöre aittir; bu tablo karar değildir.

| Kalem | Ölçülen durum | Kanıt |
|---|---|---|
| master ve stable | `bd3f0d5`, master push CI başarılı | [PR #70](https://github.com/rubicanjr/AGENT-OS/pull/70) |
| CI çalıştırma | GitHub'ın barındırdığı runner'lar 19 Aralık 19:24'ten beri "job was not started" (faturalama). Self-hosted `agentos` runner yalnız #71'de koştu. | [run 50627627439](https://github.com/rubicanjr/AGENT-OS/actions/runs/50627627439) |
| Branch protection | Özel repo ve ücretsiz planda açılamıyor (HTTP 403). | `gh api .../branches/master/protection` |
| #66 D-213 | İnceleme (yüksek 0) ve karar satırı dalda; head `6f86c7a` CI'da koşmadı. W07, W11, W13 koşulmadı. | [PR #66](https://github.com/rubicanjr/AGENT-OS/pull/66) |
| #67 D-216 | `ef526fc`'de ubuntu ve windows yeşil; bağımsız inceleme yok. | [PR #67](https://github.com/rubicanjr/AGENT-OS/pull/67) |
| #68 D-217 | `62c23f0` inceleme bulguları O-2, O-3, D-2 düzeltmesi; CI koşmadı. `1e3c2a5` incelemesi YÜKSEK 1. | [PR #68](https://github.com/rubicanjr/AGENT-OS/pull/68) |
| #71 D-219 | Self-hosted'da ubuntu ve windows yeşil; inceleme YÜKSEK 4 (raporu dalda yok). | [PR #71](https://github.com/rubicanjr/AGENT-OS/pull/71) |
| #72 D-220 | İnceleme kaydı politikası operatör kararı bekliyor; CI koşmadı. | [PR #72](https://github.com/rubicanjr/AGENT-OS/pull/72) |
| #73 D-221 | Pilot ve runner testleri merge sonrası regresyona alınıyor; CI koşmadı. | [PR #73](https://github.com/rubicanjr/AGENT-OS/pull/73) |
| Belge farkı | D-212 ([#64](https://github.com/rubicanjr/AGENT-OS/pull/64)) 19 Aralık'ta yeşil merge edildi; DECISION_LOG satırı "bekleniyor" diyor. Aşağıdaki sıra 1'deki `cc2fba0` master'da. `manifests/roadmap_state.json` 2026-11-06'da kaldı (tarihsel). | `git branch -r --contains cc2fba0` |

Sıra: (1) CI çalıştırma yolu için operatör kararı (dönem sıfırlanması, public repo ya da D-219 düzeltmesi). (2) D-220 politika kararı. (3) #66, #68, #67, #73 incelemeleri ve kapanışları. Gerçek görev pilotu (sıra 6) bunlardan sonra.

## Güncel yürütme sırası — 14 Aralık 2026

Hedef, masaüstünden tek tıkla açılan canlı ofisten kapsamı belli gerçek bir görev vermek ve sonucu kanıtlarıyla aynı görev kartında operatör kararına getirmek. Her iş için durum, incelenen commit veya PR ve kabul kanıtı kaydedilir.

| Sıra | İş ve durum | Kabul ölçütü |
|---|---|---|
| 0 | Windows ana çalışma klasörü — **TAMAM (2026-12-22 kayıt)**. Kanıt: `04_docs_memory_context/MADDE0_2_KABUL.md` — madde 6/7 zinciri bu klasörden yürüdü. | Günlük kullanım `AGENT-OS-MAIN` üzerinden. Kısayol ve Bridge açılışı Devin raporunda doğrulandı. Arşiv raporunda eski kopyadaki üç okunamayan test dosyası istisna olarak kaldı. |
| 1 | D-204 sağlık kontrolleri — **TAMAM (2026-12-22 kayıt)**. `cc2fba0` PR #57 ile merge edildi; kanıt: `04_docs_memory_context/MADDE0_2_KABUL.md`. | Ek düzeltmeyi bağımsız incele. Yerelde bildirilen 74/74 sonucunu uzak CI kanıtından ayrı kaydet. |
| 2 | D-205 özel modeller — **TAMAM (2026-12-22 kayıt)**. Modeller canlı sahnede, durum yansıması panoda ölçüldü; kanıt: `04_docs_memory_context/MADDE0_2_KABUL.md` (karakter-düzeyi davranış ölçümü madde 5 kapsamında). | `8899` canlı ofiste modeller yüklenir. Bridge’den bir test görevinin durum değişikliği doğru karaktere, karta ve panoya yansır. Windows tarayıcı sonucu ve commit kaydedilir. |
| 3 | Referans ofis düzeni — **TAMAM (2026-12-23 kayıt)**. Kanıt: `04_docs_memory_context/MADDE3_4_KABUL.md`. | Cam toplantı odaları, açık çalışma adaları, orta oturma alanı, mutfak ve resepsiyon, izometrik açılış görünümünde seçilir. Mevcut özel modeller, görev panosu ve etkileşim korunur. |
| 4 | Tek tıkla konsol bağlantısı — **TAMAM (2026-12-23 kayıt)**. Kanıt: `04_docs_memory_context/MADDE3_4_KABUL.md`. | Windows kısayolundan soğuk açılış ve servis yeniden başlatma sonrası Bridge ve konsol otomatik bağlanır. Ham token URL, sayfa kaynağı, tarayıcı depolaması veya loglarda görünmez. Geçersiz oturum reddedilir. |
| 5 | Doğal karakter hareketi — planlandı. | Önce bir karakterde rahat bekleme, yürüme, oturma, klavye kullanma ve kalkma görev durumuna bağlanır. Ayak teması, sandalye ve klavye hizası video ile doğrulanır. Ardından diğer rollere genişletilir. |
| 6 | Gerçek görev pilotu — **KABUL EDİLDİ (2026-12-21, operatör kararı)**. Kanıt: `04_docs_memory_context/PILOT_D209_KABUL.md` — beş kanıt ölçüldü, zincir tam otomatik (D205-A3, verified 14/14). | Ofis talebi, doğrulanmış Builder oturumu ve izole çalışma alanı, aynı denemenin çıktısı ve SHA’sı, Ubuntu/Windows/gate CI sonucu ve bağımsız Verifier kararı aynı kartta izlenir. Merge kararı insanda kalır. |
| 7 | Bilgisayardan bağımsız çalışma — **KABUL EDİLDİ (2026-12-22, operatör kararı)**. Kanıt: `04_docs_memory_context/PILOT_MADDE7_KABUL.md` — T1 bilgisayar-kapalı üretim, T4 acil durdurma ve kapanış töreni canlı ölçüldü; T3/T5 unittest kanıtlı (gap beyanlı). | Mevcut uygun bir uzak worker ile kalıcı kuyruk, kesinti sonrası devam, tekrar sınırı, acil durdurma ve geri alma gerçek bir pilotta sınanır. Bilgisayar kapalıyken çalışma ayrıca kanıtlanır. Ek harcama 0 USD. |
| 8 | Günlük kullanım ve iyileştirme — kapsamı pilot sonuçları belirler. | Model yönlendirme ve kota aşımında davranış, gözlem ve denetim kayıtları, sürüm geri alma ve kalite regresyonu ölçülür. İyileştirme önerileri bağımsız kabulden geçer. |

Ofis arayüzü ile ilk görev pilotunun hazırlığı ayrı ilerleyebilir. Öncelik, tek bir gerçek görevin uçtan uca kanıtıdır. T3 Code görev kartı için tasarım referansıdır. Playwright görsel ve işlevsel tarayıcı kabulü için adaydır. Superpowers’ın sistematik hata ayıklama ve son doğrulama pratiği ile Spec Kit’in kabul ölçütleri mevcut brief akışına uyarlanır. Serena kod navigasyonu, Context7 sürüm odaklı doküman ihtiyacı için adaydır. Paylaşılan diğer Claude Code araçları, MCP örnekleri, router ve çoklu ajan sistemleri belirli bir eksik için lisans, erişim, maliyet ve test faydası doğrulanırsa değerlendirilir.

İlk gerçek görev pilotunda son aday SHA, yerel test çıktısı, GitHub CI ve bağımsız inceleme durumunu aynı görev kartında toplamak için [Claude Academy uygulama rehberindeki kabul vakalarını](04_docs_memory_context/CLAUDE_ACADEMY_VERIFICATION.md) kullan.

**İlerleme ölçüsü.** Tarihsel 6/10 faz kapanışı belge ve plan durumunu gösterir. Ürün için yerel doğrulama, uzak CI, bağımsız kabul ve canlı kullanım ayrı kaydedilir. Önceki %45–50 tahmini yeni ölçüm yapılana kadar tarihsel kalır.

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

**1 Aralık ilerleme ölçüsü: %60 kayıtlı faz kapanışı (6/10); çalışan ürün yüzdesi değil.** Payda aşağıdaki eşit sayılan on ana fazdır. Pay, sabit tabandaki [durum özetinde](https://github.com/rubicanjr/AGENT-OS/blob/3d8b332154f945a06f84d9b72ac9a4330dabc5c3/superagent/manifests/roadmap_state.json#L314) kapalı yazan 0–5 numaralarıdır. Faz 0 [açık maddelerle](https://github.com/rubicanjr/AGENT-OS/blob/3d8b332154f945a06f84d9b72ac9a4330dabc5c3/superagent/manifests/roadmap_state.json#L12-L18) kapandı; Faz 5 [iki tasarım belgesini teslim etti, runtime bağlamadı](https://github.com/rubicanjr/AGENT-OS/blob/3d8b332154f945a06f84d9b72ac9a4330dabc5c3/superagent/06_multi_agent_swarm/faz5_completion_report.md#L9-L16). Kısmi ilerleme, geçen testler veya yeni bir PR bu paya eklenmez.

**Faz 6 adı iki kaynakta farklıdır.** Durum özeti “Production Telemetry & Resilience” için `IN_PROGRESS` der; aşağıdaki planın Faz 6'sı bilgisayar kullanımı ve entegrasyonlardır. Eşdeğer kapsam doğrulanmadığından ikincisi için ilkinden ilerleme yüzdesi türetilmez. Faz 7–9 için özette kapanış yok; bu, hiç iş yapılmadığı anlamına gelmez.

| Faz | Amaç | Deliverables | Track | QA Min | Test Kanıtı | Risk | Owner | Plan yazıldığındaki durum (güncel kapanış sayacı değil) |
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

| Düğüm | Bağımlı olduğu | Bekleyen iş örnekleri (tam liste değil) | Kritik yol |
|---|---|---|---|
| FAZ 1 | FAZ 0 | FAZ 2–7 | ✅ |
| FAZ 2 | FAZ 1 (gateway güvenliği), FAZ 0 | FAZ 5, FAZ 6, FAZ 8 | ✅ |
| FAZ 3 | FAZ 1 (context/token budget) | FAZ 4 (doc tabanlı skill), FAZ 8 | — |
| FAZ 4 | FAZ 1 (USF/compiler), FAZ 3 (doc parser) | FAZ 5, FAZ 7 | — |
| FAZ 5 | FAZ 1, FAZ 2, FAZ 3, FAZ 4 (yukarıdaki şemanın birleşim noktası) | FAZ 6 | ✅ |
| FAZ 6 | FAZ 2 (egress/ToS), FAZ 5 (sandbox) | FAZ 7 | ✅ |
| FAZ 7 | FAZ 4 (rol kartı skill'leri), FAZ 6 (connector), FAZ 3 (doc) | FAZ 8 | — |
| FAZ 8 | önceki fazlar (0–7); kendisi ve kendisinden sonra gelen Faz 9 değil | FAZ 9, final delivery | ✅ |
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

Sabit tabandaki [asıl kayıt](https://github.com/rubicanjr/AGENT-OS/blob/3d8b332154f945a06f84d9b72ac9a4330dabc5c3/superagent/manifests/open_findings_register.json) `findings` dizisidir. Aşağıdaki 13 satır bir seçkidir. Dizinin 27 benzersiz kaydı: 14 `CLOSED`, 9 `OPEN`, 1 `OPEN_ACCESS`, 3 `PARTIALLY_CLOSED`. Hazır özetin sayıları eski; faz, ürün veya izin durumu bu toplamdan türetilmez.

| ID | Bulgu | Severite | Durum | Sahip | Çözüm | Kanıt |
|---|---|---|---|---|---|---|
| OF-001 | İlk planda erişilemeyen kaynak | HIGH | CLOSED | USER | [Kaynak](00_charter/CANONICAL_SOURCES/superagent.txt) ve [gereksinimler](00_charter/CANONICAL_SOURCES/USER_REQUIREMENTS.md) depoda; yeniden yükleme gerekmiyor. | D-11, D-15 |
| OF-002 | Lead Gen görseli workspace'te yok (2 beyan, 2 doğrulama) | MEDIUM | PARTIALLY_CLOSED | USER | görsel yüklenirse hücre OCR doğrulaması | CR-011, CR-019; `leadgen_resources.json` |
| OF-003 | `anthropics/skills`: depo geneli için tek lisans doğrulanmadı | HIGH | OPEN | AUDITOR | [Bu sürümdeki](https://github.com/anthropics/skills/tree/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills) 19 üst düzey beceri dizininin 18'inde [Apache 2.0 metni](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/mcp-builder/LICENSE.txt) var; `doc-coauthoring` için dizin lisansı yok. | [Üçüncü taraf bileşenleri](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/THIRD_PARTY_NOTICES.md) ayrı koşullara tabi; karantina sürer, kod/asset alınmaz. |
| OF-004 | `awesome-claude-code`: API etiketinden değil metinden teşhis | MEDIUM | OPEN | AUDITOR | [Kök lisans](https://github.com/hesreallyhim/awesome-claude-code/blob/44f9f0260017c9449a63ee0a1c286960eec7fcbf/LICENSE) bu listeyi CC BY-NC-ND 4.0 olarak adlandırıyor. §8 gereği içerik alınmaz; listedeki bağlantıların hedeflerine aynı lisans atfedilmez. | Lisans tespiti tamam; resmî bulgu kaydı değiştirilmedi. |
| OF-005 | İki consensus devresi ilk ortamda açıktı | HIGH | CLOSED | USER + ARCHITECT | Kaydedilen ortamda CT-HO-01 sonrası kapandı; bu ofiste canlı model denemesi değildir. | [REV-01](03_security_governance/CIRCUIT_STATE_current.yaml#L72-L89) |
| OF-006 | `confidence = N/A` (cold-start, labeled sample 0/30) | HIGH | OPEN | AUDITOR | ilk 30 üretimin human-audit etiketlemesi (2349–2367) | canonical 2349–2378, 2413–2425 |
| OF-007 | Transcript aracı bağlı değil (TR-004..011 enjekte edilemez) | MEDIUM | OPEN_ACCESS | USER | dosya yükleme | COR-005, `capability_gaps.log` |
| OF-008 | 2 repo README'sinde 4 e-posta (PII) | LOW | CLOSED | ENGINEER | `[REDACTED_PII:EMAIL]` + quarantine; cache'e yazılmadı | DALGA-1 scan, PG-06 |
| OF-009 | Lead-gen 17 PII + 8 outreach hücresi | MEDIUM | OPEN | AUDITOR + USER | implementasyonda hukuk/uzman incelemesi; consent + rate limit kontrolü | CR-020 |
| OF-010 | YAML ayrıştırıcısına erişim | MEDIUM | CLOSED | ENGINEER | 2 Aralık Linux kontrolü: sabit tabanda `superagent/` altındaki izlenen sekiz YAML belgesinin tümü PyYAML 5.4.1 `safe_load` ile sözlük olarak okundu; bozuk kontrol `a: [1,` reddedildi. | Sözdizimi kontrolüdür; şema, politika davranışı ya da Windows kurulumu doğrulanmadı. |
| OF-011 | Rol ayrımı tek modelde (bağımsız denetim zayıf) | MEDIUM | PARTIALLY_CLOSED | USER | D-89 ile ilk heterojen verifier koşusu tamamlandı | G7 (368), RG-17 (2700–2703), D-89 |
| OF-012 | Doğrulanmış fiyat/limit yok → CST-01/CST-03 hesaplanamaz | MEDIUM | OPEN | USER | Portföy kabulü birim fiyat veya gerçek maliyet ölçümü değildir. | D-09, GAP-T3 |
| OF-013 | Craft Anything (skill_app_cloner) scope talebi | MEDIUM | CLOSED | ARCHITECT | G8/G10 riski nedeniyle kalıcı olarak reddedildi; skill_factory (USF) alternatif | D-95 Decision Log |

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
- Dayanak: D-95 (DECISION_LOG.md); register: OF-013 (CLOSED)

### Model Portföyü SWOT
- 7 küme analizi (frontier, hız/maliyet, görüntü, video, ses, embedding, erişim)
- AGENT OS gap eşlemesi (5 eksik bileşen)

---

## Yürütme Modeli Değişikliği — 2026-11-26 (tarihsel senaryo)

Bu bölüm, izleyen 26 Kasım durum/borç tabloları ve DSH-only kuralları o günkü kota varsayımını ve ölçümleri korur. Bunlar bugünün yetki kaynağı değildir; ofis için güncel durum aşağıdadır.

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

<a id="ofisten-gelistirme"></a>

## Ofisten geliştirme — 1 Aralık 2026

**Hedef:** Operatör ofisten kapsamı belli bir işi verir; hangi worker'ın ne teslim ettiğini, CI ve incelemenin hangi değişikliğe ait olduğunu görür; son kararı kendisi verir. **Bugün:** ofis kayıtları okuyor ve tanımlı niyetleri işliyor. Bu, ofisten gerçek bir uzak kodlama oturumu başlatıldığı veya uçtan uca teslimin kanıtlandığı anlamına gelmez.

**Ofis kabul ölçüsü: doğrulanmış uçtan uca pilot 0.** Aynı gerçek görev için beş kanıt birlikte gerekir: ofis talebi; kimliği ve çalışma alanının izolasyonu doğrulanmış işçi; o işçinin o denemedeki çıktısının aynı revizyonda kabul testini geçmesi; PR'ın güncel head commit'i için son `verify` denemesinde `ubuntu`, `windows` ve `gate` işlerinin üçünün de `success` olması; güncel değişikliğe ait yetkili bağımsız inceleme ve açık bulgu kalmaması. Eksik, atlanmış, iptal edilmiş veya eski bir sonuç kabul değildir. Düzeltme istenirse yeni çıktı, test, CI ve inceleme yine aynı göreve bağlanır; merge kararı insanda kalır. Bugünkü [dağıtım kodu](https://github.com/rubicanjr/AGENT-OS/blob/3d8b332154f945a06f84d9b72ac9a4330dabc5c3/tools/office_dispatch.py#L265-L268) kod yazacak işçiyi başlatmıyor. D-193 tasarımı yetkili bağımsız inceleme bekliyor; [inceleyici defteri](https://github.com/rubicanjr/AGENT-OS/blob/3d8b332154f945a06f84d9b72ac9a4330dabc5c3/superagent/00_charter/REVIEWER_REGISTRY.json#L1-L8) uygun rolü tanımlar, paketi teslim almış bir kişiyi veya oturumu değil.

Bu bölüm 30 Kasım–1 Aralık kararlarını [ölçülen repo tabanı](https://github.com/rubicanjr/AGENT-OS/tree/3d8b332154f945a06f84d9b72ac9a4330dabc5c3) ile karşılaştırır. Genel Faz 0–9 aşağıdaki ofis sırasından ayrıdır; **3a/3b yalnız D-191'in alt fazlarıdır.** “Birleşti” git geçmişini, “kapsam onaylı” izin verilen işi, “öneri” ise henüz yetki verilmemiş işi ifade eder.

### Başlangıç: çalışanı yeniden planlama

| Alan | Kanıtlanan durum | Bundan çıkarılamayacak sonuç |
|---|---|---|
| Ofis sohbeti | [D-126 / PR #36](https://github.com/rubicanjr/AGENT-OS/pull/36) birleşti. [Sunucu](../tools/office_control.py#L93-L106) belirsiz isteği netleştirir ve sohbetten yazma niyeti için onay ister. | Serbest metinden keyfî komut veya uzak worker başlatma yetkisi yok. |
| Görevi yürütme | [D-189 / PR #37](https://github.com/rubicanjr/AGENT-OS/pull/37) birleşti. [Dispatch](../tools/office_dispatch.py#L50-L87) journal yazılamazsa başarılı saymaz, detached HEAD'de durur. | Birleşmiş PR veya yerel `DONE`, belirli bir GitHub CI denemesinin sonucu değildir. |
| Yetki ve inceleme | [D-183](https://github.com/rubicanjr/AGENT-OS/pull/31) ve [D-184](https://github.com/rubicanjr/AGENT-OS/pull/32) birleşti. [Reviewer defterinde](00_charter/REVIEWER_REGISTRY.json) kritik iş için insan ve Claude kayıtlıdır; [kapı](../scripts/ci_gate.py#L364-L390) raporu, incelenen commit'i ve sonraki kod farkını bağlar. | DSH veya ChatGPT Deep Research bulgu ve kaynak sağlayabilir; ayrı oturum açılması tek başına bağımsız onay, CI veya merge yetkisi vermez. |
| GitHub dal koruması | 2 Aralık 00.30 İstanbul'da repo erişimiyle alınan yanıtın üç alanı aşağıda sabitlendi. | CI'nin koşması birleşmenin veya doğrudan yazmanın engellendiğini kanıtlamaz. `stable` için yalnız Actions yazabilir varsayılmaz; merge operatöründür. |
| D-191 kaynak ölçümü | Bootcamp'ta 9 modül, 19 konu, 8 aktif aday; dokuz görsel dahil 3.887/3.887 içerik incelendi. 21 maskeli URL'nin 0'ı credential olarak doğrulandı; 21'i belirsiz. | Kapsama, ders iddialarının doğruluğu veya kodun düzeltildiği anlamına gelmez. Gövde `SESSION_ONLY`; kalıcı indeks yalnız metadata. |

**Dal gözlemi (2026-12-01 21:30:23–24 UTC).** `gh api repos/rubicanjr/AGENT-OS/branches/<dal> --jq '[.name,.protected,.commit.sha]|@tsv'` çıktısı (sekme ayraçlı; izin veya ayar değişikliği yapılmadı):

```text
master	false	3d8b332154f945a06f84d9b72ac9a4330dabc5c3
stable	false	3d8b332154f945a06f84d9b72ac9a4330dabc5c3
```

Bu yalnız ölçüm anındaki API yanıtıdır. Sonraki ölçüm eski gözlemin yerine geçmez; erişim hatası bilinmeyen durumdur, `false` değildir.

### Kritik yol: güvenlikten kanıtlı iş devrine

**Tekrarı önleme defteri — ilk pilotun kabul koşulları.** Bunlar 1 Aralık'ta gözlenen hatalardan türetilmiş şartlardır; üretimde uygulanmış kontroller veya yeni yetkiler değildir. Pilot sahibi, aşağıdaki olumsuz örneğin reddini ve doğru karşı örneğin kabulünü aynı revizyonda göstermeden ilgili satırı kapatmaz.

| Sorumlu | Gözlenen sınır | Yeniden sınanacak iki durum |
|---|---|---|
| Koordinatör | [Filo](../tools/fleet.py#L79-L88) ters bildirimleri ayırır; salt `succeeded` ile ikinci atama yapılabildi. | İlk görevin yalnız bildirimi varsa bağımlı işe sıfır atama; aynı görev, deneme, revizyon ve çıktı için kabul testi geçtiyse bir atama. |
| İşçi çalıştırıcısı | İki hazır pakette araç adı var. [Model isteği](../tools/agent_runner.py#L102-L116) yalnız `model` ve `messages` taşıyor. | Yazılı araç adı veya modelin “çalıştırdım” sözü teslim değildir; izinli çalıştırıcı aynı çağrı kimliğiyle gerçekten sonuç döndürürse araç çalıştı sayılır. |
| Paket sorumlusu | Premium yeniden paketlenemediğinde eski talimat kaldı; Social aynı kaynak gövdesiyle yeniden üretildi. | Dosyanın varlığı yetmez: yeni deneme reddedildiyse eski dosyayı dağıtma; başarılı denemenin paketini kaynak kimliği, revizyonu ve talimatıyla eşleştir. |
| Değerlendirici | [Yerel seçim](../tools/agent_runner.py#L125-L135) örnek yanıt döndürebiliyor. Erişim engeli yanıt değildir. | Mock, yedek yanıt veya erişim reddini model kalitesine katma; doğrulanmış modelin gerçekten verdiği yanlış yanıtı başarısız olarak say. |
| Kanıt sorumlusu | Gizli görev sayısı eski açıklamadan yanlış okundu; eğitim kartından önce ve sonra skor aynıydı. | Sayımda geçerli [sınav kaydını](05_skills/eval/README.md#L52-L63) kullan, gizli içeriği açma. Gösterilmemiş eşdeğer örneklerde eşit sonuç, gelişme değil beraberliktir. |
| Oturum sorumlusu | Ara teslimden sonra izinli iş varken duruldu; planlı iki çağrı oturuma ulaşmadı. | Ara teslimde hazır ve izinli iş varsa devam et. Yalnız engelli işler kaldıysa eksik kanıtı ve sahibini bildir; planlanan saat yerine teslim alınan çağrıyı kaydet. |

**Araç sonucunu model gördü mü?** Aynı soruyla iki ayrı, ağsız denemede AI Engineer’ın toplama işlevi 41 ve 103 döndürdü. [Döngü](../tools/agent_loop.py#L176-L202) her sonucu o denemenin yerel `c2` çağrısıyla eşledi. [Bağdaştırıcı](../tools/agent_loop.py#L45-L61) ise iki seferde de yalnız başlangıç talimatını ve soruyu içeren aynı ikinci isteği hazırladı. HTTP yerine bellek içi alıcı kullanıldı; araç adımını ölçüm verdi, bir model seçmedi. Çalışan kod doğru hesapladı; kayıtta sonucun bulunması sonraki isteğin onu taşıdığını göstermedi.

İlk pilotta üç kanıt ayrı tutulur: **(1)** izinli aracın sonucu, **(2)** aynı deneme ve çağrıdaki sonucun model için hazırlanan sonraki istekte bulunması, **(3)** doğrulanmış modelin o sonuçla verdiği cevap. Karşı örnek: yalnız tablo değerini değiştir; sonuç değiştiği hâlde sonraki istek aynıysa ikinci ölçüt başarısızdır. Doğru örnek: iki isteğin her biri yalnız kendi çağrısının izinli sonucunu taşır. Başka denemenin aynı `c2` kimliği veya ilgisiz bellek içeriği taşınmaz. Canlı model yoksa üçüncü ölçüt “çalıştırılmadı” kalır. Bu koşul üretim izni değildir.

| Sıra ve yetki | Kim / çıktı | Kabul veya durma koşulu |
|---|---|---|
| **1. D-191 Faz 3a — kapsam tanımlı, bağımsız ön inceleme bekliyor.** | Dayanak: operatöre teslim edilen D-191 R2 paketi, B1 izin listesi (`SHA256: 6ffe847f3c18f8e18ec3d8b1788c64a5c7de038db21252a6c8b88ac1039fb1cd`); bu liste sabit repo tabanında yoktur ve uygulama onayı değildir. Bağımsız insan/Claude üç tehdidi ve kabul ölçütlerini ayrı değerlendirir. | Üç gerekçeli karar gelmeden kod/test yok. İnceleme sonrası üç kabul testi **önce kırmızı** olmalı. Rapor/QA için üçü ve B1 satır 93’teki 11 regresyon yeşil olmalı: `office_stream`, `office_dispatch`, `office_view`, `role_gate`, `compaction_policy`, `memory_recall`, `memory`, `skill_lint`, `incident_log`, `independent_audit`, `fleet`. Açık bulguda dur; en çok üç uygulama turu. FULL_SECURE ≥36/40, herhangi bir kriter 0 ise FAIL; öz değerlendirme bağımsız PASS değildir. |
| **2. D-190 — PARK.** Görünürlük için gerekli tasarım; sırada yazması yeniden açmaz. | Kullanıcı yeniden açarsa önce architect ortak verifier'da zorunlu test veya limit eksilmesini mekanik reddetmenin **ayrı kapsamını** önerir; Windows `TestDir` bağlantı sınırını açık bırakmaz. Ardından D-190 için bağımsız tasarım incelemesi. | Seçili public PR → dosya listesi → ilgili head SHA/run → attempt → o denemenin işleri gerçek yanıttan eşleşmeli. Eşleşme yoksa **CI bilinmiyor**; ölçülen başarısız iş varsa **son ölçümde başarısız**. Yerel PASS veya eski yeşil kullanılamaz. SSE yalnız değişiklik bildirir; sessiz kopuşta okumaya dönülür. Park dosyaları bu planla açılmaz. |
| **3. Salt-okur karar kuyruğu — ilk ürün önerisi.** 3D görünümden önce operatörün “Benden ne bekleniyor?” sorusu. | Ürün/arayüz worker'ı mevcut [bekleyen görevler](../tools/office_stream.py#L94-L117) ve [okuma köprüsü](../tools/office_bridge.py#L21-L32) üstünde karar, sorumlu, kanıt, eksik parça ve son gözlem zamanını gösterir. Yeni onay motoru veya yazma düğmesi gerekmez. | Örnek: “D-191 · bağımsız inceleyici bekleniyor · paket hazır · üç gerekçe eksik.” Kartı açmak hiçbir iş başlatmaz. [3D sahnede](../office3d/office3d.js#L136-L155) geçiş → sıradan kayıt → yenileme senaryosunda son geçerli durum korunur. Görev durumu, PR/CI ve ajan canlılığı ayrı; kanıtsız olan bilinmiyor. D-190 ile ortak yüzey ayrı onay olmadan değiştirilmez. |
| **4. Eksik önkoşulda devri durdur — worker çalıştırmadan önce teknik öncelik; onaysız.** | Filo sorumlusu [bağımlılık hesabını](../tools/fleet.py#L72-L100) sınar: mevcut kod yalnız tabloda bulunan kimlikleri değerlendirir. Bu kaynak gözlemidir, canlıda yanlış dispatch tespiti değildir. G-08'den ayrı bir sorudur ve D-191 3a kapsamı dışıdır. | Olmayan önkoşul → eksik kimlik görünür, görev hazır değil, **sıfır dispatch**. Var olan ama bitmemiş önkoşul bekler; geçerli ve tamamlanmış önkoşul devri açar. Ayrı kapsam ve test olmadan hazır ilan edilmez. |
| **5. D-128 yönü — önce tek gerçek worker, sonra geri bildirim; öneri.** | İlk pilot: ofisten verilen bir brief'i izole çalışma alanındaki tek worker alsın. Karar/görev → dispatch → oturum → dal/PR → incelenen SHA ilişkisi gösterilsin. Sonra aynı PR'ın başarısız kontrolü veya review yorumu doğru işi yapan oturuma gitsin; operatör sonucu görsün. | Yanlış oturum, eski deneme veya yinelenen bildirim ikinci iş açmaz. Kimlik yoksa atama yapılmaz. Her devirde girdi, çıktı, kabul/ret nedeni ve sonraki sahip bellidir. Worktree güvenlik sandbox'ı değildir. Tek worker kanıtlanmadan paralel çalışma yok; sonra ayrık dosya izinleri ve bütçe sınırı şart. |

#### Çoklu iş pilotu: eksik girdiyle ortak rapor yayımlama

[Muhammed Sevimli, Ajan Filosu](https://muhammedsevimli.com/sistemler/ajan-filosu) · [tanıtım, 00:09–00:23](https://muhammedsevimli.com/sistemler/ajan-filosu.mp4#t=9): üç envanter → bunlara dayanan bir harita → ortak deftere sıralı yazım. Bu bir tasarım örneğidir. Videodaki 1,63 kat oranı gösterilen sürelerle tutarlı; kurulum ve ham koşu kayıtları incelenmedi. AGENT OS için hız hedefi veya Claude Code bağımlılığı getirmez.

**Ölçüm.** [Sabit filo sürümünde](https://github.com/rubicanjr/AGENT-OS/blob/3d8b332154f945a06f84d9b72ac9a4330dabc5c3/tools/fleet.py#L72-L88) üç önkoşulu elle tanımlanan bir ortak iş ve ona bağlı bir defter işi kuruldu. Her önkoşul için dört durum (başarı bildirimi, bekliyor, hata bildirimi, kayıt yok) bellekte çaprazlandı. Ortak iş 64 durumun sekizinde hazır göründü; yedisinde en az bir zorunlu kayıt yoktu. Örneğin iki başarı bildirimi + bulunamayan üçüncü kimlik → `ready`. Gerçekten bekleyen veya hata bildiren bir önkoşul varsa hazır olmadı. Hiçbir ortak iş yürütülmedi; diğer birimdeki tek başına başarı bildirimi de dosya/test kanıtı değildir.

| Ne zaman / kim | AGENT OS'a uyarlama | Kabul veya durma koşulu |
|---|---|---|
| **Şimdi — planlayıcı, salt-okur önizleme.** | İlk örnek: aynı paket revizyonu için kaynak-paket uyumu, araç sözleşmesi ve revizyon kimliği ayrı kontroller; paket değerlendirmesi üçünü bekler. Beklenen girdiler bağımsız görev tanımından gelir, gelen sonuçlardan türetilmez. | Eksik, yinelenen veya döngülü görev kimliği; belirsiz bağımlılık; ortak yazma hedefi → nedeni göster, paralel atama yapma. Serbest metinden çıkan öneri yürütme izni değildir. |
| **Tek gerçek işçi doğrulandıktan ve ayrı kapsam açıldıktan sonra — koordinatör.** | Her sonuç için görev, deneme, revizyon, çıktı ve kabul kanıtını beklenen listeyle eşleştir. Her işe ayrı yazma alanı; ortak deftere tek yazar. | Üç uyumlu teslim → bir ortak değerlendirme; ikisi doğru, biri eksik/eski/başarısız → bir **kısmi durum raporu**, sıfır tamamlanmış teslim. Tekrar bildirim ikinci yayın üretmez. |
| **Paralellik kararında — ölçüm sorumlusu.** | Aynı girdiler, revizyon, kabul ölçütleri ve toplam bütçede seri temel ile sınırlı paralel koşuyu karşılaştır. İstekten kabul edilmiş son rapora kadar gerçek süreyi ölç; planlama, bekleme, yeniden deneme ve ortak yazım dahil. | Çıktılar farklıysa, kalite düşerse, kota aşılırsa veya son adım ölçülmezse hız üstünlüğü ilan edilmez. Ölçülmüş kazanç yoksa seri temel korunur. |

Bu bölüm kabul tasarımıdır. Gerçek işçi, eşzamanlılık, otomatik bağımlılık çıkarımı ve hız ölçülmedi. D-191/D-193 kapsamı veya izinleri değişmez.

**3a'nın sınanacak üç sonucu:**

- **G-01 / bellek:** İki sentetik işaret gerçekten işlenir; doğrulanmış olan aynı oturumda okunur, doğrulanmamış olan kendiliğinden yüklenmez. İki disk hedefi değişmez, yeni oturumda iki işaret de yoktur. Normal kalıcı mod korunur. [Mevcut yazma yolu](../tools/memory.py#L74-L120).
- **G-02 / trace:** İç içe üç hassas alanın her biri doğru yerde maskelenir, ham işaret kalmaz, komşu sayısal sayaç değişmez. [Bugünkü maskeleme](../tools/tracing.py#L17-L27) ile [trace yazıcısı](../tools/tracing.py#L60-L70) arasındaki sözleşme korunur.
- **D-129 / journal:** Gerçek `emit → append → JSONL` yolunda dönen olay ve yazılan satır maskeli, ayrı hash alanı korunmuş olmalıdır. [Journal yazıcısı](../tools/office_stream.py#L60-L71) bugün trace maskelemesini çağırmaz. Hedef iki yazıcının tek maskeleme yordamını kullanmasıdır; D-129'un tüm açıklarını kapatma iddiası değildir.

### Faz 3b — kapalı aday listesi

Hiçbiri 3a'ya eklenmez. Aşağıdaki sıra bir uygulama sözü değil, yeniden açılırsa hangi sonuçla değerlendirileceğidir.

| Aday | Gösterilecek fark | Kabul örneği |
|---|---|---|
| G-03 · yanıt bütünlüğü | Sağlayıcıdan tamamlanmış yanıt, eksik yanıt ve yedek yanıt ayrı. | Aynı metinde `stop` ≠ `length`; bozuk JSON tam cevap olamaz. |
| G-04 · kota ve süre | Yeniden deneme istek bütçesini aşmaz. | Sahte saatle bütçeye sığan bekleme en çok bir tekrar; aşımda sıfır. |
| G-05 · token ölçümü | Bildirilen kullanım tahminden ayrılır. | Sağlayıcı sayı vermediyse `null`; mock/fallback ölçülmüş sayılmaz. |
| G-06 · değerlendirme | Medyanın yanında dağılım, tamamlanma ve ilk sapma incelenir. | Eşit medyanlı ama farklı dağılımlı iki kol ayırt edilir; altyapı hatası gizlenmez. |
| G-07 · bellek araması | Sıralama kalitesi etiketli sorularla ölçülür. | Örnek: dört sorgunun her birinde bir ilgili kayıt var. Bu kayıt üç sorguda ilk iki sonuç arasındaysa sorgu başına recall ortalaması `(1+1+1+0)/4 = 0,75` olur. Aynı girdide sıralama tekrarlanabilmelidir. |
| G-08 · uzak worker | Yerel görev kaydı, uzak oturum gözleminden ayrılır. | Eşleşen kimlikte son gözlem zamanı; yanlış veya yoksa “bilinmiyor”. |

### Kaynağın plana katkısı ve sınırı

| Kaynak | Alınan karar / alınmayan iddia |
|---|---|
| Bootcamp Faz 2 raporu ve gövdesiz indeks (oturumda teslim edildi) | Adaylar repo satırına ve teste bağlı. G-01 için M6-0468/M9-0147, G-02 için M8-0120/M9-0034; journal ise repo kökenli D-129 takibi. Paket gövdesini veya gizli değerleri yol haritasına aktarma. |
| 1 Aralık video transkripti (oturumluk; 01:15–04:04, 06:49–08:35, 30:48–31:22) | İnsan tarafından beklenen sonucu sabitlenmiş küçük görevler kullan; ilk sapmayı ve hata sınıfını göster. [Mevcut değerlendirme](../tools/eval_contract.py#L58-L74) altyapı hatasını zaten ayırıyor. Yeni puanlama motoru veya ölçülmemiş performans artışı çıkarmıyoruz. |
| [24 ajanlık asıl çalışma rehberi](https://conscious-bone-261.notion.site/The-24-Agent-Outbound-Office-424cb192d11e8165a931d74f2a4dea4c) · [tanıtım sayfası](https://conscious-bone-261.notion.site/The-24-Agent-Outbound-Office-424cb192d11e81e0a06df0de7277a1e7) | Gözlem/çıkarım/varsayım ayrımı, her devirde ret ölçütü, insan karar kuyruğu. Varsayım ve çıktı şeması [bizde zaten var](05_skills/skill_template_v2.md#L61-L68). 24 beceri, 24 bağımsız çalışan ajan kanıtı değil. Satış otomasyonu, MCP, müşteri verisi ve kurgu başarı oranları kapsam dışı. |
| [Orchestrator](https://orchestrator.inc/) · [Herdr](https://herdr.dev/) · 30 Kasım filo/harness karşılaştırması | D-128 için “insan bekleniyor / incelemede” ayrımı ve CI/review geri dönüşünü doğru worker'a yönlendirme deseni. Ürün iddiaları AGENT OS'ta ölçüm değil. ECC ve mattpocock/skills yalnız D-130 için sonraki lisans/sözleşme araştırması; D-127 video öğrenimi ve D-131 zamanlayıcı ayrı kapsam. Kurulum veya kod aktarımı yok. |
| DSH tasarım ön incelemesi ve operatörün Windows gözlemi | D-190 Rev. 2'de 24 noktanın 19'u yalnız tasarımda yeterli, 3'ü açık, 2'si ayrı karar gerektiriyor. Bu sonuç test veya bağımsız PASS değil. Deep Research için faydalı soru: “PR/attempt kimliği değişince yanlış worker'a geri bildirim nasıl önlenir?” Yanıt referanstır; repo kanıtı yerine geçmez. |

**Bulgusuz inceleme nasıl sayılır?** [Ofis kabul ölçüsündeki](#ofisten-gelistirme) bütün koşullar sağlandıysa (işçinin kimliği ve çalışma alanının izolasyonu dahil) düzeltme istenmemesi pilotu açık bırakmaz. İnceleyici düzeltme istediyse aynı görevde yeni çıktı, test, CI ve bağımsız görüş doğrulanana kadar pilot açık kalır. **Düzeltme döngüsü ayrıca ölçülür:** bulgusuz bir teslim bu yeteneği kanıtlamaz; geri bildirimin doğru işçiye ulaştığı ve düzeltmesinin kabul edildiği gerçek bir vaka gerekir. Süre ve başarı oranı yalnız gözlem ve paydasıyla bildirilir.
