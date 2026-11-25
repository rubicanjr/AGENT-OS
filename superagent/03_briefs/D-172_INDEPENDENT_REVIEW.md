# D-172 Bagimsiz Inceleme

| Alan | Deger |
|---|---|
| Karar | D-172 YEREL_KAPI (yerel ajan seridi icin mekanik koruma) |
| Dal / PR | `d-172-yerel-kapi` / PR #22 |
| Incelenen SHA | `584b438121b3cdb47a53fa8a17b554cf7e98d1e7` |
| Taban | `origin/master` `87cf504` |
| Reviewer | claude |
| Builder | devin |
| Tarih | 2026-11-25 |
| Sonuc | **APPROVE** — YUKSEK 0 / ORTA 1 / DUSUK 1 |

---

## §0 ROL NOTU

**Bu kararin brief'ini ben (claude) yazdim ve bu incelemeyi de ben yapiyorum.** Spesifikasyonun bagimsiz bir gozle sinanmasi bu kararda da eksiktir — D-167 O-2 / D-168 §0 / D-170 §0 / D-171 §0 ile **besinci** tekrar.

**D-171'den farki onemlidir ve bu incelemenin en guclu bulgusunu uretmistir:** BUILDER ayri taraftir (devin). Spesifikasyon uygulama sirasinda ikinci bir gozden gecmis ve brief'imdeki **dort kusur** ortaya cikmistir (§3 O-1). D-171'de bu suzgec yoktu ve kusurlarim gec, biri CI'da cikmisti. Bu karar, "BUILDER brief yazarindan ayri olmali" ilkesinin olculmus kanitidir.

**FULL_SECURE on-review YAPILMADI.** Brief §BEYAN 2'de beyan edildigi gibi, tehdit listesi brief yazarinin kendi listesidir; uygulamadan once bagimsiz bir ikinci goz tarafindan uretilmemistir.

---

## §1 Kapsam

`origin/master...584b438` delta: **9 dosya.** Hepsi `D-172_allowlist.json` `unfrozen` listesinde.

| Durum | Yol | Satir | SHA256 (ilk 16) |
|---|---|---|---|
| A | `tools/yerel_kapi.py` | 198 | `218a0494e90ea1fa` |
| A | `scripts/hook_kur.ps1` | 52 | `3b77ed62b8eea8ee` |
| M | `AGENTS.md` | 135 -> 137 | `e2a20b5162617db8` |
| M | `scripts/ci_regression.txt` | 15 -> 16 | `5cc082b030a0ac55` |
| A | `scripts/office_verifier_d172.ps1` | 113 | `fa0481602bb53de2` |
| A | `superagent/03_briefs/D-172_BRIEF.md` | 211 | ARCHITECT |
| A | `superagent/03_briefs/D-172_allowlist.json` | 62 | ARCHITECT |
| A | `superagent/03_briefs/D-172_REPORT.md` | — | BUILDER |
| A | `superagent/04_docs_memory_context/qa_reports/D-172.json` | — | BUILDER |

**`DECISION_LOG.md` DEGISMEDI** — brief ARTEFAKT 12'nin istedigi gibi Faz C'ye birakilmis. (D-171'de brief bunu yanlis yazmisti; D-172 brief'inde duzeltilmis ve BUILDER uymus.)

**Faz A artefaktlari DEGISTIRILMEDI** — `D-172_BRIEF.md`, `D-172_allowlist.json`, `office_verifier_d172.ps1` ARCHITECT'in urettigi baytlarla **bire bir aynidir** (SHA256 karsilastirildi). Brief "BUILDER DEGISTIRMEZ" diyordu, uyulmus.

---

## §2 Sozlesme uyumu — satir satir dogrulandi

`tools/yerel_kapi.py` cekirdegi (`kapi()`, satir 46-84) okundu ve brief §H1 SOZLESMESI ile karsilastirildi:

| Brief sarti | Uygulama | Sonuc |
|---|---|---|
| Repo koku degilse exit 2, ust depoya TIRMANMAZ | satir 48: `os.path.exists(join(cwd,".git"))`, yukari yurumuyor | UYGUN |
| RED kip: `master`/`stable` -> exit 1 | satir 53-54, `RED = ("master","stable")` | UYGUN |
| KARAR kip: `^d-(\d{3})-...` | satir 26 `KARAR_RE`, uc hane zorunlu | UYGUN |
| DOKUMAN kip: `*.md` + `superagent/`/`external_refs/`/kok | satir 78-81 | UYGUN |
| Her kipte journal staged -> exit 1 | satir 75, dongunun **ilk** kosulu | UYGUN |
| Staged kaynak: `git diff --cached --name-only -z` | satir 55, **artı `--no-renames`** (bkz. O-1) | UYGUN+ |
| Cikis kodlari 0 / 1 / 2 | `end()` ve donus noktalari | UYGUN |
| `shell=True` YOK, ag YOK, dosya YAZMA YOK | olculdu: `grep -nE 'shell=True\|urllib\|requests\|socket\|eval\(\|exec\('` -> **0 eslesme** | UYGUN |

**TRAP-D172-A (salt-okur) dogrulandi.** Kural yolundaki tum `git` cagrilari: `symbolic-ref HEAD`, `diff --cached --name-only --no-renames -z`, `show :<allowlist>` — **ucu de salt-okur**. `init`/`add`/`commit` yalniz self-test fikstur fonksiyonunda (satir 94) gecer. Tum `open(...,"w")` cagrilari self-test blogunda (satir 87-185), gecici dizinde; `shutil.rmtree` ile temizleniyor. Ana yolda tek bir yazma yok.

**TRAP-D172-B (hook repoyu kilitlemez)** — bozuk girdi vakalari exit 2 donduruyor, traceback basmiyor (R6/R7/R8 ve kosulan self-test ciktisiyla dogrulandi).

**TRAP-D172-C (DOKUMAN kipi kacis yolu degil)** — R11 bunu olcuyor; mutasyon testinde de dogrulandi.

**TRAP-D172-D (`hook_kur.ps1` mevcut hook'u ezmez)** — satir 13-16: uyarir, `exit 2`, dokunmaz.

`AGENTS.md`: **+2 satir / -0** (brief siniri "en fazla 3"). Mevcut hicbir satir yeniden yazilmamis.
`ci_regression.txt`: **+1 satir** (`yerel_kapi 25`), onceki 15 satir degismemis, hicbir asgari OK dusurulmemis. Review'dan **once** eklenmis (D-168 O-1 dersi).

---

## §3 Bulgular

### ORTA — R-D172-O-1: Brief'in verdigi komutlar iki bypass iceriyordu; yakalayan tek sey yetkin BUILDER oldu

Brief §H1'de **staged yol kaynagini** ve **allowlist okuma yolunu** ben yazdim. Ikisi de hatali idi:

**(a) `git diff --cached --name-only -z` — yeniden adlandirma bypass'i.** Bu inceleme sirasinda gercek git ile olculdu:

```
donmus dosya yeniden adlandirildi, indekste:
  git diff --cached --name-only              -> tools/yeni_ad.py          (KAYNAK GIZLI)
  git diff --cached --no-renames --name-only -> tools/donmus.py           (gorunur)
                                                tools/yeni_ad.py
```

Brief'in yazdigi komutla, donmus bir dosya yeniden adlandirilarak korunan yolundan cikarilabilir ve kapi yalniz **yeni** adi gorurdu. Yeni ad `unfrozen`'da ise commit gecerdi. BUILDER `--no-renames` ekleyerek kapatmis; R19 negatif testi var.

**(b) Dal adinin okunmasi — dogmamis dalda cokme.** Brief "dal adina gore kip sec" dedi, **nasil okunacagini** yazmadi. Dogal uygulama (`rev-parse --abbrev-ref HEAD`) dogmamis dalda coker. Bu inceleme sirasinda olculdu:

```
dogmamis dal (ilk commit oncesi):
  git rev-parse --abbrev-ref HEAD  -> fatal: ambiguous argument 'HEAD'
  git symbolic-ref --short HEAD    -> d-999-test                          OK
```

Hook'un en kritik oldugu an yeni dalin **ilk** commit'idir; brief'in ima ettigi uygulama tam orada islemez. BUILDER `symbolic-ref` kullanmis.

**(c) Allowlist'in nereden okunacagi — brief hic belirtmedi.** Brief "`D-NNN_allowlist.json` okunur" dedi; dogal uygulama diskten okur. BUILDER **indeksten** okumus (`git show :<yol>`) ve gerekcesini koda yazmis: *"yetki kaynagi INDEKS: commit'in kendisi; calisma agacindaki (stage edilmemis) degisiklik yetki olamaz."*

Bu gercek bir aciktir: disk okunsaydi ajan, allowlist'i calisma agacinda gevsetip (stage etmeden) gevsek surume gore commit edebilirdi. R24 negatif testi bunu olcuyor. Brief'te **istenmemis**, BUILDER kendiliginden bulmus.

**(d) Test fiksturunun yalitimi.** Brief R1-R9'u `d-172-x` ile yazmisti — kararin kendi kimligini testte kullanmak dairesel. BUILDER `teslim_plan` gelenegindeki gibi yalitik `D-900` fiksturu kurmus.

**Bulgu BUILDER'a degil, SURECE yaziliyor.** (a) ve (c) guvenlik etkili bypass'lardi; brief harfiyen uygulansaydi kapinin iki deligi olurdu. Bunlari yakalayan hicbir otomatik mekanizma yoktur — ne `limit_scan`, ne `verifier_copy_check`, ne CI. Yakalayan tek sey **brief'i yazmamis, yetkin bir BUILDER'in olcum yapmasi** oldu.

**Oneri (kullanici karari):** Bu, D-171 O-1'de bildirilen "Faz A denetimsiz tek asama" bulgusunun **ikinci kez** ve bu kez guvenlik duzleminde dogrulanmasidir. Kalici onlem iki secenekten biridir: (1) brief'in kod oncesi ikinci bir gozle onaylanmasi, (2) brief yazarinin BUILDER'dan farkli olmasinin kural haline getirilmesi. Ikisi de bu kararin kapsami disidir.

### DUSUK — R-D172-D-1: `tools/yerel_kapi.py` limit payi cok ince (198/200)

INC-06 "teslimde olc, **PAY BIRAK**" diyor. Olculen pay **2 satir (%1)**. Bir sonraki duzeltme limit artirimi gerektirecek, o da supersession demek.

Nedeni kismen olumludur: BUILDER brief'te istenmeyen uc koruma ekledi (`--no-renames`, `symbolic-ref`, indeksten okuma) ve 25 self-test vakasi yazdi; 200 siniri bu kadar islev icin bastan dar konmustu. Yine de teslim halinde pay yoktur ve kayda gecirilmelidir.

### Bulgu sayilmayanlar

- **SEC / T9 (hook calisma agacindaki kodu kosturuyor):** ARCHITECT karari ile uygulanmadi, `[CAPABILITY_GAP: hook_calisma_agaci_kodunu_kosturuyor]` olarak beyan edildi. Gerekce: `--no-verify` (T6) ve `core.hooksPath` (T7) ayni siniftan ve kapatilamaz; uc kapidan birini kilitlemek bakim yuku getirip tehdit modelini degistirmiyor.
- **BUG (D-172 oncesi dallarda hook):** ARCHITECT karari ile fail-closed birakildi, mesaj duzeltildi. Hook govdesi okundu: dosya yoksa iki satir aciklama + `exit 1`; `--no-verify` acik kacis yolu olarak yaziyor. Fail-open yapilsaydi dosyayi silip bypass etmek mumkun olurdu.

---

## §4 Bu incelemede kosulan olcumler

| Komut | Sonuc |
|---|---|
| `python3 tools/yerel_kapi.py --self-test` | **YEREL_KAPI SELFTEST PASS (25/25)**, exit 0 |
| `python3 scripts/ci_gate.py --self-test` | **SELFTEST PASS (68/68)** — taban korundu, `ci_gate.py`'ye dokunulmadi |
| `python3 scripts/verifier_copy_check.py` | **COPY_CHECK PASS** |
| `python3 scripts/limit_scan.py tools/yerel_kapi.py` / `AGENTS.md` | **PASS** (198/200, 137/140) |
| `grep -nE 'shell=True\|urllib\|requests\|socket\|eval\(\|exec\('` | **0 eslesme** |
| Faz A artefaktlari SHA256 vs ARCHITECT ciktisi | **3/3 ESIT** |
| `git diff --numstat origin/master...HEAD -- AGENTS.md` | **2 / 0** |

### Mutasyon dogrulamasi (BUILDER'in iddiasi bagimsiz sinandi)

BUILDER raporunda "her mutasyon yalniz kendi testini kiriyor" dedi. Uc mutasyon bu incelemede **ayri bir kopyada** uygulandi:

| Mutasyon | Beklenen | Olculen |
|---|---|---|
| `--no-renames` kaldirildi | R19 kirilir | **24/25** — yalniz R19 |
| Allowlist indeks yerine diskten okunur | R24 kirilir | **23/25** — R24 **ve** R17 (statik kaynak taramasi `show` kaybini yakaladi) |
| Journal kontrolu kaldirildi | R9 kirilir | **24/25** — yalniz R9 |

Test takimi gercekten test ediyor; iddia dogrulandi. Mutasyon testi brief'te **istenmemisti**.

---

## §5 Beklenen CI durumu

`584b438` CI: `ubuntu` success · `windows` success (`DRYRUN D-172 verdict=PASS checks=7`) · `gate` failure.

`gate` FAIL'inin iki satiri — `head DECISION_LOG'da D-172 satiri var` ve `bagimsiz review kaydi var` — bu incelemenin **ciktilaridir**. Uc `[KRITIK] korunan yol degisti` satiri bilgi amaclidir ve review kaydiyla karsilanmaktadir. **Kod kaynakli FAIL yoktur.**

---

## §6 Karar

| Kategori | Sayi |
|---|---|
| YUKSEK | 0 |
| ORTA | 1 |
| DUSUK | 1 |

**APPROVE.**

Teslim brief'in uc hedefini de karsiliyor ve uc yerde brief'in otesine gecip **fail-closed yonde** sikilastiriyor. Sozlesme satir satir dogrulandi; salt-okur iddiasi kaynak okunarak teyit edildi; test takiminin gercekligi bagimsiz mutasyonla sinandi; donmus sinirlarin hicbiri ihlal edilmedi (`ci_gate` 68/68 sabit, Faz A artefaktlari bayt-esit, `DECISION_LOG` el degmemis).

**Kararin kendi iddiasi dogru olculmelidir:** bu is yerel ajani *guvenli* hale getirmez. Tehdit listesindeki dokuz maddeden dordu (`T5` repo disina yazma, `T6` `--no-verify`, `T7` `core.hooksPath`, `T8` hook kurulmamis olmasi) **kapatilmamistir** ve gap olarak beyan edilmistir. Kapatilan sey kazara ve disiplin kaynakli ihlallerdir.

**Kullanici icin uygulama notu:** Hook versiyonlanmaz. Merge'den sonra `scripts/hook_kur.ps1` **elle kosulmadan** bu korumalarin hicbiri devrede degildir. Ayrica `context-mode` enjekte talimat blogu halen aktifken AGENTS.md'nin yeni (b) kurali geregi yerel yazma yetkisi verilmemelidir.
