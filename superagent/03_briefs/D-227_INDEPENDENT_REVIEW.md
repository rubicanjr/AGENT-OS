# D-227 DELTA REVIEW (tur-4) — BAGIMSIZ GUVENLIK INCELEMESI

## Gercek Durum (kanita bagli)

Incelenen commit: d07b10764269a16876730fd80066c62ca6afdc61 (base: origin/master)
Onceki incelenen commit: 98ae9efbd8f04a27fa2777815922c7dc8722bd5a
Delta kapsami (olculdu, `git diff --name-status`): YALNIZ 2 dosya
- M superagent/03_briefs/D-227_REPORT.md (+7)
- M tools/office_pilot_cloud.py (+3/-2)

Delta'da kod davranisi tek noktada degisti: `return 3 if errors == len(active) else 0` -> `return 3 if errors else 0`
(tools/office_pilot_cloud.py:47-51). Yani artik HERHANGI bir kart hatasi cron'u kirmizi yapar; kismi/kalici hata
sessiz yesil uretemez. Bu, tur-3'teki N-1 bulgusunun dogru yonde kapatilmasidir.

Delta'da kapi/allowlist/workflow/korunan liste/verifier DEGISMEDI. Bu nedenle tur-3'te olculen yuzey
(workflow tetikleyicileri, refspec, subprocess argv, korunan yol listesi) aynen gecerlidir; asagidaki
"ACIK" maddeler bu delta ile kapanmamistir.

Kritik durum tespiti: Bu SHA'da korunan yollara dokunulmus (tools/office_pilot.py, tools/office_pilot_sync.py,
tools/office_pilot_cloud.py, tools/test_office_pilot.py, scripts/**, .github/**) ancak
`superagent/04_docs_memory_context/qa_reports/D-227-review.json` agacta YOK (ls-tree ile olculdu; yalniz D-227.json var)
ve DECISION_LOG.md bu delta'da degismedi. Yani `gate` job'u bu commit'te YESIL OLAMAZ — bu bir ATLATMA degil,
fail-closed davranistir; ancak PR bu haliyle merge edilemez.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| T1 Secret sizintisi (DEVIN_API_KEY) | .github/workflows/pilot_collect.yml (delta'da degismedi) | trigger yalniz schedule+dispatch; environment `pilot`; script env printlemez | Workflow dosyasi PR icinden degistirilebilir; mekanik durdurucu yok (branch protection yok) — ACIK |
| T2 GITHUB_TOKEN ile master'a yazma | tools/office_pilot_sync.py:98-127 (sabit argv, commit-tree) | refspec sabit `pilot-state`; merge/rebase yok | Token kapsami `contents:write`; master require-PR korumasi YOK — ACIK (N-2) |
| T3 Supply chain | workflow actions/*@v4 major-pin | repo pratigi ile ayni; pip/npm yok | Major-pin tag kaymasi — DUSUK, kabul edilmis |
| T4 Journal manipulasyonu | tools/office_pilot.py:359-380 (evaluate), scan() | zincir dogrulama (seq/sha16/transition) | Koken (provenance) dogrulanamaz; repo write yetkisi olan sahte gecmis uretebilir — ACIK (Y3, beyan edilmis) |
| T5 Yazici cakismasi | office_pilot_sync.py push (merge yok) | cakismada commit atilir, yeniden hesaplanir | Push basarisizsa ACU harcanmis orphan oturum — ACIK (D-1/O-3) |
| T6 Kullanici makinesinde kod | office_pilot_sync.py:98-127 | sabit argv, shell yok, cwd=ROOT, timeout | Yerel SYNC=1 iken kullanici makinesinde git push — kabul edilmis tasarim |
| T7 Sessiz yesil (olcmeden yesil) | tools/office_pilot_cloud.py:13-14, 33-34 | hata -> exit 3 (yeni) | SYNC bayragi yoksa / journal bos ise exit 0 — ACIK (yeni O-4) |
| T8 Kayit butunlugu | qa_reports/D-227-review.json (YOK), DECISION_LOG.md (degismedi) | gate fail-closed | Review kaydini BUILDER yazabilir (D-220); koken mekanik olculemez — ACIK |

## B) Bulgular

### Onceki bulgularin durumu

- N-1 (kismi/kalici hata sessizligi) — **KAPANDI**. tools/office_pilot_cloud.py:47-51: `return 3 if errors else 0`.
  Artik tek kart hatasi bile cron'u kirmizi yapar; kalici bozuk kart sonsuza dek sessiz yesil uretemez.
  Rapor beyani (D-227_REPORT.md:65-66) kodla tutarli — dogrulandi.
- N-2 (token kapsami / master require-PR) — **ACIK**. Delta'da mekanizma yok; yalniz beyan metni eklendi
  (D-227_REPORT.md:67-68). DECISION_LOG.md bu delta'da degismedi; "aktivasyon planinda kullaniciya sunulacak"
  ifadesi olculebilir bir telafi degil. Risk aynen duruyor: `contents:write` token'i olan schedule workflow'u,
  master'da require-PR yokken push yuzeyidir (refspec sabit olsa da workflow dosyasi PR'dan degisebilir).
- N-3 (bagimsiz review kaydi) — **ACIK (bu SHA'da)**. `qa_reports/D-227-review.json` agacta yok (ls-tree kaniti);
  D-227_REPORT.md:69-70 kaydi "kapanis commit'ine" erteliyor. Fail-closed oldugu icin atlatma degil, ama
  bu commit merge edilemez; review kaydi eklendiginde DELTA REVIEW zorunlu (kapanis yollari disinda degisiklik yoksa).
- O-1 (DECISION_LOG satiri) — **ACIK**. DECISION_LOG.md delta'da yok; limit supersession (650->700) beyani
  hala yazilmamis. Allowlist'te unfrozen olmasina ragmen kullanilmamis.
- O-3 / D-1 (push hatasinda orphan oturum, ACU kaybi) — **ACIK**, degismedi; raporda acik gap olarak duruyor.
- D-2..D-6 (test-only env, SYNC_REPO cwd, ci_verify.sh hardwire vb.) — **degismedi**, yeni kanit yok.

### Yeni bulgular

- **O-4 — ORTA — tools/office_pilot_cloud.py:13-14 ve 33-34**
  Senaryo: `AGENT_OS_PILOT_SYNC != "1"` ise script hicbir sey yapmadan `return 0` (yesil). Ayni sekilde journal
  bos/aktif kart yoksa `return 0`. Workflow'da env eksik kalirsa ya da `pilot-state` pull adimi basarisiz olup
  bos journal ile kosulursa cron SONSUZA DEK YESIL kalir ve hicbir kart ilerlemez — "olcmeden yesil" deseni.
  Yeni exit-3 degisikligi bu iki yolu kapsamiyor (asimetri: eksik DEVIN_ORG_ID -> 2, eksik SYNC -> 0).
  Onerilen duzeltme: workflow'da `AGENT_OS_PILOT_SYNC=1` zorunlu oldugu icin, cloud script'te bu bayragi
  "kurulu degil" olarak sessiz gecmek yerine ayri bir mod (`--require-sync`) ile exit 2 dondurmek; ya da
  pull sonrasi journal bos ise `pilot-cloud: journal bos` uyarisi + exit 0 yerine ayirt edici kod.
  (Workflow'un pull adiminin varligi bu turda okunmadi -> UNVERIFIED (kosulmadi).)

- **O-5 — ORTA — tools/office_pilot_cloud.py:36-46 (evaluate sonrasi push yok)**
  Senaryo: `pilot.evaluate()` journal'a kayit yazar; ancak cloud script icinde `sync_push` CAGRISI YOK
  (grep: office_pilot.py:328 disinda sync_push referansi yok). Kayitlarin `pilot-state` dalina tasinmasi
  tamamen workflow adimina bagli. O adim yoksa/patlarsa kayit kaybolur ama script exit 0 donebilir ->
  kayit butunlugu riski. Onerilen: push'u script icinde (veya workflow'da `if: always()` + hata -> exit 3)
  mekanik garantiye almak. (Workflow icerigi bu turda okunmadi -> UNVERIFIED (kosulmadi).)

- **O-6 — DUSUK — superagent/03_briefs/D-227_BRIEF.md (delta'da degismedi) vs tools/office_pilot_cloud.py:47-51**
  Senaryo: Brief "tum hata yollari ... sessiz cikisa" diyor; kod artik hata -> exit 3. Davranis guvenli yonde
  degisti ama brief guncellenmedigi icin brief<->kod celiskisi var; sonraki denetimde "brief'e uygunluk"
  olcumu yaniltir. Onerilen: brief'te T5/akis maddesini "hata -> exit 3 (cron alarmi)" olarak duzeltmek.

- **O-7 — DUSUK — superagent/03_briefs/D-227_REPORT.md:65-70**
  Senaryo: Rapor, kapanmamis maddeleri (N-2, N-3, O-1) "kapanis commit'inde" ifadesiyle erteleyerek
  tur-4 kapanisi gibi sunuyor; kayit butunlugu acisindan "kapandi" izlenimi verebilir. Onerilen: kapanis
  commit'inde DECISION_LOG satiri + review kaydi ayni commit'te ve `reviewed_sha` bu delta sonrasini
  kapsayacak sekilde yazilmali; aksi halde yeni DELTA REVIEW zorunlu.

## C) Sonuc

YUKSEK: 0 ORTA: 3 DUSUK: 2

Incelenen tam SHA: d07b10764269a16876730fd80066c62ca6afdc61

Merge tavsiyesi: **MERGE YOK (bu SHA icin)**. Delta kod degisikligi (N-1) dogru ve fail-closed yonde;
ancak korunan yollara dokunulmus olmasina ragmen `qa_reports/D-227-review.json` yok ve DECISION_LOG satiri
yazilmamis -> `gate` job'u bu commit'te yesil olamaz. Kapanis commit'inde (a) review kaydi (reviewer != builder,
`reviewed_sha` bu delta sonrasini kapsar, `yuksek=0`), (b) DECISION_LOG D-227 satiri + limit supersession beyani
eklenmeli; sonrasinda yalniz kapanis yollari degistiyse DELTA REVIEW ile merge karari kullaniciya birakilir.
O-4/O-5 icin workflow'un pull/push adimlari ve `continue-on-error` kullanimi okunup kapatilmali.

## D) KANIT

komut: git diff --name-status 98ae9efbd8f04a27fa2777815922c7dc8722bd5a..d07b10764269a16876730fd80066c62ca6afdc61 | exit: 0
komut: git diff --stat 98ae9efbd8f04a27fa2777815922c7dc8722bd5a..d07b10764269a16876730fd80066c62ca6afdc61 | exit: 0
komut: git show d07b10764269a16876730fd80066c62ca6afdc61:tools/office_pilot_cloud.py | exit: 0
komut: git ls-tree -r --name-only d07b10764269a16876730fd80066c62ca6afdc61 -- superagent/04_docs_memory_context/qa_reports superagent/03_briefs scripts/ci_protected_paths.txt | exit: 0
komut: git show d07b10764269a16876730fd80066c62ca6afdc61:scripts/ci_protected_paths.txt | exit: 0
komut: git show d07b10764269a16876730fd80066c62ca6afdc61:tools/office_pilot.py | grep -n "def evaluate" -A 45 | exit: 0
komut: git show d07b10764269a16876730fd80066c62ca6afdc61:tools/office_pilot.py | grep -n "sync_push\|sync_pull\|CLOUD_COLLECT\|AGENT_OS_PILOT_SYNC\|ERRORS =" | exit: 0
komut: git show d07b10764269a16876730fd80066c62ca6afdc61:tools/office_pilot_sync.py | grep -n "pilot-state\|refspec\|argv\|def push\|def pull\|check=" | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu, tam+delta zinciri)
builder_model: devin/swe-2.1
