---
name: skill_factory
description: Use when a new reusable capability must be produced, tested, and maintained as a model-agnostic skill. Propose-only: never writes skill files without human approval.
metadata:
  crossmind_invocation: orchestrator_only
  crossmind_track: STANDARD
  crossmind_version: 1.0.0
---

# SKILL — SKILL FACTORY (Propose-Only Üretim Hattı)

**skill_id:** SKL-META-001 | **Versiyon:** 1.0.0 | **Track:** STANDARD
**Bağımlılık:** USF (`MASTER_FABRIKA.md` / Universal Skill Format), `GUARDRAILS.md` (G1, G3, G5, G7, G9, G10, G11), `QA_GATE.md`, `TOOLS.md`
**Kaynak dayanak:** agentskills.io spec (frontmatter + progressive disclosure), mattpocock SKILL-MECHANICS (dar description, tetikleyici netliği), COG SKILL-DISTILLATION (exploration → distillation → evolution → validation)

---

## Amaç

İhtiyaç doğduğunda, **onaysız kalıcı yazma yapmadan** (propose-only), model-agnostik ve USF uyumlu skill üretmek. Fabrika bir skill'i doğrudan diske yazmaz; **öneri paketi** üretir, insan onayı sonrası maintainer tek yazar olarak yazar (G11).

## Kapsam

- **IN-Scope:** yeni skill taslağı, mevcut skill'in yama önerisi, router skill üretimi, healing karar ağacı, self-contained recipe'ler, doğrulama koşumu.
- **OUT-of-Scope:** onaysız dosya yazma/silme, executor'ın skill dosyasını düzenlemesi, kanonik dışı yetenek uydurma, otomatik merge, QA Gate bypass.

## Invocation Control (USF `invocation_control`)

| Alan | Değer |
|---|---|
| `mode` | `orchestrator_only` |
| `metadata.crossmind_invocation` | `orchestrator_only` |
| `fallback_guarantee` | `PROMPT_ONLY` — harness native kilit yoksa dar `description` + router skill deseni uygulanır |
| `capability_gap` | `[CAPABILITY_GAP: native_invocation_lock]` |

`orchestrator_only` skill'i model kendi inisiyatifiyle çağıramaz; yalnızca orkestrasyon düğümü (`STAGE 3.5`) tetikler. Native kilit yoksa modelin skill'i kendiliğinden çağırması **engellenemez**, sadece prompt düzeyinde caydırılır; bu durum beyan edilir (G10).

## 4 Fazlı Üretim Süreci

### Faz 1: Exploration (Keşif)

- **Yürütücü:** güçlü model (tek seferlik, pahalı).
- **Girdi:** hedef görev tanımı, mevcut repo/araç envanteri.
- **Çıktı:** ortam modeli + **kalıcı anchor'lar** (değişmeyen dosya yolu, komut, API adı, şema alanı).
- **Kural:** anchor'lar doğrulanmış olmalı; doğrulanmamış varsayım `[ASSUMPTION: ...]` etiketi taşır (G1).
- **Bitiş ölçütü:** tekrar kullanılabilir en az 1 anchor seti + görev sınırı (IN/OUT) yazılı.

### Faz 2: Distillation (Damıtma)

- **Yürütücü:** lead-session (tek yazar adayı).
- **Çıktı üçlüsü:**
  1. **Router `SKILL.md`** — <1K token [ESTIMATED ~600–900 token]; yalnızca ne zaman kullanılır + nereye gidilir.
  2. **`healing.md`** — karar ağacı: belirti → kök neden → düzeltme; her dal tek anlamlı.
  3. **`references/*.md`** — **self-contained recipe** (~200 token [ESTIMATED]); her recipe tek başına çalışır, başka recipe'ye bağımlı değil.
- **Progressive disclosure:** gövde şişirilmez; detay `references/` altına itilir, router yalnızca yönlendirir.
- **Kural:** skill dosyasına yazım **propose-only**; çıktı öneri paketidir.

### Faz 3: Evolution Loop (Gelişim)

- **Yürütücü:** orta seviye model (batch çalıştırma).
- **Toplanan kayıt:** `{task, verdict, evidence, friction}`
  - `task`: çalıştırılan görev kimliği
  - `verdict`: 4 değerli taksonomi (aşağıda)
  - `evidence`: log satırı / dosya yolu / çıktı kesiti (credential/PII içermez, G5)
  - `friction`: skill'in gereksiz yönlendirdiği veya eksik kaldığı nokta (verdict `PASS` iken de doldurulabilir)
- **Yama yetkisi:** yalnızca **maintainer (tek yazar)** skill dosyasını yamalar. Executor yamaz.
- **Kural:** aynı `friction` 3 kez tekrarlarsa yama önerisi önceliklidir; tekrar sayısı log'da kanıtla birlikte tutulur.

### Faz 4: Validation (Doğrulama)

- **Yürütücü:** küçük model.
- **Yöntem:** kastı başarısızlık dedektörleri (deliberately-broken fixture) ile skill'in hatayı yakalayıp yakalamadığı test edilir.
- **Geçme ölçütü:** her dedektör için beklenen verdict üretilmeli; üretmiyorsa skill `FAIL-REAL` olarak işaretlenir ve Faz 2'ye döner.
- **Çıktı:** doğrulama raporu + `QA_GATE.md` 8 kriter skoru (bu skill'in ürettiği skill için).

## Verdict Taksonomisi (4 Değer)

| Verdict | Anlam | Maintainer Aksiyonu |
|---|---|---|
| `PASS` | Oracle ile eşleşir; `friction` içerebilir | Yamaya gerek yok; `friction` birikir |
| `FAIL-REAL` | Ortam erişilebilir, davranış oracle'ı ihlal ediyor (gerçek bulgu) | Skill yaması açılır |
| `FAIL-STALE` | Ortam değişti, skill bayatladı | Maintainer yamalar; ayrı bulgu açılmaz |
| `BLOCKED` | Ortam/araç hatası; skill kusuru değil | Teşhis etme; yeniden dene (retry politikası `CIRCUIT_BREAKER.md`) |

`FAIL-REAL` ile `FAIL-STALE` ayrımı zorunludur: ikisi aynı kovaya atılırsa gerçek skill kusurları bayatlık gürültüsünde kaybolur.

## Kritik Guardrails

- **G-F1 — Executors NEVER edit skill files.** Yürütücü model yalnızca `{task, verdict, evidence, friction}` üretir. Yazma yetkisi tek maintainer'dadır.
- **G-F2 — `user_only` izolasyonu.** `user_only` modundaki skill'ler birbirini çağıramaz. Paylaşılan referanslar skill sistemi dışındaki düz dosyalarda (`references/`) tutulur; skill'den skill'e import yasaktır.
- **G-F3 — Router skill deseni.** Birden fazla `user_only` skill varsa, insanın hatırlaması için **tek bir `user_only` router skill** kullanılır; router yalnızca listeler ve yönlendirir, iş yapmaz.
- **G-F4 — Propose-only yazma.** Onay yoksa disk değişmez. Onay `PERMISSION_REQUEST` → `PERMISSION_GRANTED` akışıyla alınır (G11); timeout'ta yazma yapılmaz.
- **G-F5 — Kanonik yetenek sınırı.** Skill, `TOOLS.md` ve `ARCHITECTURE.md` dışında yetenek vaat edemez; eksikse `[CAPABILITY_GAP: ...]` (G10).
- **G-F6 — Dar description.** `description` tek cümlelik, tetikleyici koşulu açık, çok amaçlı olmayan metin olmalı; geniş description yanlış çağrı üretir (mattpocock SKILL-MECHANICS).
- **G-F7 — Token bütçesi.** Router gövdesi <1K token hedefi aşılırsa içerik `references/`'a taşınır; gövdede bırakılamaz (agentskills.io progressive disclosure).
- **G-F8 — Provenance.** Üretilen skill'in her araç referansı kaynak tipi/id/erişim/lisans/trust tier taşır (G9); eksikse öneri `BLOCKED`.

## Input Schema

```json
{
  "required": [
    {"name": "goal", "type": "string", "description": "Skill'in çözeceği tek amaç"},
    {"name": "phase", "type": "enum", "values": ["exploration", "distillation", "evolution", "validation"]}
  ],
  "optional": [
    {"name": "target_skill_id", "type": "string", "description": "Yamalanacak mevcut skill (Faz 3)"},
    {"name": "anchors", "type": "array", "description": "Faz 1 doğrulanmış anchor listesi"},
    {"name": "friction_log", "type": "array", "description": "Faz 3 {task, verdict, evidence, friction} kayıtları"},
    {"name": "dry_run", "type": "boolean", "default": true}
  ],
  "constraints": {
    "write_mode": "propose_only",
    "approval_required": true,
    "maintainer_single_writer": true
  }
}
```

## Output Schema

```json
{
  "format": "markdown",
  "sections": ["## Öneri Paketi", "## Anchor Seti", "## Recipe Listesi", "## Verdict Özeti", "## Açık Gap'ler", "## Onay İsteği"],
  "artifacts": ["router_skill.md (taslak)", "healing.md (taslak)", "references/*.md (taslak)"],
  "write_performed": false
}
```

## Edge Cases

1. **Native invocation lock yok:** `user_only`/`orchestrator_only` kilitlenemez → `PROMPT_ONLY` fallback + `[CAPABILITY_GAP: native_invocation_lock]`; kullanıcıya kilit zayıflığı açıkça bildirilir.
2. **Anchor doğrulanamadı:** Faz 1 çıktısı eksik → Faz 2 başlamaz; eksik anchor `[ASSUMPTION: ...]` ile işaretlenir ve `YÜKSEK VARSAYIM` uyarısı verilir (G1).
3. **Aynı friction 3+ kez:** yama önceliği yükselir, ancak maintainer onayı olmadan yazım yoktur.
4. **`FAIL-STALE` baskın:** skill kusuru yok; yama yine de maintainer'a gider, ayrı bulgu açılmaz.
5. **Router token bütçesi aşımı:** gövde <1K token sınırını geçerse içerik `references/`'a taşınır; aşım gerekçelendirilmeden kabul edilmez (G-F7).
6. **Onay timeout:** `PERMISSION_TIMEOUT` → öneri paketi `PENDING` kalır, disk değişmez (G11).
7. **İki `user_only` skill birbirini çağırmaya çalışır:** reddedilir; paylaşılan içerik `references/` düz dosyasına taşınır (G-F2).

## Test Senaryoları

- **SF-01:** Faz 1 exploration → doğrulanmış anchor seti + IN/OUT sınırı üretir.
- **SF-02:** Faz 2 distillation → router `SKILL.md` <1K token + `healing.md` + self-contained recipe üretir; `write_performed=false`.
- **SF-03:** Faz 3 evolution → `{task, verdict, evidence, friction}` toplar; executor skill dosyasına yazmaya çalışırsa `BLOCKED`.
- **SF-04:** Faz 4 validation → kastı başarısızlık dedektörü yakalanır, verdict `FAIL-REAL`.
- **SF-05:** Verdict ayrımı → ortam değişimi `FAIL-STALE` döner, `FAIL-REAL`'a karışmaz.
- **SF-06:** `user_only` izolasyonu → skill'den skill'e çağrı reddedilir, `references/` referansı çalışır.
- **SF-07:** Router deseni → 3 `user_only` skill tek router altında listelenir, router iş yapmaz.
- **SF-08:** Onay yok / timeout → hiçbir dosya yazılmaz, paket `PENDING`.

## Capability Gaps

- `[CAPABILITY_GAP: native_invocation_lock]` → Harness bazı platformlarda `user_only`/`orchestrator_only` kilidini native desteklemez; yalnızca prompt düzeyi caydırma mümkündür.
- `[CAPABILITY_GAP: skill_metadata_enforcement]` → `metadata.crossmind_invocation` alanının runtime tarafından zorunlu kılınması doğrulanmadı; yokluk varsayılanı `model_allowed` DEĞİL, `[CAPABILITY_GAP]` döner.
- `[CAPABILITY_GAP: fixture_oracle_runtime]` → Faz 4 kastı başarısızlık dedektörlerinin otomatik oracle karşılaştırması için test harness desteği doğrulanmadı.
- `[CAPABILITY_GAP: friction_aggregation_store]` → Faz 3 friction birikimi için kalıcı depo adı ve şeması kanonik dosyada tanımlı değil.

Eksik yetenek varmış gibi sunulmaz (G1/G10); gap runtime'da kapatılmadıkça ilgili faz `CAPABILITY_GAP` döner.

Sayısal değerler sözleşme sabitidir (token bütçeleri, friction tekrar eşiği) veya tahmin etiketi taşır (`[ESTIMATED]`); hiçbir ölçüm iddiası yoktur.

## QA Self-Report (bağımsız denetim DEĞİLDİR)

```json
{
  "artifact": "superagent/05_skills/skill_factory.md",
  "track": "STANDARD", "min_score": 32,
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
  "total": 38, "max": 40, "status": "BAŞARILI",
  "partials": [
    {"id": "Q3", "reason": "Faz 4 oracle karşılaştırması ve friction deposu şeması kanonik dosyada tanımlı değil; uygulama için harness desteği gerekiyor (CAPABILITY_GAP olarak beyan edildi)."}
  ],
  "note": "Model self-report; nihai hüküm bağımsız denetçiye aittir (G7)."
}
```
