---
name: yordam
description: "This skill should be used when bir AGENT OS karari (D-NNN) acilirken, yazilirken, incelenirken ya da yeni bir builder harness devreye alinirken: olcum disiplini, faz runbook'u, review yordami ve harness denetimi icin dogru reference dosyasina yonlendirir."
version: 1.0.0
license: internal
skill_type: reference
precedence_policy: system_gt_user_gt_tool
verbosity: concise
platforms: []
---

# YORDAM — AGENT OS karar yordami (D-178)

Bu skill kural metni TASIMAZ; duruma gore dogru reference dosyasina yonlendirir.
Kurallarin kendisi `references/` altindadir; oradaki metin ARCHITECT ciktisidir (D-178, TRAP-C).

## Hangi durumda hangi reference okunur

| Durum | Okunacak dosya |
|---|---|
| Olcum yapmadan once; bir iddia, tarama ya da "olctum" beyani yazmadan once | `references/olcum_disiplini.md` (R1–R8) |
| Yeni bir karar (D-NNN) acilirken — Faz A brief'i yazilmadan once | `references/faz_runbook.md` |
| Faz B'de builder olarak calisirken; durma kosulu gerektiginde | `references/faz_runbook.md` |
| Bagimsiz review yapmadan once; review kaydi (`D-NNN-review.json`) yazilmadan once | `references/review_yordami.md` |
| Mutasyon rutini kosulurken; bulgu seviyesi verilirken | `references/review_yordami.md` |
| Yeni bir builder harness'i (ajan, CLI, plugin) devreye almadan once | `references/harness_denetimi.md` |

## When to Use

Yukaridaki tablo: bir karar acmadan, review yapmadan ya da harness devreye almadan ONCE ilgili reference okunur. Durum tabloda yoksa bu skill kullanilmaz.

## Verification

Dogru kullanimin olcumu: yonlenen reference dosyasi gercekten acilip bastan sona okundu mu (dosya yolu + satir sayisi raporda); okunmadan yazilan brief/review/rapor bu skill'in kapsamina girmemis sayilir.

## Deliverables

- secilen_reference: dosya yolu (tablodaki dort reference'tan biri)
- okundu: komut + cikis kodu

## Kullanim kurali

1. Tablodaki durumla karsilasinca ilgili dosyayi **bastan sona** oku; ozetleme.
2. Reference ile brief celisirse brief degil, depo olculur; celiski rapora yazilir.
3. Bu skill `SKILL_REGISTRY.md`'ye bu kararda EKLENMEMISTIR (ayri karar).
