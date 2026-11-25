# D-175 BRIEF — REVIEW_KANIT (review kaydina kanit ve model kimligi zorunlulugu)

- **Karar:** D-175
- **ARCHITECT:** claude · **BUILDER:** `devin` (SWE-2.1) · **VERIFIER:** claude · **COMMITTER:** kullanici
- **Dal:** `d-175-review-kanit` · **Base:** `master @ 9f0ceee9b636076ff2f96c3e6abac38942d353b9`
- **Tarih:** 2026-11-25

---

## 1. NEDEN (olculmus gerekce)

Bugun (2026-11-25) iki karar kapandi ve iki ayri sinif sorun olculdu.

**(a) Review'un degerli kismi damga degil, olcumdur.** D-173 ve D-174 review'larinda bulgulari uretenler
`reviewer: "claude"` alani degil, kosulan komutlardi: bagimsiz calisma agacinda yeniden kosulan testler ve
dokuz mutasyon denemesi. Dort ORTA bulgunun ucu bu komutlardan cikti (D-173 MUT-1; D-174 MUT-4, MUT-5).
Bugun kapi bu komutlardan **hicbirini gormuyor**: `check_review` yalnizca kimlik, URL ve SHA dogruluyor.
Yani iki review kaydi — biri dokuz mutasyon kosmus, digeri hicbir sey kosmamis — kapiya **ayni** gorunur.

**(b) Model kimligi hicbir yerde kayitli degil.** D-174 Faz B sirasinda saglayici modeli oturum icinde
**uc kez** ve sormadan degistirdi:
`deepseek-ai/deepseek-v4.1-flash` (High) -> `z-ai/glm-5.3-flash` (Default) ->
`crowllm/deepseek-v4-flash-0731:free` -> `nvidia/nemotron-3.5-super-v1-120b-a12b`.
Ayrica ilk model `2026-11-16T08:00:00Z` itibariyla EOL ilan edilmisti (410 yaniti). Uc sonuc:
- D-174'un atfi ancak **dosya mtime'i** (15:20:28) ile takas saati (~15:26) karsilastirilarak kurtarildi;
  bu sansti, yordam degil.
- `:free` ekli bir ucuncu-taraf proxy devreye girdi — AGENTS.md **§13** *"guvenilirligi dogrulanmamis ucretsiz
  proxy'ler"* maddesinin tam kapsami.
- Build ortasinda olsaydi PR'da hangi satirin hangi modele ait oldugu **belirlenemezdi**.

Bu, raporun **E9** maddesidir (surum pinleme + model degisiminde canary) ve bugun canli yasandi.

## 2. NE YAPILACAK

`scripts/ci_gate.py` -> `check_review` fonksiyonuna **dort yeni kontrol** eklenir ve self-test'e bunlarin
negatif + pozitif testleri yazilir. Sema **yalniz SIKILASIR**.

### Yeni zorunlu alanlar (`superagent/04_docs_memory_context/qa_reports/D-NNN-review.json`)

| Alan | Tip | Kural |
|---|---|---|
| `builder_model` | string | bos olmayan, <=120 karakter. BUILDER'in kullandigi modelin **kimligi ve surumu** (or. `devin/swe-2.1`). Oturum icinde degistiyse hepsi yazilir (or. `a -> b`) |
| `reviewer_model` | string | bos olmayan, <=120 karakter (or. `claude-opus-5`) |
| `kanit` | liste | **en az 3** kayit; her kayit nesne: `komut` (bos olmayan string, <=300), `exit` (int; `bool` KABUL EDILMEZ). `ozet` (string) istege bagli |

### Dort yeni kontrol (her biri ayri `r.chk`)

| # | Kontrol |
|---|---|
| K1 | `builder_model` ve `reviewer_model` var, string, bos degil, <=120 karakter |
| K2 | Her ikisi de review raporunda (`D-NNN_INDEPENDENT_REVIEW.md`) **metin olarak geciyor** |
| K3 | `kanit` bir liste, **>=3** kayit; her kayit nesne; `komut` bos olmayan string <=300; `exit` **int ve bool DEGIL** |
| K4 | Her `kanit[].komut` review raporunda **metin olarak geciyor** |

K2 ve K4, `reviewed_sha`'nin raporda metin olarak aranmasi (mevcut kontrol) ile **ayni oruntudur**: kayit ile
rapor birbirine baglanir, biri digerini dogrular. Boylece review kaydi **kendi kendini dogrular hale gelir**:
"kim inceledi" damgasindan "hangi komutlar hangi cikis koduyla kosuldu, ve bunlar raporda yazili mi" olcumune
gecer. Bu, reviewer kimligine olan bagimliligi azaltir — kapiyi **gevsetmeden**.

### Self-test (asgari; eklemek serbest, cikarmak DEGIL)

| # | Senaryo | Beklenen |
|---|---|---|
| T1 | `builder_model` yok | FAIL |
| T2 | `reviewer_model` bos string | FAIL |
| T3 | model adi raporda gecmiyor | FAIL |
| T4 | `kanit` yok / liste degil | FAIL |
| T5 | `kanit` 2 kayit (<3) | FAIL |
| T6 | `kanit[].exit` string | FAIL |
| T7 | `kanit[].exit` `True` (bool) | **FAIL** — Python'da `bool` bir `int`'tir; mevcut `yuksek` kontrolu ayni tuzagi `not isinstance(y, bool)` ile kapatiyor, ayni kalip kullanilacak |
| T8 | `komut` raporda gecmiyor | FAIL |
| T9 | hepsi gecerli | **PASS** |

## 3. TRAP listesi

- **TRAP-D175-A** — `REVIEWERS` ve `KRITIK_REVIEWER` sabitleri **DEGISMEYECEK**. Bu karar kapiyi
  **sikilastirir**, gevsetmez. Yeni reviewer kimligi eklemek, `KRITIK_REVIEWER`'i genisletmek ya da
  mevcut bir kontrolun kosulunu zayiflatmak bu kararin KAPSAMI DISIDIR. Gerekiyorsa **DUR ve sor**.
- **TRAP-D175-B** — `emit_record`, `VFIELDS` ve VERIFY_RECORD yolu **DEGISMEYECEK**. Ayri bir semadir ve
  `scripts/ci_verify.ps1` **satir 82** (`--emit-record --from-env`) tarafindan kullanilir; kirilirsa
  Windows CI duser.
- **TRAP-D175-C** — Mevcut **68** self-test'in hicbiri silinmeyecek, gevsetilmeyecek, atlanmayacak.
  `ci_gate.py --self-test` sayisi yalniz ARTAR. Dusmesi durma kosuludur.
- **TRAP-D175-D** — `AGENTS.md`, `.gitattributes`, `tools/**`, `scripts/ci_verify.*`, `scripts/ci_regression.txt`
  donmustur. Ders metinleri ve satir sonu kurali **ayri kararlara** birakildi.
  **ERRATA Faz A-2:** `scripts/review_precheck.py` bu listeden CIKARILDI — yalniz self-test fikstur bakimi icin,
  kontrol mantigina dokunulmadan (bkz. §4 limitler ve §7.1).
- **TRAP-D175-E** — `DECISION_LOG` Faz B'de degistirilmeyecek (G18).

## 4. LIMITLER

| Yol | Limit | Olculen (base) |
|---|---|---|
| `scripts/ci_gate.py` | 900 | **794** |
| `scripts/review_precheck.py` | 240 (ERRATA §7.1) | **218** |
| `scripts/office_verifier_d175.ps1` | 115 | 113 (ARCHITECT uretti, DEGISMEZ) |

INC-06: teslimde olc, **pay birak**. Asim -> bicim-only sikistir; olmazsa DUR.

## 5. CIKTI

- Dal: `d-175-review-kanit` · PR `master`'a; merge **kullanicinin**
- **Korunan yol:** `scripts/**` `ci_protected_paths.txt` **satir 6**'dadir (olculdu), dolayisiyla bu PR
  **guvenlik-kritiktir** ve bagimsiz review kaydi **ZORUNLUDUR** (reviewer `claude`).
- Rapor (`D-175_REPORT.md`): yollar + satir + SHA256, eklenen kontrol/test sayilari, TRAP-A..E raporu,
  **kullanilan model kimligi ve surumu**, gaps, *"commit/verify/denetim yapilmadi"* beyani
- QA (`qa_reports/D-175.json`): 8 kriter, puan yalniz 5/3/0

### Beklenen (hata degil)

`scripts/review_precheck.py` su satiri uyarabilir: *"kapi kodu origin/master surumuyle ayni ... farkliysa
yerel hukum gecersiz"*. Bu karar `ci_gate.py`'yi **degistirdigi icin** fark beklenir; yerel hukum bilgi
amaclidir, **CI'in hukmu baglayicidir**. Bu bir durma kosulu DEGILDIR; rapora bir satir olarak yazilir.

Ayrica: D-175'in **kendi** review kaydi CI'da `origin/master`'daki **eski** kapi ile dogrulanir, yani yeni
alanlar o kosuda zorunlu degildir. Buna ragmen reviewer kaydi yeni semayi **saglayacak** (ilk ornek kayit olur).

### Durma kosullari

- `REVIEWERS` / `KRITIK_REVIEWER` degismesi gerekiyorsa **DUR** (TRAP-A)
- `emit_record` / VERIFY_RECORD degismesi gerekiyorsa **DUR** (TRAP-B)
- `ci_gate.py --self-test` sayisi 68'in altina duserse **DUR** (TRAP-C)
- `review_precheck.py --self-test` sayisi 20'nin altina duserse ya da bir kontrol gevsetilmesi gerekiyorsa **DUR**
- Donmus bir yol degismesi gerekiyorsa **DUR** (TRAP-D)
- Limit asilirsa **DUR**
- Mevcut bir kontrolu gevsetmeden yeni kontrol eklenemiyorsa **DUR ve olcumu getir**

### BUILDER'a ozel kisitlar

- `DECISION_LOG`'a Faz B'de DOKUNMA (G18)
- Push oncesi kos ve ciktilari rapora **aynen** yaz: `python scripts/ci_gate.py --self-test`,
  `bash scripts/ci_verify.sh`, `python scripts/limit_scan.py` iki yol icin,
  `python scripts/verifier_copy_check.py`
- **Kullandigin modelin kimligini ve surumunu rapora yaz.** Oturum sirasinda degisirse bu bir
  **durma kosuludur**: dur, degisimi bildir, devam etme.

## 6. KAPSAM DISI (bilerek)

| Konu | Nereye |
|---|---|
| Bugunun alti hata sinifinin AGENTS.md'ye yazilmasi | ayri karar (AGENTS.md korunan + donmus) |
| `.gitattributes` `*.ps1` / `*.txt` eol kurali | ayri karar |
| `KRITIK_REVIEWER`'a yeni kimlik eklenmesi | **onerilmiyor**; gerekirse kendi karari + kendi review'u |
| Ofis (D-173 gorsel dogrulama, D-126 bosluğu) | ayri karar |

## 7. ERRATA

### 7.1 Faz A-2 (2026-11-25 20:05) — `review_precheck.py` donmus listeden cikarildi

**BUILDER'in durma kosulu dogruydu (TRAP-D175-D).** Olculen: `scripts/review_precheck.py` kendi self-test
fiksturunu uretir (`mk()`, satir ~150-158) ve o fikstur bir review kaydi kurar. Yeni zorunlu alanlar
(`builder_model`, `reviewer_model`, `kanit`) fiksturde olmadigi icin `P01 dogru kayit -> PRECHECK PASS`
testi FAIL verdi (**19/20**). `scripts/ci_verify.sh` **satir 47** ve `scripts/ci_verify.ps1` **satir 57**
bu self-test'i kosar, yani PR'in CI'i **yapisal olarak** kirmizi olurdu.

**Kok neden ARCHITECT'tedir:** brief'i yazarken `ci_gate.py`'nin kendi fikstur ureticisini (`reviewed(...)`)
olcup `unfreeze_scope`'a yazdim, ama **ayni semayi kuran ikinci dosyayi aramadim**. Bu, 2026-11-25
tarihli diger alti olculmemis iddiayla ayni sinif hatadir.

**Bagalasim yuzeyi bu defa olculdu** (`grep -rln "review.json|reviewer|report_sha256" scripts/ tools/ .github/`):
tam olarak **iki** dosya — `scripts/ci_gate.py` ve `scripts/review_precheck.py`. `tools/approvals.py`
yanlis pozitiftir (satir 192'de "reviewer" yalnizca bir mesaj metnidir; `--self-test` review kaydi uretmez).
Baska bir dosya etkilenmez.

**Karar:** `scripts/review_precheck.py` `unfrozen`'a alindi, kapsami **yalniz fikstur bakimi** ile
sinirlandirildi (allowlist `unfreeze_scope`). Kontrol mantigi, `[FAIL]` kosullari ve P-testlerinin sayisi
**degismeyecek**; `--self-test` 20'nin altina dusmeyecek. Limit 240 (olculen 218, pay 22).

**Gevsetme degildir:** bir fiksturun yeni zorunlu alanlari uretmesi, semanin kendisini zayiflatmaz.
Zaten `ci_gate.py`'nin `reviewed(...)` fiksturu icin ayni izin ilk surumde verilmisti; eksik olan,
ayni izinin ikinci dosya icin de verilmesiydi.

### 7.2 Faz A-3 (2026-11-25 20:30) — `REVIEW_BRIEF_TEMPLATE.md` acildi

**BUILDER'in dorduncu bulgusu dogruydu.** `superagent/00_charter/REVIEW_BRIEF_TEMPLATE.md` **satir 42**
review kaydinin JSON ornegini **gomulu** tasir. Yeni zorunlu alanlar eklenmezse, D-175 merge edildikten
sonra sablonu izleyen her reviewer K1-K4'ten FAIL alan bir kayit uretir — yani master bilerek kirik bir
ara duruma girer.

**Kok neden yine ARCHITECT'tedir ve A-2'dekinden agirdir:** A-2 errata'sinda *"bagalasim yuzeyi bu defa
olculdu: tam olarak iki dosya"* yazdim. Taramam `scripts/ tools/ .github/` uzerindeydi;
**`superagent/` altini hic taramadim.** Olcmedigim bir seyi olctugumu beyan etmek, hic olcmemekten kotudur:
ikinci bir tarafa yanlis guvence verir.

**Bu defa repo genelinde olculdu** (`grep -rln "report_sha256|reviewed_sha|D-NNN-review|_INDEPENDENT_REVIEW"`,
`.git` haric, kapanmis karar artefaktlari elenmis). Semayi **gomulu** tasiyan tek dosya
`REVIEW_BRIEF_TEMPLATE.md`'dir. Olculen digerleri:
- `superagent/00_charter/REVIEW.md` **satir 28** — yalnizca bir olay anlatisi (`reviewed_sha` anilyor), sema yok -> DEGISMEZ
- `superagent/00_charter/ROLE_SEPARATION.md` **satir 43** — **VERIFY_RECORD** semasi, review kaydi degil; TRAP-B kapsaminda -> DEGISMEZ
- `AGENTS.md`, gecmis `D-1xx_BRIEF/allowlist/REPORT` dosyalari — kapanmis karar artefaktlari -> DOKUNULMAZ

**Karar:** `superagent/00_charter/REVIEW_BRIEF_TEMPLATE.md` `unfrozen`'a alindi; kapsami **yalniz satir 42
JSON ornegi + satir 43 alan aciklamasi** (uc yeni alan ve kanit-raporda-gecmeli kurali). Baska hicbir satir
degismez: reviewer enum'u, korunan-yol kurali, delta review bolumu aynen kalir. Limit 60 (olculen 45).
Allowlist'teki toptan `superagent/00_charter/**` donmus kaydi kaldirildi; yerine `REVIEW.md` ve
`ROLE_SEPARATION.md` tek tek donduruldu.

**Kriticiteyi degistirmez:** D-175 zaten `scripts/**` nedeniyle guvenlik-kritiktir; reviewer `claude`/`human`.
