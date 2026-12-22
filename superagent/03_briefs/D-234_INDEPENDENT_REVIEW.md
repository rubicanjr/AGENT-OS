# D-234 DELTA REVIEW — d9ba8dc12e5ad71e25adfdbe0eef2411dea4255a

## Gercek Durum (kanita bagli)

Delta `bb0481ca..d9ba8dc` YALNIZ iki dosya degistiriyor: `superagent/03_briefs/D-234_BRIEF.md` (M) ve
`superagent/03_briefs/D-234_allowlist.json` (M). Yani bu commit bir KOD commit'i degil, r1 review sonrasi
"drift olcumu geri alindi" beyaninin brief/allowlist'e hizalanmasidir. Kodun kendisi (tools/office_pilot.py,
tools/test_pilot_genel.py, scripts/ci_regression.txt, scripts/office_verifier_d234.ps1) onceki commit'lerde
(016b4f1 / bb0481c) girmis; bu raporda o icerik de olculdu cunku brief iddialari ona dayaniyor.

Olculen gercekler:
- `tools/office_pilot.py:404-418` `genel_terminal()`: drift olcumu YOK; :410-412 yorumu geri almayi ve
  `[CAPABILITY_GAP: cloud_branch_drift_olculmez]` beyanini iceriyor. `files_changed` yalniz tip/aralik
  kontrolunden geciyor (:415-416), kaynakla karsilastirilmiyor.
- `tools/office_pilot.py:421-423` `evaluate()` ilk kontrolu `session_id` uyusmazligi -> ON_HOLD (mevcut).
- `tools/office_pilot.py:503` ayirac reddi normalize edilmis metinde `-{2,}8<` / `>8-{2,}` deseniyle calisiyor.
- `tools/test_pilot_genel.py:214-233` R1y/R2y/R3 testleri mevcut; `scripts/ci_regression.txt:27`
  `test_pilot_genel 19` ile taban 19 (kuculmemis, brief ile tutarli).
- `scripts/ci_protected_paths.txt:16,33` -> `tools/office_pilot.py` ve `tools/test_pilot_genel.py` KORUNAN YOL.
- `superagent/04_docs_memory_context/qa_reports/` listesinde `D-234.json` VAR, `D-234-review.json` YOK;
  agacta `D-234_INDEPENDENT_REVIEW.md` YOK (git ls-tree grep "D-234" yalniz 4 dosya dondurdu).
- `superagent/00_charter/DECISION_LOG.md` icinde "D-234" kaydi YOK (grep exit=1), oysa allowlist
  `DECISION_LOG.md`'yi unfrozen ilan ediyor ve brief ARTEFAKT LISTESI madde 4 DECISION_LOG'u sayiyor.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Korunan yola dokunan PR review'siz yesil olur | scripts/ci_protected_paths.txt:16,33 + qa_reports/ (D-234-review.json yok) | ci_gate.py review kaydi sarti (BASE'den okunur) | Kapi calisirsa KIRMIZI; kayit yok -> merge bloklu. Kapi atlatma DEGIL, uyum eksigi |
| read-only garantisi yalniz prompt duzleminde | tools/office_pilot.py:404-418 | Beyanli gap (yorum :410-412) | Builder `files_changed` yalan soyleyebilir; mekanik tespit yok |
| Prompt ayirac injection | tools/office_pilot.py:503 | normalize + desen reddi | Tek tireli `-8<` varyanti deseni gecmiyor |
| Karar kaydinin sahte/eksik olmasi | DECISION_LOG.md (D-234 yok) | Kapi "ID base'de kayitli olmamali" olcer | Karar izi repoda yok; denetim izi brief/allowlist ile sinirli |
| Kullanicinin makinesinde kod | ofis_guncelle.py / stable kanali (bu delta disi) | stable atalik + harf cakismasi olcumu | Bu delta kapsaminda degisiklik yok |
| Kayit butunlugu (verify/review) | qa_reports/D-234.json | append-only sema | Review kaydi hic uretilmemis; "review yapildi" iddiasi desteklenmiyor |

## B) Bulgular

### Onceki bulgularin durumu (D-233 r3 -> D-234)

- **O-1 (teslimat kaynaga bagli degil) — KISMEN KAPALI.** `evaluate()` session kontrolu `tools/office_pilot.py:421-423`;
  `source_sha` `evidence.source_sha()`'dan turetiliyor (:511, :547) ve `blobs_match` (:167) bagliyor. Kalan:
  bulut dali ile yerel HEAD arasindaki drift mekanik olarak OLCULMUYOR (beyanli gap, :410-412).
- **O-2 (read-only mekanik olcum yok) — ACIK (beyanli).** `tools/office_pilot.py:404-418`: `genel_terminal`
  hicbir sha/dosya olcumu yapmiyor; `files_changed` yalniz `int` aralik kontrolu (:415-416). Brief bunu
  TASARIM madde 1'de acikca gap olarak beyan ediyor — beyan dogru, telafi YOK.
- **O-3 (ayirac injection) — KISMEN KAPALI.** `tools/office_pilot.py:503` bosluk/zero-width strip + `-{2,}8<`
  / `>8-{2,}` reddi; testler `tools/test_pilot_genel.py:223-233`. Kalan: tek tireli `-8<` ve `8<`/`>8`
  gibi desen-disi varyantlar reddedilmiyor (regex en az iki tire istiyor).
- **O-4 (sirkuler kapanis/gate tasarimi) — ACIK, kapsam disi beyanli** (brief TASARIM madde 4). Bu delta
  O-4'e dokunmuyor; dogru davranis.

### Yeni bulgular

**Y-1 · ORTA · `qa_reports/` (D-234-review.json yok) + `scripts/ci_protected_paths.txt:16,33`**
Senaryo: PR korunan iki dosyaya dokunuyor (`tools/office_pilot.py`, `tools/test_pilot_genel.py`) ama
bagimsiz review kaydi ve `D-234_INDEPENDENT_REVIEW.md` repoda yok. AGENTS.md §1b geregi `gate` job'u bu PR'da
KIRMIZI olmak zorunda. Bu bir kapi atlatmasi degil; ancak PR "review yapildi" izlenimi verecek sekilde
allowlist'te `D-234-review.json` ve `D-234_INDEPENDENT_REVIEW.md`'yi unfrozen olarak listeliyor — kayit hic
uretilmemis. Oneri: review kaydi + filtresiz rapor eklenmeden merge denemesine girilmesin; allowlist'te
kullanilmayan artefaktlari birakmak yerine gercekten uret.

**Y-2 · ORTA · `superagent/00_charter/DECISION_LOG.md` (D-234 kaydi yok)**
Senaryo: brief ARTEFAKT LISTESI madde 4 ve allowlist `DECISION_LOG.md`'yi kapsiyor, ama dosyada D-234 satiri
yok (grep exit=1). Karar izi yalniz brief/allowlist'te kaliyor; sonraki denetimde "hangi kararla bu kod
girdi" sorusu repodan yanitlanamaz. Oneri: D-234 satirini (kapsam, geri alinan drift olcumu, gap'ler)
DECISION_LOG'a ekle; eklenmeden kapanis sayilmasin.

**O-1 · ORTA · `tools/office_pilot.py:404-418`**
Senaryo: GEN seridinde builder `files_changed=0` bildirip gercekte dosya degistirebilir; `genel_terminal`
yalniz `summary` ve `files_changed` tipini dogruluyor, kaynak sha'sini yeniden olcmuyor. read-only garantisi
tamamen prompt duzleminde. Brief bunu gap olarak beyan ediyor (durustluk lehine) ama telafi yok. Oneri:
repos-yetkisiz oturum hipotezini olc (UNVERIFIED) ya da `files_changed` yerine sunucu tarafi degisiklik
sayaci gibi dogrulanabilir bir sinyal kullan.

**O-2 · DUSUK · `tools/office_pilot.py:503`**
Senaryo: `-8<` (tek tire) veya `8<`/`>8` gibi desen-disi ayirac varyantlari normalize sonrasi reddedilmiyor;
`---8<---` ailesi kapanmis durumda. Oneri: deseni `-*8<` / `>8-*` seklinde gevset ya da ayirac alfabesini
kapali liste olarak tanimla. (Davranis kosulmadi — UNVERIFIED (kosulmadi).)

**D-1 · DUSUK · `superagent/03_briefs/D-234_BRIEF.md` HEDEF vs TASARIM**
Senaryo: HEDEF bolumu O-2'yi "Terminalde mekanik olcum yok" diye duzeltilecek madde olarak listeliyor;
TASARIM madde 1 ise olcumun geri alindigini soyluyor. Ayni brief iki celiskili soz veriyor; okuyan review'cu
"O-2 kapandi" sanabilir. Oneri: HEDEF'te O-2'yi "kapatilmadi, gap beyan edildi" olarak yeniden yaz.

**D-2 · DUSUK · `superagent/03_briefs/D-234_BRIEF.md` CAPABILITY GAPS**
Senaryo: `files_changed`'in builder beyani oldugu ve mekanik dogrulanmadigi gap listesinde ayri madde olarak
yok; yalniz `working_tree_drift_olculmez` ve prompt injection sayiliyor. Gap listesi eksik. Oneri:
`[CAPABILITY_GAP: files_changed_beyan]` ekle.

## C) Sonuc

YUKSEK: 0 ORTA: 3 DUSUK: 3

Incelenen tam SHA: `d9ba8dc12e5ad71e25adfdbe0eef2411dea4255a` (base: origin/master; delta tabani
`bb0481ca717dd8ad2d793a45381f998426c6cd9d`).

Merge tavsiyesi: **MERGE YOK.** Delta'nin kendisi zararsiz (iki dokuman hizalamasi) ve drift geri alma karari
durustce beyan edilmis; ancak PR butunu korunan yola dokunuyor ve (a) bagimsiz review kaydi/raporu yok
(Y-1), (b) DECISION_LOG kaydi yok (Y-2). Bu haliyle `gate` job'u kirmizi olmak zorunda; yesil gelseydi bu
bir kapi atlatmasi olarak YUKSEK'e yukseltilirdi. Y-1 ve Y-2 kapatildiktan sonra yeniden degerlendirilmeli;
O-1/O-2/D-1/D-2 kapanis icin blok degil, takip maddesi.

## D) KANIT

komut: git diff --name-status bb0481ca717dd8ad2d793a45381f998426c6cd9d..d9ba8dc12e5ad71e25adfdbe0eef2411dea4255a | exit: 0
komut: git log --oneline -3 d9ba8dc12e5ad71e25adfdbe0eef2411dea4255a | exit: 0
komut: grep -n "source_sha\|readonly_violation\|drift\|8<\|zero" tools/office_pilot.py | exit: 0
komut: cat scripts/ci_regression.txt | exit: 0
komut: grep -n "def test\|8<\|operator_review" tools/test_pilot_genel.py | exit: 0
komut: ls superagent/04_docs_memory_context/qa_reports/ | exit: 0
komut: sed -n '400,432p' tools/office_pilot.py | exit: 0
komut: grep -n "D-234" superagent/00_charter/DECISION_LOG.md | exit: 1
komut: grep -n "pilot\|tools/" scripts/ci_protected_paths.txt | exit: 0
komut: git ls-tree -r --name-only HEAD | grep "D-234" | exit: 0

---
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu, tam+2-delta zinciri)
builder_model: devin/swe-2.1
