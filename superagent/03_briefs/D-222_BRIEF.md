# D-222 · Kapanış onayını ayrı Builder kimliğine ve operatörün PR onayına bağla

## KARAR ID
D-222 · FULL_SECURE · d-222-operator-onayi · master `bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a`.
Faz A tabanı · git fetch origin master, git pull --ff-only origin master,
git merge-base --is-ancestor origin/master HEAD (worktree `origin/master`'dan açıldı).
Bu PR yalnız Faz A brief'idir. FULL_SECURE gereği kod, bağımsız tehdit incelemesi ve operatör kabulünden sonra yazılır.

## ROL
Devin ARCHITECT. BUILDER aşaması bu PR'da yok. Bağımsız tehdit incelemesi `deepseek` ya da `human`. Kimlik kurulumu ve merge operatörün.

## HEDEF
Bugün builder ile operatör mekanik olarak ayırt edilemiyor; bu yüzden review kaydı ve karar satırı yalnız beyana dayanıyor (D-217 Y-1,
D-219 Y-1/Y-4, D-218 `reviewer_provenance`). Ayrıca her PR, kapanış kayıtları için ikinci bir commit ve CI turu istiyor.
Hedef: (1) ajanlar ayrı bir GitHub kimliğiyle çalışır, operatörün kimlik bilgisi ajan oturumunda bulunmaz; (2) `gate`, kapanışı
`rubicanjr`'ın PR'ın head SHA'sına bağlı APPROVED review'u ile ölçer; (3) workflow `pull_request_review` ile yeniden koşar,
böylece kapanış için PR'a commit gerekmez.

## KANIT
- `git log origin/master --since=2026-12-10 --format='%an <%ae>'`: 18 commit `Rubicanjr <senin-email@gmail.com>` (global `.gitconfig`); yerel ajan commit'leri operatörle aynı kimlikte.
- `gh api repos/rubicanjr/AGENT-OS/branches/master/protection`: HTTP 403 (özel repo, ücretsiz plan); platform zorlaması yok.
- `scripts/ci_gate.py` satır 335–390 review JSON'unu iç tutarlılıkla, satır 425–426 karar satırını yalnız varlıkla ölçer.
- `scripts/ci_gate.py` satır 276–288 (`gh_run`) gate'te `gh api` ile salt okur sorgu desenini zaten kullanır; `verify.yml` gate adımı `GH_TOKEN: github.token`.
- #67 ve #71 gate FAIL nedeni yalnız iki kapanış kaydı; `OVERNIGHT_LEDGER.md` #8, #10, #11 aynı.
- GitHub, PR yazarının kendi PR'ını onaylamasına izin vermez; bu yüzden onayın anlamlı olması ayrı Builder kimliğine bağlıdır.

## TASARIM (incelemeye sunulan)
1. Kimlik (operatör adımı, kod değil): ücretsiz bir makine hesabı (ör. `rubicanjr-builder`) repo'ya write yetkisiyle eklenir. Yerel ajan
   oturumları `gh` ve git'i yalnız bu hesapla kullanır. Operatörün `gh` oturumu ajan ortamında bulunmaz. Devin bulut oturumları zaten
   `devin-ai-integration[bot]` kimliğiyle çalışır.
2. Kapı: `ci_gate.py`'ye `check_approval()` eklenir: `gh api repos/{repo}/pulls/{n}/reviews` → en az bir review
   `state=APPROVED`, `user.login` TRUST'taki operatör listesinde (`superagent/00_charter/OPERATORS.json`, yeni), `commit_id == head SHA`,
   PR yazarı ≠ onaylayan. Kural onay SAYISI değil, onaylayan bazında EN SON review durumudur: aynı operatörün sonraki
   `CHANGES_REQUESTED` ya da `DISMISSED` review'u onayı düşürür; `DISMISSED` her zaman geçersizdir. API hatası → FAIL (fail-closed).
3. Kapanış kaydı: bağımsız inceleme raporu ve JSON repoda kalır (bayt değişmemiş). DECISION_LOG satırı zorunluluğu bu kararda
   KALDIRILMAZ (O-6: mekanik zorunluluk iyi niyete bırakılmaz); gevşetme ancak onay kontrolü ölçüldükten sonra ayrı kararla.
4. Workflow: `on: pull_request_review: types: [submitted, dismissed]`; gate job'una `pull-requests: read`. Başka izin artmaz.
   (O-2) `pull_request_review` olayında `github.base_ref` boştur; gate base/head'i `github.event.pull_request` yükünden okur ve
   `head.sha == event.review.commit_id` eşitliğini ölçer. Kabul testi: bu olayda gate'in gerçekten yeniden koştuğu CI log'unda ölçülür.

## RISKLER (incelemede doğrulanacak)
1. `pull_request` ve `pull_request_review` olaylarında workflow tanımı PR'dan gelir; bir PR gate adımını silebilir. Bunu yalnız branch
   protection kapatır; bu karar bu açığı KAPATMAZ, yalnız kimlik ve kayıt sorununu çözer. [CAPABILITY_GAP: branch_protection_yok]
   Ayrıca (O-1): branch protection yokken makine hesabına `write` yetkisi, o hesapla `master`'a doğrudan push demektir; hesap token'ı
   yalnız ajan oturumunda kalır, repo/sohbet/rapora yazılmaz, sızdığında operatör yetkiyi anında geri alır. Bu kombinasyon kabul edilen risktir.
2. Operatör hesabı ele geçirilirse onay sahtelenir. Telafi: operatör hesabında 2FA (operatör beyanı).
3. Ajan ortamında operatör token'ı kalırsa (ör. `gh auth` önbelleği) ajan operatör adına onay verebilir. Kabul testi bunu ölçmeli.
4. Onaydan sonra PR'a yeni commit gelirse `commit_id` değişir ve onay geçersiz olur; bu istenen davranıştır.

## KABUL TESTLERİ (uygulama turunda)
- G-a · onay yok → FAIL; G-b · onay eski SHA'ya ait → FAIL; G-c · onaylayan PR yazarı → FAIL; G-d · onay sonrası CHANGES_REQUESTED → FAIL.
- G-e · `gh api` hata/zaman aşımı/bozuk JSON → FAIL; G-f · operatör listesi TRUST'ta yok ya da bozuk → FAIL.
- G-g · geçerli operatör onayı head SHA'da → OK; G-h · aynı operatör önce APPROVED sonra DISMISSED → FAIL; G-i · onay `pull_request_review` yüküyle → OK.
- (O-5) `OPERATORS.json` TRUST'tan (base) okunur. Bootstrap: dosya base'de ilk kez yokken `check_approval` bu turda uygulanmaz (PR eski kuralla, operatör
  hükmüyle merge edilir); dosya base'e girdikten sonra kontrol zorunlu olarak etkindir — ara durumda NE devre dışı sessizlik NE fail-closed kilitlenme. Her iki durum da fikstürle ölçülür. Fikstürler `gh` çağrısını taklit eder; ağ yok.
- Operatör kabulü: ajan oturumunda `gh auth status` yalnız Builder hesabını gösterir (operatörün elle ölçümü).

## DONDURULMUS
Bu PR'da bu brief dışındaki bütün yollar. Uygulama turunda izin listesi ayrıca yazılır.

## TRAP LISTESI
T1–T6 kapsam, QA 5/3/0, mutlak yol, ölçüm, limit payı, verify kaydını BUILDER yazmaz. T8 mevcut gate kontrolleri gevşetilmez.
T13 sır yok: makine hesabı token'ı repo'ya, rapora, sohbete yazılmaz.

## LIMIT + HEDEF
Bu brief ≤ 90 satır. Uygulama limitleri izin listesinde belirlenir.

## ARTEFAKT LISTESI (tek tek sayili)
1. `superagent/03_briefs/D-222_BRIEF.md` · bu Faz A brief'i · 90
2. (uygulama turu) `superagent/03_briefs/D-222_allowlist.json`, `scripts/office_verifier_d222.ps1`, `scripts/ci_gate.py`,
   `.github/workflows/verify.yml`, `superagent/00_charter/OPERATORS.json`, `AGENTS.md` §1b, rapor, QA, inceleme kayıtları.

## SELF-TEST LISTESI
Bu PR'da kod yok. Uygulama turunda: `python3 scripts/ci_gate.py --self-test` G-a..G-g ile exit 0; regresyon tabanı düşmez.

## CAPABILITY GAPS
[CAPABILITY_GAP: branch_protection_yok] Workflow PR tarafından değiştirilebilir; bu karar kapatmaz.
[CAPABILITY_GAP: ci_execution] Barındırılan runner'lar faturalama döngüsü sıfırlanana kadar (ayın 1'i 00:00 UTC) başlamıyor.

## REDDEDILENLER
- Repoyu public yapmak: geri alınamaz ifşa; operatör kararı, bu brief'in kapsamı dışında.
- Self-hosted runner (D-219, #71): branch protection olmadan YÜKSEK bulguları kapanmıyor; PARK.

## CIKTI
Bu PR: yalnız brief. Sonraki adım: bağımsız tehdit incelemesi → operatör kabulü ve makine hesabı → uygulama turu.
