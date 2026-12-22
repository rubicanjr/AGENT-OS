# D-235 DELTA REVIEW — 8e90fb747bc8b9ac99490bf5230102380b86417f

## Gercek Durum (kanita bagli)

- Delta (6a0560f93f2249b657d85be4d0600fbb2c0f2c60..8e90fb747bc8b9ac99490bf5230102380b86417f) TEK dosya: `M tools/test_pilot_genel.py`. `tools/office_pilot.py` ve `scripts/ci_regression.txt` bu delta'da DEGISMEDI (bos diff, exit 0). Yani bu commit bir "union cozumu" test duzeltmesidir; urun kodu degismiyor.
- PR aciklamasindaki `diff --stat` (11 dosya, +546/-21) DELTA DEGIL, base'e gore kumulatif gorunumdur; delta ile uyusmuyor (yaniltici kapsam).
- Delta icerigi testleri GEVSETMIYOR, sertlestiriyor: `test_genel_prompt_anonim_clone` icinde tanimsiz `body` degiskeni tanimlandi (onceden NameError), `test_remote_sha_fail_closed` iki hata dalina `assertRaises(ValueError)` eklendi, `test_ayirac_injection_red` gercek `self.submit(text=...)` kosup `ValueError` bekliyor, `test_pin_mismatch_on_hold`/`test_drift_olcumu_yok_operator_review` icin `card = self.submit()` eklendi. Silinen test/assertion yok; yalniz yorum numaralari yeniden numaralandi.
- Review kaydi `superagent/04_docs_memory_context/qa_reports/D-235-review.json:5` -> `reviewed_sha = 0bcb4ec7c9704ae471b6740b8e1154f40655f20d`. `git merge-base --is-ancestor 0bcb4ec 8e90fb7` exit 0 => ata, fakat HEAD DEGIL. Arada `6a0560f` (master-merge) + `8e90fb7` (test dosyasi) var; `git log --oneline 6a0560f..8e90fb7` yalniz `8e90fb7` donduruyor, yani review 6a0560f'in da oncesinde yapilmis.
- `scripts/ci_gate.py:209-215` `closing()` kapanis yollari = REPORT / INDEPENDENT_REVIEW / QA json / verify.jsonl / review.json / DECISION_LOG. `tools/test_pilot_genel.py` bu kumede DEGIL. `scripts/ci_gate.py:260-273 contributed()` bu yolu "review'dan sonra degisen" listesine ekler; `scripts/ci_gate.py:385-388` kontrolu `extra == []` ister. => Kapi bu HEAD'de FAIL vermelidir (fail-closed). Kapi CALISTIRILAMADI (harness salt-okunur komut politikasi reddetti) -> bu cikarim UNVERIFIED (kosulmadi).
- Review kaydi butunlugu: `sha256sum superagent/03_briefs/D-235_INDEPENDENT_REVIEW.md` = `892fa7a2c374421e72909bc4b76b8fd612b6c17b47967657e0fff6a92ca41db6` = kayittaki `report_sha256` (esit). `reviewer=deepseek` defterde `kritik: true` (`superagent/00_charter/REVIEWER_REGISTRY.json:6-7`), `builder=devin` != reviewer, `session_url` https ve `url_tipi="bos_ya_da_https"` ile uyumlu. Kayit SAHTE DEGIL; ancak HEAD'i KAPSAMIYOR.
- Review kaniti test KOSMUYOR: `kanit` listesindeki 6 komutun tamami `git diff`/`grep`/`grep -c "def test_"`; hicbir test calistirmasi ve hicbir cikti govdesi yok. "26/26 yesil" yalniz commit mesaji beyani (UNVERIFIED).
- Onceki bulgularin delta sonrasi durumu:
  - r3 O-1 (sha pin) KAPANDI — `tools/test_pilot_genel.py` `test_genel_sha_pinlenir` + `test_genel_sha_sart` (None/""/"xyz"/39 hane/buyuk harf reddi).
  - r3 O-2 (pin_mismatch -> ON_HOLD) KAPANDI — `test_pin_mismatch_on_hold`; delta'da `card = self.submit()` eklendigi icin artik gercekten kosar halde.
  - r3 O-4 (remote sha fail-closed) KAPANDI — `test_remote_sha_fail_closed` iki hata dalina `assertRaises(ValueError)` eklendi (delta).
  - D-1/D-2 (normalize ayirac) KAPANDI — `test_ayirac_normalize_red`, `test_ayirac_injection_red`.
  - r2 Y-1 (allowlist `tests` listesi tabansiz) ACIK — `scripts/ci_gate.py` allowlist kontrolu yalniz `decision` + `unfrozen` list tipini olcuyor; `tests` anahtari olculmuyor. D-236'ya devir beyan, mekanik kapanis YOK.
  - r2 Y-2 (verifier unfrozen'da, kapi kendini yetkilendiriyor) ACIK — `superagent/03_briefs/D-235_allowlist.json` unfrozen listesinde `scripts/office_verifier_d235.ps1`; sablon sha256 pini yok.
  - r5/r6 Y (korunan test dosyasi unfrozen + test sayimi beyani) KISMEN — `tools/test_pilot_genel.py` hala unfrozen; test sayimi hala beyan (bu delta sayimi artirdi ama olcmuyor).
  - r6 O-1 (allowlist `tests`/`frozen` alanlarinin olculmemesi) ACIK — ayni gerekce.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Review edilenden farkli test dosyasinin merge edilmesi (kapi girdisini PR yaziyor) | `qa_reports/D-235-review.json:5` (reviewed_sha=0bcb4ec) vs HEAD 8e90fb7; `tools/test_pilot_genel.py` | `scripts/ci_gate.py:260-273` + `:385-388` kapanis-disi degisiklikte DELTA REVIEW ister (fail-closed) | Kapi kosulmadi (UNVERIFIED); branch protection yok -> operator kapiyi atlarsa review provenance gecersiz |
| Test dosyasinin allowlist'te "unfrozen" olmasi (test zayiflatma yuzeyi) | `D-235_allowlist.json` unfrozen satir ~5-6 | `scripts/ci_regression.txt` tabani kuculemez (regresyon kontrolu) | Assertion ICERIGI olculmuyor; yalniz review |
| Kapi kendi girdisini yetkilendiriyor (verifier unfrozen) | `D-235_allowlist.json` satir ~14 `scripts/office_verifier_d235.ps1` | d139 sablonunun bayt-esit kopyasi oldugu beyani | Sablon sha256 pini yok -> beyan; D-236 |
| Review kanitinin kosulmamis olmasi (kayit butunlugu) | `qa_reports/D-235-review.json` `kanit[]` (6 kayit, hepsi git/grep) | `ci_gate.py:376-383` komut metni + exit int tipi olcer | Cikti/gercek kosum olculmuyor; "26/26 yesil" beyan |
| Allowlist `tests` listesinin tabansiz olmasi | `D-235_allowlist.json` `tests`; `ci_gate.py` allowlist blogu | `ci_regression.txt` tabani | Yeni test dosyasi listeden cikarilabilir; D-236 |
| Kullanici makinesinde kod (token/subprocess/egress) | `tools/office_pilot.py` (bu delta'da DEGISMEDI) | Onceki turlarda incelendi; delta yuzeyi yok | Bu delta icin yeni risk YOK |
| Kayit sahteciligi (review sayilarinin rapordan bagimsiz yazilmasi) | `qa_reports/D-235-review.json:6-8` (`yuksek/orta/dusuk`) | `report_sha256` yalniz rapor dosyasini pinler | Sayilar rapor metniyle capraz dogrulanmiyor (beyanli gap) |

## B) Bulgular

**O-1 — ORTA — `superagent/04_docs_memory_context/qa_reports/D-235-review.json:5` + `tools/test_pilot_genel.py`**
Senaryo: review `0bcb4ec` uzerinde yapildi; sonra `6a0560f` (master-merge) ve `8e90fb7` (test dosyasi) geldi. `tools/test_pilot_genel.py` kapanis yolu degil, dolayisiyla `ci_gate.py:260-273` bunu `extra` listesine koyar ve `:385-388` FAIL verir. Yani bu HEAD kapiyi GECEMEZ; gecmesi icin ya delta review kaydi (`reviewed_sha=8e90fb7`) ya da test degisikliginin geri alinmasi gerekir. Kapi kosumu harness tarafindan reddedildigi icin bu davranis UNVERIFIED (kosulmadi) — ancak kod okumasi deterministik.
Onerilen duzeltme: `8e90fb7` icin delta review kaydi uret (reviewer != builder, `report_sha256` guncel rapor) veya test duzeltmesini ayri PR'a tasi; merge'den once `gate` job'unun yesil oldugunu Actions log'unda dogrula.

**O-2 — ORTA — `superagent/03_briefs/D-235_allowlist.json` (unfrozen: `tools/test_pilot_genel.py`, `tools/test_office_pilot.py`) + `scripts/ci_gate.py` allowlist blogu**
Senaryo: allowlist `tests` anahtari ve test dosyalarinin assertion icerigi mekanik olarak olculmuyor; `ci_regression.txt` yalniz "modul asgari_OK" sayisini taban alir. Bir builder assertion'lari silip test sayisini koruyarak gate'i yesil tutabilir. Bu delta bu yuzeyi KOTULESTIRMIYOR (testleri sertlestiriyor), ancak sinif ACIK ve D-236'ya devredilmis; mekanik kapanis yok.
Onerilen duzeltme: `ci_gate.py`'de allowlist `tests` listesini base ile karsilastir (kume kuculemez) ve test dosyalari icin `assert`/`def test_` sayisini taban olarak olc.

**O-3 — ORTA — `superagent/03_briefs/D-235_allowlist.json` (unfrozen: `scripts/office_verifier_d235.ps1`)**
Senaryo: kapi, PR'in kendi getirdigi verifier'i calistirir; sablon (`office_verifier_d139.ps1`) sha256 pini olmadigi icin verifier icerigi zayiflatilabilir (ornegin limit kontrolunun kaldirilmasi) ve gate bunu olcemez. Bu delta'da verifier degismedi (delta tek dosya), yani yeni exposure yok; sinif ACIK.
Onerilen duzeltme: `ci_gate.py`'de verifier dosyasinin d139 sablonuna bayt-esit/sha256-pin kontrolu (D-236).

**O-4 — ORTA — `superagent/04_docs_memory_context/qa_reports/D-235-review.json:6-8`**
Senaryo: `yuksek/orta/dusuk` sayilari rapor metninden bagimsiz alanlardir; `report_sha256` yalniz rapor dosyasini pinler, sayilarla capraz dogrulama yok. `yuksek=0` yazip raporda YUKSEK bulgu birakmak mekanik olarak engellenmiyor (beyanli `[CAPABILITY_GAP: review_kaydi_builder_yazar]`). Bu delta'da review.json degismedi.
Onerilen duzeltme: kapi, rapor metnindeki bulgu tablosunu parse edip sayilarla karsilastirsin (veya sayilari rapordan turetsin).

**D-1 — DUSUK — PR aciklamasi `diff --stat`**
Senaryo: 11 dosyalik kumulatif stat, delta (1 dosya) ile uyusmuyor; inceleyiciyi yaniltir.
Onerilen duzeltme: delta review talebinde base'i onceki incelenen SHA olarak ver; stat'i delta uzerinden uret.

**D-2 — DUSUK — `qa_reports/D-235-review.json` `kanit[]`**
Senaryo: 6 kanit kaydinin tamami git/grep; hicbir test kosumu yok, "26/26 yesil" beyan. UNVERIFIED (kosulmadi).
Onerilen duzeltme: kanit listesine `python3 tools/test_pilot_genel.py` + exit kodu ve ozet satiri eklensin.

**D-3 — DUSUK — `tools/test_pilot_genel.py` (yorum numaralari, fazla bos satirlar)**
Senaryo: testler 13-21 arasi yeniden numaralandi, uc yerde cift bos satir; islevsel etki yok, okunurluk/BIÇIM.
Onerilen duzeltme: numaralari tek seriye indir, fazla bos satirlari temizle.

## C) Sonuc

`YUKSEK: 0 ORTA: 4 DUSUK: 3`

Incelenen tam SHA: `8e90fb747bc8b9ac99490bf5230102380b86417f` (base `origin/master`, onceki incelenen `6a0560f93f2249b657d85be4d0600fbb2c0f2c60`).

Merge tavsiyesi: **BU SHA'DA MERGE YOK.** Delta'nin kendisi temiz ve testleri sertlestiriyor (YUKSEK bulgu yok), ancak review kaydi HEAD'i kapsamiyor (O-1) ve kapi bu nedenle fail-closed davranip kirmizi kalmalidir. Yapilmasi gereken: `8e90fb7` icin delta review kaydi uretmek (veya test duzeltmesini ayri PR'a almak), `gate` job'unun bu HEAD'de yesil oldugunu Actions log'unda gormek, sonra operator merge'u. O-2/O-3/O-4 siniflari onceden-var olan ve beyanli olup D-236 kapsamindadir; bu PR onlari agirlastirmiyor.

## D) KANIT

komut: git diff --name-status 6a0560f93f2249b657d85be4d0600fbb2c0f2c60..8e90fb747bc8b9ac99490bf5230102380b86417f | exit: 0
komut: git diff 6a0560f93f2249b657d85be4d0600fbb2c0f2c60..8e90fb747bc8b9ac99490bf5230102380b86417f -- tools/office_pilot.py scripts/ci_regression.txt | exit: 0
komut: git log --oneline 6a0560f93f2249b657d85be4d0600fbb2c0f2c60..8e90fb747bc8b9ac99490bf5230102380b86417f | exit: 0
komut: cat superagent/04_docs_memory_context/qa_reports/D-235-review.json | exit: 0
komut: git diff --name-status 0bcb4ec7c9704ae471b6740b8e1154f40655f20d..8e90fb747bc8b9ac99490bf5230102380b86417f | exit: 0
komut: grep -n "reviewed_sha" scripts/ci_gate.py | exit: 0
komut: git log --oneline -4 8e90fb747bc8b9ac99490bf5230102380b86417f | exit: 0
komut: sed -n '355,430p' scripts/ci_gate.py | exit: 0
komut: git merge-base --is-ancestor 0bcb4ec7c9704ae471b6740b8e1154f40655f20d 8e90fb747bc8b9ac99490bf5230102380b86417f | exit: 0
komut: grep -n "CLOSING\|def contributed" -A 14 scripts/ci_gate.py | exit: 0
komut: python3 scripts/ci_gate.py --help | exit: 0
komut: grep -n "def is_closing" -A 10 scripts/ci_gate.py | exit: 0
komut: python3 scripts/ci_gate.py --base origin/master --head 8e90fb747bc8b9ac99490bf5230102380b86417f --branch d-235-genel-builder 2>&1 | tail -25 | exit: yok (harness salt-okunur politika ile reddetti; kapi kosulmadi -> O-1 UNVERIFIED)
komut: grep -n "deepseek" -A 6 superagent/00_charter/REVIEWER_REGISTRY.json | exit: 0
komut: grep -n "def closing" -A 8 scripts/ci_gate.py | exit: 0
komut: sha256sum superagent/03_briefs/D-235_INDEPENDENT_REVIEW.md | exit: 0

---
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu, master-merge drill delta)
builder_model: devin/swe-2.1
