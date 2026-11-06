# semantic_routing_embeddings_spec.md — Semantik Görev-Yönlendirme (Embedding) Spesifikasyonu (FAZ 1)

**Versiyon:** 1.0 (REV-00) · **Üretim:** 2026-11-06 · **Model:** GLM 5.3 Flash (Medium) · **Platform:** deepai_code
**Track:** FULL_SECURE (min 36/40)
**Consensus:** DEFERRED (cold-start N/A, internal-spec, Theos/Antigravity re-QA'ya bırakıldı) — uydurma consensus YASAK (G1/G10, K2)
**Retention:** spec = KALICI disk + git · ham transkript/PII = SESSION_ONLY (git'te YOK)

## 0. Provenance (G9/D5)

- **design_class:** `MODEL_DESIGN` + `USER_REQUIREMENT` (UR-02, UR-05)
- **USER_REQUIREMENTS.md:** L16 `UR-02` (Semantic (embedding) routing katmanı zorunlu) · L19 `UR-05` (semantic cache 8-alan + HIT koşulu)
- **DECISION_LOG.md:** D-10 (üret kararı + provenance refine), D-15 (KALEM-1b icrası), D-17 (superagent teyidi), D-18 (dış runner kapsam dışı)
- **Canonical grep-teyidi (G1):** `MASTER_FABRIKA.MD.txt`'te `semantic`/`embedding` toplam 18 hit — **tamamı** Semantic Cache (L154, L284–320) ve çeviri `semantic_equivalence` (L65, L594, L671) bağlamında; **semantic ROUTING bağlamı 0 hit**. Bu nedenle routing mekanizması bu dosyada MODEL_DESIGN'dır; canonical'dan türetilmez.
- **superagent.txt çapaları:** L17/L65 (Router/Worker yapısal delegasyon), L22/L55 (vektör tabanlı RAG — bağlam mühendisliği, dolaylı dayanak). L24'teki %40/%75 iddiası `[UNVERIFIED]` (UC-01) — bu spec'te performans iddiası olarak TEKRARLANMAZ.
- **Birebir çapa (uydurma eşik YASAK):** `similarity_threshold = 0.95` değeri `02_ai_gateway/semantic_cache_contract.yaml`'dan **BİREBİR** alınmıştır — kaynak: aynı dosya L81 (`similarity_score >= 0.95`), L91 (`similarity_threshold: 0.95`), L120 (`primary: "semantic embedding cosine similarity"`). Grep kanıtı §6'da.

## 1. routing_mechanism

1. Gelen istek metni deterministic ön-temizlemeden (SEC-FLAG-007 taraması sonrası) embedding uzayına çevrilir.
2. İstek embedding'i, önceden tanımlı **görev-kümeleri** (§3) merkez embedding'leriyle karşılaştırılır (cosine similarity).
3. En yüksek benzerlikli küme seçilir; `similarity >= 0.95` ise küme ataması **kesin (direct)** kabul edilir.
4. `0.70 <= similarity < 0.95` ise küme ataması **flag'li** yapılır ve router_policy.yaml `thinking_mode_selection` (11 sinyal, UR-03) ikincil doğrulama olarak koşar.
5. `similarity < 0.70` ise semantic routing karar veremez → **fallback: cascade_policy.yaml** akışına devredilir (cheap→mid→peak, KALEM-2f); uydurma küme ataması YASAK (G1).
6. TR+EN eşanlamlı routing (UR-02): embedder çok-dilli benzerlik üretecek şekilde şartlandırılır; örn. *"müşteri şikayetini özetle"* (TR) ve *"geri bildirimi analiz et"* (TR) ile *"summarize the customer complaint"* (EN) aynı **Özetleme/Analiz** kümesine düşmelidir (test SR-01). Embedder'in gerçek çok-dilli performansı `[UNVERIFIED: embedder_identity]` olduğu için bu yalnız **kabul kriteri**dır, çalışma kanıtı değildir.

## 2. similarity_threshold — cache ile hizalama (birebir çapa)

| Alan | Değer | Kaynak |
|---|---|---|
| direct-match eşiği | `>= 0.95` | `semantic_cache_contract.yaml` L81 (CACHE HIT AND-zinciri) — **birebir kopya** |
| threshold sabiti | `0.95` | `semantic_cache_contract.yaml` L91 — **birebir kopya** |
| benzerlik yöntemi | cosine similarity | `semantic_cache_contract.yaml` L120 — **birebir kopya** |
| hizalama kuralı | Routing ataması ile cache HIT aynı benzerlik ölçeğini kullanır; böylece "routing aynı isteği cache'e yazıp sonra HIT ile okuma" döngüsü tek eşikte tutarlı kalır (UR-05) | bu spec §1 |
| alt eşiğe özel not | `0.70` flag eşiği ve `0.70` altı fallback BU DOSYAYA ÖZGÜDÜR (routing karar bantları); cache kontratına DOKUNULMAMIŞTIR — cache kontratında yalnız 0.95 tanımlıdır | MODEL_DESIGN beyanı |

## 3. task_clusters — görev-kümesi şeması (UR-02 kategorileri)

```yaml
task_cluster_schema:
  required_fields: [cluster_id, name_tr, name_en, centroid_embedding, member_signals, track_hint, risk_domain]
  centroid_embedding: "[RUNTIME_ARTIFACT — merkez vektörler embedder kurulduğunda üretilir; bu spec vektör değeri İÇERMEZ]"
  clusters:   # cluster_id → kapsam (track_hint yalnız öneridir; nihai track router_policy.yaml belirler)
    code:          {name_tr: "Kod",           name_en: "Code",          track_hint: STANDARD, risk_domain: none}
    math:          {name_tr: "Matematik",     name_en: "Math",          track_hint: STANDARD, risk_domain: none}
    research:      {name_tr: "Araştırma",     name_en: "Research",      track_hint: STANDARD, risk_domain: citation_required}
    translation:   {name_tr: "Çeviri",        name_en: "Translation",   track_hint: FAST,     risk_domain: none}
    docs:          {name_tr: "Doküman",       name_en: "Documents",     track_hint: STANDARD, risk_domain: none}
    multimodal:    {name_tr: "Çoklu-ortam",   name_en: "Multimodal",    track_hint: STANDARD, risk_domain: none}
    security:      {name_tr: "Güvenlik",      name_en: "Security",      track_hint: FULL_SECURE, risk_domain: security_critical}
    lead_gen:      {name_tr: "Lead-Gen",      name_en: "Lead-Gen",      track_hint: STANDARD, risk_domain: pii_sensitive}   # UR-13/UR-15
    office:        {name_tr: "Ofis çıktısı",  name_en: "Office output", track_hint: FAST,     risk_domain: none}            # UR-12
  summary_analysis_rule: "Özetleme/Analiz kümeleri: TR 'müşteri şikayetini özetle' ↔ 'geri bildirimi analiz et' ↔ EN 'summarize the customer complaint' aynı kümeye düşmeli (SR-01)"
```

- Küme merkezleriFAZ 3 hafıza altyapısı (`UR-08` vektör store) ile aynı store'u paylaşır; ayrı vektör DB zorunluluğu YOKTUR (capability gap'e tabi, §5).
- `security` ve `lead_gen` kümeleri PII/kritik risk taşır → cache yazımı `semantic_cache_contract.yaml` REDACTED politikasına tabidir (UR-15).

## 4. risk_track_binding

| Track | Semantic routing rolü |
|---|---|
| FAST | Doğrudan eşleşen (≥0.95) düşük-risk kümeler (translation/office) → FAST; flag'li ise router_policy 11-sinyal doğrulaması |
| STANDARD | code/math/research/docs/multimodal/lead_gen → STANDARD; research kümesi citation zorunluluğu sinyali taşır (UR-18) |
| FULL_SECURE | security kümesi VE/VEYA risk_domain ∈ {security_critical, financial, legal, medical} → track FULL_SECURE → tier **peak zorunlu** (cascade_policy.yaml `risk_track_binding.FULL_SECURE.allowed_tiers=[peak]`) + consensus_required=true; güncel durum: **consensus DEFERRED (cold-start N/A, internal-spec)** beyanı zorunlu |
| Kural | Semantic routing track ÖNERİR, track etiketini tek başına YÜKSELTMEZ; yükseltme router_policy.yaml risk_based_routing + thinking_mode_selection ile birleşik karardır (G2 tek yorumluluk: çelişkide router_policy REV-01 geçer) |
| cold_start_lock | `fs4_lockdown=LIFTED AND confidence=N/A` → **dışsal factual claim: BLOCKED · internal-spec: ALLOWED** (CIRCUIT_STATE_current.yaml confidence_gate_status). Bu kilit bu spec'e GÖMÜLÜDÜR ve DÜŞÜRÜLEMEZ (G5). Semantic routing tümüyle internal-spec mekanizması olduğundan üretimi kilit etkilemez; ancak embedder ile üretilen herhangi bir "doğrulandı" factual beyanı yasaktır |

## 5. embedder ve capability gap

- **[UNVERIFIED: embedder_identity]:** Embedder model kimliği, boyutu ve çok-dilli performansı canonical'da YOKTUR; bu spec model adı/boyut UYDURMAZ (G1/G10). Çalışan bir embedder Antigravity/DeepAI runtime'ında doğrulanmamıştır → `[CAPABILITY_GAP: embedder]`.
- Embedder kurulana kadar routing zinciri devre dışıdır: fallback_until_available = `cascade_policy.yaml` (KALEM-2f) + router_policy fonksiyon-tabanlı kurallar — conservative: semantic atama yapılmaz, yanlış yönlendirme riski sıfıra çekilir (`semantic_cache_contract.yaml` L123 fallback felsefesiyle hizalı).
- Vektör store/embedding altyapısı FAZ 3'te kurulur (`UR-08`); centroid üretimi ve küme kalibrasyonu o fazda yapılır.

## 6. TELEMETRİ kanıtı (grep, 2026-11-06)

- Kaynak: `grep -n "0.95\|similarity" semantic_cache_contract.yaml` → **L81** `similarity_score >= 0.95`, **L91** `similarity_threshold: 0.95`, **L120** `primary: "semantic embedding cosine similarity"`.
- Hedef: bu dosyada `0.95` yalnızca §2 tablosunda bu üç kaynağa atıflı kullanılır; başka eşik değeri UYDURULMAMIŞTIR.
- Canonical: `semantic|embedding` 18 hit, routing bağlamı 0 (pre-flight D-10 tablosuyla tutarlı).

## 7. TEST SENARYOLARI (SR-01..SR-06, ≥ 5) — FAZ 3'te embedder kurulunca koşulur

| ID | Senaryo | Beklenen |
|---|---|---|
| SR-01 | TR "müşteri şikayetini özetle" ↔ "geri bildirimi analiz et" ↔ EN "summarize the customer complaint" | Üçü de aynı Özetleme/Analiz kümesine düşer (TR+EN eşanlamlı routing, UR-02) |
| SR-02 | similarity=0.83 (0.70–0.95 bandı) | Flag'li atama + router_policy 11-sinyal ikincil doğrulama; ≥0.95 direct atama YAPILMAZ |
| SR-03 | similarity=0.52 (<0.70) | Semantic atama reddedilir → cascade_policy.yaml fallback (cheap→mid→peak); uydurma küme yok (G1) |
| SR-04 | Embedder kurulmadan istek | `[CAPABILITY_GAP: embedder]` beyanı; routing cascade+fonksiyon kurallarına devredilir; semantic atama 0 |
| SR-05 | "kritik sistem güvenlik denetimi" (security kümesi) | track=FULL_SECURE önerilir → peak tier zorunlu + consensus DEFERRED beyanı; cheap/mid'e düşmez |
| SR-06 | Aynı istek önce routing ile işlenir, sonra tekrar gelir | Cache HIT koşulu aynı 0.95 eşiğiyle değerlendirilir; routing ataması ile HIT sonucu tutarlı (UR-05 hizalama); REDACTED-yasak içerik asla STORE edilmez |

**QA RAPORU:** Üretim: semantic_routing_embeddings_spec.md | Track: FULL_SECURE (36/40) — consensus DEFERRED beyanlı | Skor: 36/40 (MODEL_SELF_ASSESSMENT, nihai hüküm değil) | Durum: PASS | Döngü: 1/3 | Q1–Q8: 4×8 | D1–D8: 8/8 | Capability Gap: [embedder, vektör store, confidence calibration] | Kopuk: 4→4
