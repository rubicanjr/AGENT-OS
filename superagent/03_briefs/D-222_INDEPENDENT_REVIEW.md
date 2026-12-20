## Gercek Durum (kanita bagli)

İncelenen ağaç: `HEAD = 224b9073cf8ab1b73feaf4d82df67dcd646068af`, base `origin/master = bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a`, merge-base = base (tek commit ileri). Diff **yalnız** `superagent/03_briefs/D-222_BRIEF.md` (+78/−0). Rename/silme/harf sapması yok (`--no-renames`: yalnız `A`). Bu PR'da **kod, workflow, allowlist, verify/review kaydı yok** — yani aşağıdaki tüm riskler *brief'in onayladığı tasarımın* riskidir, bu commit'in çalıştırdığı kodun değil.

Ölçülen iddialar: `ci_gate.py` `check_review` gerçekten 335–390 (brief: 335–390 ✓), 425–426 gerçekten yalnız DECISION_LOG satırının **varlığını** ölçüyor (✓), `gh_run` 276–**290** (brief 276–288, ±2 satır ✗), `verify.yml:62` `GH_TOKEN: github.token` (✓), `TRUST="origin/master"` `ci_gate.py:35` (✓), `registry()` defteri yalnız TRUST'tan okuyor `:131-146` (✓). `superagent/00_charter/OPERATORS.json` repoda yok (brief "yeni" diyor ✓).

### A) Tehdit listesi

| # | Tehdit | Yüzey (dosya:satır) | Mevcut önlem | Kalan risk |
|---|---|---|---|---|
| T1 | Gate adımı PR'ın kendi workflow'undan gelir → ajan gate'i siler | D-222_BRIEF.md:39-40; `.github/workflows/verify.yml:51-74` | Risk açıkça beyan edilmiş; `gate` PR kodu koşmaz, `ci_gate.py` origin/master'dan okunur | Branch protection yok → workflow değiştiren PR'ı yalnız CODEOWNERS durdurur (o da zorlanmıyor) — beyan edilmiş sistemik açık |
| T2 | Eski SHA'ya verilmiş onay geçer | D-222_BRIEF.md:32 (`commit_id == head SHA`) | Tasarım doğru | G-b testi var; `dismissed` sonrası için test yok (O-3) |
| T3 | Onay geri çekilse de gate yeşil kalır | D-222_BRIEF.md:31 ("en az bir APPROVED") ↔ :33 ("sonraki CHANGES_REQUESTED/DISMISSED düşürür") | G-d testi yalnız CHANGES_REQUESTED'ı kapsıyor | `/reviews` her kaydı ayrı döndürür; "en az bir APPROVED" harfiyen kodlanırsa eski APPROVED kaydı listede kalır → çelişki (O-3) |
| T4 | Onaylayan = PR yazarı | D-222_BRIEF.md:32; :25 | GitHub kendi PR'ını onaylatmaz + `PR yazarı ≠ onaylayan` | Yok (tasarım yeterli) |
| T5 | Ajan ortamında operatör `gh` token'ı → ajan operatör adına onay verir | D-222_BRIEF.md:42, :49 | Tasarım m.1 (ayrı makine hesabı) + operatörün **elle** `gh auth status` ölçümü | Mekanik zorlama yok; kabul testi G-a..G-g bunu ölçmüyor (O-4) |
| T6 | Makine hesabına `write` + branch protection yok = ajan hesabıyla `master`'a doğrudan push → tüm PR kapısı atlanır | D-222_BRIEF.md:28 (`write yetkisiyle`) + :21 (`HTTP 403 ... protection yok`) | **Yok**; brief bu kombinasyonu risklerde beyan etmiyor | Yüksek etkili, beyan edilmemiş (O-1) |
| T7 | `OPERATORS.json` PR'ın kendisi tarafından yazılır (kapının girdisi) | D-222_BRIEF.md:32, :64 | Niyet TRUST'tan okumak (doğru taraf) | İlk ekleme anında TRUST'ta yok: fail-closed kilitlenme ya da head'den okuma cazibesi; bootstrap testi yok (O-5) |
| T8 | Donmuş dosya gizli değişimi (rename/harf/runtime) | Tüm diff | `--no-renames`, tek yeni `.md`, `git diff --check` exit 0 | Yok |
| T9 | Kayıt bütünlüğü: DECISION_LOG zorunluluğunun kaldırılması | D-222_BRIEF.md:34-35; `ci_gate.py:425-426` | Operatör onayı geçerse satır şartı kalkacak; karar satırı "sonraki docs PR'ı" | Karar kaydı mekanik zorunluluktan çıkıp iyi niyete kalıyor; test yok (O-6) |
| T10 | Kullanıcı makinesinde istenmeyen kod / token / egress / CORS | Bu diff'te yok | — | Uygulama turunda `ci_gate.py` + `verify.yml` değişecek; o turda yeniden ölçülmeli |
| T11 | Workflow izin artışı / secret / tedarik zinciri | `.github/workflows/verify.yml` (değişmiyor); D-222_BRIEF.md:36 | Mevcut `actions/checkout@08c6903...` SHA-pinli; tasarım "başka izin artmaz" | Uygulama turunda `pull-requests: read` eklenmesi ölçülmeli — bu PR'da UNVERIFIED (koşulmadı) |
| T12 | Onayı bir kez alıp sonra aynı SHA'da kalarak gate'i tekrar tekrar yeşil tutma | D-222_BRIEF.md:43 | `commit_id` head'e bağlı; yeni commit onayı düşürür | Force-push yeni SHA üretir → onay düşer; risk yok |

### B) Bulgular

**O-1 · ORTA · D-222_BRIEF.md:28 (+:21) — Makine hesabına `write` verilmesi, branch protection yokken `master`'a doğrudan push demektir; beyan edilmemiş.**
Senaryo: tasarım m.1 ajanın kullanacağı `rubicanjr-builder` hesabını repoya *write* ile ekler. Brief'in kendi kanıtı (`:21`) branch protection'ın HTTP 403 olduğunu söylüyor. Korumasız `master`'da write = ajan hesabıyla `git push origin master`; gate hiç koşmaz, PR açılmaz, hiçbir kayıt gerekmez. Bugün de ajan operatör kimliğiyle push edebiliyor (sistemik), ancak D-222 *yeni ve ayrı* bir push-capable kimlik yaratıyor ve riskler bölümünde bu kombinasyonu (write + protection yok) hiç anmıyor — yalnız "workflow PR'dan gelir" riskini anıyor (`:39-40`).
Düzeltme: brief'e açık risk maddesi ekle ("makine hesabı write = branch protection açılmadıkça master'a push"); uygulama turunda makine hesabına yalnız `read` + dal push/PR akışı ya da branch protection'ın zorunlu önkoşul olduğu yazılmalı. [Not: branch_protection_yok sistemik kabul; burada bulgu olan, yeni hesabın bu açığa *yetkili* olarak eklenmesinin beyan edilmemesi.]

**O-2 · ORTA · D-222_BRIEF.md:16,36 · `.github/workflows/verify.yml:22` · `scripts/ci_gate.py:537` — `pull_request_review` olayında `base_ref` boş; tasarımın "kapanış için commit gerekmez" hedefi ölçülmemiş.**
Senaryo: GitHub dokümanına göre `pull_request_review` için `GITHUB_SHA` = "Last merge commit on the GITHUB_REF branch", `GITHUB_REF` = `refs/pull/N/merge`; `github.base_ref` yalnız `pull_request`/`pull_request_target` olaylarında doludur. Workflow `CI_BASE_REF: ${{ github.base_ref }}` (satır 22) → boş; gate `base = "origin/" + ""` → `""`; `resolve("")` = None (`ci_gate.py:73`). Bu durumda gate fail-closed çöker (güvenlik yönünde iyi), ama brief'in (3) hedefi fiilen çalışmaz ve kabul testleri (G-a..G-g, `:46-48`) yalnız `gh` taklidi yapıp **olay tipini** hiç test etmiyor. Bu davranış **UNVERIFIED (koşulmadı)** — gerçek Actions koşusu yapılmadı; dayanak GH dokümanı + kod okuması.
Düzeltme: `pull_request_review` için base'in nereden alınacağı (ör. `github.event.pull_request.base.ref`) tasarıma yazılmalı; kabul testlerine "pull_request_review payload'ı ile gate PASS/FAIL" fikstürü eklenmeli.

**O-3 · ORTA · D-222_BRIEF.md:31 ↔ :33 — "en az bir APPROVED" ifadesi, "sonraki CHANGES_REQUESTED/DISMISSED onayı düşürür" kuralıyla çelişiyor; `dismissed` testi yok.**
Senaryo: `/pulls/{n}/reviews` her review kaydını ayrı döndürür. Aynı kullanıcı `APPROVED` verdikten sonra aynı SHA'ya `CHANGES_REQUESTED` verirse API'de iki kayıt da durur; "en az bir `state=APPROVED` ve `commit_id==head`" koşulu hâlâ doğrudur → gate yeşil kalır, operatör vetosu mekanik olarak yok sayılır. G-d testi uygulama "en az bir" ile yazılırsa FAIL verir; ancak `dismissed` ve "kullanıcı başına en son review durumu" senaryosu hiç test edilmiyor. **UNVERIFIED (koşulmadı)** — kod yok.
Düzeltme: tasarımı "kullanıcı başına en son review state'i APPROVED olmalı; sonrasında CHANGES_REQUESTED/DISMISSED varsa onay düşer" olarak netleştir; G-d'ye `dismissed` ve sıralı-review fikstürü ekle.

**O-4 · ORTA · D-222_BRIEF.md:42,49 — Operatör token izolasyonu mekanik değil; kabul testi "operatörün elle ölçümü".**
Senaryo: ajan ve operatör aynı Windows makinesinde/aynı kullanıcı profilinde çalışır; operatör `gh auth login` yaptıysa ajan `%APPDATA%\GitHub CLI\hosts.yml` üzerinden operatör token'ına erişip onay verebilir. Brief bunu risk 3'te dürüstçe beyan ediyor ama "kabul testi bunu ölçmeli" derken kabul testleri listesinde (`:45-49`) bunu ölçen mekanik bir test **yok**; yalnız elle `gh auth status` var. Bu, PR'ın çözmeyi iddia ettiği ana sorunun (kimlik ayrımı) kapanmadığını gösterir. **UNVERIFIED (koşulmadı).**
Düzeltme: uygulama turunda ajan oturumunun ayrı `GH_CONFIG_DIR` ile çalıştığını ölçen negatif test (operatör token'ı görünmüyor) ekle; elle adımı kabul testi sayma.

**O-5 · ORTA · D-222_BRIEF.md:32,64 — `OPERATORS.json` trust/bootstrap belirsizliği: ya kilitlenme ya head'den okuma (bypass) riski.**
Senaryo: dosya ilk kez master'a girene kadar `origin/master`'da yoktur. `registry()` deseniyle TRUST'tan okunursa (`ci_gate.py:131-135`) her PR fail-closed kilitlenir; head'den okunursa PR kendi onaylayan listesini yazabilir (kapının girdisini PR yazar → soru 2'nin ihlali). Brief "TRUST'ta" diyor (doğru taraf) ama ilk eklemenin nasıl olacağını ve kilidi hiç ele almıyor; test de yok.
Düzeltme: ilk `OPERATORS.json` için operatörün ayrı bootstrap commit'i (kendi PR'ı, head'den okuma YOK) tanımlanmalı; "TRUST'ta OPERATORS.json yok → FAIL" negatif testi eklenmeli.

**O-6 · ORTA · D-222_BRIEF.md:34-35 · `scripts/ci_gate.py:425-426` — DECISION_LOG satır zorunluluğu kaldırılıyor; karar kaydı mekanik zorunluluktan çıkıyor.**
Senaryo: operatör onayı geçerliyse gate, DECISION_LOG satırı olmadan PASS verecek; "satır sonraki docs PR'ına taşınır" ifadesi zorunluluk değil. Bir kez onaylanan karar merge edilip kaydı hiç yazılmayabilir; kayıt bütünlüğü (soru 5) iyi niyete kalır. Brief bunu "incelemede ayrıca tartışılır" diyerek açık bırakmış (`:35`) — dürüst beyan var, ama kabul testi yok.
Düzeltme: docs PR'ı için takip mekanizması (ör. gate'in sonraki PR'da eksik D-NNN satırını araması) veya operatör onayının DECISION_LOG satırını *ikame ettiğinin* açıkça kayda geçmesi; test ekle.

**D-1 · DÜŞÜK · D-222_BRIEF.md:23 — `gh_run` satır aralığı yanlış (276–288 deniyor; gerçek 276–290).** Önemsiz atıf kayması; iddianın özü (gh api salt-okur sorgu deseni) doğru. Düzeltme: "276–290".

**D-2 · DÜŞÜK · D-222_BRIEF.md:24 — "#67 ve #71 gate FAIL nedeni yalnız iki kapanış kaydı" ve "ledger #8,#10,#11 aynı" iddiaları bu ağaçta doğrulanamıyor.** `OVERNIGHT_LEDGER.md:105,106,113` "yalnız 2 kapanış kaydı" diyor (kısmi destek); #67/#71 için `gh` yok → **UNVERIFIED (koşulmadı)**. Düzeltme: iddiayı ledger satırıyla sınırla veya gh çıktısını ekle.

**D-3 · DÜŞÜK · D-222_BRIEF.md:13,20,24 — D-217 / D-219 / D-220 atıfları bu ağaçta yok.** `git ls-tree origin/master` D-217/D-219/D-220 brief/review dosyalarını içermiyor (yalnız `superagent/03_briefs/D-218_INDEPENDENT_REVIEW.md` var; `DECISION_LOG.md:288` D-218 satırı `reviewer_provenance` gap'ini doğruluyor). D-220 `review_provenance` kabulü yalnız `origin/d-220-ci-attested-review` dalında; PR açıklamasındaki "D-220, PR #72" öncülü bu ağaçta **UNVERIFIED (koşulmadı)**. Düzeltme: atıfları merge edilmiş SHA'ya bağla.

**D-4 · DÜŞÜK · D-222_BRIEF.md:20 — "18 commit operatörle aynı kimlikte" sayısı doğru (ölçüldü: 18) ama ifade tam değil.** `since=2026-12-10` kümesinde 18 `Rubicanjr <senin-email@gmail.com>` yanında `Rubi`, `Rubi Can`, `Devin AI`, ve `dsh-audit <audit@local>` kimlikleri de var. Tez (ayrım yok) geçerli; "tek kimlik" iması yanıltıcı. Düzeltme: cümleyi "ajan commit'lerinin çoğu operatör kimliğinde; ayrıca `dsh-audit` gibi ajan kimlikleri de mevcut" biçiminde düzelt.

### Sistemik (PR dışı)
- **[CAPABILITY_GAP: review_provenance]** — "BUILDER review kaydını yazabilir / kayıt kökeni mekanik doğrulanamaz". Bu PR'ın diff'i bu riski **artırmıyor**: diff yalnız brief; tam tersine D-222 operatör onayını gate'e bağlayarak kayıt kökenine mekanik bir çapa eklemeyi hedefliyor. PR bulgusu sayılmadı.
- **[CAPABILITY_GAP: branch_protection_yok]** — beyan edilmiş (D-222_BRIEF.md:40,70). Bunun O-1'deki *yeni kimliğe yetki verme* sonucu PR bulgusu olarak yazıldı.

### C) Sonuç

| Şiddet | Sayı |
|---|---|
| YÜKSEK | 0 |
| ORTA | 6 |
| DÜŞÜK | 4 |

Bu commit bir **docs-only brief**'tir: kod çalıştırmaz, gate girdisi yazmaz, donmuş dosyaya dokunmaz, verify/review/DECISION_LOG kaydı üretmez (`git diff --check` exit 0; tek `A` dosya). Bu nedenle mevcut PR'ın kendisi merge edildiğinde **kapı atlaması, yetki yükseltmesi, sır sızması veya kayıt sahteciliği yaratmaz**.

**Merge tavsiyesi: KOŞULLU ONAY (docs-only).** PR merge edilebilir; ancak **uygulama turuna geçilmeden önce** O-1 (write+branch protection), O-2 (`pull_request_review` base_ref), O-3 (en son review state / dismissed), O-5 (OPERATORS.json bootstrap) maddeleri brief'e eklenmeli ve G-a..G-g'ye bu dört senaryonun fikstürü konmalıdır. O-4 ve O-6'nın uygulama turunda mekanik teste bağlanması şarttır; aksi halde "kimlik ayrımı" ve "karar kaydı" hedefleri yine beyana dayanır.

SONUC: YUKSEK=0 ORTA=6 DUSUK=4
reviewed_sha: 224b9073cf8ab1b73feaf4d82df67dcd646068af
builder_model: devin (Claude Opus 5.5)
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, dsh headless read-only)
KANIT: git diff --check origin/master...HEAD | exit=0
KANIT: git diff --stat origin/master...HEAD | exit=0
KANIT: git log --oneline -5 | exit=0
