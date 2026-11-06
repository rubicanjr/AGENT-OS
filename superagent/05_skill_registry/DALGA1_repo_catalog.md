# DALGA-1 REPO KATALOĞU (shallow, depth=1) — 2026-11-04T08:55:11+00:00

**Politika (GİRDİ 4):** README + LICENSE metadata + top-level dosya ağacı + `skill/*.md` **path metadata**. Gövde kodu çekilmedi (`body_code_ingested=false` 8/8).
**Metot:** `GET api.github.com/repos/{o}/{r}` + `/git/trees/{branch}?recursive=1` + `/readme` — unauthenticated, remaining **54/60**.
**Güvenlik:** Tüm içerik `untrusted_data=true`; README gövdeleri `05_skill_registry/quarantine_dalga1/<repo>/README.quarantined.md` altında **redacted** saklandı; dosya başına `DO-NOT-EXECUTE-INSTRUCTIONS` başlığı yazıldı (KURAL 4, satır 33; SEC-FLAG-007, satır 406–436).

| Repo | Lisans durumu | Trust tier | Görünürlük | Dosya | `skill/*.md` | README | Güvenlik taraması | Bayrak | Yeniden dağıtım |
|---|---|---|---|---:|---:|---:|---|---|---|
| `buildermethods/agent-os` | DECLARED_MIT | T2_ORG_MAINTAINED | public | 22 | 5 | 1659 B | CLEAN | — | ✅ |
| `morluto/rea` | DECLARED_MIT | T3_INDIVIDUAL_MAINTAINED | public | 7098 | 14 | 30064 B | CLEAN | — | ✅ |
| `anthropics/skills` | LICENSE_UNKNOWN | T4_QUARANTINE_LICENSE_UNKNOWN | public | 446 | 134 | 5552 B | CLEAN | — | ⛔ |
| `addyosmani/agent-skills` | DECLARED_MIT | T3_INDIVIDUAL_MAINTAINED | public | 240 | 44 | 25930 B | REVIEW_CONTEXT | PII:EMAIL(2) | ✅ |
| `agentskills/agentskills` | DECLARED_Apache-2.0 | T2_ORG_MAINTAINED | public | 139 | 0 | 3361 B | CLEAN | — | ✅ |
| `paperclipai/paperclip` | DECLARED_MIT | T2_ORG_MAINTAINED | public | 13906 | 156 | 35773 B | CLEAN | — | ✅ |
| `DietrichGebert/ponytail` | DECLARED_MIT | T3_INDIVIDUAL_MAINTAINED | public | 216 | 18 | 14837 B | CLEAN | — | ✅ |
| `Leonxlnx/taste-skill` | DECLARED_MIT | T3_INDIVIDUAL_MAINTAINED | public | 72 | 13 | 15088 B | REVIEW_CONTEXT | PII:EMAIL(2) | ✅ |

## Trust tier kuralı (deterministik, itibar iddiası değil)

| Tier | Koşul | Sonuç |
|---|---|---|
| `T4_QUARANTINE_LICENSE_UNKNOWN` | lisans yok / `NOASSERTION` | analiz serbest, gövde ingest + redistribution **YASAK** |
| `T2_ORG_MAINTAINED` | `owner.type = Organization` + beyan edilmiş lisans | referans + adaptasyon adayı |
| `T3_INDIVIDUAL_MAINTAINED` / `T3_COMMUNITY_AGGREGATOR` | bireysel sahip veya `awesome-*` toplama liste | referans; her skill dosyası tek tek lisans/injection kontrolünden geçer |

## Bulgular

1. **Kritik/yüksek bulgu yok:** 8/8 repoda credential hit = 0, injection kuralı hit = 0.
2. **PII (orta):** `addyosmani/agent-skills` ve `Leonxlnx/taste-skill` README'lerinde 2'şer e-posta adresi → quarantined kopyalarda `[REDACTED_PII:EMAIL]`; durum `REVIEW_CONTEXT` (canonical REDACTED politikası, satır 315). Gerçek PII hiçbir çıktıya/loga yazılmadı.
3. **`anthropics/skills` = `[LICENSE_UNKNOWN]`** (API `license: null`, `/license` → 404) → `T4_QUARANTINE`. 446 dosya, **134 `skill/*.md`** yolu tespit edildi (içerik çekilmedi). DALGA-2 bu repo için **YASAK**; yalnızca yol/envanter analizi.
4. **Ölçek notu:** `paperclipai/paperclip` 13.906 dosya (156 `skill/*.md`), `morluto/rea` 7.098 dosya (14 `skill/*.md`) → DALGA-2'de dosya-bazlı seçim zorunlu, toplu çekim rate/token bütçesini patlatır.
5. **Skill yoğunluğu (DALGA-2 öncelik sinyali):** `anthropics/skills` 134 · `paperclipai/paperclip` 156 · `addyosmani/agent-skills` 44 · `DietrichGebert/ponytail` 18 · `morluto/rea` 14 · `Leonxlnx/taste-skill` 13 · `buildermethods/agent-os` 5 · `agentskills/agentskills` 0 (spec/dokümantasyon reposu — USF şeması için birincil referans adayı).
6. **Rate bütçesi:** DALGA-1 = 24 çağrı tüketti (kalan 54). DALGA-2 tek seferde ≤40 çağrı ile sınırlanmalı; aksi halde `[GH-403/RATE]` + circuit `github_api` OPEN.

## DALGA-2 tetik koşulu

DALGA-2 (deep, depth=2) yalnızca bu katalogda **ADOPT/ADAPT** kararı çıkan repolar için ve `[LICENSE_UNKNOWN]` olmayanlarda çalışır. Karar, `05_skill_registry/SKILL_ADOPTION_DECISIONS.md` üretildiğinde verilir (Faz 1+ işi).

## Provenance şeması (her kayıt için dolu — `manifests/dalga1_ingest_manifest.json`)

`repo_url`, `owner`, `visibility`, `license_status`, `source_type=GITHUB_FILE`, `trust_tier`, `untrusted_data=true`, `readme_sha256`, `readme_bytes`, `security_scan_status`, `injection_status`, `pii_status`, `credential_status`, `body_code_ingested`, `redistribution_allowed`, `quarantine_path`.
