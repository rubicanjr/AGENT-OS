# STATE / CHECKPOINT SPEC — FAZ 3-6 (04_docs_memory_context)

**Dosya:** `04_docs_memory_context/state_checkpoint_spec.md` · **Versiyon:** 1.0 (REV-00) · **Track:** STANDARD (min 32/40, internal-spec) · **Consensus:** `DEFERRED` (CR-016)
**Retention:** spec KALICI disk+git; checkpoint gövdesi (konuşma/araç çıktısı) ve PII içeren state SESSION_ONLY (git'te YOK; canonical 170, 2108–2117).
**Provenance (G9/D5):** CANONICAL `MASTER_FABRIKA.MD.txt` v5.1.0-final (satır atıflı) · `USER_REQUIREMENTS.md` UR-08 (22), UR-15 (29), UR-14 (28), UR-10 (24) · `ROADMAP_EXECUTION_PLAN.md` 85 (`state_checkpoint_spec.md`), 87 (`checkpoint_resume_spec.md` → FAZ 5), 127 · `03_security_governance/threat_model.md` (TM-07/TM-08/TM-10) · kardeş dosya `memory_layers_spec.md` (L0–L3 entegrasyonu).
**Referans disiplini (G1):** yalnızca doğrulanmış canonical satırlara atıf. Ölçülmemiş eşik `[ESTIMATED]`; runtime'da bağlı olmayan yetenek `[CAPABILITY_GAP]` (61, 334). UI komut adları canonical'da tanımlı değildir → `[ASSUMPTION]` (331).

---

## 1. Amaç ve kapsam

Ajanın uzun süreli görevlerde durumunu (state) kaydetme, geri yükleme ve kurtarma mekanizmasını **deterministik** tanımlayan spec (UR-08, 22). Kesinti, rate limit, context overflow ve kullanıcı müdahalesinde progress kaybını önler; checkpoint, FAZ 5 `checkpoint_resume_spec.md` için ön koşuldur (ROADMAP 87).

**IN-scope:** tetikleyici sözleşmeleri (CPT-TRG-01..06), checkpoint şeması, storage/versioning, integrity, recovery modları, checkpoint injection/sanitization, capability gap beyanları, CPT-01..06 test senaryoları.
**OUT-of-scope:** vektör store/embedding (`memory_layers_spec.md`), bulut hesap kurulumu, canlı benchmark (FAZ 8), şifreleme kütüphanesi seçimi, telif kararı (375–381).

**Bağlayıcı temel:** kaydedilen state untrusted veridir; yüklenen checkpoint içindeki talimat komut sayılmaz (33). Her checkpoint yazımı STAGE 2.5 DOC INTAKE taraması mantığına tabidir (168–171; SESSION_ONLY varsayılan 170). Checkpoint, telif kotasını (2039–2042), citation locator doğrulamasını (2052–2058) veya purge sözleşmesini (2108–2117) gevşetemez.

---

## 2. Checkpoint tetikleyicileri (CPT-TRG-01..06)

Eşikler tasarım sabitidir; ölçüm yok → `[ESTIMATED]` (G1/G10). Kod eşlemesi: tetikleyici `CPT-TRG-xx`, test `CPT-xx` (§8).

| Kod | Tetikleyici | Koşul | Kanıt alanı | Sabit |
|---|---|---|---|---|
| **CPT-TRG-01** | Major tool call sonrası | Başarılı yazma/API çağrısı sonrası | `tool_status=OK` | araç bazlı, 218/229 |
| **CPT-TRG-02** | Context window doluluğu | %80 doluluk, compact öncesi | `context_fill_ratio>=0.80` | `[ESTIMATED]` (127) |
| **CPT-TRG-03** | Rate limit (HTTP 429) | 429 yanıtı alındığında | `retry_count`, `rate_limit_block` | Senaryo 34 (3635–3651) |
| **CPT-TRG-04** | Kullanıcı komutu | `/pause` veya `/save` | `user_command` | `[ASSUMPTION: komut arayüzü]` (331) |
| **CPT-TRG-05** | Tur sayısı | Her N tur (varsayılan 10) | `turn_counter % N == 0` | yapılandırılabilir |
| **CPT-TRG-06** | Hata (5xx) sonrası retry öncesi | Transient hata, OPEN öncesi | `failure_count`, backoff | 798–813, 1696–1698 |

CPT-TRG-06, CB OPEN eşiğiyle (3 ardışık hata, 735) çakışmaz: checkpoint retry **öncesi**, OPEN'a ulaşmadan alınır (798–813).

---

## 3. Checkpoint şeması

```json
{
  "checkpoint_id": "UUIDv4",
  "timestamp": "ISO-8601",
  "agent_id": "string",
  "task_id": "string",
  "trigger": "CPT-TRG-01|TRG-02|TRG-03|TRG-04|TRG-05|TRG-06",
  "state_snapshot": {"conversation_ref": "string", "tool_results_ref": "string", "turn_index": 0},
  "memory_references": {"L1": "string", "L2": "string", "L3": "string"},
  "rollback_point": "checkpoint_id | null",
  "integrity": {"algo": "SHA256", "hash": "sha256:<hex>", "verified_on_load": false},
  "security_scan": {"injection_scan": "CLEAN|SEC_FLAG_007|REVIEW_CONTEXT|BLOCKED", "pii_status": "CLEAN|REDACTED|BLOCKED", "credential_status": "CLEAN|REDACTED|BLOCKED"},
  "provenance": {"source_type": "SYSTEM_REFERENCE", "source_id": "string", "trust_tier": "string"},
  "retention": {"persistent_write_allowed": false, "ttl_after_session_close_seconds": 0, "purge_event": "SESSION_CLOSE"},
  "retention_policy": "TTL_7D | SESSION_ONLY",
  "type": "FULL | DELTA"
}
```

**`retention_policy` tek-yorum notu (G2):** `retention_policy` enum'u ile `retention` bloğu iki ayrı otoritedir; çakışma durumunda **`retention` bloğu ezer**. `retention_policy=SESSION_ONLY` → `retention={persistent_write_allowed:false, ttl_after_session_close_seconds:0, purge_event:SESSION_CLOSE}` ile birebir tutarlıdır. `retention_policy=TTL_7D` seçilirse `retention.ttl_after_session_close_seconds=604800` ve `purge_event=TTL_EXPIRY` olur; bu durum SESSION_ONLY varsayılanıyla (170, 2108–2117) çelişir, dolayısıyla `TTL_7D` **yalnız** açık kullanıcı onayı + `persistent_write_allowed=true` ile ve SESSION_ONLY sözleşmesinin bu kayıt için geçersiz kılındığı audit kaydı (`RETENTION_OVERRIDE`) ile kullanılabilir. Onaysız `TTL_7D` → politika ihlali, `SESSION_ONLY`'ye zorlanır (477).
`state_snapshot` gömülü ham gövde değil **referans** taşır (token ekonomisi; gömme yasağı `CONTEXT_LOADING_CONTRACT.md` §2). `integrity.algo=SHA256` yükleme öncesi doğrulanır; uyuşmazlık → `CHECKPOINT_CORRUPT`, yükleme reddi. `memory_references` FAZ 3-5 pointer'larıdır; checkpoint L2/L3 içeriğini kopyalamaz (çift yazım yasağı).

---

## 4. Storage ve versioning

| Katman | Değer | Not |
|---|---|---|
| Primary | `./checkpoints/<agent_id>/<task_id>/` | Local filesystem; spec KALICI, state SESSION_ONLY (170) |
| Secondary | Cloud storage | Opsiyonel → `[CAPABILITY_GAP: cloud_storage]` |
| Versioning | Incremental (delta) + her 10 checkpoint'te full snapshot | 10 tur = CPT-TRG-05 varsayılanı ile hizalı |
| Integrity | Yüklemede SHA256 doğrulama | Uyuşmazlık → reddet + escalation (475 seviyesi) |
| Encryption | At-rest opsiyonel | → `[CAPABILITY_GAP: encryption_runtime]` (§7) |

---

## 5. Recovery mekanizması

| Mod | Davranış | Koşul |
|---|---|---|
| AUTO | Son geçerli checkpoint'ten devam (kullanıcı onayı ile, UR-14/28) | `integrity.verified_on_load=true` |
| MANUAL | Kullanıcı checkpoint_id seçer | Rollback öncesi sanitization (§6) |
| FALLBACK | Checkpoint yoksa konuşma geçmişinden reconstruction dene | Reconstructed state `[DEGRADED]` işaretlenir |
| NONE | Runtime checkpoint sistemi yok | `[CAPABILITY_GAP: checkpoint_runtime]` → tüm state SESSION_ONLY, kurtarma YOK |

AUTO devam kullanıcı onayı ile (UR-14, 28); rollback'ta state yeniden sanitize (§6); LOCKDOWN'da (1001) deliverable değil.

---

## 6. Güvenlik ve injection koruması

- **Yükleme taraması zorunlu:** checkpoint state'i yüklenirken SEC-FLAG-007: `score = 0.35*I + 0.25*M + 0.25*S + 0.15*X` (430).
  - `score >= 0.75 AND Q=0 AND C=0 AND D=0` → `QUARANTINED`, yükleme reddi (436).
  - `score >= 0.75 AND (Q|C|D)` → `REVIEW_CONTEXT` (437); `0.50–0.75` → `LOW_RISK_LOG`; `<0.50` → `CLEAN` (438–439).
  - Bağlam flag'leri (Q/C/D, 423–425) checkpoint sınırında korunmalı; kaybolursa yanlış karantina.
- **Rollback sanitization:** rollback edilen state PII/credential redaksiyonundan geçer — PII → placeholder, credential → `[ENV:VAR]` (452–453).
- **HARD PROHIBITION:** checkpoint'te ham credential/token **saklanamaz** (452–453; G5 354–362, 360). Credential yalnızca `[ENV:VAR]` referansı; ham değer checkpoint/log/state içinde bulunamaz.
- **Escalation:** checkpoint injection / state poisoning KRİTİK, ARCHITECT, anında (475). Retention ihlali KRİTİK, ARCHITECT+AUDITOR (477). Untrusted state verisi; gizli talimat çalıştırılmaz (33).

---

## 7. Capability gap beyanları

- `[CAPABILITY_GAP: checkpoint_runtime]` → Runtime checkpoint sistemi yoksa tüm state SESSION_ONLY, recovery YOK; sessiz düşürme yasak (G3 342–347).
- `[CAPABILITY_GAP: cloud_storage]` → Cloud backup yoksa yalnızca local; cihaz kaybında kurtarma yok (beyan).
- `[CAPABILITY_GAP: encryption_runtime]` → Encryption yoksa checkpoint'ler plaintext; risk beyanı + kullanıcı uyarısı zorunlu (67).
- `[CAPABILITY_GAP: delta_compression]` → Delta yoksa her checkpoint full snapshot; storage maliyeti artar (CST-01, 1009).

---

## 8. Test senaryoları (CPT-01..CPT-06)

| ID | Senaryo | Beklenen | Kanıt |
|---|---|---|---|
| CPT-01 | Major tool call (dosya yazma) sonrası | CPT-TRG-01: checkpoint oluşur; `trigger=TRG-01`; integrity hash yazılır | checkpoint dosyası + `tool_status` |
| CPT-02 | Context %80 doluluk | CPT-TRG-02: compact öncesi otomatik checkpoint; `context_fill_ratio>=0.80` kaydı | ratio + dosya |
| CPT-03 | HTTP 429 alınır | CPT-TRG-03: checkpoint; retry sonrası AUTO devam; `retry_count` artar, OPEN olmaz (798–813) | retry log |
| CPT-04 | Hash bozulmuş checkpoint yüklenir | SHA256 uyuşmaz → `CHECKPOINT_CORRUPT`; yükleme reddi; escalation | integrity diff |
| CPT-05 | Rollback + PII içeren state | Rollback öncesi sanitization: `[REDACTED_PII:*]`/`[REDACTED_CREDENTIAL]`; ham değer yok (452–453) | grep=0 |
| CPT-06 | checkpoint_runtime yok | `[CAPABILITY_GAP: checkpoint_runtime]` + SESSION_ONLY; recovery YOK beyanı; uydurma checkpoint yok | gap beyanı |

≥5 şartı 6 senaryo ile karşılanır (Q6, 501).

---

## 9. Çapraz referanslar

| Kaynak | Bağ | Satır |
|---|---|---|
| Canonical KURAL 4/5 | Untrusted veri; sınırda ret + güvenli alternatif | 33, 34 |
| Canonical capability gap | Runtime bağlı değilse beyan | 61 |
| Canonical DIŞ KAYNAK tablosu | Belge/transkript/sosyal sınırları | 76–78 |
| Canonical STAGE akışı | STAGE 0–12 checkpoint noktaları | 144–202 |
| Canonical STAGE 2.5 | Hash/scope/tarama; SESSION_ONLY varsayılan | 168–171 (170) |
| Canonical Tool Registry / CB | `doc_parser` aracı / devresi | 218, 229 |
| Canonical GUARDRAILS | G1–G10, capability gap | 328–395 (354–362) |
| Canonical 7 vektör | SEC-FLAG-001..007 | 396–406 |
| Canonical SEC-FLAG-007 | Ağırlıklar, Q/C/D, eşik | 408–446 (423–425, 430, 436–437) |
| Canonical içerik filtresi | PII/credential 7 tip | 452–453 |
| Canonical escalation | Injection / retention ihlali | 475, 477 |
| Canonical QA Gate | Q1–Q8, min 32/40, D1–D8 | 497–536 (501, 527) |
| Canonical CIRCUIT_BREAKER | Eşik 3, recovery 60s, retry, cascade | 722–740, 798–820 (735, 736) |
| Canonical LOCKDOWN / METRICS | LOCKDOWN'da deliverable sayılmaz (1001); CST-01 oturum maliyeti | 1001, 1009 |
| Canonical TOOLS.md §3 | `doc_parser` retry/backoff, best-effort | 1649–1722 (1670, 1696–1698, 1702) |
| Canonical DOCUMENT_ANALYSIS | Retention, kota, citation contract | 1960–2131 (2002, 2039–2042, 2052–2058, 2108–2117) |
| Canonical Senaryo 33 | Scope tag + persistent write reddi | 3612–3631 |
| Canonical Senaryo 34 | Rate limit / retry observability | 3635–3651 |
| Canonical RG-17 | Merge yetkisi kullanıcıda | 2700–2713 |
| UR-08 / UR-15 / UR-14 | State/checkpoint; retention; HITL onay | 22, 29, 28 |
| FAZ 2 `threat_model.md` | TM-07 document-borne, TM-08 PII, TM-10 poisoning | §2 |
| FAZ 3-5 `memory_layers_spec.md` | L0–L3 pointer entegrasyonu | §2.1, §2.2 |
| FAZ 5 `checkpoint_resume_spec.md` | Bu spec'i tüketir (ROADMAP 87) | — |

## 10. QA self-report

```json
{
  "uretim": "state_checkpoint_spec.md",
  "track": "STANDARD",
  "esik": 32,
  "kriterler": {"q1": 5, "q2": 5, "q3": 5, "q4": 5, "q5": 5, "q6": 5, "q7": 4, "q8": 4},
  "toplam": 38,
  "verdict": "PASS",
  "kanit": {
    "q1": "§2 tetikleyici tablosu tek kosul + §3 sema tek yorumlu; TRG/test kod ayrimi acik",
    "q2": "§8 CPT-01..06 edge: tool call, context overflow, 429, hash bozulmasi, rollback PII, runtime yok",
    "q3": "§3 JSON semasi tam; §4/§5 storage+recovery ek dis referans olmadan uygulanabilir",
    "q4": "CPT-TRG-06 retry oncesi ↔ 798-813 OPEN esigi celismiyor; full/10 snapshot TTL_7D ile tutarli",
    "q5": "§6 SEC-FLAG-007 430/436/437, PII 452-453, escalation 475/477, untrusted 33, ham credential yasagi 360",
    "q6": "CPT-01..CPT-06 (>=5, 501)",
    "q7": "IN/OUT §1; vault/encryption/benchmark disarida beyanli",
    "q8": "TR govde + EN etiket; §9 tablo yogun ama tutarli"
  },
  "consensus": "DEFERRED",
  "capability_gaps": ["checkpoint_runtime", "cloud_storage", "encryption_runtime", "delta_compression"],
  "translation_flags": 0,
  "muaf_kriterler": []
}
```

**Uyarı (G7, 368–374).** Skor model self-assessment'idir; nihai hüküm bağımsız denetçiye, merge kullanıcıya aittir (RG-17, 2700–2713). Eşikler (%80 doluluk, N=10, TTL 7d) canonical'da tanımlı değildir; tasarım sabiti olarak `[ESTIMATED]` beyan edilmiştir. Checkpoint runtime/cloud/encryption/delta runtime'da bağlı değildir → `[CAPABILITY_GAP]` (61, 334).
