---
name: skill_factory
description: Use when a new reusable capability must be produced, tested, and maintained as a model-agnostic skill. Propose-only: never writes skill files without human approval.
metadata:
  crossmind_invocation: orchestrator_only
  crossmind_track: STANDARD
  crossmind_version: 1.3.0
  crossmind_skill_type: discipline | technique | pattern | reference
---

# SKILL — SKILL FACTORY (Propose-Only Üretim Hattı)

**skill_id:** SKL-META-001 | **Versiyon:** 1.3.0 | **Track:** STANDARD
**Bağımlılık:** USF (`MASTER_FABRIKA.md` / Universal Skill Format), `GUARDRAILS.md` (G1, G3, G5, G7, G9, G10, G11), `QA_GATE.md`, `TOOLS.md`, `superagent/07_eval/EVAL_PROTOCOL.md` (B24-B27)
**Kaynak dayanak:** agentskills.io spec (frontmatter + progressive disclosure), mattpocock SKILL-MECHANICS (dar description, tetikleyici netliği), COG SKILL-DISTILLATION (exploration → distillation → evolution → validation), obra/superpowers @22f0b46 v7.0.2 (`skills/writing-skills/SKILL.md`, `references/testing-skills-with-subagents.md`, `references/bulletproofing.md`, `AGENTS.md`) — G-F10 rewrite, G-F17…G-F21, Faz 0, RED fazı

---

## Amaç

İhtiyaç doğduğunda, **onaysız kalıcı yazma yapmadan** (propose-only), model-agnostik ve USF uyumlu skill üretmek. Fabrika bir skill'i doğrudan diske yazmaz; **öneri paketi** üretir, insan onayı sonrası maintainer tek yazar olarak yazar (G11).

## Kapsam

- **IN-Scope:** yeni skill taslağı, mevcut skill'in yama önerisi, router skill üretimi, healing karar ağacı, self-contained recipe'ler, doğrulama koşumu.
- **OUT-of-Scope:** onaysız dosya yazma/silme, executor'ın skill dosyasını düzenlemesi, kanonik dışı yetenek uydurma, otomatik merge, QA Gate bypass.

## Tür Sınıflandırma Özeti

Her skill Faz 0'da dört tipten birine atanır: `discipline`, `technique`, `pattern`, `reference`. Yalnız `discipline` tipi RED-GREEN-REFACTOR yolundan geçer; diğer üç tip COG distillation (Faz 1-4) yolunu izler. Tip, çıktıda `metadata.crossmind_skill_type` olarak taşınır. Ayrıntı: aşağıdaki **Faz 0** ve **RED FAZI** bölümleri.

## Invocation Control (USF `invocation_control`)

| Alan | Değer |
|---|---|
| `mode` | `orchestrator_only` |
| `metadata.crossmind_invocation` | `orchestrator_only` |
| `fallback_guarantee` | `PROMPT_ONLY` — harness native kilit yoksa dar `description` + router skill deseni uygulanır |
| `capability_gap` | `[CAPABILITY_GAP: native_invocation_lock]` |

`orchestrator_only` skill'i model kendi inisiyatifiyle çağıramaz; yalnızca orkestrasyon düğümü (`STAGE 3.5`) tetikler. Native kilit yoksa modelin skill'i kendiliğinden çağırması **engellenemez**, sadece prompt düzeyinde caydırılır; bu durum beyan edilir (G10).

## Faz 0: Tür Sınıflandırma (Exploration'dan ÖNCE)

Üretilecek her skill dört tipten BİRİNE atanır. Atama yapılmadan Faz 1 başlamaz.

| Tip | Tanım | Üretim Yolu |
|---|---|---|
| `discipline` | Ajan kuralı bilir ama baskı altında atlar; ihlal davranışsaldır | **RED-GREEN-REFACTOR** (aşağıdaki A2) |
| `technique` | Tekrarlanabilir yordam; nasıl yapılacağını adımlar | COG distillation (Faz 1-4) |
| `pattern` | Tekrarlayan yapı/şablon; tanıma + uygulama | COG distillation (Faz 1-4) |
| `reference` | Bilgi kaynağı; retrieval + uygulama + gap testi ile sınanır | COG distillation (Faz 1-4) |

Tip beyanı, skill çıktısında `metadata.crossmind_skill_type` alanı olarak taşınır (zorunlu).

Sınıflandırma kuralı:

- Tip belirsizse `reference` varsayılanı kullanılmaz; tip `[ASSUMPTION: ...]` ile beyan edilir ve varsayım gerekçelendirilir (G1).
- Yanlış tip seçimi test yöntemini de yanlışlar: `discipline` skill'i yalnız pressure senaryosuyla, `reference` skill'i yalnız retrieval/gap testiyle doğrulanır (`EVAL_PROTOCOL.md / B25`).
- Gerekçe: `discipline` skill'i çıktı şeklini düzeltmez, ihlali durdurur; şekil hatası için yazılan yasak listesi disiplin skill'inde de yanlış formdur (`G-F10`).

## RED FAZI (yalnız `discipline` tipi — Iron Law)

**NO SKILL WITHOUT A FAILING TEST FIRST** — yeni skill yazımında VE mevcut skill editlenmesinde geçerlidir.

1. Pressure senaryosunu skill **YOKKEN** koş (baseline).
2. Gözlenen hataları ve rasyonalizasyonları **VERBATIM** kaydet (yeniden yazma, özetleme).
3. Baseline hata göstermiyorsa: **DUR, skill yazma.** Düzeltilecek davranış yoksa guidance yazmak gürültü üretir (`EVAL_PROTOCOL.md / B24` no-guidance control kuralı).
4. Skill'i testten önce yazmışsan: sil, RED fazından baştan başla.

Gerekçe: baseline hatası olmadan yazılan disiplin kuralı, çözülmemiş bir sorunun çözümü gibi sunulur; ölçülemeyen iyileştirme iddiası üretir (G1/G6).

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

### Toplu Üretim Yasağı (Faz 4 sonu)

Birden fazla skill tek turda üretilip topluca test EDİLEMEZ.
Her skill kendi RED-GREEN-REFACTOR döngüsünü tamamlamadan sıradakine geçilmez.

Gerekçe: toplu üretimde tek bir başarısız skill'in etkisi diğerlerinin sonucuna karışır; hangi guidance'ın hangi hatayı düzelttiği ayrıştırılamaz (`EVAL_PROTOCOL.md / B24` tek-değişken kuralı). Batch ayrıca `G-F12` overfitting teşhisini imkânsız kılar.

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
  "version": "1.3.0",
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
    {"id": "Q3", "reason": "Faz 4 oracle karşılaştırması ve friction deposu şeması kanonik dosyada tanımlı değil; ayrıca RED fazı pressure senaryosu ve G-F21 provenance_env toplama için harness desteği gerekiyor (CAPABILITY_GAP olarak beyan edildi)."}
  ],
  "note": "Model self-report; nihai hüküm bağımsız denetçiye aittir (G7). Bu blok G-F1…G-F8 dönemine ait tarihsel kayıttır; v1.3.0 kapsamı için güncel rapor dosya sonundaki bölümdedir."
}
```

---

## Genişletilmiş Guardrail Seti (G-F9 … G-F16)

Bu bölüm G-F1…G-F8'e EK'tir; mevcut kurallar yürürlükte kalır. Değerlendirme tarafı `superagent/07_eval/EVAL_PROTOCOL.md` (D-82) ile eşleşir.

### G-F9 — ToS / ETİK SINIR

Skill talimatı CAPTCHA veya anti-bot atlatma, login duvarı aşma, `robots` ihlali içeremez.
Rakip/piyasa izleme iddiası yalnızca public API, RSS veya kullanıcının kendi follow-listesi ile sınırlıdır.
Gerekçe: `MASTER_FABRIKA / DIŞ KAYNAK KAPASİTE BEYANI` ve G8 copyright-safe analiz sınırı; erişim kontrolü aşımı yasal risk üretir.
İhlal → öneri paketi `BLOCKED`, skill teslim edilmez.

### G-F10 — FORM-HATA EŞLEŞMESİ / GEREKÇE

Kural yazılmadan ÖNCE baseline hata tipi sınıflandırılır (Faz 0 + RED). Form tipe göre seçilir:

| Baseline hata tipi | Doğru form | Yanlış form |
|---|---|---|
| Disiplin ihlali (kuralı biliyor, baskı altında atlıyor) | Yasak + rasyonalizasyon tablosu + red flags | Pozitif reçete |
| Şekil hatası (çıktı biçimi yanlış) | Pozitif reçete/kontrat; çıktının ne OLDUĞUNU parçaları sırasıyla söyle | Yasak listesi |
| Atlanan öge (üretilen şeyde zorunlu parça yok) | Şablonda `REQUIRED` alan/slot | Düz metin hatırlatma |
| Koşula bağlı davranış | Gözlenebilir yükleme bağlı koşullu kural | Koşulsuz kural + muafiyet maddesi |

- Disiplin ihlalinde all-caps/imperatif DOĞRU formdur (bkz. `G-F18`).
- Her kural gerekçesini `## Neden` başlığı altında taşır.
- Mevcut `G1`-`G11` SİLİNMEZ: disiplin tipindedirler, dolayısıyla yasak formları korunur; her birine `## Neden` eklenir.
- Bu kural, `G-F16`'nın (form-hata eşleşmesi) genişletilmiş halidir ve onu yürürlükten kaldırır; iki kural birlikte uygulanmaz.

## Neden

Hata tipiyle eşleşmeyen form hatayı düzeltmez: şekil hatasına yasak listesi vermek doğru formu öğretmez, disiplin ihlaline reçete vermek ihlali durdurmaz. Yanlış formda yazılan kural her koşuda `friction` üretir (Faz 3) ve `G-F12` overfitting guard'ını gereksiz `MUST` birikimine iter.

### G-F11 — SCRIPT-BUNDLING TETİKLEYİCİSİ

Faz 3'te transcript'ler okunur.
Ölçüt gözlemdir: **≥2 test aynı yardımcı script'i bağımsız ürettiyse**, o iş `scripts/` altına gömülür ve talimattan çıkarılır.
Gerekçe: tekrarlanan yardımcı kod talimatta bırakılırsa her koşuda yeniden üretilir; determinizm düşer, token maliyeti artar (PER-04).
Bu kuralın ürettiği her script `EVAL_PROTOCOL.md / B20 SCRIPT SECURITY GATE`'ten geçmeden paketlenemez.
Tetiklenme sayısı tahmin edilmez; transcript sayımıyla kanıtlanır.

### G-F12 — OVERFITTING GUARD

Skill yalnızca test örneklerinde çalışıyorsa geçersizdir.
Düzeltme yönü daraltıcı yeni `MUST` eklemek değil, **çerçeveyi değiştirmektir** (yeniden formülasyon, farklı anchor seti, farklı recipe sınırı).
Gerekçe: örnek-bazlı yama görünür testte skoru yükseltir, holdout'ta düşürür; `EVAL_PROTOCOL.md / B14` optimizer körlüğü bu yüzden zorunludur.
Teşhis referansı: `EVAL_PROTOCOL.md / B7` — `NON_DISCRIMINATING` desen birikimi overfitting sinyalidir.

### G-F13 — İNSAN ÖNCE SIRALAMASI

Çıktılar insana gösterilmeden model kendi değerlendirmesini yazmaz.
Gerekçe: model kendi çıktısını değerlendirdiğinde bağlam kirlenir; self-report, insan görüşünün yerine geçemez.
Uygulama: `QA Self-Report` bloğu her zaman "bağımsız denetim DEĞİLDİR" notu taşır ve G7 uyarınca nihai hüküm denetçiye bırakılır.

### G-F14 — TEKLİ KAYNAK (Single Source)

Canonical kısıtlar (G1-G11) skill gövdesine KOPYALANMAZ; pointer ile referans verilir.
Skill = **vocabulary** (bu skill'e özgü terim, yordam, örnek); `MASTER_FABRIKA` = **grammar** (değişmez kısıtlar).
Gerekçe: kopyalanan kısıt canonical değiştiğinde bayatlar ve iki farklı doğruluk kaynağı üretir (G2 anti-ambiguity ihlali).
İhlal → öneri paketi düzeltilir; kopya blok silinip pointer ile değiştirilir.

### G-F15 — RETRO YÖNLENDİRMESİ (Hata Tipine Göre Düzeltme Aracı)

| Hata tipi | Örnek | Düzeltme aracı |
|---|---|---|
| Mekanik hata | Format bozuk, şema ihlali, alan eksik | Deterministik kontrol (script / linter) |
| Muhakeme hatası | Ton kayması, kapsam aşımı, yanlış öncelik | Yazılı standart (kural metni + gerekçe) |

Gerekçe: mekanik hatayı prose ile, muhakeme hatasını script ile düzeltmeye çalışmak ikisini de çözmez. Deterministik kapı `EVAL_PROTOCOL.md / B21`'dir.

### G-F16 — FORM-HATA EŞLEŞMESİ

| Hata formu | Tanım | Doğru müdahale formu |
|---|---|---|
| Disiplin ihlali | Baskı/acele altında kuralı aşma | Yasak listesi + rasyonalizasyon tablosu + red flag'ler |
| Şekil hatası | Çıktı biçimi, şema, yapı kusuru | Pozitif reçete / kontrat |

Gerekçe: disiplin ihlaline yalnız reçete vermek ("şöyle yap") ihlali durdurmaz; ihlalin kendisi ve mazeret kalıbı adlandırılmalıdır. Şekil hatasına yasak listesi vermek ise gereksiz negatif yük üretir ve doğru formu öğretmez.
**Durum:** Bu kural `G-F10` (yeniden yazılmış form) içine alınmıştır. Uygulamada öncelik `G-F10`'dadır; bu blok tarihsel referans olarak korunur, ayrı bir yükümlülük doğurmaz.

### G-F17 — NUANCE CLAUSE YASAĞI

Kazanan reçeteye eklenmiş tek bir nuance/muafiyet clause tutarlılığı bozar (superpowers ölçümü: consistent → noisy [UNVERIFIED]).

- Gerçek istisna, reçeteye eklenmiş madde DEĞİL, kendi gözlenebilir koşullu kuralıdır.
- Muafiyet maddesi scope belirlemez; çıktıyı yine bastırır (model muafiyeti ana kurala tercih eder).
- Doğru form: `IF koşul X THEN kural A ELSE kural B` — iki dal da gözlenebilir.

## Neden

Eklenmiş nuance, kuralı "çoğunlukla geçerli" hale getirir; ajan belirsizlikte muafiyet dalını seçer ve ana kural etkisizleşir. `EVAL_PROTOCOL.md / B27` "hybrid approach" gözlemi bu bozulmanın ölçülebilir işaretidir.

### G-F18 — LETTER = SPIRIT (Temel İlke)

**"Violating the letter of the rules is violating the spirit of the rules."**

- `discipline` tipi skill'lerde bu ilke gövdenin ERKEN bölümünde yazılır.
- Gerekçe: tek cümle, bir rasyonalizasyon sınıfının tamamını keser ("kural bunu söylemiyordu" savunmasını geçersiz kılar).
- Bu ilke `G-F10` disiplin formunun parçasıdır; şekil hatası içeren skill'de kullanılmaz (orada pozitif reçete gerekir).

## Neden

Kural metni hiçbir zaman tüm ihlal biçimlerini sayamaz; saymaya çalışmak `G-F17` nuance birikimine yol açar. İlke, sayılamayan ihlalleri tek cümleyle kapsar.

### G-F19 — SCRIPT INVOCATION (Çağrı Biçimi)

Bundled script'ler prose içinde **interpreter ile** çağrılır:

```text
bash scripts/tool.sh
node scripts/tool.js
python scripts/tool.py
```

Çıplak yol (`scripts/tool.sh`) YASAK.

## Neden

Bazı packager'lar exec bit'ini soyar; çıplak çağrı `Permission denied` üretir ve skill çalışmaz halde teslim edilir. Interpreter öneki exec bit'ine bağımlılığı kaldırır.

Bu kural `EVAL_PROTOCOL.md / B20` kapsamındaki script'lere uygulanır; script'in kendisi B20 lint'inden geçmeden paketlenemez.

### G-F20 — DESCRIPTION KOMPOZİSYONU

| Mod | Description içeriği | Yasak |
|---|---|---|
| `model_allowed` | "Use when..." + somut trigger'lar + ihlal belirtileri (temptation symptoms) | Workflow/adım özeti |
| `user_only` | İnsan için tek satır, trigger'sız | Trigger listesi, workflow özeti |

- Yetenek adı noun-phrase olarak serbesttir.
- `description` ≤1024 karakter; `<` ve `>` karakteri içeremez (`EVAL_PROTOCOL.md / B18`).

## Neden

Workflow/adım özeti description'a yazılırsa ajan özeti okuyup gövdeyi atlar; skill gövdesi hiç yüklenmez. Temptation symptoms (ihlal belirtileri) ise tetiklemeyi gövde yüklemeden doğru yapar (`EVAL_PROTOCOL.md / B12` description izolasyonu).

### G-F21 — ORIGIN + PROVENANCE

Her üretilen skill iki alan taşır:

```yaml
origin: observed_failure | preventive | documented_practice
provenance_env:
  model: "<model id>"
  harness: "<harness>"
  harness_version: "<version>"
  plugins: []
```

## Neden

Documentation'dan muhakeme edilen içerik, gerçek oturumdan gelen içerikten daha yüksek kanıt çıtasına tabidir (`superpowers AGENTS.md`). `documented_practice` origin'li iddia, `observed_failure` origin'line göre daha güçlü kanıt ister; aksi halde ölçülmemiş tavsiye ölçülmüş bulgu gibi sunulur (G1).

`provenance_env` alanı olmadan `origin` doğrulanamaz → öneri paketi `BLOCKED` (G9).

## Ek Capability Gaps (G-F9…G-F21 kapsamı)

- `[CAPABILITY_GAP: script_sandbox_runtime]` → G-F11'in ürettiği script'ler için sandbox koşum ortamı kanonik dosyada tanımlı değil; sandbox yoksa script teslim edilmez (`EVAL_PROTOCOL.md / B20`).
- `[CAPABILITY_GAP: static_lint_runtime]` → B20 yasak-desen taramasının otomatik koşumu için lint harness desteği doğrulanmadı; manuel tarama zorunlu kalır.
- `[CAPABILITY_GAP: tos_policy_checker]` → G-F9 kapsamında ToS/robots ihlalinin otomatik tespiti için canonical checker tanımlı değil; değerlendirme insan/denetçi beyanına dayanır.

Eksik yetenek varmış gibi sunulmaz (G1/G10); gap runtime'da kapatılmadıkça ilgili kural `CAPABILITY_GAP` döner.

- `[CAPABILITY_GAP: pressure_scenario_harness]` → RED fazının pressure senaryolarını otomatik koşacak harness kanonik dosyada tanımlı değil; baseline ve verbatim kayıt manuel yürütülür.
- `[CAPABILITY_GAP: skill_type_enforcement]` → `metadata.crossmind_skill_type` alanının runtime tarafından zorunlu kılınması doğrulanmadı; yokluk varsayılanı tipe atama DEĞİL, `[CAPABILITY_GAP]` döner.
- `[CAPABILITY_GAP: provenance_env_collector]` → `G-F21` `provenance_env` alanlarının (model, harness, harness_version, plugins) otomatik toplanması doğrulanmadı.
- `[CAPABILITY_GAP: temptation_symptom_corpus]` → `G-F20` description'da kullanılacak ihlal belirtisi (temptation symptom) korpusu kanonik dosyada tanımlı değil.

## QA Self-Report — v1.3.0 (bağımsız denetim DEĞİLDİR)

```json
{
  "artifact": "superagent/05_skills/skill_factory.md",
  "version": "1.3.0",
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
    {"id": "Q3", "reason": "RED fazı pressure koşumu, skill_type enforcement ve provenance_env toplama için harness desteği kanonik dosyada tanımlı değil; 4 gap olarak beyan edildi."}
  ],
  "errata_check": {
    "E1": "skorlar yalnız 5/3/0",
    "E2": "gap'ler gövde + listede",
    "E3": "tüm tahminler [ESTIMATED] veya [UNVERIFIED] etiketli",
    "E4": "kaynak atfı obra/superpowers @22f0b46 v7.0.2",
    "E5": "satır sayısı = disk"
  },
  "note": "Model self-report; nihai hüküm bağımsız denetçiye aittir (G7)."
}
```
