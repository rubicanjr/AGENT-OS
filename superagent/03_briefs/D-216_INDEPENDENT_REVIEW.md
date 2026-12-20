## Gerçek Durum (kanıta bağlı)

Çalışma dizini `HEAD = 0593ad7872b6b3bb0d6be9ccb7172c8eeb35141a` (doğrulandı, `git rev-parse HEAD` exit=0). PR açıklamasına ve BUILDER raporuna güvenilmedi; aşağıdaki her sayı kendi ölçümümdür.

**Zorunlu komutlar (aynen koşuldu):**

| Komut | Çıktı | exit |
|---|---|---:|
| `git diff --check origin/master...HEAD` | çıktı yok (whitespace hatası yok) | 0 |
| `git diff --stat origin/master...HEAD` | 8 dosya, 478 ekleme, 57 silme | 0 |
| `git log --oneline -5` | `0593ad7`, `699c2a1`, `ef526fc`, `bd3f0d5`, `9672a4c` | 0 |

**Farkın tamamı (8 yol, `--raw` ile mod/harf ölçüldü):** 6 yeni (`A`) + 2 değişik (`M`), hepsi `100644`; **rename, silme, harf varyantı, symlink/gitlink, journal değişikliği YOK.**
`scripts/ci_regression.txt`, `scripts/office_verifier_d216.ps1`, `D-216_BRIEF.md`, `D-216_REPORT.md`, `D-216_allowlist.json`, `qa_reports/D-216.json`, `agent_packages/skill_premium_elevation.agent_package.json`, `tools/agent_packager.py`.

**Kendi ölçümlerim:**
- `git status --short` ~120 dosya gösteriyor; `git diff --numstat` boş, `core.autocrlf=true` → bu **PR içeriği değil**, CRLF gürültüsü (diff'te yok).
- `python -B scripts/ci_gate.py --frozen-only --allowlist ... --base origin/master` → `FROZEN_VIOLATIONS=0`, exit=0.
- `python -B scripts/ci_gate.py --event local` → **exit=1**; yalnız iki FAIL: `head DECISION_LOG'da D-216 satırı var` ve `bağımsız review kaydı var`. `[KRİTİK]` yollar: `scripts/ci_regression.txt`, `...agent_package.json`.
- `office_verifier_d216.ps1`, `office_verifier_d139.ps1`'in `D-139→D-216` ikamesiyle **bayt-eşit: 6824/6824, True**.
- Verifier `-DryRun -BaseRef origin/master` → 13 kontrol, exit=1; tek neden bu sandbox'ta `tempfile` için kullanılabilir geçici dizin olmaması (`FileNotFoundError`), 3 self-test bu yüzden `exit=1`. **PR hatası değil**; doğrulama yolu `UNVERIFIED (koşulmadı)`.
- Rapor SHA256 tablosu (D-216_REPORT.md:43–49): 7/7 **LF normalize edilerek doğru** (`agent_packager` `d0a8ba27…`, brief `206ff8ab…` vb.). Worktree'de CRLF olduğu için ham `Get-FileHash` farklı çıkıyor; bu OneDrive/autocrlf artefaktıdır.
- Paket↔kaynak eşliği: `source_sha256 = 0b1cbb30…bec7f` = LF SHA256(kaynak), `system_prompt` = gövde, `version=3.0.0`, `tools=[]`, `qa_score=0`; `created_at` dışlanınca yeniden üretim **birebir eşit (True)**.
- `premium_eval_check.py` → `{"checks":34,"errors":0,"gaps":0,"allowed":true}`, exit=0 (rapor:31 doğru).
- Satır limitleri: 8/8 uyumlu (ör. packager 266/285, verifier 113/125, rapor 66/70).
- Review kaydı (`qa_reports/D-216-review.json`, **untracked`) `report_sha256=79747188…`; rapor dosyasının gerçek SHA256'sı **birebir aynı** — yani kayıt/rapor çifti kendi içinde tutarlı, ama `reviewed_sha = ef526fc` (HEAD'in atası, HEAD değil).
- `contributed(ef526fc..HEAD)` = `['scripts/ci_regression.txt', 'tools/agent_packager.py']` → **kapanış yolu değil**; `ci_gate.py:385-390` delta review ister.
- Review kimliği: `REVIEWER_REGISTRY.json:6-7` `deepseek`, `kritik: true`, `url_tipi: bos_ya_da_https`; `D-216-review.json` `reviewer=deepseek`, `builder=devin`, `yuksek=0` → kimlik kurallarına uyuyor.
- Değişen dosyalarda secret/YAML bağımlılığı yok (`grep` sk-ghp-Bearer/api_key → 0 eşleşme; `import yaml` → 0).
- `.github/`, `scripts/ci_gate.py`, `ci_protected_paths.txt`, `ci_verify.*` **bu PR'da değişmiyor** (ölçüldü); workflow `permissions: contents: read`, checkout tam SHA'ya pinli (`08c6903c…`), `GH_TOKEN` yalnız gate/promote'da.

---

### A) Tehdit listesi

| # | Tehdit | Yüzey (dosya:satır) | Mevcut önlem | Kalan risk |
|---|---|---|---|---|
| 1 | Araç izni gizli/ikinci bildirimden | `tools/agent_packager.py:47-53,82-85` | Tek `allowed-tools:` bildirimi + `^([ \t]*)allowed-tools:` sayımı; token `[\w.-]+`; blok liste/boş değer/ikinci üst-düzey reddi | `allowed-tools :` / `allowed-tools\t:` (iki nokta öncesi boşluk) sayıma takılmıyor; bugün pakete sızmıyor ama "tek bildirim" değişmezi tam değil (O-1) |
| 2 | Yayımlanan paketin bayatlaması | `tools/agent_packager.py:172-183,189-252` | `matches_release` yalnız `created_at`'i dışlar, `sort_keys` tam karşılaştırma; `source_sha256` gömülü | Kontrolün kendisi PR'ın değiştirdiği dosyada; CI'da bağımsız "yeniden üret + diff" adımı yok (O-4) |
| 3 | Başarısız paketlemede önceki dosyanın bozulması/yarım yazım | `tools/agent_packager.py:137,163-170` | Geçersiz girdide `None` (yazma yok); geçerli çıktı yan dizinde hazırlanıp `replace` ile tek işlemde yerine konur | Yok (kod yolu garantili; test :235-241 var ama **koşulamadı**) |
| 4 | Verifier'ın ölçmeden yeşil vermesi (fail-open) | `scripts/office_verifier_d216.ps1:28-34,43-51,65-81,88-91` | Eksik limit dosyası `MISSING→FAIL`; git/python hatasında `GIT_FAILED→FAIL`; journal okunamazsa `MISSING/UNREADABLE→FAIL`; `-DryRun` kayıt yazmaz/gate koşmaz | `tests`/`limits` listesi allowlist'ten gelir; gate bu alanları okumaz (O-3) |
| 5 | Kapı girdilerini PR'ın yazması | `D-216_allowlist.json:29-47`; `scripts/ci_gate.py:420-440` | Şablon bayt-eşitliği; gate BASE'den okur; regresyon tabanı base+master birleşimi (`:414-418`) | `ci_gate` `al["tests"]`/`al["limits"]` **hiç okumuyor** (grep ile ölçüldü) |
| 6 | Korunan yola reviewsuz dokunma | `scripts/ci_protected_paths.txt:6`; `ci_gate.py:448-468` | `scripts/**` korunuyor; review kaydı yoksa gate FAIL | Bu PR'da **doğru çalıştı**: gate KIRMIZI (exit=1) |
| 7 | Review'dan sonra kod değişikliği (bayat onay) | `ci_gate.py:385-390`; `D-216-review.json` `reviewed_sha=ef526fc` | `reviewed_sha` atalık + "yalnız kapanış yolları" ölçümü | Review'dan sonra `agent_packager.py` + `ci_regression.txt` değişmiş → delta review zorunlu (O-2) |
| 8 | Donmuş dosyanın rename/silme/harf hilesiyle görünmeden değişmesi | Tüm fark | `--no-renames`, harf duyarlı unfrozen, harf çakışması reddi, journal mutlak ret, verify append-only | Bu PR'da istismar yok (6 A + 2 M, hepsi unfrozen) |
| 9 | Workflow/tedarik zinciri | `.github/workflows/verify.yml:9,12-13,29,41,56` | `contents: read`, tam SHA pin, gate PR kodu koşmaz | Bilinen `[CAPABILITY_GAP: ci_tanimi_pr_icinden]`; bu PR workflow'a dokunmuyor |
| 10 | Kullanıcı makinesinde istenmeyen kod/token/egress/CORS | Diff geneli | Yeni ağ/subprocess/token kodu yok; `tools=[]`; `Packager` stdlib + `skill_lint` | Yok — bu PR yeni egress/credential yüzeyi açmıyor |
| 11 | Kayıt bütünlüğü (verify/journal/DECISION_LOG) | `office_verifier_d216.ps1:96-104`; `ci_gate.py:422-426` | Append-only verify, journal SHA iki okuma, kapanmış ID yeniden kullanımı reddi | DECISION_LOG kapanış satırını BUILDER yazabilir (sistemik, PR dışı) |

---

### B) Bulgular

**O-1 · ORTA · `tools/agent_packager.py:47-53` — "tek ve üst düzey bildirim" değişmezi iki nokta öncesi boşlukla delinebiliyor**
Senaryo: `allowed-tools: "web_search"` + ikinci satır `allowed-tools : "deploy_prod"`. `parse_fm` anahtarı `'allowed-tools '` (sondaki boşlukla) saklıyor, `findall(r"^([ \t]*)allowed-tools:[ \t]*(.*)$")` yalnız ilkini sayıyor.
**Ölçüm (koşuldu, `read_skill` gerçek yolu):** `spacecolon` → `ACCEPT tools=['web_search'] meta_keys=['allowed-tools','allowed-tools ','description','metadata','name']`; `tabcolon` aynı; `indent2` ve `dup_top` → **REJECT**.
Bugün **yetki yükseltmesi yok**: pakete giren değer açık üst düzey bildirim; ikinci değer hiçbir tüketiciye ulaşmıyor (`tools` yalnız `agent_runner.py:129-130` mock metninde basılıyor, yürütücü yok). Ancak gelecekte `parse_fm` anahtarları normalize ederse ya da gerçek bir YAML okuyucu (sondaki boşlukları kırpar, mükerrer anahtarda son değer kazanır) devreye girerse O-2 ile aynı sınıftan sızma oluşur: `UNVERIFIED (koşulmadı)`.
Düzeltme: bildirim taramasını `^[ \t]*allowed-tools[ \t]*:` yap ve ayrıca `parse_fm` sonucu ile ham bildirim metnini karşılaştır (anahtar adı tam eşleşmezse REJECT).

**O-2 · ORTA · `superagent/04_docs_memory_context/qa_reports/D-216-review.json` + `tools/agent_packager.py:49-50` — onay ef526fc'te kaldı, sonrasında korunan iki yol değişti; gate bunu reddeder**
Senaryo: Review `ef526fc` için alınmış (`yuksek=0`), ardından `699c2a1` (O-2 düzeltmesi) ve `0593ad7` (rapor) geldi. `contributed(ef526fc..HEAD) = ['scripts/ci_regression.txt','tools/agent_packager.py']` — ikisi de kapanış yolu değil.
**Ölçüm:** `ci_gate.py:389-390` "review'dan sonra yalnız kapanış yolları değişti" kontrolü bu durumda FAIL verir. Yani kapanış dosyaları (review + DECISION_LOG satırı) olduğu gibi commit edilse bile `gate` **yine kırmızı** kalır; tam SHA üzerinde yeni bir delta review gerekir. Fail-closed davranış doğru, ancak PR'ın kapanış planı eksik: BUILDER raporu (D-216_REPORT.md:53-57) O-2'yi "düzeltildi" diye kapatıyor, yeni bir review gerektiğini yazmıyor.
Düzeltme: `0593ad7` için delta review (veya `699c2a1` sonrası tek bir review) alın; review kaydının `reviewed_sha`'sı HEAD'e bağlanmalı.

**O-3 · ORTA (sistemik mekanizma) · `D-216_allowlist.json:42-47` + `scripts/ci_gate.py:420-440` — verifier'ın ölçüm listesi PR'ın elinde, gate bu alanları okumuyor**
**Ölçüm:** `ci_gate.py` içinde `al["tests"]`/`al["limits"]` erişimi yok (grep); verifier `foreach($t in @($al.tests))` (:65) ve `$al.limits` (:28) ile çalışıyor. Boş bir `tests` listesi + tek `journal_sha_unchanged` kontrolüyle `-DryRun` PASS verebilir.
**Bu PR'da istismar edilmemiş:** liste `agent_packager, test_agent_runner, skill_lint, journal_sha_unchanged`, limitler 8 dosya — dry-run 13 kontrol üretti. Beyan (`D-216_REPORT.md:55`, `[CAPABILITY_GAP: allowlist_tests_gate_disi]`) **doğru**. Mekanizma bu PR'dan önce de vardı (şablon ve `ci_gate` değişmiyor).
Düzeltme: gate'te `tests` altındaki `tools/*.py` modüllerinin en az bir self-test kaydı içermesini ve `limits`'in boşaltılamamasını zorunlu kıl.

**O-4 · ORTA (sistemik mekanizma) · `tools/agent_packager.py:172-183,189-215` — "paket kaynakla uyuşuyor" kontrolü aynı PR dosyasında, bağımsız CI adımı yok**
**Ölçüm:** `matches_release` yalnız `created_at`'i dışlıyor (doğru; yeniden üretimle birebir eşleşti) ve `stale package rejected` negatif testi var. Ancak kontrolü zayıflatan bir değişiklik (ör. yalnız `version` karşılaştırması) aynı dosyada yapılırsa CI yeşil kalır; `ci_verify.sh:24-40` yalnız `ci_regression.txt` modüllerini koşar.
Beyan kısmen eksik: rapor (satır 55) O-1 ve O-4'ü tek `allowlist_tests_gate_disi` etiketi altında topluyor; O-4 için ayrı, adı doğru bir gap yok.
Düzeltme: CI'ya `--pack` ile geçici dizine üretip `created_at` dışlayarak `agent_packages/*.json` ile diff'leyen bağımsız adım ekle.

**D-1 · DÜŞÜK · `tools/agent_packager.py:159` + `skill_premium_elevation.agent_package.json` — `qa_score` 38→0 "ölçülmüş sıfır" gibi yazılıyor**
Gövdede `"total": N` yok → `qa_score=0`; gap `qa_score_unavailable` rapora yazılmış (satır 56) ama **artefakt** hâlâ `0` taşıyor, `null` değil. Düzeltme: türetilemiyorsa `null` + neden.

**D-2 · DÜŞÜK · `D-216_REPORT.md:4` ve `:11` — kendi kendisiyle çelişen beyanlar**
Satır 4 "Bağımsız inceleme YAPILMADI" derken satır 53-57 `ef526fc` incelemesini işliyor; satır 11 "24/24", satır 30 "25/25". Sayı ölçümü doğru (kodda 25 `[OK]` üretimi var, regresyonda `agent_packager 25`), metin ise tarihsel katmanları ayırmıyor.

**D-3 · DÜŞÜK (dürüst beyan) · `D-216_BRIEF.md:51` vs `tools/agent_packager.py:189-252` — R5 (eşzamanlı paketleme) testte yok**
`package_checks` içinde paralel koşum yok; rapor satır 30 bunu açıkça `UNVERIFIED` işaretliyor — beyan doğru. Kod yolu güvenli görünüyor (her paket kendi `TemporaryDirectory`'si + `replace`), davranış `UNVERIFIED (koşulmadı)`.

**D-4 · DÜŞÜK · `tools/agent_packager.py:25-31` + `:72` — çift okuma (TOCTOU)**
`parse_source` dosyayı okur, `skill_lint.lint(skill_path)` aynı dosyayı yeniden okur; arada değişirse `source_sha256` lint'lenen içerikle uyuşmayabilir. Etki yerel/yarış koşullu.

**Delta sorularının tek tek cevabı:**
- **O-2 düzeltmesi (699c2a1) ölçüldü: EVET, gerçekten düzeltmiş.** Girintili ikinci bildirim (gerçek `read_skill` yolu) → **REJECT**; mükerrer üst düzey bildirim → **REJECT**; negatif test `:233-234` kodda var. Kalan boşluk yalnız boşluk/tab ile ayrılmış `:` varyantı (O-1).
- **Araç izni yalnız açık bildirimden mi?** Evet, pratikte. `;`, `$()`, blok liste, boş değer, ikinci üst düzey bildirim reddediliyor (`:82-85`); `""` → `[]` (R3 iddiası doğru).
- **Yeni biçim yalnız `skill_lint` PASS ise mi kabul?** Evet — `:71-74` `status != "PASS"` ise `None` (kod okumasıyla; probe `UNVERIFIED` kaldı, `Path` yaması bu sandbox'ta tam çalışmadı).
- **Paket karşılaştırması yalnız `created_at`'i mi dışlıyor?** Evet — `:179-183`; yeniden üretim `created_at` dışında **birebir eşit** ölçüldü.
- **Başarısız paketleme önceki dosyayı koruyor mu?** Kod gereği evet (`None` dönüşü yazmadan önce; staged+`replace`); test `:235-241` mevcut ama self-test bu sandbox'ta **`UNVERIFIED (koşulmadı)`**.
- **Enjeksiyonlu `allowed-tools` reddi?** Evet (ölçüldü); tek istisna O-1'deki boşluklu anahtar, o da bugün pakete değer sızdırmıyor.

### Sistemik (PR dışı) — PR bulgusu sayılmadı
- **[CAPABILITY_GAP: review_provenance]** — `reviewer` alanı beyandır; `ci_gate.check_review` (`:335-390`) kimliği doğrulamaz. D-220/PR #72 ile kabul, kalıcı çözüm D-222/PR #75. **Bu PR riski artırmıyor:** review dosyalarını allowlist'e koyan desen 38 önceki allowlist'te de var (`git grep` ölçümü) ve `ci_gate.closing()` (`:209-215`) bu yolları her PR'da kapanış sayıyor. Worktree'deki untracked `D-216-review.json` bu riskin PR'a ait olmadığını doğruluyor.
- **DECISION_LOG kapanış satırını BUILDER yazabiliyor** (`ci_gate.py:425-426` yalnız satırın varlığını ölçer; satırı kimin eklediğini ölçmez). Bu PR'da satır henüz yok; mekanizma tüm allowlist'lerde ortak.
- **[CAPABILITY_GAP: ci_tanimi_pr_icinden]** — `ci_verify.*` ve workflow PR'ın sürümüdür; bu PR bu dosyalara dokunmuyor (ölçüldü).
- Sandbox sınırı: geçici dizin yok → `agent_packager/test_agent_runner/skill_lint --self-test` ve verifier dry-run burada `exit=1`; bu **PR bulgusu değil**, ölçüm ortamı kısıtıdır.

---

### C) Sonuç

| Şiddet | Sayı |
|---|---:|
| YÜKSEK | 0 |
| ORTA | 4 |
| DÜŞÜK | 4 |

**İncelenen tam SHA:** `0593ad7872b6b3bb0d6be9ccb7172c8eeb35141a` (base `bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a`)

**Merge tavsiyesi: MERGE YOK.** (1) Gate `0593ad7`'de kırmızı: `DECISION_LOG`'da D-216 satırı yok, `D-216-review.json` HEAD'de yok. (2) Review `ef526fc`'te kaldı; sonrasında `tools/agent_packager.py` ve `scripts/ci_regression.txt` değiştiği için delta review zorunlu — mevcut kayıt commit edilse bile gate kırmızı kalır. (3) YÜKSEK bulgu yok; O-1 küçük bir regex düzeltmesiyle, O-2 tek bir delta review ile kapanabilir; O-3/O-4 gate/CI değişikliği ister ve ayrı karara bırakılmalı veya açık risk olarak operatörce kabul edilmelidir.

Bu inceleme salt okur yapıldı; hiçbir dosya değiştirilmedi, commit/push/PR yorumu yapılmadı, paket kurulmadı, `.env`/token/pano okunmadı. (Tek yazma denemesi `tools/_probe_skill.md` için sandbox tarafından `PermissionError` ile reddedildi.)

SONUC: YUKSEK=0 ORTA=4 DUSUK=4
reviewed_sha: 0593ad7872b6b3bb0d6be9ccb7172c8eeb35141a
builder_model: devin (Claude Opus 5.5)
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, dsh headless read-only)
KANIT: git diff --check origin/master...HEAD | exit=0
KANIT: git diff --stat origin/master...HEAD | exit=0
KANIT: git log --oneline -5 | exit=0
