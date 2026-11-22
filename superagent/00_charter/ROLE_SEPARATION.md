# ROLE SEPARATION — rol ayrimi ve commit kapisi (D-116)

**Modul:** `tools/role_gate.py` (172 satir) · **Ilke:** fail-closed · stdlib-only · ag/LLM yok.

## 1. Roller ve yetkiler (veri tablosu)

| Rol | Yetkiler | Not |
|---|---|---|
| ARCHITECT | write_brief | plan/brief yazar |
| BUILDER | write_code, run_selftest | yalniz kod + self-test; verify/commit YASAK |
| VERIFIER | run_verify, write_verify | bagimsiz dogrulama; verify kaydi yazar |
| COMMITTER | commit, run_audit | verify'i gate'ten gecirip commit atar |

- Bilinmeyen veya bos rol -> `DENY` (`unknown_role`). Varsayilan KAPALI.
- `PERMISSIONS` kod dagilimi degil, veri tablosudur; yetki koddan turetilmez.

## 2. Commit oncesi 6 kosul (hepsi zorunlu)

`check(decision_id, "commit", actor)` sirasiyla:
1. `qa_reports/D-<id>-verify.jsonl` VAR.
2. Son kayit `verdict == "PASS"`.
3. Son kayit `frozen_violations == 0`.
4. `checks[]` icinde her kayit `pass == true`.
5. COMMITTER actor != son kaydin `builder_actor` (ayrim zorunlu).
6. Son kaydin `decision_id` == istenen karar (baska kararin verify'i gecmez).

Herhangi biri saglanmazsa `DENY` + gerekce; sessiz ret YOK.

## 3. Actor kimligi

- Actor `{"id": str, "role": str}` olarak self-declared'dir.
- Kimlik dogrulama ve kriptografik imza YOK -> [CAPABILITY_GAP].
- Bos/bilinmeyen rol fail-closed DENY.

## 4. Ayni-kisi kurali

- ARCHITECT actor == VERIFIER actor SERBEST (ayni kisi olabilir).
- Yalniz BUILDER ile COMMITTER ayni olamaz (kosul 5).
- Gerekce: yazan ile onaylayan ayrilir; planlayan dogrulayabilir.

## 5. Append-only verify kaydi

- Sema: `{decision_id, verdict, frozen_violations, builder_actor, verifier_actor, verified_at, checks:[{name, expected, actual, pass}]}`.
- `write_verify()` var olan dosyaya YENI SATIR ekler; uzerine yazmaz/silmez.
- Eksik alan veya yanlis tip -> `BLOCKED` (provenance tarzi fail-closed).
- Gate SON kaydi okur; re-verify oncekini supersede eder, gecmis korunur.

## 6. Ret olayi, escalation

- Her DENY bir `reason` uretir: `verify_missing`, `verdict_not_pass`, `frozen_violations`, `checks_failed`, `actor_separation`, `decision_mismatch`, `incomplete_record`, `action_not_permitted`, `unknown_role`.
- Ret sessiz degil; JSON olarak doner (`allowed=false`, `reason`, `evidence`).
- Kilitlenmede escalation kullaniciya (RG-17); otomatik bypass YOK.

## 7. Capability gaps

- actor_identity_unverified · no_cryptographic_signing · gate_advisory_not_sandbox · session_isolation_manual · single_machine_trust

## 8. OTONOM MOD (D-139, kullanici karari 2026-11-22)

Bulut akisinda (Devin + GitHub) roller su sekilde atanir. §1-§7 yerel `role_gate.py` akisi (Kilo/yerel ajan + kullanici) icin gecerli kalir; `tools/role_gate.py` DEGISMEDI. §1 tablosundaki "BUILDER verify/commit YASAK" bulut akisinda su anlama gelir: BUILDER kendi olcumunu kanit sayamaz ve guvenlik-kritik PR'i merge edemez.

| Rol | Kim | Kanit |
|---|---|---|
| ARCHITECT + BUILDER | Devin (ayni oturum) | dal `d-NNN-kisa-ad`, PR |
| VERIFIER | GitHub Actions `verify` workflow'u (ubuntu-24.04 + windows-2025) | Actions run URL'si + olculen commit SHA + agac SHA |
| Bagimsiz review (korunan yola dokunan PR) | taze baglamli AYRI oturum, kod yazmaz; sablon `REVIEW_BRIEF_TEMPLATE.md` | `qa_reports/D-NNN-review.json` (`reviewed_sha`, bulgu sayilari, `report_sha256`) + filtresiz rapor `superagent/03_briefs/D-NNN_INDEPENDENT_REVIEW.md` |
| COMMITTER | guvenlik-disi PR: Devin (squash) · guvenlik-kritik PR: kullanici | `needs-independent-review` etiketi; Devin guvenlik-kritik PR'i merge ETMEZ |
| OPERATOR (veto) | kullanici | her an durdurur / geri aldirir; `git config --local agentos.guncelleme off` guncellemeyi dondurur |

**Merge kosullari (hepsi zorunlu; 1-5'i `scripts/ci_gate.py` + `scripts/ci_verify.*` MEKANIK olcer):**
1. PR'in SON commit'inde `verify` workflow'unun iki job'u yesil; dal base ile guncel.
2. Karar kapisi PASS: karar ID'siz PR yalniz `*.md`; kod icin dal `d-NNN-ad` + allowlist + `-DryRun/-BaseRef` destekli verifier; karar ID'si base `DECISION_LOG.md`'de kayitli degil; `frozen_src_m=0` (`--no-renames`, harf duyarli; journal degisemez; verify kaydi append-only); regresyon listesi kuculmemis.
3. Windows job'u kararin verifier'ini `-DryRun -BaseRef origin/<base>` ile KOSMUS ve PASS vermis (limitler, frozen, self-test'ler, journal SHA). Atlanan olcum yesil sayilmaz.
4. PR korunan yola (`scripts/ci_protected_paths.txt`, BASE daldan okunur) dokunuyorsa: review kaydi var, `yuksek=0`, `reviewed_sha` head'in atasi ve review'dan sonra yalniz kapanis yollari degismis (aksi halde delta review).
5. PR'a eklenen PASS verify kaydi CI kanitlidir: `verifier_actor="github-actions"`, `commit_sha`, `tree_sha`, `run_url`, `record_sha256`; CI bu run'in `conclusion=success` ve `head_sha=commit_sha` oldugunu `gh api` ile olcer.
6. Guvenlik-kritik PR'i kullanici merge eder (Devin etmez).

**Kosul 5 (BUILDER != COMMITTER) nasil karsilanir:** Guvenlik-disi PR'da BUILDER ve COMMITTER ayni kimliktir (`devin`); yerel `role_gate --check D-NNN commit COMMITTER devin` bu yuzden `actor_separation` ile DENY verir ve bu BEKLENEN davranistir. Ayrim, olcen tarafin (VERIFIER = `github-actions`) BUILDER'dan farkli olmasiyla; guvenlik-kritik PR'da ayrica inceleyen (ayri oturum) ve merge eden (kullanici) tarafin farkli olmasiyla saglanir. Kimlikler sahte ayristirilmaz (`devin-builder` / `devin-committer` gibi adlar YASAK).

**Verify kaydini kim yazar:** satiri CI uretir (`ci_gate.py --emit-record`, windows job log'unda `VERIFY_RECORD_BEGIN/END` arasi); BUILDER yalniz bu satiri dosyaya ekler ve `written_by` alani bunu beyan eder. Yerel verifier (`office_verifier_dNNN.ps1`) `-VerifierActor github-actions` degerini REDDEDER; `github-actions` etiketli kaydin tek kaynagi CI'dir. Kayit commit'i yeni bir HEAD uretir: kayit ONCEKI commit'in kosusunu gosterir, CI o commit'ten sonra yalniz kapanis yollarinin degistigini olcer. Squash sonrasi `commit_sha` `master`'da bulunmaz; `tree_sha` ve `run_url` kalici kanittir.

**Verifier kayit kurali (errata E2, D-139):** yerel akista olcum FAIL ise FAIL kaydi HER ZAMAN eklenir (gate SON kaydi okur -> eski PASS gecersiz kalir). `-DryRun` hicbir zaman kayit yazmaz ve gate kosmaz. PR'a FAIL kaydi eklemek her zaman serbesttir. Test: `scripts/office_verifier_e2_test.ps1` (E1-E12, CI windows job'u).

**Guncelleme kanali:** `OFIS_AC` -> `scripts/ofis_guncelle.py` yalniz `stable` dalini ileri sarar. `stable`, `master` push'unda iki job yesilse `promote` job'u tarafindan ilerletilir (job repo kodu kosmaz, checkout yapmaz; `contents: write` yalniz bu job'da; commit `master`'a merge edilmis bir PR'a ait degilse terfi YOK). Tuketici tarafi (R2, review N-1/N-3): `ofis_guncelle.py` `stable`'in uzak `master`'in atasi/esiti oldugunu ve gelen agacta harf cakismasi olmadigini OLCER; degilse guncelleme yapmaz. `stable`'a elle push YASAK.

**Capability gaps (otonom mod):**
- [CAPABILITY_GAP: branch_protection_yok] — `master` icin branch protection / zorunlu status check'i ajan AYARLAYAMAZ (entegrasyon erisimi yok, olculdu: API 403). Kapali oldugu surece `master`'a dogrudan push ve kirmizi CI ile merge teknik olarak mumkundur; yukaridaki kosullar yalniz ajan disiplinidir. Kapatma = kullanici ayari: `master` icin PR zorunlu + zorunlu check `ubuntu`, `windows`, `gate` + "Require review from Code Owners" + force-push/silme kapali; `stable` icin force-push/silme kapali ve yazma yalniz Actions. Bu ayar acilana kadar otonom mod "kapi" SAYILMAZ (bagimsiz review O-7: ACIK, kullanici eylemi).
- [CAPABILITY_GAP: ci_tanimi_pr_icinden] — R2 (review N-5): karar kapisi AYRI `gate` job'unda, PR kodu kosturmadan, BASE daldaki `scripts/ci_gate.py` ile kosar (base'de yoksa BOOTSTRAP: yalniz kapiyi ilk getiren PR); korunan liste ve regresyon tabani da BASE'den okunur. KALAN: `pull_request` olayinda workflow DOSYASININ kendisi ve olcum betikleri (`ci_verify.*`, self-test'ler) PR'in surumudur; workflow'u degistirip `gate` job'unu etkisizlestiren bir PR'i mekanik olarak yalniz CODEOWNERS onayi (branch protection) durdurur. "Review kaydi olmadan yesil olmaz" garantisi workflow'a dokunmayan PR'lar icin gecerlidir. Korunan liste disindaki yeni bir modulun guvenlik-kritik olup olmadigina BUILDER karar verir.
- [CAPABILITY_GAP: harf_duyarsiz_disk] — R2 (review N-1): kapi harf varyanti/cakismasi olan yolu reddeder, korunan yol eslesmesi harf duyarsizdir, `ofis_guncelle.py` cakismali agaci almaz; bunlar iki OS'ta ham index ile kurulan test agaclarinda olculdu. Gercek NTFS calisma agacindaki davranis ve CODEOWNERS'in harf duyarliligi UNVERIFIED.
- [CAPABILITY_GAP: docs_only_dizinleri] — R2 (review N-2): karar ID'siz PR yalniz `superagent/`, `external_refs/` altinda ve kokte `agentos*.md` / `README.md` icin `*.md` degistirebilir; viewer'in tamami, `superagent/05_skills/**` ve ajan talimat dosyalari (`CLAUDE.md`, `SKILL.md`, `.kilocode/**`, `.claude/**`, `.cursor/**`, `.devin/**`, `.agents/**`) korunan yoldur. Hangi yerel ajanin hangi dosyayi otomatik yukledigi UNVERIFIED; liste eksik kalabilir.
- [CAPABILITY_GAP: review_kaydi_builder_yazar] — review kaydini ve rapor kopyasini repoya BUILDER ekler; CI yalniz tutarliligi (SHA, rapor ozeti, sonraki degisiklikler) olcer, raporun gercekten bagimsiz oturumdan geldigini olcemez. Ara onlem (R2, review O-6): kapi `session_url`'in `https://app.devin.ai/sessions/<32 hex>` biciminde oldugunu ve raporun `reviewed_sha`'yi metin olarak icerdigini olcer. Asil telafi: kullanici merge oncesi `report_sha256`'yi review oturumundaki ekin ozetiyle karsilastirir; kalici kapatma = CODEOWNERS onayi (O-7).
- [CAPABILITY_GAP: verify_kaydi_imzasiz] — kayit imzali degildir; CI run sonucunu ve SHA'lari olcer ama kayit govdesinin log'daki satirla byte-esitligini olcmez (`record_sha256` yalniz ic tutarlilik). R2 (review O-5): run'in `pull_request` olayi oldugu ve PR'in base dalina acildigi `gh api` ile olculur.
- [CAPABILITY_GAP: otonom_committer_equals_builder] — guvenlik-disi PR'da merge eden ile yazan ayni ajan; telafi = CI + karar kapisi + kullanici vetosu.
- [CAPABILITY_GAP: ofis_ac_stable_guveni] — `stable`'a giren her sey kullanici makinesinde kosar ve kontrol token'ina erisir; `stable` yalniz CI-yesil `master` commit'idir ama `master`'a ne girecegi branch protection olmadan zorlanmaz. `promote` job'u (PR-aidiyet kontrolu dahil) merge oncesi HIC kosulamaz: ilk `master` push'unda olculecek, o zamana kadar UNVERIFIED (hata verirse `stable` ilerlemez = fail-closed). `ofis_guncelle.py` gercek Windows masaustunde DOGRULANMADI (yalniz CI self-test'i). Guncellemede Enter onayi YOKTUR (kullanici karari: guncelleme kendiliginden; veto anahtari ve `refs/ofis/onceki` ile geri donus var).
