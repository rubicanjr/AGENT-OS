# D-223 BAGIMSIZ GUVENLIK REVIEW — 81669fb1c8d5153f0f383445b78fa404e31d04b1

## Gercek Durum (kanita bagli)

- Incelenen commit: `81669fb1c8d5153f0f383445b78fa404e31d04b1` ("D-223: kalkis davranisi (waitStand) + T8 testleri"). Base: `7c0cf054cc20379698484a3ea57bcf10bc0dafc8`. Arada tek ara commit `e5ab21d` (D-223 ilk dilim); PR 2 commit, base ile guncel.
- `git diff --name-status --no-renames` -> **9 yol**, hepsi M/A; **rename, silme, harf varyanti YOK**. Diff'te gorunen liste ile agac listesi tutarli.
- **`superagent/00_charter/DECISION_LOG.md` bu PR'da DEGISMEDI** (name-status'ta yok). `ci_gate.py` "head DECISION_LOG'da D-223 satiri var" olcumu yaptigi icin `gate` job'u bu haliyle **kirmizi olmak zorunda**. Fail-closed dogru calisiyor; "merge'a hazir" iddiasi yanlistir.
- **`qa_reports/D-223-review.json` ve `D-223_INDEPENDENT_REVIEW.md` PR'da YOK.** `office3d/**` ve `scripts/**` korunan yoldur (`scripts/ci_protected_paths.txt:6,14`); bagimsiz review kaydi olmadan gate yesil olamaz. Ikinci fail-closed dogrulama.
- `scripts/office_verifier_d223.ps1`, `D-139`->`D-NNN` normalizasyonundan sonra `scripts/office_verifier_d139.ps1` ile **bayt-esit** (`VERIFIER_EQUAL_AFTER_ID_NORMALIZE`, diff ciktisi bos). Sablon-turevi iddiasi dogru; verifier'a gizli ek yetki veya olcum atlama konmamis.
- Satir sayilari / allowlist limitleri: anim 241/260, assets 179/210, test 154/170, ci_verify.sh 75/80, verifier 113/135, BRIEF 52/100, allowlist 54/110, REPORT 46/120, QA 16/32 -> **hepsi limit icinde**.
- REPORT'taki 7 SHA256 ilk16 degeri bagimsiz yeniden hesaplandi: **7/7 birebir** (19ec8a06, 8839f041, 3f14f916, 8630bda3, fdd4275f, e20a7907, 3d8d27a5). Raporun butunluk bolumu durust.
- `scripts/ci_verify.sh` diff'i gercekten **+2 satir** (yorum + `sub` cagrisi, satir 47-48); test satiri silinmemis, esik dusurulmemis, `set -u`/`fail=1` mantigi bozulmamis. Yeni satirin bagimli oldugu `scripts/_three_register.mjs` base'de mevcut (246 byte) — eksik dosya riski yok.
- `office_events.jsonl` degismedi; verifier'daki `journal_sha_unchanged` kontrolu fail-closed (MISSING/NOT_A_FILE/UNREADABLE -> sentinel -> FAIL).
- Runtime yuzeyi: degisen iki dosya saf Three.js poz/geometri matematigi. **Token, subprocess, ag/egress, CORS, dosya yolu, otomatik guncelleme, yeni paket/CDN/varlik ithali YOK** (import listesi degismedi; yalniz ayni modulden `UARM, FARM` eklendi).
- FK iddialari elle aritmetikle dogrulandi: `TYPE_SH=-0.96`, `TYPE_EL=-0.44`, `UARM=0.3`, `FARM=0.28`, omuz torso-y 0.55, oturma kalca 0.45 -> el y = 1.0 - (0.3*cos0.96 + 0.28*cos1.40) = **0.780** (brief 0.779), el z = 0.3*sin0.96 + 0.28*sin1.40 = **0.521** (brief 0.521). Rig hiyerarsisi tutarli: `shoulder` torso cocugu, `elbow` shoulder cocugu (`office3d_assets.js:156-166`).
- Determinizm: `step()` yalniz `m` + `dt` kullaniyor (`office3d_anim.js:92-119`); `clock` yalniz `applyPose` icinde rotasyon/bob (display) icin. Pozisyon/poz olay+tick'ten turetiliyor — iddia tutarli.
- `scripts/ci_verify.ps1` (windows) icinde `node`/`d223`/`d213` **eslesmesi yok** (grep bos) — REPORT'un "windows node testi kosmaz" gap beyani dogru.
- **UNVERIFIED (kosulmadi):** `node --import ./scripts/_three_register.mjs scripts/office3d_d223_test.mjs` calistirilamadi (salt-okunur kisit nedeniyle reddedildi). Bu nedenle "18/18 PASS", "harness 70 OK", "astar 33/33", "d213 57 PASS" iddialari **yalniz builder beyanidir**; ben olcmedim. Ayak y ∈ [0,0.16] ve temas <0.06 degerleri de kosulmadi (yalniz sabitlerin tutarliligi kontrol edildi).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma / fail-open / SKIP | `scripts/ci_verify.sh:47-48`, `scripts/office_verifier_d223.ps1:1-113` | Gate ayri `gate` job'unda, PR kodu kosturmadan; verifier sablon bayt-esit; `-DryRun` kayit yazmaz; journal sentinel fail-closed; `sub` FAIL'de `fail=1` | Olcum betigi ve workflow `pull_request` olayinda PR'in surumudur (beyanli: `ci_tanimi_pr_icinden`); yalniz CODEOWNERS/branch protection durdurur, o da ACIK DEGIL |
| Kapinin girdilerini PR'in yazmasi | `D-223_allowlist.json:1-54`, `scripts/ci_verify.sh:47-48` | Korunan liste + regresyon tabani + verifier sablonu base'den; regresyon tabani base+head birlesimi (kucultulemez); limitler allowlist'ten okunur | Allowlist'i dogasi geregi PR yazar; limitler kendinden turetilir (bu PR'da limitler gercek satir sayisinin ustunde, somurulmedi) |
| Donmus dosyanin gorunmeden degismesi (rename/harf/runtime) | `ci_gate.py` `--no-renames` + casefold cakisma kontrolu | Rename gorunur, harf duyarli unfrozen olcumu, `.gitignore`/Windows guvensiz ad reddi | Gercek NTFS calisma agacinda harf davranisi UNVERIFIED (beyanli: `harf_duyarsiz_disk`) |
| Kullanici makinesinde istenmeyen kod | `office3d/office3d_anim.js`, `office3d/office3d_assets.js` | Saf matematik/geometri; ag/subprocess/token yok; viewer token'i sayfada -> `office3d/**` korunan yol | Viewer'in tamami korunan yolda; review zorunlu, ama review kaydi bu PR'da yok |
| Kayit butunlugu (verify/review/DECISION_LOG/journal) | `qa_reports/D-223.json:1-16`, `D-223_REPORT.md:1-46` | verify.jsonl append-only; DECISION_LOG append-only; `reviewer != builder`; `report_sha256` | Review kaydinin kokeni mekanik kanitlanamaz (beyanli: `review_provenance`); builder self-report (QA 38/40) kanit sayilmaz |
| Capability gap beyanlarinin dogrulugu | `office3d_anim.js:236-241`, `D-223_REPORT.md:38-44` | Gap'ler dosyada yazili | `glb_iskelet_animasyonu_yok` ve "windows node testi kosmaz" dogru (olculdu); `operator_only` zorlanmiyor (O-1), brief'te `waitStand` yok (D-1) |
| Anim/determinizm iddialari | `office3d_anim.js:92-119,125-175` | Pozisyon yalniz olay+tick; sway rotasyon-only | Testin determinizm kontrolu kendine referansli (D-2) |

## B) Bulgular

### O-1 · ORTA · `operator_only` alani kapi tarafindan OLCULMUYOR
Dosya:satir: `superagent/03_briefs/D-223_allowlist.json:3-7` (operator_only: INDEPENDENT_REVIEW, review.json, DECISION_LOG) vs `scripts/ci_gate.py` — `grep -n "operator_only" scripts/ci_gate.py scripts/office_verifier_d223.ps1` **eslesme yok**.
Senaryo: BUILDER, allowlist'te "yalniz operator" diye isaretlenmis `DECISION_LOG.md` satirini veya `D-223-review.json`'i kendisi yazip commit eder. Kapi yalniz (a) DECISION_LOG icin append-only, (b) review icin `reviewer != builder` + `report_sha256` olcer; "kim yazdi" olculmez. Yani "yalniz operator" ifadesi mekanik garanti degil, disiplin beyanidir.
Bu PR'da somurulmedi: name-status listesinde bu 3 yolun hicbiri yok.
Kismi telafi: `AGENTS.md` §1b `[CAPABILITY_GAP: review_kaydi_builder_yazar]` + D-220 bunu beyan ediyor; guven capasi operatorun merge karari.
Onerilen duzeltme: allowlist semasina `operator_only` icin kapi kontrolu ekle (bu yollarda degisiklik varsa `gate` FAIL, ya da `written_by` alaninda operator kimligi zorunlu) — ayri karar, bu PR'in kapsami disinda.

### O-2 · ORTA · Olcum betigi PR'in kendi surumu (beyanli gap, bu PR'da somurulmedi)
Dosya:satir: `scripts/ci_verify.sh:47-48` (PR tarafindan degistirilen olcum dosyasi), `AGENTS.md` `[CAPABILITY_GAP: ci_tanimi_pr_icinden]`.
Senaryo: `pull_request` olayinda `ci_verify.sh`/`ci_verify.ps1`/self-test'ler PR'in surumudur. Bir PR, kendi test satirini silerek veya esik dusurerek yesil alabilir; `gate` job'u bunu yakalamaz (yalniz korunan liste/regresyon tabani base'den okunur).
Bu PR'da olculdu: diff **+2 satir**, silme/zayiflatma yok; `ci_regression.txt` dokunulmamis.
Onerilen duzeltme: `ci_verify.*` ve `scripts/*_test.mjs` icin base surumunu da kosturan ikinci bir "shadow" adim, ya da bu dosyalari CODEOWNERS'a almak (branch protection acilinca).

### D-1 · DUSUK · `waitStand` davranisi BRIEF'te beyan edilmemis (kapsam kaymasi)
Dosya:satir: `office3d/office3d_anim.js:63-66,92-99` (`waitStand`/`posing` kalkis mantigi) vs `superagent/03_briefs/D-223_BRIEF.md:1-52` (HEDEF'te "oturma/ayakta durma blend" var, ama "otururken hedef degisince once ayaga kalk, sonra yuru" davranisi yok) ve `D-223_allowlist.json:20` unfreeze_scope "A* ve hedef mantigi degismez".
Senaryo: `step()` icindeki `waitStand` yurume baslangicini geciktirir; hareket zamanlamasini degistirir. Brief bunu kapsam disi birakmis; REPORT (`D-223_REPORT.md:4-5`) ve test (T8) bunu iceriyor. Yani kod, brief'in izin verdigi kapsamin biraz disina tasmis (davranis olarak, guvenlik olarak degil).
Ek tutarsizlik: BRIEF "15/15 PASS" derken REPORT "18/18 PASS" diyor (T8 sonradan eklendi); brief guncellenmemis. Ayni sekilde brief "anim.js 193->236" derken gercek 241 satir (limit 260 icinde).
Etki: guvenlik degil, surec tutarliligi. Davranis deterministik ve test edilmis.
Onerilen duzeltme: brief'e `waitStand` satiri eklenmeli ve test sayisi/hedef satir guncellenmeliydi; sonraki kararda brief/allowlist unfreeze_scope'unu kod ile hizala.

### D-2 · DUSUK · Determinizm testi kendine referansli (zayif kanit)
Dosya:satir: `scripts/office3d_d223_test.mjs:96-108` (T5: `run() === run()`).
Senaryo: `run()` ayni fonksiyonu iki kez cagirir; ayni girdiyle ayni cikti uretmesi determinizm icin gerekli ama yeterli degil — "ayni olay dizisi -> ayni snapshot, farkli kosum/ortam" iddiasi bu testle kanitlanmaz. Test gecerli bir regresyon ama "determinizm 1e-12" iddiasini tam karsilamiyor.
Etki: dusuk; `step()` saf fonksiyon oldugu icin gercek risk kucuk.
Onerilen duzeltme: snapshot'i iki ayri surecte/iki ayri `makeMover` orneginde karsilastir; `clock` etkisinin pozisyona sizmadigini ayrica olc.

### D-3 · DUSUK · `node --import` esigi ile CI'nin `node >=18` kontrolu uyumsuz
Dosya:satir: `scripts/ci_verify.sh:20` (`node >=18` esigi) vs `scripts/ci_verify.sh:48` (`node --import ...`).
Senaryo: `--import` bayragi Node 20.6+ gerektirir. CI `ubuntu-24.04` runner'inda pratikte Node 20+ oldugu icin bugun sorun yok, ama esik 18 kabul ediyorsa Node 18'li bir ortamda bu `sub` **FAIL** verir. Yon fail-closed (yesil degil kirmizi), yani kapi atlatma riski YOK; yalniz yanlis-kirmizi/ortam kirilganligi riski var.
Onerilen duzeltme: esigi `node >=20.6` yap ya da `--import` yerine `--loader`/register deseniyle 18 uyumlu hale getir.

## C) Sonuc

`YUKSEK: 0 ORTA: 2 DUSUK: 3`

Incelenen tam SHA: `81669fb1c8d5153f0f383445b78fa404e31d04b1` (base `7c0cf054cc20379698484a3ea57bcf10bc0dafc8`).

**Merge tavsiyesi: HAYIR (su haliyle).** Gerekce mekanik: (1) `DECISION_LOG.md`'de D-223 satiri yok -> `gate` "karar KAPANMAMIS" ile kirmizi; (2) `office3d/**` + `scripts/**` korunan yol oldugu icin `qa_reports/D-223-review.json` + `D-223_INDEPENDENT_REVIEW.md` olmadan `gate` yesil olamaz. Ikisi de fail-closed yonde calisiyor, yani kapi gorevini yapiyor; eksik olan kapanis kalemleri.

Kod tarafinda YUKSEK bulgu yok: runtime degisikligi saf gorunum matematigi, gizli deger sizmasi / yetki yukseltme / kapi atlatma / kayit sahteciligi tespit edilmedi. O-1 ve O-2 bu PR'da somurulmedi ama mekanizma olarak acik; D-1..D-3 surec/kanit kalitesi bulgulari.

Merge icin gereken: operator `DECISION_LOG.md`'ye D-223 satirini ekler, bagimsiz reviewer (`claude`/`deepseek`/`human`, `reviewer != builder`) kaydi uretir, `report_sha256` raporla eslesir, uc job (`ubuntu`, `windows`, `gate`) yesil olur. Ayrica D-1 icin brief'in `waitStand` ile hizalanmasi onerilir (merge bloklayici degil).

## D) KANIT

komut: `git -C /home/ubuntu/repos/agent-os-vm log --oneline -3 81669fb1c8d5153f0f383445b78fa404e31d04b1 && git -C /home/ubuntu/repos/agent-os-vm diff --name-status --no-renames 7c0cf054cc20379698484a3ea57bcf10bc0dafc8...81669fb1c8d5153f0f383445b78fa404e31d04b1` | exit: 0
komut: `git show 81669fb1c8d5153f0f383445b78fa404e31d04b1:scripts/ci_verify.sh | cat -n | sed -n '1,95p'; ls -l /home/ubuntu/repos/agent-os-vm/scripts/_three_register.mjs` | exit: 0
komut: `git show 81669fb1c8d5153f0f383445b78fa404e31d04b1:scripts/ci_gate.py | grep -n "allowlist\|--base\|frozen\|head\|origin/" | head -70` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && git show 81669fb1c8d5153f0f383445b78fa404e31d04b1:office3d/office3d_anim.js | grep -n "HIP_STAND\|export function seatOf\|export function targetFor" ; echo "--- register:"; cat scripts/_three_register.mjs; echo "--- ps1 node:"; grep -n "node\|d223\|d213" scripts/ci_verify.ps1 | head -20; echo "--- protected:"; grep -n "office3d\|scripts" scripts/ci_protected_paths.txt | head -20` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && git grep -n "avatar" 81669fb1c8d5153f0f383445b78fa404e31d04b1 -- office3d | head -20; echo "=== cagri yerleri:"; git grep -n "applyPose\|\.step(" 81669fb1c8d5153f0f383445b78fa404e31d04b1 -- office3d | head -20; echo "=== copy_check:"; git show 81669fb1c8d5153f0f383445b78fa404e31d04b1:scripts/verifier_copy_check.py | grep -n "d139\|D-139\|template\|TEMPLATE\|replace" | head -20` | exit: 0
komut: `bash -c 'cd /home/ubuntu/repos/agent-os-vm && diff <(git show 81669fb1c8d5153f0f383445b78fa404e31d04b1:scripts/office_verifier_d139.ps1 | sed "s/D-139/D-NNN/g") <(git show 81669fb1c8d5153f0f383445b78fa404e31d04b1:scripts/office_verifier_d223.ps1 | sed "s/D-223/D-NNN/g") && echo VERIFIER_EQUAL_AFTER_ID_NORMALIZE'` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && grep -n "operator_only" scripts/ci_gate.py scripts/office_verifier_d223.ps1; echo "--- D-223 dosyalari (head):"; git ls-tree -r --name-only 81669fb1c8d5153f0f383445b78fa404e31d04b1 | grep "D-223"; echo "--- satir sayilari:"; for f in office3d/office3d_anim.js office3d/office3d_assets.js scripts/office3d_d223_test.mjs scripts/ci_verify.sh scripts/office_verifier_d223.ps1 superagent/03_briefs/D-223_BRIEF.md superagent/03_briefs/D-223_allowlist.json superagent/03_briefs/D-223_REPORT.md superagent/04_docs_memory_context/qa_reports/D-223.json; do echo "$(git show 81669fb1c8d5153f0f383445b78fa404e31d04b1:$f | wc -l) $f"; done` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && grep -n "node-version\|setup-node\|runs-on\|node " .github/workflows/verify.yml | head -20; echo "=== layout avatar:"; git show 81669fb1c8d5153f0f383445b78fa404e31d04b1:office3d/office3d_layout.js | sed -n '10,40p'; echo "=== protected list:"; cat scripts/ci_protected_paths.txt` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && git show 81669fb1c8d5153f0f383445b78fa404e31d04b1:office3d/office3d_anim.js | sed -n '1,30p'; echo "=== seatOf:"; git show 81669fb1c8d5153f0f383445b78fa404e31d04b1:office3d/office3d_anim.js | grep -n "seatOf" -A4 | head -20` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && git show 81669fb1c8d5153f0f383445b78fa404e31d04b1:office3d/office3d.js | sed -n '90,135p'; echo "=== klavye prop:"; git show 81669fb1c8d5153f0f383445b78fa404e31d04b1:office3d/office3d_assets.js | grep -n "klavye\|keyboard\|0.08\|DESK_D" | head -20` | exit: 0
komut: `cd /home/ubuntu/repos/agent-os-vm && for f in office3d/office3d_anim.js office3d/office3d_assets.js scripts/office3d_d223_test.mjs scripts/ci_verify.sh superagent/03_briefs/D-223_BRIEF.md superagent/03_briefs/D-223_allowlist.json scripts/office_verifier_d223.ps1; do echo "$(git show 81669fb1c8d5153f0f383445b78fa404e31d04b1:$f | sha256sum | cut -c1-16) $f"; done` | exit: 0

Not (durustluk): `node --import ./scripts/_three_register.mjs scripts/office3d_d223_test.mjs` kosum denemesi salt-okunur kisit nedeniyle **REDDEDILDI** (exit: REDDEDILDI). Bu nedenle test sonuclari (18/18, 70 OK, 33/33, 57 PASS) ve FK sayisal araliklari bu raporda **UNVERIFIED (kosulmadi)** olarak isaretlendi; yalniz sabitlerin aritmetik tutarliligi ve dosya butunlugu bagimsiz olarak dogrulandi.
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
