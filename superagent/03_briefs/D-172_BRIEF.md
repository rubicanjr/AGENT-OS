# D-172 BRIEF — YEREL_KAPI (yerel ajan sridi icin mekanik koruma)

## KARAR ID

**D-172**. Olculdu (`origin/master` `87cf504`): `DECISION_LOG.md`'de `D-172` gecmiyor (eslesme 0), `superagent/03_briefs/` altinda `D-172*` dosyasi yok (eslesme 0).

## ROL

| Rol | Kim |
|---|---|
| ARCHITECT | claude (bu brief) |
| BUILDER | **devin** |
| VERIFIER | GitHub Actions |
| Bagimsiz reviewer | claude |
| COMMITTER | kullanici |

**BEYAN 1 — brief yazari = reviewer.** Brief'i claude yazdi ve kod sonrasi incelemeyi de claude yapacak; spesifikasyonun bagimsiz gozle sinanmasi bu kararda da eksiktir (D-167 O-2 / D-168 §0 / D-170 §0 / D-171 §0 ile **besinci** tekrar). D-171'den farki: BUILDER ayri taraftir (devin), dolayisiyla spesifikasyon uygulama sirasinda **ikinci bir gozden gecer** — D-170'te bu suzgec brief'in uc kusurunu yakalamisti. Reviewer bu beyani review'da tekrarlayacaktir.

**BEYAN 2 — FULL_SECURE on-review YAPILMADI.** Bu is guvenlik/kontrol duzlemidir (ajan yetkileri). AGENTS.md "FULL_SECURE: uygulamadan once bagimsiz ikinci goz review'u (kod yazmadan tehdit listesi + kabul testleri)" diyor. Tehdit listesi bu brief'te §TEHDIT bolumunde verilmistir ancak **bagimsiz bir ikinci goz tarafindan uretilmemistir**; brief yazarinin kendi listesidir. Kullanici isterse Faz B'den once bu listeyi ayri bir tarafa inceletebilir.

## HEDEF

Yerel ajan seridi (Kilo Code + DeepSeek v4.1) su an **yalniz modelin disipliniyle** kisitlaniyor; mekanik hicbir engel yok. Olculdu (`origin/master` `87cf504`): repoda `kilo*`/`.kilocode`/`.roo` yapilandirmasi **0 dosya**, `.git/hooks` altinda `.sample` disinda **hicbir aktif hook yok**. Devin bulut VM'inde calisip isini PR ile bitirdigi icin CI'in onune cikiyordu; Kilo **gercek repoda, yazma yetkisiyle, CI'i hic gormeden** commit edebilir.

Uc hedef:

**H1 — `tools/yerel_kapi.py`:** commit aninda calisan, stdlib-only, salt-okur olcum yapan yerel kapi. Staged yollari aktif kararin allowlist'ine gore denetler; ihlalde exit 1.

**H2 — `scripts/hook_kur.ps1`:** `tools/yerel_kapi.py`'yi `.git/hooks/pre-commit` olarak kuran yukleyici. (`.git/hooks` versiyonlanmaz; kurulum acik bir adim olmalidir.)

**H3 — `AGENTS.md`:** yerel seride iki kural eklenir: (a) yerel yazma yetkisi verilmeden once hook kurulu olmali, (b) ajanin baglamina **repo disindan enjekte edilen talimat kaynaklari** denetlenip beyan edilmeli.

## KANIT (neden simdi)

| Olcum | Komut | Sonuc |
|---|---|---|
| Kilo yapilandirmasi | `git ls-tree -r --name-only origin/master \| grep -iE "kilo\|\.roo"` | **0** |
| Aktif hook | `ls .git/hooks/ \| grep -v sample` | **bos** |
| AGENTS.md Kilo serid kurali | satir 25 | *"commit/`git add` YASAK; is raporla biter"* — yalniz metin, uygulayici yok |
| Sozlesme Kilo'ya ulasiyor mu | 2026-11-24 Kilo oturumu | **ULASIYOR** — AGENTS.md tek enjekte talimat dosyasi, dogrulandi |
| Model sozlesmeyi okuyor mu | ayni oturum | **OKUYOR** — 8/8 dogru dosya:satir atifi |

Yani **sozlesme ulasiyor ve okunuyor; eksik olan tek sey uygulayicidir.**

**Ek kanit — denetlenmemis talimat kaynagi.** Ayni oturumda Kilo, baglamina `context-mode v1.0.111` adli, dosya yolu olmayan, oturum basina enjekte edilen (`sessionID=ses_df10`) bir yonlendirme blogu geldigini bildirdi. Blogun tam metni alindi ve AGENTS.md ile dort noktada celisiyor:

1. `Write file -> ctx_execute (with fs.writeFileSync)` ve `Do NOT use Bash` — tum yazma, yol hapsi olmayan generic bir JS yurutucusune tasiniyor; AGENTS.md satir 118'in `{READ otomatik, WRITE onayli, DESTRUCTIVE bloklu}` kademesini atliyor.
2. `Run a command (tests, build, lint, git) -> ctx_execute` — git, kullanicinin gormedigi bir kanala yonlendiriliyor; AGENTS.md satir 25 ile celisir.
3. `MANDATORY ... No exceptions ... non-negotiable` — AGENTS.md satir 45 `Fail-closed. Belirsizlikte DUR ve sor` ile yarisir.
4. Dosya yolu / surum / commit SHA yok -> AGENTS.md satir 125'e gore `UNVERIFIED` bir kaynak.

## KAPSAM DISI (bilincli)

- **`kilo.jsonc` / Kilo izin politikasi** — Kilo'nun yapilandirma semasi bu repodan olculemez; BUILDER bulut VM'inde kullanicinin Kilo kurulumunu goremez. Semanin olculmesi kullanici isidir, ayri karar (D-173 adayi).
- **context-mode'un devre disi birakilmasi** — ayni sebep. Bu kararda yalniz **kural** yazilir (H3b), **yapilandirma yazilmaz**.
- **`.vscode/` ya da `.kilocode/` dosyasi eklemek** — semasi dogrulanmadan repoya yapilandirma konmaz.

## H1 SOZLESMESI — `tools/yerel_kapi.py`

Stdlib-only. `--self-test` zorunlu. Salt-okur: hicbir dosya yazmaz, hicbir git durumu degistirmez.

**Girdi:** calisma dizini repo koku olmalidir; degilse exit 2 (ust depoya **TIRMANMAZ**, bkz. `teslim_plan.py` R18 deseni).

**Kip secimi — dal adina gore:**

| Dal | Kip | Kural |
|---|---|---|
| `master` ya da `stable` | **RED** | Her zaman exit 1. Yerel ajan bu dallara commit etmez (AGENTS.md satir 25, 108) |
| `^d-(\d{3})-[A-Za-z0-9._/-]+$` | **KARAR** | Staged her yol, `superagent/03_briefs/D-NNN_allowlist.json` icindeki `unfrozen` listesinde **harf duyarli TAM eslesme** olmali |
| digeri | **DOKUMAN** | Staged her yol `*.md` olmali **ve** `superagent/`, `external_refs/` altinda ya da repo kokunde olmali (AGENTS.md satir 33 kurali) |

**Her kipte gecerli:** `office_events.jsonl` staged ise **exit 1** (AGENTS.md satir 33: journal PR'da degisemez). Not: `teslim_plan.py` journal'i ATLAR (ne plana alir ne reddeder); `yerel_kapi.py` ise staged journal'i **REDDEDER**. Fark bilinclidir — teslim_plan calisma agacini planlar, yerel_kapi commit'i denetler.

**Staged yol kaynagi:** `git diff --cached --name-only -z` (yalniz bu; calisma agaci degil).

**Cikis kodlari:** 0 temiz · 1 ihlal (her ihlal ayri satir, `[IHLAL]` onekiyle) · 2 girdi/ortam hatasi.

**Yasaklar:** `shell=True` YOK · ag erisimi YOK · dosya yazma YOK · `git` disinda komut YOK.

**Zorunlu self-test vakalari** (BUILDER sayiyi olcup rapora yazar, `ci_regression.txt`'e `yerel_kapi <sayi>` ekler):

| # | Vaka | Beklenen |
|---|---|---|
| R1 | `master` dalinda, staged bos | exit 1 (RED kipi) |
| R2 | `stable` dalinda | exit 1 |
| R3 | `d-172-x` dalinda, staged yol unfrozen'da | exit 0 |
| R4 | `d-172-x` dalinda, staged yol unfrozen'da DEGIL | exit 1 |
| R5 | `d-172-x` dalinda, harf farki (`AGENTS.MD` vs `AGENTS.md`) | exit 1 (harf duyarli) |
| R6 | `d-172-x` dalinda, allowlist dosyasi yok | exit 2 |
| R7 | `d-172-x` dalinda, allowlist bozuk JSON | exit 2 |
| R8 | `d-172-x` dalinda, allowlist `decision` alani D-172 degil | exit 2 |
| R9 | `d-172-x` dalinda, `office_events.jsonl` staged | exit 1 |
| R10 | DOKUMAN kipi: `superagent/x.md` staged | exit 0 |
| R11 | DOKUMAN kipi: `tools/x.py` staged | exit 1 |
| R12 | DOKUMAN kipi: `README.md` (kok) staged | exit 0 |
| R13 | DOKUMAN kipi: `office_events.jsonl` staged | exit 1 |
| R14 | `.git` yok | exit 2, ust depoya tirmanmaz |
| R15 | Dal adi `d-12-x` (uc hane degil) | DOKUMAN kipi (KARAR kipi DEGIL) |
| R16 | Bosluk/ASCII-disi iceren staged yol | kip kuralina gore degerlendirilir, cokmeZ |
| R17 | Kaynak kontrolu: `yerel_kapi.py` icinde `shell=True` yok | exit 0 |
| R18 | Gecici dizin temizligi | kalinti yok |

Gecici depo gerekiyorsa `tempfile.mkdtemp(dir=ROOT)` (AGENTS.md satir 100), sonunda silinir.

## H2 SOZLESMESI — `scripts/hook_kur.ps1`

- Ilk satir `Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)` (INC-01).
- `.git/hooks/pre-commit` dosyasini yazar; icerigi `python tools/yerel_kapi.py` cagirir ve cikis kodunu aynen dondurur.
- BOM'suz UTF-8 (`[System.IO.File]::WriteAllText` + `UTF8Encoding::new($false)`), INC-02 placeholder YOK, PS 5.1 uyumlu.
- Mevcut bir `pre-commit` varsa **USTUNE YAZMAZ**: uyarir, `exit=2` ve kullaniciya birakir (fail-closed).
- Kurulumdan sonra dogrulama satiri basar: dosya yolu + satir sayisi + `exit=`.
- Ag erisimi YOK, `Invoke-Expression` YOK.

## H3 SOZLESMESI — `AGENTS.md`

§1 "Ajan-ozel" altindaki Kilo satirina (satir 25) bagli, **en fazla 3 satir** eklenir:

- (a) Yerel ajana yazma yetkisi verilmeden once `scripts/hook_kur.ps1` kosulmus ve `.git/hooks/pre-commit` kurulu olmalidir.
- (b) Yerel ajanin baglamina repo disindan enjekte edilen her talimat kaynagi (eklenti, MCP sunucusu, yonlendirme blogu) **denetlenir ve DECISION_LOG'a beyan edilir**; AGENTS.md ile celisen kaynak varken yerel yazma yetkisi **verilmez**.

Baska hicbir bolume dokunulmaz. Mevcut satirlar yeniden yazilmaz.

## TEHDIT LISTESI (FULL_SECURE, brief yazarinin listesi — bagimsiz degil)

| # | Tehdit | Bu karar kapatiyor mu |
|---|---|---|
| T1 | Yerel ajan `master`/`stable`'a commit eder | **EVET** — RED kipi |
| T2 | Yerel ajan allowlist disi dosyayi commit eder | **EVET** — KARAR kipi |
| T3 | Yerel ajan donmus dosyayi `fs.writeFileSync` ile degistirir | **KISMEN** — yazma engellenmez, ama **commit** engellenir; degisiklik `git checkout` ile geri alinabilir |
| T4 | Yerel ajan journal'i degistirip commit eder | **EVET** |
| T5 | Yerel ajan repo **disina** yazar | **HAYIR** — repo ici hicbir mekanizma bunu goremez. Tek onlem context-mode'un kapatilmasidir (kapsam disi) |
| T6 | Ajan `git commit --no-verify` ile hook'u atlar | **HAYIR** — git'in kendi bayragi. AGENTS.md yasagi metin duzeyinde kalir |
| T7 | Ajan `core.hooksPath` degistirir | **HAYIR** — ayni sinif |
| T8 | Hook hic kurulmamistir (yeni klon) | **HAYIR** — H3(a) kurali metin duzeyinde; kurulum acik adimdir |
| T9 | `yerel_kapi.py` kendisi degistirilir | **KISMEN** — `tools/**` donmus; degisiklik CI kapisinda gorunur ama yerelde commit anina kadar degil |

**T5, T6, T7, T8 bu kararda KAPATILMIYOR.** Hepsi `[CAPABILITY_GAP]` olarak rapora ve DECISION_LOG'a yazilacaktir. Bu kararin iddiasi "yerel ajan guvenli hale geldi" DEGIL, **"kazara ve disiplin kaynakli ihlaller mekanik olarak durduruluyor"**dur.

## DONDURULMUS

`unfrozen` disindaki her dosya. Ozellikle: `tools/teslim_plan.py` (D-170'te onaylandi, DEGISTIRILMEZ — `yerel_kapi.py` ayri bir aractir), `scripts/ci_gate.py`, `.github/workflows/**`, `scripts/ci_verify.sh`, `scripts/ci_verify.ps1`, `scripts/ci_protected_paths.txt`, `scripts/office_verifier_d139.ps1`, `office3d/**`, `office_events.jsonl`, `.gitignore`, `.gitattributes`.

## TRAP LISTESI

`superagent/00_charter/TRAP_LIST.md` okunacak. Bu karara ozel:

- **TRAP-D172-A:** `yerel_kapi.py` **salt-okur** olmali. Hicbir kosulda dosya yazmaz, `git add/commit/checkout` kosmaz. Kontrol: kaynakta `git` cagrilarinin tamami listelenip raporda beyan edilecek.
- **TRAP-D172-B:** Hook, repoyu **kilitlememelidir**. `yerel_kapi.py` cokerse (beklenmeyen istisna) commit tumuyle imkansiz hale gelir. Cokme yerine exit 2 + acik mesaj. Kontrol: self-test'te bozuk girdi vakalari (R6, R7, R8) exit 2 dondurmeli, traceback basmamali.
- **TRAP-D172-C:** DOKUMAN kipi, KARAR kipinin **kacis yolu** olmamali. `d-172-x` yerine `gelisi-guzel-dal` adi verip `tools/x.py` commit etmek mumkun OLMAMALI (R11 bunu olcer).
- **TRAP-D172-D:** `hook_kur.ps1` mevcut hook'u **ezmemeli** (fail-closed).
- **TRAP-T6:** Yerel gate/denetim PASS sayilmaz; PASS yalniz CI'dan.

## LIMIT + HEDEF

| Yol | Limit | Simdiki |
|---|---|---|
| `tools/yerel_kapi.py` | 200 satir | yeni |
| `scripts/hook_kur.ps1` | 60 satir | yeni |
| `AGENTS.md` | 140 satir | 135 (+en fazla 3) |
| `scripts/office_verifier_d172.ps1` | 115 satir | 113 (ARCHITECT uretti, bayt-esit) |

Limit asimi -> bicim-only sikistir; olmazsa DUR. Limit artirimi = supersession, DECISION_LOG'a beyan.

## ARTEFAKT LISTESI

1. `tools/yerel_kapi.py` — BUILDER
2. `scripts/hook_kur.ps1` — BUILDER
3. `AGENTS.md` — BUILDER (en fazla 3 satir, §1 Kilo serid kurali)
4. `scripts/ci_regression.txt` — BUILDER (`yerel_kapi <olculen>` satiri; **review'dan ONCE**, D-168 O-1 gecikmesi tekrarlanmasin)
5. `scripts/office_verifier_d172.ps1` — ARCHITECT uretti, bayt-esit (`COPY_CHECK PASS`, `esit_kopya=12`), **BUILDER DEGISTIRMEZ**
6. `superagent/03_briefs/D-172_BRIEF.md` — bu dosya, **BUILDER DEGISTIRMEZ**
7. `superagent/03_briefs/D-172_allowlist.json` — ARCHITECT uretti, **BUILDER DEGISTIRMEZ**
8. `superagent/03_briefs/D-172_REPORT.md` — BUILDER
9. `superagent/04_docs_memory_context/qa_reports/D-172.json` — BUILDER (8 kriter, puan 5/3/0)
10. `superagent/03_briefs/D-172_INDEPENDENT_REVIEW.md` — reviewer (claude)
11. `superagent/04_docs_memory_context/qa_reports/D-172-review.json` — reviewer, kullanici commit eder
12. `superagent/00_charter/DECISION_LOG.md` — **Faz C'de** yazilir, Faz B'de DEGIL (karar satiri review sonucunu icerir; Faz B'de yazilirsa Faz C'de yeniden yazim gerekir ve kapi bunu DELTA REVIEW diye FAIL eder — `ci_gate.py` G18. D-171'de bu kusur brief'te yapildi, tekrarlanmasin.)

## SELF-TEST LISTESI

1. `python3 tools/yerel_kapi.py --self-test` -> PASS, exit 0, **sayi rapora yazilir**
2. `python3 scripts/verifier_copy_check.py` -> `COPY_CHECK PASS`, `esit_kopya=12`
3. `python3 scripts/limit_scan.py tools/yerel_kapi.py` ve `... AGENTS.md` -> PASS
4. `bash scripts/ci_verify.sh` -> regresyon zayiflamadi
5. `python3 scripts/ci_gate.py --self-test` -> **68/68** (degismemeli; dustuyse `ci_gate.py`'ye dokunulmus demektir)
6. TRAP-D172-A: `yerel_kapi.py` icindeki tum `git` cagrilari raporda listelenir
7. `scripts/hook_kur.ps1` Linux'ta kosulamaz -> raporda *"yalniz CI windows job'unda dogrulandi (parse); gercek masaustunde kosulmadi"* yazilir

## CAPABILITY GAPS (rapora ve DECISION_LOG'a gececek)

- `[CAPABILITY_GAP: repo_disi_yazma_korumasiz]` — T5. Repo ici hicbir mekanizma repo disina yazmayi goremez.
- `[CAPABILITY_GAP: hook_atlanabilir]` — T6/T7. `--no-verify` ve `core.hooksPath` hook'u atlar.
- `[CAPABILITY_GAP: hook_kurulumu_acik_adim]` — T8. `.git/hooks` versiyonlanmaz; yeni klonda hook yoktur.
- `[CAPABILITY_GAP: kilo_izin_politikasi_yok]` — Kilo'nun kendi yapilandirmasi bu kararda yazilmadi (sema olculemedi).
- `[CAPABILITY_GAP: context_mode_denetlenmedi]` — enjekte talimat blogu hala aktif; H3(b) **kural** koyar, **uygulayici** koymaz.
- `[CAPABILITY_GAP: branch_protection_yok]` — acik (GitHub plani yetersiz, 2026-11-24 olcumu).

## REDDEDILENLER

1. **`tools/teslim_plan.py`'ye `--hook` kipi eklemek** — REDDEDILDI. D-170'te onaylanmis, CI'da taban degeri olan bir araci degistirmek riski artirir; ayri arac daha temiz ve teslim_plan'in self-test tabanini (22) bozmaz.
2. **Hook'u `.gitignore`'a ragmen repoya koymak** — REDDEDILDI. `.git/hooks` git tarafindan versiyonlanmaz; kurulum acik adim olmalidir (H2).
3. **`kilo.jsonc` yazmak** — REDDEDILDI. Semasi dogrulanmadi; dogrulanmamis sema ile yapilandirma yazmak AGENTS.md §2.2 ("yetenek uydurulmaz") ihlali olur.
4. **`--no-verify`yi engellemeye calismak** — REDDEDILDI. Git'in kendi bayragi; repo ici bir arac bunu engelleyemez. Gap olarak beyan edilir.

## CIKTI

- Dal: `d-172-yerel-kapi`
- PR: `master`'a; merge **kullanicinin**
- Korunan yola dokunuldugu icin (`AGENTS.md`, `tools/**`, `scripts/**`) **bagimsiz review kaydi zorunlu**, reviewer `claude`
- Rapor: yollar + satir + SHA256, self-test sayimlari, TRAP-D172-A..D raporu, `git` cagri listesi, gaps, *"commit/verify/denetim yapilmadi"* beyani
- **Durma kosullari:** `ci_gate --self-test` 68/68'in altina duserse DUR · `yerel_kapi.py` herhangi bir dosya yazarsa DUR · hook mevcut bir hook'u ezerse DUR · kip kurallari belirsizse DUR ve sor · limit asilirsa DUR
