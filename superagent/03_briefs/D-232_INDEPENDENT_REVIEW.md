# D-232 DELTA REVIEW — 5e30ead..8dc323d

## Gercek Durum (kanita bagli)

Delta gercekten kucuk: `git diff --name-status` yalnizca 2 dosya gosteriyor —
`M superagent/03_briefs/D-232_BRIEF.md`, `M tools/test_office_pilot.py`. Onceki turda beyan edilen
"uretim yolu subprocess.run" iddiasini ben de olctum: `git show 5e30ead:tools/office_pilot_cloud.py`
satir 26'da `subprocess.run([...])` ZATEN vardi; yani bu delta runtime davranisi degistirmiyor,
yalnizca (a) testi uretim yoluna hizalıyor, (b) brief'e iki beyan ekliyor, (c) 4 yorum satiri siliyor.

Kapi durumu (bu SHA icin, olculdu): `tools/test_office_pilot.py` ve `tools/office_pilot_cloud.py`
`scripts/ci_protected_paths.txt` satir 32 ve 35'te (BASE daldan da ayni: origin/master satir 32/35).
`git ls-tree -r --name-only 8dc323d | grep D-232` yalnizca BRIEF + allowlist dondurdu ->
`qa_reports/D-232-review.json` YOK. `scripts/ci_gate.py:335-389` (check_review) korunan yolda review
kaydini zorunlu kiliyor => bu commit'te `gate` job'u FAIL olur. Bu DOGRU davranis (fail-closed);
ancak su an bu SHA merge edilebilir DEGIL ve "CI yesil" iddiası bu SHA icin yanlistir.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: korunan test dosyasini zayiflatip yesil alma | tools/test_office_pilot.py:366-390 (delta), scripts/ci_gate.py:335-389 | Korunan yol -> bagimsiz review kaydi zorunlu; kapi test ICERIGINI olcmez | Review tek koruma; mekanik olcum yok (beyanli gap: ci_tanimi_pr_icinden) |
| Testin uretimden sapmasi (yanlis mock -> sahte yesil) | tools/test_office_pilot.py:368-390 | Test artik `cloud.subprocess.run` uzerinden; kosturuldu OK | rc!=0 / timeout dallarinda yalniz "istisna firlamadi" assert ediliyor |
| Token yetki genisligi (actions:write) | .github/workflows/pilot_collect.yml:12-14 (delta disi, beyan delta icinde) | Token run-ici ephemeral; adim kodu review'lu | cancel/rerun/log-silme ile verify/gate kanit butunlugu teorik yuzey; operator kabulu |
| Zincir cap atlatma (depth girdisi) | tools/office_pilot_cloud.py:22, 67-69 | `depth >= CHAIN_MAX` kontrolu | Negatif/bozuk `PILOT_CHAIN_DEPTH` cap'i etkisizlestirir (workflow_dispatch yetkisi gerekir) |
| Kayit butunlugu (review/verify/journal) | qa_reports/, DECISION_LOG.md | Delta bu yollara DOKUNMUYOR; journal degisikligi yok | Delta'da yeni risk yok |
| Kullanici makinesinde kod (sync dispatch) | tools/office_pilot_sync.py (delta disi) | GHA icinde sync dispatch kapali (brief) | UNVERIFIED (bu delta'da olculmedi) |

## B) Bulgular

### Onceki bulgularin durumu

- **O-1 (test Popen'i mockluyor, uretim subprocess.run kullaniyor) — KAPANDI.**
  `tools/test_office_pilot.py:368-390`: test artik `patch.object(cloud.subprocess, "run", ...)` kullaniyor,
  `--ref`/`master`/`depth=1` argv'sini, `timeout=30`'u, rc=1, TimeoutExpired, CHAIN_MAX siniri ve
  token-yok dallarini ayri ayri kosuyor. Ben kosturdum: `PYTHONPATH=tools python3 -m unittest
  test_office_pilot.PilotTests.test_cloud_chain_positive -v` -> exit 0, "OK". Uretim kodu
  `tools/office_pilot_cloud.py:26-32` ile mock hedefi ayni (`subprocess.run`), sapma kalmadi.
- **O-2 (actions:write genisletilmis yetki beyan edilmemis) — KISMEN.**
  `superagent/03_briefs/D-232_BRIEF.md:49-52` beyan eklendi ve cancel/rerun/log-silme yuzeyini dogru sayiyor.
  Ancak ayni satirlardaki "verify/promote zinciri dispatch ile tetiklenemez" iddiasi bu delta'da
  OLCULMEDI (verify.yml/promote tetikleyicileri okunmadi) -> UNVERIFIED (kosulmadi). Ayrica
  "token run-ici ephemeral" gerekcesi yetki genisligini AZALTMAZ; yalnizca omru kisaltir. Kalan risk
  operator kabulunde, mekanik telafi yok.
- **O-3 (zincir sonlanim analizi) — KISMEN.**
  `D-232_BRIEF.md:53-56` analiz eklendi. "evaluate() her non-active oturum durumunu terminal yazar"
  ve "builder oturumlari max_acu_limit ile sinirli" iddialari bu delta'da olculmedi -> UNVERIFIED
  (kosulmadi). Ayrica cap'in pratikte kart omrune baglandigi kabulu, cap'in kendisinin sinir oldugu
  iddiasini zayiflatiyor; cap hala `CHAIN_MAX=6` + saatlik cron sifirlamasi ile gecici.
- **Y-1 (push tetikli workflow ref'in agacindan alinir) — KAPALI kaldi.**
  `.github/workflows/pilot_collect.yml:2-9` yalniz `schedule` + `workflow_dispatch`; `on: push` yok.
  Delta bu dosyaya dokunmuyor (diff --name-status).

### Yeni bulgular

- **D-1 | DUSUK | tools/test_office_pilot.py:366-390 — zayif assert'ler.**
  Senaryo: `kos(rc=1)` ve `kos(side=sp.TimeoutExpired("gh", 30))` cagrilarinin donusu atiliyor; yalnizca
  "istisna firlamadi" olculuyor. `chain()` icindeki stderr uyarisi (`office_pilot_cloud.py:30,32`)
  regresyona ugrasa (or. uyari satiri silinse) test yine yesil kalir.
  Oneri: `capsys`/`contextlib.redirect_stderr` ile "watchdog cron devralir" metnini assert et; rc=1
  dalinda `run.assert_called_once()` dogrula.
- **D-2 | DUSUK | superagent/03_briefs/D-232_allowlist.json:limits + tools/test_office_pilot.py.**
  Limit `tools/test_office_pilot.py: 880`, dosya `wc -l` = 880. INC-06 "PAY BIRAK" ihlali: sifir pay.
  Senaryo: bir sonraki turda tek satirlik test eklemesi limit asimi -> bicim-only sikistirma veya DUR.
  Oneri: limiti 900'e cikarip DECISION_LOG'a beyan et ya da test dosyasini bol.
- **D-3 | DUSUK | tools/office_pilot_cloud.py:22, 67-69 — depth girdisi dogrulanmiyor.**
  Senaryo: `PILOT_CHAIN_DEPTH=-100` (veya sayisal olmayan deger -> 0) ile dispatch edilirse
  `depth >= CHAIN_MAX` kontrolu pratikte devre disi kalir; zincir cap'i asilir (maliyet kontrolu).
  Gereken yetki: workflow_dispatch (repo yazma). Guvenlik kapisi degil, maliyet kapisi.
  Oneri: `depth = max(0, min(depth, CHAIN_MAX))`; sayisal olmayan deger -> acik uyari + 0.
- **O-4 | ORTA | tools/test_office_pilot.py (korunan yol) + scripts/ci_gate.py:335-389.**
  Senaryo: bir PR korunan test dosyasindaki assert'leri silip yerine `pass` yazar; kapi test ICERIGINI
  olcmedigi icin, gecerli bir review kaydi varsa yesil olur. Mekanik telafi YOK; tek koruma bagimsiz
  review. Bu, `ROLE_SEPARATION.md` icindeki `[CAPABILITY_GAP: ci_tanimi_pr_icinden]` ile kismen beyanli
  ama test dosyalari icin acikca yazilmamis. Oneri: beyanı test dosyalarini kapsayacak sekilde genislet
  ya da `ci_regression.txt` benzeri "test sayisi kuculemez" kontrolu ekle.
- **O-5 | ORTA | .github/workflows/pilot_collect.yml:12-14 (delta disi, beyan delta icinde).**
  `actions: write` + `contents: write` ayni adimda, adim dis kaynakli veriyi (Devin API yanitlari, kart
  payload'lari) isliyor (`office_pilot_cloud.py:79-89` -> `pilot.evaluate`). Yetki genisligi run-ici
  kodun butunune aittir; "dar kapsam" iddiasi kodun kendi argv'siyle sinirli, token yetkisiyle degil.
  Beyan dogru yonde ama risk kabulle kapatilmis, mekanik telafi yok. Oneri (kapsam disi, kayda gecsin):
  dispatch'i ayri job'a al ve `actions: write`'i yalniz o job'a ver.

## C) Sonuc

YUKSEK: 0 ORTA: 2 DUSUK: 3

Incelenen tam SHA: `8dc323dea99ce7dd69f265801cf40dd355185fc1`
Base: `origin/master` · Onceki incelenen: `5e30ead93528cf12f423d00f43e6e82892aa1d89`

Merge tavsiyesi: **Bu SHA tek basina MERGE EDILMEMELI** — korunan yola (`tools/test_office_pilot.py`)
dokunuyor ve `qa_reports/D-232-review.json` agacta yok; `gate` job'u fail-closed kirmizi olacak.
Delta'nin kendisi davranis eklemiyor ve YUKSEK bulgu uretmiyor; O-1 kapanisi kanitli (test kosturuldu).
Sirada: (1) bu review'in kaydi `qa_reports/D-232-review.json` + `D-232_INDEPENDENT_REVIEW.md` olarak
repoya girsin (reviewer != builder, `reviewed_sha=8dc323d...`), (2) D-1/D-2/D-3 kapatilsin veya
beyanla kabul edilsin, (3) O-4/O-5 icin beyan genisletmesi yapilsin. Sonra CI uc job yesil + kullanici
merge (C-1: Devin merge etmez).

## D) KANIT

komut: git diff --name-status 5e30ead93528cf12f423d00f43e6e82892aa1d89..8dc323dea99ce7dd69f265801cf40dd355185fc1 | exit: 0
komut: git log --oneline -3 8dc323dea99ce7dd69f265801cf40dd355185fc1 | exit: 0
komut: git diff 5e30ead93528cf12f423d00f43e6e82892aa1d89..8dc323dea99ce7dd69f265801cf40dd355185fc1 -- tools/test_office_pilot.py | exit: 0
komut: grep -n "def chain" -A 32 tools/office_pilot_cloud.py | exit: 0
komut: grep -n "reviewed_sha\|yuksek\|orta\|dusuk\|reviewer\|builder\|report_sha256\|session_url" superagent/04_docs_memory_context/qa_reports/D-232-review.json | exit: 2
komut: wc -l tools/test_office_pilot.py tools/office_pilot_cloud.py .github/workflows/pilot_collect.yml superagent/03_briefs/D-232_BRIEF.md | exit: 0
komut: git ls-tree -r --name-only 8dc323d | grep "D-232" | exit: 0
komut: grep -n "tools\|test_office\|superagent" scripts/ci_protected_paths.txt | exit: 0
komut: python3 tools/test_office_pilot.py PilotTests.test_cloud_chain_positive -v | exit: 2
komut: grep -n "permissions" -A 6 .github/workflows/pilot_collect.yml | exit: 0
komut: grep -n "review\|delta\|protected" scripts/ci_gate.py | head -60 | exit: 0
komut: git show origin/master:scripts/ci_protected_paths.txt | grep -n "test_office_pilot\|office_pilot_cloud" | exit: 0
komut: PYTHONPATH=tools python3 -m unittest test_office_pilot.PilotTests.test_cloud_chain_positive -v | exit: 0
komut: cat .github/workflows/pilot_collect.yml | exit: 0
komut: grep -n "CHAIN_MAX\|PILOT_CHAIN_DEPTH\|chain(\|BUDGET\|INTERVAL" tools/office_pilot_cloud.py | exit: 0
komut: grep -n "def main" -A 55 tools/office_pilot_cloud.py | exit: 0
komut: git show 5e30ead93528cf12f423d00f43e6e82892aa1d89:tools/office_pilot_cloud.py | grep -n "Popen\|subprocess.run" | exit: 0

---
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu, tam+4-delta zinciri)
builder_model: devin/swe-2.1
