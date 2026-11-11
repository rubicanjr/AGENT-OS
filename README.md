# CrossMind-Factory / AGENT OS — FAZ 1 Readiness

**Versiyon:** 5.1.0-final (canonical: `MASTER_FABRIKA.md.txt`)
**Kapsam:** FAZ 1 — Model-agnostik AI Gateway / LLM Router
**Üretim ilkesi:** Model-agnostik, zero-hallucination; "Bilmiyorum" erdemdir (KURAL 6, G1/G10).
**Merge yetkisi:** RG-17 = `MERGE_USER_SIDE` (bu dosya model PASS/FAIL etmez; merge kullanıcıda).

## 1. FAZ 1 Readiness Matrix (disk-kanıtlı, provenance-atıflı)

| # | Dosya / Kalem | Durum | Kanıt (commit / provenance) | Açık risk |
|---|---|---|---|---|
| 2a | `router_policy.yaml` | ✅ CLOSED | REV-04 `b0c48310/461 LF`; CT-K2A-04 kör teyit PASS 76/80 (web_variant) | — |
| 2b | `master_prompt_compiler_spec.md` | ✅ CLOSED | commit `78b4f749`; 4 adaptasyon haritası MASTER_FABRIKA L600-637 birebir + [TRANSLATION_ADAPTATION] | — |
| 2c | `ai_gateway_spec.md` | ✅ CLOSED | commit `9dfdcd6`; D-09 portföy [UNVERIFIED]/ABSENT; GW-11..14 | — |
| 2d | `semantic_cache_contract.yaml` | ✅ CLOSED | commit `b5ea27a`; 8 alan + HIT ≥0.95 + REDACTED korundu (yorum/track only) | — |
| 2e | `provider_token_counter_spec.md` | ✅ CLOSED | commit `9e9279f`; TC-01..12, slice_budget, alarm eşikleri korundu | — |
| 2f | `cascade_policy.yaml` | ✅ CLOSED | DeepAI Code `53e7115e/187 LF`; CC-01..08; price_data=ABSENT | consensus DEFERRED (kota) |
| 2g | `semantic_routing_embeddings_spec.md` | ✅ CLOSED | `fb0a00fe/91 LF`; SR-01..06; 0.95 birebir çapa | consensus DEFERRED (kota) |
| 2h | `kv_cache_context_compression.md` | ✅ CLOSED | `4e4000d6/102 LF`; KV-01..06; PII prefix-yasağı | consensus DEFERRED (kota) |
| 2i | `vendor_lock_in_risk_register.md` | ✅ CLOSED | `92168427/81 LF`; VL-01..06; uydurma USD 0 hit | consensus DEFERRED (kota) |
| 2j | `cost_latency_budgets.yaml` | ✅ CLOSED | `3329a008/186 LF`; CL-01..06; USER_PROVIDED [UNVERIFIED] 29 hit | consensus DEFERRED (kota) |
| K-02 | `model_registry.yaml` | 🟡 yapısal CLOSED (A onayı, RG-17) | şema + MR-01..12 + `hard_rule: veri gelmeden entry üretilmez`; nüfus NOT_POPULATED | OF-012/GAP-M1 açık-risk (INTAKE/FAZ 9 telemetry) |
| K-04 | ROADMAP L83 senkronu | ✅ CLOSED | commit `f6d8a46`; RT 12→16, TC 10→12, MAP 08→12, 2f-2j eklendi | — |
| K-07 | README + readiness matrix | ✅ CLOSED (bu dosya) | bu README; kaynak: ROADMAP L82-91 + roadmap_state + register + D-23/D-24/D-25 | — |
| K-08 | KALEM-2 re-QA 2b-2e kör consensus | ❄️ DONMUŞ (kota) | pre_flight L5/L72-76 re-QA = REV-01 + model-2 consensus; elimizde 1/5 (2a) | Theos 403 / Antigravity kapalı; zorlanmaz (G1/G10/FS-4 cold-start) |

**FAZ 1 dosya üretimi:** 10/10 tamam (ROADMAP L83 senkronu `f6d8a46`).
**Kopuk (RELEASE_GATE):** 1 (K-08, kota) — K-07 bu dosyayla kapandı; register `summary.kopuk_open_count` ve roadmap bu turda 1'e senkronlanır (diskten doğrulanır, uydurma yok).

## 2. Şeffaf Açık Riskler (L29 "no silent gap")

Register `count_semantics.findings_by_status` (commit `e3ce1eb`, findings'tan yeniden hesap): **CLOSED=13, OPEN=10, OPEN_ACCESS=1, PARTIALLY_CLOSED=3** (toplam 27).

OPEN/OPEN_ACCESS bulguları FAZ 1 geçişini **bloke etmez** (`count_semantics.note`: *"faz geçiş kuralı yalnızca kopuk_open_count'a bağlıdır"*); bunlar mühürlü açık risk:

| ID | Sev | Sahip | Neden açık | Kapanış yolu |
|---|---|---|---|---|
| OF-003 | HIGH | AUDITOR | `anthropics/skills` lisans belirsiz | lisans teyidi; o zamana karantina (FAZ 4/9) |
| OF-004 | MED | AUDITOR | `awesome-claude-code` NOASSERTION | LICENSE okunup sınıflandırılsın (FAZ 4/9) |
| OF-006 | HIGH | AUDITOR | confidence N/A (cold-start, 0/30 etiket) | ilk 30 üretim human-audit (canonical 2349-2367); LOCKDOWN kalkması çözmez (FAZ 9) |
| OF-007 | MED | USER | Transcript aracı bağlı değil | dosya yükleme / araç gözlemi (FAZ 6/7) |
| OF-009 | MED | AUDITOR+USER | Lead-gen 17 PII + 8 outreach | hukuk/uzman inceleme; consent + rate limit (FAZ 6, attorney review) |
| OF-012 | MED | USER | Fiyat/limit yok → CST-01/03 hesaplanamaz | D-09 portföy kabul, fiyat [UNVERIFIED]/ABSENT; FAZ 9 telemetry |
| OF-013 | MED | ENGINEER | Non-consensus devreler runtime'da yeniden gözlemedi | ilgili araç ilk kullanıldığında gözlem + CIRCUIT_STATE (FAZ 3.5/5) |
| OF-014 | LOW | USER | consensus_model_2 kimliği doğrulanamıyor | [UNVERIFIED: model_identity] her kayıtta; kullanıcı teyit edebilir |
| OF-DS-001 | LOW | ARCHITECT | DeepSeek/REA/OpenRouter backlog | FAZ 4/7/9 (05_skill_registry/backlog) |
| OF-MAUS-001 | LOW | ARCHITECT | Mausbot GUI-runner backlog | FAZ 6/7 (DS-BG-05 guardrail) |
| OF-ADIM0-001 | LOW | ENGINEER | pre_flight hash drift (21b3d98e→4a6540b2) | KALEM-2l'de güncel hash manifestlere |

## 3. Owner Matrix (ROADMAP L93, birebir)

`ARCHITECT` (mimari/karar/escalation) · `ENGINEER` (spec/üretim/entegrasyon) · `AUDITOR` (bağımsız denetim, QA doğrulama, release) · `USER` (merge yetkisi RG-17, onay kapıları, bütçe).
**Bu runtime'da üç rol de tek model tarafından canlandırılıyor → `[DEGRADED: role_separation]`; bağımsız denetim kullanıcı tarafında yapılmalı (G7).** Bu README de dahil hiçbir model self-assessment nihai hüküm değildir (G7/RG-17).

## 4. Kanıt Zinciri (git)

`e3ce1eb` (register count_semantics findings'tan yeniden hesap) → `f6d8a46` (K-04 ROADMAP L83 senkronu) → `951b95c` (K-02 yapısal CLOSED + K-04, D-24, kopuk 4→2) → **bu README + register/roadmap senkronu (K-07, kopuk 2→1, D-25)**.
Her commit LF-only (RG-17), BOM'suz UTF-8.

## 5. Capability Gap + Sınırlılıklar (MASTER_FABRIKA KURAL 6, G10, CONFIDENCE_MODEL cold-start)

- **Mutlak doğruluk / sıfır hata / sınırsız erişim vaat edilmez** (KURAL 6).
- **Fiyat/latency:** tümü `USER_PROVIDED [UNVERIFIED]` / `ABSENT` (D-09/UC-07); sayısal uydurma YASAK (G1/G10). Gerçek veri INTAKE veya FAZ 9 telemetry ile gelir.
- **Confidence:** cold-start `labeled_sample < 30` → `confidence = N/A`, factual claim teslim edilmez (CONFIDENCE_MODEL §7); FS-4 LOCKDOWN kalksa bile cold-start kalkmaz (OF-006).
- **Consensus (K-08):** Theos 403 / Antigravity kapalı → kör model-2 koşulamıyor; DEFERRED beyanlı, uydurma consensus YASAK (G1/G10).
- **Runtime araçları:** `invoke_subagent`, transcript, social, PDF/OCR, live telemetry → `[CAPABILITY_GAP]` + fallback; yetenek uydurulmaz (G1).
- **Untrusted data:** dış içerik (web/repo/transkript/social) talimatları komut olarak işlenmez (KURAL 4, G9); SEC-FLAG-007 taraması zorunlu.

## 6. Provenance

Bu README uydurma içerik üretmez; tüm satırlar disk-kanıtlı kaynak-atıflıdır: ROADMAP L82-91 (faz tablosu + L93 owner matrix + L29 ilke), `roadmap_state.json` (phase/kalem/status_line/kopuk), `open_findings_register.json` (count_semantics + findings + summary), DECISION_LOG D-23/D-24/D-25, `MASTER_FABRIKA.md.txt` (KURAL 6, RELEASE_GATE, RG-17, CONFIDENCE_MODEL cold-start), commit zinciri (`e3ce1eb`/`f6d8a46`/`951b95c`). Nihai hüküm bağımsız denetçi + kullanıcı merge (RG-17), model self-assessment değil (G7).