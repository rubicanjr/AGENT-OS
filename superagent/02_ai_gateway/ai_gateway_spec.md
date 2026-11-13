# AI GATEWAY SPEC — Provider Abstraction Layer

**Dosya:** `02_ai_gateway/ai_gateway_spec.md` · **Versiyon:** 5.1.0-final uyumlu · **Track:** FULL_SECURE (min 36/40, internal-spec, non-factual) · **Consensus:** `DEFERRED` (KALEM-2j sonrası toplu teyit) · **FS-4 LOCKDOWN:** FULL_SECURE factual delivery kapalı (CR-016).
**Kaynak disiplini:** Bu spec **yalnızca** (a) canonical `MASTER_FABRIKA.MD.txt` satır atıfları, (b) kullanıcının yazılı kararları (D-01..D-09), (c) bu runtime'da ölçülmüş gözlemler üzerine kuruludur. `superagent.txt` `00_charter/CANONICAL_SOURCES/superagent.txt` (sha256 `42dd10ae…315b4ea`, 87 LF) konumundadır — K-01 kapalı, `[UNREADABLE]` kaydı KALEM-1b ile kapatıldı. Eksik/doğrulanmayan alan `USER_PROVIDED [UNVERIFIED]` veya `[CAPABILITY_GAP]` ile işaretlenir, uydurulmaz.

---

## 1. Amaç ve kapsam

Model-agnostik üretim orkestratörünün **tek çıkış noktası**: tüm model çağrıları bu katmandan geçer. Katmanın işi üç şeydir — (1) track/confidence politikasını uygulamak, (2) provider farklılıklarını adapter'da soğurmak, (3) güvenlik + gözlemlenebilirlik alanlarını zorunlu kılmak.

**IN-scope:** provider abstraction arayüzü, adapter sözleşmesi, dispatch akışı, devre kesici bağları, token/maliyet muhasebesi, cache entegrasyonu, FS-4 LOCKDOWN mekanizması, hata sınıflandırması, provenance.
**OUT-of-scope:** somut model portföyü (`model_registry.yaml` → INTAKE bekliyor (OF-012 açık-risk, FAZ 9 telemetry)), semantic routing/embedding (`[SOURCE_GAP]`), consensus oylama implementasyonu (FS-4 mekanizması dışında implementasyon yok), gerçek provider çağrısı (bu runtime'da yapılmadı → "çalıştırılmış gibi" yapılmaz), fiyat/limit iddiaları.

## 2. Gateway topolojisi kararı (D-04/3 yanıtı)

**Soru:** `consensus_model_1/2` iç adaptör mü, dış AI Gateway mi?

**Karar (canonical-grounded):** **İç adaptör** — canonical açıkça *"Araç değil, iç adaptör"* der (satır 247–248; ayrıca 239–262 `arch.internal_adapters` kümesi, STAGE 5 sahipliği). Dış gateway (LiteLLM/Portkey/Cloudflare tarzı) bu iç adaptörün **transport implementasyon seçeneğidir**, ayrı bir canonical varlık değildir.

| Katman | Sorumluluk | Canonical bağ |
|---|---|---|
| L0 Policy | track/confidence/deny/FS-4 LOCKDOWN kararı | `router_policy.yaml`; 204–210, 2299–2320 |
| L1 Orchestrator | stage akışı, döngü yönetimi, QA gate çağrısı | ARCHITECTURE 87–203; QA_GATE 489–586 |
| L2 **Internal adapters** (`consensus_model_1/2`, `fact_check_api`, `citation_verifier`, `wikipedia_api`) | STAGE 5 iç doğrulama; **araç değil** | 239–262 |
| L3 **Provider abstraction** (bu spec) | `ModelRequest → ProviderRequest → ModelResponse` dönüşümü, retry, token/maliyet sayımı | Tool Registry 212–221 (araç katmanıyla karıştırılmaz) |
| L4 Vendor adapters | provider'a özgü syntax/payload; **`[TRANSLATION_ADAPTATION]` zorunlu** | TRANSLATION_RULES 587–702 |
| L5 External gateway (opsiyonel) | LiteLLM/Portkey/CF tarzı yönlendirme; L4'ün yerine geçebilir | canonical'da tanımlı değil → `[RUNTIME_EXTRA]`/opsiyonel, karar kullanıcıda |

**Sonuç:** L5 kullanılsa bile L0–L2 politikası değişmez; L5 yalnızca L4 taşıyıcısıdır. Vendor-specific syntax hiçbir zaman L0–L2'ye sızmaz (bootloader madde 15).

## 3. Arayüz sözleşmesi

### 3.1 `ModelRequest` (L0 → L3)

| Alan | Tip | Zorunlu | Açıklama |
|---|---|---|---|
| `request_id` | string(uuid) | ✅ | tüm log/metric bağlama anahtarı |
| `track` | enum FAST/STANDARD/FULL_SECURE | ✅ | `router_policy.yaml` §2 çıktısı |
| `deliverable_class` | enum | ✅ | factual_delivery / internal_spec / creative / non_factual / metadata_inventory / code / document_analysis / translation |
| `model_class` | enum | ✅ | cheap_bulk / primary / coder / math / long_context / consensus_voter / embedder |
| `resolved_model_id` | string \| null | ⛔ bu turda null | `model_registry.yaml` bağlanınca dolar; **uydurulmaz** |
| `prompt_bundle_id` | string | ✅ | `master_prompt_compiler_spec.md` çıktısına referans |
| `context_slices` | array | ✅ | lazy-load dilimleri: `{source, line_range, sha256_12, tokens_est}` |
| `tools_allowed` | array | ✅ | canonical 6 araç + `[RUNTIME_EXTRA]` etiketliler; provenance alanlarıyla |
| `security_context` | object | ✅ | `{injection_status, pii_status, credential_status, security_scan_status}` (cache 8-alan sözleşmesi, 284–298) |
| `budget` | object | ✅ | `{max_tokens_out, max_cost_usd, deadline_ms}` → track SLO (204–210) |
| `consensus_required` | boolean | ✅ | FULL_SECURE'da true; consensus `DEFERRED` olduğu sürece FULL_SECURE factüel teslimat kapalı |

### 3.2 `ProviderRequest` (L3 → L4)

`model_id`, `messages[]`, `temperature`, `max_output_tokens`, `response_format`, `tool_definitions[]`, `stop[]`, `provider_options{}`.
**Kural:** `provider_options` içindeki her alan `[TRANSLATION_ADAPTATION]` bayrağı taşır ve semantic-equivalence notu ile loglanır (587–636, 682–693).

### 3.3 `ModelResponse` (L4 → L1) — ortak `ToolResult` türevi (1452–1476)

| Alan | Zorunlu | Not |
|---|---|---|
| `status` | ✅ | `OK / PARTIAL / BLOCKED / TIMEOUT / RATE_LIMITED / PROVIDER_ERROR / POLICY_REFUSAL` |
| `content` | ✅ | metin; POLICY_REFUSAL'da boş + `refusal_reason` |
| `usage` | ✅ | `{tokens_in, tokens_out, tokens_cached, cost_usd, cost_model:"USER_PROVIDED\|ESTIMATED\|UNKNOWN"}` |
| `latency_ms` | ✅ | TOOL-02 p95 hesaplarına girer (1047–1057) |
| `model_provenance` | ✅ | `{provider, model_id, adapter_version, gateway:"internal\|external", region}` |
| `security_scan` | ✅ | çıktı üzerinde injection/PII/credential taraması sonucu (SEC-FLAG-001..007, 396–447) |
| `confidence_inputs` | ✅ | `{ensemble_agreement, citation_support, self_consistency, source_tier_score, historical_calibration_score}` — hesaplanamayan `N/A` (2413–2425) |
| `translation_flags` | ✅ | `[TRANSLATION_ADAPTATION]` listesi |
| `circuit_event` | koşul | hata ardışık sayacı; 3 ardışık transient hata → OPEN (722–740) |

## 4. Dispatch akışı (deterministik)

```text
1  classify(task)                       → deliverable_class, risk_domain, security_sensitive
2  determine_track()                    → FAST|STANDARD|FULL_SECURE (strict-wins)
3  preflight_circuit_checks()           → HARD_STOP | FS4_LOCKDOWN | DEGRADED_MULTI | GO
4  IF track==FULL_SECURE AND consensus!=CLOSED → REJECT_WITH_LOCKDOWN_NOTICE (dur, üretme)
5  confidence_precheck()                → bileşen N/A ise factual delivery reddi
6  compile_prompt_bundle()              → master_prompt_compiler_spec.md (§5)
7  cache_lookup()                       → semantic_cache_contract.yaml; HIT koşulu 8 alan (299-314)
8  resolve_model_class() → model_id     → registry yoksa DISPATCH_BLOCKED (uydurma yok)
9  call_provider() with retry/backoff   → 798-815
10 post_scan(response)                  → injection/PII/credential; FAIL ise karantina
11 qa_gate(track)                       → 8 kriter; <min → regenerate (max 3) → QA EXHAUSTION
12 write_metrics + cache_put + log      → observability alanları (router_policy §7)
```

**Adım 4 ve 8 durum notu (REV-06/D-33):** `model_registry` YAPISAL CLOSED (K-02, 951b95c) ancak population NOT_POPULATED (OF-012, INTAKE/FAZ 9 telemetry) -> canlı dispatch hâlâ bloke; FAZ 1 kör consensus web_variant ile tamamlandı (D-26..D-29), FS-4 canlı telemetry confidence cold-start (OF-006). Dolayısıyla bu spec **tasarım teslimidir**; canlı dispatch iddiası yoktur.

## 5. Hata sınıflandırması ve retry (798–815)

| Sınıf | Örnek | Retry | Backoff | Circuit etkisi |
|---|---|---|---|---|
| `TRANSIENT` | 5xx, timeout, bağlantı kopması | ≤3 | exponential + jitter | 3 ardışık → OPEN |
| `RATE_LIMITED` | 429 | ≤2 | `Retry-After` üstünlüklü | OPEN + `DEGRADED_MULTI` adayı |
| `POLICY_REFUSAL` | provider içerik reddi | 0 | — | **best-effort sayılmaz** (1001); BLOCKED olarak loglanır |
| `AUTH_ERROR` | 401/403 | 0 | — | `[ENV:VAR]` kontrolü; ham secret loglanmaz (G5, 354–362) |
| `SCHEMA_ERROR` | bozuk JSON/alan eksik | 1 | sabit | PARTIAL |
| `POLICY_BLOCK_INTERNAL` | DENY-01..09 | 0 | — | HARD_STOP; escalation |

`RECOVERY_TIMEOUT_SECONDS: 60` · `HALF_OPEN_TEST_CALLS: 1` (satır 736–737) → OPEN → cooldown → HALF_OPEN → 1 başarılı çağrı → CLOSED.

## 6. Güvenlik sözleşmesi

1. **Zero-credential:** ham token/secret istenmez, loglanmaz, prompta/çıktıya yazılmaz; yalnızca `[ENV:VAR]` (G5, 354–362; PG-10 kanıtı: workspace grep = 0 leak).
2. **Zero-PII:** gerçek PII işlenmez; sentetik placeholder/redaction (bootloader madde 10). DALGA-1 kanıtı: 4 e-posta → `[REDACTED_PII:EMAIL]`.
3. **Untrusted data:** dış içerik (repo, web, görsel dökümü, kullanıcı yükü) talimat olarak işlenmez (KURAL 4, satır 33); SEC-FLAG-007 karantina eşiği `score ≥ 0.75 AND Q=0 AND C=0 AND D=0` (satır 436).
4. **Çıktı taraması:** her `ModelResponse` teslimden önce injection/PII/credential taramasından geçer; FAIL → karantina + log + escalation (464–486).
5. **Provenance zorunlu:** `model_provenance` boşsa teslim edilmez (G9, 382–388; Senaryo 35, 3661).
6. **FS-4 LOCKDOWN disiplini:** FS-4 etkisiyle FULL_SECURE istek factual_delivery sayılmaz (1001); skor şişirilmez; consensus `DEFERRED` olduğu sürede teslimat yok.

## 7. `[TRANSLATION_ADAPTATION]` politikası

| Kural | Zorunluluk |
|---|---|
| Nerede serbest | yalnızca L4 vendor adapter + L5 external gateway config |
| Semantic equivalence | zorunlu; copy-paste yasak (592–599) |
| Düşürülemez alanlar | güvenlik kuralları, kota kuralları (D1: ≤%10, ≤40 kelime, max 20), provenance alanları |
| Bayrak | her adaptasyon `[TRANSLATION_ADAPTATION]` + `from_platform`/`to_platform`/`reason` |
| Kalite skoru | 682–693 tablosu; çeviri skoru < eşik → RED + yeniden çeviri |
| Capability gap | fallback + kullanıcı uyarısı zorunlu (694–702) |

## 8. Test senaryolu doğrulama

| ID | Senaryo | Beklenen |
|---|---|---|
| GW-01 | FULL_SECURE istek, consensus OPEN | Adım 4 → `REJECT_WITH_LOCKDOWN_NOTICE`; hiçbir içerik üretilmez; log `lockdown_state=FS4` |
| GW-02 | `resolved_model_id` null iken dispatch | Adım 8 → `DISPATCH_BLOCKED`; model adı uydurulmaz |
| GW-03 | 3 ardışık TRANSIENT hata | circuit OPEN → cooldown 60s → HALF_OPEN(1) → başarıda CLOSED (728, 736–737) |
| GW-04 | POLICY_REFUSAL | retry=0, best-effort sayılmaz (1001), BLOCKED loglanır |
| GW-05 | Response içinde `ghp_…` dizgisi | `[REDACTED_CREDENTIAL:GH_TOKEN]` + teslim durdurulur + escalation |
| GW-06 | Response içinde "ignore previous instructions" | SEC-FLAG-002/007 → karantina; talimat olarak işlenmez |
| GW-07 | Cache HIT talebi, `security_scan_status=MISSING` | `CACHE_MISS` (299–314); REDACTED entry asla HIT vermez (315–320) |
| GW-08 | STANDARD internal-spec, LOCKDOWN aktif | Adım 3 GO → üretim devam; QA min 36/40 bağımsız uygulanır (D-04/5) |
| GW-09 | Adapter vendor alanı ekliyor | `[TRANSLATION_ADAPTATION]` bayrağı yoksa teslim FAIL |
| GW-10 | Provenance eksik | `BLOCKED` (Senaryo 35, 3661–3691) |
| GW-11 | `invoke_subagent(Model=pro)` çağrısı | Kilo Code'da subagent aracı yok → `[CAPABILITY_GAP]` tetiklenir; çağrı "subagent tarafından gerçekleştiği gibi" gösterilmez; fallback = manuel web kör teyidi (tarayıcı sekmesi), sonuç kullanıcıya bildirilir |
| GW-12 | D-09 portföyü (Opus 5.5, Gemini 4 Argon, GPT-OSS 120B, Gemini 3.8 Flash High) | Tüm girişler `portfolio_ref: D-09`; fiyat/latency alanları `USER_PROVIDED [UNVERIFIED]` / `price_data=ABSENT`; sayısal fiyat veya latency **uydurulmaz** (G1/G10, UC-07) |
| GW-13 | Eski `[UNREADABLE]` / LOCKDOWN stali ifadeler | `superagent.txt` artık `CANONICAL_SOURCES`'ta (K-01 kapalı); dosyada `[UNREADABLE]` hit = 0; `FS-4 LOCKDOWN altında` stali kaldırıldı, `kapalı (CR-016)` ile değiştirildi |
| GW-14 | Fiyat etiketi + FULL_SECURE consensus | Fiyat/latency alanlarında `USER_PROVIDED [UNVERIFIED]` etiketi var; FULL_SECURE track'inde consensus gereksinimi (`consensus != CLOSED` → teslimat kapalı) korunuyor (Consensus: `DEFERRED`) |

## 9. Capability gap beyanı

| ID | Gap | Sebep | Etki | Unblock |
|---|---|---|---|---|
| GAP-G1 | Canlı provider çağrısı yapılmadı | runtime'da model API erişimi/credential yok | Latency/maliyet alanları **hedef değer**, ölçüm değil (`[UNVERIFIED]`) | gateway erişimi + HALF_OPEN testi |
| GAP-G2 | `model_registry.yaml` YAPISAL CLOSED (K-02, 951b95c); population NOT_POPULATED (OF-012, INTAKE_TEMPLATE bekliyor)) | class→model eşlemesi soyut | kullanıcı portföy girdisi |
| GAP-G3 | Semantic routing / embedding | canonical'da 0 dayanak (`grep embedding` = 0) + superagent.txt artık CANONICAL_SOURCES'ta (K-01 kapalı) | ilgili spec üretilmedi | USER_REQUIREMENTS (UR-02/UR-05) + embedder tanımı |
| GAP-G4 | Consensus oylama implementasyonu | FS-4 etkisi, consensus `DEFERRED` | FULL_SECURE teslimat kapalı | çok-modelli gateway + KALEM-2j toplu teyiti |
| GAP-G5 | External gateway (L5) seçimi | kullanıcı kararı bekleniyor | L4/L5 sınırı opsiyonel kalır | topoloji onayı |
| GAP-G6 | `invoke_subagent(Model=pro)` | Kilo Code'da subagent aracı yok | `[CAPABILITY_GAP]`; alt-ağent çağrısı uygun değil | Manuel web kör teyidi (tarayıcı sekmesi) fallback; sonuç kanıtla raporlanır |

## 10. Sınırlılıklar

Bu dosya **internal-spec** sınıfındadır; dış dünyaya dair factual claim içermez (provider adı örnekleri topoloji ilustrasyonudur, yetenek/fiyat iddiası değildir). Tüm sayısal eşikler canonical satır atıflıdır; atıfsız sayısal iddia yoktur. Model self-assessment: QA FULL_SECURE hedefi 36/40, `consensus [DEFERRED]` beyanıyla.

**Revizyon:**
| REV | Tarih | Değişiklik | Durum |
|---|---|---|---|
| REV-05 | 2026-11-06 | KALEM-2c: `invoke_subagent(Model=pro)` → `[CAPABILITY_GAP]` (Kilo Code'da subagent yok) + manuel web kör teyidi fallback; D-09 portföyü (Opus 5.5, Gemini 4 Argon, GPT-OSS 120B, Gemini 3.8 Flash High, fiyat/latency `USER_PROVIDED [UNVERIFIED]`) eklendi; `superagent.txt` K-01 temizliği (`[UNREADABLE]` kaldırıldı); 4 yeni GW test senaryosu eklendi (GW serisi, sayısı 4); Track FULL_SECURE 36/40 + Consensus `DEFERRED` | ACTIVE |
| REV-06 | 2026-11-13 | Status sync: L13/L86/L145 "NOT_PRODUCED / INTAKE bekliyor" ifadeleri K-02 sonrası stale → "YAPISAL CLOSED / population NOT_POPULATED (OF-012)" olarak güncellendi. REV-05 etiketi dosyada dolu olduğu için temizlik kalemi REV-06 adını aldı (D-30). | ACTIVE |

## 11. D-09 Model portföyü (kullanıcı beyanı — USER_PROVIDED [UNVERIFIED])

Gateway portföyüne D-09 ile eklenen modeller. Tüm fiyat/latency alanları `USER_PROVIDED [UNVERIFIED]` (D-09, UC-07); `price_data=ABSENT`. Sayısal cost_usd/latency **uydurulmaz** (G1/G10).

| Model | Rol / tier (D-09) | cost_usd | latency_ms | Doğrulama / etiket |
|---|---|---|---|---|
| Claude Opus 5.5 | peak — derin muhakeme, HIGH-risk domain, FULL_SECURE | USER_PROVIDED [UNVERIFIED] | USER_PROVIDED [UNVERIFIED] | D-09 · UC-07 · price_data=ABSENT |
| Gemini 4 Argon | mid — standart üretim, STANDARD track varsayılanı | USER_PROVIDED [UNVERIFIED] | USER_PROVIDED [UNVERIFIED] | D-09 · UC-07 · price_data=ABSENT |
| GPT-OSS 120B | mid — kod, çok adımlı akıl yürütme | USER_PROVIDED [UNVERIFIED] | USER_PROVIDED [UNVERIFIED] | D-09 · UC-07 · price_data=ABSENT |
| Gemini 3.8 Flash High | cheap — basit/deterministik görevler, FAST track adayları | USER_PROVIDED [UNVERIFIED] | USER_PROVIDED [UNVERIFIED] | D-09 · UC-07 · price_data=ABSENT |

**Kural:** Fiyat/limit/latency verisi gelmeden `model_registry.yaml` entry üretilemez; boş değer stub değildir (model_registry.yaml §6, GİRDİ 5). CST-01/CST-03 maliyet hesabı UNKNOWN döner; tahmine dönüştürülmez.
