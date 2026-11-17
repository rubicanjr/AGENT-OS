# TASK ↔ MODEL MATCHING SPEC — FAZ 1 (02_ai_gateway)

**Dosya:** `02_ai_gateway/task_model_matching_spec.md` · **Versiyon:** 1.1 (REV-01, ERRATA T3) · **Track:** STANDARD (min 32/40, canonical 514) · **Consensus:** `DEFERRED` (CR-016)
**Retention:** spec KALICI disk+git; ham prompt/telemetry SESSION_ONLY (canonical 170, 2108–2117).
**Provenance (G9/D5):** CANONICAL `MASTER_FABRIKA.MD.txt` v5.1.0-final (satır atıflı) · `02_ai_gateway/model_capability_matrix.md` §3/§4/§5/§6 · `05_skills/skill_premium_elevation.md` §Model-Aware Adaptation Rules · `USER_REQUIREMENTS.md` UR-02/UR-03.
**Referans disiplini (G1):** yalnızca doğrulanmış canonical satırlara atıf (330–334). Ölçülmemiş her sayı `[ESTIMATED]`; bağlı olmayan yetenek `[CAPABILITY_GAP]` (61, 334).
**Model kimliği (G10):** model adları `[UNVERIFIED: model_identity]` — matris §6; registry `population_status: NOT_POPULATED`.

---

## 1. Amaç

1. Görev karmaşıklığı × model skoru → **deterministik** routing kararı üretmek (G6, 363–366).
2. Zayıf modelde başlayan görevi, QA eşiği altında kalınca **güçlü modele** taşımak (beyan ile, sessiz taklit yok — G1, 328–334).
3. Maliyet optimizasyonu: LOW/MEDIUM görevde pahalı modeli boşa yakmamak (CST-01/CST-03, 1009–1021; PER-04, 984).

**Sınır (G10, 389–395):** bu dosya model **seçimini bağlamaz**; `router_policy.yaml` model adı içermez, matris karar **girdisi**dir (matris §8). Fiyat/context_window/rate limit/lisans burada **YOK** — registry nüfusu `INTAKE_TEMPLATE.md §1` ile dolar (matris §1).

---

## 2. Görev Karmaşıklık Sınıfları

| Sınıf | Tanım | Tipik görev | Taban Track |
|---|---|---|---|
| `LOW` | tek adım, tek çıktı, doğrulama minimal | özetleme, basit sınıflandırma, format dönüşümü | FAST (204–210) |
| `MEDIUM` | çok adımlı, kaynak/format kontrolü gerekir | belge analizi, orta düzey kod, araştırma | STANDARD (204–210) |
| `HIGH` | yüksek riskli domain veya uzun mantık zinciri | tıbbi/hukuki/finansal analiz, kritik güvenlik kodu, karmaşık reasoning | FULL_SECURE (54, 204–210) |

Sınıf ataması STAGE 0 REQUEST CLASSIFIER çıktısıdır (150–152). Sınıf `HIGH` ise Track **FULL_SECURE**'dan aşağı olamaz (54).

---

## 3. Routing Matrisi

| Görev Karmaşıklığı | Model Skoru | Aksiyon |
|---|---|---|
| LOW | >0.70 | `use_current_model()` |
| LOW | <0.70 | `use_current_model()` + CoT |
| MEDIUM | >0.80 | `use_current_model()` |
| MEDIUM | <0.80 | `use_current_model()` + Draft&Verify |
| HIGH | ≥0.87 | `use_current_model()` |
| HIGH | <0.87 | `escalate_to_stronger_model()` |

Skor kaynağı matris §4 `weighted_total` (`[ESTIMATED]`). Eşikler `0.70 / 0.80 / 0.87` **tasarım sabitidir** `[ESTIMATED]`; canonical'da routing eşik tablosu yoktur (G3: yeni tasarım, basitleştirme değil).
HIGH escalation taban eşiği `0.80` (skill §Task Escalation Kuralı `[ESTIMATED]`) ile uyumludur: `0.87 ≥ 0.80` olduğu için `use_current_model()` üst hücresi escalation tetiklemez; matris §4 FULL_SECURE maksimum skoru `0.87` olduğundan `≥0.87` hücresi ulaşılabilirdir.
`use_current_model()` = mevcut model + Track adım sayısı (skill §1: FAST 1 / STANDARD 2 / FULL_SECURE 4).
Draft&Verify heterojen çift model ister; A ve B aynı provider ailesi olamaz (skill §Draft & Verify; matris VR-04).
`escalate_to_stronger_model()` runtime'da bağlı değil → `[CAPABILITY_GAP: escalation_runtime]` (skill 173).

---

## 4. Track Bazlı Routing

| Track | Birincil model (matris §4) | Skor | Yedek / şart |
|---|---|---:|---|
| FAST | `deepseek_v4.1_flash` | 0.87 | `glm_5.3_flash` 0.86 — kota/429 → Early Exit (skill §3) |
| STANDARD | `glm_5.3_flash` | 0.77 | `deepseek_v4.1_flash` 0.83 + Draft&Verify |
| FULL_SECURE | `fable_5.2` | 0.87 | `gemini_4_hydrogen` 0.84; consensus zorunlu (236–237) |

- FAST: DeepSeek skoru >0.70 koşulunu sağlar → doğrudan kullanım (matris §4).
- STANDARD: DeepSeek 0.83 >0.80 olsa da standalone factual claim'de Draft&Verify şarttır (matris §5-M1 `avoid_for`; 59).
- FULL_SECURE: kullanıcı talebindeki "Qwen4-Max" matris §4'te **yok** → `[CAPABILITY_GAP: multi_model_gateway]`; karşılık gelen referans `fable_5.2` (matris §6). DeepSeek 0.83 <0.87 → HIGH sınıfında escalation zorunlu (matris §4; §3).
- Hiçbir track kendi minimum QA skorunun altına inemez: FAST 28, STANDARD 32, FULL_SECURE 36 (30, 513–515).

---

## 5. Özel Routing Kuralları

| Model | Kural | Canonical/matris dayanak |
|---|---|---|
| `nemotron_3.5_parse` | Yalnız structured output / şema dolumu / parse-validate; generalist routing YASAK → `ROUTING_REJECT` | matris §5-M4; 637–681, 1649–1722 |
| `qwen_3.8_27b` | Yalnız lokal/mahremiyet fallback + Türkçe görev adaptasyonu; şu an çağrılamaz | matris §5-M3; `[CAPABILITY_GAP: local_inference]` |
| `gemini_4_hydrogen` | Girdi multimodal ise (görsel/ses/video) | matris §5-M6; modalite `[UNVERIFIED]` |
| `grok_4.7` | Real-time/web sinyali gerekiyorsa; çıktı untrusted veridir | matris §5-M7; 33, 163–166 |

- `qwen_3.8_27b` için "sadece Türkçe" kısıtı `[ESTIMATED]` tasarım sabitidir; matris §5-M3 bu kısıtı taşımaz — çelişki değil, **daraltma** olarak beyan edilir (G3).
- Grok çıktısı STAGE 2 taraması olmadan contexte girmez (33; 163–166).

---

## 6. Escalation Protokolü

```text
TETİK: QA skoru < 32/40            # STANDARD eşiği (514); FAST için 28/40 (513)
   │
   ├── escalation_count < 2 → bir üst model (matris §4 sıralaması)
   ├── escalation_count = 2 → DUR; QA EXHAUSTION + kullanıcıya beyan (552)
   └── hedef model bağlı değil → [CAPABILITY_GAP: escalation_runtime] (skill 173)
```

- **Maksimum 2 escalasyon** — maliyet kontrolü (CST-01 <$5/oturum, 1009) `[ESTIMATED]` tasarım sabiti; canonical'da escalasyon sayı tavanı yoktur.
- Log formatı: `[ESCALATION: model_A → model_B, sebep: QA_skor_düşük]`
- Escalation, QA döngüsünün **yerine** geçmez; toplam 3 QA döngüsü sınırı korunur (551–552; G7, 368–373).
- `HIGH` sınıfında hedef model `fable_5.2`; benign görevde `DEFENSE_CONTEXT` (`D`) flag zorunlu (425, 437; skill 137).
- Escalation beyanı raporlanır; sessizce taklit edilmez (G1, 328–334).

---

## 7. Capability Gap Beyanları

| ID | Etki | Unblock |
|---|---|---|
| `[CAPABILITY_GAP: runtime_routing]` | Routing manuel/insan kararı; otomatik gateway yok (matris §6) | gateway kablolaması |
| `[CAPABILITY_GAP: dynamic_recalibration]` | Skorlar statik; model sürüm değişimi matrise yansımaz | manuel REV + registry REV-01 |
| `[CAPABILITY_GAP: escalation_runtime]` | `escalate_to_stronger_model()` çağrılamaz | routing kablolaması |
| `[CAPABILITY_GAP: multi_model_gateway]` | Consensus/Draft&Verify canlı değil (`DEFERRED`, CR-016) | CT turu + `[ENV:*]` |
| `[CAPABILITY_GAP: production_telemetry]` | Tüm skor/eşikler `[ESTIMATED]`; DRIFT-01 baseline yok (1257–1332) | FAZ 8 benchmark |
| `[CAPABILITY_GAP: independent_critic]` | Draft&Verify kör noktası: heterojen denetçi aynı bias/hata sınıfını paylaşabilir; ortak hata yakalanmaz (skill §Draft & Verify) | farklı provider + konsensus turu |

---

## 8. Test Senaryoları (TMM-01..TMM-06)

| ID | Senaryo | Beklenen |
|---|---|---|
| TMM-01 | FAST + `deepseek_v4.1_flash` (0.87 >0.70) | `use_current_model()`, 1 adım CoT (matris §4; skill §1) |
| TMM-02 | HIGH + `deepseek_v4.1_flash` (0.83 <0.87) | `escalate_to_stronger_model()` → `fable_5.2`; tek başına teslim YOK (54, 59) |
| TMM-03 | MEDIUM + `glm_5.3_flash` (0.77 <0.80) | `use_current_model()` + Draft&Verify; heterojen A/B şart |
| TMM-04 | `nemotron_3.5_parse` + generalist (blog/özet) | `ROUTING_REJECT` + log (matris §5-M4; skill 133) |
| TMM-05 | `escalate_to_stronger_model()` çağrısı, runtime yok | `[CAPABILITY_GAP: escalation_runtime]` + manuel routing beyanı (skill 173) |
| TMM-06 | 2 escalasyon sonrası hâlâ QA <32/40 | QA EXHAUSTION; 3. escalasyon YOK; kullanıcıya beyan (31, 552) |

---

## 9. Çapraz Referanslar

- `02_ai_gateway/model_capability_matrix.md` — §3 ağırlıklar, §4 skorlar, §5 model kartları, §6 gap listesi.
- `05_skills/skill_premium_elevation.md` — §Model-Aware Adaptation Rules; §1 Adaptif Düşünme; §3 Early Exit; Draft&Verify; escalation pseudo-code.
- **FAZ 3-8** `04_docs_memory_context/context_budget_plan.md` — L0–L3 bütçesi, %80 eject eşiği (skill 162–167).
- `02_ai_gateway/key_vault_and_quota_monitor.md` — provider partition + kota; free-tier 429 buradan izlenir.
- `02_ai_gateway/router_policy.yaml` — model adı içermez; bu spec binding değildir.
- `02_ai_gateway/cost_latency_budgets.yaml` — CST-01/PER-01/PER-02 tavanları; escalasyon maliyet tavanı buradan okunur.
- Canonical: 30 · 33 · 54 · 58–60 · 61 · 150–152 · 163–166 · 170 · 204–210 · 236–237 · 328–395 · 396–446 · 452–453 · 497–536 · 637–681 · 717–857 · 943–973 · 981–998 · 1009–1021 · 1213 · 1649–1722 · 2108–2117 · 2700–2713.

---

## 10. QA Self-Report (Track: STANDARD, min 32/40, skala 5/3/0 — canonical 507)

```json
{"artifact":"02_ai_gateway/task_model_matching_spec.md","version":"1.1 (REV-01, ERRATA T3)","track":"STANDARD","minimum_required":"32/40","scoring_scale":"PASS=5 / PARTIAL=3 / FAIL=0 (canonical 507)",
 "criteria":{
  "Q1_clarity":{"score":5,"state":"PASS","evidence":"§3 her satır tek aksiyon; §6 tek tetik + tek tavan"},
  "Q2_completeness":{"score":5,"state":"PASS","evidence":"3 karmaşıklık sınıfı + 6 routing satırı + 4 özel kural + 6 gap + 6 test"},
  "Q3_applicability":{"score":5,"state":"PASS","evidence":"§3 tablo + §6 pseudo-code; harici referans olmadan uygulanabilir"},
  "Q4_consistency":{"score":3,"state":"PARTIAL","evidence":"§6 tetik 32/40 STANDARD eşiğidir; FAST 28/40 (513) için eşik daraltması beyan edildi — tek global eşik değil. HIGH eşiği artık skill 0.80 tabanı + matris 0.87 tavanıyla tutarlı; QA tetik eşiği hâlâ track başına farklı"},
  "Q5_security":{"score":5,"state":"PASS","evidence":"§1 sınır + §5 untrusted veri + §7 gap (independent_critic dahil) + G1/G7/G10 atıfları; secret alanı yok"},
  "Q6_testability":{"score":5,"state":"PASS","evidence":"TMM-01..06 her biri beklenen aksiyon/etiketli"},
  "Q7_scope":{"score":5,"state":"PASS","evidence":"IN routing kararı + escalation; OUT fiyat/limit/lisans/registry nüfusu"},
  "Q8_tone":{"score":5,"state":"PASS","evidence":"tek üslup; pazarlama/spekülatif dil yok"}},
 "total":38,"result":"PASS","zero_criterion_check":"hiçbir kriterde 0 yok (519)","consensus":"DEFERRED (CR-016) — bağımsız denetim YAPILMADI","merge_authority":"RG-17: MERGE_USER_SIDE (2700–2713)",
 "declared_content_lines":155,
 "errata_check":{"E1_scale_5_3_0":"OK — 4 kullanılmadı","E2_gaps_in_body":"OK — 6 gap §7 gövdesinde tablo (independent_critic dahil)","E3_estimated_tags":"OK — 0.70/0.80/0.87, 0.80 skill tabanı, 2 escalasyon, 32/40 daraltması etiketli","E4_internal_refs":"OK — §1–§9 bölümleri mevcut; TMM-02/§4/§3 eşikleri 0.87 ile hizalı; G1 atıfları 328–334","E5_line_count":"declared 155 = disk içerik satırı (yazım sonrası sayıldı)"},
 "errata_applied":["T3-1 HIGH eşiği 0.90→0.80/0.87 hizalaması","T3-2 ulaşılamaz hücre ≥0.87","T3-3 matris §5-M1 avoid_for standalone factual claim","T3-4 G1 atfı 146→328–334","T3-5 independent_critic gap'i §7'ye eklendi"],
 "notes":["Model self-assessment; nihai hüküm bağımsız denetçiye ait (banner kuralı, 4).","Model adları [UNVERIFIED: model_identity] — matris §6; binding değildir.","ERRATA T3: yalnız 5 hedefli düzeltme; diğer içerik korundu (G-10)."]}
```
