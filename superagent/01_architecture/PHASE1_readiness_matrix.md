# PHASE 1 READINESS MATRIX — hedef paket (GİRDİ 5) | 2026-11-04T08:55:11+00:00

**Track:** FULL_SECURE (min 36/40) · **Consensus:** `[DEGRADED]` (tek model runtime, CR-013) → her Faz 1 çıktısında beyan zorunlu.
**Engel:** `superagent.txt` = `[UNREADABLE]` (kullanıcı beyanı kanıtla reddedildi, CR-010). Gateway anlatısının birincil kaynağı yok.

## Dosya bazlı hazırlık durumu

| # | Deliverable | Canonical dayanak (satır) | superagent.txt'e bağımlılık | Durum | Üretim kararı |
|---|---|---|---|---|---|
| 1 | `01_architecture/superagent_architecture.md` | ARCHITECTURE 85–320 (5 katman, veri akışı, CB state map, tool registry, internal adapters) | **KISMİ** — "Super Agent tanımı / temel bileşenler / karşılaştırma" bölümleri | 🟡 HAZIR (canonical-türevli) + `[SOURCE_GAP]` işaretli 3 bölüm | Üretilebilir |
| 2 | `02_ai_gateway/ai_gateway_spec.md` | — (canonical'da AI Gateway bölümü YOK; yalnızca ROUTING 37–55, Risk-Based Routing 204–210) | **YÜKSEK** — gateway/semantik/kaskad anlatımı | 🔴 BLOCKED | superagent.txt bekleniyor |
| 3 | `02_ai_gateway/model_registry.yaml` | Tool Registry 212–221; METRICS Model Karşılaştırma 1414–1421 | ORTA — model portföyü | 🟡 iskelet canonical'dan; portföy `[SOURCE_GAP]` | Üretilebilir (iskelet) |
| 4 | `02_ai_gateway/router_policy.yaml` | Risk-Based Routing 204–210; Domain Routing 43–55; Confidence Routing bantları 2299–2320 | ORTA | 🟡 canonical'dan türetilebilir | Üretilebilir |
| 5 | `02_ai_gateway/cascade_policy.yaml` | Circuit Breaker 717–858 (retry/backoff, best-effort, LOCKDOWN, DEGRADED_MULTI) | **YÜKSEK** — kaskad yönlendirme anlatımı | 🔴 BLOCKED (canonical CB ≠ model cascade) | superagent.txt bekleniyor |
| 6 | `02_ai_gateway/semantic_routing_embeddings_spec.md` | — (canonical'da embedding/semantic routing YOK; yalnızca semantic CACHE 284–320) | **YÜKSEK** | 🔴 BLOCKED | uydurma riski yüksek → üretilmez |
| 7 | `02_ai_gateway/semantic_cache_contract.yaml` | Semantic Cache Security Contract 284–320 (8 alan, CACHE HIT, REDACTED) | DÜŞÜK | 🟢 HAZIR | Üretilebilir |
| 8 | `02_ai_gateway/provider_token_counter_spec.md` | METRICS PER-04 Token Efficiency (Senaryo 41, 3847), Maliyet formülleri 1013–1025 | DÜŞÜK | 🟢 HAZIR | Üretilebilir |
| 9 | `02_ai_gateway/kv_cache_context_compression.md` | bootloader madde 16; CONTEXT_LOADING_CONTRACT (GİRDİ 3c) | ORTA | 🟡 kısmi | Üretilebilir (policy düzeyi) |
| 10 | `02_ai_gateway/master_prompt_compiler_spec.md` | USF JSON şeması 637–681; TRANSLATION 587–702; skill_preflight 4639+ | **YÜKSEK** | 🔴 BLOCKED | superagent.txt bekleniyor |
| 11 | `02_ai_gateway/model_agnostic_portability_contract.md` | TRANSLATION_RULES 587–702 (4 adaptasyon haritası, `[TRANSLATION_ADAPTATION]`, kalite skorlama) | DÜŞÜK | 🟢 HAZIR | Üretilebilir |
| 12 | `02_ai_gateway/vendor_lock_in_risk_register.md` | G9 TOOL PROVENANCE 382; G10 389–395; DIŞ KAYNAK 70–83 | ORTA | 🟡 | Üretilebilir |
| 13 | `02_ai_gateway/cost_latency_budgets.yaml` | Risk-Based Routing 204–210 (p95 1500/3000/6000 ms, maliyet çarpanı 1x/2x/4.5x), TOOL-02 p95 eşikleri 1047–1057, CST-01/03 (3881, 3910) | DÜŞÜK | 🟢 HAZIR | Üretilebilir |

**Özet (ilk değerlendirme):** 🟢 4 dosya tam hazır · 🟡 5 dosya kısmi · 🔴 4 dosya BLOCKED.

## GÜNCEL DURUM (4. tur — Faz 1 kısmi üretim sonrası)

| Durum | Dosyalar |
|---|---|
| ✅ **ÜRETİLDİ (5)** | `router_policy.yaml` 39/40 · `ai_gateway_spec.md` 38/40 · `provider_token_counter_spec.md` 38/40 · `semantic_cache_contract.yaml` 39/40 · `master_prompt_compiler_spec.md` 37/40 |
| ⏸ **HELD (6)** | `superagent_architecture.md`, `cascade_policy.yaml`, `kv_cache_context_compression.md` (içerik token_counter §6–§7'de), `model_agnostic_portability_contract.md`, `vendor_lock_in_risk_register.md`, `cost_latency_budgets.yaml` |
| ⛔ **NOT_PRODUCED (2)** | `semantic_routing_embeddings_spec.md` (canonical 0 dayanak + embedder yok), `model_registry.yaml` (portföy verisi yok → boş şema = stub, üretilmedi) |

Not: `router_policy` ve `master_prompt_compiler` ilk değerlendirmede 🔴/🟡 idi; kullanıcı kararı D-08 + canonical türetme (ROUTING 204–210, USF 637–681, TRANSLATION 587–702, GİRDİ 3c) ile STANDARD track'te üretilebilir hâle geldi. `superagent.txt` gelince REV-01/REV-02 revizyonları uygulanır.

## Neden BLOCKED dosyalar üretilmiyor

1. `ai_gateway_spec.md`, `cascade_policy.yaml`, `semantic_routing_embeddings_spec.md`, `master_prompt_compiler_spec.md` için canonical'da karşılık bölüm **yok** (tarama: `grep -i "embedding|semantic routing|cascade|gateway" MASTER_FABRIKA` → yalnızca semantic CACHE ve circuit breaker).
2. Kullanıcının belirttiği içerik `superagent.txt`'te → dosya erişilemez → bu dosyaları yazmak **uydurma** olur (G1 ANTI-HALLUCINATION, satır 328; bootloader §0).
3. FULL_SECURE track'te `[SOURCE_GAP]` ile üretilen spec, QA Q3 (Uygulanabilirlik) ve Q2 (Tamlık) skorunu düşürür → 36/40 eşiği riske girer.

## Önerilen yürütme sırası (kullanıcı onayına sunuldu)

- **Seçenek A (önerilen):** `superagent.txt` gövdesini sohbete yapıştır / yeniden yükle → 13 dosyanın tamamı tek fazda FULL_SECURE üretilir.
- **Seçenek B:** 🟢 4 dosya + 🟡 5 dosya şimdi üretilir (her birinde `[SOURCE_GAP: superagent.txt]` + `DRAFT` etiketi), 🔴 4 dosya Faz 1b'ye kalır.
- **Seçenek C:** Yalnızca `01_architecture/superagent_architecture.md` (canonical-türevli) üretilir; gateway paketi komple bekler.
