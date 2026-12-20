# D-219 · CI'ı operatörün self-hosted runner'ına taşı

## KARAR ID
D-219 · FULL_SECURE · d-219-self-hosted-ci · master bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a
Faz A tabanı · git fetch origin master, git pull --ff-only origin master,
git merge-base --is-ancestor origin/master HEAD.

## ROL
Devin ARCHITECT ve BUILDER. Operatör Rubi 2026-12-20'de self-hosted runner kurulumunu ve bu kararı onayladı.

## HEDEF
GitHub Actions dakikaları bitti ve hesapta $0 bütçe var; barındırılan runner işleri "job was not started" ile reddediliyor.
Self-hosted runner kullanımı ücretlendirilmez ve bütçe engeline takılmaz (GitHub Docs, Actions billing).
verify.yml'deki dört job (ubuntu, windows, gate, promote) operatör makinesindeki `agentos` etiketli runner'a yönlendirilir.
Job adları, adımlar, izinler ve gate kuralları değişmez.

## KANIT
- PR #66 koşusu 50530178206: üç job 0 adımda, "recent account payments have failed or your spending limit needs to be increased".
- Runner `agentos-local` (v2.339.1, SHA256 sürüm notlarıyla eşleşti) repo'ya kayıtlı ve online; etiketler self-hosted, Windows, X64, agentos.
- Makinede WSL ve Docker yok; bu yüzden `ubuntu` ve `gate` job'ları Windows'ta Git Bash ile koşar.

## RISKLER
1. Linux kapsamı kaybı: harf duyarlı yol, POSIX izin ve Linux'a özgü davranışlar artık ölçülmez. WSL kurulursa ayrı kararla geri gelir.
2. DeepSeek Y-1/Y-2 (2026-12-20) üzerine runner, her job için yeni bir Windows Sandbox içinde `--ephemeral` çalışır (C:ctions-sbx\host_loop.ps1):
   host dosyaları (`.env`, control.token, git kimliği) sandbox'a eşlenmez; her job temiz VM, iş bitince VM kapanır.
3. Makine kapalıysa CI kuyrukta bekler; tek runner olduğu için job'lar sırayla koşar.
4. Satır sonu: `ubuntu` ve `gate` job'larında git autocrlf yalnız ortam değişkeniyle (GIT_CONFIG_*) kapatılır; kullanıcı git yapılandırması değişmez.

## DONDURULMUS
İzin listesi dışındaki bütün yollar. ci_gate.py, ci_verify.sh, ci_verify.ps1, korunan yol listesi ve regresyon listesi değişmez.

## TRAP LISTESI
T1–T6 kapsam, QA 5/3/0, mutlak yollar, ölçüm, limit payı, bağımsız CI.
T7–T10 günlük yazımı yok, testler gevşetilmez, kanıt repodan.
T11–T16 PowerShell ayrımı, sır yok (kayıt anahtarı yazdırılmadı), paket kurulumu yalnız operatör onaylı runner.

## LIMIT + HEDEF
Sınırlar izin dosyasındadır.

## ARTEFAKT LISTESI (tek tek sayili)
- .github/workflows/verify.yml · dört job'un runs-on alanı, bash varsayılanı, python3 kısayolu, autocrlf ortamı · 150
- AGENTS.md · §5 CI satırı · 140
- superagent/03_briefs/D-219_BRIEF.md · kapsam ve riskler · 80
- superagent/03_briefs/D-219_allowlist.json · yol, limit ve test tanımı · 75
- scripts/office_verifier_d219.ps1 · D-139 şablonunda yalnız karar numarası · 125
- superagent/03_briefs/D-219_REPORT.md · ölçümler · 70
- superagent/04_docs_memory_context/qa_reports/D-219.json · BUILDER öz değerlendirmesi · 28
- superagent/00_charter/DECISION_LOG.md · yalnız operatör karar satırı
- superagent/03_briefs/D-219_INDEPENDENT_REVIEW.md · yalnız bağımsız inceleyici raporu
- superagent/04_docs_memory_context/qa_reports/D-219-review.json · yalnız bağımsız inceleme kaydı

## SELF-TEST LISTESI
R1 · Bu PR'ın kendi koşusunda ubuntu, windows ve gate job'ları self-hosted runner'da başlar (0 adım reddi yok).
R2 · ubuntu ve windows job'ları success; gate yalnız inceleme kaydı ve karar satırını ister.
R3 · Job adları ve gate adımı değişmedi; PR kodu koşan job'larda GH_TOKEN yok.

## CAPABILITY GAPS
[CAPABILITY_GAP: linux_ci] Gerçek Linux koşusu yok.
[CAPABILITY_GAP: independent_review] FULL_SECURE ön inceleme YAPILMADI.

## REDDEDILENLER
Repoyu public yapmak (operatör tercih etmedi), üçüncü taraf runner servisleri, ci_gate değişikliği.

## CIKTI
BUILDER dalda commit ve PR açar. İnceleme imzası, karar satırı ve merge operatöre aittir.
