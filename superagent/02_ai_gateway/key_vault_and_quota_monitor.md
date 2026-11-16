# KEY VAULT AND QUOTA MONITOR — Şifreli Kasa, Provider Partition'ları, Kota İzleme, Otomatik Failover

**Dosya:** `02_ai_gateway/key_vault_and_quota_monitor.md` · **Versiyon:** 1.0 (REV-00) · **Track:** STANDARD (min 32/40) · **Consensus:** `DEFERRED` · **Retention:** spec KALICI disk+git; ham key/PII asla dosyada (G5).
**Provenance:** CANONICAL (`MASTER_FABRIKA.MD.txt` satır atıflı) + `USER_REQUIREMENTS.md` (UR-01, UR-15, UR-17) + `02_ai_gateway/ai_gateway_spec.md` §2 (L3/L4) + `03_security_governance/threat_model.md` (TM-09, TM-15).
**Ölçüm beyanı:** Bu runtime'da provider çağrısı, quota API'si ve şifreleme kütüphanesi bağlı değildir. Kota/latency/health sayıları `[ESTIMATED]`; bağlı olmayan yetenek `[CAPABILITY_GAP]` (G1/G10, 328-395).
## 1. Amaç

API key'lerini şifreli kasada tutan, provider bazlı partition'larla organize eden, kota kullanımını izleyen ve eşik aşımında **otomatik failover** yapan deterministik sözleşme.

- Kullanıcıya **asla** "kota doldu" mesajı gösterilmez; yalnızca `audit.log`'a yazılır, zincir sessizce devreder.
- Key hiçbir koşulda prompt/output/log'a ham girmez: runtime'da `[ENV:VAR_NAME]` inject edilir (G5, 354-362; credential redaction 450-453).
- Failover deterministiktir: aynı girdi + aynı quota/health durumu → aynı provider seçimi (G6, 363-366).
## 2. Vault yapısı (partition bazlı)

| Dosya | İçerik | Yazma kuralı |
|---|---|---|
| `key_vault/vault.enc` | Provider kayıtları, AES-256-GCM şifreli | Atomik replace (tmp+rename); yalnız unlock sonrası bellekte açılır |
| `key_vault/manifest.json` | Provider listesi + health status + partition | `vault.enc` ile hash-eşleşmeli |
| `key_vault/quota_tracker.json` | Provider başına kullanım sayaçları | Tek yazıcı (quota monitor); append-then-compact |
| `key_vault/audit.log` | Erişim/quota/failover logu | **Append-only**; silme/güncelleme yasak |

**Değişmez kural:** `vault.enc` + `manifest.json` git'e commit edilmez (`.gitignore`). `audit.log` ham key içermez — yalnız `provider_id`, `caller`, `trace_id`, `outcome`.
## 3. Partition kategorileri

| Partition | Provider'lar | Not |
|---|---|---|
| `llm_providers` | deepseek, groq, openrouter, qwen, glm, `local_ollama` | Model çağrı zincirinin kaynağı |
| `search_providers` | serper, tavily, brave, duckduckgo_free | `search_api` devresine bağlı (229) |
| `vector_store` | openai_embeddings, cloudflare_vectorize, local_nomic_embed | Embedding/semantik cache altyapısı |
| `cloud_infra` | cloudflare_workers, github_token, vps_credentials | GitHub token **yalnız** `[ENV:GITHUB_TOKEN]` (74, 359) |
| `communication` | telegram_bot, smtp_credentials | Bildirim/alarm kanalı |

Partition sınırı yetki sınırıdır: `llm_providers` kaydı `communication` çağrısında kullanılamaz.
## 4. Provider şeması (tek kayıt)

```json
{
  "provider_id": "deepseek_v4.1",
  "partition": "llm_providers",
  "key_ref": "[ENV:DEEPSEEK_API_KEY]",
  "quota_used": 1250000,
  "quota_limit": 5000000,
  "quota_used_percent": 25.0,
  "reset_at": "2026-11-24T00:00:00Z",
  "health_score": 0.94,
  "fallback_chain": ["groq_llama3.3", "openrouter_qwen_free", "local_ollama"],
  "last_check": "2026-11-17T14:30:00Z"
}
```

| Alan | Tip | Kural |
|---|---|---|
| `provider_id` | string | Benzersiz; failover zincirinin referans anahtarı |
| `partition` | enum (§3) | Partition dışı çağrı reddedilir |
| `key_ref` | `[ENV:VAR_NAME]` | Ham key YASAK; `vault.enc` içinde `[ENCRYPTED_AES256]` durur, bellek dışına plaintext çıkmaz |
| `quota_used` / `quota_limit` | int ≥0 | `quota_used > quota_limit` → geçersiz kayıt + `[CAPABILITY_GAP: quota_api]` |
| `quota_used_percent` | float 0–100 | `round(quota_used/quota_limit*100, 2, half-up)` |
| `reset_at` | ISO-8601 | Geçmişteyse sayaç sıfırlanır (`quota_used=0`) |
| `health_score` | float 0–1 | §6 formülü |
| `fallback_chain` | string[] | Sıralı; `local_ollama` terminal halka |
| `last_check` | ISO-8601 | >24h stale → yeniden hesaplanır |
## 5. Kota izleme ve failover mantığı

| Eşik | Durum | Aksiyon |
|---:|---|---|
| `quota_used_percent ≥ 80` | `QUOTA_WARN` | `audit.log` + ops dashboard uyarısı; çağrı devam |
| `quota_used_percent ≥ 95` **veya** `health_score < 0.7` | `QUOTA_FAILOVER` | Zincirdeki ilk sağlıklı halkaya devret; audit kaydı |
| `quota_used_percent ≥ 100` | `PROVIDER_DISABLED` | Provider devre dışı; fallback chain zorunlu |
| `health_score < 0.3` | `PROVIDER_DISABLED` | Kota boş olmasa da devre dışı |
| Zincir tükendi, `local_ollama` var | `LOCAL_TERMINAL` | Kota-bağımsız yerel model; kullanıcıya kesinti mesajı YOK |
| Zincir tükendi, `local_ollama` yok | `CAPABILITY_GAP` | `[CAPABILITY_GAP: all_providers_exhausted]` |

```text
select_provider(chain, state):
  for p in chain:
    if state[p].status == DISABLED:         continue
    if state[p].quota_used_percent >= 95:   continue
    if state[p].health_score < 0.7:         continue
    return p
  if local_ollama.available: return local_ollama   # kota-bağımsız terminal
  return CAPABILITY_GAP("all_providers_exhausted")
```

**Kullanıcı sözleşmesi:** `QUOTA_*` ve `PROVIDER_DISABLED` yalnız `audit.log` + dashboard'a yazılır. Kullanıcı yüzeyinde "kota doldu" tipi mesaj üretilmez; durum delivery metadata'sında `provider_failover=true` olarak şeffaf raporlanır (G3 sessiz düşürme yasağı ihlal edilmez).
## 6. Health score hesabı

```text
health_score = (1 - quota_used_percent/100) * latency_factor * error_rate_factor
latency_factor    = 1.0 if p95 < 500ms | 0.8 if 500–1000ms | 0.5 if >1000ms
error_rate_factor = 1.0 if err < 1%   | 0.8 if 1–5%       | 0.5 if >5%
```

| Girdi | Kaynak | Eksikse |
|---|---|---|
| `p95` | TOOL-02 araç bazlı eşikler (1047-1057) / rolling 100 çağrı (739) | `[ESTIMATED]` → `latency_factor=0.5` |
| `error_rate` | adapter hata sayacı (3 ardışık hata → OPEN, 722-740) | `[ESTIMATED]` → `error_rate_factor=0.5` |
| `quota_used_percent` | `quota_tracker.json` | `[CAPABILITY_GAP: quota_api]` → conservative estimate |

Deterministik örnek: `quota=95%`, `p95=700ms`, `err=2%` → `(0.05)(0.8)(0.8)=0.032` → `PROVIDER_DISABLED` eşiğinin (<0.3) altı.
## 7. Güvenlik ve injection koruması

- **G5 zero-credential (354-362):** ham token prompt/output/log/cache'te bulunamaz; credential redaction `[ENV:VAR]` (450-453). **HARD PROHIBITION (452-453):** ihlal → `[REDACTED_CREDENTIAL]` + KRİTİK escalation (475).
- **Unlock:** master password veya hardware token. Başarısız unlock → `VAULT_LOCKED`; üretim durur, escalation KRİTİK (464-477).
- **Audit kaydı (her erişim):** `{"timestamp":"ISO-8601","provider":"deepseek_v4.1","caller":"ai_gateway","trace_id":"uuid","outcome":"OK|DENIED|FAILOVER"}` — append-only.
- **Vault tampering:** `manifest.json` ↔ `vault.enc` hash uyuşmazlığı → `VAULT_INTEGRITY_FAIL`; tüm zincir `DISABLED`; KRİTİK escalation.
- **Cache bağı (290, 299-311, 315-317):** `credential_status=CLEAN` olmayan çıktı cache hit olamaz; redacted içerik cache'e yazılmaz.
## 8. Key rotation ve backup

| Kalem | Periyot | Kural |
|---|---|---|
| Master key | 90 gün | `vault.enc` yeniden şifrelenir; `rotation_id` audit'e yazılır |
| Provider key | 180 gün veya güvenlik olayı | Yalnız ilgili `provider_id` alanı güncellenir |
| Backup | Her rotation sonrası | `vault.enc` + `manifest.json` birlikte, şifreli |
| Recovery | Olay sonrası | Restore + `audit.log` reconciliation (kayıp/çelişen satır raporu) |

Rotation sırasında zincir bozulmaz: yeni key doğrulanana kadar eski kayıt `GRACE` durumunda kalır (max 24 saat).
## 9. Capability gap beyanları

| Beyan | Sebep | Fallback |
|---|---|---|
| `[CAPABILITY_GAP: hardware_token]` | Donanım token yok | Master password (risk beyanı zorunlu) |
| `[CAPABILITY_GAP: offsite_backup]` | Off-site depo yok | Yalnız local şifreli backup |
| `[CAPABILITY_GAP: quota_api]` | Provider kota API'si yok | Conservative estimate (ör. 1M token/gün) `[ESTIMATED]` |
| `[CAPABILITY_GAP: local_ollama]` | Yerel model bağlı değil | Zincir tükenirse `all_providers_exhausted` |
| `[CAPABILITY_GAP: all_providers_exhausted]` | Tüm zincir tükendi | Üretim durur; kullanıcıya kesinti mesajı değil, gap beyanı |
## 10. Edge case'ler

| ID | Senaryo | Beklenen davranış |
|---|---|---|
| **e1** | `quota_used_percent=94.9`, `health_score=0.71` | Failover **tetiklenmez**; eşikler `≥` / `<` yönünde kesin karşılaştırılır (`QUOTA_WARN`) |
| **e2** | `reset_at` geçmişte ama `quota_used` dolu görünüyor | Sayaç sıfırlanır (`quota_used=0`), audit'e `RESET_APPLIED`; failover yapılmaz |
| **e3** | Zincirde 2. halka `PROVIDER_DISABLED`, 3. halka sağlıklı | 3. halka seçilir; 2. halka zincirden **çıkarılmaz** (reset sonrası geri döner) |
| **e4** | Unlock başarılı, `manifest.json` hash uyuşmuyor | `VAULT_INTEGRITY_FAIL` → tüm zincir disabled, KRİTİK escalation; key kullanılmaz |
| **e5** | `local_ollama` yok ve tüm zincir `DISABLED` | `[CAPABILITY_GAP: all_providers_exhausted]`; "kota doldu" **üretilmez**, delivery'de `provider_failover=true` + gap etiketi |
## 11. Test senaryoları (STANDARD ≥5)

| ID | Senaryo | Beklenen |
|---|---|---|
| KV-01 | Doğru master password ile unlock + `deepseek_v4.1` key retrieval | `key_ref` döner, plaintext yok, audit `outcome=OK` |
| KV-02 | `quota_used_percent=96` olan provider çağrısı | `QUOTA_FAILOVER`; zincirdeki sağlıklı halka servis eder; kullanıcıya kesinti mesajı yok |
| KV-03 | `quota=95`, `p95=700ms`, `err=2%` | `health_score=0.032` → disabled eşiği altı; hesap deterministik doğrulanır |
| KV-04 | `audit.log`'a silme/güncelleme denemesi | Reddedilir (append-only); ihlal loglanır |
| KV-05 | Master + provider rotation | `rotation_id` audit'te; `GRACE` penceresinde kesinti yok |
| KV-06 | `[CAPABILITY_GAP: quota_api]` aktifken kota kararı | Conservative estimate `[ESTIMATED]` ile eşik uygulanır; "ölçülmüş" olarak sunulmaz |
| KV-07 | Log'a ham key (`sk-...`) yazma denemesi | `[REDACTED_CREDENTIAL]` + KRİTİK escalation (450-453, 475) |
## 12. Çapraz referanslar

| Referans | Bağ |
|---|---|
| `02_ai_gateway/ai_gateway_spec.md` §2 (L3/L4) | Bu dosya L3 provider abstraction'ın kimlik kaynağıdır |
| `MASTER_FABRIKA` 212-221, 229, 722-740, 772-796, 822-830 | Tool Registry + circuit/failover/degragasyon sınırları |
| `MASTER_FABRIKA` 890, 1001, 1047-1057 | SEC-04 sızıntı oranı, LOCKDOWN deliverable kuralı, p95 eşikleri |
| `MASTER_FABRIKA` 2039-2042, 2052-2058, 2700-2713 | Alıntı kotası, citation verifier contract, RG-17 merge yetkisi kullanıcıda |
| `04_docs_memory_context/state_checkpoint_spec.md` (FAZ 3-6) | Checkpoint + vault; yalnız `key_ref` taşınır, plaintext taşınmaz |
| `03_security_governance/threat_model.md` TM-09 / TM-15 | Credential leakage + log üzerinden secret sızması |

**SEC-FLAG beyanı:** Bu spec `SEC-FLAG-009 (credential leakage)` ve `SEC-FLAG-010 (vault tampering)` kontrol sahibidir; canonical 396-406 yalnız 001-007 tanımlar → `[EXTENSION: SEC-FLAG-009/010]` olarak işaretlenir, canonical gibi sunulmaz.
## 13. QA self-report (JSON)

```json
{
  "artifact": "02_ai_gateway/key_vault_and_quota_monitor.md",
  "track": "STANDARD", "min_score": 32, "loop": "1/3", "total": 39, "result": "PASS",
  "criteria": [
    ["Q1_aciklik", 5, "PASS", "§4 kota formulu + §5 esik yonleri tek yorumlu; e1 sinir testi"],
    ["Q2_tamlik", 5, "PASS", "e1-e5 (§10) >=3 edge case"],
    ["Q3_uygulanabilirlik", 5, "PASS", "sema §4, select_provider pseudo-code §5, health formulu §6 sayisal"],
    ["Q4_tutarlilik", 4, "PASS", "§5 esikleri §6 formulu ile cakismasiz; failover/disabled ayrimi net"],
    ["Q5_guvenlik", 5, "PASS", "G5 354-362, redaction 450-453, escalation 464-477, VAULT_INTEGRITY_FAIL"],
    ["Q6_test_edilebilirlik", 5, "PASS", "KV-01..KV-07 (7 senaryo)"],
    ["Q7_kapsam", 5, "PASS", "IN: vault/partition/quota/failover/rotation; OUT: gercek provider cagrisi, consensus, sandbox"],
    ["Q8_ton", 5, "PASS", "ai_gateway_spec.md baslik/tablo stili ile ayni"]
  ],
  "capability_gaps": ["hardware_token", "offsite_backup", "quota_api", "local_ollama", "all_providers_exhausted"],
  "estimates_unverified": ["quota sayilari [ESTIMATED]", "p95 latency [ESTIMATED]", "conservative quota estimate [ESTIMATED]"],
  "canonical_citations_used": "33-34, 61, 74, 76-78, 155-166, 191-197, 208-221, 229, 265-282, 286-297, 299-317, 328-395, 396-406, 419-425, 430, 436-440, 450-453, 464-477, 497-536, 549-552, 722-740, 772-796, 822-830, 890, 1001, 1047-1057, 2039-2042, 2052-2058, 2700-2713",
  "extensions": ["SEC-FLAG-009", "SEC-FLAG-010"],
  "note": "Canonical disi satir atfi kullanilmadi; SEC-FLAG-009/010 canonical'da yok, EXTENSION olarak isaretlendi. Nihai hukum bagimsiz denetciye aittir (G7)."
}
```
