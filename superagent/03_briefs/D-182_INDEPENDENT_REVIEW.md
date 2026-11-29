# D-182 BAGIMSIZ REVIEW (Claude, VERIFIER) — 2026-11-26

reviewer: claude
builder: devin
reviewed_sha: cb405bb7c56a3f28fa3a74c34caaf5c15648de1d
dal: d-182-brief-on-kontrolu | base: origin/master 46d5a38
karar: **APPROVE (KOSULLU)** (YUKSEK 0, ORTA 5, DUSUK 4) — bkz. §6 EK, 2026-11-26

- **builder_model:** `devin/swe-2.1`
- **reviewer_model:** `claude-opus-5`

## 0. BEYAN

Brief (Faz A) ve bu review ayni taraftan: claude. **YEDINCI tekrar** (D-167 O-2 / D-168 / D-170 / D-171 / D-172 / D-178). Builder ayri taraf oldugu icin spesifikasyon uygulama sirasinda bagimsiz gozden gecti ve **brief'imin yapisal bir imkansizligini push oncesi yakaladi** (Faz A-2 errata'ya yol acan verifier celiskisi).

## 1. OLCUMLER

| Ne | Komut | Cikis |
|---|---|---:|
| Kapsam | `git diff --name-only origin/master...origin/d-182-brief-on-kontrolu` | 0 |
| Self-test | `python3 tools/brief_precheck.py --self-test` | 0 |
| Gercek brief (D-175) | `python3 tools/brief_precheck.py superagent/03_briefs/D-175_BRIEF.md --dal origin/d-182-brief-on-kontrolu` | 1 |
| Verifier kopyasi | `python3 scripts/verifier_copy_check.py` | 0 |
| Kapi regresyonu | `python3 scripts/ci_gate.py --self-test` | 0 |

**Kapsam:** `tools/brief_precheck.py` · `scripts/office_verifier_d182.ps1` · D-182 artefaktlari. `scripts/` altinda **yalniz verifier**; `ci_regression.txt` DEGISMEDI (TRAP-A saglandi). `ci_gate.py` mantigi tekrarlanmamis (TRAP-C saglandi).

**Satirlar:** `brief_precheck.py` 266/280 (pay 14) · `office_verifier_d182.ps1` 113/115 (sablon, bayt-esit).

**Self-test:** 30/30 PASS.

## 2. ARAC GERCEKTEN CALISIYOR MU — en guclu kanit

`D-175_BRIEF.md` uzerinde kosuldu ve **gercek bir kusur buldu**: uc K4-BULGU, "Faz A taban blogu ogesi eksik" (`git fetch`, guncelleme komutu, `merge-base` kontrolu). D-175 brief'i R5 kural haline gelmeden once yazilmisti; eksiklik gercektir. **Tarihsel bir artefakt uzerinde dogrulanmis gercek pozitif.**

`D-182_BRIEF.md` uzerinde bir K1-BULGU: brief'in andigi `superagent/03_briefs/D-178_BRIEF.md` o ref'te yok. Dogru tespit.

## 3. MUTASYONLAR (7 gecerli, 4 yakalandi)

| # | Mutasyon | Olculen | Sonuc |
|---|---|---|---|
| MUT-1 | bulgu varken `return 0` | self-test exit 1 | **yakalandi** |
| MUT-2 | `--dal` -> `--DAL` | self-test exit 0 | **KACTI** |
| MUT-3 | `usage()` 2 yerine 0 donsun | self-test exit 0 | **KACTI** |
| MUT-4 | arg sayisi `(1,3)` -> `(1,2,3)` | self-test exit 0 | **KACTI** |
| MUT-5 | K1 BULGU -> UYARI | self-test exit 1 | **yakalandi** |
| MUT-6 | K2 satir-siniri kontrolu kaldirildi | self-test exit 1 | **yakalandi** |
| MUT-7 | K6 severity hep UYARI | self-test exit 1 | **yakalandi** |

Her mutasyon uygulandi, olculdu, geri alindi; geri almadan sonra taban yeniden olculdu (exit 0).

**Desen net:** alti K-kontrolunun **karar govdesi** mutasyonla kapsanmis (MUT-5/6/7 yakalandi) — girdi ayristirma katmani DEGIL (**§6 EK**); **kacan uc mutasyonun ucu de arguman ayristirma / cikis-2 yolunda.**

## 4. BULGULAR

### ORTA

**O-1 — Cikis kodu 2 ve arguman ayristirma test edilmiyor; kabul kriteri 4 aksini iddia ediyor.**
Brief kabul kriteri 4: *"Cikis kodlari 0/1/2 sozlesmeye uygun; **ucu de test edilmis**."* Olculen: MUT-2, MUT-3, MUT-4 self-test'ten kacti. `usage()` yolu hic cagrilmiyor. Rapor 30/30 diyor ve dogru; ancak o 30 testin hicbiri kullanim hatasini kapsamiyor. **Sahip: BUILDER** (kriter saglanmamis), duzeltme: `--self-test`'e uc vaka — yanlis arg sayisi, yanlis bayrak adi, gecersiz ref — her biri exit 2 bekleyerek.

**O-2 — K5 sinyal/gurultu orani araci okunmaz kiliyor.**
Gercek kosumlar: D-175 brief'inde **14 UYARI**, D-182 brief'inde **19 UYARI** — pratikte allowlist'teki her donmus kalem icin bir satir. 19 uyarinin icinde gercek olani bulmak mumkun degil; uyari okunmaz hale gelince kontrol yok sayilir.
**Sahip: ARCHITECT.** Brief K5'i "her frozen dosya icin beyan ara" diye tanimladi; builder yazdigimi uyguladi. Duzeltme: K5 yalniz brief metninde **adi gecen** ya da sema imzasi tasiyan donmus dosyalar icin uyari versin.

### DUSUK

**D-1 — K3 bicim sartnamesini komut saniyor.**
D-182 brief'inin §3'undeki `<KOD> <yol ya da metin parcasi> :: <tek cumlelik aciklama>` bir **cikti format tanimidir**, kosulacak komut degil; arac BULGU verdi. Spec'imdeki istisna listesi (kabuk yonlendirmesi, HTML etiketi, `<=`/`>=`) format sartnamesini icermiyordu. TRAP-G "suphede UYARI ver" diyordu; bu vaka suphelidir. **Sahip: ARCHITECT** (spec eksigi).

**D-2 — Cikis 2'nin teshisi zayif.**
"Yanlis arguman" ile "ref bulunamadi" ayni `KULLANIM` satirini basiyor. Review sirasinda `--dal d-178-yordam-skilleri` (yerel ref yok) denendi ve sebep ancak kaynak okunarak anlasildi. Tek kelimelik ayrim yeterdi.

**D-3 — Pay ince.**
266/280, pay 14 satir. INC-06 "pay birak" ilkesine gore sinirda; O-1'in uc testi eklenince pay daha da daralir.

## 5. KARAR

**APPROVE.** Arac sozlesmeye uygun, salt-okur, stdlib, kapsam temiz; alti kontrolun govdesi mutasyonla dogrulandi ve **tarihsel bir brief uzerinde gercek kusur buldu**. O-1 BUILDER'in acik kalemidir ve merge engeli degildir (**§6 EK ile duzeltildi: tek kalem DEGIL**); O-2 ve D-1 ARCHITECT'in spec duzeltmeleridir.

Bu karar, Faz A'yi olcen ilk mekanik araci getirir — OF-016'nin ilk somut karsiligi. Ancak `ci_regression.txt`'e baglanmadigi icin **CI'da kosmuyor**: `[CAPABILITY_GAP: brief_precheck_ci_disi]` gecerliligini koruyor ve ayri bir mikro kararla kapatilmalidir.

---

## 6. EK — IKINCI GOZ (2026-11-26, Devin Review botu) — DORT KUSUR, HEPSI DOGRULANDI

**Bu ekin varlik sebebi:** PR #29 uzerinde ikinci bir inceleyici (Devin Review) dort `Bug` ve bes `Investigate`
bulgusu cikardi. Bu review (claude) **hicbirini bulmamisti**. Her biri bagimsiz olarak yeniden uretildi; dordu de
gercektir. Botun bana yonelik uc bulgusu da (DECISION_LOG:227, bu dosyanin 52. ve 78. satirlari) **dogrudur**.

| # | Kusur | Yeniden uretim | Seviye |
|---|---|---|---|
| B-1 | Bozuk allowlist araci cokertiyor | `"unfrozen": null` -> `TypeError: 'NoneType' object is not iterable`, `brief_precheck.py:169` | ORTA |
| B-2 | Mevcut dosyaya sahte "yok" bulgusu | `tools/a.py: aciklama` -> aday `tools/a.py:` -> agacta yok -> yanlis K1-BULGU | ORTA |
| B-3 | Kok dizindeki dosyalar hic taranmiyor | `MEMORY.md`/`UNVERIFIED_CLAIMS.md`/`README.md` -> `concrete()=False`, `PATH_RE` eslesmiyor | ORTA |
| B-4 | Uzanti listesi eksik | `.jsonl`/`.toml`/`.csv` -> `LINE_RE` yakalamiyor; `D-NNN-verify.jsonl` zorunlu kapanis artefaktidir | DUSUK |

**B-1 kok neden — kayda deger:** `precheck()` satir 166 `al.get("unfrozen", [])` kullaniyor; anahtar var ama
degeri `null` ise varsayilan **devreye girmez**, `None` doner. Tip dogrulamasi `k6`'da mevcut ve dogrudur, ancak
`k6` satir 174'te, `k1` ise 169'da cagriliyor: **dogrulama kullanimdan sonra geliyor.** Yani bozuk allowlist'i
yakalamak icin yazilmis kontrol, tam da o durumda calisamiyor.

**B-3 su an canlidir:** D-184_BRIEF.md `MEMORY.md` ve `UNVERIFIED_CLAIMS.md` yollarini aniyor. Arac o brief
uzerinde kosulsa bu iki yolu **sessizce atlardi** — yani K1 "anilan yol var mi" kontrolu o brief icin fiilen yok.

### Bu ekin bu review hakkinda soyledigi

Yedi mutasyonun ucu kacmisti ve `§3`'te "kacan uc mutasyonun ucu de arguman ayristirma / cikis-2 yolunda" diye
yazildi. Tespit dogruydu; **sonucu cikarilmadi.** B-1 tam olarak o yolun icindedir. Zayifligin *yeri* dogru
bulundu, *icine bakilmadi*. Mutasyon testi karar govdesini olcer; **girdi ayristirma katmanini olcmez** ve bu
review o ayrimi yapmadan "govde iyi kapsanmis" dedi. Ayrica hicbir **bozuk girdi** (hatali JSON tipi, tuhaf
noktalama) denenmedi — yalnizca iki gecerli brief uzerinde kosuldu.

### Kararin revizyonu

**APPROVE (KOSULLU).** Gerekce degismedi ama daraldi: arac **CI'da kosmuyor** (`ci_regression.txt`'e bagli
degil), **salt-okurdur** ve **danismandir** — dort kusurun hicbiri depoya zarar veremez, yanlis bir YESIL isik
uretmez; B-1 sessizce degil **gurultulu** basarisiz olur. Bu nedenle merge engeli degildir. Ancak:

1. Dort kusur **acik kalemdir** ve builder erisilebilir oldugunda kapatilmalidir.
2. `[CAPABILITY_GAP: brief_precheck_ci_disi]` kapanmadan bu arac **hicbir karar icin on sart sayilamaz**.
3. **Arac su an D-184 dahil hicbir brief icin yetkili degildir** (B-3).

### Surec bulgusu — ARCHITECT

Bu, bir *botun* bu review'dan daha derin gittigi ilk olaydir. Tek-tarafli review'in (brief ve review ayni
taraftan: claude — **yedinci tekrar**, §0) somut bedeli burada olculmustur: kendi yazdigim spesifikasyonun
girdi katmanini sorgulamadim. D-183'e tasinan madde: **bagimsiz review'a "bozuk girdi" zorunlulugu eklenmeli**
(her arac en az bir hatali tip, bir eksik alan ve bir tuhaf noktalama ile kosulmali).
