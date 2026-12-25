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

Bulut akisinda (Devin + GitHub) roller su sekilde atanir. §1-§7 yerel `role_gate.py` akisi (Kilo/yerel ajan + kullanici) icin gecerli kalir; `tools/role_gate.py` DEGISMEDI. §1 tablosundaki "BUILDER verify/commit YASAK" bulut akisinda su anlama gelir: BUILDER kendi olcumunu kanit sayamaz ve C-3 listesi disinda HICBIR PR'i merge edemez.

**Merge yetkisi (C-1; Claude bagimsiz denetimi + kullanici karari 2026-11-23):** Platform zorlamasi (branch protection) aktif olana kadar merge'ler kullanicinindir; Devin, C-3 (D-278) disinda hicbir PR'i merge etmez (docs-only ve guvenlik-disi PR dahil). Otonom merge, branch protection acildiktan sonra AYRI bir kararla geri acilir; o karar alinana kadar bu belgede ya da `AGENTS.md`'de C-3 disinda Devin'e merge yetkisi veren hicbir satir gecerli degildir.

**Sinirli merge istisnasi (C-3, D-278; operator karari 2026-12-25):** Operator, C-1 yasagi ve riski kendisine yazildiktan sonra Devin'e yalniz su 14 karar icin merge yetkisi verdi: D-255, D-259, D-260, D-261, D-264, D-265, D-266, D-267, D-268, D-269, D-270, D-275, D-276, D-277. Kosullar (hepsi zorunlu):
1. Asagidaki merge kosullari 1-5 PR'in SON commit'inde saglanir; merge edilen SHA, olculen SHA'dir.
2. Bagimsiz review kaydi gecerlidir, `yuksek=0`; PR'da acik review bulgusu yoktur.
3. Durma kosulu (`AGENTS.md` §1b) ya da suphe varsa merge edilmez, kullaniciya donulur.
4. Listeye yeni karar ajan tarafindan eklenemez; her ekleme ayri operator karari ve kullanicinin merge'udur. Tek ek: bu kurali getiren D-278 PR'ini da, operatorun ayri ve acik talimatiyla (2026-12-25), bir kerelik ve ayni kosullarla Devin merge eder; bu belgede ve `AGENTS.md`'de "C-3 listesi" bu PR'i da kapsar.
5. Yetki, liste bitince ya da operator geri aldigini yazinca biter; geri alma icin PR gerekmez.

| Rol | Kim | Kanit |
|---|---|---|
| ARCHITECT + BUILDER | Devin (ayni oturum) | dal `d-NNN-kisa-ad`, PR |
| VERIFIER | GitHub Actions `verify` workflow'u (ubuntu-24.04 + windows-2025) | Actions run URL'si + olculen commit SHA + agac SHA |
| Bagimsiz review (korunan yola dokunan PR) | `claude`, `deepseek` (D-218) ya da `human` (BUILDER'dan farkli kimlik; `devin-separate-session` korunan yolda GECERSIZ), kod yazmaz; sablon `REVIEW_BRIEF_TEMPLATE.md`; kayit inceleyicinin bayt degismemis ciktisidir, kullanici ya da D-220 geregi operator yetkisiyle BUILDER commit eder | `qa_reports/D-NNN-review.json` (`reviewer`, `builder`, `reviewed_sha`, bulgu sayilari, `session_url`, `report_sha256`) + filtresiz rapor `superagent/03_briefs/D-NNN_INDEPENDENT_REVIEW.md` |
| COMMITTER | kullanici; C-3 listesindeki PR'larda Devin | Devin C-3 disinda hicbir PR'i merge ETMEZ; korunan yola dokunan PR `needs-independent-review` etiketi alir |
| OPERATOR (veto) | kullanici | her an durdurur / geri aldirir; `git config --local agentos.guncelleme off` guncellemeyi dondurur |

**Merge kosullari (hepsi zorunlu; 1-5'i `scripts/ci_gate.py` + `scripts/ci_verify.*` MEKANIK olcer):**
1. PR'in SON commit'inde `verify` workflow'unun uc job'u (`ubuntu`, `windows`, `gate`) yesil; dal base ile guncel.
2. Karar kapisi PASS: karar ID'siz PR yalniz `*.md`; kod icin dal `d-NNN-ad` + allowlist + `-DryRun/-BaseRef` destekli verifier; karar ID'si base `DECISION_LOG.md`'de kayitli degil; `frozen_src_m=0` (`--no-renames`, harf duyarli; journal degisemez; verify kaydi append-only); regresyon listesi kuculmemis.
3. Windows job'u kararin verifier'ini `-DryRun -BaseRef origin/<base>` ile KOSMUS ve PASS vermis (limitler, frozen, self-test'ler, journal SHA). Atlanan olcum yesil sayilmaz.
4. PR korunan yola (`scripts/ci_protected_paths.txt`, BASE daldan okunur) dokunuyorsa: review kaydi var, `reviewer` `REVIEWER_REGISTRY.json`'da `kritik: true` olan bir kimlik, `reviewer != builder`, `session_url` reviewer kimliginin defterdeki `url_tipi` deseninde, `report_sha256` rapor dosyasiyla esit, `yuksek=0`, `reviewed_sha` head'in atasi ve review'dan sonra yalniz kapanis yollari degismis (aksi halde delta review).
5. PR'a eklenen PASS verify kaydi CI kanitlidir: `verifier_actor="github-actions"`, `commit_sha`, `tree_sha`, `run_url`, `record_sha256`; CI bu run'in `conclusion=success` ve `head_sha=commit_sha` oldugunu `gh api` ile olcer.
6. PR'i kullanici merge eder (C-1); yalniz C-3 listesindeki PR'i Devin merge edebilir. Bu kosul mekanik OLCULMEZ (branch protection yok).

**Kosul 5 (BUILDER != COMMITTER) nasil karsilanir:** C-1 sonrasi COMMITTER kullanicidir, BUILDER `devin`'dir; kosul bulut akisinda da saglanir. C-3 listesindeki PR'larda BUILDER = COMMITTER olur ve kosul SAGLANMAZ; operator bu riski yazili kabul etti (D-278) (yerel `role_gate --check D-NNN commit COMMITTER devin` `actor_separation` ile DENY verir; bu BEKLENEN davranistir). Ayrica olcen taraf (VERIFIER = `github-actions`) ve korunan yolda inceleyen taraf (defterde `kritik: true` olan kimlik; kapi `reviewer != builder` olcer) BUILDER'dan farklidir. Kimlikler sahte ayristirilmaz (`devin-builder` / `devin-committer` gibi adlar YASAK).

**Verify kaydini kim yazar:** satiri CI uretir (`ci_gate.py --emit-record`, windows job log'unda `VERIFY_RECORD_BEGIN/END` arasi); BUILDER yalniz bu satiri dosyaya ekler ve `written_by` alani bunu beyan eder. Yerel verifier (`office_verifier_dNNN.ps1`) `-VerifierActor github-actions` degerini REDDEDER; `github-actions` etiketli kaydin tek kaynagi CI'dir. Kayit commit'i yeni bir HEAD uretir: kayit ONCEKI commit'in kosusunu gosterir, CI o commit'ten sonra yalniz kapanis yollarinin degistigini olcer. Squash sonrasi `commit_sha` `master`'da bulunmaz; `tree_sha` ve `run_url` kalici kanittir.

**Verifier kayit kurali (errata E2, D-139):** yerel akista olcum FAIL ise FAIL kaydi HER ZAMAN eklenir (gate SON kaydi okur -> eski PASS gecersiz kalir). `-DryRun` hicbir zaman kayit yazmaz ve gate kosmaz. PR'a FAIL kaydi eklemek her zaman serbesttir. Test: `scripts/office_verifier_e2_test.ps1` (E1-E12, CI windows job'u).

**Guncelleme kanali:** `OFIS_AC` -> `scripts/ofis_guncelle.py` yalniz `stable` dalini ileri sarar. `stable`, `master` push'unda iki job yesilse `promote` job'u tarafindan ilerletilir (job repo kodu kosmaz, checkout yapmaz; `contents: write` yalniz bu job'da; commit `master`'a merge edilmis bir PR'a ait degilse terfi YOK). Tuketici tarafi (R2, review N-1/N-3): `ofis_guncelle.py` `stable`'in uzak `master`'in atasi/esiti oldugunu ve gelen agacta harf cakismasi olmadigini OLCER; degilse guncelleme yapmaz. `stable`'a elle push YASAK.

**Capability gaps (otonom mod):**
- [CAPABILITY_GAP: branch_protection_yok] — `master` icin branch protection / zorunlu status check'i ajan AYARLAYAMAZ (entegrasyon erisimi yok, olculdu: API 403). Kapali oldugu surece `master`'a dogrudan push ve kirmizi CI ile merge teknik olarak mumkundur; yukaridaki kosullar yalniz ajan disiplinidir. Kapatma = kullanici ayari: `master` icin PR zorunlu + zorunlu check `ubuntu`, `windows`, `gate` + "Require review from Code Owners" + force-push/silme kapali; `stable` icin force-push/silme kapali ve yazma yalniz Actions. Bu ayar acilana kadar otonom mod "kapi" SAYILMAZ (bagimsiz review O-7: ACIK, kullanici eylemi). OLCUM (2026-11-22, `gh api`): repo `private`, sahip tipi `User`, `master` `protected: false`; `rulesets` ucu HTTP 403 "Upgrade to GitHub Pro or make this repository public to enable this feature" donuyor. Yani bu ayarlar mevcut planda buyuk olasilikla ACILAMAZ (klasik branch protection icin ayni kisit UNVERIFIED). Kullanici karari: GitHub Pro, ya da repoyu public yapmak, ya da riski kabul etmek. Kullanici karari (2026-11-22): repo public olmayacak, Pro karari kullanicida, risk kabul edildi (O-7: ACCEPTED_RISK + process controls). Sonuc (C-1): ayar acilana kadar Devin, C-3 listesi disinda hicbir PR'i merge etmez ve `master`'a push etmez. Bu kural da platformca ZORLANMAZ (ajan disiplini + kullanici denetimi).
- [CAPABILITY_GAP: ci_tanimi_pr_icinden] — R2 (review N-5): karar kapisi AYRI `gate` job'unda, PR kodu kosturmadan kosar. R3 (review N-5): kapi kodu, korunan liste, regresyon tabani ve verifier sablonu once `origin/master`'dan okunur; `master`'da yoksa PR'in base dalindan, o da yoksa head'den (BOOTSTRAP; D-139 `master`'a girene kadar her PR bu yoldadir). KALAN: `pull_request` olayinda workflow DOSYASININ kendisi ve olcum betikleri (`ci_verify.*`, self-test'ler) PR'in surumudur; workflow'u degistirip `gate` job'unu etkisizlestiren bir PR'i mekanik olarak yalniz CODEOWNERS onayi (branch protection) durdurur. "Review kaydi olmadan yesil olmaz" garantisi workflow'a dokunmayan PR'lar icin gecerlidir. Korunan liste disindaki yeni bir modulun guvenlik-kritik olup olmadigina BUILDER karar verir.
- [CAPABILITY_GAP: harf_duyarsiz_disk] — R2 (review N-1): kapi harf varyanti/cakismasi olan yolu reddeder, korunan yol eslesmesi harf duyarsizdir, `ofis_guncelle.py` cakismali agaci almaz; bunlar iki OS'ta ham index ile kurulan test agaclarinda olculdu. Gercek NTFS calisma agacindaki davranis ve CODEOWNERS'in harf duyarliligi UNVERIFIED.
- [CAPABILITY_GAP: docs_only_dizinleri] — R2/R3 (review N-2, N-8): karar ID'siz PR yalniz `superagent/`, `external_refs/` altinda ve kokte `agentos*.md` / `README.md` icin `*.md` degistirebilir. Korunan yol: viewer'in tamami, `scripts/**`, `superagent/05_skills/**`, ajan talimat dosyalari, nokta ile baslayan HER kok dizin/dosya, kok dizindeki `*.md` olmayan her dosya, kontrol duzlemi modulleri ve onay politikasi (`tools/approvals.py`, `tools/exec_policy.json`). Kapi ayrica `.gitignore`'lu yolun izlenmeye alinmasini ve Windows'ta guvensiz yol adlarini (8.3 takma adi, sonu nokta/bosluk, ADS, ayrilmis ad) reddeder. KALAN: `tools/` altindaki diger moduller varsayilan olarak korunmaz (Devin'in merge yetkisi yalniz C-3 listesindedir; listeyi genisletme karari kullanicida). Hangi yerel ajanin hangi dosyayi otomatik yukledigi UNVERIFIED.
- [CAPABILITY_GAP: review_kaydi_builder_yazar] — CI yalniz kaydin tutarliligini (SHA, rapor ozeti, sonraki degisiklikler) olcer, raporun gercekten bagimsiz reviewer'dan geldigini olcemez. Kullanici karari (2026-11-22, O-6): review ve kapanis kaydini BUILDER YAZMAZ; kaydi bagimsiz reviewer uretir, kullanici commit eder. D-220 (operator karari 2026-12-20) commit kismini supersede eder: BUILDER bayt degismemis kaydi operator yetkisiyle commit edebilir ve beyan eder; guven capasi operatorun merge kararidir, mekanik telafi yoktur (kalici cozum D-222). C-3 listesinde bu capa merge aninda YOKTUR; yerine operatorun listeye verdigi onceden yetki gecer. C-2: kapi kayitta `reviewer` (`claude` | `human` | `devin-separate-session`) ve `builder` alanlarini zorunlu tutar, `reviewer != builder` olcer, korunan yolda defterde `kritik: true` olan kimlikleri kabul eder, `session_url`'i reviewer turunun deseniyle ve raporun `reviewed_sha`'yi metin olarak icerdigini olcer. KALAN: bu alanlar BEYANDIR; repoya yazabilen herkes (BUILDER dahil) sahte `reviewer` degeriyle kayit commit edebilir, kapi kimligi dogrulayamaz (ajan kapatamaz). Asil telafi: kullanici merge oncesi rapor dosyasinin SHA256'sini VE kayittaki `reviewed_sha`'yi review oturumunun son mesajiyla karsilastirir; kalici kapatma = CODEOWNERS onayi (O-7).
- [CAPABILITY_GAP: verify_kaydi_imzasiz] — kayit imzali degildir; CI run sonucunu ve SHA'lari olcer ama kayit govdesinin log'daki satirla byte-esitligini olcmez (`record_sha256` yalniz ic tutarlilik). R2/R3 (review O-5): run'in `pull_request` olayi oldugu, dalinin PR dali oldugu, o dalin TEK acik PR'inin base'inin esit oldugu ve kosudaki `gate` job'unun `success` oldugu `gh api` ile olculur.
- [CAPABILITY_GAP: otonom_committer_equals_builder] — C-1 ile KURAL DUZEYINDE kapandi; C-3 listesindeki 14 karar icin YENIDEN ACIK (operator kabul etti, D-278). Platformca zorlanmadigi icin gap acik tutulur (bkz. branch_protection_yok).
- [CAPABILITY_GAP: ofis_ac_stable_guveni] — `stable`'a giren her sey kullanici makinesinde kosar ve kontrol token'ina erisir; `stable` yalniz CI-yesil `master` commit'idir ama `master`'a ne girecegi branch protection olmadan zorlanmaz. `promote` job'u merge oncesi HIC kosulamaz: ilk `master` push'unda olculecek, o zamana kadar yazma tarafi UNVERIFIED (hata/bos deger = `stable` ilerlemez). R3 (review N-3): terfi icin commit'in `master`'a merge edilmis bir PR'a ait olmasi VE o PR head'inin `gate`, `ubuntu`, `windows` check'lerinin ucunun de `success` olmasi gerekir; iki sorgunun OKUMA tarafi gercek API'ye karsi yerelde olculdu (CI'siz D-138 PR'i -> 0/3 -> terfi yok; `gate`'i kirmizi PR head'i -> 2/3 -> terfi yok). `ofis_guncelle.py` gercek Windows masaustunde DOGRULANMADI (yalniz CI self-test'i). Guncellemede Enter onayi YOKTUR (kullanici talimati 2026-11-22: "kullanici guncellemeleri kendiliginden alsin", "kullanici artik manuel adim yapmayacak"; veto anahtari ve `refs/ofis/onceki` ile geri donus var). R3 (review N-6, N-8): commit konusu ve dosya adlarindaki kontrol karakterleri ayiklanir, 20'den fazla commit "+N commit" diye bildirilir; gelen surum diskteki izlenmeyen yerel dosyanin (ornegin `.env`) ustune yazacaksa ya da Windows'ta guvensiz yol adi tasiyorsa guncelleme YAPILMAZ.
