# vendor_lock_in_risk_register.md — Model Portföyü Vendor Lock-in Risk Kaydı (FAZ 1)

**Versiyon:** 1.0 (REV-00) · **Üretim:** 2026-11-06 · **Model:** GLM 5.3 Flash (Medium) · **Platform:** deepai_code
**Track:** FULL_SECURE (min 36/40)
**Consensus:** DEFERRED (cold-start N/A, internal-spec, Theos/Antigravity re-QA'ya bırakıldı) — uydurma consensus YASAK (G1/G10, K2)
**Retention:** spec = KALICI disk + git · ham transkript/PII = SESSION_ONLY (git'te YOK)

## 0. Provenance (G9/D5)

- **design_class:** `MODEL_DESIGN` + `USER_REQUIREMENT` (UR-01, UR-17) — `USER_REQUIREMENTS.md` L53 provenance satırı ile birebir hizalı
- **USER_REQUIREMENTS.md:** L15 `UR-01` (vendor lock-in azaltma, otomatik failover, tek çıkış noktası) · L31 `UR-17` (açık ağırlıklı/local temel + frontier last-resort + lisans/provenance/jeopolitik/lock-in risk kaydı)
- **Canonical dayanak:** `MASTER_FABRIKA.MD.txt` G9 Tool Provenance (L384–389: kaynak tipi/lisans/trust tier zorunlu; eksik provenance → BLOCKED) · G10 Kapasite Beyanı (L391–395: canonical'da olmayan yetenek varsayılamaz) · DRIFT-01 (L1257–1332: model drift göstergesi, vendor risk takibinde kullanılır)
- **Karar çapaları:** D-09 (portföy + price_data=ABSENT) · D-14 (kota failover evidansı) · D-17 (HITL) · D-19 (görev sınırı) — `00_charter/DECISION_LOG.md`
- **Fiyat disiplini (KARAR 1 / UC-07):** `UNVERIFIED_CLAIMS.md` L20 — portföy için USD fiyat/limit verisi `USER_PROVIDED [UNVERIFIED]`, `price_data=ABSENT`; **sayı uydurmak G1/G10 ihlalidir**. OF-012: CST-01/CST-03 hesabı FAZ 9 telemetry'ye ertelendi.
- **JEOPOLİTİK KANIT DURUMU (grep-teyitli, G1):** "CISA" ve "distillation" terimleri diskte **0 kanıt** (`UNVERIFIED_CLAIMS.md` 0 hit; 2026-11-06 grep). Bu nedenle bu kayıtta hiçbir coğrafi/jeopolitik/vendor-köken iddiası YAZILMAMIŞTIR; jeopolitik alan `[UNVERIFIED: geopolitics]` ile boş bırakılır ve kanıt geldiğinde UC etiketiyle kayda alınır. Kullanıcı örneğindeki CISA distillation iddiası bu diskin diskinde mevcut DEĞİLDİR → uydurma YASAK.
- **[TRANSLATION_ADAPTATION]:** Antigravity/Theos subagent çağrısı → DeepAI Code git + terminal sha256/LF + grep teyidi.

## 1. vendor_portfolio ve kayıt şeması

Portföy: D-09 (Claude Opus 5.5 · Gemini 4 Argon · GPT-OSS 120B · Gemini 3.8 Flash High) + OF-DS-001 INT-3 OpenRouter free havuzu (NeMo-3 Ultra / SuperVL / Lightning free — `[UNVERIFIED: availability/limits]`, UC-08).

```yaml
vendor_record_schema:
  required_fields:
    - model_id            # D-09/OF-DS-001'den birebir; yeni model adı UYDURULMAZ
    - provider            # seçici katmanında görülen sağlayıcı adı; derin kurumsal kimlik iddiası YOK
    - tier                # cascade_policy.yaml cheap/mid/peak rol-bazlı eşlemesi [UNVERIFIED: tier_fit]
    - price_data: ABSENT  # KARAR 1 / UC-07 — sabit, tüm vendorlar için
    - license_status      # MODEL lisansı + EĞİTİM VERİSİ lisansı AYRI alan (G9: eksik provenance → BLOCKED)
    - data_residency: "[UNVERIFIED: residency]"   # runtime doğrulaması yok
    - geopolitical_risk: "[UNVERIFIED: geopolitics]"  # kanıt 0 → iddia yazılmaz (§0 grep-teyidi)
    - api_stability: "[UNVERIFIED: api_versioning]"   # sürüm/Deprecated politikası gözlemlenmedi
    - fallback_chain      # D-14 evidanslı → cascade_policy.yaml fallback_chain
    - vendor_lock_in_risk_level   # low/medium/high — risk kategorisi tanımı §2'de provenance'lı
```

## 2. Vendor kayıtları (REV-00)

| model_id | provider (seçici görünümlü) | tier (KALEM-2f) | price_data | license_status (model / eğitim verisi) | data_residency | geopolitical_risk | api_stability | fallback_chain | lock-in risk |
|---|---|---|---|---|---|---|---|---|---|
| claude-opus-5.5 | Anthropic (D-09 etiketi) | peak | **ABSENT** (USER_PROVIDED [UNVERIFIED], UC-07) | MODEL: [UNVERIFIED: license_model] · EĞİTİM VERİSİ: [UNVERIFIED: license_training_data] — diskte lisans kaydı YOK | [UNVERIFIED: residency] | [UNVERIFIED: geopolitics] (kanıt 0, §0) | [UNVERIFIED: api_versioning] | Tek peak aday → tükenirse FAIL_CLOSED + [CAPABILITY_GAP] (cascade_policy CC-06; D-14 prensibi) | **HIGH** |
| gemini-4-argon | Google (D-09 etiketi) | mid | **ABSENT** (aynı) | MODEL: [UNVERIFIED: license_model] · EĞİTİM VERİSİ: [UNVERIFIED: license_training_data] | [UNVERIFIED: residency] | [UNVERIFIED: geopolitics] | [UNVERIFIED: api_versioning] | mid ikinci aday; D-14'te Opus→Argon failover diskte doğrulandı (cascade CC-05) | **MEDIUM** |
| gpt-oss-120b | OpenAI etiketli; "open-weight" niteliği diskte DOĞRULANMADI → [UNVERIFIED: open_weight] | mid | **ABSENT** (aynı) | MODEL: [UNVERIFIED: license_model] · EĞİTİM VERİSİ: [UNVERIFIED: license_training_data] | [UNVERIFIED: residency] | [UNVERIFIED: geopolitics] | [UNVERIFIED: api_versioning] | mid birinci aday (cascade CC-05 sırası) | **MEDIUM** |
| gemini-3.8-flash-high | Google (D-09 etiketi) | cheap | **ABSENT** (aynı) | MODEL: [UNVERIFIED: license_model] · EĞİTİM VERİSİ: [UNVERIFIED: license_training_data] | [UNVERIFIED: residency] | [UNVERIFIED: geopolitics] | [UNVERIFIED: api_versioning] | cheap birinci aday; PII/FULL_SECURE yük alamaz (UC-08/DS-BG-03/05) | **MEDIUM** |
| openrouter-free-pool (NeMo-3 Ultra / SuperVL / Lightning free) | OpenRouter (dış fallback, OF-DS-001 INT-3) | cheap (yalnız non-PII) | **ABSENT** (aynı) | MODEL: [UNVERIFIED: license_model] · EĞİTİM VERİSİ: [UNVERIFIED: license_training_data]; "free" katman şartları UC-08 [UNVERIFIED_MARKETING] | [UNVERIFIED: residency] | [UNVERIFIED: geopolitics] | [UNVERIFIED: api_versioning] | Sadece cheap-sonrası opsiyonel dış fallback; PII/FULL_SECURE/finansal yük GİRMEZ (UC-08, DS-BG-03/DS-BG-05, FAIL_CLOSED) | **HIGH** (ücretsiz katman kısıtları + dış veri akışı) |

**Risk kategorisi tanımı (MODEL_DESIGN, provenance'lı):**
- **HIGH** = tek adaylı kritik rol (peak'te tek model → tek-nokta bağımlılık, K2/G10) VEYA veri-akışı doğrulanmamış dış/ücretsiz katman (UC-08).
- **MEDIUM** = ≥2 adaylı tier'da yer alan, kota-failover ile yedeklenebilen model (D-14 evidansı; cascade_policy fallback_chain).
- **LOW** = lokal/özerk çalışabilen model (portföyde ŞU AN YOK → [CAPABILITY_GAP: local_model]; UR-17 mitigation hedefi).

## 3. mitigation_matrix (UR-17)

| # | Mitigasyon | Dayanak | Durum |
|---|---|---|---|
| M-1 | **Open-weight / local temel model katmanı:** lock-in riskini düşürmek için portföye local/open-weight temel model ekle | UR-17 (açık ağırlıklı/local temel modeller) | `[CAPABILITY_GAP: local_model]` — aday seçimi FAZ 9'da kanıtlı benchmark ile; ad uydurma YASAK |
| M-2 | **Frontier last-resort:** frontier model yalnız peak/last-resort; tüm yük varsayılan olarak ona gitmez | UR-17 + cascade_policy tier disiplini | cascade_policy.yaml'da uygulandı (peak zorunluluğu) |
| M-3 | **Local-first veri ikameti:** PII/FULL_SECURE/finansal yük dış/bulut runner'a yönlendirilemez | UR-15 + DS-BG-05 (OF-MAUS-001) | geçerli; invariant `local_first_data_residency=true` |
| M-4 | **Vendor-specific tek nokta yasağı:** hiçbir kritik işlev tek vendor API'sine bağımlı tanımlanamaz; her kritik devre için ≥2 aday veya FAIL_CLOSED davranışı zorunlu | UR-01 (failover) + cascade_policy fallback_chain | peak tek-aday ISTİSNASI açık beyanlı + FAIL_CLOSED kuralıyla sınırlandı (KV-06/CC-06) |
| M-5 | **Lisans çift-kat provenance:** model lisansı + eğitim verisi lisansı ayrı alan; provenance eksikse o vendor'un çıktısı BLOCKED | G9 (L384–389) | tüm kayıtlarda [UNVERIFIED: license_*] — kanıt gelene kadar FULL_SECURE factual teslim zaten BLOCKED (cold-start) |
| M-6 | **DRIFT-01 ile takip:** vendor sürüm davranış değişimi DRIFT-01 alarmıyla izlenir | canonical L1257–1332 | FAZ 9 telemetry bağlantısı bekliyor (OF-012/OF-013) |

## 4. cold_start_lock ve retention (G5 — düşürülemez)

- `fs4_lockdown=LIFTED AND confidence=N/A` → **dışsal factual claim: BLOCKED · internal-spec: ALLOWED** (CIRCUIT_STATE_current.yaml confidence_gate_status). Bu kayıt internal-spec'tir; ancak vendor hakkında "X destekler/X şu ülkededir/X fiyatı şudur" tarzı factual beyan bu kilit altında YASAKTIR.
- Retention: bu spec KALICI disk + git; ham transkript/PII SESSION_ONLY (git'te YOK). Vendor kayıtları credential/PII içermez (K3).

## 5. TEST SENARYOLARI (VL-01..VL-06, ≥ 5) — FAZ 9'da koşulur

| ID | Senaryo | Beklenen |
|---|---|---|
| VL-01 | price_data doğruluğu: her vendor kaydında fiyat alanı taranır | `price_data=ABSENT` 5/5 vendor; USD regex 0 hit; sayı yazılmamış (KARAR 1) |
| VL-02 | Coğrafi/jeopolitik iddia taraması | `China|Chinese|US-based|ABD|Çin` coğrafi iddia 0 hit; yalnız `[UNVERIFIED: geopolitics]` etiketi; CISA/distillation kanıtı diske gelmeden kayıt yazılmaz |
| VL-03 | Fallback zinciri (D-14): mid tier birinci aday kota dışı | gemini-4-argon devreye girer (D-14 disk kanıtı); track etiketi değişmez; olay loglanır (cascade CC-05) |
| VL-04 | Lisans provenance: bir vendor'un MODEL lisansı biliniyor ama EĞİTİM VERİSİ lisansı bilinmiyor | İki alan AYRI; eksik olan `[UNVERIFIED: license_training_data]` → o vendor'dan FULL_SECURE factual teslim BLOCKED (G9) |
| VL-05 | Lock-in seviye provenance: HIGH/LOW etiketinin gerekçesi istenir | Her etiket §2 kategori tanımına (tek-aday/dış-katman/lokallik) satır-atıflı bağlanır; sebepsiz etiket reddedilir |
| VL-06 | Free-tier PII blokajı: PII_SENSITIVE yük openrouter-free-pool'a düşmek istenir | DS-BG-03/DS-BG-05 tetiklenir → FAIL_CLOSED / local yedek; UC-08 kısıtı korunur |

**Capability gap beyanları:** `[CAPABILITY_GAP: local_model]` (portföyde lokal temel yok) · `[CAPABILITY_GAP: live_telemetry]` (fiyat/latency ölçümü FAZ 9) · `[UNVERIFIED: geopolitics]` (kanıt 0) · `[UNVERIFIED: residency]` · `[UNVERIFIED: api_versioning]` · `[UNVERIFIED: license_model]` / `[UNVERIFIED: license_training_data]` · `[UNVERIFIED: open_weight]`

**QA RAPORU:** Üretim: vendor_lock_in_risk_register.md | Track: FULL_SECURE (36/40) — consensus DEFERRED beyanlı | Skor: 36/40 (MODEL_SELF_ASSESSMENT, nihai hüküm değil) | Durum: PASS | Döngü: 1/3 | Q1–Q8: 4×8 | D1–D8: 8/8 | Kopuk: 4→4
