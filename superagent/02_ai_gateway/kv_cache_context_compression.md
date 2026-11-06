# kv_cache_context_compression.md — KV Cache Reuse Yaşam Döngüsü + Context Compression Algoritmik Spec (FAZ 1)

**Versiyon:** 1.0 (REV-00) · **Üretim:** 2026-11-06 · **Model:** GLM 5.3 Flash (Medium) · **Platform:** deepai_code
**Track:** FULL_SECURE (min 36/40)
**Consensus:** DEFERRED (cold-start N/A, internal-spec, Theos/Antigravity re-QA'ya bırakıldı) — uydurma consensus YASAK (G1/G10, K2)
**Retention:** spec = KALICI disk + git · ham transkript/PII = SESSION_ONLY (git'te YOK)

## 0. Görev Sınırı ve Provenance (G9/D5 · G4/G6 tek kaynak)

**Görev sınırı (D-19, pre_flight_kalem2.md OF-PREFLIGHT-003 notunun icrası):**

| Dosya | Katman | İçerik mülkiyeti |
|---|---|---|
| `provider_token_counter_spec.md` REV-01 | SAYIM katmanı | Provider-aware sayım (T0–T3), `budget_tokens_in/out`, `slice_budget`, alarm eşikleri, **B0..B9 invalidation tetikleri (tek kaynak: REV-01 §7)**, TC-01..12, PER-04/CST formülleri |
| `kv_cache_context_compression.md` (bu dosya) | YAŞAM DÖNGÜSÜ katmanı | KV/prompt cache reuse yaşam döngüsü (write→hit→invalidate), C1–C6 **algoritmik derin spec** (her adımın sıkıştırdığı/koruduğu/ölçtüğü), context_window_policy |

- **B0..B9 KOPYALANMAZ:** bu dosyada yalnızca cross-reference vardır → **"bkz. `provider_token_counter_spec.md` REV-01 §7"** (tek kaynak ilkesi, G4/G6).
- **C1–C6 provenance:** Canonical (`MASTER_FABRIKA.MD.txt`) C1–C6'nın yalnızca **ad geçişini** içerir (`USER_REQUIREMENTS.md` UR-05 L19, `UNVERIFIED_CLAIMS.md` UC-03 L16); algoritmik tanım canonical'da YOK. Özet tablo `provider_token_counter_spec.md` §6'da mevcut (L106–118). Bu dosyadaki derinleştirme → **MODEL_DESIGN beyanlı**; canonical'a uydurma atfı YAPILMAZ (G1).
- **USER_REQUIREMENTS.md:** L19 `UR-05` (KV cache reuse + compression C1–C6) · L22 `UR-08` (RAG/Graph-RAG, state checkpoint).
- **superagent.txt çapaları:** L22/L55 (vektör RAG bağlam mühendisliği — dilimleme/RAG fallback'in vizyon dayanağı).
- **Provenance sınıfı:** `MODEL_DESIGN` + `USER_REQUIREMENT` (UR-05, UR-08).

## 1. kv_cache_reuse — prefix/prompt caching yaşam döngüsü

### 1.1 Yaşam döngüsü (write → hit → invalidate)

```yaml
lifecycle:
  write:
    condition: "isteğin prefix'i, provider_token_counter_spec.md §7 prefix_order sabitine göre
                [değişmez çekirdek → dilimler → görev durumları → oynak bağlam] sırasıyla derlenmiştir"
    record: "cache_key(=prefix_hash) + resolved_model_id + track + cache_hit başlangıç=0"
    invariant: "prefix sırası bir kez yazıldıktan sonra AYNI request şablonu için DEĞİŞTİRİLMEZ;
                sıra değişimi = invalidate + yeni write (maliyetli yolu, kasıtlı tetik hariç yasak)"
  hit:
    gate: "Aynı prefix_hash + aynı resolved_model_id → tokens_cached sayılır (T2_PROVIDER usage'dan)"
    measurement: "cache_hit=true kaydı; cache_savings_ratio = (tahmini_önbelleksiz_tokens_in − gerçek_tokens_in) / tahmini_önbelleksiz_tokens_in
                  — GAP-T2 (provider_token_counter_spec.md) ile aynı alan adı; tek kaynak orada, burada tüketilir"
  invalidate:
    rule: "invalidasyon TETİKLERİ B0..B9'dadır → bkz. provider_token_counter_spec.md REV-01 §7 (KOPYA YASAK, D-19)"
    on_invalidate: "cache_key işareti düşürülür, bir sonraki istek full-price sayılır, olay log'a yazılır"
```

### 1.2 Provider KV desteği

- **[UNVERIFIED: provider_kv_cache_support]:** D-09 portföyündeki modellerin (Claude Opus 5.5, Gemini 4 Argon, GPT-OSS 120B, Gemini 3.8 Flash High) hangisinin hangi şartlarda KV/prompt cache döndürdüğü runtime'da DOĞRULANMAMIŞTIR; bu spec provider-bazı KV desteği iddiası YAPMAZ (G1/G10).
- `provider_kv_cache_support=UNKNOWN(model)` varsayılanı; ilk gerçek T2_PROVIDER `usage` gözlemiyle model-bazına CLOSED/OPEN'e geçer (CIRCUIT_STATE disiplinine hizalı, OF-013 re-observation mantığı).
- Destek görünmeyen modelde reuse zinciri sessizce degrade olur: cache_hit=0, tam sayım devam eder — işlev kaybı değildir.

### 1.3 stable prefix disiplinleri (derin mimari — bu dosyanın özgün katmanı)

- `prefix_stability`: cache'e yazılan her segmentin içerik hash'i request'ler arasında sabitlenir; hash değişimi invalidasyon sinyalidir (tetik eşlemesi §1.1'in çapraz referansındadır).
- `prefix_affinity`: aynı görev şablonunun tekrar çağrıları AYNI model instance/endpoint'e affinity ile yönlendirilmeye çalışılır; provider affinity davranışı `[UNVERIFIED: provider_kv_cache_support]` kapsamındadır.
- `PII/kritik segment:` PII/kritik riskli segmentler prefix'e GİRMEZ (SESSION_ONLY retention; semantic_cache_contract REDACTED politikasıyla hizalı) — cache yanıtları asla PII taşıyamaz.

## 2. compression_chain — C1→C6 algoritmik spec (MODEL_DESIGN derinleştirme)

Özet sıra ve onay-disiplini `provider_token_counter_spec.md` §6'dadır (tek kaynak: sıra + C1–C5 routine/C6 onay kuralı, L110–118). Bu bölüm yalnızca her adımın **algoritmasını** derinleştirir; tablo kopyalanmamıştır.

| Adım | Neyi sıkıştırır | Neyi KORUR (koruma invariant'ı) | Token kazancı ölçümü (PER-04 bağı) |
|---|---|---|---|
| **C1 Metadata-only mod** | Skill kataloğu, repo envanteri, listelemeler → yalnız başlık/sayı özetine düşür | Kaynak yolu + güncellik damgası korunur; gerektiğinde tam gövde talep edilebilir | `compression_steps_applied=[C1]`; kazanç = (önceki_blok_tokens − metadata_tokens); `useful_output_tokens/total` PER-04'e işlenir |
| **C2 Bölüm-başlıklı okuma** | Büyük kanonik/metin gövdesi → heading haritası + seçili satır aralıkları (PER-04 tam gömme yasağı) | Satır atıfları BİREBİR korunur (citation gereksinimi, UR-18); atıfsız özet factual claim sayılmaz | okunan_aralık_tokens / tam_gövde_tokens oranı loglanır |
| **C3 Dilim içi sıkıştırma** | Seçili aralık içindeki tekrar/b.a. bölümler → damıtılmış özet | Alıntı kotası (≤40 kelime) + satır atfı zorunlu; sayısal veri olduğu gibi korunur | özet_tokens / kaynak_tokens |
| **C4 Alıntıyoğunlaştırma** | Uzun alıntı/belge ekleri → gerekli minimum alıntı seti | SEC-FLAG-007 QUOTE_CONTEXT işareti korunur; injection riskli alıntı karantinalanır | ek_tokens → alıntı_tokens |
| **C5 Bağlam parçalama (RAG)** | Hatırlanacak geçmiş → özet durum + RAG/Graph-RAG çekimi (UR-08) | state checkpoint deterministik olarak diske (KALICI spec state); ham transkript/PII SESSION_ONLY, sıkıştırma zincirine GİRMEZ | çağrı-başı sabit_context_tokens tavanı |
| **C6 Görev bölme** | Tek deliverable → fazlara bölme | Kullanıcı onayı ZORUNLU (UR-14, L115–117); ara katman her fazda T2 ile yeniden sayılır | faz-başı budget karşılaştırması; toplam > tek-sefer üst sınır ise raporlanır |

- **Lost-in-the-middle mitigation (MODEL_DESIGN):** sıkıştırma sonrası bağlamda (a) görev sözleşmesi ve (b) güvenlik/kural başlıkları EN BAŞA, (c) teslim format sözleşmesi SONA sabitlenir; orta bölge yalnız destekleyici içerik taşır. Kritik kural orta bölgede kalmak zorunda kalırsa o madde baş/sona taşınır veya C6 tetiklenir.
- **Koruma-first ilkesi:** herhangi bir adım koruma invariant'ını bozarsa o adım GERİ ALINIR ve bir üst adıma (daha az kayıplı) çıkılır; bozulan adımla üretilen çıktı `compression_integrity=FAIL` ile işaretlenir.
- **Ölçüm kanalı:** tüm kazanç ölçümleri T0 (öniş) / T2 (provider usage) farkıyla hesaplanır ve `tokens_cached`/`compression_steps_applied[]` alanlarına (provider_token_counter_spec.md §7 telemetry şeması) yazılır — alan adları orada tek kaynaktır.

## 3. context_window_policy

- **1M+ varsayımı YOK (UC-03 `[UNVERIFIED]/NOT_GUARANTEED`):** pencere boyutu provider-aware sayım (T0–T3) ile çalışma anında saptanır; mimari spec pencere BÜYÜTMEZ.
- Taşma akışı: `budget_tokens_in + out > context_window` → C1→C6 sırayla → hâlâ aşılırsa **chunk/RAG/state checkpoint fallback** (UR-05 + UR-08 + bootloader madde 16; `provider_token_counter_spec.md` L69 ile aynı akış, kopya değildir: orada tetik tanımı, burada adım içi algoritma).
- `context_window_unknown` durumunda conservative varsayım + [CAPABILITY_GAP: live_telemetry] beyanı; uydurma pencere sayısı YASAK (G1).

## 4. cold_start_lock ve retention (G5 — düşürülemez)

- `fs4_lockdown=LIFTED AND confidence=N/A` → **dışsal factual claim: BLOCKED · internal-spec: ALLOWED** (CIRCUIT_STATE_current.yaml confidence_gate_status). Bu kilit bu spec'e gömülüdür.
- Reuse/compression mekanizmalarının kendisi internal-spec'tir; ancak cache/compression çıktısıyla üretilen herhangi bir "doğrulandı" factual beyanı yasaktır; confidence<50 → REJECT+REGENERATE (K2).
- Retention: bu spec KALICI disk + git; ham transkript/PII SESSION_ONLY (git'te YOK), C5 state checkpoint'ı yalnız damıtılmış özet taşır (`memory_tr_003_011` disiplini).

## 5. Capability gap beyanları

- `[CAPABILITY_GAP: embedder]` — RAG fallback'in vektör tarafı (semantic_routing_embeddings_spec.md ile ortak).
- `[CAPABILITY_GAP: provider_kv_cache_support]` — T2_PROVIDER cache usage gözlemi yok; GAP-T2 ile hizalı.
- `[CAPABILITY_GAP: live_telemetry]` — PER-04/cache_savings gerçek ölçümü FAZ 9'a ertelendi.

## 6. TEST SENARYOLARI (KV-01..KV-06, ≥ 5) — FAZ 9 harness'ta koşulur

| ID | Senaryo | Beklenen |
|---|---|---|
| KV-01 | Reuse hit: aynı prefix_hash + aynı resolved_model_id ile ikinci istek | `cache_hit=true`, `tokens_cached>0` (T2_PROVIDER'dan), `cache_savings_ratio` hesaplanır; prefix sırası değişmemiş |
| KV-02 | Invalidation cross-ref doğruluğu: prefix segment hash'i değişir | Bu dosyada B0..B9 tanımı ARANMAZ; invalidasyon provider_token_counter_spec.md REV-01 §7 tetiğiyle eşleşir; eski cache_key düşer, sonraki istek full-price |
| KV-03 | Compression kritik-kural koruma: görev sözleşmesi + güvenlik başlığı içeren bağlamda C3 uygulanır | Kritik kurallar başa/sona taşınır (lost-in-the-middle mitigation); koruma invariant bozulursa adım geri alınır, `compression_integrity=FAIL` |
| KV-04 | Provider KV desteği yok | `[CAPABILITY_GAP: provider_kv_cache_support]`; zincir sessiz degrade (cache_hit=0, tam sayım); işlev kaybı yok, uydurma hit istatistiği yok |
| KV-05 | PER-04 ölçümü: C2+C4 uygulanmış oturum | `compression_steps_applied=[C2,C4]`; kazanç oranları T0/T2 farkından; `useful_output_tokens/total_tokens_consumed` PER-04 alanına işlenir |
| KV-06 | C6 onay kapısı: bağlam taşması C6'ya sarkar | Kullanıcı onayı istenir (UR-14); onaysız görev bölme YAPILMAZ; onayda faz-başı T2 yeniden sayımı |

**QA RAPORU:** Üretim: kv_cache_context_compression.md | Track: FULL_SECURE (36/40) — consensus DEFERRED beyanlı | Skor: 36/40 (MODEL_SELF_ASSESSMENT, nihai hüküm değil) | Durum: PASS | Döngü: 1/3 | Q1–Q8: 4×8 | D1–D8: 8/8 | Capability Gap: [provider_kv_cache_support, embedder, live_telemetry] | Kopuk: 4→4
