# PROVIDER TOKEN COUNTER SPEC — Provider-Aware Sayım, KV Cache Reuse, Context Compression, Token Bütçesi

**Dosya:** `02_ai_gateway/provider_token_counter_spec.md` · **Versiyon:** 5.1.0-final.2 (REV-01, KALEM-1b birleştirmesi) · **Track:** STANDARD (internal-spec) · **QA min:** 32/40 (FULL_SECURE 36/40 re-QA sırasında değerlendirilecek)
**Tek Kaynak Hükmü (KARAR 4 / D-12 / K-03):** Bu dosya (`provider_token_counter_spec.md`) **CANONICAL** spec'tir. Paralel oluşturulan `02_ai_gateway/provider_token_counter.md` içindeki ek içerikler (nötr alan eşleme tablosu, `slice_budget`, alarm eşikleri, `B0..B9` KV cache invalidation tetikleri, `TC-09..TC-12` testleri ve `GAP-T5`) bu dosyaya eksiksiz taşınmış ve `provider_token_counter.md` **DEPRECATED** olarak işaretlenmiştir (G4 çelişki önleme, G6 idempotency).
**Canonical dayanak:** METRICS Maliyet formülleri 1013–1025 · Araç formülleri 1058–1073 · PER-04 Token Efficiency (Senaryo 41, satır 3847–3880) · CST-01 Session Cost (Senaryo 42, 3881–3909) · CST-03 Track Distribution (Senaryo 43, 3910–3942) · TOOL-02 p95 eşikleri 1047–1057 · DRIFT-01 1257–1332 · bootloader madde 16 (token ekonomisi) · LOCKDOWN'da istek deliverable sayılmaz (satır 1001) · `USER_REQUIREMENTS.md` UR-05.
**Durum:** Sayaç **tasarım + lokal implementasyon** seviyesinde tanımlıdır. Provider-side kesin token sayısı bu runtime'da **ölçülmemiştir** (canlı model çağrısı yok) → hiçbir sayı "ölçülmüş" olarak sunulmaz; tüm tahminler `[ESTIMATED]`, fiyat türevleri `UNKNOWN` / `[UNVERIFIED]` (GAP-T1, GAP-T3, OF-012).

---

## 1. Amaç

Üç soruya deterministik cevap vermek:
1. Bu istek **kaç token** (girdi/çıktı/cache) — provider'a göndermeden **önce** tahmin (`T0/T1`), döndükten **sonra** kesin (`T2`).
2. Bu oturumun **maliyeti** ne (CST-01) ve track dağılımı ne (CST-03)?
3. Token verimliliği hedefi (PER-04) tutuyor mu; compression/lazy-load gerekli mi?

## 2. Sayım katmanları (T0–T3)

| Katman | Ne zaman | Yöntem | Güven | Kullanım |
|---|---|---|---|---|
| `T0_ESTIMATE` | dispatch öncesi | heuristik (bkz. §3) | düşük | bütçe kapısı, compression tetiği |
| `T1_LOCAL` | dispatch öncesi | lokal tokenizer **varsa** (provider tokenizer'ı) | orta | bütçe + slice seçimi |
| `T2_PROVIDER` | response sonrası | provider `usage` alanı (provider beyanı) | **kesin** | muhasebe, PER-04, CST-01/03 |
| `T3_AUDIT` | periyodik | `\|T0 − T2\| / T2` sapması (drift) | kalibrasyon | katsayı revizyonu, DRIFT benzeri izleme |

**Değişmez Kural:** Maliyet/verimlilik raporlarında **yalnızca `T2_PROVIDER`** "ölçülmüş" sayılır. `T0/T1` ile üretilmiş her sayı `[ESTIMATED]` etiketi taşır; ölçüm gibi sunulmaz.

## 3. Heuristik (T0) — provider tokenizer yokken

```text
tokens_est(text) =
    ceil( ascii_word_count / 0.75 )                 # İngilizce ağırlıklı metin
  + ceil( cjk_char_count * 0.6 )                    # CJK karakter yoğunluğu
  + ceil( turkish_char_count / 3.5 )                # TR metin (gözlemsel katsayı, [UNVERIFIED])
  + structural_overhead                             # şema/JSON/Markdown/tablo iskeleti
structural_overhead = 8 * json_field_count + 2 * markdown_heading_count + 4 * code_fence_count + 1 * table_row_count
```

| Katsayı | Durum | Kalibrasyon koşulu |
|---|---|---|
| `0.75` kelime/token (ASCII) | yaygın yaklaşım | `T3_AUDIT` sapması >%15 → yeniden hesapla |
| `0.6` CJK | gözlemsel `[UNVERIFIED]` | ≥30 örnek |
| `3.5` karakter/token (TR) | gözlemsel `[UNVERIFIED]` | ≥30 örnek |
| `structural_overhead` | gözlemsel `[UNVERIFIED]` | ≥30 örnek |

Katsayılar **gözlemseldir ve `[UNVERIFIED]`** etiketiyle taşınır. Kalibrasyon örnekleme eşiği canonical cold-start mantığıyla hizalıdır: `minimum_labeled_sample = 30` (satır 2351). `T3_AUDIT` sapması `%15`'i aşarsa katsayılar yeniden kalibre edilir ve eski değerler `logs/`'a yazılır, silinmez (DRIFT-01 mantığı, 1257–1332).

**Bu oturumun referans ölçümü (byte tabanlı, `[ESTIMATED]`):** canonical gövde 152.992 B ≈ 38.200 token (byte/4); `MEMORY.md` 1.895 B ≈ 475 token; `superagent.txt` 9.110 B ≈ 2.280 token; lead-gen dökümü ≈ 3.400 token. Bu değerler bütçe planlamasında kullanılmıştır (`ROADMAP_EXECUTION_PLAN.md` §Token ve Maliyet Bütçesi).

## 3.1 Provider-aware farklılıklar (nötr alan eşleme)

| Nötr alan | Anlam | Eşleme |
|---|---|---|
| `tokens_in` | girdi token | provider alan adı (`prompt_tokens` / `input_tokens` vb.) L4'te eşlenir → `[TRANSLATION_ADAPTATION]` |
| `tokens_out` | çıktı token | provider alan adı (`completion_tokens` / `output_tokens` vb.) L4'te eşlenir → `[TRANSLATION_ADAPTATION]` |
| `tokens_cached` | önbellekten okunan girdi | prompt caching desteklenmiyorsa `0` + `supports_prompt_caching: unknown` |
| `cost_usd` | maliyet | `model_registry` fiyatı yoksa `UNKNOWN` |
| `cost_model` | `USER_PROVIDED \| ESTIMATED \| UNKNOWN` | asla `MEASURED` değil (fiyat beyanı kullanıcıdan gelir, D-09) |

**Kural:** Provider alan adları L3'e sızmaz; normalize edilmeden metrik hesaplanmaz. Normalizasyonda `cost_model`, `counted_as_deliverable`, provenance ve güvenlik alanları **düşürülemez** (canonical 587–636).

## 4. Bütçe hesabı ve dispatch öncesi kapı (deterministik)

```text
budget_tokens_in  = B0..B9 toplamı (system_prompt + compiled_contract + context_slices + tools_schema + user_message)
budget_tokens_out = max_output_tokens(track, deliverable_class)

if budget_tokens_in + budget_tokens_out > model_context_window:
    → CONTEXT_OVERFLOW → compression zinciri (§6, C1..C6) → hâlâ aşıyorsa chunk/RAG/state (bootloader madde 16, COR-006)

cost_est_usd = (budget_tokens_in / 1e6) * input_price_per_1m
             + (budget_tokens_out / 1e6) * output_price_per_1m

if cost_est_usd > session_budget_remaining:
    → BUDGET_BLOCKED (üretim durur, kullanıcıya bildirilir — DUR listesi madde 2)

if track == FULL_SECURE and consensus != CLOSED:
    → LOCKDOWN_BLOCKED (token harcanmaz, istek deliverable sayılmaz, counted_as_deliverable=false)

slice_budget(track):
    FAST        -> 0.20 * context_window
    STANDARD    -> 0.35 * context_window
    FULL_SECURE -> 0.50 * context_window   # canonical dilim + kanıt + DOC/TOOL yükü daha ağır
```

- `input_price_per_1m` / `output_price_per_1m` **`model_registry.yaml`'den** gelir; fiyat verisi kullanıcıda mevcut olmadığı için (D-09, `price_data=ABSENT`) `cost_est_usd = UNKNOWN` → `USER_PROVIDED [UNVERIFIED]`. Fiyat **uydurulmaz**.
- `model_context_window` registry'den gelir; `UNKNOWN` ise `long_context` rolü reddedilir (VR-06) ve conservative varsayılan olarak kullanıcı beyanı beklenir — sayı uydurulmaz.
- Track bazlı maliyet çarpanı canonical'dan alınır: FAST `1x`, STANDARD `2x`, FULL_SECURE `4.5x` (satır 206–208). Çarpan, **göreli bütçe tahsisi** içindir; mutlak USD iddiası değildir.

## 5. Ölçülen metrikler, formüller ve alarm eşikleri

| Metrik | Formül | Canonical | Şu an hesaplanabilir mi |
|---|---|---|---|
| `token_efficiency` (PER-04) | `useful_output_tokens / total_tokens_consumed` | Senaryo 41 (3847–3880) | 🟡 token tarafı `[ESTIMATED]`, "useful" tanımı QA'ya bağlı |
| `session_cost` (CST-01) | `Σ (tokens_in/1e6 * price_in) + Σ (tokens_out/1e6 * price_out)` | Senaryo 42 (3881–3909) | ⛔ fiyat yok → `UNKNOWN` (D-09) |
| `track_cost_distribution` (CST-03) | `cost(track) / cost(total)` per FAST/STANDARD/FULL_SECURE | Senaryo 43 (3910–3942) | ⛔ fiyat yok → `UNKNOWN` |
| `cache_savings_ratio` | `tokens_cached / tokens_in` | semantic cache (284–320) | ⛔ provider cache telemetrisi yok |
| `estimation_error` | `abs(T0 - T2) / T2` | T3_AUDIT | ⛔ T2 yok |
| `tool_p95_latency` | provider/araç bazlı p95 | TOOL-02 (1047–1057) | 🟡 yalnızca gözlemlenen araçlar |
| `cost_per_deliverable` | `Σ cost / Σ counted_as_deliverable` | satır 1001 ile birlikte | ⛔ fiyat yok |

**Not:** `LOCKDOWN` durumunda istek **deliverable sayılmaz** (satır 1001) → maliyet muhasebesinde `counted_as_deliverable=false` alanıyla ayrılır; `BLOCKED` policy redleri best-effort sayılmaz.

**Alarm eşikleri (fiyat/telemetri gelince aktif):** `session_cost > hedef × 1.25` → 🟠 YÜKSEK (1 saat, ENGINEER); `> × 1.5` → 🔴 KRİTİK (anında, ARCHITECT) — canonical alerting sınıflarıyla hizalı (1335–1371). Token tarafı: `estimation_error > 0.15` → katsayı kalibrasyonu; `cache_savings_ratio < 0.20` hedef altı → 🟡 ORTA (24 saat + haftalık review).

## 6. Context compression zinciri (bağlam taşmasında, sıralı C1–C6)

| Adım | İşlem | Kayıp riski | Geri döndürülebilir | Onay |
|---|---|---|---|---|
| C1 | Metadata-only moda geç (skill kataloğu, repo envanteri özetleri) | düşük | ✅ | otomatik |
| C2 | Lazy-load dilimlerini daralt: tam bölüm → hedef satır aralığı | düşük | ✅ | otomatik |
| C3 | Semantic cache'ten özet dilimi kullan (HIT koşulu 8 alan sağlanırsa) | orta | ✅ | otomatik |
| C4 | Kanıt özetleme: uzun alıntı → satır atıfı + ≤40 kelimelik alıntı (D1 kota) | orta | ✅ | otomatik |
| C5 | Chunk / RAG / state'e böl (çok turlu üretim) | orta | ✅ | otomatik |
| C6 | Görev bölme: tek deliverable → fazlara ayır | yüksek | ⚠️ | **KULLANICI ONAYI** |

C1–C5 **routine/reversible** → sıfır-dokunuş uygulanır; C6 **onay kapılı** (COR-008, UR-14).
**Uygulanmış kanıt (bu oturum):** C2 — 152.992 B / 4.777 satırlık canonical gövde tam basılmadı; başlık haritası + satır 1–85, 94–204, 204–300, 487–590, 592–637, 715–770, 2161–2195, 2276–2325, 2349–2380, 2413–2435, 4600–4777 aralıkları okundu. C1 — 28 repo metadata-only katalog, gövde quarantine'de. C4 — alıntılar ≤40 kelime, satır atıflı.

## 7. KV cache / prompt caching reuse arayüzü

```yaml
kv_cache:
  supported: unknown                 # model_registry'den gelir; bilinmiyorsa "unknown" → [UNVERIFIED]
  reuse_strategy: stable_prefix_first
  ordering_rule:
    - immutable_system_contract      # B0: en az değişen → en öne
    - canonical_rule_slices          # B1-B3: charter + görev + satır atıflı lazy-load dilimleri
    - task_state                     # B4-B8: skill/tool bağlamaları, güvenlik, hafıza, çıktı sözleşmesi
    - volatile_context               # B9: en sonda (kullanıcı mesajı, son gözlemler)
  prefix_order:                      # master_prompt_compiler B0..B9 ile birebir
    [B0_immutable_core, B1_charter_ref, B2_task_contract, B3_canonical_slices,
     B4_skill_bindings, B5_tool_bindings, B6_security_context, B7_memory_slices,
     B8_output_contract, B9_volatile_input]
  invalidation_triggers:
    - canonical_slice_fingerprint_changed
    - compiler_version_changed
    - model_registry_entry_changed   # VR-10
    - security_context_downgraded
  rationale: "önek stabilitesi arttıkça cache hit oranı artar; değişken içerik öne alınırsa tüm önek geçersizleşir"
  measured_hit_rate: null            # canlı ölçüm yok → GAP-T2
```

## 8. Log şeması (zorunlu alanlar)

`request_id, track, model_class, resolved_model_id, tokens_in_est(T0), tokens_in(T2), tokens_out(T2), tokens_cached, cost_usd, cost_model, latency_ms, estimation_error, compression_steps_applied[], slice_budget_used_ratio, counted_as_deliverable, cache_hit, lockdown_state, registry_version`

## 9. Test senaryoları (TC-01 .. TC-12)

| ID | Senaryo | Beklenen |
|---|---|---|
| TC-01 | T0 tahmini vs T2 provider değeri | `estimation_error` hesaplanır; `%15` aşımında katsayı kalibrasyon kaydı + eski değer loglanır |
| TC-02 | Fiyat registry'de yok (D-09) | `cost_usd = UNKNOWN`, `cost_model = UNKNOWN`, `[UNVERIFIED]`; **sayı uydurulmaz** |
| TC-03 | `budget_tokens_in + out > context_window` | C1→C6 zinciri sırayla; C6'da kullanıcı onayı istenir |
| TC-04 | LOCKDOWN'da FULL_SECURE istek (consensus != CLOSED) | `LOCKDOWN_BLOCKED`; token harcanmaz; `counted_as_deliverable=false` (satır 1001) |
| TC-05 | POLICY_REFUSAL | retry=0; best-effort sayılmaz; `cost_usd` raporlanır ama `counted_as_deliverable=false` |
| TC-06 | Cache HIT (`tokens_cached>0`) | `cache_savings_ratio` artar; 8 alan eksikse HIT değil MISS (299–314) |
| TC-07 | Uzun canonical gövde talebi | C2 uygulanır; tam gövde basılmaz (bu oturumda uygulandı — kanıt loglarda) |
| TC-08 | Track çarpanı doğrulaması | FAST 1x / STANDARD 2x / FULL_SECURE 4.5x (206–208) göreli tahsiste kullanılır, USD iddiası üretmez |
| TC-09 | `context_window = UNKNOWN` + `long_context` rolü | `REJECT_BINDING` (VR-06) |
| TC-10 | Bütçe tavanı aşımı (`cost_est_usd > session_budget_remaining`) | `BUDGET_BLOCKED` + DUR (kullanıcıdan onay iste) |
| TC-11 | Provider alan adı L3'e sızdı | normalize edilmeden metrik hesaplanmaz; `[TRANSLATION_ADAPTATION]` eksikse RED |
| TC-12 | `slice_budget` aşımı (STANDARD `%35`) | C2/C4 uygulanır; aşım loglanır |

## 10. Capability gap beyanı

| ID | Gap | Etki | Unblock |
|---|---|---|---|
| GAP-T1 | Provider tokenizer/`usage` erişimi yok | T2 ölçümü yapılamıyor; tüm maliyet alanları `UNKNOWN/[ESTIMATED]` | gateway + gerçek çağrı |
| GAP-T2 | KV/prompt cache hit ölçümü yok | `measured_hit_rate=null`; `cache_savings_ratio` ölçülemez | provider cache telemetrisi |
| GAP-T3 | Fiyat verisi yok (`price_data=ABSENT`, D-09) | CST-01/CST-03, `cost_per_deliverable` hesaplanamaz; alarm eşikleri pasif | `INTAKE_TEMPLATE.md` §1/§3 veya FAZ 9 live telemetry |
| GAP-T4 | Heuristik katsayıları kalibre edilmedi | T0 sapması bilinmiyor (`[UNVERIFIED]`) | ≥30 örnek T0/T2 çifti (cold-start mantığı, 2349–2356) |
| GAP-T5 | Lokal provider tokenizer paketi kurulu değil | T1 katmanı devre dışı; T0 heuristiği kullanılıyor | kalıcı tokenizer paketi kurulumu |

## 11. `[TRANSLATION_ADAPTATION]` politikası

Provider'a özgü token/maliyet alan adları (`prompt_tokens` / `input_tokens` / `usage.input_tokens` vb.) **yalnızca L4 adapter**'da normalize edilir; her eşleme `[TRANSLATION_ADAPTATION]` bayrağı + `from`/`to`/`reason` ile loglanır. Normalizasyon sırasında `cost_model`, `counted_as_deliverable`, provenance ve güvenlik alanları **düşürülemez** (canonical 587–636, 694–702).
