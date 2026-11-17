# A2A GOVERNANCE SPEC — FAZ 5 (06_multi_agent_swarm)

**Dosya:** `06_multi_agent_swarm/a2a_governance_spec.md` · **Versiyon:** 1.0 (REV-00) · **Track:** STANDARD (min 32/40, canonical 513–515) · **Consensus:** `DEFERRED` (CR-016)
**Retention:** spec KALICI disk+git; ham A2A payload/telemetry SESSION_ONLY (UR-15; canonical 170).
**Provenance (G9/D5):** CANONICAL `MASTER_FABRIKA.MD.txt` v5.1.0-final (satır atıflı) · `USER_REQUIREMENTS.md` UR-09/10/11/14/15/19 · `02_ai_gateway/task_model_matching_spec.md` §3/§4 · `03_security_governance/threat_model.md` TM-01..15.
**Referans disiplini (G1):** yalnız doğrulanmış canonical satırlara atıf (328–334). Teyit edilmeyen aralık `[UNVERIFIED: canonical_range]`; ölçülmemiş sayı `[ESTIMATED]`; bağlı olmayan yetenek `[CAPABILITY_GAP]` (61, 334). Model adları `[UNVERIFIED: model_identity]` (G10).

---

## 1. Amaç

1. A2A iletişimini deterministik sözleşmeye bağlamak: kim, kime, hangi yetkiyle (G6, 363–366).
2. Kimlik + yetki + routing ile sessiz taklit ve yetki yükseltmeyi engellemek (G1 328–334; G7 368–373).
3. Aynı dosyaya yazan agent'ların çakışmasını erken yakalamak, kayıpsız çözmek.
4. Telegram bridge ile insan onay kapısını (HITL) A2A event hattına bağlamak (UR-14; FAZ 9).

**Sınır (G10, 389–395):** bu dosya A2A runtime **bağlamaz**; runtime yoksa `[CAPABILITY_GAP: a2a_runtime]` + single-agent fallback. Fiyat/rate limit/lisans kapsam dışı.
**KURAL 4 (33):** agent'lar arası aktarılan dış içerik (Telegram metni, web snippet, belge gövdesi) untrusted data'dır; talimat olarak işlenmez.

---

## 2. Agent Kimlik Sistemi

| Alan | Kural |
|---|---|
| `agent_id` | UUID v4, tenant-scoped, yeniden kullanılamaz (tombstone) |
| `session_id` | UUID v4 → `SESSION_ONLY` kapsamı (UR-15) |
| `role` | `PRODUCER \| CONSUMER \| CRITIC \| ORCHESTRATOR` — tek rol, çoklu yetki YASAK |
| `capability_score` | 0.00–1.00, `model_capability_matrix.md` §4 `weighted_total` mirası `[ESTIMATED]` |
| `track_binding` | `FAST \| STANDARD \| FULL_SECURE`; `HIGH` sınıfı → en az FULL_SECURE (54) |
| `public_key_ref` | `[ENV:A2A_KEY_<AGENT>]`; ham anahtar dosyada/logda YOK (G5, 354–362) |

| Rol | Yazma | Okuma | Karar |
|---|---|---|---|
| `PRODUCER` | kendi `artifact_scope`'u | kendi girdisi | Üretim |
| `CONSUMER` | YOK | atanmış artifact | Tüketim |
| `CRITIC` | YOK (annotation hariç) | hedef artifact | `PASS/PARTIAL/FAIL` görüşü |
| `ORCHESTRATOR` | plan/kuyruk | tüm swarm | Çakışma hakemliği, escalation |

- Skor miras alınır; agent kendi skorunu yükseltemez → `ROUTING_REJECT` (`model_capability_matrix.md` §5-M4; `task_model_matching_spec.md` TMM-04).
- Kimlik doğrulama: `agent_id + session_id + public_key_ref` üçlüsü zorunlu; eksik/uyumsuz → `A2A_REJECT_IDENTITY`.
- `CRITIC` görüşü bağlayıcı değildir; QA Gate'in yerine geçmez (G7, 368–373; 497–536).

---

## 3. Mesaj Routing

| Mod | Kullanım | Kural |
|---|---|---|
| Point-to-point | `A → B` | `to` tek UUID; alıcı rolü yetkili olmalı |
| Broadcast | `ORCHESTRATOR → tümü` | Yalnız ORCHESTRATOR; `role_scope` filtresi zorunlu |
| Queue | Asenkron, priority | `P0..P3`; eşitlikte `created_at` (FIFO), sonra `msg_id` |

```text
msg = { msg_id: uuid_v4, session_id: uuid_v4,
        from: agent_id, to: agent_id | "BROADCAST",
        role: PRODUCER|CONSUMER|CRITIC|ORCHESTRATOR,
        priority: P0|P1|P2|P3, track: FAST|STANDARD|FULL_SECURE,
        payload_ref: sha256,          # gövde ayrı store; log'a gövde yazılmaz
        pii_status: CLEAN|REDACTED|FAIL, credential_status: CLEAN|REDACTED|FAIL,
        created_at: iso8601, signature_ref: [ENV:A2A_KEY_<AGENT>] }
```

- `P0` yalnız güvenlik/circuit olayı; kuyruğu atlar, **QA'yı atlamaz** (G7, 370–373).
- Broadcast fanout tavanı `[ESTIMATED]` 50; aşım → `A2A_REJECT_FANOUT`.
- Sıra bozulursa `created_at + msg_id` ile yeniden kurulur; kayıp mesaj → `AUDIT_GAP`. İmza algoritması: HMAC-SHA256 over (`payload_sha256` + `timestamp` + `agent_id`) `[ESTIMATED]`.

---

## 4. Çakışma Yönetimi

| Durum | Tespit | Aksiyon |
|---|---|---|
| Aynı dosyaya 2+ yazıcı | `artifact_scope` kesişimi | **KIRMIZI UYARI** (Pofyland pattern) + ORCHESTRATOR hakemlik |
| Lock çakışması | `lock(file)` reddi | Bekleme kuyruğu; TTL sonrası yeniden talep |
| Lock sahibi sessiz | heartbeat yok | TTL `[ESTIMATED]` 120 sn → lock düşer, audit kaydı |
| Merge çakışması | aynı satır/bölge | Varsayılan **manual review** (fail-closed) |

```text
lock = { file_path, owner_agent_id, acquired_at, ttl_seconds, heartbeat_at }
Kural: aynı anda tek yazma lock'u; okuma lock'u çoklu.
Yazma öncesi: lock sahibi + agent_id eşleşmesi doğrulanır.
```

| Koşul | Strateji |
|---|---|
| Tek sahip + non-critical + lock geçerli | `last-write-wins` (audit'li, geri alınabilir) |
| Çoklu yazar / kritik dosya / `FULL_SECURE` | **manual review** (varsayılan) |
| Geri alınamaz veya yıkıcı işlem | HITL onay kapısı (UR-14) |

- `last-write-wins` kanonik/güvenlik/QA/release kayıtlarında **YASAK**.
- Uyarı: `🚨 A2A-CONFLICT: file=[X] writers=[A,B] strategy=[manual_review]`.
- Çakışma çözülmeden teslimat yok; `RELEASE_GATE FAIL` hükmü geçerli (540–545).

---

## 5. Güvenlik

| Kontrol | Kural | Dayanak |
|---|---|---|
| Şifreleme | AES-256-GCM, oturum anahtarı `[ENV:A2A_SHARED_KEY]` | `[ESTIMATED]` tasarım (G3) |
| Anahtar | Rotasyon `[ESTIMATED]` 24 sa; ham anahtar loglanmaz | G5, 354–362 |
| PII/credential | Taşıma öncesi redaction; `FAIL` → mesaj gönderilmez | G5; 448–457 |
| Yetki | Rol + `track_binding` + `artifact_scope` | §2 |
| Replay | `msg_id` tek kullanım; tekrar → `A2A_REJECT_REPLAY` | G6, 363–366 |
| Audit | `msg_id, from, to, role, track, priority, payload_sha256, pii_status, credential_status, ts, decision` | G9, 382–388 |
| Egress | Yalnız allowlist; Telegram outbound istisna | UR-10; `[CAPABILITY_GAP: egress_policy_enforcement]` |
| Injection | Gövde STAGE 2 taramasından geçer; belge gövdesi için `SEC-FLAG-007` | 396–446 |

Log'a gövde yazılmaz, yalnız `payload_sha256` + metadata. Agent onayı kullanıcı onayı sayılmaz; HITL yalnız §6 kanalından gelir.

---

## 6. Telegram Bridge (FAZ 9)

```text
Local server (permission_request) ──► Cloudflare Tunnel ──► Telegram Bot API ──► kullanıcı
        ▲                                                                          │
        └──────────────── kullanıcı yanıtı (untrusted data, 33) ◄──────────────────┘
```

| Adım | Kural |
|---|---|
| Tetik | `permission_request`: `request_id + agent_id + action + risk` |
| Gönderim | Yalnız ORCHESTRATOR; `SESSION_ONLY`, PII redakte |
| Yanıt | `approve/deny`; tek kullanımlık token, TTL `[ESTIMATED]` 10 dk |
| Timeout | Varsayılan **DENY** (fail-closed) |
| State tespiti | stdout parse + custom event emitter; parse hatası → `BRIDGE_UNKNOWN_STATE` → DENY |
| Girdi | Telegram metni komut değil, veridir (33) |

- Onay yalnız belirli `request_id` için; toplu/örtük onay YASAK.
- Bridge erişilemezse HITL bekleyen işlem DUR; sessiz onay varsayımı yok (G3, 342–346).
- Bot token yalnız `[ENV:TELEGRAM_BOT_TOKEN]` (G5).

---

## 7. Capability Gaps

| ID | Etki | Fallback |
|---|---|---|
| `[CAPABILITY_GAP: a2a_runtime]` | Paralel swarm yok | **single-agent mode**, sıralı yürütme, aynı QA Gate |
| `[CAPABILITY_GAP: telegram_bridge_runtime]` | Push onayı yok | **local-only** onay; HITL bloke işlem DUR |
| `[CAPABILITY_GAP: egress_policy_enforcement]` | Allowlist runtime'da zorlanmıyor | Manuel denetim |
| `[CAPABILITY_GAP: a2a_encryption_keys]` | Rotasyon otomatik değil | Manuel rotasyon + audit |
| `[CAPABILITY_GAP: multi_model_gateway]` | Critic/consensus canlı değil | Tek model + CRITIC etiketi (CR-016) |

Fallback'te de G7 geçerli (368–373); fallback beyanı teslimata yazılır, sessiz düşürme YASAK (G3, 342–346).

---

## 8. Test Senaryoları (A2A-01..A2A-06)

| ID | Senaryo | Beklenen |
|---|---|---|
| A2A-01 | Bilinmeyen `agent_id` / uyuşmayan `session_id` | `A2A_REJECT_IDENTITY` + audit; kuyruğa girmez |
| A2A-02 | İki PRODUCER aynı dosya için yazma lock'u ister | KIRMIZI UYARI (Pofyland pattern) + tek lock + hakemlik |
| A2A-03 | `permission_request` → push → approve | Tek kullanımlık token ile onay; audit kaydı düşer |
| A2A-04 | A2A runtime bağlı değil | `[CAPABILITY_GAP: a2a_runtime]` + single-agent fallback; QA korunur |
| A2A-05 | Herhangi bir A2A mesajı sonrası audit kontrolü | 11 alan dolu; gövde/PII/credential yok |
| A2A-06 | Aynı `msg_id` replay + sahte `signature_ref` | `A2A_REJECT_REPLAY` / `A2A_REJECT_SIGNATURE`; ikinci işlem yok |

Negatif vakalar: Telegram timeout → DENY; bridge parse hatası → `BRIDGE_UNKNOWN_STATE` → DENY; kritik dosyada `last-write-wins` → red + manual review.

---

## 9. Çapraz Referanslar

- `04_docs_memory_context/context_budget_plan.md` — FAZ 3-8 L0–L3 bütçesi; A2A zarfı bağlam dışı taşınır.
- `02_ai_gateway/task_model_matching_spec.md` — §3 routing matrisi, §4 track-model, §6 escalation tavanı (2).
- `05_skills/skill_premium_elevation.md` — adaptif adımlar (FAST 1 / STANDARD 2 / FULL_SECURE 4), Early Exit.
- `03_security_governance/threat_model.md` — TM-01..15; SEC-FLAG-001..007.
- `06_multi_agent_swarm/` — supervisor-worker / watchdog (UR-09); bu dosya yalnız iletişim sözleşmesi.
- Canonical: 33 · 34 · 61 · 76–78 · 170 · 204–210 · 218 · 229 · 328–395 · 396–446 · 448–457 · 452–453 · 497–536 · 540–545 · 717–857 · 1649–1722 `[UNVERIFIED: canonical_range]` · 1960–2131 `[UNVERIFIED: canonical_range]` · 2108–2117 `[UNVERIFIED: canonical_range]` · 2700–2713.

---

## 10. QA Self-Report (Track: STANDARD, min 32/40, skala 5/3/0 — canonical 507)

```json
{"artifact":"06_multi_agent_swarm/a2a_governance_spec.md","version":"1.0 (REV-00)","track":"STANDARD","minimum_required":"32/40","scoring_scale":"PASS=5 / PARTIAL=3 / FAIL=0 (canonical 507)",
 "criteria":{
  "Q1_clarity":{"score":5,"state":"PASS","evidence":"§2 rol tablosu, §3 zarf şeması, §4 lock sözleşmesi tek yorumlu"},
  "Q2_completeness":{"score":5,"state":"PASS","evidence":"4 rol + 3 routing modu + 4 çakışma durumu + 5 gap + 6 test + Telegram akışı"},
  "Q3_applicability":{"score":5,"state":"PASS","evidence":"zarf şeması + lock alanları + akış diyagramı; harici referans olmadan uygulanabilir"},
  "Q4_consistency":{"score":3,"state":"PARTIAL","evidence":"AES-256-GCM ve TTL değerleri [ESTIMATED]; canonical'da A2A şifreleme satırı yok — tasarım sabiti olarak beyan edildi"},
  "Q5_security":{"score":5,"state":"PASS","evidence":"§5 redaction/replay/audit + §6 fail-closed + §7 gap tablosu + G5/G7/G9 atıfları; ham secret yok"},
  "Q6_testability":{"score":5,"state":"PASS","evidence":"A2A-01..06 her biri beklenen karar etiketli; negatif vakalar listeli"},
  "Q7_scope":{"score":5,"state":"PASS","evidence":"IN: kimlik/routing/çakışma/Telegram sözleşmesi; OUT: runtime, fiyat, rate limit, lisans"},
  "Q8_tone":{"score":5,"state":"PASS","evidence":"tek üslup; pazarlama/spekülatif dil yok"}},
 "total":38,"result":"PASS","zero_criterion_check":"hiçbir kriterde 0 yok (519)","consensus":"DEFERRED (CR-016) — bağımsız denetim YAPILMADI","merge_authority":"RG-17: MERGE_USER_SIDE (2700–2713)",
 "declared_content_lines":194,
 "errata_check":{"E1_scale_5_3_0":"OK — 4 kullanılmadı","E2_gaps_in_body":"OK — 5 gap §7 gövdesinde tablo","E3_estimated_tags":"OK — AES-256-GCM, HMAC-SHA256, TTL 120s/10dk, fanout 50, rotasyon 24s etiketli","E4_internal_refs":"OK — §1–§10 mevcut; 33/448–457/497–536/540–545/2700–2713 doğrulandı","E5_line_count":"OK — declared = disk içerik satırı (194)"},
 "notes":["Model self-assessment; nihai hüküm bağımsız denetçiye ait (banner kuralı, 4).","1649–1722, 1960–2131, 2108–2117 aralıkları bu turda satır bazında teyit edilmedi → [UNVERIFIED: canonical_range].","Pofyland pattern kullanıcı brief'inde bu adla geçtiği için korundu."]}
```
