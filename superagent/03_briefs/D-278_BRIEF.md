# D-278 — bekleyen 14 karar için sınırlı merge yetkisi

Taban: `master` `ba3d058126a9b9d15ebee7d59259e8237fce830b`.

## KARAR ID
D-278 · FULL_SECURE (`AGENTS.md` ve `superagent/00_charter/**` korunan yol).

## ROL
ARCHITECT + BUILDER: Devin. Bağımsız inceleme zorunlu, uygulamadan önce YAPILMADI. VERIFIER: GitHub Actions. Bu PR'ı operatörün ayrı ve açık talimatıyla Devin merge eder; C-3 koşulları ona da uygulanır.

## HEDEF
Operatörün 2026-12-25 kararını sözleşmeye geçirmek: Devin yalnız adı yazılı 14 bekleyen kararın PR'ını, yazılı koşullarla merge edebilir. Kural metni ile verilen yetki çelişmesin.

## KANIT
- Operatör "mergeleri de sen yap artık" dedi. Devin `AGENTS.md` yasağını, D-246'yı ve riski yazdı, 14 kararla sınırlı koşulları önerdi; operatör "olur onaylıyorum", ardından "AGENTS.md'de bu kısmı revize edelim" dedi. Sonra D-278 PR'ı için de incelemenin ve merge'un yapılmasını istedi. İnceleme talebi karşılanamaz: BUILDER kendi işini inceleyemez.
- Eski kural: `AGENTS.md` §1b ve §6, `ROLE_SEPARATION.md` §8 C-1.
- D-246 (2026-12-23): dar otonom merge yetkisi verilmemişti. Bu karar onu yalnız C-3 listesi için değiştirir.

## TASARIM
1. `ROLE_SEPARATION.md` §8'e C-3 eklenir: 14 karar kimliği, beş koşul, sona erme ve geri alma.
2. C-1 ile çelişen cümleler C-3'e atıfla daraltılır.
3. `AGENTS.md` yalnız atıf yapar. Dosya 16384 bayt sınırındadır.
4. CI, karar kapısı ve korunan liste değişmez.

## DONDURULMUS
Allowlist dışındaki her dosya; özellikle `scripts/ci_gate.py`, `.github/**`, `scripts/ci_protected_paths.txt`, `REVIEWER_REGISTRY.json`.

## TRAP LISTESI
T1-T16 geçerlidir. Özellikle T4, T5, T6.

## LIMIT + HEDEF
Sınırlar allowlist'tedir. LIMIT SUPERSESSION: ROLE_SEPARATION 100->115 (dosya 103 satır). `AGENTS.md` ayrıca 16384 baytın altında kalır.

## ARTEFAKT LISTESI
Allowlist'teki `unfrozen` yolları.

## SELF-TEST LISTESI
Var olan bütün denetimler. Yeni test yoktur; değişiklik yalnız belgedir.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: branch_protection_yok]` C-3 koşullarını platform zorlamaz; ajan disiplinidir.
- `[CAPABILITY_GAP: otonom_committer_equals_builder]` 14 karar için yeniden açıktır; merge anında insan kontrolü yoktur.
- `[CAPABILITY_GAP: review_provenance]` Kapı inceleme kaydının kaynağını kanıtlayamaz. C-3 listesinde operatörün merge kontrolü de bu boşluğu kapatmaz.

## REDDEDILENLER
- Süresiz ya da bütün PR'ları kapsayan merge yetkisi: operatör vermedi.
- Yetkiyi `ci_gate.py` ile ölçmek: kapı merge edeni göremez.

## CIKTI
PR ve `D-278_REPORT.md`.
