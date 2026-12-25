Gercek Durum (kanita bagli)

Incelenen tam SHA: 70366441472366cd9b078cbca06283f783c548ce (HEAD; base cc824d7114ec894a5fc11d957cd7669bc4106391; `git diff --stat` 13 dosya, 827 ekleme / 12 silme). builder_model: devin/swe-2.1 · reviewer_model: deepseek-v4.1-flash-free (100milionseek.top).

Olculenler:
- `git rev-parse HEAD` = 70366441472366cd9b078cbca06283f783c548ce; `git status --short` bos (exit=0).
- Degisen 13 yol, `D-260_allowlist.json` `unfrozen` listesindeki 13 yolla birebir; frozen ihlali yok. Satir/limit: office_pilot 859/870, office_control 769/775, test_pilot_tekrar 298/300, ci_regression 35/38, ci_protected_paths 50/54, verifier_d260 121/135, BRIEF 75/130, allowlist 57/80, REPORT 108/120, INDEPENDENT_REVIEW 61/400, D-260.json 16/32, D-260-review.json 56/110, DECISION_LOG 361/370.
- `test_pilot_tekrar` 13/13 OK; `test_pilot_inceleme` 16 OK; `test_pilot_kurtarma` 30 OK; `office_control` C1..C63 OK; `office_view` V1..V13 OK; `ci_gate --self-test` 102/102 (hepsi exit=0). Windows/gercek saglayici/tarayici olculmedi.
- `D-260_INDEPENDENT_REVIEW.md` SHA256 = 2072187e92a08c04f89b6a859ca3a6befee652caab85863db9f6a066d2ec7978 = `D-260-review.json:9` `report_sha256`; review tablo SHA'lari HEAD dosyalariyla eslesti.
- `D-260-review.json:3-13`: reviewer `deepseek`, builder `devin`, `reviewed_sha` = 834edd82b1579d415659f49d6553eca4f864f3b6, `session_url` = https://app.devin.ai/sessions/2d67c87aa6f042699de0723dba890b7b, `reviewer_model` = "deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)". Kayit HEAD'in atasi (is-ancestor exit=0) ama `git diff 834edd8 HEAD --name-status` 26 dosya; bunlarin 5'i kapanis-disi D-260 yolu (tools/office_pilot.py, tools/test_pilot_tekrar.py, scripts/ci_regression.txt, D-260_BRIEF.md, D-260_allowlist.json), ayrica DECISION_LOG satiri 834edd8'e gore append-only degil.
- `origin/master`da `scripts/ci_gate.py` var (blob 24c5a90); kapi kodu origin/master'dan okunur. PR `scripts/ci_protected_paths.txt:34` ve `scripts/ci_regression.txt:28`'e yalniz birer satir EKLIYOR. `.github/workflows/verify.yml` PR'da degismedi; checkout action'i commit SHA'si 08c6903cd8c0fde910a37f88322edcfb5dd907a8 ile pinli; `promote` disinda yazma izni yok.
- Tam `ci_gate --event local ...` kosumu araç reddi nedeniyle kosulamadi; kapi sonucu asagida kod okumasiyla cikarildi ve UNVERIFIED isaretlendi.

A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Ayni GEN kimligi farkli metinle gonderilir | tools/office_pilot.py:789-790 (`cards[task]["report"] != rapor` -> Conflict), tools/office_control.py:352-353 (409 `task_text_conflict` + sabit tail) | Metin SHA256 ozeti gunluk kilidi icinde, pilot_busy oncesi; SORU_YOK ozetli kartta her metin reddedilir; R1,R2,R5,R8,R9,R10,R11 Linux'ta gecti | Windows/gercek tarayici UNVERIFIED; ACU farki bilincli gap |
| Es zamanli iki istek / soru kaydi yarisi | tools/office_pilot.py:749-757 (`soru()`, `govde` yazan.clear), :785-796 (`_gonder` claim+append) | Metni yalniz kimligi ilk alan, kilit icinde, claim'den once yazar; kart gunluge yazildiktan sonra silinmez (R13); R3,R4,R7,R13 gecti | `silme_yarisi` (claim acilip append duserse kilit disi `metin_sil` yarisi) brief'te beyan, ORTA; Windows UNVERIFIED |
| Kullanici makinesinde dizin/ACL kodu | tools/office_pilot.py:695-701 (`metin_dizini`), tools/office_control.py:110-131 (`_win_acl_write`, `protect_directory`) | Yol `token_dir()` altinda sabit; PowerShell'e gecen deger env ile, token stdin'de; soru dosyasi kendi ACL'siyle `owner=True` | Dizin ACL yarisi (O-2); Windows'ta gercek sure UNVERIFIED |
| Kapi girdilerini PR yazmasi | scripts/ci_protected_paths.txt:34, scripts/ci_regression.txt:28 | Kapi korunan listeyi/regresyon tabanini TRUST=origin/master'dan (yoksa base) okur (`ci_gate.py:123-128`, 421+); regresyon tabani birlesim+maks; PR yalniz ekliyor | `ci_tanimi_pr_icinden` (workflow PR'in kendisi); branch protection yok |
| Donmus dosyanin gorunmeden degismesi | tum diff | `--no-renames`, harf duyarli unfrozen olcumu; 13/13 yol allowlist'te; diag/silme yok | NTFS harf duyarsiz diskte davranis UNVERIFIED |
| Kayit butunlugu (review/verify/DECISION_LOG) | D-260-review.json:3-13, D-260_INDEPENDENT_REVIEW.md:43-61, DECISION_LOG.md:361 | Mechanical: reviewer != builder, report_sha256, reviewed_sha atasi, verdict sayilari raporla ayni, kanit listesi | Provenance mekanik degil (Y-1); review HEAD'den eski (O-1); HEAD'de verify kaydi yok |
| Secret/CORS/egress | diff genelinde | Token'a, CORS basligina, ag cagrisina dokunulmadi; yeni endpoint/secret yok | Yok (olculdu) |
| Workflow / tedarik zinciri | .github/workflows/verify.yml (PR'da degismedi) | Action'lar SHA pinli; GH_TOKEN yalniz gate/promote, yazma yalniz promote | Kimlik dogrulama/branch protection yok (beyanli gap) |

B) Bulgular

Y-1 · YUKSEK · superagent/04_docs_memory_context/qa_reports/D-260-review.json:3-13, superagent/03_briefs/D-260_INDEPENDENT_REVIEW.md, superagent/00_charter/DECISION_LOG.md:361
Senaryo: "Bagimsiz review" kaydi builder (`devin`) tarafindan yazilip ayni PR'da commit edilmis (D-220 kapsaminda). Kayit `reviewer: deepseek` diyor ama `session_url` bir `app.devin.ai` oturumu; `REVIEWER_REGISTRY.json`'da deepseek icin `url_tipi: bos_ya_da_https` oldugu icin kapi (`scripts/ci_gate.py:339-396`, URL deseni :149-152) bu URL'yi kabul ediyor; `reviewer_model` alani "devin reviewbot cok-turlu" diyor. Yani bagimsiz review kosulu, builder'in ayni platformda urettigi ve commit ettigi beyanla mekanik olarak saglanabiliyor; incelemenin gercekten ayri bir oturumdan geldigi kanitlanamiyor ("kayit sahteciligi" riski, beyanli `review_provenance` gap'i). Gercek inceleme oturumunun bagimsizligi UNVERIFIED (kosulmadi).
Duzeltme: Nihai HEAD icin, builder oturumu/Devin reviewbot'u disinda bir deepseek/claude/human oturumunda yeni bagimsiz inceleme yapilsin; kaydin `session_url`'si operator tarafindan disarida oturumla karsilastirilsin; registry'de deepseek `url_tipi` gercek deepseek oturum desenine daraltilsin (bu arada kullanici D-218 karari gozden gecirilsin).

O-1 · ORTA · superagent/04_docs_memory_context/qa_reports/D-260-review.json:5, superagent/03_briefs/D-260_INDEPENDENT_REVIEW.md:44, superagent/00_charter/DECISION_LOG.md:361, tools/office_pilot.py:752-756
Senaryo: Kayitli inceleme `reviewed_sha=834edd8`; HEAD 7036644. Arada `tools/office_pilot.py` (blob 1a8b07f -> e7db04f; `govde`/`yazan.clear` R13 degisikligi), `tools/test_pilot_tekrar.py`, `scripts/ci_regression.txt`, `D-260_BRIEF.md`, `D-260_allowlist.json` degisti; DECISION_LOG satiri da 834edd8'e gore append-only degil. `ci_gate.py:264-278` (`contributed`) bu kapanis-disi yollari "review'dan sonra degisen" listesine alir; `check_review` (ci_gate.py:339-396) delta review ister -> kapinin FAIL vermesi beklenir (fail-closed). Kapinin gercek kosumu UNVERIFIED (kosulmadi; araç calistirmayi reddetti). DECISION_LOG ve rapor ise "delta 834edd8" ile nihai kod incelenmis gibi yaziyor; bu yaniltici kapanis kaydidir.
Duzeltme: HEAD (7036644) icin yeni/delta bagimsiz inceleme kaydi ve raporu uretilip `reviewed_sha` HEAD'e gore guncellensin; DECISION_LOG D-260 satiri yeni SHA ile degistirilsin; kayit HEAD kapsamini yazana kadar merge edilmemeli.

O-2 · ORTA · tools/office_pilot.py:695-701 (`metin_dizini`) + :747-748
Senaryo: `metin_dizini` dongusunde `directory.mkdir(mode=0o700)` `exists()` kontrolu olmadan `suppress(*ERRORS)` icinde; dizin zaten varsa `FileExistsError` yutulur ve `protect_directory` o cagrida kosmaz. Iki surec ayni anda ilk gonderimi yaptiginda yalniz kazanan surec o dizinin ACL'sini kurar; kaybeden kisa bir sure "miras izinli" dizin altinda yazabilir (dosyanin kendisi `_win_acl_write(owner=True)` ile kendi ACL'sini alir). Yeni kod dizin/ACL isini ayrica dogrulama ve kilitten once yapar (eski kod `metin_yaz` icinde ve `if not card_for(task)` altindaydi); yani yarisi kaybeden istek de soru dosyasi yazmadan dizin olusturma denemesine girer. Windows'ta gercek davranis UNVERIFIED (kosulmadi).
Duzeltme: `mkdir(exist_ok=True)` kullanip `protect_directory`'yi her cagrida idempotent kos (ya da yalniz donmus dizin ACL'si varsa atla); R12'ye iki surec yarisi ve "kaybeden de ACL kurar" kontrolu eklenmeli; bu duzeltme Windows CI yesili olmadan kapanmis sayilmamali.

D-1 · DUSUK · tools/office_pilot.py:747-748
Senaryo: `metin_dizini` conflict/busy/kart-var denetimlerinden once kosuyor; farkli metinle (409) ya da mesgulken (409 `pilot_busy`) reddedilen her GEN istegi `pilot-metin/<jid>/` dizinini bos bir sekilde birakabilir. Gunluk/kart/metin/claim dosyalari degismez, veri kaybi yok. Duzeltme: dizin acilisini `soru()` icine (kilit icinde, ilk yazimdan once) tasi veya bos dizin davranisi testle belgele.

D-2 · DUSUK · superagent/04_docs_memory_context/qa_reports/D-260.json:16, superagent/00_charter/DECISION_LOG.md:361, superagent/03_briefs/D-260_REPORT.md
Senaryo: `D-260.json` son notu "Bagimsiz inceleme YAPILMADI" diyor ama HEAD'de review kaydi/raporu var; DECISION_LOG satiri "LIMIT SUPERSESSION: ... DECISION_LOG 362->370" diyor oysa dosya 361 satir (base 360) ve "delta 834edd8" final kapsami gibi yazilmis; D-260_REPORT.md "Ucuncu tam inceleme (deepseek, c5ea568 ...)" diye bir inceleme anlatiyor ama `qa_reports/` altinda D-260 icin c5ea568 kaydi ve INDEPENDENT_REVIEW.md'de o SHA'ya ait bolum yok (depodaki tek kayit 834edd8). Kanit tablosundaki dosya SHA'lari ise HEAD ile eslesti. Kayit sahteciligi kanitlanmadi; belgeler HEAD ile tutarsiz.
Duzeltme: D-260.json notu, DECISION_LOG satirindaki limit ve inceleme SHA ifadeleri ve REPORT'taki inceleme anlatisi HEAD'deki gercek record'larla hizalandirilsin; c5ea568 incelemesi iddiasi ise kayitli olmadigi icin "UNVERIFIED" diye isaretlensin.

D-3 · DUSUK · superagent/03_briefs/D-260_allowlist.json (`tests` alani) + scripts/office_verifier_d260.ps1:69-91 + scripts/ci_regression.txt:28
Senaryo: Allowlist `tests` listesi (`test_pilot_inceleme`, `office_control`, `office_view`, `journal_sha_unchanged`) yeni `test_pilot_tekrar`'i icermiyor; `office_verifier_d260.ps1 -DryRun` bu yeni R1-R13 testlerini kendisi kosmaz, yalniz ubuntu/windows ci_regression dongusu kosar. Brief'in SELF-TEST LISTESI ile verifier kapsami tam ortusmuyor; CI'da test kosuldugu icin pratik etki dusuk.
Duzeltme: `tests` alanina `test_pilot_tekrar` eklenip verifier ayni kosumda yeni testleri de olcsun (regresyon tabani 13 zaten var).

C) Sonuc

YUKSEK: 1 ORTA: 2 DUSUK: 3
Incelenen tam SHA: 70366441472366cd9b078cbca06283f783c548ce
builder_model: devin/swe-2.1
reviewer_model: deepseek-v4.1-flash-free (100milionseek.top)

Merge tavsiyesi: HAYIR. Onerilen kapi davranisi fail-closed olup O-1 (review 834edd8'de kalmis, HEAD 7036644) nedeniyle bu haliyle kirmizi olacaktir (kod okumasi; kosum UNVERIFIED). Y-1 (bagimsiz review'un provenance'i mekanik olarak dogrulanamiyor; iddia edilen reviewer oturumu builder platformu uzerinde) kapanmadan ve HEAD'i kapsayan yeni bagimsiz inceleme kaydi + O-2 Windows ACL duzeltmesi (Windows CI yesili ile) gelmeden merge edilmemeli. O-1/O-2 kapaninca O-2 icin Windows olcumu sartiyla yeniden bakilabilir.

UNVERIFIED (kosulmadi): `python3 scripts/ci_gate.py --event local --base origin/master --head HEAD --branch d-260-ayni-kimlik` tam kosumu (arac calistirmayi reddetti; kapi sonucu yalniz kod okumasiyla cikarildi); Windows'ta `metin_dizini`/`protect_directory` sureci, ACL yarisi ve kilit suresi; NTFS harf duyarsiz davranis; gercek tarayici, gercek saglayici, gercek esitleme; iddia edilen bagimsiz incelemenin gercekten ayri oturumdan geldigi.

Kosulan komutlar
1) `git rev-parse HEAD` -> exit=0 (70366441472366cd9b078cbca06283f783c548ce)
2) `git status --short` -> exit=0 (bos)
3) `git diff --stat cc824d7114ec894a5fc11d957cd7669bc4106391...70366441472366cd9b078cbca06283f783c548ce` -> exit=0 (13 dosya, 827+/12-)
4) `python3 tools/test_pilot_tekrar.py --self-test` -> exit=0 (Ran 13 tests, OK)
5) `python3 scripts/ci_gate.py --self-test` -> exit=0 (SELFTEST PASS 102/102)
6) `python3 tools/office_control.py --self-test` -> exit=0 (C1..C63 OK)
7) `python3 tools/test_pilot_inceleme.py --self-test` -> exit=0 (Ran 16 tests, OK)
8) `python3 tools/test_pilot_kurtarma.py --self-test` -> exit=0 (Ran 30 tests, OK)
9) `python3 tools/office_view.py --self-test` -> exit=0 (V1..V13 OK)
10) `git diff --stat 834edd82b1579d415659f49d6553eca4f864f3b6 HEAD` -> exit=0 (26 dosya, 892+/161-)
11) `git merge-base --is-ancestor 834edd82b1579d415659f49d6553eca4f864f3b6 HEAD` -> exit=0
12) `git diff --no-index scripts/office_verifier_d139.ps1 scripts/office_verifier_d260.ps1` -> exit=1 (yalniz baslik ve `$did` satirlari)
13) `git cat-file -e origin/master:scripts/ci_gate.py` -> exit=0
14) `git diff 834edd82b1579d415659f49d6553eca4f864f3b6 HEAD --name-status` -> exit=0 (26 yol; D-260 kapanis-disi 5 yol gorunur)
15) `sha256sum superagent/03_briefs/D-260_INDEPENDENT_REVIEW.md tools/office_pilot.py tools/office_control.py tools/test_pilot_tekrar.py scripts/ci_regression.txt scripts/ci_protected_paths.txt scripts/office_verifier_d260.ps1 superagent/03_briefs/D-260_BRIEF.md superagent/03_briefs/D-260_allowlist.json superagent/04_docs_memory_context/qa_reports/D-260.json` -> exit=0 (2072187e... review = report_sha256; diger SHA'lar rapor tablosuyla eslesti)