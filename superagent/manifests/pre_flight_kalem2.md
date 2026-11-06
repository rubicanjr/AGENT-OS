# KALEM-2 PRE-FLIGHT DEĞERLENDİRME PLANI (Meta-Kayıt — FAZ Deliverable DEĞİLDİR)

**Dosya:** `manifests/pre_flight_kalem2.md` · **Versiyon:** 1.0 (REV-00) · **Üretim Zamanı:** 2026-11-05T12:24:00+00:00
**Üreten Model (Heterojen Ön-Denetçi):** Gemini 4 Argon · **Konsolide Edecek Model (KALEM-2):** Claude Opus 5.5 (High)
**Statü Beyanı:** Bu dosya **canonical FAZ 1 deliverable DEĞİLDİR**; KALEM-2'de (Opus High kotası açıldığında) yürütülecek `FULL_SECURE` (min 36/40 + 2-model consensus) re-QA ve REV-01 güncellemeleri için **read-only ön-denetim (pre-flight) meta-kaydıdır**.
**Disiplin Kanıtı:** Değerlendirilen 5 dosyanın hiçbirinde **tek bir byte dahi değiştirilmemiştir** (aşağıdaki sha256 ve LF tablosu ADIM-1 ve KALEM-1b ölçümleriyle birebir aynıdır).
**DOC/TOOL Checklist (D1–D8):** D1 Alıntı kotası (≤40 kelime) ✅ · D2 Kaynak uyumu ✅ · D3 `SESSION_ONLY` korundu ✅ · D4 0 credential / 0 PII / 0 injection ✅ · D5 Provenance (`MASTER_FABRIKA.MD.txt`, `USER_REQUIREMENTS.md`, `CIRCUIT_STATE_current.yaml`) ✅ · D6 `SEC-FLAG-007` ✅ · D7 Lokal satır/hash/parser doğrulaması ✅ · D8 Format ✅.

---

## 1. İncelenen 5 Dosyanın Değişmezlik Kanıtı (Read-Only Teyidi)

| # | Dosya | sha256 | Satır (LF) | Boyut | `yaml.safe_load` / Yapısal Durum | Pre-Flight Hükmü |
|---|---|---|---|---:|---:|---|---|
| 1 | `02_ai_gateway/router_policy.yaml` | `c3f45dcd147a23d2f0eef08f75b4ddb9c1b6a5eb09dc7953886bd9fd84e7efab` | 230 LF | 16.436 B | ❌ **PARSE FAIL** (L47–57, L124–134) | 🔴 **ÇELİŞKİ + ZAYIF** |
| 2 | `02_ai_gateway/ai_gateway_spec.md` | `a4b5ae758e7d89745fb9f5faa6b72c36be7e2713c38d9a0e5022e91fc24750c6` | 149 LF | 12.112 B | Markdown (valid) | 🟡 **ZAYIF (Stale State/Test)** |
| 3 | `02_ai_gateway/provider_token_counter_spec.md` (REV-01) | `7298a96b1250948e56473abeb977765ee28034bc9f024e71f7a64861d470efcd` | 177 LF | 14.433 B | Markdown (valid) | 🟢 **HAZIR** (yalnız Track/Consensus başlığı) |
| 4 | `02_ai_gateway/semantic_cache_contract.yaml` | `cae8aed76055eb1dcf2ae0ac9cea96ea87073f891319ae1af4c3341a5e0e49b6` | 230 LF | 11.726 B | ✅ `yaml.safe_load` OK | 🟢 **HAZIR** (yalnız Track/Provenance başlığı) |
| 5 | `02_ai_gateway/master_prompt_compiler_spec.md` | `24024a45ac9740ea7428b176a1b21bac131cb488d656b4b48ade88b96d35c205` | 143 LF | 12.410 B | Markdown (valid) | 🔴 **ZAYIF (Eksik Tablo + Adaptasyon)** |

**Özet Dağılım:** **2 HAZIR** (`provider_token_counter_spec.md`, `semantic_cache_contract.yaml`) · **3 ZAYIF / ÇELİŞKİ** (`router_policy.yaml`, `ai_gateway_spec.md`, `master_prompt_compiler_spec.md`).

---

## 2. Dosya Bazlı FULL_SECURE (36/40 + Consensus) Değerlendirme Matrisi

### 2.1 `02_ai_gateway/router_policy.yaml`
- **Durum:** 🔴 **ÇELİŞKİ + ZAYIF** (`OF-PREFLIGHT-001`)
- **Zayıf Olduğu Kriterler ve Tek Cümle Gerekçe:**
  - **Q3 (Uygulanabilirlik — KRİTİK):** `python -c "yaml.safe_load(open('router_policy.yaml'))"` komutu **satır 47–57** (`track_determination` altında `- {when: ...}` dizi elemanlarıyla aynı girintide `conflict_rule:` eşleme anahtarı) ve **satır 124–134** (`preflight_circuit_checks` altında dizi elemanlarıyla aynı girintide `degraded_multi_constraints:` ve `best_effort_rules:` anahtarları) nedeniyle `yaml.parser.ParserError` fırlatmaktadır (`MASTER_FABRIKA.MD.txt` §5 `QA_GATE.md` satır 501 Q3 Uygulanabilirlik + `OF-010`).
  - **Q4 (Tutarlılık):** Satır 18–20 (`fs4_active: true`, `blocked_tracks: [FULL_SECURE]`), satır 77–78 (`current_state: "BLOCKED_BY_FS4_LOCKDOWN"`) ve satır 226–228 (`GAP-R1..R3`), güncel `03_security_governance/CIRCUIT_STATE_current.yaml` REV-01 (`fs4_lockdown: LIFTED`, `consensus_model_1/2: CLOSED`) ve `USER_REQUIREMENTS.md` (`UR-02`, `UR-03`) ile çelişmektedir (`MASTER_FABRIKA.MD.txt` satır 275, 728, 736–737).
  - **Q2 / Q6 (Tamlık / Test Edilebilirlik):** `USER_REQUIREMENTS.md` `UR-03`'teki *Fast/Deep-thinking otomatik seçimi* (11 sinyal: ambiguity, dependency, citation, code, math, multimodal, risk, latency, cost, context, tool) ayrı bir kurallar bloğu olarak tanımlanmamış ve test sayısı `RT-01..08` (8 test) olup `ROADMAP_EXECUTION_PLAN.md` satır 83'teki `RT-01..12` hedefinin altındadır (`K-04`).
- **Consensus-Notu (Heterojen Değer):**
  > *"Opus re-QA'da şunu özellikle kontrol etsin: Qwen ortamında PyYAML olmadığı için (`OF-010`) fark edilmeyen **iki adet gerçek YAML syntax hatası** (satır 47–57 ve 124–134'te sequence-mapping karışımı) Antigravity'de `yaml.safe_load` ile yakalandı; bu düzeltilmeden Q3=0 (otomatik FAIL) riski vardır. Ayrıca `UR-03` 11-sinyalli Fast↔Deep-thinking karar kuralını ve `RT-09..RT-12` testlerini ekleyip `fs4_active: false` durumuna senkronize etsin."*

### 2.2 `02_ai_gateway/ai_gateway_spec.md`
- **Durum:** 🟡 **ZAYIF** (`OF-PREFLIGHT-002`)
- **Zayıf Olduğu Kriterler ve Tek Cümle Gerekçe:**
  - **Q4 (Tutarlılık) & D5 (Provenance):** Satır 3–5 (`Track: STANDARD`, `Consensus: [DEGRADED]`, `superagent.txt [UNREADABLE]`), satır 14 (`model_registry.yaml -> INTAKE bekliyor`), satır 43, satır 87 ve satır 141–144 (`GAP-G1..G4`), KALEM-1 (`CT-HO-01 PASS`, `FS-4 LIFTED`), `D-09` (4 modelli Antigravity portföy kabulü) ve KALEM-1b (`superagent.txt` + `USER_REQUIREMENTS.md` `UR-01/UR-02` alımı, `K-01 CLOSED`) ile güncelliğini yitirmiştir (`MASTER_FABRIKA.MD.txt` satır 239–262, 521–536).
  - **Q6 (Test Edilebilirlik):** Mevcut test tablosu `GW-01..10` (10 test) içermekte olup `ROADMAP_EXECUTION_PLAN.md` satır 83'teki `GW-01..14` hedefiyle `K-04` kopukluğu taşımaktadır (`MASTER_FABRIKA.MD.txt` satır 504 Q6).
- **Consensus-Notu (Heterojen Değer):**
  > *"Opus re-QA'da şunu özellikle kontrol etsin: §4 Adım 4 ve Adım 8'de 'aktif blokaj noktası' olarak yazılan `consensus OPEN` ve `model_registry NOT_PRODUCED` ifadeleri artık geçersizdir; Antigravity runtime'da `invoke_subagent(Model=pro)` ile iç adaptör consensus çağrısının nasıl bağlandığı (§2 L2/L4) ve `GW-11..GW-14` testleri (kota failover D-14 dahil) REV-01 olarak işlenmelidir."*

### 2.3 `02_ai_gateway/provider_token_counter_spec.md` (REV-01)
- **Durum:** 🟢 **HAZIR** (`OF-PREFLIGHT-003` — no structural finding, yalnız Track/Consensus başlık yükseltmesi)
- **Değerlendirme ve Gerekçe:**
  - KALEM-1b'de (`K-03` kapanışı) `provider_token_counter.md` ile eksiksiz birleştirilmiş, `TC-01..TC-12` (12 test ≥ `ROADMAP` `TC-01..10` hedefi), `B0..B9` KV cache invalidation tetikleri, `slice_budget`, `D-09` fiyat `ABSENT/[UNVERIFIED]` kuralı ve `UR-05` provenance atfı eklenmiştir (`MASTER_FABRIKA.MD.txt` satır 1013–1025, 3847–3942).
  - **Tek Minör Nokta (Q4 Başlık):** Satır 3'teki `Track: STANDARD (internal-spec) · QA min: 32/40` başlığı, KALEM-2'de 2-model consensus denetimi tamamlandığında `Track: FULL_SECURE · QA min: 36/40` olarak güncellenmelidir.
- **Consensus-Notu (Heterojen Değer):**
  > *"Opus re-QA'da şunu özellikle kontrol etsin: Dosya içerik, formül (`PER-04`, `CST-01`, `CST-03`) ve test (`TC-01..12`) bakımından `FULL_SECURE` için tam hazırdır; yalnızca satır 3'teki Track/QA başlığını güncellesin ve yeni üretilecek `kv_cache_context_compression.md` ile §6–§7 arasında duplikasyon/çelişki oluşmaması için sınır çizgisini (bu dosya = sayım + bütçe kapısı; yeni dosya = derin KV önek mimarisi + C1–C6 algoritmik spec) netleştirsin."*

### 2.4 `02_ai_gateway/semantic_cache_contract.yaml`
- **Durum:** 🟢 **HAZIR** (`OF-PREFLIGHT-004` — no structural finding, yalnız Track/Provenance başlık güncellemesi)
- **Değerlendirme ve Gerekçe:**
  - `yaml.safe_load` ile **hatasız** ayrıştırılmaktadır. Canonical `MASTER_FABRIKA.MD.txt` satır 284–320'deki 8 zorunlu alanı (`security_scan_status`, `injection_status`, `pii_status`, `credential_status`, `source_track`, `similarity_score`, `written_at`, `hit_count`), `similarity_score >= 0.95` AND zinciri CACHE HIT koşulunu ve `REDACTED` write/serve yasağını **birebir** korumaktadır (Senaryo 8 satır 3076, Senaryo 17 satır 3264, Senaryo 36 satır 3692; testler `CA-01..08` ROADMAP hedefiyle tam uyumlu).
  - **Tek Minör Nokta (Q4/D5 Yorum Satırları):** Satır 3 (`Track: STANDARD | Consensus: [DEGRADED]`), satır 124 ve satır 202'deki `superagent.txt [UNREADABLE]` yorumları `K-01` ve `D-13` sonrası eskimiştir (`USER_REQUIREMENTS.md` `UR-05` atfıyla güncellenmeli).
- **Consensus-Notu (Heterojen Değer):**
  > *"Opus re-QA'da şunu özellikle kontrol etsin: Canonical 8-alan, HIT koşulu ve REDACTED politikası kusursuz ve `yaml.safe_load` geçerlidir — bu alanlara dokunmasın. Yalnızca satır 3, 94, 124 ve 202'deki eski `superagent.txt [UNREADABLE]` / `Consensus: [DEGRADED]` açıklamalarını güncel duruma (`UR-05`, `FS-4 LIFTED` ama cold-start `confidence=N/A` nedeniyle factual cache-serve kısıtı) uyarlasın."*

### 2.5 `02_ai_gateway/master_prompt_compiler_spec.md`
- **Durum:** 🔴 **ZAYIF** (`OF-PREFLIGHT-005`)
- **Zayıf Olduğu Kriterler ve Tek Cümle Gerekçe:**
  - **Q2 (Tamlık — KRİTİK, Kullanıcı ADIM-2 §2g Emri):** Kullanıcının devir-teslim protokolü §2g maddesi *"master_prompt_compiler_spec.md ← Claude/GPT/Codex/Grok→Qwen haritaları (TRANSLATION_RULES.md'den BİREBİR) + bu oturumun Qwen→Antigravity adaptasyonu `[TRANSLATION_ADAPTATION]`"* şartını koşmuştur; ancak mevcut dosyada `MASTER_FABRIKA.MD.txt` satır 600–636'daki 4 adaptasyon haritası (yalnızca `model_agnostic_portability_contract.md` içinde var, bu dosyada yok) ve Qwen→Antigravity `[TRANSLATION_ADAPTATION]` tablosu **yer almamaktadır** (`MASTER_FABRIKA.MD.txt` satır 500 Q2 Tamlık, satır 600–636).
  - **Q4 (Tutarlılık) & Q6 (Test Edilebilirlik):** Satır 3–6, 81 ve 127 (`superagent.txt [UNREADABLE]`, `Consensus: [DEGRADED]`, `REV-01 bekliyor`) güncel durumla (`K-01/OPEN-01 CLOSED`, `USER_REQUIREMENTS.md` `UR-04`) çelişmektedir; ayrıca test sayısı `MPC-01..10` (10 test) olup `ROADMAP_EXECUTION_PLAN.md` satır 83'teki `MPC-01..12` hedefinin 2 test altındadır (`K-04`).
- **Consensus-Notu (Heterojen Değer):**
  > *"Opus re-QA'da şunu özellikle kontrol etsin: Kullanıcı §2g'de açıkça Claude/GPT/Codex/Grok→Qwen 4 adaptasyon haritasının (`MASTER_FABRIKA` satır 600–636) ve Qwen→Antigravity `[TRANSLATION_ADAPTATION]` eşlemesinin **bizzat `master_prompt_compiler_spec.md` içinde** bulunmasını emretti (K5 gereksinim sessiz düşmez, G3). Opus REV-01'de bu 4+1 tabloyu L4 derleme adımı olarak dosyaya eklemeli, `superagent.txt` (`L47 USF zorunluluğu`) + `USER_REQUIREMENTS.md` (`UR-04`) atfını bağlamalı ve `MPC-11..MPC-12` testlerini tamamlayarak `K-04`'ü kapatmalıdır."*

---

## 3. Opus High (KALEM-2) İçin Önerilen Konsolidasyon Sırası

1. **`router_policy.yaml` (REV-01):** Satır 47–57 ve 124–134 YAML syntax hatasını düzelt (`yaml.safe_load` doğrulaması zorunlu) + `UR-03` 11-sinyalli Fast/Deep-thinking bloğunu ekle + `FS-4 LIFTED` / `D-09` portföy durumunu güncelle + `RT-09..12` testlerini ekle → `model-2` consensus denetimi.
2. **`ai_gateway_spec.md` (REV-01):** `FS-4 LIFTED`, `D-09` portföy, `UR-01/UR-02` ve `superagent.txt` atıflarını güncelle + Antigravity `invoke_subagent` L2/L4 bağlamasını ekle + `GW-11..14` testlerini ekle → `model-2` consensus denetimi.
3. **`provider_token_counter_spec.md` (REV-01 → FULL_SECURE):** İçerik hazır; Track başlığını `FULL_SECURE (min 36/40)` yap → `model-2` consensus denetimi.
4. **`semantic_cache_contract.yaml` (REV-01):** 8 alan + HIT + REDACTED dokunulmadan satır 3/94/124/202 yorumlarını `UR-05` ve `FS-4 LIFTED` ile güncelle (`yaml.safe_load` doğrulaması) → `model-2` consensus denetimi.
5. **`master_prompt_compiler_spec.md` (REV-01):** Canonical satır 600–636'daki 4 adaptasyon haritasını + Qwen→Antigravity `[TRANSLATION_ADAPTATION]` tablosunu ekle + `superagent.txt` / `UR-04` bağla + `MPC-11..12` ekle → `model-2` consensus denetimi.

