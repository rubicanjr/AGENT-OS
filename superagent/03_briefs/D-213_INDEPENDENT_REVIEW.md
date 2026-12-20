## Gerçek Durum (kanıta bağlı)

**İncelenen:** `5511010636c619bfe0eabd9cf67bdb73e9c5b9a7` (HEAD doğrulandı) · **Base:** `origin/master` = `bd3f0d5f...` · 18 dosya / 1978+ / 186−.
**Zorunlu komutlar:** `git diff --check` **exit=0** (çıktı boş) · `git diff --stat` **exit=0** (18 dosya) · `git log --oneline -5` **exit=0** (`5511010…bc91db4`).
**Yerel karar kapısı (salt-okur):** `python scripts/ci_gate.py --event local` → **`CI_GATE FAIL` exit=1**; iki FAIL: `head DECISION_LOG'da D-213 satiri var` ve `bagimsiz review kaydi var … D-213-review.json`. Fail-open kanıtı **yok** (kapı kırmızı).
**Bağımsız yeniden üretim:** `office3d_d213_test.mjs` **57/57 exit=0** · harness **70/70 exit=0** · `office3d_astar_test.mjs` **33/33 exit=0** · `office_binding_check.py` 22 kontrol/0 hata · `node --check` 9/9 exit=0.

---

## A) Tehdit listesi

| # | Tehdit | Yüzey (dosya:satır) | Mevcut önlem | Kalan risk |
|---|---|---|---|---|
| T1 | Kapı atlama (fail-open/SKIP/eksik dosya) | `scripts/ci_gate.py:393-469`; `.github/workflows/verify.yml` (gate job, base'den okunur) | Kapı ayrı `gate` job'unda, PR kodu koşmadan; her `chk` hatası `fail=1` | Kapı **modelini** etkileyen önkoşullar PR tarafından yazılıyor (bkz. O-2) |
| T2 | Kapı girdilerini PR'ın yazması | `D-213_allowlist.json:8-29` (unfrozen), `D-213_allowlist.json:72-73` (`"* (unfrozen disindaki…)"` metin satırı), `ci_gate.py:245-257` | Korunan liste/regresyon/şablon `origin/master`dan; `frozen_src_m` × review kaydı | **Allowlist PR tarafından yazılıyor**; `frozen` alanı gate tarafından hiç okunmuyor (yalnız `unfrozen` + yorum satırı) |
| T3 | Donmuş dosya rename/silme/harf farkı | `ci_gate.py:79` (`--no-renames`), `:107-120`, `:398`, `:405-410` | rename görünür, casefold, symlink/gitlink/Windows güvensiz ad reddi | NTFS gerçek davranışı **UNVERIFIED (koşulmadı)** |
| T4 | Kullanıcı makinesinde kod | `office3d_tasks.js:60,89-102`; `office3d_console.js:3,99-101,449-453`; `office3d_d213_assets.py:143` | Egress yalnız `127.0.0.1:8765/8767`, `credentials:"omit"`, `redirect:"error"`; tek `subprocess` = `git branch --show-current` (sabit argv) | `provider_verified:true` istemcide sabit (O-4); `data:` önizleme dalı doğrulamayı atlıyor (D-3) |
| T5 | Kayıt bütünlüğü | `qa_reports/D-213.json`; `DECISION_LOG.md:289`; `D-213-review.json` (untracked) | verify kaydı append-only, CI kaydı `gh api` ile, review `report_sha256`+`reviewed_sha` bağlı | Review kaydı/rapor **commit edilmemiş**; ledger satırı kapanmıyor (O-1) |
| T6 | Workflow izin/secret/enjeksiyon/tedarik zinciri | `.github/workflows/verify.yml` (bu PR'da değişmiyor) | `contents: read`; token yalnız `gate`/`promote`; `actions/checkout` tam SHA pinli; `promote` yalnız master push | Workflow PR sürümünden koşar (bilinen `ci_tanimi_pr_icinden` gap'i) |
| T7 | Capability gap'lerin doğruluğu | `D-213_REPORT.md:75-79`, `:159-167` | W07/W11/W13 NOT_RUN, KISMİ satırlar açık yazılı | **Eksik gap**: yeni JS testleri CI'da hiç koşmuyor (O-3) |
| T8 | D-210 pilot kapanışı | `office3d_console.js:86,212,425,439-448` | stale/conflict'te düğme gizli + `closePilot` erken dönüş + istek gönderilmiyor; görünüm/bağlam değişiminde `invalidate()` | `provider_verified:true` (O-4) |
| T9 | Yol hapsi | `office3d/serve.py:20-24,44-49,58-73`; `office3d_d213_assets.py:38-49` | URL yalnız sözlük anahtarı; `resolve(strict=True) != path`; SHA-256 pin | `--source` serbest mutlak yol (O-5) |

---

## B) Bulgular

### O-1 · ORTA · Review kaydı ve bağımsız rapor commit edilmemiş; karar satırı kapıyı açmıyor
**Kanıt:** `qa_reports/D-213-review.json` ve `03_briefs/D-213_INDEPENDENT_REVIEW.md` `git status`ta **untracked** (`??`). `DECISION_LOG.md:289` satırı `| **D-213** (satır sınırı güncellemesi) |` biçiminde; `ci_gate.py:425-426` tam olarak `| **D-213** |` arıyor. Ölçüm: `CI_GATE FAIL`, iki FAIL satırı yukarıda. Review kaydındaki `report_sha256=9a40b36c…` **doğru** (dosya SHA256'sı eşleşiyor) ve `reviewed_sha=982303d…` HEAD'in atası (ancak HEAD değil; arada yalnız `D-213_REPORT.md` değişimi var → delta yolu serbest).
**Senaryo:** Kayıtlar commit edilmezse CI kırmızı kalır; ledger satırı kapı biçimine çevrilmeden "kapanmış" sayılamaz.
**Düzeltme:** İki kaydı operatörün commit etmesi + ledger satırını `| **D-213** | … |` biçimine getirmek. **[UNVERIFIED (koşulmadı)]** CI tarafı.

### O-2 · ORTA · Allowlist'in `frozen` alanı kapı tarafından okunmuyor; kapı girdisi PR'ın kendi elinde
**Kanıt:** `ci_gate.py:245-257` yalnız `unfrozen` listesini kullanıyor; `al.get("frozen")` hiç çağrılmıyor (grep: yalnız `:28` yorumu ve `:429` `unfrozen`). `D-213_allowlist.json:72-73` → `"frozen": ["* (unfrozen disindaki tum yollar)"]` **tek metin satırı** (desen değil). Yani donmuş dosya koruması yalnız `unfrozen`'a eklenmemiş olma varsayımına dayanıyor; `unfrozen` listesini PR yazıyor ve `unfrozen`'a eklenen her yol otomatik "serbest".
**Senaryo:** Bir sonraki PR (veya bu PR'ın devamı) `unfrozen`'a istediği donmuş yolu ekleyip gate'i yeşile çevirir; asıl fren yalnız review kaydı (ki o da beyan). `ci_gate.py:457` `_allowlist.json`'ı korunan sayarak kısmen telafi ediyor.
**Düzeltme:** `frozen` alanını en azından şema olarak doğrula ve `unfrozen ⊂ ALLOWED_TOP_LEVEL` sınırını base'deki kodda tut; allowlist'i "PR kendi kapsamını yazıyor" gap'i olarak beyan et.

### O-3 · ORTA · D-213'ün asıl davranış testleri CI'da hiç koşmuyor
**Kanıt:** `office3d_d213_test.mjs`, `office3d_harness.mjs`, `office3d_d205_test.py` → `scripts/ci_verify.sh` / `ci_verify.ps1` / `office_verifier_d213.ps1` / `ci_regression.txt` içinde **referans yok** (base sürümlerinde de yok). CI yalnız `node --check` + A* + gate self-test koşuyor. Rapor `:126-128` 57/57 ve 70/70'i beyan ediyor; ben bunları yerelde yeniden ürettim (exit=0) ama **CI kanıtı değil**.
**Senaryo:** Devir/çelişki/stale-onay/pilot-kapanış regresyonu merge edilirse kapı yine yeşil kalır.
**Düzeltme:** `ci_verify.sh`/`.ps1`'e iki `sub` satırı eklemek (korunan yol olduğu için ayrı karar + review). Bu PR'da bilinçli olarak yapılmamış ve `[CAPABILITY_GAP: d213_tests_ci_disi]` olarak beyan edilmiş; beyan dürüst ama **kapatılmamış**.

### O-4 · ORTA · Pilot kapanışında `provider_verified: true` istemcide sabit yazılı
**Kanıt:** `office3d_console.js:101` (`provider_verified: true`). Bu değer base'de de aynı (`origin/master:office3d/office3d_console.js:101`) → **bu PR'ın regresyonu değil, devralınan açık**. Düğme artık stale/conflict'te gizleniyor (`:86,212,425`), yani yüzey daralmış; ancak "sağlayıcı kaydı doğrulandı" iddiası hâlâ kullanıcı onayından bağımsız `true`.
**Düzeltme:** Değeri ayrı onay girdisine bağlamak ya da sunucuda kanıt zorunlu kılmak. **[UNVERIFIED (koşulmadı)]** uçtan uca Control+UI.

### O-5 · ORTA · `--source` serbest mutlak yol kabul ediyor (yol hapsi yok)
**Kanıt:** `office3d_d213_assets.py:139,146-148`: `args.source or Path.home()/"Projects"/"AGENT-OS-Arsiv"`, `check_path` (`:38-49`) yalnız symlink/reparse ve `agent-os-main` bileşenini reddediyor; rastgele bir mutlak kök **reddedilmiyor**. Yazma hedefi repo (`ROOT`) ve yalnız envanterdeki 14 SHA256 eşleşen dosya kopyalanıyor (`:106,114`), ayrıca `--prepare` dal adına bağlı (`:143-145`) → sızma yok, ama "yalnız doğrulanmış kök" iddiası tam doğru değil.
**Düzeltme:** `--source`'u sabit iki kökle sınırla. **[UNVERIFIED (koşulmadı)]** gerçek arşivle koşu.

### D-1 · DÜŞÜK · Rapor tablosundaki SHA/satır iddiaları kısmen eski
**Kanıt:** `D-213_REPORT.md:103-120` tablosunda `scripts/office3d_harness.mjs` için `0b28e588…` yazıyor; gerçek dosya SHA256'sı **farklı** (satır 332 ile tablo 284 de uyuşmuyor; rapor `:130` "332/335" diyerek kendisi düzeltiyor). Diğer kontrol ettiğim 4 dosyanın SHA256'sı **doğru**. Rapor `:124` eski tabloyu "eski aday" diye işaretlemiş → beyan var, tablo güncellenmemiş.
**Düzeltme:** Tabloyu güncel SHA'larla yenile ya da "tarihsel" etiketini satır bazında belirt.

### D-2 · DÜŞÜK · `data:` önizleme dalı `reconcile`/conflict doğrulamasını atlıyor
**Kanıt:** `office3d_console.js:128,449-453,484` — `import.meta.url.startsWith("data:")` iken `previewQueue()` doğrudan `/board` okuyup `renderQueue`'ya veriyor; `conflicts`/`stale` bu yolda uygulanmıyor. Üretimde `serve.py` sabit liste (`serve.py:20-24`) → `data:` URL yok.
**Düzeltme:** Önizleme dalını da `syncBoard` üzerinden geçir. **[UNVERIFIED (koşulmadı)]** veri-URL yolu.

### D-3 · DÜŞÜK · `frozen` bildirimi desen değil, serbest metin
**Kanıt:** `D-213_allowlist.json:73`: `"* (unfrozen disindaki tum yollar)"` — desen olarak yorumlansa bile `fnmatch` bunu dosya adı sanır; kapı zaten okumuyor (O-2).
**Düzeltme:** `"*"` yazıp niyeti `frozen_not:`/açıklama alanına taşımak.

---

## C) Sonuç

| Şiddet | Sayı | Bulgular |
|---|---:|---|
| **YÜKSEK** | **0** | — |
| **ORTA** | **5** | O-1, O-2, O-3, O-4, O-5 |
| **DÜŞÜK** | **3** | D-1, D-2, D-3 |

**Değerlendirme:** Kapı atlama, yetki yükseltme, gizli değer sızması, kullanıcı makinesinde istenmeyen kod veya kayıt sahteciliği **ölçülmedi**. Kapı bu PR'da **kırmızı** (fail-closed kanıtı). Yol hapsi (`serve.py`), localhost-only egress, `credentials:"omit"`/`redirect:"error"` ve D-210 stale-board kapanış koruması kod düzeyinde gerçek ve testlerle doğrulandı (57/57, 70/70, 33/33). D-213_REPORT kabul tablosu dürüst: W07/W11/W13 **NOT_RUN**, diğerleri KISMİ.

**İncelenen tam SHA:** `5511010636c619bfe0eabd9cf67bdb73e9c5b9a7`
**Merge tavsiyesi: MERGE ETME (şimdilik).** YÜKSEK yok; ancak O-1 nedeniyle kapı fiilen kırmızı (review kaydı+rapor commit edilmemiş, ledger satırı biçim uyumsuz), O-3 kapatılmamış ve W07/W11/W13 operatör kabulü yok. O-1 düzeltilip CI yeşil + W07/W11/W13 kabulü alındıktan sonra yeniden değerlendirilmeli.

```text
SONUC: YUKSEK=0 ORTA=5 DUSUK=3
reviewed_sha: 5511010636c619bfe0eabd9cf67bdb73e9c5b9a7
builder_model: devin (Claude Opus 5.5)
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, dsh headless read-only)
KANIT: git diff --check origin/master...HEAD | exit=0
KANIT: git diff --stat origin/master...HEAD | exit=0
KANIT: git log --oneline -5 | exit=0
```
