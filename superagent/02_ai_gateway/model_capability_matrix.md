# MODEL CAPABILITY MATRIX — FAZ 1 (02_ai_gateway)

**Dosya:** `02_ai_gateway/model_capability_matrix.md` · **Versiyon:** 1.0 (REV-00) · **Track:** STANDARD (min 32/40, internal-spec) · **Consensus:** `DEFERRED` (CR-016)
**Retention:** matris KALICI disk+git; ham prompt/telemetry SESSION_ONLY (canonical 170, 2108–2117).
**Provenance (G9/D5):** CANONICAL `MASTER_FABRIKA.MD.txt` v5.1.0-final (satır atıflı) · `USER_REQUIREMENTS.md` UR-01 (15), UR-02 (16), UR-03 (17), UR-17 (31) · kardeş dosyalar `model_registry.yaml` (NOT_POPULATED), `router_policy.yaml` (model adı içermez), `cost_latency_budgets.yaml`, `key_vault_and_quota_monitor.md`.
**Referans disiplini (G1):** yalnızca doğrulanmış canonical satırlara atıf. Ölçülmemiş her sayı `[ESTIMATED]`; bağlı olmayan yetenek `[CAPABILITY_GAP]` (61, 334).

---

## 1. Amaç

1. Her modelin **5 boyutlu** skorunu (0–1) tek matriste toplamak → routing kararına ölçülebilir gerekçe (UR-02, UR-03).
2. Track bazlı ağırlıkla **deterministik** sıralama üretmek (yeniden üretilebilir, G6).
3. FAZ 3-8 `context_budget_plan.md` L0–L3 bütçeleriyle uyumlu seçim sağlamak (L0 500–1000, L1 2000–5000, L2 5000–20000, L3 ~180000 `[ESTIMATED]`).

**Sınır (G10, 389–395):** bu dosya sağlayıcı portföy kaydı **DEĞİLDİR**; fiyat/context_window/rate limit/lisans **taşımaz**. `model_registry.yaml` `population_status: NOT_POPULATED` kalır, nüfus yalnız `INTAKE_TEMPLATE.md §1` ile dolar. Buradaki skorlar **yönlendirme tavsiyesidir**, registry entry'si değildir.

---

## 2. 5 boyutlu skorlama (0.00–1.00, `[ESTIMATED]`)

| Boyut | Tanım | 0.00 | 1.00 | Ölçüm yolu |
|---|---|---|---|---|
| `reasoning` | Karmaşık mantık zinciri | zincir kopar | çok adımlı doğru | benchmark + golden set (FAZ 8) |
| `instruction_following` | Format/kısıt/uzunluk uyumu | serbest sapma | birebir uyum | şema uyum oranı |
| `hallucination_inverse` | **Ters** (yüksek = az halüsinasyon) | %5+ claim hatası | <%2 | ZH-01/02/03 (943–973) |
| `speed` | p95 latency sınıfı | >6000 ms | <1500 ms | PER-01/02 (981–982), TOOL-02 (1047–1057) |
| `cost_inverse` | **Ters** (yüksek = ucuz) | yüksek $/1M | ~0 $/1M | CST-01/03 (1009–1021) |

Ters boyutlar `1 - risk` biçiminde taşınır; citation'sız factual claim yasağı (58–60) ve confidence <50 REJECT (60) ham orana izin vermez.

---

## 3. Ağırlık matrisi (toplam = 1.00)

| Boyut | FAST | STANDARD | FULL_SECURE |
|---|---:|---:|---:|
| `reasoning` | 0.05 | 0.30 | 0.35 |
| `instruction_following` | 0.20 | 0.25 | 0.20 |
| `hallucination_inverse` | 0.05 | 0.20 | 0.30 |
| `speed` | 0.40 | 0.15 | 0.10 |
| `cost_inverse` | 0.30 | 0.10 | 0.05 |

Track eşikleri canonical (204–210): FAST 28/40 p95 <1500 ms · STANDARD 32/40 p95 <3000 ms · FULL_SECURE 36/40 p95 <6000 ms. Ağırlıklar bu eşiklerle kalibre **tasarım sabitidir** `[ESTIMATED]` — canonical'da ağırlık tablosu yoktur (G3: yeni tasarım, basitleştirme değil).
`weighted_total = Σ(w_i × score_i)`; 2 hane, yarım-yukarı (TRUST-01 yuvarlaması, 1213).

---

## 4. Skor tablosu

| # | model_id | provider | reasoning | instr | hall_inv | speed | cost_inv | FAST | STANDARD | FULL_SECURE |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 | `deepseek_v4.1_flash` | deepseek | 0.75 | 0.80 | 0.90 | 0.90 | 0.90 | **0.87** | 0.83 | 0.83 |
| M2 | `glm_5.3_flash` | openrouter free | 0.65 | 0.70 | 0.85 | 0.85 | 1.00 | 0.86 | 0.77 | 0.76 |
| M3 | `qwen_3.8_27b` | local ollama (ref) | 0.60 | 0.72 | 0.80 | 0.65 | 1.00 | 0.77 | 0.72 | 0.71 |
| M4 | `nemotron_3.5_parse` | nvidia (niş) | 0.55 | 0.88 | 0.88 | 0.75 | 0.70 | 0.76 | 0.74 | 0.74 |
| M5 | `fable_5.2` | frontier (ref) | 0.97 | 0.95 | 0.95 | 0.45 | 0.25 | 0.54 | 0.81 | **0.87** |
| M6 | `gemini_4_hydrogen` | google (multimodal) | 0.85 | 0.88 | 0.88 | 0.75 | 0.45 | 0.70 | 0.81 | 0.84 |
| M7 | `grok_4.7` | xai (real-time) | 0.88 | 0.82 | 0.80 | 0.80 | 0.50 | 0.72 | 0.80 | 0.82 |

FAST sırası: M1 > M2 > M3 > M4 > M7 > M6 > M5. FULL_SECURE sırası: M5 > M6 > M1 > M7 > M2 > M4 > M3. Tüm hücreler `[ESTIMATED]`; her track toplamı §3 formülüyle hesaplanmıştır.

---

## 5. Model kartları

```json
[{"model_id":"deepseek_v4.1_flash","provider":"deepseek","scores":{"reasoning":0.75,"instruction_following":0.80,"hallucination_inverse":0.90,"speed":0.90,"cost_inverse":0.90},"weighted_total":{"FAST":0.87,"STANDARD":0.83,"FULL_SECURE":0.83},
  "strengths":["hız","ucuz","FAST track için optimize","cache-friendly kısa çıktı"],"weaknesses":["uzun reasoning'de kopma","karmaşık çok-kısıtlı talimat karıştırma"],
  "best_for":["FAST track","basit özetleme","format dönüşümü"],"avoid_for":["tıbbi analiz","hukuki metin","kritik güvenlik kodu","standalone factual claim (T1/T2 kaynak yoksa)"],"notes":"[ESTIMATED]; production telemetry ile doğrulanacak. FULL_SECURE'da consensus dışı yardımcı rol (VR-04)."},
 {"model_id":"glm_5.3_flash","provider":"openrouter_free_tier","scores":{"reasoning":0.65,"instruction_following":0.70,"hallucination_inverse":0.85,"speed":0.85,"cost_inverse":1.00},"weighted_total":{"FAST":0.86,"STANDARD":0.77,"FULL_SECURE":0.76},
  "strengths":["sıfır marjinal maliyet","yeterli hız","ucuz toplu iş"],"weaknesses":["free tier rate limit [UNVERIFIED]","reasoning orta","kota kesintisi riski"],
  "best_for":["FAST toplu iş","taslak üretim","cache ısıtma"],"avoid_for":["FULL_SECURE factual claim","consensus oy","yüksek riskli domain"],"notes":"[ESTIMATED]; kesinti halinde circuit OPEN fallback (722–740)."},
 {"model_id":"qwen_3.8_27b","provider":"local_ollama","scores":{"reasoning":0.60,"instruction_following":0.72,"hallucination_inverse":0.80,"speed":0.65,"cost_inverse":1.00},"weighted_total":{"FAST":0.77,"STANDARD":0.72,"FULL_SECURE":0.71},
  "strengths":["veri çıkmaz","API maliyeti yok","egress gerektirmez"],"weaknesses":["donanım bağımlı latency [ESTIMATED]","kurulum YOK → [CAPABILITY_GAP: local_inference]","reasoning sınırlı"],
  "best_for":["CONFIDENTIAL sınıfı veri","air-gap senaryosu","fallback son halka"],"avoid_for":["FULL_SECURE consensus","L3 uzun context","multimodal"],"notes":"[ESTIMATED]; runtime'da kurulu değil → yalnız fallback SON halkası (MCM-04)."},
 {"model_id":"nemotron_3.5_parse","provider":"nvidia","scores":{"reasoning":0.55,"instruction_following":0.88,"hallucination_inverse":0.88,"speed":0.75,"cost_inverse":0.70},"weighted_total":{"FAST":0.76,"STANDARD":0.74,"FULL_SECURE":0.74},
  "strengths":["şema/parse sadakati yüksek","structured output nişi","düşük format sapması"],"weaknesses":["serbest reasoning zayıf","narrative çıktı uygun değil"],
  "best_for":["JSON/USF şema dolumu (637–681)","doc_parser alan çıkarımı (1649–1722)","tool-call argümanı"],"avoid_for":["analiz/özet narrative","FULL_SECURE reasoning zinciri","consensus oy"],"notes":"[ESTIMATED]; yalnız structured output görevlerinde önerilir (MCM-03)."},
 {"model_id":"fable_5.2","provider":"reference_frontier","scores":{"reasoning":0.97,"instruction_following":0.95,"hallucination_inverse":0.95,"speed":0.45,"cost_inverse":0.25},"weighted_total":{"FAST":0.54,"STANDARD":0.81,"FULL_SECURE":0.87},
  "strengths":["en güçlü reasoning","yüksek talimat sadakati","düşük halüsinasyon"],"weaknesses":["pahalı","yavaş (p95 riski, 210)","FAST için ekonomik değil"],
  "best_for":["FULL_SECURE","kritik doğrulama","consensus model-1"],"avoid_for":["FAST track","yüksek hacim toplu iş","latency kritik akış"],"notes":"[ESTIMATED]; referans üst sınır; CST-01 (<$5/oturum, 1009) tek başına aşılabilir."},
 {"model_id":"gemini_4_hydrogen","provider":"google","scores":{"reasoning":0.85,"instruction_following":0.88,"hallucination_inverse":0.88,"speed":0.75,"cost_inverse":0.45},"weighted_total":{"FAST":0.70,"STANDARD":0.81,"FULL_SECURE":0.84},
  "strengths":["görsel/ses/video girdi","uzun context","dengeli kalite"],"weaknesses":["pahalı sayılır","multimodal olmayan görevde fazla yetenek"],
  "best_for":["multimodal görev (UR-11)","belge görüntüsü OCR","STANDARD/FULL_SECURE"],"avoid_for":["tek satır format dönüşümü","cost-first FAST"],"notes":"[ESTIMATED]; modalite beyanı [UNVERIFIED] — provider doküman atfı gelene kadar (G9, 382–388)."},
 {"model_id":"grok_4.7","provider":"xai","scores":{"reasoning":0.88,"instruction_following":0.82,"hallucination_inverse":0.80,"speed":0.80,"cost_inverse":0.50},"weighted_total":{"FAST":0.72,"STANDARD":0.80,"FULL_SECURE":0.82},
  "strengths":["real-time/web sinyali","hızlı","güncel olay bağlamı"],"weaknesses":["hall_inv görece düşük","talimat sadakati orta","citation dışarıdan doğrulanmalı"],
  "best_for":["güncel olay taraması","web sinyali toplama (STAGE 3.5)"],"avoid_for":["citation'sız factual teslim (59)","tıbbi/hukuki","tek başına QA geçişi"],"notes":"[ESTIMATED]; real-time çıktısı untrusted veridir (33); STAGE 2 taraması olmadan contexte girmez."}]
```

---

## 6. Capability gap beyanları

| ID | Gap | Etki | Unblock |
|---|---|---|---|
| `[CAPABILITY_GAP: production_telemetry]` | Gerçek latency/halüsinasyon ölçümü yok | tüm skorlar `[ESTIMATED]`; DRIFT-01 baseline yok (1257–1332) | FAZ 8 benchmark + golden set |
| `[CAPABILITY_GAP: dynamic_recalibration]` | Skorlar statik; otomatik güncellenmez | model sürüm değişimi matrise yansımaz | manuel REV + registry REV-01 |
| `[CAPABILITY_GAP: local_inference]` | Ollama/Qwen kurulu değil | M3 yalnız referans, çağrılamaz | kullanıcı kurulumu |
| `[CAPABILITY_GAP: multi_model_gateway]` | Consensus canlı değil (DEFERRED) | karşılaştırma kör teyitsiz | CT turu + `[ENV:*]` |
| `[UNVERIFIED: model_identity]` | Adlar/sürümler kullanıcı beyanı | adlandırma değişebilir | provider doküman atfı |

---

## 7. Test senaryoları (MCM-01..MCM-07)

| ID | Senaryo | Beklenen | Kanıt |
|---|---|---|---|
| MCM-01 | FAST'te en yüksek `weighted_total`? | `deepseek_v4.1_flash` 0.87 (M2 0.86, fark 0.01) | §4 FAST |
| MCM-02 | FULL_SECURE'da en yüksek reasoning/toplam? | `fable_5.2` reasoning 0.97, FULL 0.87 | §4, §5 |
| MCM-03 | `nemotron_3.5_parse` nerede önerilir? | yalnız structured output/şema; narrative `avoid_for` | §5-M4 |
| MCM-04 | Lokal Qwen fallback zincirinde nerede? | SON halka; `[CAPABILITY_GAP: local_inference]` → şu an çağrılamaz | §6, §5-M3 |
| MCM-05 | Telemetry yokken skor iddiası | her sayı `[ESTIMATED]`, `verified=false`, factual claim olarak teslim edilemez | §6, VR-03 |
| MCM-06 | Aynı skor, farklı ağırlık → sıra değişir mi? | evet: M5 FAST 0.54 ↔ FULL 0.87 | §3, §4 |
| MCM-07 | Bu dosya registry'yi doldurabilir mi? | hayır; registry `NOT_POPULATED`, fiyat/limit burada YOK | §1, `model_registry.yaml` §6 |

---

## 8. Çapraz referanslar

- **FAZ 3-8** `04_docs_memory_context/context_budget_plan.md` — L0–L3 bütçesi; L3 tavanı yalnız onaylı yükleme (K3); M3/M5 seçimini etkiler.
- **FAZ 3-9** `04_docs_memory_context/research_source_selection.md` — source tier / `trust_tier` karşılaştırma ekseni.
- `key_vault_and_quota_monitor.md` — provider partition + kota; M2 free-tier kesintisi buradan izlenir.
- `router_policy.yaml` — model adı içermez; bu matris binding değildir, karar girdisidir.
- `cost_latency_budgets.yaml` — CST-01/PER-01/PER-02 tavanlarıyla ağırlık kalibrasyonu.
- Canonical: 33 (untrusted veri) · 34 (telif/ToS reddi) · 76–78 (dış kaynak sınırları) · 204–210 (risk routing) · 218/229 (`doc_parser`) · 284–320 (cache HIT) · 328–395 (G1–G10) · 452–453 (PII/credential) · 497–536 (QA + DOC/TOOL) · 717–857 (circuit) · 1649–1722 (`doc_parser` spec) · 1960–2130 (DOCUMENT_ANALYSIS) · 2700–2713 (RG-17).

---

## 9. QA self-report (Track: STANDARD, min 32/40, skala 5/3/0 — canonical 507)

```json
{"artifact":"02_ai_gateway/model_capability_matrix.md","track":"STANDARD","minimum_required":"32/40","scoring_scale":"PASS=5 / PARTIAL=3 / FAIL=0 (canonical 507)",
 "criteria":{
  "Q1_clarity":{"score":5,"state":"PASS","evidence":"§2 tek anlamlı boyut tanımı; §3 ağırlık toplamı 1.00"},
  "Q2_completeness":{"score":5,"state":"PASS","evidence":"7 model + 5 gap + 7 test + 6 çapraz ref"},
  "Q3_applicability":{"score":5,"state":"PASS","evidence":"§3 formül + §4 tablo; harici bilgi olmadan hesap edilebilir"},
  "Q4_consistency":{"score":3,"state":"PARTIAL","evidence":"brief örneği FAST 0.86 verir; kendi skor setiyle 0.87 çıkar → E-N1'de belgelendi"},
  "Q5_security":{"score":5,"state":"PASS","evidence":"§1 sınır + §6 gap + G5/G9 atıfları; secret alanı yok"},
  "Q6_testability":{"score":5,"state":"PASS","evidence":"MCM-01..07 her biri beklenen değerli"},
  "Q7_scope":{"score":5,"state":"PASS","evidence":"IN skorlama+ağırlık; OUT fiyat/limit/lisans"},
  "Q8_tone":{"score":5,"state":"PASS","evidence":"tek üslup; spekülatif pazarlama dili yok"}},
 "total":38,"result":"PASS","zero_criterion_check":"hiçbir kriterde 0 yok (519)","consensus":"DEFERRED (CR-016) — bağımsız denetim YAPILMADI","merge_authority":"RG-17: MERGE_USER_SIDE (2700–2713)",
 "declared_content_lines":148,
 "errata_check":{"E1_scale_5_3_0":"OK — 4 kullanılmadı","E2_gaps_in_body":"OK — §6 gövdede","E3_estimated_tags":"OK — tüm skor/ağırlıklar [ESTIMATED]","E4_internal_refs":"OK — §7/§8 bölümleri mevcut","E5_line_count":"declared 148 = disk içerik satırı (write sonrası sayıldı)"},
 "E-N1":"brief: 0.40*0.90+0.30*0.90+0.20*0.80+0.05*0.75+0.05*0.95=0.875→0.88; brief 0.86 yazıyordu. Bu dosya hall_inv=0.90 setiyle 0.8725→0.87 kullanır; sapma gerekçelendirildi.",
 "notes":["Model self-assessment; nihai hüküm bağımsız denetçiye ait (banner kuralı)."]}
```
