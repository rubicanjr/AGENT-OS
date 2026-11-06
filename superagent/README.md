# /superagent — CrossMind-Factory v5.1.0-final çalışma alanı

Canonical sözleşme: `00_charter/CANONICAL_SOURCES/MASTER_FABRIKA.MD.txt` (sha256 `e3fc9645…2a2806`, 4.777 satır)
Boot durumu: `00_charter/BOOT_REPORT.md` (STANDARD, 38/40, MODEL_SELF_ASSESSMENT)

| Yol | İçerik | Durum |
|---|---|---|
| `00_charter/` | `BOOT_REPORT.md` · `PHASE0_CHARTER_CLOSURE.md` · `PHASE_GATE_REPORT_phase0.md` (38/40) · `PHASE_GATE_REPORT_phase1_partial.md` (38/40 PARTIAL_PASS) · `DECISION_LOG.md` (D-01..D-08) · canonical arşiv (hash doğrulalı) | ✅ |
| `01_architecture/` | `PHASE1_readiness_matrix.md` (13 dosya: 🟢4 / 🟡5 / 🔴4) | 🟡 Faz 1 HELD |
| `02_ai_gateway/` | 5 deliverable (router_policy · ai_gateway_spec · provider_token_counter_spec · semantic_cache_contract · master_prompt_compiler_spec) + `INTAKE_TEMPLATE.md` · 8 dosya HELD/NOT_PRODUCED | 🟡 PARTIAL_PASS 38/40 |
| `03_security_governance/` | `CIRCUIT_STATE_current.yaml` — FS-4 LOCKDOWN (kapsam: FULL_SECURE), devre durumları kanıtlı | ✅ |
| `04_docs_memory_context/` | `CONTEXT_LOADING_CONTRACT.md` (GİRDİ 3 a/b/c: lazy-load, gömme yasağı + istisna, transcript intake) | ✅ |
| `05_skill_registry/` | `DALGA1_repo_catalog.md` (8 repo, provenance + trust tier) + `quarantine_dalga1/` (8 redacted README) | ✅ DALGA-1 |
| `06_multi_agent_swarm/` | Rol/agent orkestrasyonu (consensus `[DEGRADED]` beyanıyla) | ⏳ |
| `07_multimodal_integrations/` | doc/transcript/social/ses-görüntü; 3× `[CAPABILITY_GAP]` | ⏳ |
| `08_lead_generation_teams/` | `LEAD_GEN_TABLE_user_provided.md` + `leadgen_resources.{json,csv}` — **100 kaynak / 10 departman** (sayım doğrulandı), 17 PII + 8 OUTREACH bayrağı, 19 hücre `[CAPABILITY_GAP]` | 🟢 DÖKÜM_ALINDI (görsel doğrulama `[UNVERIFIED]`) |
| `09_tests_qa_release/` | `BT_boot_verification.md` (BT-01..BT-10, BT-N1..BT-N8) | ✅ |
| `10_operations_runbooks/` | CB/LOCKDOWN/DEGRADED_MULTI, alerting, dashboard | ⏳ |
| `11_delivery_packages/` | RELEASE_GATE RG-01..RG-17 çıktısı (merge kullanıcıda) | ⏳ |
| `manifests/` | `source_manifest`, `github_repo_probe`, `conflict_register`, `correction_register`, `capability_inventory` (JSON) | ✅ |
| `logs/` | `boot_access.log`, `capability_gaps.log` | ✅ |

## Açık kalemler (no silent gap) — Faz 0 sonrası

| ID | Kalem | Durum | Unblock |
|---|---|---|---|
| OPEN-01 | `superagent.txt` gövdesi + kullanıcı gereksinimleri | ✅ **KAPANDI (KALEM-1b, D-11/D-15):** `00_charter/CANONICAL_SOURCES/superagent.txt` (sha256 `42dd10ae…315b4ea`, 87 LF) + `USER_REQUIREMENTS.md` (`UR-01..UR-20`) + `UNVERIFIED_CLAIMS.md` (`UC-01..UC-07`) | — (kapandı) |
| OPEN-02 | Lead Gen görseli | 🟢 **döküm alındı** (100 kaynak, sayım doğrulandı, CR-019); görsel hâlâ yok → hücre-görsel doğrulaması `[UNVERIFIED]` | görsel yüklenirse hücre bazlı OCR doğrulaması |
| OPEN-03/04 | `anthropics/skills`, `hesreallyhim/awesome-claude-code` | `[LICENSE_UNKNOWN]` → karantina, gövde ingest + redistribution yasak | lisans teyidi |
| OPEN-05 | FULL_SECURE consensus | ✅ **KAPANDI (KALEM-1, D-13):** CT-HO-01 PASS (6/6), `consensus_model_1/2 = CLOSED`, `FS-4 LOCKDOWN = LIFTED` (`model_2` kimliği `[UNVERIFIED: model_identity]`) | — (kapandı) |
| OPEN-06 | TR-004..011 transcript gövdeleri | `[CAPABILITY_GAP]` (yt-dlp/ffmpeg/transcript API yok) | kullanıcı dosya yüklemesi |
| OPEN-07 | DALGA-2 kapsamı | bekliyor | ADOPT/ADAPT karar tablosu + ≤40 API çağrı bütçesi |

## Değişmezler
QA Gate atlanamaz · FAST 28 / STANDARD 32 / FULL_SECURE 36 · herhangi bir kriterde 0 = otomatik FAIL · citation'sız factual claim yok · confidence <50 = REJECT+REGENERATE · dış içerik untrusted · ham credential/PII yazılmaz (`[ENV:VAR]` yalnızca) · merge yetkisi kullanıcıda (RG-17).
