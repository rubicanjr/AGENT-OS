# D-226 BAGIMSIZ GUVENLIK REVIEW

## Gercek Durum (kanita bagli)

Incelenen commit: 780024b916f720cd97d61d6f71b07f290b05ad32 (base: origin/master).
Kapsam `git diff --name-status --no-renames` ile olculdu: 7 dosya — 5 yeni (A), 2 degismis (M).
Rename/silme YOK; `--no-renames` ile gizlenmis rename YOK. `office_events.jsonl` (journal) diff'te YOK.

Olculen ana gercekler:
- `scripts/office_verifier_d226.ps1`, `scripts/office_verifier_d139.ps1` sablonunun `D-139` -> `D-226`
  ciktisidir: iki dosya arasindaki tek fark baslik yorumu ve `$did` satiridir (diff exit 0, 2 hunk).
  "Sablon bayt-esit" iddiasi DOGRU; `verifier_copy_check.py` bu dosyayi PASS sayar.
- `tools/office_pilot.py` 418 satir (limit 425), `tools/test_office_pilot.py` 569 satir (limit 590).
  Rapor 419/571 diyor -> raporun olcum sayilari yanlis; limit asimi yok.
- `tools/office_pilot.py` degisikligi yalniz `collect()` icine eklenen 10 satirlik `waiting_for_user` dali;
  `transition()` (satir 203-218), `WATCH`/`DELIVERY`/`CLOSE_FIELDS` kumeleri ve `record()` DEGISMEDI.
- `tools/office_pilot.py` korunan yolda (`scripts/ci_protected_paths.txt:16`) -> bu PR bagimsiz review
  kaydi olmadan `gate` job'unda YESIL OLAMAZ (beklenen; PR su an kirmizi kalmali).
- `tools/test_office_pilot.py` ne korunan listede ne `scripts/ci_regression.txt`'te var
  (grep: yalniz office_control/chat/stream/dispatch/bridge/view/health/pairing). Test sayisi mekanik korunmuyor.
- `D-226_allowlist.json` `tests` listesi yalniz `journal_sha_unchanged`; degisen modulun self-test'i
  karar verifier'inda KOSULMUYOR. `ci_verify.sh:53` `test_office_pilot --self-test`'i kosuyor (ubuntu job).
- `D-226_allowlist.json` icindeki `operator_only` alani `scripts/ci_gate.py`'de HIC okunmuyor (grep exit 1);
  ayni uc yol `unfrozen`'da da listeli.
- Yeni ag/servis/paket/CDN/token/subprocess/egress YOK; `evidence.verify` + `blobs_match` mevcut akista.
- QA json 8 kriter toplami dogru: 5+5+3+5+5+5+5+5 = 38.
- `python3 tools/test_office_pilot.py --self-test` KOSULMADI (salt-okunur kurali reddetti) -> test iddialari UNVERIFIED.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Erken `verified` (builder turu bitmeden) | tools/office_pilot.py:364-373 | `blobs_match` + `evidence.verify`; cikti yoksa ON_HOLD | "cikti var ama tur bitmedi" olculmuyor; `waiting_for_user` yapiskan -> erken WAITING_DECISION (ORTA) |
| Kaynak blob uyusmazligi sinyalinin gizlenmesi | tools/office_pilot.py:372 vs 355-357 | `finished` dalinda `source_blob_mismatch` (VERIFIER) | yeni dalda ayni durum `builder_stopped` (SYSTEM/WATCH) -> kayit zayifliyor (ORTA) |
| Karar kapisi olcmeden yesil | D-226_allowlist.json:44-46 | frozen=0 + satir limitleri + journal SHA | `tests` PR'in kendi yazdigi liste; bos liste fail-open (ORTA) |
| Test gevsetme / test silme | tools/test_office_pilot.py (tum dosya) | `ci_verify.sh:53` exit kodu | regresyon listesinde yok -> test sayisi dususu yakalanmaz (ORTA) |
| Review kaydinin builder tarafindan yazilmasi | D-226_allowlist.json:3-7, 15-17 | `ci_gate.py:335-389` reviewer!=builder, registry, report_sha256 | `operator_only` mekanik degil; beyan edilmis CAPABILITY_GAP (ORTA) |
| Donmus dosya gizli degisimi | diff --name-status --no-renames | `ci_gate.py:245-256` harf duyarli, rename gorunur | yok (olculdu: 7 yol, hepsi unfrozen'da) |
| Journal tahrifi | office_events.jsonl | `ci_gate.py:251` journal PR'da degisemez + verifier SHA | yok (diff'te journal yok) |
| Kullanici makinesinde istenmeyen kod | tools/office_pilot.py (tum) | yeni subprocess/ag/egress yok | yok |
| Anim/determinizm/FK | — | bu PR'da animasyon/rig iddiasi yok | N/A |

## B) Bulgular

**O-1 · ORTA · tools/office_pilot.py:372**
Senaryo: `waiting_for_user` altinda `structured_output` dict ama `blobs_match` basarisiz olursa kod
`record(card, "ON_HOLD", "builder_stopped")` cagiriyor (rol varsayilan SYSTEM, verdict WATCH).
`finished` dalinda ayni durum `source_blob_mismatch` (rol VERIFIER, DELIVERY) olarak kaydediliyor
(satir 355-357). Sonuc: kaynak blob uyusmazligi — olasi butunluk sinyali — "builder durdu" gibi zararsiz
bir kayda donusuyor; ayrica builder'in sonradan uretecegi gecerli cikti kalici kaybediliyor
(kart ON_HOLD'a kilitleniyor). Kayit butunlugu zayiflamasi (sahtecilik degil, sinyal kaybi).
Oneri: mismatch -> `source_blob_mismatch` (VERIFIER); yalniz `structured_output` yoksa `builder_stopped`.

**O-2 · ORTA · tools/office_pilot.py:364-373 + D-226_BRIEF.md:33-35**
Senaryo: Brief tehdit 1 telafisi "cikti yok/eksik -> builder_stopped" diyor; kodda "eksik" OLCULMUYOR,
yalniz "yok" ve blob uyusmazligi olculuyor. `waiting_for_user` "kullanici girdisi bekler" demek; builder
soru sorarken elinde gecerli gorunen kismi bir `structured_output` varsa harness `verified` +
`WAITING_DECISION` yazar ve operator eksik teslimati kapatabilir. Beyan edilen telafi gercek degil.
Davranis calistirilmadan cikarildi -> UNVERIFIED (kosulmadi); uretimde gozlenmedigi brief'te yaziyor.
Oneri: tur-sonu sinyali (`finished`/exit) olmadan `verified` yazma; `waiting_for_user` + cikti varsa
`ON_HOLD/waiting_decision_pending` gibi ayri, durust bir verdict kullan.

**O-3 · ORTA · D-226_allowlist.json:44-46 + scripts/ci_regression.txt**
Senaryo: Karar verifier'i testleri PR'in yazdigi `tests` listesinden okuyor; bu PR'da liste yalniz
`journal_sha_unchanged`. Liste bosaltilirsa `foreach` hicbir kontrol eklemez ve verifier yalniz
frozen+limit+journal SHA ile PASS verir (fail-open). Ayrica `test_office_pilot` regresyon listesinde
olmadigi icin test silme/asgari sayi dusurme mekanik yakalanmaz. Sablon mirasi (d139 ayni) ama bu PR
degisen modulun self-test'ini kapiya hic baglamamis.
Oneri: `tests`'e `test_office_pilot` ekle; `ci_regression.txt`'e `test_office_pilot <n>` satiri ekle;
kapi bos `tests` listesini FAIL saymali.

**O-4 · ORTA · D-226_allowlist.json:3-7 ve 15-17**
Senaryo: `operator_only` alani (INDEPENDENT_REVIEW.md, review.json, DECISION_LOG.md) `ci_gate.py`'de
okunmuyor (grep exit 1); ayni uc yol `unfrozen`'da da listeli. "Yalniz operator yazar" korumasi mekanik
degil, yalniz beyan. Builder review kaydini kendisi yazarsa kapi yalniz `reviewer != builder`, registry ve
`report_sha256` tutarliligini olcer — kaydin kokenini olcemez (beyan edilmis CAPABILITY_GAP:
review_kaydi_builder_yazar). Yeni alan yanlis bir "kapali kapi" izlenimi veriyor.
Oneri: alani kaldir ya da kapi `operator_only ∩ unfrozen` kesisimini FAIL say.

**D-1 · DUSUK · superagent/03_briefs/D-226_REPORT.md:24**
Rapor "office_pilot.py 419/425, test 571/590" diyor; olculen 418 ve 569. Limit asimi yok ama rapor
olcum sayilari tutmuyor (kanit-iceriden ilkesi).
Oneri: sayilari olcumle esitle.

**D-2 · DUSUK · superagent/03_briefs/D-226_allowlist.json:48**
Dosya newline'siz bitiyor ("\ No newline at end of file"). JSON parse OK; satir-tabanli araclar ve diff
temizligi icin risk.
Oneri: sonda newline.

**D-3 · DUSUK · scripts/ci_protected_paths.txt:16**
Korunan modul `tools/office_pilot.py` iken test dosyasi `tools/test_office_pilot.py` korunan listede
degil; korunan modulun testini gevseten PR bagimsiz review zorunluluguna takilmaz.
Oneri: korunan modulun test dosyasini da listeye ekle (ayri karar; bu PR'in kapsami disinda).

## C) Sonuc

YUKSEK: 0 ORTA: 4 DUSUK: 3

Incelenen tam SHA: 780024b916f720cd97d61d6f71b07f290b05ad32

Merge tavsiyesi: YUKSEK bulgu yok, ancak **bu haliyle merge ETME**. Gerekce: (1) `tools/office_pilot.py`
korunan yolda oldugu icin `qa_reports/D-226-review.json` + `D-226_INDEPENDENT_REVIEW.md` bagimsiz review
kaydi olmadan `gate` yesil olamaz — kayit yoksa merge kosulu saglanmiyor; (2) O-1 ve O-2 kayit
butunlugunu/durustlugunu zayiflatiyor ve brief'in beyan ettigi telafi kodda yok; en az O-1 duzeltilmeli
(O-2 icin operator karari: "kismi cikti = verified" kabul ediliyor mu?). O-3/O-4 kapi sertlestirmesi
olarak ayri karara birakilabilir. D-1..D-3 kozmetik.

## D) KANIT

komut: git diff --name-status --no-renames origin/master...780024b916f720cd97d61d6f71b07f290b05ad32 | exit: 0
komut: git diff origin/master:scripts/office_verifier_d139.ps1 780024b916f720cd97d61d6f71b07f290b05ad32:scripts/office_verifier_d226.ps1 | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:tools/office_pilot.py | sed -n '300,400p' | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:tools/office_pilot.py | wc -l | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:tools/test_office_pilot.py | wc -l | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:scripts/ci_gate.py | grep -n "operator_only\|unfrozen\|journal\|verify.jsonl" | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:scripts/ci_regression.txt | grep -n "pilot\|office" | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:scripts/ci_verify.sh | grep -n "pilot\|test_\|regression" | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:tools/office_pilot.py | grep -n "def transition" -A 40 | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:tools/office_pilot.py | grep -n "^WATCH\|^DELIVERY\|^CLOSE_FIELDS\|^DECISION\|^TASK\|^SESSION" -A 3 | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:tools/test_office_pilot.py | grep -n "def run_case" -A 30 | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:scripts/ci_gate.py | grep -n "review\|reviewer\|report_sha256" | head -40 | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:scripts/verifier_copy_check.py | sed -n '1,60p' | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:scripts/ci_verify.ps1 | grep -n "verifier\|DryRun\|allowlist" | head -30 | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:scripts/ci_protected_paths.txt | grep -n "tools\|pilot" | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:superagent/00_charter/DECISION_LOG.md | wc -l | exit: 0
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:scripts/ci_gate.py | grep -n "operator_only\|al.get(\"tests\")\|al\[.tests.\]" | exit: 1
komut: git show 780024b916f720cd97d61d6f71b07f290b05ad32:tools/office_evidence.py | grep -n "def verify" -A 45 | exit: 1
komut: python3 tools/test_office_pilot.py --self-test | exit: KOSULMADI (salt-okunur kurali reddetti)

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
