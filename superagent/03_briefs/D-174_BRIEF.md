# D-174 BRIEF — EVAL_TASK_RUNNER (gorev seti kosucusu iskeleti, canli model YOK)

- **Karar:** D-174
- **ARCHITECT:** claude · **BUILDER:** `deepseek` (DeepSeek Harness) · **VERIFIER:** claude · **COMMITTER:** kullanici
- **Dal:** `d-174-eval-task-runner` · **Base:** `master @ ece880fb4082f3ca637bf3a6f042b36b36d61554`
- **Tarih:** 2026-11-25

---

## 1. BAGLAM (olculdu, hafizadan degil)

D-149 bir gorev seti ve olcum plani uretti; **plan hic uygulanmadi**. `superagent/05_skills/eval/README.md`
kendi beyani: *"Bu plan uygulanmadi. Kosucu, denetleyici kodu ve API anahtari yok; asagidakiler tasarimdir."*

Olculen durum (`master @ ece880f`):

| Olcum | Deger |
|---|---|
| `tasks_public.json` -> `measurement_status` | `NOT_RUN` |
| `tasks_public.json` -> `gorevler` | **21** (F:4, M:4, T:4, K:3, A:3, H:3) |
| `hidden_manifest.json` | 1899 bayt; **12 gorev**, set `PE-HIDDEN-002`; README: *"Gorev metni bu repoda yoktur"* (yalniz kimlik + SHA256) |
| `tasks_public.json` -> `olcum_tabani` | `master @ a11c484` — **bugunku agac `ece880f`, yani bayat** |
| `ci_regression.txt` | 16 satir; `eval_runner` ve `eval_task_runner` **yok** |
| `tools/eval_runner.py` | 189 satir |

### 1a. `tools/eval_runner.py` aradigimiz arac DEGIL

Sozlesmesi (`tools/eval_runner.py:27-36`, `validate`):

```
spec = { user_message, control_system, variants: [ {name, system}, ... ] }
```

Bu bir **sistem-istemi A/B karsilastiricisi**. `tasks_public.json`'in sekli bambaska:
`gorevler: [ {id, sinif, baslik, girdi, kaynak, olcutler, rubrik, not} ]`. **Sema uyumu yok.**
`python tools/eval_runner.py --self-test` exit **2** verir cunku `--self-test` diye bir mod YOKTUR:
argüman `<spec>` yolu sanilir, `load("--self-test")` -> `FileNotFoundError`
(`tools/eval_runner.py:161-164`). Yani "bozuk arac" degil, **yazilmamis yetenek**.

**Sonuc: gorev setini kosan bir arac hic yok.** D-174 bunu yapar.

## 2. SORUN

`measurement_status: NOT_RUN` oldugu surece "hangi model bu isi yapar" sorusunun dürüst cevabi yoktur.
Ama gercek modele gecmeden once **protokolun kendisi** deterministik olarak dogrulanmalidir: sema, sinif
sayimi, rubrik degerleri, tekrarlanabilirlik, ve "olcum kosulmadan puan uretmeme" kurali.
`tools/eval_runner.py:172-174` ayni ilkeyi zaten uyguluyor: *"KAPI: mock protokol gecmeden gercek backend kosmaz"*.

## 3. KAPSAM

| ICERIDE | DISARIDA |
|---|---|
| `tools/eval_task_runner.py` (YENI, stdlib, `--self-test`'li) | Canli LLM cagrisi (TRAP-B) |
| `scripts/ci_regression.txt`'e **tek satir** ekleme | `measurement_status` degisimi (TRAP-C) |
| Gorev setinin bugunku agaca karsi **bayatlik raporu** | Gorev setini duzeltmek / guncellemek (TRAP-A) |
| | Model karsilastirmasi (DeepSeek / Fable / SWE-2.1) — **sonraki karar** |
| | `tools/eval_runner.py`'nin kendisi (TRAP-E) |

## 4. TASARIM (ARCHITECT kararlari — BUILDER bunlari uygular, degistirmez)

`tools/eval_task_runner.py`, stdlib-only, saf hesap:

**Girdi:** `superagent/05_skills/eval/tasks_public.json` (SALT-OKUR).
**Kollar:** yalniz `mock`. Baska kol bu kararda YOK.
**Cikti:** stdout'a deterministik rapor; dosyaya YAZMAZ.

Yapmasi gerekenler:

1. **Sema dogrulama** — her gorevde `id`, `sinif`, `baslik`, `girdi`, `kaynak`, `olcutler`, `rubrik`
   anahtarlari VAR ve tipi dogru: `kaynak` ve `olcutler` liste, `rubrik` sozluk, digerleri bos olmayan string.
   **`kaynak` bos liste olabilir** (olculdu: 18 dolu / 3 bos; K01, T02, T04 kendi kendine yeterli gorevler,
   repo dosyasina atif yapmazlar) -> arac `kaynak_dolu` / `kaynak_bos` sayilarini RAPORLAR, FAIL saymaz.
   `sinif` degeri dosyadaki `siniflar` anahtarlarindan biri; `rubrik` ANAHTARLARI tam olarak `{"5","3","0"}`.
   Ihlal -> `id` ile raporlanir.
2. **Sinif sayimi** — gorevleri sinifa gore sayar; `siniflar` sozlugunde tanimli ama gorevi olmayan sinif
   ve gorevi olup tanimsiz sinif ayri ayri raporlanir.
3. **Mock kol** — her gorev icin bir sonuc kaydi uretir: `{id, sinif, kol: "mock", durum: "NOT_RUN", puan: null}`.
   **Puan URETMEZ.** `puan` alani her zaman `null`'dur; mock bir modeli taklit etmez, protokolu tasir.
4. **Durum hesabi** — `tools/eval_runner.py:39-42` (`status_of`) ile ayni ucluyu kullanir:
   `MEASURED` / `PARTIAL` / `NOT_RUN`. Mock kolda sonuc her zaman `NOT_RUN`'dir ve rapor bunu yazar.
5. **Bayatlik (STALE) kontrolu** — `olcum_tabani` alanindaki SHA ile `git rev-parse HEAD` karsilastirilir.
   Farkliysa `STALE` satiri basilir; **bu bir FAIL degildir**, beyan edilen bir olcumdur. `git` yoksa
   `[CAPABILITY_GAP: git_yok]` yazilir ve kontrol atlanir (exit kodunu etkilemez).
6. **Determinizm** — ayni girdi iki kosuda bayt-esit cikti verir. Sozluk siralamasi sabitlenir
   (`sort_keys=True` / `id`'ye gore siralama); `set` uzerinde dogrudan iterasyon yoktur.
7. **`--self-test`** — asagidaki listedeki iddialari kosar, `[OK]`/`[FAIL]` basar,
   `SELFTEST PASS (n/n)` ya da `SELFTEST FAIL` ile biter.

**Cikis kodlari:** `0` = self-test / mock kol gecti · `1` = sema ya da determinizm ihlali · `2` = girdi/ortam hatasi
(dosya yok, JSON bozuk). `0` DISINDA hicbir kod "gecti" anlamina gelmez.

## 5. SELF-TEST LISTESI (asgari; eklemek serbest, cikarmak DEGIL)

| # | Iddia |
|---|---|
| S1 | `tasks_public.json` okunur; `gorevler` bos degil; sayisi raporlanir |
| S2 | Her gorevde zorunlu yedi **anahtar var ve tipi dogru** (`kaynak` liste, `rubrik` sozluk, `olcutler` liste, digerleri bos olmayan string). `kaynak` BOS OLABILIR; arac `kaynak_dolu=N kaynak_bos=M` diye raporlar, FAIL saymaz. Ihlal = eksik anahtar ya da yanlis tip (ihlal=0) |
| S3 | Her `sinif` degeri `siniflar` anahtarlarinda var (ihlal=0) |
| S4 | `rubrik` ANAHTARLARI tam olarak `{"5","3","0"}`; degerler serbest metin (ihlal=0) |
| S5 | `id` degerleri benzersiz (tekrar=0) |
| S6 | Sinif sayimi toplami = gorev sayisi |
| S7 | Mock kol her gorev icin tam bir kayit uretir; `puan` alaninin **tamami** `null` |
| S8 | Mock kolun durumu `NOT_RUN` (puan uretilmedigi icin `MEASURED` olamaz) |
| S9 | Ayni girdi iki kosuda bayt-esit rapor (determinizm) |
| S10 | Kaynak taramasi: modul govdesinde `urllib`, `http`, `socket`, `requests`, `subprocess`, `os.environ` YOK (TRAP-B kilidi) |
| S11 | `measurement_status` okunur ve raporlanir; arac bu alani **yazmaya kalkismaz** (kaynak taramasi: `tasks_public.json` yoluna `open(..., "w")` YOK) |
| S12 | Bozuk girdiyle (gecici dosya: eksik alan) cagrildiginda exit **1**, "gecti" demez |

## 6. TRAP listesi

- **TRAP-D174-A** — `superagent/05_skills/eval/**` altindaki HICBIR dosya degismeyecek. Gorev seti, rubrik,
  gizli manifest D-149'un artefaktidir ve olcum aracini kuran taraf olcum setine dokunamaz (yanlilik).
  Degismesi gerekiyorsa **DUR ve sor**. (Not: bu yol `scripts/ci_protected_paths.txt` **satir 15**'te
  korunan listededir — olculdu.)
- **TRAP-D174-B** — Canli model cagrisi YOK. Ag erisimi, API anahtari okuma, `subprocess` ile baska arac
  cagirma yasak. §13: anahtar yalniz `.env`, bu kararda anahtara ihtiyac YOK. S10 bunu kilitler.
- **TRAP-D174-C** — `measurement_status` `NOT_RUN` KALIR. `RUN` yazmak ancak gercek bir kol kostuktan sonra,
  ayri bir kararla olur. Bu alani degistiren bir degisiklik bu kararin KAPSAMI DISIDIR.
- **TRAP-D174-D** — `ci_regression.txt`'e eklenen ad `tools/eval_task_runner.py` yoluna cozulmelidir.
  `ci_verify.sh` **satir 30** `"$PY" "tools/$m.py" --self-test` kosar; `scripts/` altindaki ya da `.mjs`
  bir ad CI'i kirar (D-171'de tam olarak bu yasandi). Mevcut 16 satirin hicbiri degismez, sayisi dusmez.
- **TRAP-D174-E** — `tools/eval_runner.py` DEGISMEYECEK. Ayri bir aractir (sistem-istemi A/B).
  Ona `--self-test` eklemek bu kararin kapsami degildir.

## 7. LIMITLER

| Yol | Limit | Olculen (base) |
|---|---|---|
| `tools/eval_task_runner.py` | **320** (ERRATA, bkz. §9.5) | yeni dosya; BUILDER olcumu 288 |
| `scripts/ci_regression.txt` | 20 | 16 |
| `scripts/office_verifier_d174.ps1` | 115 | 113 (ARCHITECT uretti, DEGISMEZ) |

INC-06: teslimde olc, **pay birak**. Asim -> bicim-only sikistir; olmazsa DUR.
Limit artirimi = supersession, DECISION_LOG'a beyan.

## 8. CIKTI

- Dal: `d-174-eval-task-runner`
- PR: `master`'a; merge **kullanicinin**
- **Korunan yol:** `scripts/**` `ci_protected_paths.txt` **satir 6**'da, `superagent/05_skills/**` **satir 15**'te
  (ikisi de olculdu). `scripts/ci_regression.txt` ve `scripts/office_verifier_d174.ps1` degistigi icin bu PR
  **guvenlik-kritiktir** ve bagimsiz review kaydi **ZORUNLUDUR** (reviewer `claude`).
- Rapor (`D-174_REPORT.md`): yollar + satir + SHA256, self-test iddia sayisi, TRAP-A..E raporu,
  STALE olcumu, gaps, *"commit/verify/denetim yapilmadi"* beyani
- QA (`qa_reports/D-174.json`): 8 kriter, puan yalniz 5/3/0

### Durma kosullari

- `superagent/05_skills/eval/**` degismesi gerekiyorsa **DUR** (TRAP-A)
- Canli model / ag / anahtar gerekiyorsa **DUR** (TRAP-B)
- `measurement_status` degismesi gerekiyorsa **DUR** (TRAP-C)
- `ci_verify.sh` regresyon dongusu kirilirsa **DUR ve ciktiyi getir** (TRAP-D)
- `tools/eval_runner.py` degismesi gerekiyorsa **DUR** (TRAP-E)
- `ci_gate.py --self-test` 68/68'den duserse **DUR**
- Limit asilirsa **DUR**
- Gorev setinin semasi §4.1'de tanimlanandan farkliysa **DUR ve olcumu getir** (seti duzeltme)

### BUILDER'a ozel kisitlar (DeepSeek Harness)

- `agent-os-builder` preset'i (`tool-schedule` ve `tool-web` cikarilmis), izin kipi **Workspace Write**
- `superagent/05_skills/eval/` altini **OKUMA**. `tasks_public.json`'i arac **kod icinden** okur;
  ajanin dosya icerigini baglama almasina gerek yok. Sema §4.1'de yazili.
- Oturum sonunda Export alinacak ve `hidden_manifest` / `05_skills.eval` taramasi yapilacak (VERIFIER denetler)
- `DECISION_LOG`'a Faz B'de DOKUNMA (G18)

## 9. ERRATA — ARCHITECT'in bu brief oncesi yanlis beyanlari

REVIEW.md §3 geregi, bu brief'i yazan kisinin ayni oturumda yaptigi olculmemis iddialar:

1. **"91 gorev"** — yanlis. Olculen: 21 acik + 12 gizli = **33**. Sinif tanimlarini gorev sayisi sanmistim.
2. **"eval dizini `superagent/07_eval/`"** — yarim dogru. Gorev setleri `superagent/05_skills/eval/`,
   `07_eval/` yalniz `EVAL_PROTOCOL.md` tutuyor. Once dogru soyleyip sonra yanlis "duzeltmistim".
3. **"`eval_runner.py --self-test` bozuk"** — yanlis teshis. Oyle bir mod hic yok; arac baska bir ise yariyor.
4. **"gizli set sizarsa golden set yanar"** — abartili. Manifest yalniz kimlik + SHA256 tutuyor;
   gorev metni repoda degil. Risk gercek ama blokaj seviyesinde degil.

5. **Faz A-2 ERRATA (2026-11-25 14:55, BUILDER durma kosulu sonrasi)** — brief'in ilk surumu iki yerde yanlisti:
   (a) §4.1 ve S2 "yedi alan **dolu**" diyordu; veri olculmeden yazilmisti. Olcum: `kaynak` 18 dolu / 3 bos
   (K01 sifirdan modul yazdirir, T02 ve T04 metni GIRDININ icinde verir — ucu de repo dosyasina atif yapmaz).
   Bos `kaynak` dogru veridir; S2 artik anahtar varligi + tip olcer, doluluk sayilir ve RAPORLANIR.
   (b) S4 "rubrik 5/3/0 **degerleri**" diyordu; dogrusu **anahtarlari** `{"5","3","0"}`, degerler serbest metin.
   (c) `tools/eval_task_runner.py` limiti 200'du; bu sayi olculmeden, `eval_runner.py` (189) ve `yerel_kapi.py`
   (198) benzetmesiyle konmustu. BUILDER olcumu 288 -> limit **320**. Bicim-only sikistirma kalite pahasina olurdu.
   BUILDER bu uc noktada DOGRU davrandi: gorev setine dokunmadi (TRAP-A), iddiayi tek basina gevsetmedi, olcumu getirdi.

D-173 review'unun R-D173-O-1 bulgusu ayni sinifti (korunan yol iddiasi olculmeden yazilmisti).
Kalici onlem bu brief'te uygulandi: **her korunan-yol ve sema iddiasi dosya + satir numarasiyla olculup yazildi.**
