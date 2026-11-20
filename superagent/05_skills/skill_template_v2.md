---
name: skill_template_v2
description: "This skill should be used when authoring or migrating a superagent skill to template v2."
version: 2.0.0
license: internal
skill_type: reference
precedence_policy: system_gt_user_gt_tool
verbosity: concise
platforms: []
---

# SKILL TEMPLATE v2 (D-104)

**skill_id:** SKL-META-002 | **Track:** STANDARD | **Kanonik kısıtlar:** `skill_factory.md` (pointer, G-F14)

Bu dosya **şablon ve sözleşme** taşır; kural metni taşımaz. Mevcut 4 skill v1'dir; migrasyon **ZORUNLU DEĞİLDİR** (`[CAPABILITY_GAP: skill_migration_runtime]`).

## When to Use

- Yeni skill üretilirken (Faz 2 distillation çıktısı bu şablonla yazılır).
- Legacy v1 skill gönüllü olarak v2'ye taşınırken.
- `tools/skill_lint.py` FAIL döndürdüğünde düzeltme rehberi olarak.

## Tür: İki Uç

| Tür | `skill_type` | `description` | Gövde odağı |
|---|---|---|---|
| Referans/şablon | `reference` | **Tetikleme cümlesi zorunlu** ("This skill should be used when the user asks to…") | Bilgi + şema + adım |
| Davranışsal | `behavioral` | Kısa description izinli (tetikleme kalıbı zorunlu değil) | Yargı rehberi + ret + kontrol |

`behavioral` türünde `Procedure` yerine `Judgment Guide` serbest; ancak `When to Use`, `Deliverables`, `Verification` **zorunlu**. `name` immutable slug'dır; rename gövdede `renames` map'i ile beyan edilir.

## Frontmatter Şeması

```yaml
name: kebab_or_snake_slug          # immutable; rename = renames map
description: "..."                 # <=280 karakter; reference icin tetikleme cumlesi
version: 2.0.0                     # semver, zorunlu
license: internal                  # zorunlu
skill_type: reference|behavioral   # zorunlu; enum disi -> FAIL
precedence_policy: system_gt_user_gt_tool  # sabit; yoksa bu deger
verbosity: concise|normal          # sozlesme; yoksa concise
platforms: []                      # opsiyonel; kaydedilir, kosumda filtrelenmez
```

**Şema bütçesi:** description ≤280 karakter, frontmatter toplam ≤1024 bayt. Aşım context rot üretir → lint FAIL. Sayısal sınırlar sözleşme sabitidir, ölçüm değildir.

## Scope Ladder (6 basamak)

Her iş için sırayla sor; ilk EVET'te dur:

1. **Var mı?** — Repoda mevcut dosya/araç zaten çözüyor mu?
2. **Kodda mı?** — Mevcut fonksiyon/CLI bunu yapıyor mu?
3. **stdlib?** — Python stdlib (veya dilin stdlib'i) yeterli mi?
4. **Kurulu mu?** — Halihazırda kurulu bağımlılık işi görüyor mu?
5. **Tek satır?** — Tek satır/shell komutuyla çözülür mü?
6. **Minimum?** — Yalnız bu durumda yeni kod; en küçük çalışan biçim.

Atlanan basamak varsa gerekçesi `End-of-Reply Report`'ta yazılır.

## Procedure (reference türü)

1. `skill_id` + tür ata; `skill_type` frontmatter'a yazılır.
2. Anchor setini doğrula; doğrulanmamış varsayım `[ASSUMPTION: …]` taşır.
3. Gövdeyi bu şablon sırasıyla doldur; detay `references/`'a itilir.
4. `Deliverables` bloğuna **zorunlu alan şeması** yaz (en az 1 alan).
5. `python tools/skill_lint.py <skill.md>` → PASS olmadan teslim yok.
6. `python tools/skill_lint.py --evals-stub <skill.md>` → evals iskeleti üret.

## Pitfalls

- Tetikleme cümlesi yerine workflow özeti yazmak → ajan özeti okur, gövde yüklenmez.
- `Deliverables`'ı serbest metin bırakmak → lint FAIL (şema zorunlu).
- Şema bütçesini "gerekli istisna" ile aşmak → context rot; böl, taşıma yap.
- Legacy v1 skill'i zorla migrate etmek → kapsam dışı; yalnız gönüllü.

## Deliverables

```json
{
  "REQUIRED": {
    "skill_id": "SKL-*",
    "skill_type": "reference|behavioral",
    "template_version": "v2",
    "description_trigger": "string (reference icin zorunlu)",
    "sections": ["When to Use", "Deliverables", "Verification"],
    "lint_status": "PASS"
  },
  "OPTIONAL": {"evals_stub_path": "string", "renames": "object"}
}
```

## Verification

- [ ] `python tools/skill_lint.py <skill.md>` çıktısı `status: PASS`
- [ ] `description` ≤280 karakter, frontmatter ≤1024 bayt
- [ ] Zorunlu bölümler mevcut: When to Use, Deliverables, Verification
- [ ] `Deliverables` bloğunda en az 1 zorunlu alan var
- [ ] `precedence_policy` = `system_gt_user_gt_tool`

## Never-Cut Listesi

- Tetikleme cümlesi (reference) ve `skill_type` alanı.
- `Deliverables` şeması ve `Verification` kontrol listesi.
- `precedence_policy` (system > user > tool results) beyanı.
- Capability gap beyanı — ölçülmemiş yetenek ölçülmüş gibi sunulmaz.

## End-of-Reply Report

```text
atladım: <scope ladder'da atlanan basamak veya "yok">
risk:    <atlamanın olası etkisi veya "yok">
```

## Capability Gaps

- `[CAPABILITY_GAP: skill_migration_runtime]` → Mevcut 4 skill v2'ye otomatik göçürülmez; manuel.
- `[CAPABILITY_GAP: evals_stub_executor]` → İskelet üretilir; koşum `eval_runner.py`'a bağlanmaz.
- `[CAPABILITY_GAP: platform_filtering]` → `platforms` kaydedilir, koşumda filtrelenmez.
Eksik yetenek varmış gibi sunulmaz; gap kapatılmadıkça ilgili alan `CAPABILITY_GAP` döner.
