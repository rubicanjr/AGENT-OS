# D-216 · Güncel beceriden paket üretimi

Taban 1f818426c0e1907c988c8595229ada0d32ea8f77. BUILDER ölçümü, Ubuntu.
Aday, raporu içeren PR commit'idir. Bağımsız inceleme YAPILMADI.

## 19 Aralık 2026 · master birleştirmesi

PR base'i 7be5c7997937bdf0a951de165100ff7200484a91 ile güncellendi.
Birleştirme commit'i 8901dac59b84a89144e56cc87c03c562d3a51e44; D-216 farkı 8 yol kaldı.
Birleştirme sonrası yerel BUILDER ölçümü (Windows 11 + Git Bash; PASS ilanı değil):
`python -B tools/agent_packager.py --self-test` çıkış 0, 24/24.
`python -B tools/test_agent_runner.py --self-test` çıkış 0, 13/13.
`python -B tools/skill_lint.py --self-test` çıkış 0, 12/12.
`python -B scripts/premium_eval_check.py` çıkış 0, 34 kontrol, 0 hata.
`office_verifier_d216.ps1 -DryRun -BaseRef origin/master` çıkış 0, PASS, 13 kontrol.
`python scripts/ci_gate.py --event local` çıkış 1; yalnız operatör karar satırı ve bağımsız review kaydı eksik.

## Kök neden ve değişiklik

Tabanda eski biçim zorunluydu. Güncel kaynak reddedilince self-test üretilmeyen dosyayı açıyordu.
Güncel biçim skill_lint kurallarıyla doğrulanır. Eski biçimde iki alan hâlâ zorunlu.
İzin bildirimi olmayan güncel kaynak sıfır araçla paketlenir. Eski pakette iki web aracı vardı.
Kaynak SHA256 tüm UTF-8 metni LF ile kapsar. Paket karşılaştırması yalnız üretim zamanını dışlar.
Eski YASAK bloğu için ayrı test var. Güncel guardrails alanı mekanizmaları ve Never-Cut kurallarını içerir.
Geçersiz girişte CLI çıkış 1 döndürür. Çağıran bu durumda mevcut çıktıyı kullanmamalıdır.
Geçerli çıktı hedefin yanında hazırlandıktan sonra tek işlemde yerini alır.

## Yerel testler

- python3 -B tools/agent_packager.py --self-test · 25/25, çıkış 0 (20 Aralık delta sonrası). Paralel koşum iddiası UNVERIFIED (R5 self-test'te yok).
- python3 -B scripts/premium_eval_check.py · 34 kontrol, 0 hata, 0 açık, çıkış 0. Paket sürümü 3.0.0.
- Girintili araç listesi reddedildi. skill_ops_playbook üzerindeki Never-Cut Listesi paket kurallarında doğrulandı.
- python3 -B tools/skill_lint.py --self-test · 12/12, çıkış 0.
- python3 -B tools/test_agent_runner.py --self-test · 13/13, çıkış 0.
- Runner.load ile dağıtılan AGT-SKL-PREMIUM-001 yüklendi. Mock bağlamı kaynak gövdesiyle başlıyor.
- Packager.pack ile skill_factory 0, skill_social_monitoring 2 araç üretti.
- python3 -B tools/brief_precheck.py superagent/03_briefs/D-216_BRIEF.md · 0 bulgu, 0 uyarı.

## Dosya ölçümleri

| Yol | Satır | SHA256 |
|---|---:|---|
| superagent/03_briefs/D-216_BRIEF.md | 61 | 206ff8abbb450ef9590e636fbc2f99b318e667a3222182eedbb339be7c54053b |
| superagent/03_briefs/D-216_allowlist.json | 48 | a274f5edd3c5fdadaecfe4a2049da79e7a431476a0e7736336b1edb2a0c84ddd |
| scripts/office_verifier_d216.ps1 | 113 | 6346f200f8339052bb721555493f4b2d5e17655d38e9bf3cc955fa17ed8b2fb3 |
| tools/agent_packager.py | 266 | d0a8ba27c62529d708beaed9c483b94e440ea826c443d3ee8b9f8cad829862e1 |
| superagent/05_skills/agent_packages/skill_premium_elevation.agent_package.json | 44 | 87d0c2d3716d381935165fd9827a0b1769ea9dd01e071f5605abd908d88fd328 |
| scripts/ci_regression.txt | 22 | 6e5c31c99a8c1482e1a2fe27f949b7eb5610ac639049cee5a9c21840f07d62c5 |
| superagent/04_docs_memory_context/qa_reports/D-216.json | 16 | f7a9be1b9b388ae57da408aa3515ea7fb6b02b536a5e7ebfde0b19fdbe23c5a4 |

Raporun kendi özeti Git adayından alınır.

## 20 Aralık delta (DeepSeek `ef526fc`: YÜKSEK 0, ORTA 4, DÜŞÜK 4 → `699c2a1`)
- O-2 düzeltildi: girintili ikinci `allowed-tools` bildirimi de sayılır; tek ve üst düzey bildirim şart ("hidden nested tools rejected").
- O-1, O-4 (kapı `tests`/`limits` ve paket diff'i PR elinde) gate/verifier değişikliği ister: [CAPABILITY_GAP: allowlist_tests_gate_disi].
- O-3 (eski biçimde araç adı onay politikasıyla kesişmiyor): [CAPABILITY_GAP: legacy_tools_policy]. D-2 (`qa_score` 38 → 0): [CAPABILITY_GAP: qa_score_unavailable].
- D-1 R5 UNVERIFIED; D-3 hedef 260 aşıldı (266, sınır 285); D-4 çift okuma yerel ve düşük etkili, açık.

## TRAP ve açık kabul adımları

T1–T6 · İzin listesi, 5/3/0 öz değerlendirme, yalıtılmış dizinler ve limit payı uygulandı.
T7–T10 · Ana günlük ve UI yazımı yok. Altı eski kontrol korundu. Regresyona `agent_packager 25` satırı eklendi (asgari OK sayısı).
T11–T16 · D-139 kopyası, stdlib, yerel dosya işlemleri. Tarayıcı deposu veya ağ erişimi gerekmiyor.
Rapor hazırlanırken commit, bağımsız verify ve denetim yapılmadı. Dal commit'i ve PR Devin'e aittir.
Windows ve Ubuntu CI, karar satırı ve bağımsız inceleme PR üzerinden izlenir. Merge Rubi'ye aittir.
[CAPABILITY_GAP: live_handoff] Canlı model değişimi ve görev devri sınanmadı.
