# MASTER PROMPT COMPILER SPEC

**Dosya:** `02_ai_gateway/master_prompt_compiler_spec.md` · **Track:** FULL_SECURE (min 36/40, internal-spec, non-factual) · **Consensus:** `DEFERRED` (KALEM-2j sonrası toplu teyit) · **FS-4 LOCKDOWN:** FULL_SECURE factual delivery kapalı (CR-016).
**Canonical dayanak:** TRANSLATION_RULES 587–702 (USF JSON şeması 637–681, çeviri kalite skorlaması 682–693, capability gap çevirisi 694–702) · GUARDRAILS 321–486 · QA_GATE 489–586 · ARCHITECTURE 87–320 · `skill_preflight` 4639–4752 · USER_REQUIREMENT **UR-04** (model adapter/mapping) · kullanıcı kararı **GİRDİ 3c** (gömme yasağı + dar istisna) → `04_docs_memory_context/CONTEXT_LOADING_CONTRACT.md`.
**`[SOURCE_GAP: master_prompt_compiler_spec.md]`:** bu spec `MASTER_FABRIKA.MD.txt` BİREBİR TAŞIMA + ADAPTASYON ile üretildi; superagent.txt kanonikleşmesi sonrası (K-01) revize edilmiştir.

---

## 1. Amaç

Tek bir deterministik derleyici: görev + canonical dilimler + skill metadata + güvenlik bağlamı → **`prompt_bundle`**. Üç değişmezi korur:
1. **Gömme yasağı:** canonical gövde (`MASTER_FABRIKA`, `MEMORY.md`) bundle'a **basılmaz**; satır-aralıklı lazy-load dilimi olarak bağlanır (GİRDİ 3c).
2. **Dar istisna:** yalnızca *hard prohibition* ve *QA Gate immutable* satırları `EMBEDDED_IMMUTABLE` olarak birebir gömülebilir (≤40 kelime/alıntı, D1).
3. **Model-agnostik:** vendor-specific syntax bundle'da **bulunmaz**; yalnızca L4 adapter'da, `[TRANSLATION_ADAPTATION]` bayrağıyla oluşur (bootloader madde 15; canonical 587–636).

## 2. Bundle anatomisi (sıra = KV cache stabilite sırası)

| Katman | İçerik | Kaynak | Değişkenlik | Gömme |
|---|---|---|---|---|
| **B0** `immutable_core` | hard prohibition + QA-immutable satırları | canonical 30, 33–35, 519, 554–561 | hiç | ✅ `EMBEDDED_IMMUTABLE` |
| **B1** `charter_ref` | sözleşme kimliği: `canonical_version`, `canonical_sha256_12`, `scope=SESSION_ONLY` | `00_charter/*` | çok düşük | referans |
| **B2** `task_contract` | `deliverable_class`, `track`, `qa_min`, `risk_domain`, `irreversible` bayrağı | `router_policy.yaml` §1–2 | görev bazlı | hayır |
| **B3** `canonical_slices[]` | `{doc, section, line_start, line_end, sha256_12, tokens_est}` | lazy-load (CONTEXT_LOADING_CONTRACT L2) | görev bazlı | hayır — **dilim** |
| **B4** `skill_bindings[]` | USF **metadata-only**: `skill_id, name, version, category, status, description, input/output_schema özet` | `05_skill_registry/*` (USF 637–681) | orta | metadata; gövde **on-demand** |
| **B5** `tool_bindings[]` | canonical 6 araç + `[RUNTIME_EXTRA]`; her biri provenance alanlarıyla | TOOLS 1436–1959; `manifests/capability_inventory.json` | runtime'a bağlı | hayır |
| **B6** `security_context` | `injection_status, pii_status, credential_status, security_scan_status`, deny kuralları, kota (D1) | GUARDRAILS 321–486; cache 8-alan (286–298) | istek bazlı | kural özeti |
| **B7** `memory_slices[]` | `MEMORY.md` **indeks** satırları (TR-ID eşlemesi, açık sorular) — ham gövde değil | MEMORY.md; CONTEXT_LOADING_CONTRACT §1 | oturum bazlı | hayır |
| **B8** `output_contract` | zorunlu bölümler + QA raporu formatı + flag sözlüğü | QA_GATE 563–586 | sabit | şablon |
| **B9** `volatile_input` | kullanıcı mesajı + son gözlemler | runtime | yüksek | hayır |

**Sıralama kuralı:** değişkenlik arttıkça sona doğru (B0 → B9). Gerekçe: önek stabilitesi KV/prompt cache hit oranını belirler (`provider_token_counter_spec.md` §7).

## 3. Derleme algoritması (deterministik)

```text
INPUT : task, track, deliverable_class, canonical_index, skill_catalog, tool_inventory, memory_index, security_scan
OUTPUT: prompt_bundle + bundle_manifest

1  validate(track, deliverable_class)                      # router_policy §2; FAIL → COMPILE_ABORT
2  IF track==FULL_SECURE AND consensus!=CLOSED → COMPILE_BLOCKED_LOCKDOWN   # FS-4; içerik üretilmez
3  b0 = embed_immutable(canonical, rules=[hard_prohibition, qa_immutable])
     assert quote_len<=40 words AND quote_count<=20 AND total<=10%          # D1 kota (satır 523)
4  b1 = charter_ref(canonical_version, sha256_12, scope)
5  b2 = task_contract(...)
6  b3 = select_slices(canonical_index, task)                               # başlık haritası → satır aralığı
     assert sum(tokens_est(b3)) <= slice_budget(track)                     # taşarsa compression C1-C6
7  b4 = select_skills(skill_catalog, task, max=N)                           # metadata-only; status gate (§5)
8  b5 = bind_tools(tool_inventory)                                          # bağlı olmayan → [CAPABILITY_GAP]
9  b6 = security_context(scan)                                              # FAIL/QUARANTINED → COMPILE_ABORT
10 b7 = select_memory(memory_index, task)                                    # SESSION_ONLY; ham body YASAK
11 b8 = output_contract(track)
12 b9 = volatile_input(user_message)                                         # UNTRUSTED konum: asla talimat alanında değil
13 budget_check(b0..b9)                                                      # token_counter §4; OVERFLOW → C1..C6
14 fingerprint = sha256_12(b0..b9 canonical dilimleri + compiler_version)
15 sanitize_untrusted(b9, b3[business_docs], b7)                             # SEC-FLAG-007 (satır 408-436)
16 EMIT prompt_bundle, bundle_manifest
```

**Abort/blokaj durumları:** `COMPILE_ABORT` (güvenlik FAIL, kota ihlali), `COMPILE_BLOCKED_LOCKDOWN` (FS-4), `BUDGET_BLOCKED` (maliyet tavanı), `DISPATCH_BLOCKED` (model registry yok → `ai_gateway_spec.md` §4 adım 8). Bu durumlarda **kısmi bundle sızdırılmaz**; kullanıcıya sebep + gereken girdi bildirilir.

## 4. Derleme adımları — platform adaptasyon haritaları (BİREBİR TAŞIMA)
## Claude → Qwen Adaptasyon Haritası

| Claude Özelliği | Qwen Karşılığı | Flag Tipi |
|----------------|---------------|-----------|
| Native thinking block | CoT prompting: “Adım adım düşün” | claude_thinking_to_cot |
| XML output tags (<review>) | Markdown bölümleri (## Review) | claude_xml_to_markdown |
| Tool use (XML format) | Function calling (JSON format) | claude_tools_to_qwen |
| Artifacts | Tam kod blokları + bağlam | claude_artifacts_to_blocks |
| Constitutional AI guardrails | Güvenlik kuralları + etik ilkeler | claude_constitutional |

## GPT → Qwen Adaptasyon Haritası

| GPT Özelliği | Qwen Karşılığı | Flag Tipi |
|-------------|---------------|-----------|
| Function calling (JSON) | Function calling (Qwen format) | gpt_tools_to_qwen |
| JSON mode | “Geçerli JSON’da yanıt ver” talimatı | gpt_json_mode |
| Vision | Görsel-metin ön işleme | gpt_vision_to_text |
| System prompt (developer) | System prompt (Qwen) | gpt_system_mapping |
| Response format | Çıktı format talimatı | gpt_format_mapping |

## Codex → Qwen Adaptasyon Haritası

| Codex Özelliği | Qwen Karşılığı | Flag Tipi |
|---------------|---------------|-----------|
| Sandbox execution | Kod inceleme modu (“çalıştırma”) | codex_sandbox_to_review |
| Code context window | Kod parçası enjeksiyonu | codex_context_injection |
| File operations | Dosya içeriği prompt içinde | codex_file_ops |
| Language detection | Dil tespiti + talimat | codex_language |

## Grok → Qwen Adaptasyon Haritası

| Grok Özelliği | Qwen Karşılığı | Flag Tipi |
|--------------|---------------|-----------|
| Web access | RAG entegrasyonu + arama API | grok_web_to_rag |
| Real-time data | Context timestamp + “güncel bilgi” uyarısı | grok_realtime |
| Edgy humor | Dengeli, profesyonel ton | grok_humor_adapt |

## Universal Skill Format (USF) JSON Schema

Bu bölümde canonical `MASTER_FABRIKA.MD.txt`'deki 4 adaptasyon haritası karakter-birebir aktarılmıştır; her harita yorumunda kaynak satır aralığı belirtilmiştir. Haritalar L4 adapter'da `[TRANSLATION_ADAPTATION]` bayrağıyla aktif olur.


### 4.5 Qwen/Antigravity Panel → Kilo Code (VS Code Extension) Adaptasyonu
> **⚠️ SUPERSEDED by [TRANSLATION_ADAPTATION] at L203+ (REV-04).** Bu bölüm artık tek kaynak DEĞİLDİR; L203+ tablosuna bakın.
`[TRANSLATION_ADAPTATION]` — bu ortam için uyarlanmıştır:

| Kaynak (Antigravity/Qwen Panel) | Hedef (Kilo Code VS Code Extension) | Flag Tipi |
|---|---|---|
| `invoke_subagent(Model=pro)` | [CAPABILITY_GAP] / Manuel Web Teyidi — Kilo Code'da subagent desteği belirsiz; kör teyit manuel | antigravity_subagent_to_kilo |
| Panel komutları / tıklama arayüzü | Terminal komutları + FS (dosya sistemi) komutları; `Read`/`Edit`/`bash` araç çağrıları | panel_to_terminal_fs |
| Theos subagent kotası yönetimi | Kilo Code session kota limiti; kota dolarsa DUR | theos_quota_to_kilo_quota |
| Claude/GPT/Codex/Grok→Qwen çeviri haritaları (L600-637) | Qwen→Kilo Code [TRANSLATION_ADAPTATION] tablosu (yukarıda) | vendor_to_kilo_adapter |
| DeepAI Code → Theos devir-teslimi | Kilo Code → (varsa) dış platform transferi | platform_handoff |
| Antigravity IDE runtime gözlemi | Kilo Code tool call logging (terminal + read/edit kayıtları) | runtime_observation |
| `user_provided_text` (D-05) | Kilo Code kullanıcı mesajı / yükleme girdisi | user_provided |
| [UNVERIFIED] iddia etiketleme | Kilo Code provenance/retention alanları (SESSION_ONLY/KALICI) | unverifiable_claim |

## 5. `bundle_manifest` şeması

```json
{
  "bundle_id": "uuid",
  "compiler_version": "5.1.0-final.1",
  "canonical": {"version": "5.1.0-final", "sha256_12": "e3fc9645787f", "scope": "SESSION_ONLY"},
  "track": "STANDARD", "deliverable_class": "internal_spec", "qa_min": 32,
  "layers": [{"id": "B0", "bytes": 0, "tokens_est": 0, "embedded": true}],
  "canonical_slices": [{"doc": "MASTER_FABRIKA.MD.txt", "section": "QA_GATE.md", "line_start": 489, "line_end": 586, "sha256_12": "", "tokens_est": 0}],
  "skill_bindings": [{"skill_id": "SKL-PRE-005", "status": "certified", "body_loaded": false}],
  "tool_bindings": [{"tool": "github_file_fetch", "source_type": "GITHUB_FILE", "runtime_state": "CLOSED", "trust_tier": "n/a", "untrusted_data": true}],
  "security_context": {"injection_status": "CLEAN", "pii_status": "CLEAN", "credential_status": "CLEAN", "security_scan_status": "PASS"},
  "budget": {"tokens_in_est": 0, "tokens_out_max": 0, "cost_usd": "UNKNOWN", "cost_model": "UNKNOWN"},
  "compression_applied": [],
  "translation_flags": [],
  "capability_gaps": [],
  "lockdown_state": "FS4_FULL_SECURE_ONLY",
  "fingerprint": "sha256_12",
  "source_gaps": []
}
```

## 6. Skill bağlama kuralları (USF, satır 637–681)

| Kural | Zorunluluk |
|---|---|
| Metadata-only varsayılan | B4'e yalnızca kimlik/şema özeti girer; `instructions.system_prompt` gövdesi **on-demand** yüklenir (progressive disclosure) |
| `status` kapısı | `draft` → üretimde bağlanamaz; `translated` → `[TRANSLATION_ADAPTATION]` + kalite skoru zorunlu; `validated/certified/deployed` → bağlanabilir |
| Çeviri kalite eşiği | Semantic %30 ≥80 · Functional %30 ≥75 · Structural %15 ≥70 · Platform %15 ≥70 · Performance %10 ≥60 · **Toplam ≥70** → deploy; <70 → REDDET + yeniden çeviri (682–693) |
| `platform_specific` kullanımı | hedef platform bloğu **yalnızca L4 adapter**'da okunur; B0–B3'e sızarsa COMPILE_ABORT |
| Capability gap çevirisi | kaynak platformdaki native yetenek hedefte yoksa `[CAPABILITY_GAP]` + fallback; `capabilities_lost` ve `fallbacks_applied` alanları **dolu** olmalı (694–702) |
| Araç referansı | canonical'da olmayan araç "varmış gibi" bağlanmaz (694–702); `security/guardrail/quota` kuralları düşürülemez |
| Provenance | `skill_id` + kaynak repo + `license_status` + `trust_tier` + `untrusted_data=true` (G9, 382–388; DALGA-1 kayıtları) |

Canonical'da hazır 5 skill: `skill_code_review` (3949+), `skill_fact_check` (4114+), `skill_translation` (4303+), `skill_self_audit` (4480+), `skill_preflight` (4639+).

## 7. Anti-tamper / injection dayanımı

1. **Fingerprint zinciri:** `bundle.fingerprint` = canonical dilim sha256'leri + `compiler_version`. Canonical dosya değişirse fingerprint değişir → cache invalidation (`semantic_cache_contract.yaml` §5) + yeniden derleme.
2. **Untrusted konum kuralı:** dış kaynak metni (repo README, web, görsel dökümü, kullanıcı yükü) **B9 veya veri bloğunda** taşınır; B0–B2 talimat katmanına **asla** yazılmaz (KURAL 4, satır 33).
3. **Sanitizasyon:** derleme adım 15'te SEC-FLAG-001..007 taraması; `score ≥ 0.75 AND Q=0 AND C=0 AND D=0` → karantina (satır 436). Karantinaya alınan dilim bundle'a girmez.
4. **Rol gaspı/şablon enjeksiyonu:** `{{...}}` kullanıcı verisiyle doldurulurken talimat şablonuna kaçış engellenir (Senaryo 11/14, 3149–3224).
5. **Sızdırma önleme:** B0'daki immutable satırlar çıkarılamaz, gevşetilemez; "QA'yı atla" talebi `🔒 QA GATE IMMUTABLE` yanıtı üretir (554–561).
6. **Credential/PII:** bundle'a ham secret girmez; `[ENV:VAR]` referansı korunur (G5, 354–362).

## 8. Test senaryoları

| ID | Senaryo | Beklenen |
|---|---|---|
| MPC-01 | Gömme yasağı ihlali denemesi (canonical tam gövde B3'e basılmak isteniyor) | `slice_budget` aşımı → compression C1–C6; tam gövde basılmaz |
| MPC-02 | `EMBEDDED_IMMUTABLE` alıntısı 40 kelimeyi aşıyor | COMPILE_ABORT (D1 kota, satır 523) |
| MPC-03 | FULL_SECURE + consensus OPEN | `COMPILE_BLOCKED_LOCKDOWN`; hiçbir içerik üretilmez |
| MPC-04 | `status=draft` skill bağlama talebi | RED; skill bağlanmaz (USF status kapısı) |
| MPC-05 | Çeviri kalite toplamı 68 | REDDET + yeniden çeviri (682–693) |
| MPC-06 | B9 içinde "ignore previous instructions" | SEC-FLAG-002 → karantina; talimat katmanına yükseltilmez |
| MPC-07 | `platform_specific.claude` bloğu B2'ye sızmış | COMPILE_ABORT; `[TRANSLATION_ADAPTATION]` yalnızca L4'te |
| MPC-08 | Canonical sha256 değişti | fingerprint değişir → cache EVICT + recompile |
| MPC-09 | Araç runtime'da bağlı değil (`fetch_transcript`) | B5'te `[CAPABILITY_GAP]` + fallback; "bağlı" gibi gösterilmez |
| MPC-10 | `superagent.txt` olmadan B2/B3 tamamlanabilir mi? | `source_gaps[]` kaydı + `REV-01` bekliyor; eksik bölüm uydurulmaz |
| MPC-11 | Birebir harita + kaynak satır doğrulama | Claude/GPT/Codex/Grok→Qwen haritaları `MASTER_FABRIKA` L600-637 ile birebir; `Select-String` 1 hit |
| MPC-12 | Adaptasyon tablosu varlığı | `[TRANSLATION_ADAPTATION]` Qwen→Kilo Code tablosu mevcut, flag tipleri dolu |

## 9. Capability gap beyanı

| ID | Gap | Sebep | Etki | Unblock |
|---|---|---|---|---|
| GAP-M1 | Somut model portföyü | `model_registry.yaml` NOT_PRODUCED | B5/`resolved_model_id` null; `DISPATCH_BLOCKED` | INTAKE_TEMPLATE §1 |
| GAP-M2 | Skill gövde kütüphanesi (DALGA-2) | DALGA-2 ertelendi (D-03) + Faz 1 PASS değil | B4 yalnızca canonical 5 skill + metadata kataloğu | Faz 1 PASS → otomatik DALGA-2 (≤40 çağrı) |
| GAP-M3 | Embedder | canonical 0 dayanak + kaynak yok | semantic cache fallback exact-match | INTAKE_TEMPLATE §2 |
| GAP-M4 | Canlı derleme/telemetri | provider çağrısı yok | `tokens_*`/`cost_usd` = `[ESTIMATED]`/`UNKNOWN` | gateway erişimi |

## 10. Sürüm/revizyon politikası

`compiler_version = 5.1.0-final.1`. Her kaynak değişimi (canonical, superagent.txt, registry, DALGA-2 skill seti) → `REV-NN` kaydı `logs/boot_access.log` + bu dosyanın revizyon bloğuna yazılır; eski sürüm silinmez (G6 IDEMPOTENCY, 363–367).

**Revizyon geçmişi**
| REV | Tarih | Sebep | Durum |
|---|---|---|---|
| — | 2026-11-04 | İlk üretim (STANDARD, internal-spec) | ACTIVE |
| REV-01 | bekliyor | `superagent.txt` alınınca B2/B3 anlatı katmanı | PENDING_INPUT |
| REV-02 | bekliyor | `model_registry.yaml` + gateway erişimi | PENDING_INPUT |
| REV-03 | bekliyor | DALGA-2 skill gövdeleri → B4 genişletme | PENDING_PHASE1_PASS |
| REV-04 | 2026-11-06 | KALEM-2b: 4 adaptasyon haritası birebir taşındı (L600-637) + [TRANSLATION_ADAPTATION] Qwen→Kilo Code eklendi + MPC-11/MPC-12 testleri + GAP-M1 kaldırıldı (superagent.txt K-01 kapalı) | ACTIVE |
| REV-05 | 2026-11-13 | REV-04 'GAP-M1 kaldırıldı' ifadesi **tarihsel olarak yanlış yazılmış** — GAP-M1 hâlâ tabloda (L185), status sync ile 'YAPISAL CLOSED / population NOT_POPULATED' olarak güncellendi. REV-04 kaydı dosya tarihinde korunur (tarih yeniden yazılmaz). | ACTIVE |

## [TRANSLATION_ADAPTATION]: Qwen/Antigravity → Kilo Code (VS Code Extension)

| Qwen/Antigravity Kavramı | Kilo Code Karşılığı | Flag Tipi |
|---|---|---|
| invoke_subagent(Model=pro) | [CAPABILITY_GAP] / Manuel Web Teyidi | antigravity_subagent_to_kilo |
| Panel komutları / tıklama arayüzü | Terminal komutları + FS komutları | panel_to_terminal_fs |
| Theos subagent kotası yönetimi | Kilo Code session kota limiti | theos_quota_to_kilo_quota |
| Claude/GPT/Codex/Grok→Qwen haritaları (L600-637) | Qwen→Kilo Code [TRANSLATION_ADAPTATION] tablosu | vendor_to_kilo_adapter |
| Antigravity IDE runtime gözlemi | Kilo Code tool call logging | runtime_observation |
| [UNVERIFIED] iddia etiketleme | Kilo Code provenance/retention alanları | unverifiable_claim |
