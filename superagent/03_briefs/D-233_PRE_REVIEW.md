# D-233 PRE_REVIEW — FULL_SECURE on-inceleme (uygulama oncesi, iskelet sha fb62806)

# D-233 BAGIMSIZ GUVENLIK REVIEW — fb62806d1a23a926787a8b40ab84387f8ab16526

## Gercek Durum (kanita bagli)

Diff kapsami 4 dosya, 238 ekleme, 0 silme; hicbiri islevsel uygulama degil:
`scripts/ci_protected_paths.txt` (M, +2), `scripts/office_verifier_d233.ps1` (A, 113 satir, sablon kopyasi),
`superagent/03_briefs/D-233_BRIEF.md` (A, 77), `superagent/03_briefs/D-233_allowlist.json` (A, 46).

Brief'in "ARTEFAKT LISTESI" (D-233_BRIEF.md:49-57) 8 kalem beyan eder; teslim edilen 4. Olculen farklar:
- `tools/test_pairing_store.py` DISKTE YOK (`wc -l` -> "No such file or directory", exit 1).
- `tools/office_pairing.py` DEGISMEMIS: 143 satir, `SESSION_SECONDS = 1800` (satir 12), `self.sessions = {}` (satir 33). Kalici store, HMAC index, 28800 sn, atomik yazma, fail-closed yukleme YOK.
- `scripts/ci_regression.txt` 26 satir ve degismemis (D-233 satiri yok); `scripts/ci_verify.sh` 76, `scripts/ci_verify.ps1` 85 satir, ikisi de diff'te yok.
- `D-233_REPORT.md`, `D-233_INDEPENDENT_REVIEW.md`, `qa_reports/D-233.json`, `qa_reports/D-233-review.json` yok; `DECISION_LOG.md` (308 satir) D-233 satiri icermiyor (`grep -rln "D-233"` yalniz BRIEF + allowlist dondu).

Kapi davranisi fail-CLOSED (olum): `scripts/ci_gate.py` BASE'den kosar ve bu PR'i en az iki noktadan kirmizi verir —
(1) `head DECISION_LOG'da D-233 satiri var` (ci_gate.py:424-425) FAIL, cunku DECISION_LOG degismedi;
(2) `scripts/ci_protected_paths.txt` korunan yoldur (`scripts/**`, ci_protected_paths.txt:6) ve `D-233-review.json` yok -> `check_review` FAIL (ci_gate.py:457-467).
Verifier'in kendisi de fail-closed: limit listesindeki dosya yoksa `MISSING`+pass=false (office_verifier_d233.ps1:33-38), `tests` icindeki `test_pairing_store` modulu yoksa `MISSING`+FAIL (satir 78-84). Yani bu PR yesile donemez; kapi atlatma bulgusu YOK.

Olumlu: korunan listeye `tools/office_pairing.py` eklenmesi gercek sikilastirmadir (pairing oturum kodu bugun korunmasizdi). Verifier sablonla bayt-esit (`verifier_copy_check.py` -> "sablonla bayt-esit (sablon D-139 -> D-233)", exit 0); bu yuzden kapi onu korunan yol saymaz (ci_gate.py:458-460) — beklenen davranis.

Brief'in KANIT iddialarindan ikisi dogrulandi: `office_pairing.py` SESSION_SECONDS=1800 + bellek-ici sessions (satir 12/33) ve `office_control.py:83` `#pair` akisi (`open_url(ORIGIN + "/#pair=" + office_pairing.issue(key))`). Ucuncu kanit (`~/gece/d233/analiz.md`) repo disinda, dogrulanamaz.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi girdisini PR'in yazmasi (allowlist) | D-233_allowlist.json:3-18; ci_gate.py:245-256, 433-435 | Degisen yol kumesi base'e gore olculur; `scripts/**` korunan -> review zorunlu | Allowlist `scripts/ci_gate.py`/`ci_verify.*` gibi kapi dosyalarini "unfrozen" yazabilir; mekanik engel yok, tek fren review kaydi (BUILDER commit edebilir, D-220) |
| Korunan yol listesinin PR tarafindan degistirilmesi | ci_protected_paths.txt:37-38; ci_gate.py:448-453 | Kapi listeyi BASE'den okur (`trusted`); PR'in surumu kendi degerlendirmesini etkilemez | Merge sonrasi yururluge girer; listeyi DARALTAN PR'i yalniz ci_gate self-test'indeki `must` listesi (ci_gate.py:872) kismen yakalar — kapsami UNVERIFIED (kosulmadi) |
| Verifier'in PR'in kendi surumu olmasi | ci_verify.ps1:72-74; ci_gate.py:240-242 | `verifier_ok` yalniz `[switch]$DryRun` + `$BaseRef` metnini arar; sablonla bayt-esit degilse korunan yol -> review | Ozel yazilmis verifier + review kaydi ile "olcmeyen yesil" uretilebilir |
| Kayit butunlugu (verify/review/DECISION_LOG) | ci_gate.py:291-320, 420-425 | PASS kaydi yalniz `verifier_actor=github-actions` + `commit_sha`/`tree_sha`/`run_url` + `record_sha256` + `gh api` run kontrolu; FAIL kaydi her zaman eklenir (verifier:96-104) | Review kaydinin kokeni mekanik kanitlanamaz (beyan) — bilinen CAPABILITY_GAP |
| Kullanici makinesinde kod (token/subprocess/path) | tools/office_pairing.py:12,33 (degismedi); office_control.py:78-83 | Bu PR'da yeni subprocess/egress/CORS yok; token dosyasi 0600 + 32-char desen kontrolu | Gelecek dilim: 8 saatlik oturum + wall-clock expiry; saat geri alma ile oturum canlanmasi |
| Donmus dosyalarin gorunmez degisimi | `git diff --name-status --no-renames` | `--no-renames` + harf duyarli unfrozen olcumu (ci_gate.py:245-256); journal PR'da degisemez | Bu PR'da donmus dosya degisimi YOK (olculdu) |
| Anim/determinizm | — | Kapsamda animasyon/poz kodu yok | UYGULANAMAZ (N/A) |

## B) Bulgular

**O-1 · ORTA · superagent/03_briefs/D-233_BRIEF.md:49-57 ve :59-66**
Senaryo: Brief 8 artefakt ve R1-R7 kabul testi beyan eder; teslim edilen 4 dosyada bunlarin hicbiri yok (`tools/test_pairing_store.py` diskte yok, `office_pairing.py` degismemis). Sonraki ajan/operator brief'i "is yapildi" sanip D-233'u kapanmis sayabilir; allowlist `tests` listesi var olmayan modulu cagirir.
Duzeltme: Brief'e "DURUM: yalniz iskelet (Faz A), uygulama YOK" satiri ekle; `tests` listesini teslim edilen kume ile hizala; iskelet PR'larini ayri "plan-only" karar ID'siyle ac.

**O-2 · ORTA · superagent/03_briefs/D-233_allowlist.json:3-18 + scripts/ci_gate.py:245-256, 433-435, 457-467**
Senaryo: Kapi girdisi olan `unfrozen` listesini PR yazar. Karar ID'li bir PR `scripts/ci_gate.py`, `scripts/ci_verify.ps1`, `scripts/ci_regression.txt` gibi kapi bilesenlerini "unfrozen" ilan edip degistirebilir; mekanik tek engel korunan-yol review kaydidir ve o kaydin kokeni kanitlanamaz (D-220 sonrasi BUILDER commit edebilir). Bu PR'da somut kotuye kullanim YOK (yalniz 2 korunan yol eklendi), risk kalicidir.
Duzeltme: `unfrozen` icinde kapi bilesenleri (`scripts/ci_gate.py`, `scripts/ci_verify.*`, `scripts/ci_regression.txt`, `scripts/ci_protected_paths.txt`) varsa `gate` job'unda ek olarak `human` reviewer zorunlu tut; allowlist'i base'deki bir "kapi dosyalari" listesine karsi olc.

**O-3 · ORTA (tasarim, uygulanmadi) · superagent/03_briefs/D-233_BRIEF.md:34-37**
Senaryo: Tasarim SESSION_SECONDS'i 1800 -> 28800 (16x) cikariyor, sliding renewal'i reddediyor ve iptal/revocation ile idle-timeout kontrolu ongormuyor. Uygulanirsa calinmis bir session id 8 saat boyunca gecerli kalir; "expiry sabit" karari denetlenebilirlik lehine ama hasar penceresini buyutuyor. Bu PR'da kod yok, risk tasarim seviyesinde.
Duzeltme: Uygulama diliminde (a) oturum basina son-kullanim damgasi + mutlak ust sinir, (b) `pairing_sessions.json` icin toplu iptal yolu (dosya silme = tum oturumlar), (c) 28800 sn icin FULL_SECURE kabul testi yaz.

**D-1 · DUSUK · scripts/ci_gate.py:240-242**
Senaryo: `verifier_ok` yalnizca `"[switch]$DryRun"` ve `"$BaseRef"` alt-dizelerini arar; bu metinleri iceren ama hicbir sey olcmeyen bir verifier "DryRun/BaseRef destekli" sayilir. Kismi telafi: sablonla bayt-esit olmayan verifier korunan yol sayilir -> review gerekir (ci_gate.py:458-460).
Duzeltme: `verifier_ok` yaninda `-DryRun` cagrisinin gercekten `exit 0/1` urettigini ve `--frozen-only` cagirdigini metin olarak da ara; `verifier_copy_check.py` kapsamini "sablon-turevi olmayan yeni verifier" icin de zorunlu kil.

**D-2 · DUSUK · scripts/office_verifier_d233.ps1:22-27**
Senaryo: `-TestDir` repo-ici kontrolu `$rp = <root>\` onekiyle `StartsWith(..., OrdinalIgnoreCase)` yapiyor. Linux'ta `\` ayirici olmadigi icin gecerli bir TestDir bile reddedilir; mod Linux CI'da (ubuntu job) kullanilamaz. Windows'ta calisir, ubuntu job bu scripti kosmuyor -> etki sinirli.
Duzeltme: `[System.IO.Path]::DirectorySeparatorChar` ile ayiriciyi turet veya `Path.GetRelativePath` + `..` kontrolu kullan.

**D-3 · DUSUK · superagent/03_briefs/D-233_BRIEF.md:15-19**
Senaryo: KANIT bolumundeki uc iddiadan biri repo disi bir yola (`~/gece/d233/analiz.md`) dayaniyor ve "Soguk acilis zaten calisiyor (pair-ticket akisi olculdu)" cumlesi dosya:satir/exit kodu vermiyor. Bu iddialar UNVERIFIED (kosulmadi); brief'in kendi §2.3 "kanit iceriden" kuraliyla celisiyor.
Duzeltme: Repo disi referansi kaldir veya ilgili olcumu repo icinde bir rapora tasi; "zaten calisiyor" cumlesine komut + exit kodu ekle.

## C) Sonuc

YUKSEK: 0 ORTA: 3 DUSUK: 3

Incelenen tam SHA: fb62806d1a23a926787a8b40ab84387f8ab16526 (base: origin/master)

Merge tavsiyesi: **MERGE ETME (bu haliyle)**. YUKSEK bulgu yok ve kapi fail-closed calisiyor, ancak PR kendi icinde tutarsiz: beyan edilen artefakt/testlerin 4'u yok, `DECISION_LOG.md` D-233 satiri yok, review kaydi yok, verifier kendi limit/test kontrolunde FAIL verecek. Iskelet olarak tutulacaksa "plan-only" karar ID'siyle yeniden acilmali; uygulama dilimi (office_pairing.py + test_pairing_store.py + ci_verify/ci_regression wiring) tek PR'da tamamlanmali ve O-3 tasarim riski FULL_SECURE kabul testleriyle kapatilmali.

Durustluk notu: iki kanit komutunda (`wc -l ...; grep ...` ve `cat -n ...; sed ...`) `;` zincirlemesi kullandim; bu, "komutlar atomik olsun" kuralina aykiridir. Her iki komut da salt-okunur ve tek amacliydi, ciktilar yukarida aynen kullanildi; baska bir zincirleme yapilmadi.

## D) KANIT

komut: git diff --name-status --no-renames origin/master...fb62806d1a23a926787a8b40ab84387f8ab16526 | exit: 0
komut: cat -n scripts/ci_protected_paths.txt | exit: 0
komut: grep -n "frozen-only\|FROZEN_VIOLATIONS\|add_argument" scripts/ci_gate.py | head -40 | exit: 0
komut: wc -l tools/office_pairing.py tools/test_pairing_store.py scripts/ci_regression.txt scripts/ci_verify.sh scripts/ci_verify.ps1 office_events.jsonl | exit: 1
komut: grep -rln "D-233" superagent/00_charter/DECISION_LOG.md superagent/04_docs_memory_context/qa_reports/ superagent/03_briefs/ | exit: 0
komut: grep -n "allowlist\|_allowlist" scripts/ci_gate.py | exit: 0
komut: grep -n "protected\|is_protected\|PROTECTED" scripts/ci_gate.py | head -40 | exit: 0
komut: sed -n '420,500p' scripts/ci_gate.py | exit: 0
komut: cat -n scripts/ci_verify.ps1 | exit: 0
komut: grep -n "def verifier_ok" -A 12 scripts/ci_gate.py | exit: 0
komut: python3 scripts/verifier_copy_check.py | exit: 0
komut: grep -n "def check_record" -A 30 scripts/ci_gate.py | exit: 0
komut: wc -l superagent/00_charter/DECISION_LOG.md; grep -n "SESSION_SECONDS\|sessions" tools/office_pairing.py | head -20 | exit: 0
komut: cat -n scripts/ci_regression.txt; sed -n '78,90p' tools/office_control.py | exit: 0
komut: grep -n "ci_regression\|regresyon\|kucul" scripts/ci_gate.py | exit: 0
komut: grep -n "tests\|unfrozen" scripts/ci_gate.py | head -25 | exit: 0
