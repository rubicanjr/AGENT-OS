---
name: skill_ops_playbook
description: "This skill should be used when herhangi bir Kilo/PowerShell oturumunda hata, kesinti, limit sapmasi veya yanlis beyan yasanirsa; olayi kaydeder ve tekrarini onleyen kurali terfi ettirir."
version: 2.0.0
license: internal
skill_type: reference
precedence_policy: system_gt_user_gt_tool
verbosity: concise
platforms: []
---

# SKILL OPS PLAYBOOK (D-112)

**skill_id:** SKL-OPS-001 | **Track:** STANDARD | **Arac:** `tools/incident_log.py` | **Kural metni:** `superagent/00_charter/OPS_PLAYBOOK.md` (pointer, G-F14)

Ogrenme = **kural terfisi**. Bu skill kendi kodunu/skill metnini yeniden yazmaz (G7/G10); olayi kaydeder, siniflandirir, tekrar esiginde kural taslagi cikarir. Terfi kapisi insandadir.

## When to Use

- PowerShell/Kilo/model/tool yuzeyinde bir hata veya kesinti yasandiysa.
- Satir limiti, skor formati veya kanit beyani sapmasi tespit edildiyse.
- Ayni hata ikinci kez gorulduyse (recurrence >= 2 → terfi adayi).
- Yeni oturum basinda `brief_header()` ile zorunlu onlemler alinacaksa.

## Scope Ladder

1. **Var mi?** — `OPS_PLAYBOOK.md`'de ayni sinif icin kural var mi? Varsa tekrar kaydet, yeni kural acma.
2. **Kodda mi?** — `incident_log.classify()` sinifi zaten atiyor mu? Elle sinif yazma.
3. **stdlib?** — `json` + `time` yetiyor; bagimlilik eklenmez.
4. **Kurulu mu?** — Kayitli sinif 10 tohumdan biri mi (INC-01..INC-10)? Degilse INC-00.
5. **Tek satir?** — Tek `record()` cagrisi yeterli mi?
6. **Minimum?** — Yeni sinif yalniz olculmus olayla; uydurma sinif yok.

## Procedure

1. `record(symptom, decision_ref, surface)` → `incidents.jsonl`'a append (sema 11 alan).
2. `classify(symptom)` → deterministik keyword eslesmesi; bilinmeyen → `INC-00 UNKNOWN`.
3. `bump(class_id)` → `recurrence_count`; >= 2 ise `promote()` tek `DRAFT` satiri yazar (idempotent).
4. `activate(rule_id, approved_by)` → insan onayi; `approved_by` bos ise REJECTED.
5. `brief_header()` → yalniz `ACTIVE` kurallar "ZORUNLU ONLEMLER" blogu; `DRAFT` enjekte edilmez; `requires_payment=true` model gecerse routing uyari satiri eklenir.
6. Rewrite/silme denemesi → guard REJECTED (append-only).

## Pitfalls (10 sinif)

| class_id | Tuzak |
|---|---|
| INC-01 | Dotnet/`AppendAllText` cwd'ye goreli yol → dosya yanlis yere yazilir. |
| INC-02 | `<...YOL>` yer tutucusunu literal yapistirmak. |
| INC-03 | Ayni karar satirini iki kez log'a eklemek (K2 BULGU). |
| INC-04 | CLI argumanini `usage()` disi formatta vermek. |
| INC-05 | Baglanti kopunca modeli donguye sokmak. |
| INC-06 | Satir limitinin tam sinirinda teslim etmek. |
| INC-07 | QA skorunda 4 yazmak veya `total != sum`. |
| INC-08 | Grep'te TR/EN karakter yuzunden yanlis eslesme. |
| INC-09 | Odeme duvari olan modeli "Free" saymak (gpt-6-luna). |
| INC-10 | Olculmemis sayiyi olcum gibi log'a yazmak. |

## Deliverables

```json
{
  "REQUIRED": {
    "skill_id": "SKL-OPS-001",
    "incident_kaydi": {"incident_id": "INC-EVT-*", "class_id": "INC-01..INC-10|INC-00",
                       "surface": "powershell|kilo|model|tool", "status": "OPEN"},
    "kural_terfi_kaydi": {"rule_id": "RULE-INC-*", "status": "DRAFT|ACTIVE", "approved_by": "string"},
    "lint_status": "PASS"
  },
  "OPTIONAL": {"recurrence_count": "int", "routing_warning": "string"}
}
```

## Verification

- [ ] `python tools/incident_log.py --self-test` → I1..I12 `[OK]`, exit 0
- [ ] `python tools/skill_lint.py superagent/05_skills/skill_ops_playbook.md` → `status: PASS`
- [ ] `bump()` ikinci tekrarda tek `DRAFT` satiri yazar (idempotent)
- [ ] `brief_header()` cikitisinda `RULE-*` DRAFT satiri yok
- [ ] `--activate` bos `approved_by` ile REJECTED doner
- [ ] `python tools/independent_audit.py --decision D-112 ...` K2 tek karar satiri

## Never-Cut Listesi

- Append-only guard (rewrite/silme reddi) ve insan onay kapisi.
- DRAFT'larin brief'e girmemesi; ACTIVE kural zorunlulugu.
- 10 tohum kuralin DRAFT baslamasi; gecmis incident uydurulmaz.
- Capability gap beyani (4 gap) — olculmemis yetenek olculmus gibi sunulmaz.

## End-of-Reply Report

```text
atladım: <scope ladder'da atlanan basamak veya "yok">
risk:    <atlamanin olası etkisi veya "yok">
```

## Capability Gaps

- `[CAPABILITY_GAP: llm_root_cause]` — classify keyword tabanli; semantik kok neden yok.
- `[CAPABILITY_GAP: auto_fix]` — Kurallar oneri uretir; kodu otomatik degistirmez.
- `[CAPABILITY_GAP: cross_session_sync]` — Tek repo `incidents.jsonl`; coklu makine yok.
- `[CAPABILITY_GAP: network_probe]` — Model erisimi canli prob edilmez; odeme duvari manuel.
