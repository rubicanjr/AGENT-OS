# D-174 REPORT — EVAL_TASK_RUNNER (mock kol iskeleti, canli model YOK)

- **Karar:** D-174 · **Faz:** B (BUILDER: `deepseek` / DeepSeek Harness)
- **Dal:** `d-174-eval-task-runner` · **Base (brief):** `master @ ece880f`
- **Kod commit'i (olcum HEAD'i):** `d579ff1fc35ec61c483e3b3fb48a6b5207c58e95`
- **Onceki commit (ARCHITECT errata):** `a6bada119c96e67271beef9c02f67561a7790bd5`
- **Rapor/QA commit'i:** bu dosyayi iceren commit (kod commit'inin ustune eklenir; SHA kullaniciya ayrica bildirilir)
- **Tarih:** 2026-11-25

> Bu rapor YALNIZ olculen degerleri icerir. Olculmemis sayi yok; her iddia komut + exit kodu ya da
> dosya:satir ile bagli. `superagent/05_skills/eval/**` altindaki hicbir dosyanin ICERIGI okunmadi;
> gorev setine yalniz aracin kodu dokundu (SALT-OKUR).

---

## 1. TESLIM (yollar + satir + SHA256)

| Yol | Satir | Limit | Pay | SHA256 (worktree = index blob) | Durum |
|---|---|---|---|---|---|
| `tools/eval_task_runner.py` | **312** (govde **217** + self-test blogu **95**, aralarda 2'ser bos satir) | **320** (ERRATA §9.5) | **8** | `cb0b4530be2ec708ed97b0eeb94eb95d74156a8a9abadba65e8dcfa2982230fd` | YENI |
| `scripts/ci_regression.txt` | **17** (16 mevcut + 1 yeni) | 20 | 3 | `bed321230c637e2dc599949e3f5f91e2858cad7ee3a9893f5ae96dd7b84a4f47` | +1 satir |

Satir sayimi `scripts/limit_scan.py` ile ayni kuralla: `splitlines()` (LF/CRLF/CR; son satir
newline'siz olsa da sayilir).

`ci_regression.txt` eklenen satir (tek satir, mevcut 16 satirin HICBIRI degismedi):

```
eval_task_runner 15
```

`eval_task_runner 15` -> `tools/eval_task_runner.py`, `ci_verify.sh:30` ile cozulur
(`"$PY" "tools/$m.py" --self-test`). Dosya `scripts/` altinda ya da `.mjs` DEGIL (D-171 hatasi tekrarlanmadi).

**Degismeyen / dokunulmayan yollar (olculdu):**

```
git diff --name-only 630467a..HEAD -- superagent/05_skills/eval tools/eval_runner.py superagent/00_charter/DECISION_LOG.md
-> (bos cikti)
```

Dal genelinde degisen 5 yol: `tools/eval_task_runner.py`, `scripts/ci_regression.txt` (BUILDER) +
`superagent/03_briefs/D-174_{BRIEF.md,allowlist.json}`, `scripts/office_verifier_d174.ps1` (ARCHITECT, `9ec2439`/`a6bada1`).

## 2. ARACIN SOZLESMESI (uygulanan)

`tools/eval_task_runner.py` — stdlib-only, saf hesap, dosyaya YAZMAZ:

| Yetenek | Uygulama (satir) | Olcum |
|---|---|---|
| Sema: 7 anahtar + tip (S2 errata), sinif tanimi, rubrik puan anahtarlari, id tekilligi | `sema()` / `tip_ok()` / `rubrik_ihlal()` | `S2..S5` OK, ihlal=0 |
| Sinif sayimi (tanimli ama gorevi olmayan / gorevi olup tanimsiz ayri raporlanir) | `sinif_sayimi()`; bilinmeyen sinif `SEMA IHLALI ... sinif=X tanimsiz` satirina duser | `S6` OK (21/21) |
| Mock kol: `{id, sinif, kol:"mock", durum:"NOT_RUN", puan:null}` | `mock_kolu()` | `S7`,`S8` OK, puan tamamen null |
| Durum uclu `MEASURED/PARTIAL/NOT_RUN` (eval_runner.status_of ile AYNI) | `status_of()` | `S8` OK -> `NOT_RUN` |
| STALE: `olcum_tabani` SHA vs HEAD (`git` alt araci YOK; `.git/HEAD` + ref + `packed-refs`) | `head_sha()` / `sha_of()` | asagida §5 |
| Determinizm: `sort_keys`/`id` sirasi, `set` iterasyonu yok, `sorted()` her yerde | `analyse()` iki kez | `S9` bayt-esit (11 satir) |
| `--self-test` | `self_test()` | `SELFTEST PASS (15/15)` |
| Cikis kodlari 0/1/2 | `main()` | `S12`=1, `S13`=2 olculdu |

Kosucu govdesi 217 satir; self-test blogu (15 iddia + 2 gecici-dizin testi + temizlik) 95 satir.
Bloat degeri: test basina ~6 satir; iddia listesi brief §5'in 12 maddesi + S13/S15 (negatif/errata) +
S14 (temizlik). Kisaltma icin iddia cikarilmadi (brief: "eklemek serbest, cikarmak DEGIL").

## 3. SELF-TEST (15/15) — komut ve cikti

```
python tools/eval_task_runner.py --self-test        -> SELFTEST PASS (15/15), exit=0
```

| # | Iddia | Olculen |
|---|---|---|
| S1 | gorev seti okunur, `gorevler` bos degil | gorev=21 |
| S2 | 7 anahtar var + tip dogru (`kaynak` bos OLABILIR, errata) | kaynak_dolu=18 kaynak_bos=3, ihlal=0 |
| S3 | her `sinif` `siniflar` anahtarlarinda | ihlal=0 |
| S4 | rubrik anahtarlari tam olarak 5/3/0, degerler metin | ihlal=0 |
| S5 | `id` benzersiz | tekrar=0 |
| S6 | sinif sayimi toplami = gorev sayisi | 21/21 |
| S7 | mock kol tam kayit, `puan` tamamen null | 21/21 |
| S8 | mock kol durumu `NOT_RUN` | NOT_RUN |
| S9 | ayni girdi iki kosuda bayt-esit | exit=0/0, 11 satir, esit |
| S10 | kaynak taramasi: `urllib|http|socket|requests|subprocess|os.environ` YOK | bulunan=0 |
| S11 | `measurement_status` okunur+raporlanir, gorev setine yazma yok | `NOT_RUN`, ihlal=0 |
| S12 | bozuk girdi (rubrik yok + kaynak metin) -> exit 1, "gecti" demez | exit=1 |
| S13 | okunamayan girdi -> exit 2 | exit=2 |
| S14 | gecici dizin silindi | silindi |
| S15 | bos `kaynak` FAIL degil, `kaynak_bos=1` raporlanir (errata kilidi) | exit=0 |

Mock kol cikisi (exit=0, 11 satir; gorev metni ICERMEZ):

```
EVAL_TASK_RUNNER (D-174) kol=mock
gorev_sayisi=21
measurement_status=NOT_RUN
olcum_tabani=master @ a11c484
git_head=d579ff1fc35ec61c483e3b3fb48a6b5207c58e95
STALE: EVET (olcum_tabani=master @ a11c484 != git_head; beyan, FAIL degil)
sinif_sayimi: A=3, F=4, H=3, K=3, M=4, T=4 (toplam=21)
kaynak_dolu=18 kaynak_bos=3 (bos = FAIL degil, beyan)
mock_kolu: kayit=21/21 puan=null durum=NOT_RUN
SONUC: NOT_RUN (puan uretilmedi; mock kol protokolu tasir, olcum kosmadi)
```

## 4. TRAP-D174-A..E

| TRAP | Kural | Olcum | Sonuc |
|---|---|---|---|
| **A** | `superagent/05_skills/eval/**` degismez | `git diff --name-only 630467a..HEAD -- superagent/05_skills/eval` -> bos; worktree'de degisen yol yok | **TEMIZ** — hicbir dosya okunmadi/yazilmadi |
| **B** | canli model/ag/anahtar yok | S10 kaynak taramasi bulunan=0; modul `subprocess`/`os.environ` kullanmaz; STALE icin bile alt arac cagrilmaz (`.git` dosyalari okunur) | **TEMIZ** |
| **C** | `measurement_status` `NOT_RUN` kalir | dosyada `NOT_RUN` OKUNDU; `open(...,"w")` gorev seti yolunda yok (S11 ihlal=0) | **TEMIZ** |
| **D** | eklenen ad `tools/eval_task_runner.py`'ye cozulur, 16 satir korunur | 17 satir; 16'sinin bayti degismedi (yalniz sona ekleme); CI dongusu 17 modul OK, `selftest:eval_task_runner (exit=0, OK=15, asgari=15)` | **TEMIZ** |
| **E** | `tools/eval_runner.py` degismez | diff'te yok; SHA degismedi | **TEMIZ** |

## 5. STALE OLCUMU

- `tasks_public.json -> olcum_tabani` = `master @ a11c484` (olculen alan)
- Karsilastirilan HEAD = `d579ff1fc35ec61c483e3b3fb48a6b5207c58e95`
- **Sonuc: `STALE: EVET`** — gorev seti bugunku agaca gore bayat (D-149 artefakti; **duzeltilmedi**, TRAP-A).
  Bu bir FAIL degil, beyan edilen olcumdur; cikis kodunu etkilemez (exit=0 olculdu).
- `git` bulunamazsa `[CAPABILITY_GAP: git_yok]` basilir ve kontrol atlanir (kod yolu mevcut; bu ortamda git var).

## 6. SEMA OLCUMU ve DURUS #1 (ARCHITECT errata ile cozuldu)

Ilk kosuda §4.1/S2 ile **olculen uyusmazlik**: `kaynak: []` olan **3** gorev (`K01`, `T02`, `T04`).
DURULDU, olcum getirildi (kullanici/ARCHITECT karari):

- **Errata `a6bada1`**: S2 = "anahtar var + tip dogru; `kaynak` bos OLABILIR"; arac `kaynak_dolu/bos` raporlar, FAIL saymaz.
  Gerekce (ARCHITECT olcumu): K01 sifirdan modul yazdirir, T02/T04 metni girdide verir; ucu de repo dosyasina atif yapmaz.
- **S4 = rubrik anahtarlari tam olarak `{"5","3","0"}`, degerler serbest metin.** Benim ilk yorumum (rubrik
  DEGERLERI 5/3/0) YANLISTI; duzeltildi. Yapi olcumu: `rubrik` = `{"5": <metin>, "3": <metin>, "0": <metin>}`.
- Limit 200 -> **320** (errata §9.5); olcum 312 -> pay 8.

## 7. DURUS #2 (verifier kopyasi) — ARCHITECT talimatiyla cozuldu

Ilk `verifier_copy_check` koşusunda **FAIL**: `scripts/office_verifier_d174.ps1` icin
`ilk farkli satir=1, bayt 6824/6937`. Olcum: sablon 113 CRLF, d174 0 CRLF; **icerik farki 0** — yani
fark worktree satir sonundan (`core.autocrlf=true`): `d139` git checkout ile CRLF, `d174` bridge tarafindan LF yazilmis.
Nesne deposunda uyusmazlik yok (ARCHITECT olcumu). Talimat uygulandi:

```
Remove-Item scripts\office_verifier_d174.ps1 ; git checkout -- scripts/office_verifier_d174.ps1
python scripts/verifier_copy_check.py -> COPY_CHECK PASS, esit_kopya=13
```

`git checkout -- <dosya>` kullanildi cunku dosya **temiz**ti (`git status`te yoktu) — commit'siz degisiklik atilmadi.
CRLF ile elle yeniden yazma YAPILMADI (repoda tek CRLF `.ps1` olur, Ubuntu'da kirilirdi).

**`esit_kopya` farki — Linux 14 / Windows 13 (ayri satir):** Linux'ta (taban + dal birlesik agac) `esit_kopya=14`;
bu dalin Windows worktree'sinde `esit_kopya=13` (`COPY_CHECK PASS`, 13/13 `[OK]`, **eslesmeyen kopya YOK**).
Windows'ta eksik kalan kopya **`office_verifier_d173.ps1`**'dir: bu dalda dosya YOK
(`git ls-tree -r --name-only HEAD -- scripts/office_verifier_d173.ps1` -> bos cikti), tabanda VAR
(113 satir, 6824 bayt; `D-139`->`D-173` ikamesiyle **bayt-esit** olculdu; `[switch]$DryRun` + `$TestDir`
turev tanimina uyuyor). Dosya olmadigi icin `verifier_copy_check` ciktisinda hic listelenmez -> sayim 13'te kalir.
Kok neden: dal `630467a`'da kesilmis, D-173 merge (`ece880f`) dalda yok; gate "dal guncel" FAIL'i ile ayni neden.
Iki agacta verifier dosya sayisi 24/24; kume farki yalniz `d173` (taban) <-> `d174` (bu dal).
Onceki "14 iddiasi yanlis" degerlendirmem bu olcumle DUZELTILDI: 14 taban+dal agacinda dogrudur.

## 8. ZORUNLU KOMUTLAR — cikti ozetleri

| Komut | Sonuc |
|---|---|
| `python tools/eval_task_runner.py --self-test` | **PASS 15/15**, exit=0 |
| `python tools/eval_task_runner.py` | exit=0, `SONUC: NOT_RUN`, STALE=EVET |
| `python scripts/ci_gate.py --self-test` | **SELFTEST PASS (68/68)**, exit=0 (degismedi) |
| `python scripts/limit_scan.py tools/eval_task_runner.py` | `LIMIT_SCAN PASS` — limit=320 guncel=312 **pay=8** |
| `python scripts/limit_scan.py scripts/ci_regression.txt` | `LIMIT_SCAN PASS` — limit=20 guncel=17 **pay=3** |
| `python scripts/limit_scan.py scripts/office_verifier_d174.ps1` | `LIMIT_SCAN PASS` — limit=115 guncel=113 **pay=2** |
| `python scripts/verifier_copy_check.py` | `COPY_CHECK PASS`, esit_kopya=13 |
| `bash scripts/ci_verify.sh` | **CI_VERIFY FAIL** (asagida; D-174 disi 3 kalem + ortam) |

### 8a. `bash scripts/ci_verify.sh` — TAM olcum

YESIL olanlar (ozet): 17/17 regresyon modulu OK — ozellikle
`selftest:eval_task_runner (exit=0, OK=15, asgari=15)`, `regresyon modul sayisi >=13 (olculen=17)`,
`cors_H18_H23`, `ci_gate --self-test 68/68`, `ofis_guncelle 24/24`, `premium_eval_check 60/60 + repo`,
`office_binding_check 76/76`, `office3d_astar_test pass=20 fail=0`, `review_precheck 20/20`,
`limit_scan 14/14`, `verifier_copy_check 12/12 + COPY_CHECK PASS`, 4/4 `node --check`,
`AGENTS.md <16384 (15435)`, `journal_sha_unchanged`, `regresyon listesi base'in ust kumesi`, `frozen_src_m=0`.

**FAIL satirlari (7 satir; 4 kok neden):**

```
[FAIL] ofis_servis --self-test (SELFTEST FAIL (31/32)) (exit=1)
[FAIL] S28 log yazilamiyor (yol dizin): pompa OLMEZ, servis 30/30 istege yanit verir
[FAIL] dal guncel: base ucu head'in atasi (ece880fb4082)
[FAIL] head DECISION_LOG'da D-174 satiri var (yoksa karar KAPANMAMIS; merge yok)
[FAIL] bagimsiz review kaydi var: superagent/04_docs_memory_context/qa_reports/D-174-review.json (yoksa PR review BEKLIYOR)
[FAIL] karar kapisi (yerel: origin/master...HEAD) (exit=1)
[FAIL] calisma agaci temiz (git status satir=1) (exit=1)
CI_VERIFY FAIL
```

Neden FAIL, D-174 ile iliskisi:

1. **`ofis_servis` S28 (31/32)** — D-174 bu dosyaya dokunmadi (`git diff 630467a..HEAD -- scripts/ofis_servis.py` bos).
   Ortam kaynakli (Windows'ta dizin-yolu log senaryosu). Ne escalated ne de normal kosuda gecer.
   **D-174 kapsami disi; duzeltilmedi.**
2. **`dal guncel: base ucu head'in atasi`** — olculdu: `origin/master = ece880f`, `merge-base --is-ancestor` exit=1;
   dal `630467a` (D-172 merge) uzerinden kesilmis, `ece880f` (D-173 #23) dalda YOK. PR yesil olamaz:
   **origin/master dala merge edilmeli** (kullanici karari; ajan rebase/merge yapmadi).
3. **`head DECISION_LOG'da D-174 satiri`** + **`bagimsiz review kaydi`** — Faz C kalemleri; Faz B'de
   `DECISION_LOG.md`'ye dokunulmadi (allowlist: Faz C'de yazilir, G18) ve review kaydi BUILDER tarafindan yazilmaz.
4. **`calisma agaci temiz (satir=1)`** — tek satir `office_events.jsonl` (runtime journal, 7 satir append).
   **Bu degisiklik D-174 oncesinde de vardi** (ilk olcumde `git status` ayni); journal'a yazilmadi/geri alinmadi.

**Ortam notu (beyan):** Bu oturumda `bash` ve `git commit` sandbox altinda
`couldn't create signal pipe, Win32 error 5` verdi (Git Bash + pre-commit hook `sh`). Bu iki komut
genisletilmis izinle kosuldu; `--no-verify` gibi bir atlatma KULLANILMADI. Ayrıca Git Bash'te `python3`
WindowsApps stub'idir (`exit 9009`), script `PYTHON=python` ile kosuldu (script bunu destekler).

**Satir sonu notu (beyan):** `scripts/ci_regression.txt` worktree'si git checkout ile CRLF gelmisti ve
`bash` dongusu `read` ile CRLF'i yuttugu icin 17 modul "asgari OK sayisi yok/gecersiz" verdi. Worktree
dosyasi LF'e normalize edildi (index blob zaten LF; `git diff` bos, icerik degismedi) -> dongu 17/17 YESIL.
Bu bir bicim normalizasyonudur, commit'e yeni icerik eklemedi.

## 9. GAPS

| # | Gap | Durum |
|---|---|---|
| G1 | `[CAPABILITY_GAP: ps1_satir_sonu_tanimsiz]` — `.gitattributes` `*.ps1` icin satir sonu kurali tanimlamiyor (yalniz `*.json/*.md/*.yaml` = `eol=lf`). Worktree CRLF ile `verifier_copy_check` yaniltici FAIL uretebiliyor. `.gitattributes` korunan yol (`ci_protected_paths.txt:25`) ve D-174 allowlist'inde unfrozen degil | **Kapsam disi, D-175'e** (ARCHITECT karari) |
| G2 | `origin/master` dala merge edilmemis (`ece880f` yok) -> `gate` "dal guncel" FAIL | Faz C (kullanici) |
| G3 | `DECISION_LOG.md` D-174 satiri ve bagimsiz review kaydi yok | Faz C (reviewer `claude` + kullanici commit) |
| G4 | `ofis_servis` S28 self-test FAIL (ortam, D-174 disi) | Ayri is |
| G5 | `esit_kopya=14` iddiasi yanlis; olculen 13 | Beyan (bu rapor); D-175 |
| G6 | Mock kol disinda kol YOK; gercek olcum yok | Tasarim geregi (sonraki karar) |

## 10. COMMIT / PUSH / VERIFY / DENETIM BEYANI

- **Commit:** BUILDER, kullanici talimatiyla `d579ff1` (yalniz allowlist yollari: `tools/eval_task_runner.py`,
  `scripts/ci_regression.txt`; `git add -A` KULLANILMADI). Pre-commit hook (`YEREL_KAPI`) PASS verdi.
- **Push:** kullanici talimatiyla bu rapordan sonra `origin/d-174-eval-task-runner`'a yapilir; **merge kullanicinin**.
- **Verify kaydi:** `*_verify.jsonl` **YAZILMADI** — CI yesil kaniti yok; yesil olmadan yazmak yasak.
- **`role_gate --check`, `independent_audit.py`, `git bundle`:** **KOSULMADI** (ajan kosmaz; kullanici istegi).
- **Bagimsiz review:** **YAPILMADI** — korunan yol (`scripts/**`) degistigi icin PR **guvenlik-kritiktir**;
  `qa_reports/D-174-review.json` (reviewer `claude`, `yuksek=0`, `reviewed_sha`) ZORUNLU, kaydi kullanici commit eder.
- **CI yesil iddiası YOK:** `ci_verify.sh` bu ortamda `CI_VERIFY FAIL` verdi; kalemler §8a'da tek tek olculdu.

## 11. FAZ C ICIN KALAN ADIMLAR (kullanici)

1. `origin/master` -> `d-174-eval-task-runner` merge (gate "dal guncel").
2. Bagimsiz review (`claude`) -> `qa_reports/D-174-review.json` + `D-174_INDEPENDENT_REVIEW.md`.
3. `DECISION_LOG.md`'ye D-174 satiri (append).
4. PR -> `verify` uc job yesil -> merge (kullanici).
