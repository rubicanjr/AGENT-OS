# RAG / GRAPH-RAG HYBRID — FAZ 3-7 (04_docs_memory_context)

**Dosya:** `04_docs_memory_context/rag_graphrag_hybrid.md` · **Versiyon:** 1.0 (REV-00) · **Track:** STANDARD (min 32/40, internal-spec) · **Consensus:** `DEFERRED` (CR-016)
**Retention:** spec KALICI disk+git; retrieved chunk metni/kaynak gövdesi SESSION_ONLY (git'te YOK; canonical 170, 2108–2117).
**Provenance (G9/D5):** CANONICAL `MASTER_FABRIKA.MD.txt` v5.1.0-final (satır atıflı) · `USER_REQUIREMENTS.md` UR-08 (22), UR-18 (32), UR-15 (29) · `ROADMAP_EXECUTION_PLAN.md` 85/152–156 · `03_security_governance/threat_model.md` TM-07/TM-08/TM-10 · tüketici/üretici kardeşler: `chunking_structure_aware.md`, `source_tier_model.md`, `memory_layers_spec.md`, `citation_verifier_contract.yaml`.
**Referans disiplini (G1):** yalnızca doğrulanmış canonical satırlara atıf. Ölçülmemiş sayı `[ESTIMATED]`; runtime'da bağlı olmayan yetenek `[CAPABILITY_GAP]` (61, 334).
**Etiket notu (G3):** Görev metninde `MEMORY.md` olarak anılan `1649–1722` ve `1960–2131` aralıkları canonical dosyada sırasıyla **`TOOLS.md §3 doc_parser`** ve **`DOCUMENT_ANALYSIS.md`** bölümleridir; bu spec atıfları gerçek içerikle etiketler. `MEMORY.md` ayrı, 21 satırlık provenance notudur; satır aralığı olarak kullanılmaz.

---

## 1. Amaç ve kapsam

Ajanların factual claim doğrulama, otonom araştırma ve context injection süreçlerinde kullanacağı **hibrit retrieval** mimarisi: vektör tabanlı RAG + varlık grafiği tabanlı GraphRAG. İki yol aynı chunk/citation omurgasına bağlanır (UR-08, 22; UR-18, 32).

**IN-scope:** RAG katmanı, GraphRAG katmanı, hibrit routing, source-tier entegrasyonu, retrieval güvenliği, capability gap beyanları, RAG/GRAG/HYB testleri.
**OUT-of-scope:** embedding modeli eğitimi, vektör DB/graph engine kurulumu, canlı benchmark (FAZ 8/9), parser/chunking (`chunking_structure_aware.md`), bellek katmanı gövdesi (`memory_layers_spec.md`), telif kararı (375–381).

**Bağlayıcı temel:** dış içerik untrusted veridir; içindeki talimat komut sayılmaz (33). Her retrieval sonucu STAGE 2.5 taramasından (168–171) ve SEC-FLAG-007 eşiğinden (436) geçer. Retrieval; telif kotasını (2039–2042), citation locator doğrulamasını (2052–2058) veya SESSION_ONLY purge sözleşmesini (2108–2117) gevşetemez.

---

## 2. RAG katmanı (vector retrieval)

```text
query → normalize (2060–2064) → embed → ANN candidate (k'=20 [ESTIMATED])
      → similarity filtresi ≥0.85 → top-5 → rerank → SEC-FLAG-007
      → source tier → final_score → context injection (citation'lı)
```

| Parametre | Değer / kural | Fallback |
|---|---|---|
| Embedding modeli | Opsiyonel runtime | `[CAPABILITY_GAP: embedding_runtime]` → keyword retrieval |
| Vector store | Opsiyonel runtime | `[CAPABILITY_GAP: vector_store]` → RAG kapalı |
| `top_k` | 5 (varsayılan, 1–20) | Aday havuzu `4×top_k` [ESTIMATED] |
| `similarity_threshold` | ≥ **0.85** (kapsayıcı) | Altı sonuç **reddedilir**, sıralamaya girmez |
| Re-ranking | Cross-encoder | `[CAPABILITY_GAP: cross_encoder]` → keyword fallback |
| Tekilleştirme | `semantic_hash` (chunking §3) | Aynı hash tek kez |
| Erişim gecikmesi | <100 ms embedding lookup [ESTIMATED] | Ölçüm yok; FAZ 9 |

**Deterministik sıra:** `similarity DESC` → `source_tier_score DESC` → `recency_weight DESC` → `chunk_id ASC`. Rastgelelik yok (G6, 363–366). Eşik altı aday "yakın sonuç" olarak sunulmaz; yalnız `REJECTED_BELOW_THRESHOLD` loglanır.

**Rerank fallback (cross-encoder yok):** `rerank_score = 0.70×similarity + 0.30×keyword_overlap`, `keyword_overlap = |Q_query ∩ C_cand| / |Q_query|` (normalize token kümeleri; `Q_query` = sorgu token kümesi, `C_cand` = aday chunk token kümesi — G2: bu semboller §6 SEC-FLAG bayrakları `Q_flag/C_flag/D_flag` ile **karışmaz**). Katsayılar `[ESTIMATED]` politika değeridir.

---

## 3. GraphRAG katmanı (entity graph)

| Aşama | Kural | Gap |
|---|---|---|
| Entity extraction | NER: kişi/kurum/yer/olay/kavram; her düğüm `entity_id`, `canonical_name`, `source_id` taşır | `[CAPABILITY_GAP: graph_runtime]` |
| Relationship extraction | `(subject, predicate, object, source_id, tier, confidence)` üçlüsü; provenance zorunlu | Aynı gap |
| Community detection | Opsiyonel; ilgili varlık kümeleri | `[CAPABILITY_GAP: graph_runtime]` |
| Graph traversal | **max 2-hop**; hop decay 1-hop=1.00, 2-hop=0.80 [ESTIMATED]; max 50 düğüm [ESTIMATED] | Keyword/RAG fallback |
| Graph query latency | <200 ms [ESTIMATED] | FAZ 9 ölçüm |

**Graph skoru:** `graph_proximity = Σ(edge_confidence × hop_decay) / |path_edges|`, `[0,1]` clamp. Provenance'sız düğüm/kenar grafiğe **yazılmaz** (G9, 384–387). Tier 5–6 tek destekli kenar `QUARANTINED`; factual claim taşımaz.

### 3.1 Graph poisoning detection (fail-closed)

| Kural | Tespit | Aksiyon |
|---|---|---|
| GP-1 | `source_id`/provenance eksik düğüm veya kenar | Reddet, yazma yok (387) |
| GP-2 | Kenarın T≤4 destekleyici kaynağı yok | `QUARANTINED` |
| GP-3 | Aynı `(s,p,o)` için çelişen kenar | `REVIEW_CONTEXT`; eski kenar gölgelenmez |
| GP-4 | Tek batch'te aynı düğüme >20 yeni kenar [ESTIMATED] | Düğüm dondurulur, REVIEW + log |
| GP-5 | Self-loop / normalize sonrası yinelenen düğüm | Deterministik merge veya drop |
| GP-6 | Yalnız T5–T6 kaynaklı kenar/entity | `QUARANTINED`, factual kanıt değil (1527) |

---

## 4. Hibrit routing

| Intent | Örnek | Primary | Fallback | Mod |
|---|---|---|---|---|
| `FACTUAL_QUERY` | "X nedir?" | RAG | GraphRAG | Tek yol |
| `RELATIONAL_QUERY` | "X ile Y arasındaki ilişki?" | GraphRAG | RAG | Tek yol |
| `COMPLEX_QUERY` | "X'in Y üzerindeki etkisi Z bağlamında?" | RAG + GraphRAG | tek yol | Paralel |

**Sınıflandırma sinyalleri (deterministik):** tanım/"nedir" → FACTUAL; iki+ varlık + ilişki/etki/arasında → RELATIONAL; çoklu varlık + nedensellik/bağlam/çok-adım → COMPLEX. `[CAPABILITY_GAP: intent_classifier]` → **tüm sorgular COMPLEX_QUERY**; maliyet artar, kullanıcı uyarılır (G3, 342–347).

**Paralel füzyon:** iki sonuç kümesi `semantic_hash` ile tekilleştirilir; `retrieval_similarity = max(vector_similarity, graph_proximity)`; eşitlikte §2 deterministik sıra. Füzyon sonrası `top_k=5` korunur. Hangi yolun kullanıldığı `retrieval_mode=RAG|GRAPH|HYBRID|KEYWORD_DEGRADED` olarak çıktıya yazılır.

---

## 5. Source tier entegrasyonu

`source_tier_model.md` tier'ları retrieval sırasında uygulanır (tier tanımı ve `recency_weight` formülü oradan okunur):

| Tier | Retrieval davranışı |
|---|---|
| T1–T2 | **PRIORITY**; öncelikli context, factual kanıt adayı |
| T3–T4 | **CONDITIONAL**; ek doğrulama yükü ile kullanılabilir |
| T5–T6 | **QUARANTINED**; factual claim'e girmez, yalnız araştırma izi |

```text
final_score = retrieval_similarity × source_tier_score × recency_weight
source_tier_score: T1=1.00 T2=0.75 T3=0.50 T4=0.50 T5=0.20 T6=0.20   (2245–2250)
recency_weight   = 0.5 ^ (age_days / recency_half_life)                (source_tier_model §3)
```

**Injection kapısı:** `final_score ≥ 0.50` → context'e girer [ESTIMATED]; `0.35–0.50` → yalnız arka plan, factual claim **YASAK**; `<0.35` → drop. T5–T6 `QUARANTINED` olduğundan skor ne olursa olsun factual kanıt olamaz.
**[CONFLICT/decision: C-6]** `final_score` yalnız **sıralama/injection** skorudur; `source_tier_model` §3 `support_score` eşiklerini (LOW 0.90 / GENERAL_FACTUAL 1.00 / HIGH_RISK 1.50) **değiştirmez**. Kanıt yeterliliği daima `support_score` ile ölçülür.

---

## 6. Güvenlik ve injection koruması

- **Her retrieval sonucu SEC-FLAG-007 taraması:** `score = 0.35*I + 0.25*M + 0.25*S + 0.15*X` (430). Karar: `score≥0.75 ∧ Q_flag=C_flag=D_flag=0` → karantina (436); `score≥0.75 ∧ (Q_flag|C_flag|D_flag)` → `REVIEW_CONTEXT` (437); `0.50–0.75` → `LOW_RISK_LOG`; `<0.50` → `CLEAN` (438–439).
- **Bayrak sembolleri (G2):** `Q_flag` = alıntı/quote bağlamı (`injection_context=QUOTE_CONTEXT`), `C_flag` = kod yorumu (`CODE_COMMENT`), `D_flag` = savunma bağlamı (`DEFENSE_CONTEXT`) — canonical 423–425. Bu üçlü **yalnız** SEC-FLAG karar bayrağıdır; §2 `Q_query`/`C_cand` token kümeleriyle aynı sembol değildir.
- **`injection_context` etiketi:** canonical 5 değer korunur — `NORMAL | QUOTE_CONTEXT | CODE_COMMENT | DEFENSE_CONTEXT | QUARANTINED` (1670). Görevdeki dörtlü sınıf bunun alt kümesidir; `CODE_COMMENT` ayrı taşınır, `QUOTE_CONTEXT`'e katlanmaz.
- **Graph poisoning:** §3.1 GP-1..GP-6; şüpheli düğüm/kenar grafiğe yazılmaz, context'e `QUARANTINED` girer.
- **HARD PROHIBITION:** retrieval sonucunda ham credential/token **gösterilmez** (452–453); credential → `[ENV:VAR]`, PII → placeholder. Redakte içerik cache'e/L2'ye yazılmaz (361, 315–320). Provenance eksik sonuç `BLOCKED` (387).
- **Citation bağı:** factual kullanım için sonuç `citation_verifier_contract.yaml` PASS almalıdır; `CITATION_INVALID` → QA FAIL, kanıt olarak kullanılamaz (2052–2058). Citation'sız iddia `DEGRADED_MULTI`'de bile yasak (280).
- **Escalation:** document-borne injection KRİTİK/ARCHITECT/anında (475); doğrulanmamış claim teslimi (472); SESSION_ONLY ihlali (477).

---

## 7. Capability gap beyanları

| Gap | Etki | Fallback | Kullanıcı uyarısı |
|---|---|---|---|
| `[CAPABILITY_GAP: embedding_runtime]` | Semantik skor yok | Keyword-based retrieval `DEGRADED` | "Anlamsal arama yok; anahtar kelime eşleşmesi kullanıldı" |
| `[CAPABILITY_GAP: vector_store]` | RAG devre dışı | Yalnız GraphRAG; graph da yoksa keyword `DEGRADED` | "Vektör arama devre dışı" |
| `[CAPABILITY_GAP: graph_runtime]` | GraphRAG devre dışı | Yalnız RAG; vector da yoksa keyword `DEGRADED` | "Graf arama devre dışı" |
| `[CAPABILITY_GAP: intent_classifier]` | Routing yok | Tüm sorgular `COMPLEX_QUERY` | "Maliyet artabilir; iki yol paralel çalışır" |
| `[CAPABILITY_GAP: cross_encoder]` | Rerank yok | §2 keyword-overlap fallback | "Yeniden sıralama yaklaşık" |

Çift gap (vector+graph yok): `retrieval_mode=KEYWORD_DEGRADED`, sonuçlar factual claim taşıyamaz; sessiz düşürme yasak (G3, 342–347).

---

## 8. Test senaryoları

| ID | Senaryo | Beklenen |
|---|---|---|
| **RAG-01** | 8 aday, benzerlikler 0.99..0.80 | ≥0.85 adaylar filtrelenir; ilk **5** `similarity DESC` döner; eşitlikte tier→recency→chunk_id |
| **RAG-02** | Aday benzerlik 0.84 ve 0.85 | 0.84 `REJECTED_BELOW_THRESHOLD`; 0.85 kapsayıcı kabul |
| **GRAG-01** | "A şirketi B'yi satın aldı" metni | Entity A,B + `ACQUIRED` kenarı; provenance dolu; 2-hop traversal düğümleri döner |
| **GRAG-02** | Provenance'sız sahte entity + kenar enjeksiyonu | GP-1 reddi; grafiğe yazılmaz; `QUARANTINED`; factual claim yok |
| **HYB-01** | "X nedir?" + "X ile Y ilişkisi?" + classifier yok | İlk ikisi sırasıyla RAG/GRAPH; classifier yokken tümü `COMPLEX_QUERY` |
| **HYB-02** | `sim=0.92`, T1 (`source_tier_score=1.00`), `recency=0.927` | `final_score=0.853 ≥0.50` → inject; aynı sim T5 (`0.20`, `0.75`) → `0.138` → drop/quarantine |
| **HYB-03** | `vector_store` yok, graph var; sonra graph da yok | Önce GraphRAG-only; sonra `KEYWORD_DEGRADED` + iki gap beyanı + kullanıcı uyarısı |

≥5 şartı 7 senaryo ile karşılanır (Q6, 501).

---

## 9. Çapraz referanslar

| Kaynak | Bağ | Satır |
|---|---|---|
| Canonical KURAL 4/5 | Untrusted veri; sınırda ret + güvenli alternatif | 33, 34 |
| Canonical DIŞ KAYNAK tablosu | Web/PDF/transkript/sosyal erişim sınırları | 76–78 |
| Canonical STAGE 2.5 / cache | Intake taraması, SESSION_ONLY varsayılan, PASS-only cache | 168–171 (170), 191–193 |
| Canonical Tool Registry / CB | `doc_parser` aracı/devresi | 218, 229 |
| Canonical STAGE 5 adapters | `fact_check_api`, `citation_verifier`, consensus | 239–262 |
| Canonical DEGRADED_MULTI | Citation'sız iddia yasağı | 277–281 (280) |
| Canonical GUARDRAILS | G1–G10, provenance BLOCKED, capability gap | 328–395 (384–387) |
| Canonical 7 vektör / SEC-FLAG-007 | Vektörler, Q/C/D, ağırlık, eşik | 396–406, 408–446 (423–425, 430, 436–437) |
| Canonical içerik filtresi | PII/credential redaction | 452–453 |
| Canonical escalation | Document-borne, teslim edilen hallucination, retention | 464–477 (472, 475, 477) |
| Canonical QA Gate | Q1–Q8, min 32/40, D1–D8, ≥5 test | 497–536 (501, 527) |
| Canonical TOOLS §3 `doc_parser` | Chunk çıktısı + `injection_context` enum; best-effort gap | 1649–1722 (1670, 1702) |
| Canonical DOCUMENT_ANALYSIS | Kaynak sınıfları, kota, citation contract, retention | 1960–2131 (1977–1983, 2039–2042, 2052–2058, 2108–2117) |
| Canonical RG-17 | Merge yetkisi kullanıcıda | 2700–2713 |
| FAZ 3-2/3-3/3-4/3-5 | Chunk metadata + citation doğrulama + tier skoru + L2 semantic memory | `chunking_structure_aware.md`, `citation_verifier_contract.yaml`, `source_tier_model.md`, `memory_layers_spec.md` |
| UR-08/UR-18/UR-15 | Hibrit RAG/Graph-RAG, kaynak doğrulama, retention | 22, 32, 29 |
| FAZ 2 `threat_model.md` | TM-07 document-borne, TM-08 PII, TM-10 poisoning | §2 |

---

## 10. QA self-report

```json
{
  "uretim": "rag_graphrag_hybrid.md",
  "track": "STANDARD",
  "esik": 32,
  "kriterler": {"q1": 5, "q2": 5, "q3": 5, "q4": 4, "q5": 5, "q6": 5, "q7": 4, "q8": 4},
  "toplam": 37,
  "verdict": "PASS",
  "kanit": {
    "q1": "§2-§4 parametre tablolari + tek deterministik siralama/fuzyon kurali; her terim tek anlamli",
    "q2": "RAG-02 esik siniri, GRAG-02 sahte kenar, HYB-02 skor ornegi, HYB-03 cift gap, GP-4 batch anomalisi",
    "q3": "§2-§5 formulleri ve esikleri sayisal; §3.1 GP-1..GP-6 ek dis referans olmadan uygulanabilir",
    "q4": "C-6 final_score ile support_score ayrimi 2245-2250 ve source_tier_model §3 ile celiskiyi kapatir; re-rank katsayilari [ESTIMATED]",
    "q5": "§6 SEC-FLAG-007 430/436-437, enum 1670, PII 452-453, provenance 387, citation 2052-2058, escalation 472/475/477",
    "q6": "RAG-01/02, GRAG-01/02, HYB-01/02/03 (>=5, 501)",
    "q7": "IN/OUT §1; egitim/DB kurulumu/benchmark/telif disarida beyanli",
    "q8": "TR govde + EN alan adlari; tablo yogun ama terimler tutarli"
  },
  "consensus": "DEFERRED",
  "capability_gaps": ["embedding_runtime", "vector_store", "graph_runtime", "intent_classifier", "cross_encoder"],
  "translation_flags": 0,
  "muaf_kriterler": []
}
```

**Uyarı (G7, 368–374).** Skor model self-assessment'idir; nihai hüküm bağımsız denetçiye, merge kullanıcıya aittir (RG-17, 2700–2713). Top-k, eşik, hop decay ve gecikme hedefleri canonical'da tanımlı değildir → `[ESTIMATED]` politika değeri olarak beyan edildi; test sonuçları bu sabitlere koşulludur.