# D-218 · DeepSeek'i kritik bağımsız inceleyici olarak deftere ekle

## KARAR ID
D-218 · FULL_SECURE · d-218-deepseek-reviewer · master 7be5c7997937bdf0a951de165100ff7200484a91
Faz A tabanı · git fetch origin master, git pull --ff-only origin master,
git merge-base --is-ancestor origin/master HEAD.

## ROL
Devin ARCHITECT ve BUILDER. CI doğrular. Operatör Rubi kararı verdi (2026-12-19, "Doğrudan kritik yetki").
Bu PR'ın kendisi yürürlükteki defterle (claude ya da human) bağımsız incelenir; DeepSeek kendi yetki geçişini inceleyemez.

## HEDEF
superagent/00_charter/REVIEWER_REGISTRY.json defterine `deepseek` kimliğini `kritik: true` ile eklemek.
Böylece korunan yola dokunan PR'larda DeepSeek harness incelemesi gate tarafından kabul edilir.
Kod değişmez: scripts/ci_gate.py satır 28–29 deftere yeni kimlik eklemeyi veri değişikliği olarak tanımlar.

## KANIT
- scripts/ci_gate.py satır 131–147 defteri yalnız TRUST'tan (origin/master) okur; etki merge sonrasında başlar.
- scripts/ci_gate.py satır 345–363 kritik PR'da `kritik is True` ve `url_tipi` enum eşleşmesi ister; `reviewer != builder`
  ve builder reviewer'ın alt kimliği (`deepseek-*`) olamaz.
- scripts/ci_gate.py satır 32–33 `bos_ya_da_https` enum'u: boş ya da `https://` ile başlayan URL. Yeni enum gerekmez.
- AGENTS.md:36 ve REVIEW_BRIEF_TEMPLATE.md:4,43,44 inceleyici listesini metinle tekrarlar; tutarlılık için güncellenir.
- Scope Ladder 1 · mevcut mekanizma (defter) yeterli; yeni kod, yeni test aracı yok.

## SUPERSESSION
D-194 tasarımı (yalnız Faz A, DECISION_LOG'da kapanmamış) yeni kritik inceleyici için gölge değerlendirme ve kör yeterlilik
sınavı öngörüyordu (D-194_BRIEF.md:17-22). Operatör bu yolu DeepSeek için atladı. Defter kaydı bunu
`"skor": "yok"` ve not alanıyla açıkça taşır. D-194 diğer adaylar için geçerli tasarım olarak kalır.

## RISKLER (operatör kabul etti)
1. Yeterlilik ölçülmedi: DeepSeek'in YÜKSEK bulgu yakalama oranı bilinmiyor; kaçırılan bulgu merge'e gidebilir.
2. Köken zayıf: `bos_ya_da_https` boş URL'ye izin verir; kaydın gerçekten DeepSeek oturumundan geldiği mekanik olarak doğrulanamaz
   (`human` kaydıyla aynı düzey). Telafi: kaydı kullanıcı commit eder; rapor filtresiz repoya girer.
3. Model aynılığı: AGENT OS paketlerinde varsayılan çalışma modeli de DeepSeek (tools/agent_packager.py DEFAULT_MODEL).
   Gate yalnız kimlik dizesini karşılaştırır; aynı modelin builder olduğu işte DeepSeek inceleyici olarak kullanılmamalıdır.
4. Harness yazma izni: inceleme salt okunur profilde yapılmalı; Workspace Write ile kod değiştiren oturum inceleyici sayılmaz.
5. Ücretsiz uç nokta: `:free` model sürümü değişebilir; `reviewer_model` alanı her kayıtta gerçek sürümü taşımalıdır.

## DONDURULMUS
İzin listesi dışındaki bütün yollar. scripts/ci_gate.py, scripts/ci_protected_paths.txt, workflow ve diğer defter kayıtları değişmez.

## TRAP LISTESI
T1–T6 kapsam, QA 5/3/0, mutlak yollar, ölçüm, limit payı, bağımsız CI.
T7–T10 günlük yazımı yok, testler gevşetilmez, kanıt repodan.
T11–T16 PowerShell ayrımı, stdlib, sır yok, ham regex veri dosyasından okunmaz (enum).

## LIMIT + HEDEF
Sınırlar izin dosyasındadır. AGENTS.md ve şablon yalnız inceleyici listesi metninde değişir.

## ARTEFAKT LISTESI (tek tek sayili)
- superagent/03_briefs/D-218_BRIEF.md · kapsam, riskler ve supersession · 90
- superagent/03_briefs/D-218_allowlist.json · yol, limit ve test tanımı · 75
- scripts/office_verifier_d218.ps1 · D-139 şablonunda yalnız karar numarası · 125
- superagent/00_charter/REVIEWER_REGISTRY.json · yalnız `deepseek` kaydı eklenir · 14
- AGENTS.md · §1b inceleyici listesi metni · 140
- superagent/00_charter/REVIEW_BRIEF_TEMPLATE.md · inceleyici listesi metni · 50
- superagent/03_briefs/D-218_REPORT.md · ölçümler ve açık adımlar · 70
- superagent/04_docs_memory_context/qa_reports/D-218.json · BUILDER öz değerlendirmesi · 28
- superagent/00_charter/DECISION_LOG.md · yalnız operatör karar satırı
- superagent/03_briefs/D-218_INDEPENDENT_REVIEW.md · yalnız bağımsız inceleyici raporu
- superagent/04_docs_memory_context/qa_reports/D-218-review.json · yalnız bağımsız inceleme kaydı

## SELF-TEST LISTESI
R1 · Defter JSON geçerli, version=1, kimlikler biricik; `deepseek` kritik=TAM True, url_tipi enum'da tanımlı.
R2 · `bos_ya_da_https` boş ve https URL'yi kabul eder, http'yi reddeder. builder `deepseek-*` alt kimliği reddedilir.
R3 · `python scripts/ci_gate.py --self-test` ve `python tools/review_prep.py --self-test` çıkış 0 (fikstür defterleri değişmez).
R4 · Diğer üç defter kaydı bayt düzeyinde aynı kalır.

## CAPABILITY GAPS
[CAPABILITY_GAP: reviewer_qualification] DeepSeek için kör yeterlilik ölçümü yok.
[CAPABILITY_GAP: reviewer_provenance] Oturum kökeni mekanik doğrulanmıyor.
[CAPABILITY_GAP: independent_review] FULL_SECURE ön inceleme YAPILMADI; PR incelemesi claude ya da human ile yapılacak.

## REDDEDILENLER
`ci_gate.py` değişikliği, yeni url_tipi enum'u, DeepSeek'e `devin-separate-session` gibi kritik olmayan rol,
DeepSeek'in bu PR'ı incelemesi.

## CIKTI
BUILDER dalda commit ve PR açar. Merge ve DECISION_LOG satırı operatöre aittir.
