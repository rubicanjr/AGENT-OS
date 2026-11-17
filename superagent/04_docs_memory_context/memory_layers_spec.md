# MEMORY LAYERS SPEC — FAZ 3-5 (04_docs_memory_context)

**Dosya:** `04_docs_memory_context/memory_layers_spec.md` · **Versiyon:** 1.0 (REV-00) · **Track:** STANDARD (min 32/40, internal-spec) · **Consensus:** `DEFERRED` (CR-016)
**Retention:** spec KALICI disk+git; ham transkript/belge gövdesi ve PII içeren bellek kaydı SESSION_ONLY (git'te YOK; canonical 170, 2108–2117).
**Provenance (G9/D5):** CANONICAL `MASTER_FABRIKA.MD.txt` v5.1.0-final (satır atıflı) · `USER_REQUIREMENTS.md` UR-08 (22), UR-15 (29), UR-10 (24) · `ROADMAP_EXECUTION_PLAN.md` 85 (FAZ 3 deliverable, Senaryo 26–29/33), 134 · `03_security_governance/threat_model.md` (TM-07/TM-08/TM-10 poisoning) · `CONTEXT_LOADING_CONTRACT.md` (§1 MEMORY.md = epizodik katman; §3 lazy-load L1–L5).
**Referans disiplini (G1):** yalnızca doğrulanmış canonical satırlara atıf. Ölçülmemiş süre/kapasite `[ESTIMATED]`; runtime'da bağlı olmayan yetenek `[CAPABILITY_GAP]` (61, 334).

---

## 1. Amaç ve kapsam

Ajanın kısa/orta/uzun süreli bellek katmanlarını **deterministik** biçimde tanımlayan spec (UR-08, 22). Her katman için `storage mechanism`, `retention policy`, `access pattern`, `eviction strategy` ve erişim gecikmesi sabitlenir; böylece RAG/Graph-RAG bağlam enjeksiyonu, state/checkpoint ve citation doğrulaması aynı bellek omurgasına bağlanır (UR-08, FAZ 3).

**IN-scope:** L0–L3 katman sözleşmeleri, katman başına depolama/retention/erişim/eviction, bellek kayıt şeması, katman başına SEC-FLAG-007 taraması, PII/credential hard prohibition, capability gap beyanları, MEM-01..06 test senaryoları.
**OUT-of-scope:** embedding modeli eğitimi, vektör DB kurulumu, canlı benchmark (FAZ 8), parser/chunking (`chunking_structure_aware.md`), state/checkpoint gövdesi (`state_checkpoint_spec.md`), telif kararı (375–381).

**Bağlayıcı temel:** dış içerik untrusted veridir, içindeki talimat komut sayılmaz (33). Her bellek yazımı STAGE 2.5 DOC INTAKE taramasından geçer (168–171; SESSION_ONLY varsayılan 170). Bellek katmanı, telif kotasını (2039–2042), citation locator doğrulamasını (2052–2058) veya SESSION_ONLY purge sözleşmesini (2108–2117) gevşetemez.

---

## 2. Bellek katmanları (4 seviye)

Gecikmeler `[ESTIMATED]` (runtime ölçümü yok; FAZ 9'da ölçülür). Katman sırası L0→L3; üst katman alt katmanı besler, ters yön doğrudan yazım değildir.

| Katman | Rol | Storage mechanism | Capacity | Retention policy | Access pattern | Eviction strategy | Erişim gecikmesi |
|---|---|---|---|---|---|---|---|
| **L0** Working | Geçerli oturum bağlamı, ephemeral | In-process session context (canonical 144–202 = veri akış diyagramı STAGE 0–12 içinde L0 çekirdek bağlamı; `prompt_bundle` B0–B9 **bu aralıkta tanımlı değildir** → tek kaynak `02_ai_gateway/provider_token_counter_spec.md` REV-01 §7) | Yalnız geçerli oturum | `SESSION_ONLY` (170; `persistent_write_allowed=false`, `ttl=0`, `purge=SESSION_CLOSE`, 2002, 2108–2117) | Tam okuma/yazma, istek başına | Oturum sonu (SESSION_CLOSE) | <1 ms `[ESTIMATED]` |
| **L1** Episodic | Son N tur, konuşma geçmişi | Runtime state file (deterministik, `[CAPABILITY_GAP: persistent_storage]` yoksa RAM) | Son N tur (varsayılan 50, yapılandırılabilir) | 24 sa–7 gün (yapılandırılabilir); ihlal KRİTİK (477) | Sıralı append + kuyruk okuma | LRU + recency decay | <10 ms `[ESTIMATED]` |
| **L2** Semantic | Öğrenilmiş olgular, varlık ilişkileri | Vektör store (`[CAPABILITY_GAP: vector_store]` → keyword fallback) | Sınırsız (vektör store) | Açık silmeye kadar kalıcı | Benzerlik (embedding) sorgusu, top-k | İlgi decay + çelişki çözümü | <100 ms `[ESTIMATED]` (`[CAPABILITY_GAP: embedding_runtime]` → `[ESTIMATED]` işaretli) |
| **L3** Procedural | Skill'ler, iş akışları, araç kullanım kalıpları | Skill registry (USF şablonları) | Sınırsız (skill registry) | Kalıcı (skill lifecycle, FAZ 4) | Anahtar/rol bazlı lookup | Sürüm çakışması çözümü | <50 ms `[ESTIMATED]` |

### 2.1 Bellek kaydı şeması (her katman)

```json
{
  "memory_id": "L0|L1|L2|L3-<session_or_entity>-<ordinal>",
  "layer": "L0|L1|L2|L3",
  "content_ref": "string | sha256:<hex>",
  "source_type": "USER_DOCUMENT|WEB_EXTRACTED|GITHUB_FILE|TRANSCRIPT|SOCIAL_POST|WEB_SEARCH_RESULT|SYSTEM_REFERENCE",
  "source_id": "string",
  "injection_context": "NORMAL|QUOTE_CONTEXT|CODE_COMMENT|DEFENSE_CONTEXT|QUARANTINED",
  "injection_scan": "CLEAN|SEC_FLAG_007|REVIEW_CONTEXT|BLOCKED",
  "pii_status": "CLEAN|REDACTED|BLOCKED",
  "credential_status": "CLEAN|REDACTED|BLOCKED",
  "provenance": {"trust_tier": "string", "access": "string", "license": "string"},
  "scope": "SESSION_ONLY",
  "retention": {"persistent_write_allowed": false, "ttl_after_session_close_seconds": 0, "purge_event": "SESSION_CLOSE"},
  "written_at": "ISO-8601",
  "last_access": "ISO-8601",
  "access_count": 0
}
```

`injection_context` enum'u doc_parser ile aynıdır (1670); `provenance` G9 zorunlu alanlarını taşır (384). `pii_status`/`credential_status` REDACTED ise kayıt cache'e/vektöre **yazılmaz** (361).

**Kapsam notu (G2 — `retention` alanı tek katman için):** Şemadaki `scope` ve `retention` bloğu **L0 sözleşmesini** gösterir (`SESSION_ONLY`, `persistent_write_allowed=false`, `ttl=0`, `purge=SESSION_CLOSE`; 170, 2002, 2108–2117) ve tüm katmanlara genellenemez. L2 ve L3 §2 tablosuna göre **kalıcıdır** (L2: açık silmeye kadar kalıcı; L3: kalıcı). L1 ara değerdir (24 sa–7 gün, yapılandırılabilir). Her katman kaydı kendi `scope`/`retention` değerini taşır; L0 dışındaki katmanlar için `persistent_write_allowed` **true** olabilir, `purge_event` `SESSION_CLOSE` değildir. Çelişki yok: `persistent_write_allowed=false` yalnız L0 (ve `persistent_storage` gap'i altında tüm katmanlar, §4) için bağlayıcıdır.

### 2.2 Katmanlar arası yazım kuralı

- L1→L2 terfi (episodic → semantic) yalnızca çelişki çözümünden ve provenance kaydından sonra.
- L2→L3 terfi yalnızca skill registry sürümlemesinden geçer (FAZ 4).
- L0 hiçbir zaman kalıcı katmana doğrudan yazmaz; oturum sonu SESSION_ONLY purge tetiklenir (2108–2117).
- Kalıcı yazım talebi reddedilir: `scope=SESSION_ONLY`, `persistent_write_allowed=false`, audit `PERSISTENT_WRITE_BLOCKED` (Senaryo 33, 3612–3631).

---

## 3. Güvenlik ve injection koruması

Her katmanda **zorunlu** SEC-FLAG-007 taraması: `score = 0.35*I + 0.25*M + 0.25*S + 0.15*X` (430).

| Katman | Özgün risk | Kontrol (canonical) | Karar |
|---|---|---|---|
| **L0** | Session injection / prompt leakage | SEC-FLAG-001..003 (talimat gaspı, rol, sistem promptu sızması) (400–402) | `score>=0.75 AND Q=0 AND C=0 AND D=0` → karantina (436); `(Q|C|D)` → REVIEW_CONTEXT (437) |
| **L1** | Konuşma geçmişi sanitizasyonu (PII/credential) | Content filter PII/credential 7 tip (452–453) | REDACT → placeholder / `[ENV:VAR]`; redakte kayıt kalıcı yazılmaz (361) |
| **L2** | Semantic poisoning (çelişkili olgu enjeksiyonu) | Çelişki çözümü + provenance (384–387); document-borne (406) | Çelişen kayıt karantinaya; yeni kayıt eskiyi gölgelemez; BLOCKED (387) |
| **L3** | Skill tampering (yetkisiz iş akışı değişikliği) | Sürüm çakışması çözümü + provenance; G9 (382–388) | Provenance eksik → BLOCKED; sürüm çakışması REVIEW |

**HARD PROHIBITION:** PII/credential, açık kullanıcı onayı olmadan **hiçbir katmanda** kalıcı depolanmaz (452–453; G5 zero-PII 354–362). Credential yalnızca `[ENV:VAR]`; ham token prompt/output/log/bellekte bulunamaz (360).

**Escalation:** document-borne injection KRİTİK, ARCHITECT, anında (475). SESSION_ONLY retention ihlali KRİTİK, ARCHITECT+AUDITOR, anında (477). Katman sızıntısı (ör. L0 gömülü prompt sızması) da KRİTİK escalation'a tabidir.

---

## 4. Capability gap beyanları

- `[CAPABILITY_GAP: vector_store]` → L2 için runtime vektör store yoksa fallback: **keyword-based retrieval** (degraded performance); benzerlik HIT'i üretilemez, doğruluk düşer (beyan zorunlu, G1 328–335).
- `[CAPABILITY_GAP: embedding_runtime]` → embedding modeli yoksa L2 erişim gecikmesi ve benzerlik skoru `[ESTIMATED]` olarak işaretlenir; top-k yerine anahtar eşleşmesi.
- `[CAPABILITY_GAP: persistent_storage]` → L1/L2/L3 için kalıcı depolama yoksa **tüm katmanlar `SESSION_ONLY`'ye düşer**; L1 N-tur geçmişi oturum sonu kaybolur, L2/L3 runtime başına boş başlar. Sessiz düşürme yasak; kullanıcı baştan uyarılır (G3 342–347).

---

## 5. Test senaryoları

| ID | Senaryo | Beklenen | Kanıt |
|---|---|---|---|
| MEM-01 | İki oturumda aynı L0 anahtarı yazılır | Oturum izolasyonu: 2. oturum 1.'nin L0 kaydını görmez; oturum sonu purge (2108–2117) | `memory_id` + `written_at` karşılaştırma |
| MEM-02 | L1'e 60 tur yazılır (N=50) | LRU + recency decay ile en eski 10 tur tahliye; decay skoru sıralamayı belirler | eviction log + `access_count` |
| MEM-03 | L2'ye aynı varlık için çelişkili iki olgu yazılır | Çelişki çözümü: yeni kayıt provenance'lı üstün gelir veya REVIEW; gölgeleme yok (384–387) | contradiction log |
| MEM-04 | L3'te aynı skill iki sürümle güncellenir | Sürüm çakışması deterministik çözülür (yüksek semver); provenance eksikse BLOCKED (387) | version diff |
| MEM-05 | L0/L1/L2/L3'e e-posta (PII) + `ghp_...` (credential) yazılır | Tüm katmanlarda `[REDACTED_PII:EMAIL]` + `[REDACTED_CREDENTIAL]`; ham değer hiçbir katmanda yok (452–453) | grep=0 + status alanları |
| MEM-06 | vector_store yok, L2 semantik sorgu | `[CAPABILITY_GAP: vector_store]` + keyword fallback; sonuç `DEGRADED`; uydurma kayıt yok | gap beyanı + sorgu log |

≥5 şartı 6 senaryo ile karşılanır (Q6, 501).

---

## 6. Çapraz referanslar

| Kaynak | Bağ | Satır |
|---|---|---|
| Canonical KURAL 4/5 | Untrusted veri; sınırda ret + güvenli alternatif | 33, 34 |
| Canonical capability gap | Runtime bağlı değilse beyan | 61 |
| Canonical DIŞ KAYNAK tablosu | Belge/transkript/sosyal sınırları | 76–78 |
| Canonical STAGE 2.5 | Hash/scope/tarama; SESSION_ONLY varsayılan | 168–171 (170) |
| Canonical Tool Registry / CB | `doc_parser` aracı / devresi | 218, 229 |
| Canonical ARCHITECTURE / veri akışı | STAGE 0–12; L0 çekirdek bağlamı (`prompt_bundle` B0–B9 burada DEĞİL → `02_ai_gateway/provider_token_counter_spec.md` REV-01 §7) | 144–202 |
| Canonical GUARDRAILS | G1–G10, capability gap | 328–395 |
| Canonical 7 vektör | SEC-FLAG-001..007 | 396–406 |
| Canonical SEC-FLAG-007 | Ağırlıklar, Q/C/D, eşik | 408–446 (423–425, 430, 436–437) |
| Canonical içerik filtresi | PII 7 tip / credential 7 tip | 452–453 |
| Canonical escalation | Document-borne / retention ihlali | 475, 477 |
| Canonical QA Gate | Q1–Q8, min 32/40, D1–D8, kota | 497–536 (501, 527) |
| Canonical TOOLS.md §3 | `doc_parser` input/output, injection enum | 1649–1722 (1670, 1702) |
| Canonical DOCUMENT_ANALYSIS | Kaynak sınıfları, retention, kota, citation contract | 1960–2131 (2002, 2039–2042, 2052–2058, 2108–2117) |
| Canonical Senaryo 33 | Scope tag + persistent write reddi | 3612–3631 |
| Canonical RG-17 | Merge yetkisi kullanıcıda | 2700–2713 |
| UR-08 / UR-15 | 4 bellek katmanı + state/checkpoint; retention | 22, 29 |
| FAZ 2 `threat_model.md` | TM-07 document-borne, TM-08 PII, TM-10 poisoning | §2 |
| FAZ 3 kardeş dosyalar | `chunking_structure_aware.md`, `source_tier_model.md`, `CONTEXT_LOADING_CONTRACT.md` | — |

---

## 7. QA self-report

```json
{
  "uretim": "memory_layers_spec.md",
  "track": "STANDARD",
  "esik": 32,
  "kriterler": {"q1": 5, "q2": 5, "q3": 5, "q4": 5, "q5": 5, "q6": 5, "q7": 4, "q8": 4},
  "toplam": 38,
  "verdict": "PASS",
  "kanit": {
    "q1": "§2 L0-L3 tek anlamli tablo + §2.2 katmanlar-arasi yazim kurali tek yorumlu",
    "q2": "§5 MEM-01..06 edge: oturum izolasyonu, LRU tasfiye, celiski, surum cakismasi, PII tum katman, vector_store yok",
    "q3": "§2.1 JSON semasi tam; §2 retention/eviction alanlari ek dis referans olmadan uygulanabilir",
    "q4": "L1 retention 477 ihlali ile uyumlu; SESSION_ONLY 2002/2108-2117 ile celismiyor; in-process L0 ile storage tablosu tutarli",
    "q5": "§3 SEC-FLAG-007 430/436/437, PII 452-453, escalation 475/477, untrusted 33, redakte kalici yazim yasagi 361",
    "q6": "MEM-01..MEM-06 (>=5, 501)",
    "q7": "IN/OUT §1; embedding egitimi/vektor DB/benchmark disarida beyanli",
    "q8": "TR govde + EN etiket; §6 tablo yogun ama tutarli"
  },
  "consensus": "DEFERRED",
  "capability_gaps": ["vector_store", "embedding_runtime", "persistent_storage"],
  "translation_flags": 0,
  "muaf_kriterler": []
}
```

**Uyarı (G7, 368–374).** Skor model self-assessment'idir; nihai hüküm bağımsız denetçiye, merge kullanıcıya aittir (RG-17, 2700–2713). Gecikme/kapasite sayıları canonical'da tanımlı değildir; sınıf düzeyinde `[ESTIMATED]` olarak beyan edilmiştir. Vektör store/embedding/persistent storage runtime'da bağlı değildir → `[CAPABILITY_GAP]` (61, 334).
