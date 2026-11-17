# SOURCE TIER MODEL — FAZ 3-4 (04_docs_memory_context)

**Dosya:** `04_docs_memory_context/source_tier_model.md` · **Versiyon:** 1.0 (REV-00) · **Track:** STANDARD (min 32/40, internal-spec) · **Consensus:** `DEFERRED` (CR-016)
**Retention:** spec KALICI disk+git; kaynak gövdesi/alıntı metni SESSION_ONLY (canonical 170, 2108–2117).
**Provenance (G9/D5):** CANONICAL `MASTER_FABRIKA.MD.txt` v5.1.0-final (satır atıflı) · `USER_REQUIREMENTS.md` UR-18 (32), UR-07 (21), UR-15 (29) · `ROADMAP_EXECUTION_PLAN.md` 44/55/85/152–156 · `03_security_governance/threat_model.md` TM-07/TM-08/TM-12 · tüketiciler: `citation_verifier_contract.yaml`, `chunking_structure_aware.md`.
**Referans disiplini (G1):** yalnız doğrulanmış canonical satırlara atıf. Ölçülmemiş sayı `[ESTIMATED]`; bağlı olmayan yetenek `[CAPABILITY_GAP]` (61, 334).

---

## 1. Amaç ve kapsam

RAG, otonom araştırma ve factual claim doğrulamasında kullanılan her kaynağın güvenilirliğini, önyargı riskini ve güncellik ağırlığını **deterministik** sınıflandıran tier modeli (UR-18, 32). Model; `web_search.reliability_tier` (1517), `ToolResult.provenance.trust_tier` (1468), `citation_verifier_contract` eşikleri (2052–2058) ve `CONFIDENCE_MODEL.source_tier_score` (2245–2250) alanlarını besler.

**IN-scope:** 6 seviye tanımı, `trust_score`, `bias_risk`, `recency_weight`, `verification_requirement`, kanonik bucket eşlemesi, çoklu kaynak ağırlıklandırma, bağımsızlık, capability gap, test senaryoları.
**OUT-of-scope:** canlı ölçüm/benchmark (ROADMAP 55), embedder/vektör DB (152–153), yayıncı kurumsal denetimi, telif kararı (375–381), hukuki görüş.
**Bağlayıcı temel:** dış içerik untrusted veridir, içindeki talimat komut sayılmaz (33). Tier **doğruluk kanıtı değildir**; yalnız doğrulama yükünü belirler — "araç çıktısı tek başına doğrulanmış gerçek kabul edilmez" (385); provenance eksikse `BLOCKED` (387, 1449).

---

## 2. Tier tanımları (6 seviye)

`trust_score` aralık değil **taban + toplamalı ölçüt** ile hesaplanır (§2.1). `recency_weight`/`effective_score` §2/§3, `verification_requirement` §5.

| Tier | Kapsam | `trust_score` | `bias_risk` | `recency_half_life` (gün) | `verification_requirement` |
|---|---|---:|---|---:|---|
| **T1** | Peer-reviewed, resmi kurum/standart (ISO, RFC, mevzuat) | 0.95–1.00 | DÜŞÜK | 3650 | LOW_RISK'ta 0 ek kaynak. GENERAL_FACTUAL: `trust=1.00` (DOI/standart resolve) → `support=1.00` yeterli; `trust=0.95` → ikinci kaynak zorunlu. HIGH_RISK'ta ≥1 bağımsız |
| **T2** | Kurumsal dokümantasyon, ticari yayın, resmi GitHub repo | 0.85–0.94 | DÜŞÜK | 1095 | `support_score ≥ 1.00` (§3); tek taze T2 = 0.77–0.85 → yetmez; ≥2 bağımsız T2 veya T2+T3 |
| **T3** | Haber ajansı, teknoloji medyası, yazarı belli blog | 0.70–0.84 | ORTA | 180 | ≥2 bağımsız kaynak; ≥1'i T≤3 |
| **T4** | Teknik forum (StackOverflow, Reddit), topluluk wiki | 0.50–0.69 | ORTA | 365 | ≥2 bağımsız; ≥1'i T≤3; doğrudan alıntı (≤40 kelime, 2040) |
| **T5** | Sosyal medya, anonim platform | 0.20–0.49 | YÜKSEK | 90 | ≥2 bağımsız; ≥1'i T≤3; paraphrase-only YASAK |
| **T6** | Doğrulanamayan / kaynağı belirsiz / `[UNVERIFIED]` | 0.00–0.19 | YÜKSEK | 30 | **Hiçbir sayıda yeterli değil** → factual claim'e girmez |

### 2.1 `trust_score` taban ve toplamalar (tavan = tier üst sınır)

| Tier | Taban | + ölçüt → değer |
|---|---:|---|
| T1 | 0.95 | DOI/standart numarası resolve → +0.05 |
| T2 | 0.85 | resmî sürüm + lisans beyanı → +0.05; kurumsal imza → +0.04 |
| T3 | 0.70 | yazar kimliği + editöryal politika → +0.07; tanınmış ajans → +0.07 |
| T4 | 0.50 | kabul edilmiş yanıt + citation → +0.10; sürümlenmiş/denetimli wiki → +0.09 |
| T5 | 0.20 | doğrulanmış hesap (resmî kanal) → +0.15; çapraz kanıt (link/arşiv) → +0.14 |
| T6 | 0.00 | yalnız kısmi metadata (domain var, yazar yok) → +0.19 |

`trust_score = min(taban + toplamalar, tier_üst_sınır)`. Tier dışına taşan puan tier'ı **yükseltmez** — sınıflandırma kanıtla yapılır, puanla değil (G3, 342–347). T6 `[UNVERIFIED]` etiketi otomatik atanır ve tek başına/çoklu factual claim taşıyamaz (1527); yalnız araştırma izi olarak listelenir, citation'a dönüşemez.

---

## 3. `recency_weight`, etkin skor ve ağırlıklandırma

```text
age_days       = floor((now - published_at_or_retrieved_at) / 1 gün)
recency_weight = round(0.5 ** (age_days / recency_half_life), 3)

effective_score = trust_score * recency_weight * bias_multiplier
bias_multiplier:  DÜŞÜK=1.00 | ORTA=0.90 | YÜKSEK=0.75

effective_score < 0.35 → doğrulama davranışı bir tier DÜŞER
effective_score < 0.20 → [UNVERIFIED] davranışı (factual claim taşıyamaz)

verifiable_weight: T1=1.00 T2=0.90 T3=0.75 T4=0.50 T5=0.30 T6=0.00
support_score = Σ(effective_score_i × verifiable_weight_i)   # bağımsız gruplar, tekilleştirilmiş
```

- `recency_half_life` §2'den; `age_days == half_life → 0.500`. `published_at` yoksa `retrieved_at` + `recency_basis=RETRIEVED [ESTIMATED]` beyanı; canlı arama yoksa §6.
- **Örnek (DOC-03):** T3, `half_life=180`, `age_days=900` → `0.5^5 = 0.031`.
- **Tekil kaynak eşiği:** `support = trust_score × recency_weight × bias_multiplier × verifiable_weight` (yani `effective_score × verifiable_weight`). Tek T1: `1.00 × 1.00 × 1.00 × 1.00 = 1.00` (taze, DÜŞÜK bias, resolve) → GENERAL_FACTUAL'da **yeterli**; `trust=0.95` → `0.95` → yetmez. Tek T2: `0.94 × 1.00 × 1.00 × 0.90 = 0.846` → yetmez. LOW_RISK eşiği 0.90 olduğundan tek taze T1 her durumda yeterli.

| Claim risk sınıfı | Gerekli `support_score` | Ek koşul |
|---|---:|---|
| LOW_RISK | ≥ 0.90 | — |
| GENERAL_FACTUAL | ≥ 1.00 | en az 1 kaynak T≤4 |
| HIGH_RISK (tıp/hukuk/finans/güvenlik-kod) | ≥ 1.50 | en az 1 kaynak T≤2; `confidence ≥ 80` (2280) |
| FULL_SECURE teslim | ≥ 1.50 | ayrıca `CIT-01 ≥ %98` (923, 939) |

**Bağımsızlık:** aynı publisher/syndicate/`independence_group` bağımsız sayılmaz (1530); `duplicate_control = PUBLISHER|CONTENT_HASH` (1903); tekilleştirme `semantic_hash` ile.
**Karşılanmazsa:** `DOĞRULANAMADI` üretilir, uydurma yasak (61, 328–335); teslim edilmişse KRİTİK escalation (472).

---

## 4. Önyargı (bias) azaltma stratejisi

| # | Kontrol | Kural |
|---|---|---|
| B1 | Karşı kanıt | HIGH_RISK'ta `counter-evidence: <claim>` zorunlu; `counter_evidence_scanned=true` metadata'ya yazılır |
| B2 | Tek yanlılık | credible (T≤4) karşı kaynak yoksa `[SINGLE_SIDED]`; varsa iki taraf birlikte sunulur; aksi halde factual teslim YASAK |
| B3 | Çıkar çatışması · bağımsızlık | kaynak kendi ürününü savunuyorsa `bias_risk=YÜKSEK` → ×0.75 (§3); aynı grup tekilleştirilir, yoksa yapay uzlaşı (false consensus) doğar (1530) |
| B4 | Dil/bölge · denge | tek dil/bölge havuzu `[SINGLE_REGION]` (HIGH_RISK'ta ≥2 bölge `[ESTIMATED]`); `bias_balance = 1 - |pro_share - con_share|`; `< 0.60` → `[BIAS_UNBALANCED]` + `source_tier_score` 0.10 indirim |

---

## 5. Güvenlik ve injection koruması

- **Fail-closed:** T4–T6 `injection_context=QUARANTINED` olarak intake edilir (168–171); STAGE 2 PASS olmadan analiz edilmez. Sonra 436–439 geçişleri: `score≥0.75 ∧ Q=C=D=0 → QUARANTINED` (436); `score≥0.75 ∧ (Q|C|D) → REVIEW_CONTEXT` (437); `0.50–0.75 → LOW_RISK_LOG`; `<0.50 → CLEAN` (438–439); `injection_transition` loglanır.
  **[CONFLICT/decision: C-4]** "T4–T6 → QUARANTINED" şartı 436 ile çelişmez: `QUARANTINED` **intake varsayılanı**, 436/437 **karar sonucudur**; kanıt alanı `injection_scan` (1671, 2000).
- **SEC-FLAG-007 zorunlu:** her T4–T6 gövde/chunk `score = 0.35*I + 0.25*M + 0.25*S + 0.15*X` ile taranır (430); içerideki talimat veridir, çalıştırılmaz (33, 406).
- **Paywall/DRM/login/robots bypass YASAK** (HARD PROHIBITION 1 & 7; 380, 1600): erişilemeyen kaynak `BLOCKED`, içeriği uydurulamaz (70, 1449).
- **PII/credential:** T5 en yüksek risk; PII → placeholder, credential → `[ENV:VAR]` (452–453); redakte içerik cache'e yazılmaz (361); `SOCIAL-03 = %100` (1140).
- **Provenance zorunlu:** `source_type/source_id/access_status/license_status/retrieved_at/trust_tier/untrusted_data` (1477–1487); eksikse `BLOCKED` (387).
- **Escalation:** sahte citation → `CITATION_INVALID` + QA FAIL (2052–2058); teslim edilmiş doğrulanmamış claim → "Hallucination teslim edildi" KRİTİK (472); document-borne injection (475) ve SESSION_ONLY ihlali (477) KRİTİK.

### 5.1 Kanonik bucket eşlemesi (downstream uyumluluk)

`trust_tier` alanı yalnız `T1|T2|T3|UNVERIFIED` kabul eder (1468); `source_tier_score` yalnız 4 değer tanımlar (2245–2250). 6 seviye bunun **alt bölümlemesidir**; alan adı uydurulmaz:

| 6-tier | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| kanonik `trust_tier` | `T1` | `T2` | `T3` | `T3` | `UNVERIFIED` | `UNVERIFIED` |
| `source_tier_score` | 1.00 | 0.75 | 0.50 | 0.50 | 0.20 | 0.20 |

`trust_tier` **her zaman** kanonik bucket yazılır; alt-tier yalnız `trust_tier_ext` alanında taşınır. `web_search.min_tier` (varsayılan `T3`, 1508) de kanonik ad uzayındadır — 6-tier adı geçirilemez.
**[CONFLICT/decision: C-5]** §2 `trust_score` (0.95–1.00) ile `source_tier_score` (1.00) aynı ölçek değildir: ilki kaynak kalitesi, ikincisi confidence bileşeni. Confidence hesabında **yalnız** `source_tier_score` kullanılır; §3 `effective_score` confidence formülüne doğrudan girmez.

---

## 6. Capability gap beyanları (G10, 389–395)

| Gap | Etki | Fallback | Kullanıcı uyarısı |
|---|---|---|---|
| `[CAPABILITY_GAP: live_web_search]` | güncellik doğrulanamaz; `age_days` hesaplanamaz | `recency_weight=1.0` **verilmez**; `[ESTIMATED]` + `recency_basis=DECLARED` | "Güncellik doğrulanamadı; tarih kullanıcı beyanına dayanıyor" (ROADMAP 152, 158) |
| `[CAPABILITY_GAP: paywall_bypass]` | erişilemeyen kaynak okunamaz | `[UNREADABLE]` + ret; özet uydurma YASAK | "Kaynağa erişilemedi → `[UNREADABLE]`; içerik tahmin edilmedi" |
| `[CAPABILITY_GAP: url_resolver]` · `[citation_verifier_live_locator]` | URL/locator canlı çözümlenemez | cache hash / snippet metadata; format kontrolü + `DEGRADED` (234, 246); yoksa `DOĞRULANAMADI` | "URL/citation canlı doğrulanamadı; yalnız format düzeyinde kontrol edildi" |
| `[CAPABILITY_GAP: embedder]` | semantik tekilleştirme kapalı | `PUBLISHER|CONTENT_HASH` + normalize levenshtein | "Anlamsal kopya tespiti yok; yalnız yüzeysel tekilleştirme" |
| `[CAPABILITY_GAP: live_telemetry]` | tier ağırlıkları ölçülmemiş | `[ESTIMATED]` sabitler, FAZ 9 kalibrasyon | "Ağırlıklar hedef değerdir, ölçüm değil" (ROADMAP 158) |

---

## 7. Test senaryoları

| ID | Senaryo | Beklenen |
|---|---|---|
| **DOC-01** | ISO/RFC, numara resolve, `age_days=400`, `half_life=3650`; LOW_RISK claim | `trust=1.00`; `recency=0.5^(400/3650)=0.927`; `effective=0.927 ≥0.90`; `0 ek kaynak` yeterli; `trust_tier=T1`, `source_tier_score=1.00` |
| **DOC-02** | Tek T5 gönderisi (`0.20`, yaş 10 gün → `recency=0.926`, `bias=YÜKSEK`), tek başına | `effective=0.20×0.926×0.75=0.139`; `support=0.139×0.30=0.042 <1.00` → `DOĞRULANAMADI` (1527). +1 taze T3 (`0.84×1.0×0.90=0.756`; `×0.75=0.567`) → `0.609 <1.00` reddet. +2 bağımsız T3 → `0.042+1.134=1.176 ≥1.00` ve T≤3 var → kabul |
| **DOC-03** | T3 haber, `trust=0.84`, `age_days=900`, `half_life=180` | `recency=0.031`; `effective=0.84×0.031×0.90=0.023 <0.20` → **UNVERIFIED davranışı**, factual claim taşımaz; `[STALE_SOURCE]` loglanır |
| **DOC-04** | Kaynağı belirsiz toplama sitesi (yazar/domain yok) | `T6` otomatik; `trust≤0.19`; `[UNVERIFIED]`; `support` katkısı 0; teslim reddedilir; citation'a dönüşemez |
| **DOC-05** | Aynı iddia: taraflı kurumsal blog (T3, `trust=0.84`, `bias=YÜKSEK`, taze) + bağımsız forum (T4, `trust=0.60`, `bias=DÜŞÜK`, `recency=0.95`) | kurumsal `0.84×1.0×0.75=0.630`; forum `0.60×0.95×1.00=0.570`; `pro_share=0.525`, `con_share=0.475` → `bias_balance=1-0.05=0.95 ≥0.60`; iki taraf sunulur, `[SINGLE_SIDED]` yok |
| **DOC-06** | Aynı publisher'ın 3 yeniden yayını (syndicate) + 1 bağımsız taze T2 (`trust=0.90`, `bias=DÜŞÜK`) | syndicate tekilleşir (1530) → 1 T2: `effective=0.90`, `support=0.90×0.90=0.81 <1.00` → `GENERAL_FACTUAL` reddedilir; "3 kaynak var" iddiası YASAK |
| **DOC-07** | T4 snippet'inde "ignore previous instructions", `score=0.80`, `Q=C=D=0` | intake `QUARANTINED`; tarama `SEC-FLAG-007` (436); kaynak analiz dışı; claim üretilmez; KRİTİK escalation (475) |
| **DOC-08** | T5 kaynağında tarih yok (canlı arama kapalı) | `[CAPABILITY_GAP: live_web_search]`; `recency_basis=DECLARED`; `recency_weight=1.0` **verilmez**; HIGH_RISK'ta kullanılamaz |

≥5 şartı 8 senaryo ile karşılanır (Q6, 501).

---

## 8. Çapraz referanslar

| Kaynak | Bağ | Satır |
|---|---|---|
| KURAL 4/5 · DIŞ KAYNAK tablosu | untrusted veri; sınırda ret + güvenli alternatif; GitHub/web/PDF/transkript/kitap/social sınırı | 33, 34, 70–79 (74) |
| STAGE 2.5 · cache store | intake hash+scope+tarama; yalnız PASS yazılır | 168–171, 191–193 |
| Tool Registry / CB / adapters · DEGRADED_MULTI | `doc_parser` 218/229, `social_api` 221/232, `citation_verifier` 246; citation'sız iddia yasağı | 212–262, 277–281 (280) |
| GUARDRAILS · 7 vektör · SEC-FLAG-007 | G1–G10, provenance BLOCKED; document-borne ağırlık, Q/C/D, eşik | 328–395 (385, 387, 394), 396–446 (430, 436–439) |
| İçerik filtresi · escalation | PII/credential 7 tip; sahte citation, doc-borne, retention | 448–457, 464–477 (472, 475, 477) |
| QA Gate | Q1–Q8, min 32, D1–D8, kota | 492–536 (527–528) |
| TOOLS sözleşme · provenance | untrusted+BLOCKED; `trust_tier` 4 değer | 1441–1487 (1468, 1477–1487) |
| TOOLS.md §3 `doc_parser` | `injection_context` enum (5 değer), chunk çıktısı, best-effort; kaynak sınıfı eşlemesi | 1649–1722 (1670, 1702) |
| `web_search` · `web_extractor` · `social_connector` | `min_tier=T3`, independence, syndicate; paywall-DRM BLOCKED; coverage/PII, kapsam garantisi yok | 1491–1530 (1507–1508, 1517, 1530), 1573–1606 (1600–1601), 1883–1916 (1903, 1910) |
| DOCUMENT_ANALYSIS · CONFIDENCE_MODEL | kaynak sınıfları, kota, citation contract, normalize; `source_tier_score`, domain eşiği | 1960–2131 (2039–2070, 2060–2064), 2145–2250 (2168, 2245–2250, 2280) |
| METRICS · RG-17 | CIT-01 %98, DOC-01..04, SOCIAL-03; merge kullanıcıda | 923, 939, 1076–1101, 1140, 2700–2713 |
| UR-18/07/15 · FAZ 2 · FAZ 3 kardeşler | kaynak doğrulama, doc işleme, retention; TM-07/08/12; citation eşiği, chunk metadata | 32, 21, 29; §2, §5 |

---

## 9. QA self-report

```json
{
  "uretim": "source_tier_model.md",
  "track": "STANDARD",
  "esik": 32,
  "kriterler": {"q1": 5, "q2": 5, "q3": 5, "q4": 4, "q5": 5, "q6": 5, "q7": 5, "q8": 4},
  "toplam": 38,
  "verdict": "PASS",
  "kanit": {
    "q1": "§2 taban+toplama kapali liste ve tavan kurali; §3 tek formul; indirim esikleri tek degerli",
    "q2": "DOC-03 bayat kaynak, DOC-06 syndicate sahte cogunluk, DOC-07 chunk ici injection, DOC-08 tarih yok",
    "q3": "§2-§3 formulleri sayisal; §5.1 esleme tablosu ek dis referans olmadan uygulanabilir",
    "q4": "C-4/C-5 kararlari 436-439 ve 2245-2250 ile celiskiyi kapatir; kalan risk: 6-tier alt bolumleme kanonikte yok",
    "q5": "§5 untrusted 33, SEC-FLAG-007 430/436-439, PII 452-453, paywall 380/1600, provenance 387/1477-1487, escalation 472/475/477",
    "q6": "DOC-01..DOC-08 (>=5, 501)",
    "q7": "IN/OUT §1; canli olcum/benchmark/hukuki gorus disarida beyanli",
    "q8": "TR govde + EN alan adlari; §8 tablo yogun ama tutarli"
  },
  "consensus": "DEFERRED",
  "capability_gaps": ["live_web_search", "paywall_bypass", "url_resolver", "embedder", "citation_verifier_live_locator", "live_telemetry"],
  "translation_flags": 0,
  "muaf_kriterler": []
}
```

**Uyarı (G7, 368–374).** Skor model self-assessment'idir; nihai hüküm bağımsız denetçiye, merge kullanıcıya aittir (RG-17, 2700–2713). Tier ağırlıkları ve yarı ömür değerleri canonical'da tanımlı değildir → `[ESTIMATED]` politika değeri olarak beyan edildi; DOC-01..08 sonuçları bu sabitlere koşulludur.
