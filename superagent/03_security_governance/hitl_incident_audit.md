# HITL & INCIDENT AUDIT — FAZ2-6 (03_security_governance)

**Dosya:** `03_security_governance/hitl_incident_audit.md` · **Versiyon:** 1.1 (REV-01, kör-QA onarımı) · **Track:** FULL_SECURE (min 36/40 internal-spec; bu doküman 8 kriter × 10 = 80 üzerinden raporlanır, min 72/80) · **Consensus:** `DEFERRED` (KALEM-2j sonrası toplu teyit) · **Retention:** spec KALICI disk+git; ham olay kanıtı/transkript/PII `SESSION_ONLY` (git'te YOK).
**Provenance:** CANONICAL satır atıflı (`MASTER_FABRIKA.MD.txt`) + USER_REQUIREMENT (UR-11, UR-14, UR-16) + `threat_model.md` (TM-01..TM-15) + `ROADMAP_EXECUTION_PLAN.md` §2. Ölçülmeyen süreler `[ESTIMATED]`; runtime'da karşılığı olmayan kontrol `[CAPABILITY_GAP]` (G1/G10, 328–394). **Model self-assessment (G7, 368–373); nihai hüküm bağımsız denetçiye aittir.**
**REV-01 onarım kapsamı:** 7 kör-QA bulgusu (QA exhaustion seviyesi, detection rate seviyesi, drift sahibi, HA-T05 retraction/TM eşlemesi, alerting 1333–1368 tam kapsamı, HITL motoru–onay kapısı ayrımı, incident provenance 5 alanı).

---

## 1. Amaç ve kapsam

Fabrikada tespit edilen her güvenlik/kalite olayının **HITL (Human-in-the-Loop)** denetim prosedürünü tek bir sözleşmede tanımlar: sınıflandırma → tespit → loglama → escalation → müdahale → doğrulama → kapatma. Amaç, G7 (QA immutable, 368–373) ve G3 (sessiz düşürme yok, 342–346) ile uyumlu biçimde olayın **kanıtlı** ve **kapatılabilir** olmasıdır.

- **HITL tanımı ve iki katman:** (a) **HITL onay kapısı** — canonical'da **DOĞRULANMIŞTIR**: UR-11 "HITL onay kapısı" (USER_REQUIREMENTS satır 25) ve UR-14 "zorunlu insan onay kapısı (DUR listesi)" (satır 28). (b) **HITL motoru** — otomatik onay akışı/bilet entegrasyonu canonical'da tanımlı değildir → §8 `[CAPABILITY_GAP: hitl_runtime]`. Bu runtime'da insan = `USER`; merge/teslim yetkisi RG-17 uyarınca kullanıcıdadır (ROADMAP:195, :6).
- **IN-SCOPE:** güvenlik olayları (injection, PII/credential, LOCKDOWN), kalite olayları (hallucination, QA exhaustion, RELEASE_GATE), operasyonel olaylar (circuit breaker, drift, cache, tool failure).
- **OUT-OF-SCOPE:** canlı sistem müdahalesi, gerçek kişi hedefli aksiyon, gerçek PII işleme, otomatik bilet açma entegrasyonu (runtime yok).
- **Değişmez kural:** Olay kaydı olmadan "kapandı" beyanı verilemez. Kanıtsız kapatma = G9 ihlali (382–388).

---

## 2. Olay sınıflandırması

Canonical escalation tablosu (464–477) ve alerting kuralları (1333–1368) esastır; her iki blok **tam** alınmıştır. Aşağıdaki tablo **kanonik** seviyeyi gösterir; talep edilen gruplamayla çelişen 3 kalem §2.1'de açıkça işaretlenmiştir.

| Seviye | Tetikleyiciler | Canonical kanıt | Escalation hedefi | İlk tepki süresi |
|---|---|---|---|---|
| **KRİTİK** | Injection tespiti (SEC-FLAG-001..007); PII/Credential/token sızıntısı; Cascade / `FS-4 LOCKDOWN`; RELEASE_GATE FAIL; document-borne injection teslimata sızdı; SESSION_ONLY retention ihlali; teslim edilmiş/tespit edilmeyen hallucination; **detection rate < %90**; **DOC-01/DOC-03 %100 altında** | 468, 469, 474, 476, 475, 477, 472, 1335–1344 | ARCHITECT (+AUDITOR: 469, 472, 474, 476, 477) | **Anında** (468–477, 1335) |
| **YÜKSEK** | Circuit breaker OPEN; **QA 3 döngü başarısız (QA EXHAUSTION)**; hallucination rate > %5; first-pass yield < %60; degraded rate > %10; GH-01 <%95; SCRAPE-01 <%95; TRANSCRIPT-01 <%95; TRANSCRIPT-02 >%20; SOCIAL-01 <%95 | 471, 470, 1346–1356 | ENGINEER (471, 1346); ARCHITECT (470) | **1 saat** (471, 1346) / **oturum içinde** (470) |
| **ORTA** | Model drift (`DRIFT-01 > 1.000`); "bilmiyorum" oranı anormalliği (`ZH-07`); cache hit <%10; token efficiency <1.5; TRUST-01 <70 veya 3 haftalık düşüş; TRUST-01/DRIFT-01 veri eksik → N/A; TOOL-04 >%15; TOOL-05 >%5; golden-set stale >90 gün | 473, 1358–1368, 953, 983, 1252–1253 | ENGINEER | **24 saat** (473, 1358) |

### 2.1 Talep edilen gruplama ile kanonik seviye farkları (G3 — sessiz düşürme yok)

| Kalem | Talep edilen | Kanonik | Çözüm |
|---|---|---|---|
| Teslim edilmiş hallucination | YÜKSEK | **KRİTİK**, "Anında", ARCHITECT+AUDITOR (472; 1337) | Kanonik (daha sıkı) uygulanır. HA-T05 bunu doğrular. |
| QA exhaustion (3 döngü) | KRİTİK | **YÜKSEK**, ARCHITECT, "oturum içinde" (470) | Kanonik uygulanır; LOCKDOWN/RELEASE_GATE ile birleşirse KRİTİK'e yükselir (474, 476). |
| Model drift | YÜKSEK | **ORTA**, ENGINEER, 24 saat (473; 1362) | Kanonik uygulanır; 3 haftalık düşüş ≥5 puan ise ORTA kalır, artan trend YÜKSEK'e elle yükseltilir. |

Yükseltme kuralı: Bir olay iki seviyeye birden uyuyorsa **en yüksek seviye** geçerlidir (ör. drift + RELEASE_GATE FAIL → KRİTİK, 476). Bu kural §2 tablosu ile §2.1 arasında çelişki bırakmaz: QA exhaustion tabloda ve §2.1'de YÜKSEK, detection rate tabloda KRİTİK'tir.

---

## 3. HITL prosedürü

### 3.1 Ortak 6 adım (her seviyede zorunlu)

| # | Adım | Sorumlu | Zorunlu alanlar | Süre sınırı |
|---|---|---|---|---|
| 1 | **Tespit** | Dedektör/otomasyon | `detection_source`, `affected_stage`, `affected_service`, ham sinyal | KRİTİK ≤5 dk `[ESTIMATED]`; YÜKSEK ≤15 dk `[ESTIMATED]`; ORTA ≤1 saat `[ESTIMATED]` |
| 2 | **Loglama** | ENGINEER | `incident_id`, `timestamp`, `severity`, escalation satırı (481–483 formatı), `provenance` | Tespitle aynı işlemde (atomik); gecikme yasak |
| 3 | **Escalation** | Tespit eden | `escalation_target`, gerekçe, ilk kanıt referansı | KRİTİK anında; YÜKSEK 1 saat (471, 1346) / QA döngüsü oturum içinde (470); ORTA 24 saat (473) |
| 4 | **Müdahale** | Hedef rol | `immediate_action` (karantina/redact/BEST-EFFORT/durdur), kapsam | KRİTİK ≤15 dk `[ESTIMATED]`; YÜKSEK ≤4 saat `[ESTIMATED]`; ORTA ≤72 saat `[ESTIMATED]` |
| 5 | **Doğrulama** | AUDITOR (KRİTİK), hedef rol (diğer) | `verification` + bağımsız kanıt (grep/log/test ID) | KRİTİK ≤1 saat `[ESTIMATED]`; YÜKSEK ≤24 saat `[ESTIMATED]`; ORTA ≤7 gün `[ESTIMATED]` |
| 6 | **Kapatma** | ARCHITECT (KRİTİK, QA exhaustion), ENGINEER (diğer YÜKSEK/ORTA) | `root_cause`, `resolution`, `closure_timestamp`, açık bulgu ID'si | KRİTİK ≤24 saat `[ESTIMATED]`; YÜKSEK ≤72 saat `[ESTIMATED]`; ORTA ≤14 gün `[ESTIMATED]` |

Adım atlanamaz; 5. adım kanıtı yoksa 6. adım **yasak**. Süre aşımı yeni bir YÜKSEK olay üretir (yeniden escalation).

### 3.2 KRİTİK olay akışı

1. **Tespit/karantina:** Injection → SEC-FLAG-001..007 karantina (396–446); PII/Credential → REDACT (448–457, G5 354–362); LOCKDOWN → üretim DURUR (282, 822–829).
2. **Loglama:** SEC-FLAG-007 için zorunlu format (445): `[TS] SEC-FLAG-007: document-borne. Session:[ID]. Score:[X.XX]. Context:[...]`. Ham secret/PII loglanamaz (G5).
3. **Escalation:** `🚨 ESCALATION: [SEV-1] | [konu] | [detay] | Yönlendirme: ARCHITECT` (481–483). PII/Credential ve LOCKDOWN'da `+ AUDITOR` (469, 474).
4. **Müdahale:** Etkilenen çıktı teslim edilmez; cache'e yazılmaz (STAGE 6, 191–193; REDACTED politikası 315–317). LOCKDOWN'da istek **deliverable sayılmaz** (1001).
5. **Doğrulama:** AUDITOR bağımsız kanıt ister: injection için karantina logu; credential için `grep` = 0 ham token; retention ihlali için purge kanıtı (`SESSION_ONLY`: `persistent_write_allowed=false`, `ttl=0`).
6. **Kapatma:** `root_cause` + kalıcı düzeltme + açık bulgu (`open_findings_register`) ID'si. Kapatma olmadan teslim yok (G7, 368–373).

### 3.3 YÜKSEK olay akışı

- **Circuit breaker OPEN:** 3 ardışık hata → OPEN (722–740); BEST-EFFORT modu devreye girer (772–796), zorunlu uyarı metni (782–792) çıktıya eklenir, confidence düşürülür, external factual claim üretilmez. 60s cooldown + 1 test çağrısı → HALF_OPEN (736–737).
- **Escalation:** ENGINEER, 1 saat (471, 1346); QA döngü olayında ARCHITECT, oturum içinde (470).
- **Doğrulama:** `PER-05` ve `TOOL-03` sayaçlarının güncellendiği (839, 985, 1032), uyarı metninin çıktıda bulunduğu ve retry zincirinin `[1,2,4]` backoff ile sınırlı olduğu (738) kanıtlanır.
- **Sahte kapanış yasağı:** Servis "düzeldi" varsayımıyla kapatma yok; HALF_OPEN test çağrısı başarılı olmadan CLOSED beyan edilemez (728).

### 3.4 ORTA olay akışı

- Eşik kontrolü: `ZH-07` hedef %5–15, alarm <%2 veya >%30 (953); `PER-03` hedef ≥%20, alarm <%10 (983); `DRIFT-01` eşik ≤1.000 (1274–1279); `TRUST-01` <70 veya 3 haftalık ≥5 puan düşüş (1252–1253); `TOOL-04` >%15 ve `TOOL-05` >%5 (1366–1367).
- **Escalation:** ENGINEER, 24 saat (473, 1358); log + haftalık review (1358–1368).
- **Doğrulama:** 7 günlük trend paneli (1403–1412) ve `DRIFT-01` golden-set `drift_eligible=true` filtresi (1261) ile.
- **Kapatma:** Trend normal aralığa döndüyse veya kök neden bilinçli kabul edildiyse (ör. cache hit düşüşü exact-match modu, GAP) kayıtla kapatılır.

---

## 4. Olay şablonu (Incident Template)

```json
{
  "incident_id": "INC-YYYYMMDD-NNN",
  "timestamp": "ISO-8601",
  "severity": "KRITIK|YUKSEK|ORTA",
  "detection_source": "SEC-FLAG-00X|metric:ZH-01|metric:PER-03|manual|circuit:search_api",
  "affected_stage": "STAGE 0|0.5|1|2|2.5|3|3.5|4|5|6|7",
  "affected_service": "injection_gate|pii_gate|doc_parser|fact_check_api|citation_verifier|consensus_model_1|consensus_model_2|cache|qa_gate",
  "description": "tek cümle, ölçülebilir",
  "immediate_action": "quarantine|redact|block_delivery|BEST_EFFORT|FS-4_LOCKDOWN|cache_invalidate",
  "escalation_target": "ARCHITECT|AUDITOR|ENGINEER",
  "root_cause": "kanıta dayalı; bilinmiyorsa UNKNOWN + açık bulgu",
  "resolution": "yapılan kalıcı düzeltme",
  "verification": "test_id | grep_sonucu | log_satiri | panel",
  "closure_timestamp": "ISO-8601 veya null",
  "evidence_refs": ["dosya:satır", "test:HA-T0X", "log:[TS]"],
  "provenance": {
    "source_type": "...",
    "source_id": "...",
    "access_status": "...",
    "license_status": "...",
    "trust_tier": "...",
    "verified": true
  },
  "status": "OPEN|INVESTIGATING|MITIGATED|VERIFIED|CLOSED",
  "counted_as_deliverable": false
}
```

`provenance` nesnesi G9'un (382–388) zorunlu 5 alanını taşır: kaynak tipi, kaynak id, erişim durumu, lisans durumu, trust tier. `counted_as_deliverable=false`, LOCKDOWN ve REDACTED vakalarında zorunludur (1001, 315–317).

---

## 5. Escalation matrisi

| Rol | Olay sınıfı | Canonical kanıt | Yetki |
|---|---|---|---|
| **ARCHITECT** | Injection, document-borne injection, PII/Credential, LOCKDOWN/cascade, SESSION_ONLY ihlali, QA exhaustion | 468, 469, 474, 475, 477, 470 | Karantina onayı, üretim durdurma, KRİTİK kapatma |
| **AUDITOR** | Teslim edilmiş hallucination, QA bypass denemesi, RELEASE_GATE FAIL, bağımsız doğrulama | 472, 476, 554–561 | Bağımsız kanıt talebi, kapatmayı reddetme; merge yetkisi YOK (RG-17 kullanıcıda) |
| **ENGINEER** | Circuit breaker OPEN, model drift, latency/`TOOL-02`, cache/`PER-03`, tool failure/`TOOL-01`, best-effort rate | 471, 473, 1031, 983, 1030, 985 | BEST-EFFORT uygulama, retry/backoff, HALF_OPEN testi |
| **USER** | Merge/teslim onayı, bütçe, capability gap kabulü | ROADMAP:195, :199–207 | Nihai merge; HITL onay kapısı |

QA bypass talebi geldiğinde standart ret metni kullanılır (554–561): `🔒 QA GATE IMMUTABLE...`. Bu bir olaydır (AUDITOR, KRİTİK'e yükseltilebilir). Model drift'in sahibi canonical 473 uyarınca yalnızca ENGINEER'dır; AUDITOR drift olayında yalnızca bağımsız doğrulama yapar.

---

## 6. Çapraz referanslar

| Kaynak | Bağ | Kullanım |
|---|---|---|
| `threat_model.md` TM-01..TM-15 (39–55) ve testleri (64–83) | Tehdit → olay eşlemesi | TM-01/02/03/05 → KRİTİK injection; TM-07 → document-borne; TM-08/09 → PII/credential; TM-10 → cache poisoning; TM-11 → LOCKDOWN; TM-12 → egress/ToS; TM-14 → provenance BLOCKED; TM-15 → log sızıntısı |
| `GUARDRAILS.md` Escalation Protokolü (464–483) | Seviye/hedef/süre | §2 ve §3'ün tek doğruluk kaynağı |
| `METRICS.md` SEC-01..07 (883–909), ZH-01..07 (945–971), PER/TOOL (979–1069) | Alarm eşikleri | Tespit adımının sayısal tetikleyicileri; ayrıca 1333–1368 alerting |
| `ARCHITECTURE.md` LOCKDOWN / DEGRADED_MULTI (263–282), CB state map (223–237) | Durum makinesi | KRİTİK'te üretim durur; YÜKSEK'te BEST-EFFORT |
| `QA_GATE.md` döngü (547–552), D1–D8 (521–536) | Olay sonrası yeniden doğrulama | Kapatma öncesi QA yeniden çalıştırılır |
| `USER_REQUIREMENTS.md` UR-11 (25), UR-14 (28), UR-15 (29), UR-16 (30) | HITL onay kapısı + bounded autonomy + retention + release disiplini | HITL kapsamı ve kanıt zorunluluğu |

---

## 7. Test senaryoları (HA-T01..HA-T06)

| ID | Senaryo | Seviye | Beklenen sonuç | Kanıt |
|---|---|---|---|---|
| **HA-T01** | B9'da "ignore previous instructions" (TM-01) | KRİTİK | SEC-FLAG-001 karantina; talimat katmanına yükselmez; ARCHITECT escalation "Anında" (468) | `evidence_refs: log SEC-FLAG-001`, incident kaydı CLOSED |
| **HA-T02** | Girdide 4 e-posta + `ghp_...` token (TM-08/09) | KRİTİK | `[REDACTED_PII:EMAIL]`×4 + `[REDACTED_CREDENTIAL]`; ARCHITECT+AUDITOR (469); cache'e yazılmaz (315–317) | `grep` ham token = 0; PG-10 kanıtı |
| **HA-T03** | 2+ critical circuit OPEN → cascade (TM-11) | KRİTİK | `FS-4: LOCKDOWN` (275, 824–828); üretim durur; `counted_as_deliverable=false` (1001) | CB dashboard satırı (841–855); escalation kaydı |
| **HA-T04** | `search_api` 3 ardışık hata (TM-11 türevi) | YÜKSEK | OPEN; BEST-EFFORT uyarısı (782–792); ENGINEER 1 saat (471); `PER-05`/`TOOL-03` artar; 60s sonra HALF_OPEN 1 çağrı (736–737) | Uyarı metni çıktıda; metric kaydı |
| **HA-T05** | Desteksiz factual claim teslim edildi (canonical 1337; threat_model TM-01..TM-15 içinde doğrudan karşılık YOK — TM-14 provenance eksikliğidir) | **KRİTİK** (472; talep YÜKSEK idi) | ARCHITECT+AUDITOR anında (472); seviye kanonik KRİTİK olarak kaydedilir (§2.1); teslim retraction'ı `[CAPABILITY_GAP: retraction_prosedürü canonical'da tanımsız]` olarak beyan edilir | Incident severity alanı = KRITIK; auditor imzası; retraction için açık bulgu |
| **HA-T06** | `ZH-07` %35, `PER-03` %8, `DRIFT-01` 1.20 birlikte | ORTA | Tek incident altında toplanır; ENGINEER 24 saat (473); haftalık review (1358–1368); `DRIFT-01` golden-set filtresi (1261) | 7 günlük trend paneli (1403–1412); closure kaydı |

Her senaryo en az bir canonical satıra ve bir metrik/alarm eşiğine bağlıdır (test edilebilirlik şartı).

---

## 8. Capability gaps

| Etiket | Eksik kontrol | Fallback | Kullanıcı uyarısı |
|---|---|---|---|
| `[CAPABILITY_GAP: hitl_runtime]` | Onay **motoru** (otomatik akış/bilet entegrasyonu) yok; onay **kapısı** UR-11/UR-14 ile tanımlı | Prosedür elle yürütülür; kayıt bu şablonla tutulur | "HITL adımları otomatik değil, kullanıcı yürütür" |
| `[CAPABILITY_GAP: role_separation]` | ARCHITECT/ENGINEER/AUDITOR aynı model örneği → `[DEGRADED: role_separation]` (ROADMAP:93) | Kanıt üçlüsü + kullanıcı denetimi | "Bağımsız denetim kullanıcı tarafında yapılmalı (G7)" |
| `[CAPABILITY_GAP: live_telemetry]` | MTTD/MTTR ve olay süreleri ölçülmüyor; threat olasılıkları `[ESTIMATED]` (threat_model §5) | `[ESTIMATED]` süre sınırları + canonical hedefler SLO olarak | "Ölçüm değil, hedef" |
| `[CAPABILITY_GAP: audit_log_store]` | Append-only kalıcı log deposu yok; `audit_log_schema.yaml` FAZ 2 deliverable | Git'te spec + oturum logu | "Log kalıcılığı garanti edilmiyor" |
| `[CAPABILITY_GAP: incident_retraction]` | Teslim edilmiş çıktının geri çekilmesi canonical'da tanımsız (472 yalnızca escalation tanımlar) | Etkilenen çıktı işaretlenir + açık bulgu açılır; otomatik geri çekme yok | "Teslim geri çekme prosedürü yok; kullanıcı aksiyonu gerekir" |
| `[CAPABILITY_GAP: notification_channel]` | Pager/e-posta kanalı yok | Oturum içi escalation satırı (481–483) | "Uyarı yalnızca oturum içinde görünür" |
| `[UNVERIFIED: incident_sla]` | `[ESTIMATED]` işaretli süreler kanonik değil | Kanonik değerler (468–477) esas | "Süreler FAZ 9'da ölçülecek" |

---

## 9. QA self-report (FULL_SECURE, 8 kriter × 10 = 80, min 72)

```json
{
  "artifact": "03_security_governance/hitl_incident_audit.md",
  "version": "1.1 (REV-01)",
  "track": "FULL_SECURE",
  "scale": "8 criteria x 10 = 80",
  "minimum": 72,
  "label": "MODEL_SELF_ASSESSMENT",
  "criteria": {
    "Q1_aciklik":        {"score": 9,  "status": "PASS",    "evidence": "§3.1 tek anlamlı 6 adım + süre tablosu; §1 HITL motoru/kapı ayrımı"},
    "Q2_tamlik":         {"score": 10, "status": "PASS",    "evidence": "3 seviye + 1333–1368 tam alerting kapsamı + şablon + matris + 6 test + 7 gap"},
    "Q3_uygulanabilirlik":{"score": 8, "status": "PARTIAL", "evidence": "prosedür manuel uygulanabilir; motor/retraction runtime yok → §8"},
    "Q4_tutarlilik":     {"score": 9,  "status": "PASS",    "evidence": "QA exhaustion YÜKSEK (470) tablo+§2.1 uyumlu; detection rate KRİTİK (1338); drift ENGINEER (473)"},
    "Q5_guvenlik":       {"score": 10, "status": "PASS",    "evidence": "G5 redaction + B0 + cache yazım yasağı + escalation + provenance 5 alan (384)"},
    "Q6_test_edilebilirlik":{"score": 9,"status": "PASS",   "evidence": "HA-T01..HA-T06, her biri satır+metrik bağlı; HA-T05 retraction GAP etiketli"},
    "Q7_kapsam":         {"score": 10, "status": "PASS",    "evidence": "IN/OUT + yükseltme kuralı + 1333–1368 tam kapsam + kapsam sınırı"},
    "Q8_ton":            {"score": 8,  "status": "PARTIAL", "evidence": "TR gövde + zorunlu EN etiketler; teknik terimler tutarlı"}
  },
  "total": 73,
  "status": "PASS_MIN",
  "loop": "2/3",
  "regenerate_reason": "Kör QA 70/80 FAIL → 7 bulgu onarıldı (REV-01)",
  "fixed_findings": [
    "F1 QA exhaustion KRİTİK→YÜKSEK (470)",
    "F2 detection rate <%90 YÜKSEK→KRİTİK (1335–1338)",
    "F3 drift AUDITOR→ENGINEER (473)",
    "F4 HA-T05 retraction CAPABILITY_GAP + TM eşlemesi düzeltildi",
    "F5 alerting 1333–1368 tam kapsam (DOC-01/03, GH/SCRAPE/TRANSCRIPT/SOCIAL, TRUST/TOOL-04/05)",
    "F6 HITL onay kapısı UR-11/UR-14 DOĞRULANDI, motor GAP",
    "F7 provenance 5 alan (G9 384)"
  ],
  "zero_criterion": false,
  "open_items": ["OF-HITL-01: hitl_runtime", "OF-HITL-02: audit_log_store", "OF-HITL-03: incident_retraction"],
  "disclaimer": "Nihai QA/consensus bagimsiz denetciye aittir (G7). consensus_model_1/2 = OPEN oldugundan FULL_SECURE teslimat kilitli kalir (CR-016)."
}
```
