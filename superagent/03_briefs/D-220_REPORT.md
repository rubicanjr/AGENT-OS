# D-220 · İnceleme kaydı modeli

Taban `bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a`. Operatör kararı 2026-12-20.

## Değişiklik
AGENTS.md §1b: "kaydi kullanici commit eder, BUILDER yazmaz" yerine kayıt = bağımsız inceleyici oturumunun bayt değişmemiş çıktısı;
BUILDER operatör yetkisiyle commit edebilir ve beyan eder; güven çapası operatörün merge kararı. Kod değişmedi.

## Yerel kanıt (BUILDER ölçümü)
- brief_precheck BULGU=0; verifier_copy_check PASS.

## CAPABILITY GAP
[CAPABILITY_GAP: review_provenance] Kayıt kökeni mekanik kanıtlanmıyor.

## 20 Aralık delta (DeepSeek `1897d20` incelemesi: YÜKSEK 1, ORTA 2, DÜŞÜK 3)
- Y-1: brief'teki telafi cümlesi var olmayan mekanik bağ ima ediyordu (`dsh_session` gate'te ölçülmüyor). "Operatörün merge kararı dışında mekanik telafi YOK" olarak düzeltildi; mekanik bağ D-222 (#75).
- O-1: `ROLE_SEPARATION.md` satır 68 ve 93, `REVIEW_BRIEF_TEMPLATE.md` satır 38 aynı kurala hizalandı (satır 68'deki eksik `deepseek` kimliği D-218 ile tutarlı hale getirildi).
- O-2: kapanış yollarına limit. İzin dosyası limiti 40 → 60 (bu PR'da yeni dosya; supersession beyanı).
- D-1: dış ön inceleme sayıları UNVERIFIED işaretlendi. D-2: CI'da ölçülecek. D-3: tablo tamamlandı.
- Yerel: `brief_precheck` BULGU=0, `verifier_copy_check` PASS, `review_prep --self-test` exit 0.

## 20 Aralik ucuncu delta (DeepSeek `6290668` incelemesi: YUKSEK 1, ORTA 3, DUSUK 3)
- O-1 tamamlandi: satir 73 uc job (ubuntu/windows/gate), satir 76/80/93 kimlik listesi yerine `REVIEWER_REGISTRY.json` `kritik: true` defter atfina cevrildi.
- Y-1 politikaya dair (operator hükmü): kayit kokeninin mekanik kanitlanamadigi `review_provenance` gap'i olarak beyanli; kalici cozum D-222 (#75).

## Dosyalar

SHA-256 git blob içeriğinden (LF). Rapor kendi özetini içermez.

| Yol | Satır / sınır | SHA-256 |
|---|---:|---|
| AGENTS.md | 138/140 | 5aa816958021c9ee33512814251852388eba70d020a4d4e5149bd911e643eaee |
| superagent/00_charter/ROLE_SEPARATION.md | 96/100 | 3ed4a78f41793eae31bf91c270ad008fbaeef3580843bd51c97b1ad9ce91b7d5 |
| superagent/00_charter/REVIEW_BRIEF_TEMPLATE.md | 45/50 | b0f44fc9a35524ce259e56df77cca0d11c8ca9ece6d8bd11692b2bc5f47ab795 |
| superagent/03_briefs/D-220_BRIEF.md | 53/70 | e3e25820bf1c822c8c4bc8b4a4e53eec481bcfbcbd5eedb5a3cf6396f651a6b8 |
| superagent/03_briefs/D-220_allowlist.json | 48/60 | 022cebcab13ab40720aaa234967026931c8eaaaf9f925e16f6f7b9a729289b71 |
| scripts/office_verifier_d220.ps1 | 113/125 | 8bfd462f57788d9e3a819788d6c70a111f92838245ea5c01169a6dae796b7aea |
| superagent/04_docs_memory_context/qa_reports/D-220.json | 7/28 | 43572cef85a1799344640a2e0eb500619aca5ee17b84e21d2e1f51e1e61590a0 |
