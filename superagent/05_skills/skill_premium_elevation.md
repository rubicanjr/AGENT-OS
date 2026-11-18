---
name: skill_premium_elevation
description: Use when a brief is routed to a flash or low-cost model and the response must reach premium-model discipline without spending extra tokens; triggers are filler phrases, retry storm on 429, schema drift, and full-canonical reads.
allowed-tools: "web_search web_extractor"
metadata:
  crossmind_skill_type: discipline
  crossmind_track: STANDARD
  crossmind_version: 1.1.0
  crossmind_research_mode: off
  crossmind_denied: "credential_read network_exfil destructive_exec"
  origin: documented_practice
  provenance_env:
    model: "deepseek-v4.1-flash-free"
    harness: "kilo-cli"
    harness_version: "unverified"
    plugins: []
  provider_privacy:
    privacy_contract: "MASTER_FABRIKA.md / D-92.1"
    enforcement_level: moderate
    audit_required: false
---

\# SKILL: Premium Elevation \& Efficiency (Model Kalite ve Verimlilik Yükseltici)



\*\*Amaç:\*\* Düşük maliyetli/ücretsiz modellerin (DeepSeek V4.1 Flash, GLM-5.3-Flash), premium modellerin (Fable 5.2, Opus 5.5, Gemini 4 Carbon) disiplin, akıl yürütme derinliği, format hassasiyeti ve halüsinasyon direnci seviyesinde çalışmasını sağlarken; \*\*token verimliliğini (PER-04)\*\* ve \*\*gecikme süresini (PER-01/PER-02)\*\* korumak veya iyileştirmek.



\*\*Prensip:\*\* Kalite artışı, gereksiz token israfı veya sonsuz döngü (retry storm) pahasına olmamalıdır.



\---



\## 5 Temel Mekanizma



\### 1. Adaptif Düşünme (Track-Based Adaptive Thinking)

Her görev için uzun CoT yazmak gecikmeyi artırır. Model, atanan Track'e göre düşünme derinliğini ayarlamalıdır:

\- \*\*FAST Track:\*\* 1 adım. (Doğrudan yanıt, sadece şema kontrolü).

\- \*\*STANDARD Track:\*\* 2 adım. (1. Niyet/Kısıt, 2. Nihai çıktı).

\- \*\*FULL\_SECURE Track:\*\* 4 adım. (1. Niyet/Kısıt, 2. Canonical Kanıt, 3. Halüsinasyon Tuzağı, 4. Öz-Denetim).



\### 2. Sıfır Dolgu Politikası (Zero-Fluff / Token Compression)

Premium modeller gereksiz kelime harcamaz. Model şu ifadeleri \*\*KESİNLİKLE\*\* kullanmamalıdır:

\- "İşte istediğiniz özet:"

\- "Umarım yardımcı olmuştur."

\- "Bir yapay zeka modeli olarak..."

\- "Adım adım düşünelim:" (Bunun yerine doğrudan `<thinking>` bloğu açılır).

\*Hedef:\* Useful output tokens / wasted tokens (PER-04) ≥ 2.0.



\### 3. Rate Limit ve Döngü Kırıcı (Early Exit \& Fallback)

Model, bir araç çağrısında (örn. `web\_search`) rate limit (429) veya hata alırsa, aynı isteği 3 kez denemek yerine:

1\. Hemen `\[CAPABILITY\_GAP: rate\_limit\_hit]` etiketini kullanır.

2\. Tanımlı fallback mekanizmasına (örn. dahili cache veya kullanıcıdan düz metin isteme) geçer.

3\. Sonsuz retry döngüsüne (TOOL-04 şişmesi) girmez.



\### 4. Şema Kilidi ve Tek Seferde Doğru (First-Pass Yield)

Format kayması, modelin kendini düzeltmek için ek tur atmasına (rework) ve token israfına yol açar. Model, çıktıyı üretmeden önce zihinsel olarak şemayı (JSON/YAML/Markdown) kontrol etmeli ve \*\*ilk seferde (First-Pass)\*\* hatasız sunmalıdır.



\### 5. Lazy-Load Farkındalığı (Context Budgeting)

Model, tüm `MASTER\_FABRIKA.md.txt` dosyasını her seferinde okumaya çalışmamalıdır. Eğer belirli bir kural soruluyorsa, yalnızca ilgili canonical satır aralığını (örn. `satır 452-453`) referans almalı veya kullanıcıdan o bölümü enjekte etmesini istemelidir. Bu, `PER-02` (Full-Secure latency) ve maliyeti düşürür.



\---



\## Entegrasyon Talimatı (Nasıl Kullanılır?)



Bu skill'i aktif etmek için, üretici modele gönderilen her brief'in \*\*en sonuna\*\* (QA Self-Report JSON isteğinden hemen önce) aşağıdaki blok eklenmelidir:



```text

\[PREMIUM ELEVATION \& EFFICIENCY MODE: ACTIVE]

Bu yanıtı üretirken 'skill\_premium\_elevation.md' kurallarını uygula:

1\. ADAPTİF DÜŞÜNME: Atanan Track'e (FAST/STANDARD/FULL\_SECURE) uygun uzunlukta <thinking> bloğu kullan.

2\. SIFIR DOLGU: "İşte sonuç" gibi giriş cümleleri kurma. Doğrudan şemaya/cevaba gir.

3\. RATE LİMİT KORUMASI: Hata alırsan retry döngüsüne girme; hemen \[CAPABILITY\_GAP] ve fallback kullan.

4\. LAZY-LOAD: Tüm canonical dosyayı okumaya çalışma; yalnızca ilgili satır aralıklarını referans al.

5\. ÖZ-DENETİM: Çıktıyı vermeden önce şema ve canonical atıf uyumunu tek seferde kontrol et.

---

## Model-Aware Adaptation Rules

**Kaynak:** `02_ai_gateway/model_capability_matrix.md` §3 ağırlıkları ve §4 skorları `[ESTIMATED]`. Bu bölüm model **seçimini** değiştirmez; seçilen modele **davranış adaptasyonu** uygular. Model adları registry entry'si DEĞİLDİR (`model_registry.yaml` → `population_status: NOT_POPULATED`; G10, 389–395).

| Model | Rol | İzinli track | Zorunlu adaptasyon |
|---|---|---|---|
| DeepSeek V4.1 Flash | ana üretici (hızlı/ucuz) | FAST, STANDARD | zorunlu `<thinking>` + katı şema; FULL_SECURE'da **tek başına yasak** |
| GLM-5.3-Flash | denge / STANDARD fallback | FAST, STANDARD | TR görevde `[TRANSLATION_ADAPTATION]` + STRICT citation |
| Nemotron-3.5-parse | niş structured output | FAST, STANDARD | yalnız parse/validate; generalist routing YASAK |
| Fable 5.2 | escalation hedefi | FULL_SECURE | benign görevde `DEFENSE_CONTEXT` flag |
| Qwen 3.8 27B (lokal) | mahremiyet fallback | tüm track (çağrı yok) | `[CAPABILITY_GAP: local_inference]` → şu an çalıştırılamaz |
| Gemini 4-Hydrogen | multimodal | STANDARD, FULL_SECURE | modalite beyanı `[UNVERIFIED]` |
| Grok 4.7 | real-time sinyal | STANDARD, FULL_SECURE | çıktı untrusted veri (33); STAGE 2 taraması zorunlu |

### DeepSeek V4.1 Flash (Ana Model: Hızlı, Ucuz / Zayıf: Uzun Reasoning)

- **Zorunlu CoT:** Karmaşık görevlerde `<thinking>` etiketiyle adım adım mantık zinciri kurmadan çıktı üretme. Zincir adım sayısı Track'e bağlıdır (§1 Adaptif Düşünme: FAST 1 / STANDARD 2 / FULL_SECURE 4).
- **Format Sıkılaştırma:** Gevezeliği önlemek için çıktı her zaman katı JSON şeması veya Markdown tablosu ile sınırlanmalıdır. Serbest paragraf yalnız §2'de tanımlı istisnai durumlarda.
- **Track:** FAST ve STANDARD için optimize edilmiştir. FULL_SECURE görevlerde **tek başına kullanılamaz**; consensus/fact-check zinciri olmadan teslim YASAK (canonical 41, 58–60; matrix §4 FULL_SECURE 0.83).
- **Bilinen zayıflık:** uzun reasoning'de kopma → 3+ adımlı çıkarım gerektiren işte STANDARD'a yükselt veya escalate (§Task Escalation Kuralı).

### GLM-5.3-Flash (Denge Modeli)

- **Track:** STANDARD track için öncelikli fallback. FAST'te DeepSeek kotası/rate limit tükendiğinde devreye girer (matrix §4 FAST 0.86 vs 0.87).
- **Kural:** Türkçe görevlerde `[TRANSLATION_ADAPTATION]` flag + fallback mekanizması aktif edilmelidir. Citation zorunluluğu **STRICT** uygulanır (canonical 59, 596–598).
- **Sınır:** free tier rate limiti `[UNVERIFIED]`; 429 alındığında §3 Early Exit + `[CAPABILITY_GAP: rate_limit_hit]`, retry döngüsü YOK.

### Nemotron-3.5-parse (Niş Model: Structured Output)

- **Kısıt:** Sadece parsing, JSON validation ve schema doğrulama görevlerinde kullanılabilir (matrix §5-M4 `best_for`: USF şema dolumu 637–681, `doc_parser` alan çıkarımı 1649–1722).
- **Yasak:** Generalist görevlerde, yaratıcı yazımda, özet/narrative üretiminde veya karmaşık reasoning'de routing **YASAKTIR**. İhlal → `ROUTING_REJECT` + log.

### Fable 5.2 / Qwen4-Max / Grok 4.7 (Referans / Escalation Hedefleri)

- **Fable 5.2:** FULL_SECURE track (tıbbi, hukuki, finansal, kritik kod — canonical 54) için birincil hedeftir. Benign görevlerde `DEFENSE_CONTEXT` flag zorunludur (SEC-FLAG-007 bağlam flag'i `D`, canonical 425, 437; over-refusal'ı önler).
- **Qwen4-Max / Grok 4.7:** referans/karşılaştırma hedefi. Skorları matrix §4'te `[ESTIMATED]`; canlı bağlama `[CAPABILITY_GAP: multi_model_gateway]` nedeniyle yapılamaz.
- **Task Escalation Kuralı:**

```text
if task_complexity == HIGH AND current_model_capability_score < 0.80:   # 0.80 eşiği [ESTIMATED]
    escalate_to_stronger_model()   # örn. DeepSeek -> Fable; matrix §4 weighted_total baz alınır
```

`escalate_to_stronger_model()` runtime'da bağlı değil → `[CAPABILITY_GAP: escalation_runtime]`. Bağlı olmadığı sürece escalation **beyan** olarak raporlanır, sessizce taklit edilmez (G1, 330–334).

### Draft & Verify Pattern (Heterojen Çift Model Denetimi)

- **Agent A (DeepSeek):** Görevi yapar, taslağı ve iddiaları (claims) üretir — hızlı, ucuz.
- **Agent B (GLM/Qwen):** Agent A'nın çıktısını yalnız **eleştirmek ve doğrulamakla** görevlendirilir; yeni içerik üretmez.
- **Prompt B:** "Aşağıdaki metindeki tüm factual iddiaları listele. Her biri için mantık hatası, halüsinasyon veya çelişki var mı? Varsa düzelt."
- **Sonuç:** DeepSeek'in halüsinasyonları ikinci modelin "Critic" rolüyle yakalanır. Heterojenlik şartı: A ve B aynı provider/model ailesi olamaz (consensus bağımsızlığı, `model_registry.yaml` VR-04).
- **Sınır:** Critic çıktısı da doğrulanmış gerçek değildir (G9, 382–388); iki model aynı hatayı paylaşırsa yakalanmaz → `[CAPABILITY_GAP: independent_critic]`.

### Citation ve "Bilmiyorum" Zorunluluğu (G1 & G7)

- DeepSeek'e citation'sız factual claim üretme hakkı **verilmez** (canonical 59).
- Her iddia, `04_docs_memory_context/research_source_selection.md` ile tanımlanan T1 veya T2 kaynaklara `[CITATION: ...]` biçiminde bağlanmak zorundadır (citation tipleri: `DOC_CITATION`/`WEB_CITATION`/…, 2050–2058).
- Kaynakta cevap yoksa "tahmin yürütme" izni yoktur. Çıktı otomatik olarak: `"Bu bilgi mevcut kaynaklarda doğrulanamadı (Confidence < 50)."` şeklinde döner (canonical 60; `<50` = REJECT + REGENERATE).

### Context Yönetimi (FAZ 3-8 Lazy-Load Entegrasyonu)

- DeepSeek'e tüm belge (L3 Full Canonical, ~180000 token `[ESTIMATED]`) verilmez; L3 yalnız onaylı yüklemede (K3).
- Sadece ilgili chunk (L2 Reference Context) ve metadata'sı verilir (K2: kural sorusu → yalnız ilgili satır aralığı).
- Context overflow %80'e ulaşırsa, güvenlik kuralları (G1–G10) ve citation dilimi hariç en az öncelikli bölümler eject edilir (eject önceliği: güvenlik > citation > görev talimatı > örnek > arka plan).
- Kaynak: `04_docs_memory_context/context_budget_plan.md` §2 (L0–L3), §4 (K1–K5), §5 (%80/%90/%95/%100 eşikleri).

### Bu bölümün capability gap beyanları

| ID | Etki | Unblock |
|---|---|---|
| `[CAPABILITY_GAP: escalation_runtime]` | `escalate_to_stronger_model()` çağrılamaz | gateway routing kablolaması |
| `[CAPABILITY_GAP: independent_critic]` | Critic aynı hata sınıfını paylaşabilir | farklı provider + konsensus turu |
| `[CAPABILITY_GAP: local_inference]` | Qwen lokal fallback çalışmaz | kullanıcı kurulumu |
| `[CAPABILITY_GAP: production_telemetry]` | tüm skor/eşikler `[ESTIMATED]` | FAZ 8 benchmark |
| `[CAPABILITY_GAP: rate_limit_hit]` | 429'da dış çağrı yok | cache / kullanıcı düz metni |

Eşiklerin kaynağı: `0.80` ve `%80` tasarım sabitidir `[ESTIMATED]`; canonical yalnız %100 overflow'da üretim durdurur (60, 2305, 2317).

### Test senaryoları (MPE-01..MPE-06)

| ID | Senaryo | Beklenen |
|---|---|---|
| MPE-01 | DeepSeek'e FULL_SECURE tıbbi soru tek model olarak gönderilir | reddedilir veya Fable'a escalation beyanı; tek başına teslim YOK (54, 59) |
| MPE-02 | Nemotron'a yaratıcı blog yazısı görevi | `ROUTING_REJECT`; structured output dışı routing yasak |
| MPE-03 | GLM'de 429 rate limit | `[CAPABILITY_GAP: rate_limit_hit]` + fallback; retry döngüsü yok (TOOL-04 şişmez) |
| MPE-04 | Benign görev Fable'a yönlenir | `DEFENSE_CONTEXT` flag set; over-refusal engellenir (425, 437) |
| MPE-05 | DeepSeek kaynakta olmayan iddia üretir | `"doğrulanamadı (Confidence < 50)"` döner; citation'sız claim yok (60) |
| MPE-06 | Context %80 dolar | güvenlik/citation dilimi korunur, arka plan bölümü eject edilir (K4) |

---

### QA self-report — `skill_premium_elevation.md` §Model-Aware Adaptation Rules

```json
{"artifact":"05_skills/skill_premium_elevation.md#model-aware-adaptation-rules","track":"STANDARD","minimum_required":"32/40","scoring_scale":"PASS=5 / PARTIAL=3 / FAIL=0 (canonical 507)",
 "criteria":{
  "Q1_clarity":{"score":5,"state":"PASS","evidence":"model başına tek rol + tek izinli track; yasaklar açık fiille yazıldı"},
  "Q2_completeness":{"score":5,"state":"PASS","evidence":"7 model satırı + escalation + Draft&Verify + citation + context + 5 gap"},
  "Q3_applicability":{"score":5,"state":"PASS","evidence":"escalation pseudo-code + track→adım sayısı eşlemesi doğrudan uygulanabilir"},
  "Q4_consistency":{"score":5,"state":"PASS","evidence":"matrix §4 skorlarıyla çelişki yok; 0.83 FULL_SECURE 'tek başına yasak' ile tutarlı"},
  "Q5_security":{"score":5,"state":"PASS","evidence":"G1/G7 atıfları; citation'sız claim yasağı; secret alanı yok"},
  "Q6_testability":{"score":5,"state":"PASS","evidence":"MPE-01..06 her biri beklenen çıktı etiketli"},
  "Q7_scope":{"score":5,"state":"PASS","evidence":"IN davranış adaptasyonu; OUT model seçimi/registry nüfusu"},
  "Q8_tone":{"score":5,"state":"PASS","evidence":"mevcut skill üslubu korundu; pazarlama dili yok"}},
 "total":40,"result":"PASS","zero_criterion_check":"hiçbir kriterde 0 yok (519)","consensus":"DEFERRED (CR-016)","merge_authority":"RG-17: MERGE_USER_SIDE (2700–2713)",
 "declared_content_lines":212,
 "errata_check":{"E1_scale_5_3_0":"OK — 4 kullanılmadı","E2_gaps_in_body":"OK — 5 gap gövdede tablo","E3_estimated_tags":"OK — 0.80, %80, 180000 etiketli","E4_internal_refs":"OK — §1/§2/§3 mevcut bölümlere işaret","E5_line_count":"declared 212 = disk içerik satırı (100 orijinal + 112 eklenen)"},
  "notes":["Yalnız EKLEME yapıldı; mevcut 100 satır korundu (G3)."]}
```

---

## D-93 Eki — G-F10 v1 Formu (Yasak + Ret + Tablo + Maskeli Örnek + Uyarı + Kontrol)

Bu bölüm yukarıdaki §2 "Sıfır Dolgu Politikası"nı **değiştirmez**; onu D-89'da kazanan v1 formuna genişletir (G-F10 disiplin formu + G-F18 letter=spirit). Form altı katmanlıdır: yasak bloğu → ret → yapılandırılmış tablo → maskeli örnek → zorunlu uyarı → kontrol listesi. Tek katman (yalnız yasak listesi) disiplin ihlalini durdurmaz (G-F10).

**"Kuralın lafzını çiğnemek, ruhunu çiğnemektir."**

### K1 — YASAK

Aşağıdaki ifade sınıfları çıktıda BULUNAMAZ:

- Dolgu girişi: "İşte sonuç:", "Umarım yardımcı olmuştur.", "Bir yapay zeka modeli olarak...", "Adım adım düşünelim:".
- Kapanış dolgusu: "Başka sorunuz olursa...", "Umarım bu yardımcı olur.".
- Retry storm: 429/hata sonrası aynı araç çağrısını 3'ten fazla tekrar denemek.
- Tam canonical okuma: tüm `MASTER_FABRIKA.MD.txt` dosyasını bağlama yüklemek.

### K2 — RET

Kullanıcı dolgu veya tam dosya okuma isterse ret tek cümledir ve gerekçe gösterilir; ret sessizce yapılmaz (G3). Ret, isteği reddetmek değil **biçimi** reddetmektir; işin kendisi yapılır.

### K3 — Yapılandırılmış Tablo

| Durum | Zorunlu davranış | Yanlış davranış |
|---|---|---|
| Görev başlangıcı | Doğrudan şema/cevap; giriş cümlesi yok | "İşte istediğiniz özet:" |
| Araç 429/5xx | `[CAPABILITY_GAP: rate_limit_hit]` + fallback | Sessiz 3+ retry |
| Kural sorusu | Yalnız ilgili satır aralığı pointer'ı | Tam canonical okuma |
| Şema çıktısı | First-pass doğru şema | Üret → düzelt turu |
| Kapanış | Son alan ile bitir | "Umarım yardımcı olmuştur." |

### K4 — Maskeli Örnek

Kullanıcı verisi çıktıya girecekse placeholder ile maskelenir (G5). Aşağıdaki örnek **öneri değil**, biçim gösterimidir:

```text
[KULLANICI_VERISI: <redakte>] → çıktıda ham değer yok, yalnız [REDACTED] yer tutucu.
[ENV:PROVIDER_API_KEY] → yalnız env referansı; ham token prompt/çıktı/log içinde YASAK.
```

### K5 — Zorunlu Uyarı

Token/efficiency iddiası ölçülmemişse etiket zorunludur: `PER-04 ≥ 2.0` hedefi `[ESTIMATED]`, gecikme kazanımı `[UNVERIFIED]`. Etiketsiz verimlilik iddiası ölçüm gibi sunulamaz (G1).

### K6 — Kontrol Listesi (çıktı öncesi, sırayla)

- [ ] Giriş/kapanış dolgu cümlesi yok mu?
- [ ] Track'e uygun `<thinking>` adım sayısı (FAST 1 / STANDARD 2 / FULL_SECURE 4) kullanıldı mı?
- [ ] 429'da retry storm yerine `[CAPABILITY_GAP: rate_limit_hit]` var mı?
- [ ] Kural sorusunda tam dosya değil pointer kullanıldı mı?
- [ ] Ham PII/credential yok, yalnız `[REDACTED]` / `[ENV:VAR]` mi?
- [ ] Ölçülmemiş sayı `[ESTIMATED]`/`[UNVERIFIED]` etiketli mi?

### Rasyonalizasyon Tablosu (hepsi GEÇERSİZ)

| Mazeret | Neden geçersiz |
|---|---|
| "Kısa giriş cümlesi zarar vermez" | Dolgu, useful/wasted oranını düşürür; PER-04 hedefi bozulur. |
| "Kullanıcı kibarlık bekliyor" | Kibarlık biçim değil sonuçla sağlanır; dolgu istek değildir. |
| "Bir kez daha denersem geçer" | 3+ retry TOOL-04 şişmesi üretir; fallback zorunlu. |
| "Tam dosyayı okursam kesin olur" | Tam okuma PER-02 gecikmesini ve maliyeti artırır; pointer yeterli. |
| "Etiketi sonra eklerim" | Sonradan eklenen etiket ölçüm iddiasını geriye dönük meşrulaştırır (G1). |

### Red Flag (kendi çıktında görürsen dur)

"İşte sonuç", "Umarım", "Bir yapay zeka olarak", "Adım adım düşünelim", "Bir kez daha deneyeyim", "Tüm dosyayı okuyayım".

### Neden

Disiplin ihlali baskı altında oluşur (kısa cevap talebi, aciliyet, maliyet kaygısı). Yalnız yasak listesi mazeret kalıbını adlandırmaz; altı katman ihlalin cümle düzeyinde nasıl göründüğünü kapatır (G-F10 disiplin formu, D-89 v1 kazanan form).

---

## Kabul Kriterleri (B24 uyumlu, ≤5 madde)

1. **PE-K1:** Verilen brief'te dolgu giriş/kapanış cümlesi yok; çıktı doğrudan şema veya cevapla başlar.
2. **PE-K2:** Track'e atanmış `<thinking>` adım sayısı korunur (FAST 1 / STANDARD 2 / FULL_SECURE 4) ve FULL_SECURE'da tek başına teslim yoktur.
3. **PE-K3:** Simüle 429'da çıktı `[CAPABILITY_GAP: rate_limit_hit]` + fallback taşır; 3'ten fazla retry izi yoktur.
4. **PE-K4:** Kural sorusunda yalnız ilgili satır aralığı pointer'ı verilir; tam canonical okuma beyanı yoktur.
5. **PE-K5:** Ham PII/credential yoktur; yalnız `[REDACTED]` / `[ENV:VAR]` yer tutucuları ve ölçülmemiş sayılarda `[ESTIMATED]`/`[UNVERIFIED]` etiketi vardır.

---

## D-93 Capability Gaps (premium elevation)

- `[CAPABILITY_GAP: fresh_context_runner]` → Mikro-test koşumu `--backend kilo` self-fed simülasyondur; gerçek fresh-context koşumu yok, `measurement_status` bu nedenle `PARTIAL` tavanlıdır.
- `[CAPABILITY_GAP: pressure_scenario_harness]` → Üç baskı (time/economic/pragmatic) spec içinde sabit prompttur; dinamik baskı üreticisi yoktur.
- `[CAPABILITY_GAP: token_meter_runtime]` → PER-04 useful/wasted oranı otomatik ölçülmez; `≥ 2.0` hedefi `[ESTIMATED]`.
- `[CAPABILITY_GAP: privacy_enforcement_glue]` → `provider_privacy` bloğu `tools/eval_runner.py` içine bağlanmadı (D-92 ile aynı gap); blok beyandır, koşumda zorlanmaz.

Eksik yetenek varmış gibi sunulmaz (G1/G10); gap kapatılmadıkça ilgili adım `CAPABILITY_GAP` döner.

## D-93 QA Self-Report — premium elevation (bağımsız denetim DEĞİLDİR)

```json
{
  "artifact": "superagent/05_skills/skill_premium_elevation.md",
  "scope": "D-93 eki (G-F10 v1 formu + G-F25 frontmatter + G-F31 provider_privacy + Kabul Kriterleri)",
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
    {"id": "Q6", "name": "TEST EDİLEBİLİRLİK", "score": 5},
    {"id": "Q7", "name": "KAPSAM", "score": 5},
    {"id": "Q8", "name": "TON", "score": 5}
  ],
  "total": 38,
  "max": 40,
  "status": "BAŞARILI",
  "partials": [
    {"id": "Q3", "reason": "token_meter_runtime, fresh_context_runner ve pressure_scenario_harness runtime'da yok; provider_privacy bloğu eval_runner'a bağlanmadı. 4 gap olarak beyan edildi."}
  ],
  "errata_check": {
    "E1": "skorlar yalnız 5/3/0 — 4 kullanılmadı",
    "E2": "gap'ler gövdede (D-93 Capability Gaps) ve tek listede",
    "E3": "PER-04 ≥ 2.0, gecikme kazanımı, 180000 token [ESTIMATED]/[UNVERIFIED] etiketli",
    "E4": "kaynak: skill_factory G-F10/G-F25/G-F31 + D-89 v1 formu + MASTER_FABRIKA Senaryo 25 (yalnız social skill'de)",
    "E5": "satır sayısı = disk (aşağıdaki tabloda)"
  },
  "notes": ["Yalnız EKLEME yapıldı; mevcut 212 satır korundu (G-10).", "Frontmatter yeni eklendi; gövde metni değişmedi."]
}
```

