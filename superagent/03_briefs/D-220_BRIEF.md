# D-220 · İnceleme kaydı modeli: DeepSeek çıktısı + operatör merge'ü güven çapası

## KARAR ID
D-220 · FULL_SECURE · d-220-ci-attested-review · master bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a
Faz A tabanı · git fetch origin master, git pull --ff-only origin master,
git merge-base --is-ancestor origin/master HEAD.

## ROL
Operatör Rubi kararı (2026-12-20, "Evet, merge güven çapası olsun"). Devin ARCHITECT ve BUILDER.

## HEDEF
#67 ve #68'in DeepSeek incelemeleri sistemik bir YÜKSEK verdi: inceleme kaydı BUILDER tarafından yazılabilir, gate kökeni ölçemez.
Mekanik köken kanıtı için tasarlanan CI artefakt modeli ön incelemede 4 YÜKSEK aldı (BUILDER tetikleyebilir, eski workflow
downgrade, sır sızıntısı, claude/human kimlikleri). Private + ücretsiz repoda branch protection ve onaylı ortam olmadığından
BUILDER'ın tetikleyebildiği hiçbir mekanizma bağımsızlığı kanıtlayamaz. Karar: kayıt bağımsız inceleyici oturumunun bayt değişmemiş
çıktısıdır; BUILDER kaydı operatör yetkisiyle commit edebilir ve karar satırında beyan eder; güven çapası operatörün merge kararıdır.

## KANIT
- scripts/ci_gate.py satır 335–390: kayıt yalnız iç tutarlılıkla ölçülüyor.
- Önceki tasarımın ön incelemesi (D-220 Faz A, DeepSeek): yüksek 4, orta 4, düşük 3.
- AGENTS.md §1b eski metin: "kaydi kullanici commit eder, BUILDER yazmaz".

## RISKLER
1. Kaydın kökeni mekanik değil beyandır: [CAPABILITY_GAP: review_provenance]. Telafi: rapor bayt değişmeden repoda, dsh oturum kimliği kayıtta, operatör merge öncesi raporu görür.
2. Operatör merge'ü bir inceleme değildir; operatör raporu okumadan merge ederse bağımsız göz zayıflar.

## DONDURULMUS
İzin listesi dışındaki bütün yollar. ci_gate.py ve defter değişmez.

## TRAP LISTESI
T1–T16; özellikle T6 ve sır koruması.

## LIMIT + HEDEF
İzin dosyasında.

## ARTEFAKT LISTESI (tek tek sayili)
- AGENTS.md · §1b tek cümle
- superagent/03_briefs/D-220_BRIEF.md, D-220_allowlist.json, scripts/office_verifier_d220.ps1, D-220_REPORT.md, qa_reports/D-220.json
- DECISION_LOG.md, D-220_INDEPENDENT_REVIEW.md, D-220-review.json (kapanış)

## SELF-TEST LISTESI
R1 · ci_gate --self-test ve review_prep --self-test çıkış 0 (kod değişmedi). R2 · CI ubuntu/windows yeşil.

## CAPABILITY GAPS
[CAPABILITY_GAP: review_provenance] Kayıt kökeni mekanik kanıtlanmıyor.

## REDDEDILENLER
CI artefakt modeli (ön incelemede 4 YÜKSEK), operatörün her kayıt için web imzalı commit atması.

## CIKTI
BUILDER dalda commit ve PR açar. Merge operatöre aittir.
