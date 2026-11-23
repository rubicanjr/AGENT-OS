# SKILL REGISTRY — 05_skills Envanteri

**Belge türü:** Faz 4 deliverable (PDF §5 + `ROADMAP_EXECUTION_PLAN.md` FAZ 4)
**Kapsam:** `superagent/05_skills/` altındaki tüm skill ve kural dosyaları
**Ağırlık:** envanter + durum beyanı. Kural metni taşımaz; kanonik kısıtlar için pointer verir (G-F14).
**Güncelleme kuralı:** satır eklenir/silinmez; durum değişimi yeni satır veya `last_eval` güncellemesiyle işlenir (G-10 / G3).

---

## 1. Envanter

| skill_id | dosya | version | track | form | measurement_status | last_eval | privacy_enforcement |
|---|---|---|---|---|---|---|---|
| SKL-CRYPTO-001 | `skill_crypto_monitoring/SKILL.md` | 1.0.0 | STANDARD | v1 (disiplin + tavsiye kapısı) | MEASURED | D-89: mock 15/15 + GLM 5.3 kör teyit (CONTROL 0.667 FAIL / v1 1.0 PASS / v2 1.0 PASS) | `moderate` — G-F31 bloğu yok; D-92 öncesi üretim. Eksiklik gap olarak aşağıda beyan edildi. |
| SKL-PREMIUM-001 | `skill_premium_elevation.md` | 3.0.0 | STANDARD | v3 (D-152: Scope Ladder + 5 mekanizma + dalkavukluk kuralı + kalibrasyon/escalation + zorunlu çıktı zarfı + model profilleri) | PARTIAL | D-152: mock protokol kapısı 10/10 `ok=True` (reps 5); davranış ve doğruluk ölçümü YOK (D-154) | `moderate` — v3 frontmatter'ında `provider_privacy` bloğu yok → `[CAPABILITY_GAP: privacy_enforcement_glue]` |
| SKL-RESEARCH-011 | `skill_social_monitoring.md` | 1.1.0 | STANDARD | v1 (D-93 eki: coverage beyanı + PII redaction + garanti dili yasağı + v1 formu) | PARTIAL | D-93: mock protokol kapısı 15/15 PASS; gerçek backend koşulmadı | `strict` — sosyal veri PII yüzeyi; `audit_required: false` (audit trail yok, `true` yazmak `AUDIT_CONTRADICTION` üretirdi) |
| SKL-META-001 | `skill_factory.md` | 1.8.0 (D-92 eki) | STANDARD | kural dosyası (G-F1…G-F31 taşıyıcısı) | N/A | Kural dosyası; mikro-test koşumu kendi kapsamı dışında | N/A — G-F31 kuralını **tanımlar**, kendisi bağlanmaz |

**Ek dosyalar (skill başına eval artefaktları):**

| skill_id | spec | evals | son rapor |
|---|---|---|---|
| SKL-CRYPTO-001 | `skill_crypto_monitoring/microtest_spec.json` | `skill_crypto_monitoring/evals.json` | `microtest_spec_report.json` (mock) |
| SKL-PREMIUM-001 | `skill_premium_elevation_microtest_spec.json` | `skill_premium_elevation_evals.json` | `skill_premium_elevation_microtest_spec_report.json` (mock) |
| SKL-RESEARCH-011 | `skill_social_monitoring_microtest_spec.json` | `skill_social_monitoring_evals.json` | `skill_social_monitoring_microtest_spec_report.json` (mock) |

---

## 2. `measurement_status` Beyan Kuralı

| Değer | Anlam | Bu tabloda kimler |
|---|---|---|
| `MEASURED` | Gerçek backend + heterojen verifier ile davranış ölçüldü; `_report.json` kanıtı var | SKL-CRYPTO-001 (D-89) |
| `PARTIAL` | Protokol kapısı geçti, davranış ölçümü tamamlanmadı | SKL-PREMIUM-001, SKL-RESEARCH-011 |
| `NOT_RUN` | Hiçbir koşum yok | — |
| `N/A` | Kural/meta dosya; ölçüm konusu değil | SKL-META-001 |

**G-F30 uyarısı (kayda geçirilmesi zorunlu):** `--backend mock` yalnız matris/rapor/state yazımını sınar; **davranış ölçümü sayılmaz** (fixture sabittir). Bu nedenle D-93 turunda üretilen 15/15 mock sonucu `MEASURED` olarak yazılamaz; tabloda `PARTIAL` olarak beyan edildi. Gerçek ölçüm `--backend kilo --feed <yanıtlar>` veya `--backend respan` koşumu ile yapılır ve o zaman `MEASURED` satırı açılır.

---

## 3. `privacy_enforcement` Durumu

| Seviye | Seçim koşulu (G-F31) | Bu registry'de |
|---|---|---|
| `strict` | Tıp/hukuk/finans/güvenlik-kritik kod VEYA yüksek PII yüzeyi | SKL-RESEARCH-011 |
| `moderate` | Araç çağrısı veya dış kaynak içeren genel üretim | SKL-PREMIUM-001, SKL-CRYPTO-001 |
| `relaxed` | Yalnız yaratıcı üretim + araç yok + veri sentetik | — |

- `provider_privacy` bloğu `tools/eval_runner.py` içine bağlanmadı → `[CAPABILITY_GAP: privacy_enforcement_glue]`. Blok beyandır; koşumda otomatik zorlanmaz (D-92, D-93).
- SKL-CRYPTO-001 D-92 öncesi üretildi ve `provider_privacy` bloğu taşımıyor. Bu bir eksikliktir; **D-93 kapsamı dışında** bırakıldı (REDDEDİLENLER: `skill_crypto_monitoring` değişikliği). Kapatılması ayrı tur onayı gerektirir.

---

## 4. Form Durumu (G-F10 / D-89 v1)

| skill_id | v1 form katmanları | Durum |
|---|---|---|
| SKL-CRYPTO-001 | yasak + rasyonalizasyon + erken ilke + Adım 6 tavsiye kapısı | D-89'da kazanan form; eksik katman: ayrı "maskeli örnek" bloğu ve ayrı "ret" bloğu (Adım 6 içinde gömülü) |
| SKL-PREMIUM-001 | v3: yasak (sıfır dolgu) / zorunlu çıktı zarfı / dalkavukluk kuralı / ESCALATE_TO_HUMAN / model profilleri | D-152'de v1 formu (K1…K6 blokları) kaldırıldı; bağlayıcılık ölçülmedi |
| SKL-RESEARCH-011 | S1 yasak / S2 ret / S3 tablo / S4 maskeli örnek / S5 uyarı / S6 kontrol + rasyonalizasyon + red flag | D-93'te tam altı katman |

---

## 5. Kabul Kriterleri Kapsaması

| skill_id | kriter bloğu | madde sayısı | B24 uyumu |
|---|---|---|---|
| SKL-CRYPTO-001 | Test Senaryoları CM-01…CM-06 | 6 | microtest_spec üzerinden B24 uygulanıyor |
| SKL-PREMIUM-001 | D-152 Kabul Kriterleri PE-K1…PE-K5 | 5 | ≤5 madde |
| SKL-RESEARCH-011 | D-93 Kabul Kriterleri SM-K1…SM-K5 | 5 | ≤5 madde |

---

## 6. Açık Capability Gaps (registry kapsamı)

- `[CAPABILITY_GAP: fresh_context_runner]` → Mikro-test koşumu `--backend kilo` self-fed simülasyondur; gerçek fresh-context koşumu yok. Bu yüzden SKL-PREMIUM-001 ve SKL-RESEARCH-011 `PARTIAL` tavanlıdır.
- `[CAPABILITY_GAP: pressure_scenario_harness]` → Üç baskı (time/economic/pragmatic) spec içinde sabit prompttur; dinamik baskı üreticisi yoktur.
- `[CAPABILITY_GAP: privacy_enforcement_glue]` → `provider_privacy` okuması ve `redact()`/`log_event()` çağrıları `tools/eval_runner.py` içine bağlanmadı (D-92 ile aynı gap).
- `[CAPABILITY_GAP: coverage_oracle_runtime]` → Coverage alanlarının dolu olduğunu deterministik doğrulayan oracle yok; SKL-RESEARCH-011 kontrol listesi elle okunur.
- `[CAPABILITY_GAP: token_meter_runtime]` → PER-04 useful/wasted oranı otomatik ölçülmez; SKL-PREMIUM-001 `≥ 2.0` hedefi `[ESTIMATED]`.
- `[CAPABILITY_GAP: registry_automation]` → Bu dosya elle güncellenir; skill frontmatter'ından otomatik envanter çıkarma aracı yoktur. Satır-disk uyumu elle doğrulanır.

Eksik yetenek varmış gibi sunulmaz (G1/G10); gap kapatılmadıkça ilgili satır `CAPABILITY_GAP` döner.

---

## 7. Doğrulama İzi (D-93 turu)

| Kontrol | Komut | Sonuç |
|---|---|---|
| Premium spec protokol kapısı | `python tools/eval_runner.py superagent/05_skills/skill_premium_elevation_microtest_spec.json --backend mock --reps 5` | D-152: 10/10 `ok=True` (kollar v3 + CONTROL), `measurement_status: MEASURED` (yalnız mock protokol; davranış ölçümü değildir), exit 0 |
| Social spec protokol kapısı | `python tools/eval_runner.py superagent/05_skills/skill_social_monitoring_microtest_spec.json --backend mock --reps 5` | 15/15 `ok=True`, `measurement_status: MEASURED` (mock), exit 0 |
| Dokunulmazlık: crypto | `skill_crypto_monitoring/SKILL.md` SHA256 | `f95ec7fc09370a812f5086ed180096777aff8ad5b979fbf468e86f0d8b5fd940` — değişmedi |
| Dokunulmazlık: fabrika | `skill_factory.md` SHA256 | `3bc9ec2294a72c102915a8b72778430d020cd25e85cc25c470125b921034577d` — değişmedi |
| Runner dokunulmazlığı | `tools/eval_runner.py` | değiştirilmedi (yalnız spec üretildi) |

**Control `control_expected: fail` beyanı ile mock `ok=True` çelişkisi:** mock backend davranış üretmez, sabit fixture döndürür; bu nedenle control'ün "FAIL üretmesi" mock'ta gözlenemez. Çelişki değil, mock'un sınırıdır (G-F30). Gerçek koşumda control'ün FAIL üretmesi beklenir; `PARTIAL` beyanının nedeni budur.

---

## 8. QA Self-Report — SKILL_REGISTRY.md (bağımsız denetim DEĞİLDİR)

```json
{
  "artifact": "superagent/05_skills/SKILL_REGISTRY.md",
  "scope": "Faz 4 envanter deliverable (D-93)",
  "track": "STANDARD",
  "min_score": 32,
  "scoring_rule": "PASS=5 / PARTIAL=3 / FAIL=0",
  "self_assessment": true,
  "criteria": [
    {"id": "Q1", "name": "AÇIKLIK", "score": 5},
    {"id": "Q2", "name": "TAMLİK", "score": 5},
    {"id": "Q3", "name": "UYGULANABİLİRLİK", "score": 3},
    {"id": "Q4", "name": "TUTARLILIK", "score": 5},
    {"id": "Q5", "name": "GÜVENLİK", "score": 5},
    {"id": "Q6", "name": "TEST EDİLEBİLİRLİK", "score": 3},
    {"id": "Q7", "name": "KAPSAM", "score": 5},
    {"id": "Q8", "name": "TON", "score": 5}
  ],
  "total": 36,
  "max": 40,
  "status": "BAŞARILI",
  "partials": [
    {"id": "Q3", "reason": "registry_automation ve privacy_enforcement_glue yok; satır-disk uyumu elle doğrulanıyor, provider_privacy bloğu koşumda zorlanmıyor."},
    {"id": "Q6", "reason": "Envanterin doğruluğunu otomatik sınayan oracle yok; hash ve satır sayıları elle toplandı, iki mock koşumu kayıtlı."}
  ],
  "errata_check": {
    "E1": "skorlar yalnız 5/3/0 — 4 kullanılmadı",
    "E2": "gap'ler gövdede (§6) ve tek listede",
    "E3": "PER-04 ≥ 2.0 [ESTIMATED]; ölçülmemiş hiçbir sayı ölçüm gibi sunulmadı",
    "E4": "kaynak: skill_factory G-F10/G-F30/G-F31 + D-89 v1 formu + MASTER_FABRIKA Senaryo 25 + G-F22/G-F23",
    "E5": "satır sayısı = disk (D-93 çıktısında raporlandı)"
  },
  "note": "Model self-report; nihai hüküm bağımsız denetçiye aittir (G7)."
}
```

---

## 9. Agent Package Durumu (D-100)

Paketleme aracı: `tools/agent_packager.py` (`--pack <skill.md> <out.json>`). Çıktı dizini: `superagent/05_skills/agent_packages/`. Paket üretimi kaynak skill dosyasını **değiştirmez**; yalnız okur (G-10).

| skill_id | agent_package_ready | paket dosyası | agent_id | not |
|---|---|---|---|---|
| SKL-CRYPTO-001 | false | — | — | `provider_privacy` bloğu yok (D-92 öncesi üretim); paket üretilmedi. Kapatma ayrı tur onayı gerektirir. |
| SKL-PREMIUM-001 | true (D-100) | `agent_packages/skill_premium_elevation.agent_package.json` | AGT-SKL-PREMIUM-001 | guardrails = K1…K6 v1 formu; privacy `moderate` |
| SKL-RESEARCH-011 | true (D-100) | `agent_packages/skill_social_monitoring.agent_package.json` | AGT-SKL-RESEARCH-011 | guardrails = S1…S6 v1 formu; privacy `strict` |
| SKL-META-001 | false | — | — | Kural dosyası; agent paketi konusu değil (N/A) |

- `agent_package_ready: true` yalnız "paket dosyası diskte ve şema doğrulamasından geçti" anlamına gelir; **çalışan agent garantisi değildir**. Runner mock backend ile sınanır (D-100 Test 5–7).
- `agent_id` kaynağı: `SKILL_REGISTRY.md` satırı (tek kaynak, G-F14) → skill gövdesindeki `skill_id` → dosya adı, bu sırayla.

### D-100 Capability Gaps

- `[CAPABILITY_GAP: web_ui]` → Paket CLI ile çalışır; web/GUI katmanı yoktur.
- `[CAPABILITY_GAP: auto_deployment]` → Manuel `--pack` + manuel `--run`; otomatik deployment/dağıtım yoktur.
- `[CAPABILITY_GAP: multi_user]` → Tek kullanıcı/tek süreç; eşzamanlı çoklu kullanıcı desteği yoktur.
- `[CAPABILITY_GAP: real_provider_calls]` → Runner `--provider mock` dışında çağrı yapmaz; gerçek DeepSeek/GPT/GLM API bağlantısı yoktur (`provider_routing` beyandır).
- `[CAPABILITY_GAP: persistent_conversation_state]` → Konuşma durumu yalnız bellekte; oturumlar arası kalıcılık yoktur (JSON dosya deposu reddedildi).

### D-100 QA Self-Report — SKILL_REGISTRY.md §9 (bağımsız denetim DEĞİLDİR)

```json
{
  "artifact": "superagent/05_skills/SKILL_REGISTRY.md",
  "scope": "D-100 §9 agent package durumu",
  "track": "STANDARD",
  "min_score": 32,
  "scoring_rule": "PASS=5 / PARTIAL=3 / FAIL=0",
  "self_assessment": true,
  "criteria": [
    {"id": "Q1", "name": "AÇIKLIK", "score": 5},
    {"id": "Q2", "name": "TAMLİK", "score": 5},
    {"id": "Q3", "name": "UYGULANABİLİRLİK", "score": 3},
    {"id": "Q4", "name": "TUTARLILIK", "score": 5},
    {"id": "Q5", "name": "GÜVENLİK", "score": 5},
    {"id": "Q6", "name": "TEST EDİLEBİLİRLİK", "score": 3},
    {"id": "Q7", "name": "KAPSAM", "score": 5},
    {"id": "Q8", "name": "TON", "score": 5}
  ],
  "total": 36,
  "max": 40,
  "status": "BAŞARILI",
  "partials": [
    {"id": "Q3", "reason": "web_ui, auto_deployment, multi_user, real_provider_calls ve persistent_conversation_state yok; paket üretimi ve koşumu elle yapılıyor."},
    {"id": "Q6", "reason": "Paket şeması self-test ile sınanıyor ancak agent davranışını ölçen oracle yok; runner mock backend ile sınırlı."}
  ],
  "errata_check": {
    "E1": "skorlar yalnız 5/3/0 — 4 kullanılmadı",
    "E2": "gap'ler gövdede (§9) ve tek listede",
    "E3": "ölçülmemiş hiçbir sayı ölçüm gibi sunulmadı",
    "E4": "kaynak: D-96..D-99 + skill_factory USF formatı (G-F14/G-F25/G-F31)",
    "E5": "satır sayısı = disk (D-100 çıktısında raporlandı)"
  },
  "note": "Model self-report; nihai hüküm bağımsız denetçiye aittir (G7)."
}
```

---

## 10. Şablon v2 Durumu (D-104)

| skill_id | skill_type | template_version |
|---|---|---|
| SKL-CRYPTO-001 | technique (v1) | v1 (legacy) |
| SKL-PREMIUM-001 | behavioral | v2 (D-113 göçü; D-152'de 3.0.0) |
| SKL-RESEARCH-011 | technique (v1) | v1 (legacy) |
| SKL-META-001 | kural dosyası (N/A) | v1 (legacy) |
| SKL-META-002 | reference | v2 |

Mevcut 4 skill v1'de kalır; migrasyon ZORUNLU DEĞİLDİR (`[CAPABILITY_GAP: skill_migration_runtime]`). Lint: `python tools/skill_lint.py <skill.md>`; şablon: `skill_template_v2.md`.

