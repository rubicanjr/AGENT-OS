# D-220 · İnceleme kaydı modeli

Taban `bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a`. Operatör kararı 2026-12-20.

## Değişiklik
AGENTS.md §1b: "kaydi kullanici commit eder, BUILDER yazmaz" yerine kayıt = bağımsız inceleyici oturumunun bayt değişmemiş çıktısı;
BUILDER operatör yetkisiyle commit edebilir ve beyan eder; güven çapası operatörün merge kararı. Kod değişmedi.

## Yerel kanıt (BUILDER ölçümü)
- brief_precheck BULGU=0; verifier_copy_check PASS.

## CAPABILITY GAP
[CAPABILITY_GAP: review_provenance] Kayıt kökeni mekanik kanıtlanmıyor.

## Dosyalar

| Yol | Satır / sınır | SHA-256 |
|---|---:|---|
| AGENTS.md | 138/140 | 5aa816958021c9ee33512814251852388eba70d020a4d4e5149bd911e643eaee |
| superagent/03_briefs/D-220_BRIEF.md | 51/70 | ae1e4fc06b42ca48c7fb2d79520d197d84882ba99fac346ce07773d8f3c85651 |
| superagent/03_briefs/D-220_allowlist.json | 40/40 | 9653ad52299b2a7bc260c0ba4f09f5983db229260cf7538e7a82f69f9171756b |
| scripts/office_verifier_d220.ps1 | 113/125 | 8bfd462f57788d9e3a819788d6c70a111f92838245ea5c01169a6dae796b7aea |
| superagent/04_docs_memory_context/qa_reports/D-220.json | 7/28 | 43572cef85a1799344640a2e0eb500619aca5ee17b84e21d2e1f51e1e61590a0 |
