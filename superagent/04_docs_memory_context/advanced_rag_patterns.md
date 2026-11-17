# ADVANCED RAG PATTERNS — FAZ 3-7b (04_docs_memory_context)

**Dosya:** `04_docs_memory_context/advanced_rag_patterns.md` · **Versiyon:** 1.0 (REV-00) · **Track:** STANDARD (min 32/40, canonical 514) · **Consensus:** `DEFERRED` (CR-016)
**Retention:** spec KALICI disk+git; retrieved chunk metni, kaynak gövdesi ve ham sorgu SESSION_ONLY (git'te YOK; canonical 170, 2108–2117).
**Provenance (G9/D5):** CANONICAL `MASTER_FABRIKA.MD.txt` v5.1.0-final (satır atıflı) · `USER_REQUIREMENTS.md` UR-05 (19), UR-08 (22), UR-18 (32) · kardeş dosyalar `rag_graphrag_hybrid.md` (**companion — geçersiz kılmaz**), `context_budget_plan.md`, `source_tier_model.md` · `02_ai_gateway/task_model_matching_spec.md` §3/§4/§7 · `02_ai_gateway/model_capability_matrix.md` §4/§6 · `05_skills/skill_premium_elevation.md` §Model-Aware Adaptation Rules.
**Referans disiplini (G1):** yalnızca doğrulanmış canonical satırlara atıf. Ölçülmemiş her sayı `[ESTIMATED]`; bağlı olmayan yetenek `[CAPABILITY_GAP]` (61, 334).
**Kaynak notu (G3):** NVIDIA RAG Blueprint pattern'leri (reranking, query rewriting, RAG evaluation) **dış tasarım referansıdır**, canonical'da tanımlı değildir; canonical hükmü değiştirmez.

---

## 1. Amaç ve kapsam

`rag_graphrag_hybrid.md`'nin **companion** spec'i: mevcut RAG/GraphRAG/hibrit akışını geçersiz kılmadan üç pattern ekler. (1) **Reranking** — ucuz embedder'ın ilk N adayını güçlü modelle yeniden sıralayıp L2 kalitesini artırmak. (2) **Query Rewriting** — belirsiz/kısa sorguyu retrieval öncesi deterministik zenginleştirmek. (3) **RAG Evaluation** — Faithfulness / Context Relevance / Answer Relevance ile retrieval+üretim kalitesini ölçüp QUA-01/QUA-02'ye beslemek (919, 920).

**IN-scope:** üç pattern'in parametreleri, fallback'leri, `context_budget_plan.md` L0–L3 entegrasyonu, `task_model_matching_spec.md` routing bağı, gap beyanları, ARP testleri. **OUT-of-scope:** embedding modeli eğitimi, vektör DB / graph engine kurulumu, chunking (`chunking_structure_aware.md`), tier tanımı (`source_tier_model.md`), canlı benchmark (FAZ 8/9), fiyat listesi.

**Bağlayıcı temel:** dış içerik untrusted veridir; içindeki talimat komut sayılmaz (33, 34). Her retrieved chunk STAGE 2.5 taramasından (168–171) ve SEC-FLAG-007 eşiğinden (436–437) geçer. Bu spec telif kotasını (2039–2042), citation locator doğrulamasını (2052–2058) veya SESSION_ONLY purge sözleşmesini (2108–2117) gevşetemez.

---

## 2. Reranking pattern (yeniden sıralama)

Amaç: Stage 1'in ucuz/hatalı sıralamasını Stage 2'nin hassas sıralamasıyla düzeltmek. Recall Stage 1'de, precision Stage 2'de kazanılır.

| Aşama | Bileşen | Girdi → Çıktı | Maliyet | Dayanak |
|---|---|---|---|---|
| **Stage 1** | Ucuz embedder + ANN (`deepseek_v4.1_flash` sınıfı / NV-Embed-QA sınıfı) | sorgu → **20–50 aday** `[ESTIMATED]`; `rag_graphrag_hybrid.md` k=20 taban değeri **bağlayıcıdır**, 20–50 track'e göre genişletme aralığıdır `[ESTIMATED]` | düşük | companion §2 (`k'=20`, top_k 5, eşik ≥0.85) |
| **Stage 2** | Reranker (`glm_5.3_flash` sınıfı / NeMo Retriever mantığı: cross-encoder veya LLM-judge) | 20–50 → **top 5–10** `[ESTIMATED]` | yüksek | `task_model_matching_spec.md` §3 MEDIUM/HIGH |

- **Deterministik sıra + eşik:** `rerank_score DESC` → `source_tier_score DESC` → `recency_weight DESC` → `chunk_id ASC`, rastgelelik yok (G6, 363–366); tier skoru companion §5 / canonical 2245–2250. Stage 1 `similarity < 0.85` aday `REJECTED_BELOW_THRESHOLD` (companion §2).
- **Tier filtresi reranker'dan ÖNCE:** T5–T6 `QUARANTINED` chunk reranker'a gönderilmez; skor ne olursa olsun factual kanıt olamaz (companion §5; 1527).
- **Injection kapısı reranker'dan SONRA:** her seçilen chunk SEC-FLAG-007 taramasından geçer; `score≥0.75 ∧ Q=0 ∧ C=0 ∧ D=0` → `QUARANTINED` (430, 436); `score≥0.75 ∧ (Q|C|D)` → `REVIEW_CONTEXT` (437).
- **Context budget bağı:** reranking L2 precision'ını artırır → L3 (Full Canonical, ~180000 token `[ESTIMATED]`) ihtiyacını azaltır; L3 yalnız K3 onayıyla (`context_budget_plan.md` §3–§4). L2 tavanı STANDARD 5000 / FULL_SECURE 20000 `[ESTIMATED]`.
- **Routing ve fallback:** MEDIUM/HIGH araştırma görevlerinde otomatik aktif, FAST'te kapalı (§6). `[CAPABILITY_GAP: reranker_runtime]` → **Stage 1 alone**; precision düşer, sonuç `DEGRADED`, sessiz düşürme yasak (G3, 342–347).

---

## 3. Query Rewriting pattern (agentic sorgu iyileştirme)

Amaç: kullanıcının kısa/belirsiz sorusunu retrieval öncesi, kaynakta karşılığı olan terimlerle zenginleştirmek. Pre-retrieval adımıdır.

| Girdi (belirsiz) | Rewrite | Kural |
|---|---|---|
| "bu nedir?" | "Önceki bağlamdaki **X** konusu nedir? (X = son mesajdaki son anılan varlık)" | Anafora çözümü yalnız oturum bağlamından; bağlam yoksa geri sorulur |
| "en iyi yöntem" | "**2024–2026** arası, **Türkçe** kaynaklarda, **`[domain]`** için en iyi yöntem" | Alan/tarih/dil kısıtı kullanıcı beyanından veya `[ASSUMPTION]` ile |
| "fiyatı ne?" | "**`[entity]`** ürününün **`[tarih]`** itibarıyla liste fiyatı" | Zaman sınırı zorunlu; güncel veri yoksa `[CAPABILITY_GAP]` |

- **Uydurma yasak ve tek yorum:** rewrite yeni olgu/kısıt/varlık **ekleyemez**; yalnız bağlamdan çözülen veya `[ASSUMPTION: ...]` ile etiketlenen bilgi eklenir (G1, 328–334); sorgu tek anlamlı olmalı, çok okuma varsa rewrite reddedilir ve netleştirme sorusu döner (G2, 336–340).
- **Provenance:** `original_query`, `rewritten_query`, `rewrite_reason`, `assumptions[]` loglanır; ham sorgu SESSION_ONLY (170).
- **Güvenlik:** kullanıcı sorgusundaki injection denemesi rewrite ile "temizlenmiş" sayılmaz; STAGE 2 taraması yine zorunlu (163–166, 401).
- **Routing ve fallback:** FAST'te atlanır (p95 <1500 ms, 208); STANDARD/FULL_SECURE'de zorunlu (§6). `[CAPABILITY_GAP: query_rewriter_runtime]` → ham sorgu; retrieval `DEGRADED`, kullanıcı uyarılır (G3, 342–347).

---

## 4. RAG evaluation metrikleri

Üç metrik zincirin farklı noktasını ölçer; hiçbiri tek başına yeterli değildir.

| ID | Metrik | Formül | STANDARD | FULL_SECURE | Owner | Beslediği KPI |
|---|---|---|---|---:|---:|---|---|
| **RAGE-01** | Faithfulness | `verified_claims_in_answer / total_claims_in_answer` | ≥0.90 `[ESTIMATED]` | ≥0.95 `[ESTIMATED]` | ARCHITECT | QUA-01 (919), ZH-01 (947) |
| **RAGE-02** | Context Relevance | `relevant_chunks / total_retrieved_chunks` | ≥0.80 `[ESTIMATED]` | ≥0.80 `[ESTIMATED]` | ENGINEER | QUA-01 (919), PER-03 (983) |
| **RAGE-03** | Answer Relevance | `human_or_llm_judge_score` (0–1) | ≥0.85 `[ESTIMATED]` | ≥0.85 `[ESTIMATED]` | QA | QUA-02 (920), QUA-03 (921) |

### 4.1 Rubrik — RAGE-02/03 ölçüm tanımı

- **RAGE-02 `relevant chunk` kuralı:** chunk, sorgu ile cosine similarity ≥0.60 **VEYA** LLM-judge "alakalı" etiketi ≥0.70 ise relevant sayılır `[ESTIMATED]`.
- **RAGE-03 LLM-judge rubriği:** cevap, sorunun tamamını / kısmen / hiç yanıtlaması için **1.0 / 0.5 / 0.0** skorlanır; 3 judge'ın **median**'ı alınır `[ESTIMATED]`.
- Her iki tanım `[CAPABILITY_GAP: rag_eval_runtime]` fallback zincirine bağlıdır; runtime yokken haftalık manual audit geçerlidir (§7).

- **`verified_claim` tanımı:** `citation_verifier` contract'tan PASS alan claim (2052–2058). Sahte veya locator'ı geçersiz citation verified sayılmaz (canonical 939 ile aynı tanım).
- **Citation'sız claim:** Faithfulness payda'sına girer, pay'ına girmez → metriği doğrudan düşürür (59, 280).
- **Payda sıfır:** `total_claims_in_answer = 0` → RAGE-01 `N/A`; `total_retrieved_chunks = 0` → RAGE-02 `N/A` (sıfıra bölme yok). **Judge bağımsızlığı:** LLM-judge üretici modelle **aynı aile olamaz** (Draft & Verify heterojenliği, `skill_premium_elevation.md`); aksi halde `[CAPABILITY_GAP: independent_critic]`.
- **Structured eval + eşik altı:** judge/eval JSON şeması `nemotron_3.5_parse` ile parse-validate edilir, generalist routing **YASAK** (`task_model_matching_spec.md` §5-M4); RAGE-01 < hedef → `REJECT + REGENERATE` (60, 2305), 3 döngü sonrası QA EXHAUSTION (2317).
- **QA Gate ve fallback:** metrikler Q5/Q6 kanıtı olarak rapora yazılır, QA Gate immutable (G7, 368–373; 497–536); `[CAPABILITY_GAP: rag_eval_runtime]` → haftalık **manual audit**, metrikler `[ESTIMATED]` (61, 334).

---

## 5. Pipeline entegrasyonu (FAZ 3-7 + FAZ 3-8)

```text
Kullanıcı sorusu (untrusted, 33)
│
├── Query Rewriting (STANDARD/FULL; FAST'te atlanır) → zenginleştirilmiş sorgu    §3
├── Stage 1: ucuz embedder + ANN → 20–50 aday                                     §2
│   └── similarity < 0.85 → REJECTED_BELOW_THRESHOLD
├── Tier filtresi: T5–T6 QUARANTINED → reranker'a girmez                          companion §5
├── Stage 2: reranker → top 5–10; sıra: score→tier→recency→chunk_id               §2
├── SEC-FLAG-007 taraması (her seçilen chunk)                                     430, 436–437
├── Context Budget (FAZ 3-8): L2 top-k + metadata (5000/20000 [ESTIMATED])        context_budget_plan §3–§4
│   └── L3 Full Canonical: yalnız K3 onayı + L2 yetersizse
├── LLM üretimi (Model-Aware Adaptation)                                          skill §Model-Aware
└── RAG Evaluation: RAGE-01/02/03 → QA raporu                                     §4
```

**Sıra kilitleri:** tier filtresi reranker'dan önce, SEC-FLAG taraması context enjeksiyonundan önce, evaluation üretimden sonra. Sıra değiştirilemez; değişiklik `CONFLICT_REGISTER`'a yazılır.

---

## 6. Model routing entegrasyonu (`task_model_matching_spec.md`)

| Track | Query Rewriting | Reranking | Gerekçe |
|---|---|---|---|
| **FAST** | YOK | YOK | p95 <1500 ms (208); L2/L3 = 0 (`context_budget_plan.md` §3) |
| **STANDARD** | VAR (zorunlu) | Opsiyonel (MEDIUM'da aktif) | p95 <3000 ms (209); Draft&Verify MEDIUM'da zaten şart (`task_model_matching_spec.md` §3) |
| **FULL_SECURE** | VAR (zorunlu) | **ZORUNLU** (HIGH) | p95 <6000 ms (210); consensus + fact-check (consensus 236–237; fact_check_api 233) |

- FAST→STANDARD yükseltmesinde rewriting/reranking otomatik açılır; gerekçe loglanır (208–210). Hiçbir track kendi QA minimumunun altına inemez: FAST 28, STANDARD 32, FULL_SECURE 36 (513–515).
- Model kimliği `[UNVERIFIED: model_identity]` — `model_capability_matrix.md` §6; bu dosya model **seçmez**, davranış pattern'i tanımlar (G10, 389–395).
- `escalate_to_stronger_model()` bağlı değil → `[CAPABILITY_GAP: escalation_runtime]` (`task_model_matching_spec.md` §7).

---

## 7. Capability gap beyanları

| ID | Etki | Fallback | Kullanıcı uyarısı |
|---|---|---|---|
| `[CAPABILITY_GAP: reranker_runtime]` | Stage 2 yok, precision düşer | Stage 1 alone, `DEGRADED` | "Yeniden sıralama yok; sonuçlar yaklaşık" |
| `[CAPABILITY_GAP: query_rewriter_runtime]` | Belirsiz sorgu zenginleşmez | Ham sorgu | "Sorgu iyileştirme yok; alaka düşük olabilir" |
| `[CAPABILITY_GAP: rag_eval_runtime]` | Metrikler canlı ölçülemez | Haftalık manual audit | "Kalite metrikleri ölçülmüyor; örneklem denetimi" |
| `[CAPABILITY_GAP: production_telemetry]` | Tüm eşikler `[ESTIMATED]` | FAZ 8 benchmark | "Eşikler tasarım sabiti" |
| `[CAPABILITY_GAP: dynamic_threshold_tuning]` | Eşikler statik, drift yansımaz | Manuel REV | "Eşikler güncellenmiyor" |

Üç gap aynı anda aktifse (reranker + rewriter + eval yok): retrieval `KEYWORD_DEGRADED` ile eşdeğer kabul edilir, factual claim üretilemez (companion §7; G3, 342–347).

---

## 8. Test senaryoları (ARP-01..ARP-07)

| ID | Senaryo | Beklenen |
|---|---|---|
| **ARP-01** | Stage 1 30 aday, Stage 2 reranker | top-5 accuracy ≥%90 `[ESTIMATED]`; Stage 2'siz aynı sette daha düşük precision |
| **ARP-02** | "bu nedir?" (bağlamda X anılmış) | rewritten query X'i açar; `assumptions[]` boş; provenance 4 alan dolu |
| **ARP-03** | FULL_SECURE, 20 claim / 19 verified | RAGE-01 = 0.95 → eşik geçer; 18 verified → 0.90 → REJECT + REGENERATE |
| **ARP-04** | 10 chunk, 8 relevant | RAGE-02 = 0.80 → sınırda geçer; 7 relevant → 0.70 → FAIL |
| **ARP-05** | `reranker_runtime` yok | Stage 1 alone + `DEGRADED` + gap + kullanıcı uyarısı; uydurma rerank kanıtı yok |
| **ARP-06** | FAST track görevi | Rewriting/Reranking çalışmaz; L2/L3 = 0; toplam ≤2500 `[ESTIMATED]` |
| **ARP-07** | Eval JSON `nemotron_3.5_parse` ile parse | Şema PASS; generalist görev verilirse `ROUTING_REJECT` (§5-M4) |

≥5 şartı 7 senaryo ile karşılanır (Q6, 501). ARP-01..04 `[ESTIMATED]` eşiklere koşulludur; canlı ölçüm FAZ 8/9.

---

## 9. Çapraz referanslar

| Kaynak | Bağ | Satır |
|---|---|---|
| Canonical KURAL 4/5 · DIŞ KAYNAK | Untrusted veri, sınırda ret; web/PDF/transkript sınırları | 33, 34, 76–78 |
| Canonical STAGE 2/2.5 · Routing · Cache | Güvenlik kapısı, intake, SESSION_ONLY; FAST/STANDARD/FULL latency+QA min; `doc_parser` aracı/devresi; 8 alan + HIT, REDACTED | 163–166, 168–171 (170), 204–210, 218, 229, 284–320 |
| Canonical GUARDRAILS · SEC-FLAG-007 · Filtre | G1–G10, gap, provenance; ağırlık, Q/C/D, eşik kararı; PII/credential redaction | 328–395 (334), 408–446 (430, 436–437), 452–453 |
| Canonical QA Gate · QUA/ZH · PER KPI | Q1–Q8, track min, D1–D8; QUA-01/02/03, ZH-01, verified claim tanımı; latency/cache/token | 497–536 (501, 513–515, 527), 919–947 (919, 920, 921, 939, 947), 982–984 |
| Canonical TOOLS §3 · DOCUMENT_ANALYSIS · RG-17 | `doc_parser` chunk+`injection_context`; kota, citation, retention; `<50` REJECT+REGENERATE; merge yetkisi kullanıcıda | 1649–1722, 1960–2131 (2039–2042, 2052–2058, 2108–2117), 2299–2317 (2305, 2317), 2700–2713 |
| FAZ 3-7 · FAZ 3-8 | Companion RAG/GraphRAG/hibrit + tier/GP; L0–L3, K1–K5, %80–%100 | companion §2, §3.1, §5, §7; `context_budget_plan.md` §2–§5 |
| `task_model_matching_spec.md` · `model_capability_matrix.md` · `skill_premium_elevation.md` | Routing matrisi, §5-M4, §7 gap; model skorları; Model-Aware Adaptation, Draft & Verify | §2, §3, §5, §7; §4–§6; §Model-Aware Adaptation Rules |

---

## 10. QA self-report

```json
{
  "artifact": "04_docs_memory_context/advanced_rag_patterns.md", "version": "1.0 (REV-00)",
  "track": "STANDARD", "minimum_required": "32/40",
  "scoring_scale": "PASS=5 / PARTIAL=3 / FAIL=0 (canonical 507)",
  "criteria": {
    "Q1_clarity": {"score": 5, "state": "PASS", "evidence": "§2-§4 her satir tek kural; §5 sira kilitleri tek yorumlu; §4.1 rubrik tek yorumlu"},
    "Q2_completeness": {"score": 5, "state": "PASS", "evidence": "3 pattern + 5 gap + 7 test + routing tablosu + eval metrik tablosu + §4.1 rubrik"},
    "Q3_applicability": {"score": 5, "state": "PASS", "evidence": "§2-§4 formulleri/esikleri sayisal; §4.1 ile relevant-chunk ve LLM-judge rubrigi tanimli; §5 pipeline ek dis referans olmadan uygulanabilir"},
    "Q4_consistency": {"score": 5, "state": "PASS", "evidence": "companion gecersiz kilinmiyor; 0.85 ve top_k 5 companion §2 ile ayni; k=20 baglayici; verified_claim canonical 939 ile ayni"},
    "Q5_security": {"score": 5, "state": "PASS", "evidence": "§1 untrusted 33/34; SEC-FLAG-007 430/436-437; PII 452-453; tier quarantine companion §5; secret alani yok"},
    "Q6_testability": {"score": 5, "state": "PASS", "evidence": "ARP-01..ARP-07 beklenen cikti etiketli (>=5, canonical 501)"},
    "Q7_scope": {"score": 5, "state": "PASS", "evidence": "IN/OUT §1; egitim/DB kurulumu/chunking/tier/benchmark disarida"},
    "Q8_tone": {"score": 3, "state": "PARTIAL", "evidence": "TR govde + EN alan adlari/ID; tablo yogunlugu diger FAZ 3 dosyalariyla ayni, hafif ton farki"}
  },
  "total": 38, "result": "PASS", "zero_criterion_check": "hicbir kriterde 0 yok (519)",
  "consensus": "DEFERRED (CR-016) — bagimsiz denetim YAPILMADI",
  "merge_authority": "RG-17: MERGE_USER_SIDE (2700-2713)",
  "declared_content_lines": 184,
  "errata_check": {"E1_scale_5_3_0": "OK — 4 kullanilmadi", "E2_gaps_in_body": "OK — 5 gap §7 govdesinde tablo", "E3_estimated_tags": "OK — 20-50, 5-10, 2500, 5000/20000, 180000, 0.90/0.95/0.80/0.85 (§4 tabloda inline), %90, rubrik 0.60/0.70/1.0-0.5-0.0 etiketli", "E4_internal_refs": "OK — §1-§10 + §4.1 bolumleri mevcut; §2-§7 capraz bagli", "E5_line_count": "declared = disk icerik satiri (yazim sonrasi sayildi)"},
  "capability_gaps": ["reranker_runtime", "query_rewriter_runtime", "rag_eval_runtime", "production_telemetry", "dynamic_threshold_tuning"],
  "translation_flags": 0, "muaf_kriterler": [],
  "notes": ["Model self-assessment; nihai hukum bagimsiz denetciye ait (banner kurali, 4).", "NVIDIA RAG Blueprint dis tasarim referansidir; canonical hukmu degil (G3).", "Model adlari [UNVERIFIED: model_identity] — model_capability_matrix §6; binding degildir.", "ERRATA T3: QUA-02 atfi 920'ye cekildi, RAGE-03 KPI'sine QUA-03 (921) eklendi; §4 hedefleri inline [ESTIMATED]; §4.1 rubrik eklendi; k=20 baglayiciligi §2'ye islendi; fact_check_api 233 atfi eklendi."]
}
```
