# D-182 BAGIMSIZ REVIEW (Claude, VERIFIER) — 2026-11-26

reviewer: claude
builder: devin
reviewed_sha: cb405bb7c56a3f28fa3a74c34caaf5c15648de1d
dal: d-182-brief-on-kontrolu | base: origin/master 46d5a38
karar: **APPROVE** (YUKSEK 0, ORTA 2, DUSUK 3)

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

**Desen net:** alti K-kontrolunun govdesi iyi kapsanmis (MUT-5/6/7 yakalandi); **kacan uc mutasyonun ucu de arguman ayristirma / cikis-2 yolunda.**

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

**APPROVE.** Arac sozlesmeye uygun, salt-okur, stdlib, kapsam temiz; alti kontrolun govdesi mutasyonla dogrulandi ve **tarihsel bir brief uzerinde gercek kusur buldu**. O-1 BUILDER'in kapatmasi gereken tek acik kalemdir ve merge engeli degildir; O-2 ve D-1 ARCHITECT'in spec duzeltmeleridir.

Bu karar, Faz A'yi olcen ilk mekanik araci getirir — OF-016'nin ilk somut karsiligi. Ancak `ci_regression.txt`'e baglanmadigi icin **CI'da kosmuyor**: `[CAPABILITY_GAP: brief_precheck_ci_disi]` gecerliligini koruyor ve ayri bir mikro kararla kapatilmalidir.
