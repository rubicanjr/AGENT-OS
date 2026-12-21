# Gerçek Durum (kanıta bağlı)

Bu inceleme yalnız salt-okunur ölçümle yapıldı; hiçbir dosya değiştirilmedi, commit/push/PR yorumu yok. Çalışma dizini HEAD = `31f2f8ae17164bc9342f9309215e898e471d5513`, base = `origin/master` (`bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a`). Dal adı `d-220-ci-attested-review`.

Diff kapsamı 8 dosya, +266/−7: `AGENTS.md`, `superagent/00_charter/REVIEW_BRIEF_TEMPLATE.md`, `superagent/00_charter/ROLE_SEPARATION.md`, `superagent/03_briefs/D-220_BRIEF.md`, `D-220_REPORT.md`, `D-220_allowlist.json`, `scripts/office_verifier_d220.ps1`, `qa_reports/D-220.json`.

## DELTA-3 (6290668 incelemesinin O-1 bulgusu) ölçümü

O-1'in iki iddiası **metin düzeyinde doğru**, kodla uyumlu:
- `ROLE_SEPARATION.md:73` → "üç job (`ubuntu`, `windows`, `gate`) yeşil" ; `.github/workflows/verify.yml:25/37/51` gerçekten üç job tanımlıyor. KAPANDI.
- `ROLE_SEPARATION.md:76` → kimlik listesi yerine "`REVIEWER_REGISTRY.json`'da `kritik: true`" atfı; `scripts/ci_gate.py:131-152` (`registry()` TRUST'tan okur) ve `:358-359` (`ent.get("kritik") is True`, truthy değil) bu davranışı birebir uyguluyor. KAPANDI.
- `ROLE_SEPARATION.md:80` ve `:93` defter atfına hizalandı; `REVIEW_BRIEF_TEMPLATE.md:38` başlığı D-220 kuralına çekildi. KAPANDI.

Ancak bu düzeltmenin **kapsamı** O-1'den dar: `ROLE_SEPARATION.md:93` hâlâ `reviewer` alanını `claude | human | devin-separate-session` diye listeliyor ve `deepseek`'i saymıyor; aynı satır "korunan yolda defterde `kritik: true` olan kimlikleri kabul eder" diyerek kendisiyle çelişiyor (bkz. D-1). AGENTS.md §1b (`AGENTS.md:36`) ile çelişki yok — orada liste `claude, deepseek, human` ve mekanizma gate'e atıfla anlatılıyor.

## A) Tehdit listesi

| Tehdit | Yüzey (dosya:satır) | Mevcut önlem | Kalan risk |
|---|---|---|---|
| Sahte bağımsız review kaydı (BUILDER kendi işini "bağımsız" gösterir) | `AGENTS.md:36`; `ROLE_SEPARATION.md:68,93`; `REVIEW_BRIEF_TEMPLATE.md:38`; `scripts/ci_gate.py:345-390` | `reviewer != builder`, TRUST'tan defter üyeliği, `kritik is True`, `yuksek=0`, `report_sha256`, `reviewed_sha` atası, delta review | **Kökün mekanik kanıtı yok**; D-220 artık BUILDER'ın kaydı commit etmesine açıkça izin veriyor, tek çapa operatörün okuması (kabul edilmiş Y-1) |
| Kayıt sonrası incelenmiş dosyanın değiştirilmesi | `scripts/ci_gate.py:387-390` (`contributed()`) | `reviewed_sha` sonrası yalnız kapanış yolları; ihlal → FAIL | Çalışıyor; ancak DELTA review zorunluluğu yalnız CI'da, yerel gate `reviewed_sha`=6290668 iken 2 yolu ihlal olarak sayıyor (ölçüldü) |
| Reviewer kimliğini "deftere ekleyerek" yetki yükseltme | `superagent/00_charter/REVIEWER_REGISTRY.json` (`is_protected=True`), `scripts/ci_gate.py:29` | Defter `superagent/00_charter/**` altında → korunan yol; kendi PR'ı bağımsız review ister | Döngüsel: kimlik ekleme PR'ı da review kaydı ister; kayıt kökeni ölçülmediği için aynı Y-1 çukuruna düşer |
| Gate girdilerini PR'ın yazması (allowlist/test listesi) | `D-220_allowlist.json:2-30`; `ci_gate.py:428-435,457,459` | Allowlist `unfrozen` listesini gate BASE'ten değil **HEAD'den** okur; yalnız `_allowlist.json` base'de varsa korunan sayılır (`ci_gate.py:457`) | Yeni karar: BUILD kendi izin listesini yazıyor → "her yol unfrozen'da" kontrolü kendi beyanına dayanıyor; korunan yol listesi + `frozen` mekanizması hâlâ ana fren |
| CI-attested PASS verify kaydı ile gate'in yeşile zorlanması | `scripts/ci_gate.py:301-332`; `scripts/ci_verify.ps1:82` | `verifier_actor=github-actions`, `commit_sha`/`tree_sha`/`run_url`, `record_sha256`, `gh api` ile `conclusion=success` + `head_sha` + tek PR + `gate` job success | Sağlam; ama kaydın repoya **kimin** eklediği beyandır (`written_by`) — kayıt sahteciliği Y-1 ile aynı sınıfta |
| Workflow'un PR tarafından zayıflatılması | `.github/workflows/verify.yml:1-105` (bu PR'da DEĞİŞMEDİ) | `gate` job'u BASE'deki `ci_gate.py`'yi koşar (`verify.yml:66-74`); `pull_request` + `push:master`; `permissions: contents: read` | Bilinen, beyanlı gap (`ci_tanimi_pr_icinden`, `ROLE_SEPARATION.md:90`); bu PR bunu değiştirmiyor |
| Kullanıcı makinesinde çalışan kod / otomatik güncelleme | commit kapsamında `.py/.js/.ps1` runtime değişikliği yok; `scripts/office_verifier_d220.ps1` yalnız CI/yerel ölçüm | `office_events.jsonl` diff'te yok; `stable` terfisi `verify.yml:93-104` üç check şartı | Bu PR'ın runtime yüzeyi yok; D-220 yalnız ölçüm betiği ekliyor (fail-closed) |
| Token/secret sızması | `verify.yml:61-62,86-87` (yalnız `github.token`); diff'te secret yok | `persist-credentials: false`; dış action'lar SHA pinli | Risk yok ölçümde; `REVIEW_BRIEF_TEMPLATE.md:43` örneğinde sır yok |

## B) Bulgular

**O-1 · ORTA · `AGENTS.md:36` + `superagent/00_charter/ROLE_SEPARATION.md:68,93` + `REVIEW_BRIEF_TEMPLATE.md:38`**
Senaryo: D-220, "kaydı kullanıcı commit eder, BUILDER yazmaz" kuralını "BUILDER kaydı operatör yetkisiyle commit edebilir" olarak değiştiriyor. Gate kaydın kökenini ölçemediği için (`ci_gate.py:335-390` yalnız iç tutarlılık), BUILDER artık kendi review kaydını yazıp commit edebilir ve bu kural metinde **meşrulaştırılmış** olur. Bağımsızlığın tek çapası operatörün merge kararı. Bu, Y-1 bulgusunun operator tarafından kabul edildiği politika değişikliğinin kendisi; ancak yeni metin kaydın "bayt değişmemiş çıktı" olduğunu iddia ederken bunu hiçbir mekanizma ölçmüyor (`dsh_session` beyan, gate `VFIELDS`/`check_review` içinde yok — `D-220_BRIEF.md:24` bunu doğru beyan ediyor). Kabul edilmiş gap olarak YÜKSEK değil, ama **kayıt sahteciliği** tanımına yaklaşan yeni bir gevşeme olduğu için ORTA.
Düzeltme: Bu PR'da mekanizma beklenmiyorsa, metne "kaydı kimin commit ettiği gate tarafından ölçülmez; D-222 kapanana kadar BUILDER'ın commit ettiği kayıtlar `written_by` alanında beyan edilmelidir" cümlesi eklenmeli; D-222 (#75) merge edilene kadar D-220'nin kuralı "operatör commit eder" **varsayılan** olarak kalmalı.

**O-2 · ORTA · `scripts/ci_gate.py:335` (değişmedi) + bu PR'ın review kaydı**
Senaryo: `check_review` yalnız `yuksek == 0` ölçer. Mevcut `qa_reports/D-220-review.json` (worktree'de izlenmeyen, `reviewed_sha=62906680...`, `yuksek=1, orta=3, dusuk=3`) gate'e eklenirse `yuksek=0` kontrolü FAIL verir; bu doğru davranış. Ancak 6290668 raporu "BU SHA'DA MERGE YOK" diyor ve delta review zorunlu kılıyor: `git diff 62906680..HEAD` iki yol getiriyor — `ROLE_SEPARATION.md` ve `D-220_REPORT.md` — `contributed()` bunları kapanış yolu saymıyor (yalnız `_REPORT.md`, `_INDEPENDENT_REVIEW.md`, QA, verify, review, DECISION_LOG kapanış; `ci_gate.py:209-215`). Yerel gate ölçümü bunu doğruladı ve **FAIL** verdi.
Düzeltme: Delta review çalıştırılıp `reviewed_sha=31f2f8ae...` olan yeni bir kayıt üretilmeli; eski `yuksek=1` kaydıyla merge edilmemeli.

**D-1 · DÜŞÜK · `superagent/00_charter/ROLE_SEPARATION.md:93`**
Senaryo: Satır, gate'in artık deftere baktığını söylerken aynı cümlede `reviewer (claude | human | devin-separate-session)` listesini koruyor; `deepseek` yok ve `devin-separate-session` kritik PR'da geçersiz olduğu halde listede. `REVIEWER_REGISTRY.json:6-7` `deepseek`'i `kritik: true` taşıyor, `scripts/ci_gate.py:358-359` bunu uyguluyor. Metin gate davranışıyla **tutarsız**, AGENTS.md §1b ile de tutarsız (`AGENTS.md:36` `deepseek`'i sayıyor).
Düzeltme: Satır 93'teki parantez içi listeyi kaldırıp yalnız "defterde `kritik: true` olan kimlik" ifadesine bırak (satır 76 ile aynı).

**D-2 · DÜŞÜK · `superagent/03_briefs/D-220_REPORT.md`**
Senaryo: FAZ B raporu "D-220_REPORT.md | 38/50 | 7f63713f…" tablosunda güncel hash'i veriyor; bu ölçümde **doğru** (blob LF `7f63713f666d60cb3555dae62f2249979cd973e546e0419973379cc4596689c8`, 38 satır). Ancak rapor içinde hâlâ "O-1 tamamlandı" derken `ROLE_SEPARATION.md:93`'teki liste çelişkisi (D-1) kalmış; raporun "O-1 tamamlandı" iddiası satır 76/80 için doğru, satır 93 için kısmen doğru. Ayrıca `qa_reports/D-220.json` `total=34` ve `dogruluk=3` ile kendi kuralına (bağımsız verify yoksa 3) uyuyor; hata yok.
Düzeltme: D-1 kapatıldıktan sonra rapora "satır 93 listesi kaldırıldı" satırı eklenmeli.

**D-3 · DÜŞÜK · `scripts/office_verifier_d220.ps1`**
Senaryo: `-DryRun` fail-closed ve `-BaseRef` destekli (satır 2-6, 88-91); `-TestDir` repo dışına çıkamıyor (satır 18). Ancak `verifier_ok()` (`ci_gate.py:240-242`) yalnız `[switch]$DryRun` ve `$BaseRef` metnini arar; betiğin gerçekten **koştuğunu** ve PASS verdiğini `windows` job'u ölçer (`scripts/ci_verify.ps1:72-73`). Yerel `-DryRun` ölçümüm **UNVERIFIED (koşulmadı — 4 dakikada bitmedi, job kill edildi)**; bu yüzden betiğin gerçek çalışma süresi/davranışı doğrulanmadı. `ci_gate.py` şablonuyla bayt farkı yalnız `$did` satırında (diff çıktısı: yalnız `D-139` → `D-220`), yani şablon-türevi kopya kuralına uyuyor.
Düzeltme: CI windows job'u bu betiği koşacak; yerel doğrulama CI'ya bırakılmalı, rapora "yalnız CI windows job'unda doğrulanacak" notu düşülmeli.

**Beyan edilen gap'ler (7. madde):** `review_provenance` üç yerde beyanlı (`AGENTS.md:36`, `D-220_BRIEF.md:24,47`, `D-220_REPORT.md:13,24`, `D-220.json:6`) ve bu PR'dan önce repoda **yoktu** (`git grep review_provenance origin/master` → exit=1). Y-1 dışında yeni YÜKSEK yok. `reviewer_qualification` (D-218'de açık) bu PR'da değişmiyor; `dsh_session` alanının gate tarafından ölçülmediği doğru beyan edilmiş.

**Kayıt bütünlüğü ölçümü:** `qa_reports/D-220.json` (7 satır, `total=34`) ve `D-220_REPORT.md` hash tablosu LF blob'larla **birebir eşleşiyor** (AGENTS.md `5aa81695…`, ROLE_SEPARATION `3ed4a78f…`, TEMPLATE `b0f44fc9…`, BRIEF `e3e25820…`, allowlist `022cebca…`, verifier `8bfd462f…`, QA `43572cef…`); yalnız `D-220_REPORT.md` kendi iddia ettiği gibi kendi özetini içermiyor ve tablo satırı doğru. `D-220-review.json` `report_sha256=31041ebd…` ile `D-220_INDEPENDENT_REVIEW.md` (worktree) SHA256'sı **eşit**; rapor `reviewed_sha=62906680…`'i metinde içeriyor; `62906680..HEAD` atası doğrulandı. Ancak bu iki kapanış dosyası **HEAD'de yok** (`git status` → iki `??`), dolayısıyla gate bu haliyle FAIL veriyor (aşağıda kanıt).

**Yerel gate ölçümü (koşuldu):** `python scripts/ci_gate.py --event local --branch d-220-ci-attested-review` → exit=1, `CI_GATE FAIL`; FAIL satırları yalnız (1) `head DECISION_LOG'da D-220 satırı var` (DECISION_LOG'da D-220 satırı **yok**, `Select-String` count=0) ve (2) `bagimsiz review kaydi var` (kayıt HEAD'de izlenmiyor). `frozen_src_m` = `FROZEN_VIOLATIONS=0` (exit=0, `--frozen-only --base origin/master`). Korunan yollar ölçüldü: `AGENTS.md`, `ROLE_SEPARATION.md`, `REVIEW_BRIEF_TEMPLATE.md` `[KRITIK]`; `REVIEWER_REGISTRY.json` `is_protected=True`; bu PR'da **değişmiyor** (iyi).

## C) Sonuç

- **YÜKSEK: 0 · ORTA: 2 · DÜŞÜK: 3**
- İncelenen tam SHA: `31f2f8ae17164bc9342f9309215e898e471d5513`
- Merge tavsiyesi: **BU SHA'DA MERGE YOK.** Gerekçe mekanik: kapanış dosyaları (`D-220_INDEPENDENT_REVIEW.md`, `D-220-review.json`) HEAD'de yok; `DECISION_LOG.md`'de D-220 satırı yok; mevcut review kaydı `yuksek=1` ve `reviewed_sha=6290668` olup sonrasında `ROLE_SEPARATION.md` değişmiş → delta review zorunlu. D-222 (#75) ile supersede yolu metin düzeyinde açık (`AGENTS.md:36` ve `ROLE_SEPARATION.md:93` D-222'ye atıf yapıyor), ancak D-222'nin kendisi bu PR'da yok ve DECISION_LOG'da D-222 satırı bulunmuyor (count=0).

SONUC: YUKSEK=0 ORTA=2 DUSUK=3
reviewed_sha: 31f2f8ae17164bc9342f9309215e898e471d5513
builder_model: devin (Claude Opus 5.5)
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, dsh headless read-only)
KANIT: git diff --check origin/master...HEAD | exit=0
KANIT: git diff --stat origin/master...HEAD | exit=0
KANIT: git log --oneline -5 | exit=0
