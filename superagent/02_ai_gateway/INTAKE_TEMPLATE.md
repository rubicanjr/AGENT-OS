# 02_ai_gateway — INTAKE TEMPLATE (gateway + model portföyü)

**Amaç:** `model_registry.yaml`, `router_policy.yaml`, `cascade_policy.yaml`, `cost_latency_budgets.yaml`, `provider_token_counter_spec.md` ve consensus adaptörlerinin **uydurma olmadan** doldurulabilmesi için gereken minimum alanlar.
**Güvenlik kuralı:** Ham credential/token/secret **göndermeyin**. Yalnızca env değişken **adı** yazın → çıktı `[ENV:PROVIDER_A_KEY]` biçiminde referanslanır (bootloader madde 9; canonical G5 ZERO-CREDENTIAL, satır 354–362).
**Durum:** OPEN-05 = `PENDING_USER` · erişim doğrulanana kadar consensus `[DEGRADED]` (CR-013).

## 1. Provider / model portföyü (her model için bir blok)

```yaml
- model_id: ""              # provider:model-adı (API'deki birebir ad)
  provider: ""              # openai | anthropic | google | groq | local | other
  base_url: ""              # isteğe bağlı; boşsa SDK varsayılanı
  auth_env_var: ""          # SADECE AD: PROVIDER_A_API_KEY  (değer YAZILMAZ)
  role: []                  # primary | coder | math | long_context | cheap_bulk | consensus_voter | embedder
  context_window: 0         # token; bilinmiyorsa "unknown" -> [UNVERIFIED]
  max_output_tokens: 0
  input_price_per_1m: 0.0   # USD; bilinmiyorsa "unknown"
  output_price_per_1m: 0.0
  modalities: []            # text | image_in | audio_in | tool_use | json_mode
  supports:
    kv_cache: unknown
    prompt_caching: unknown
    structured_output: unknown
    streaming: unknown
  rate_limit:
    rpm: unknown
    tpm: unknown
  region_data_residency: "" # bilinmiyorsa "unknown"
  notes: ""
```

## 2. Routing / cascade politikası girdileri

| Alan | Neden gerekli | Bilinmiyorsa |
|---|---|---|
| Track → model eşlemesi (FAST / STANDARD / FULL_SECURE) | `router_policy.yaml` çekirdeği; canonical Risk-Based Routing (satır 204–210) ile hizalanır | canonical eşiklerle varsayılan iskelet, `[UNVERIFIED]` |
| Cascade sırası + tetikleyici (latency / maliyet / kalite / rate-limit / hata) | `cascade_policy.yaml`; canonical Circuit Breaker (717–858) ile birleştirilir | CB retry/backoff esas alınır; model-kaskad alanı `[SOURCE_GAP]` kalır |
| Consensus oylama şeması (kaç model, oy kuralı, anlaşmazlık çözümü) | FULL_SECURE 36/40 için gerekli; `consensus_model_1/2` (239–262) | 2-model oybirliği + anlaşmazlıkta `REJECT+REGENERATE` varsayılır, beyan edilir |
| Semantic routing: embedding modeli + boyut + eşik | `semantic_routing_embeddings_spec.md` — canonical'da **0 dayanak** (grep: `embedding` = 0 hit) | Üretilmez; `superagent.txt` + embedder tanımı gelene kadar `NOT_PRODUCED` |
| Cache TTL / similarity eşiği / REDACTED politika | `semantic_cache_contract.yaml` — canonical 8-alan sözleşmesi (284–320) | canonical varsayılanlar, `[UNVERIFIED]` |

## 3. Cost / latency bütçeleri

| Alan | Canonical dayanak | Sizden gereken |
|---|---|---|
| p95 latency hedefi (track bazlı) | 1500 / 3000 / 6000 ms (206–208) | onay veya revize |
| Maliyet çarpanı | 1x / 2x / 4.5x (206–208) | onay veya revize |
| Oturum başına bütçe tavanı (USD) | CST-01 (Senaryo 42, 3881) | sayısal tavan + alarm eşiği |
| Token efficiency hedefi | PER-04 (Senaryo 41, 3847) | hedef oran |
| Araç bazlı p95 eşikleri | TOOL-02 (1047–1057) | onay |

## 4. Alındığında uygulanacak doğrulama (uydurma önleme)

1. Her `model_id` canlı doğrulanamıyorsa `[UNVERIFIED]` (anahtar olmadan provider API'sine sorgu yapılmaz).
2. Fiyat/limit alanları `provenance: USER_PROVIDED`, `verified: false` kaydedilir; canonical METRICS formüllerine bağlanır.
3. `auth_env_var` dışında secret benzeri dizgi tespit edilirse → `[REDACTED_CREDENTIAL]` + log + satır iptali (G5).
4. Consensus erişimi **gerçekten test edilmeden** `[DEGRADED]` beyanı kaldırılmaz; test sonucu `logs/boot_access.log`'a yazılır.
