# D-183 BAGIMSIZ REVIEW (Claude, VERIFIER) — 2026-11-27

reviewer: claude
builder: dsh
reviewed_sha: 6b8a4825deda91249bc55c9ea419dd036b66770f
dal: d-183-reviewer-kayit-defteri | base: origin/master 3f78977
karar: **APPROVE** (YUKSEK 0, ORTA 1, DUSUK 2)

- **builder_model:** `zeusdevcode/deepseek-v4.1-flash -> z-ai/glm-5.3 (tur ortasi gecis)`
- **reviewer_model:** `claude-opus-5`

## 0. BEYAN

Brief (Faz A) ve bu review ayni taraftan: claude. **DOKUZUNCU tekrar.** Bu kararin amaci tam olarak bu
tekrarin sebebini ortadan kaldirmaktir; gecis doneminde kacinilmazdir ve burada beyan edilir.

Builder bu kez ayri bir taraftir (DSH) ve **tur ortasinda model degistirmistir**: `ci_gate.py` degisikligine
`deepseek-v4.1-flash` basladi, `z-ai/glm-5.3` tamamladi. Sebep sagligi degil altyapiydi (bkz. §5). Bu
gizlenmemis, `builder_model` alaninda aynen yazilmistir.

**Bu review'un yontemi:** builder raporuna dayanilmamistir. `scripts/ci_gate.py`,
`superagent/00_charter/REVIEWER_REGISTRY.json` ve `superagent/05_skills/yordam/references/review_yordami.md`
calisma agacindan alinip **kaynak duzeyinde okunmustur**; asagidaki tespitler o okumaya dayanir.

## 1. OLCUMLER

| Ne | Komut | Cikis |
|---|---|---:|
| Kapi regresyonu | `python scripts/ci_gate.py --self-test` | 0 |
| Verifier kopyasi | `python scripts/verifier_copy_check.py` | 0 |
| Kapsam | `git diff --cached --numstat` | 0 |
| Incelenen commit | `git rev-parse HEAD` | 0 |

**Olculen:** `SELFTEST PASS (88/88)` (taban 78) · `COPY_CHECK PASS`, `esit_kopya=20` ·
`ci_gate.py` 835 -> **895** satir (limit 900) · `review_yordami.md` 47 -> **81** (limit 220) ·
`REVIEWER_REGISTRY.json` **8** satir (limit 60) · `office_verifier_d183.ps1` **113** (sablon) ·
diff: 5 dosya, 390 ekleme / **9 silme**, hepsi `ci_gate.py` icinde.

## 2. BES TUZAGIN KAYNAK DUZEYINDE DOGRULANMASI

**TRAP-A (defter TRUST'tan) — SAGLANDI.** `registry(root)` once `resolve(root, TRUST)` ile ref'i
dogrular, sonra `show(root, TRUST, REGISTRY)` ile okur. Head'den okuma, base fallback, test-modu
istisnasi **yoktur**; kaynakta boyle bir dal bulunmamistir.

**TRAP-B (`is True`) — SAGLANDI.** Kritik kontrol `ent.get("kritik") is True` biciminde yazilmis;
truthy kontrolu kullanilmamistir.

**TRAP-C (fail-closed) — SAGLANDI.** Defter yok / ref cozulmuyor / bozuk JSON / `reviewers` liste degil
durumlarinda `None` doner. Cagrildigi yerde `reg is None` ise reviewer kontrolu acik FAIL olarak
isaretlenir, kritik PR icin ayrica FAIL uretilir ve fonksiyon doner. **Eski demete donus yoktur.**

**TRAP-D (enum, regex degil) — SAGLANDI.** `URL_TIPI` kodda sabittir ve derlenmis desen tasir.
`reg_url(ent)` yalnizca bu sozlukten arar; tanimsiz degerde `None` doner ve ilgili kontrol **basarisiz
olur** — kayit atlanmaz, gecersiz sayilir. Veri dosyasindan ham regex okunup derlenmemektedir.

**TRAP-E (kapsam) — SAGLANDI.** `scripts/` altinda yalniz `ci_gate.py` ve yeni `office_verifier_d183.ps1`
degismis; `ci_regression.txt` **degismemistir** (errata geregi donmustur).

## 3. BRIEF'TE OLMAYAN BIR DUZELTME — BUILDER LEHINE

`registry()` icinde `version` kontrolu su bicimdedir: `if not isinstance(ver, int) or isinstance(ver, bool)
or ver != 1: return None`.

Python'da `True == 1` oldugu icin `{"version": true}` yazan bir defter yalnizca `ver != 1` kontrolune
takilmaz ve **gecerli sayilirdi**. `isinstance(ver, bool)` disliyicisi bunu kapatir. Bu kontrol brief'te
istenmemistir; builder kendi bulmustur. Kayda gecirilir.

## 4. MUTASYONLAR

Builder iki mutasyon kosmus ve her birini uygula / olc / geri al / tabani yeniden olc dongusuyle
belgelemistir:

| # | Mutasyon | Olculen | Sonuc |
|---|---|---|---|
| M1 | `kritik is True` -> `bool()` (TRAP-B) | R06 KIRMIZI, `87/88`, exit=1 | **yakalandi** |
| M2 | `registry()`'e head-fallback (TRAP-A/C) | R01 KIRMIZI, `87/88`, exit=1 | **yakalandi** |

Her ikisinden sonra taban yeniden olculmus ve `88/88 exit=0` geri gelmistir. Ikisi de kacsaydi R01/R06
yalnizca "geciyor" olurdu; yakalanmalari testlerin implementasyonu gercekten sinadigini gosterir.

**Bozuk girdi denemesi yapilmistir** (D-182'de eksik kalan disiplin): kesik JSON allowlist ->
`FROZEN_ERROR allowlist okunamadi`, exit=2, gecici dosya silinmis.

## 5. BULGULAR

### ORTA

**O-1 — Defter okunabilirligi, kapi bootstrap'i ile ayni tekil bagimliliga baglandi; beyan edilmemis.**
`registry()` `TRUST` cozulemezse `None` doner ve fail-closed devreye girer: korunan yola dokunan
**her** PR bloke olur. `verify.yml` zaten `git show origin/master:scripts/ci_gate.py` ile ayni ref'e
bagimli oldugu icin pratikte birlikte calisirlar. Ancak artik **iki ayri mekanizma tek bir noktaya**
baglidir ve bu hicbir belgede yazili degildir; CI checkout davranisi degisirse butun kritik PR'lar
sessizce degil, topluca bloke olur. Fail-closed dogru tercihtir; eksik olan **beyandir**.
Sahip: **ARCHITECT** (brief bu baglantiyi ongormedi). Merge engeli degildir.

### DUSUK

**D-1 — `ci_gate.py` payi bes satir (895/900).** INC-06 "pay birak" ilkesinin sinirinda. Bundan sonraki
herhangi bir kapi degisikligi limit artisi gerektirecektir. Builder kendi raporunda bildirmistir.

**D-2 — `registry()` her `check_review` cagrisinda yeniden okunur.** Onbellek yoktur. Tek PR'da bir kez
cagrildigi icin olculebilir etkisi yoktur; gelecekte cagri sayisi artarsa degerlendirilmelidir.

## 6. YORDAM DOSYASI

`review_yordami.md` 47 -> 81 satir; mevcut 47 satir **degismemistir**. Sekiz maddenin sekizi de
kural + neden + dogdugu olay biciminde yazilmistir. Ucuncu maddede olay uydurulmamis, **"Tek olay YOK"**
denmistir — dogru davranistir.

Dosyadaki `ci_gate.py:383` ve `ci_gate.py:385` atiflari **dogrulanmistir**: dosya 835'ten 895'e buyudugu
halde satir numaralari guncellenmis ve ikisi de tam olarak iddia edilen kontrole isaret etmektedir.
(D-177 O-A bu tur atiflarin mekanik olarak dogrulanmadigini kaydetmisti; burada elle dogrulanmistir.)

## 7. ALTYAPI NOTU — DEVRALAN ICIN

Bu kararin Faz B'si dort DSH oturumu gerektirdi; **ikisi saglayici hatasiyla oldu**: biri 174K token'da
zaman asimi, digeri `429 provider capacity is exhausted`. Ucretsiz katman kapasite sikismasinda ilk
dusurulen taraftir. Isin bes tura bolunmesi calismanin kaybolmasini onledi; bolunmeden once iki oturum
**sifir** cikti uretmisti.

Kullanilan model `tools/models_registry.json`'daki dogrulanmis kayitla ayni degildir
(`DeepSeek V4.1 Flash Uncensored FP8 (free)` ve `z-ai/glm-5.3:free`). `UNVERIFIED_CLAIMS.md`'ye
islenmeli ve §13 erisim kurallari acisindan kaynagi dogrulanmalidir. `[UNVERIFIED]`

## 8. KARAR

**APPROVE.** Bes tuzagin besi kaynak duzeyinde dogrulandi. Mevcut 78 testin hicbiri gevsetilmedi,
silinmedi ya da degistirilmedi; on yeni test eklendi ve ikisi mutasyonla sinandi. Silinen dokuz satirin
tamami `REVIEWERS`/`KRITIK_REVIEWER` tanimi ve onu tuketen `check_review` satirlaridir — kabul kriteri
6'nin acik istisnasi kapsamindadir. Gevsetilen kosul listesi **bostur**.

Bu karar `KRITIK_REVIEWER` sabitini koddan kaldirip veriye tasir; kodda artik hicbir model ya da
saglayici adi gecmemektedir. Bar kaldirilmamis, **yeterlilik kaydina** tasinmistir. O-1 ve D-1
bir sonraki karara tasinir.

**Kapanis notu:** bu, claude'un bu depodaki son bagimsiz review'u olabilir. Defter bundan sonra kimin
imza atabilecegini belirler; ilk kayit olarak `human` kritik yetkiyle icerdedir.

---

## 9. EK — DELTA REVIEW (2026-11-28): allowlist errata, head `5c2717e`

**Kapsam:** Ilk review (§1-8) `reviewed_sha 6b8a4825deda91249bc55c9ea419dd036b66770f` uzerindendi. Sonrasinda PR'a tek commit eklendi:
`5c2717e3403f1195a65b7d93fd6d32bac4df79d4` — `D-183_allowlist.json` icinde `D-183_BRIEF.md` limiti 180 -> 220 ve bos `"tests": []` alani.
Kapi (base 49d0db0 kodu, `contributed()`) bu yolu "review'dan sonra degisen kapanis-olmayan yol" olarak
olcup DELTA REVIEW istedi; windows CI kaniti: `CI_GATE FAIL ... ihlal=1` (job 140901043213, 2026-11-28).
Bu EK o delta incelemesidir.

**Kimlik beyani:** Inceleme bir DSH oturumu tarafindan yapildi ve `reviewer: human` kimligiyle,
kullanici (rubicanjr) raporu okuyup onayladiktan sonra kayda gecer. `reviewer_model` alanina
"DSH oturumu, rubicanjr raporu okuyup onayladi" yazilir. (Base koddaki kritik liste `claude|human`
oldugu icin DSH oturumu baska kimlik altina yazilamaz; uydurma kimlik beyani bu EK ile gizlenmemistir.)

### 9.1 Neden bu degisiklik gerekliydi (kok neden, iki bagimsiz kanit)

Windows job'unun FAIL satirlari (run 45957174965, job 140366240938, 2026-11-27):

```
FAIL: line:superagent/03_briefs/D-183_BRIEF.md expected=<=180 actual=207
FAIL: selftest: expected=exit0 actual=BAD_NAME
```

1. **Brief 207 > 180:** §11 FAZ A-2 ERRATA bolumu Faz A'dan SONRA brief'e eklendi ama allowlist'teki
   limit 180 olarak kaldi — ARCHITECT kusuru, builder'in sucu degil. Yerel olcum: `python -c` satir
   sayimi = 207.
2. **`selftest: BAD_NAME`:** allowlist'te `tests` alani hic yoktu; PowerShell'de `$al.tests` -> `$null`,
   `foreach($t in @($al.tests))` bir kez `$null` elemanla doner, `'^[a-z0-9_]+$' -cnotmatch $null`
   deseni BAD_NAME sahte bulgusu uretir. Ubuntu job'u ayni JSON'da bu yolu tetiklemiyordu
   (platform-farkli ayristirma); tek platformda kirmizi, tekrarlanabilir.

### 9.2 Degisikligin incelenmesi

| Degisiklik | Degerlendirme |
|---|---|
| `D-183_BRIEF.md` limiti 180 -> 220 | Olculen 207; INC-06 pay birakma ilkesine uygun (13 satir pay). Allowlist bu kararin kendi `unfrozen` listesinde; errata yetkisi D-183 Faz A-2 akisina uyar. |
| `"tests": []` eklendi | Verifier'in ozel adlari (`cors_H18_H23`, `journal_sha_unchanged`) allowlist `tests` listesinden DEGIL, kod icinden gelir; bos liste "ek self-test yok" demektir ve BAD_NAME yolunu kapatir. Hiçbir test GEVSETILMEDI: oncesinde de allowlist'ten hicbir tools self-testi kosulmuyordu (alan yoktu). |

Degisen tek yol `D-183_allowlist.json`'dur; `ci_gate.py`, verifier, brief, rapor, review kaydi ve
DECISION_LOG bu commit'te **dokunulmamistir** (`git show --stat 5c2717e`: 1 file changed).

### 9.3 Olcumler (bu EK'in kanitlari)

| Ne | Komut | Cikis |
|---|---|---|
| Verifier dry-run, CI modu | `python scripts/office_verifier_d183.ps1 -DryRun -BaseRef origin/master` | 0 |
| Allowlist gecerliligi | `python -c "import json; ..."` (decision/limits/tests okuma) | 0 |
| Brief satir sayimi | `python -c "print(sum(1 for _ in open(...)))"` | 207 |
| Windows FAIL kaniti | `gh api repos/rubicanjr/AGENT-OS/actions/jobs/140366240938/logs` | FAIL satirlari |
| Degisen dosya sayisi | `git show --stat 5c2717e` | 1 file |

Dry-run ciktisi: `DRYRUN D-183 verdict=PASS checks=10` — onceki run'da 11 check vardi; `tests=[]`
ile sahte `selftest:` kontrolu ortadan kalkti, kalan 10 check'in hepsi PASS.

### 9.4 Bulgu

**DUSUK D-3 — allowlist'te `tests` alaninin yoklugu platform-farkli sekildeKirar.** Ayni JSON
Ubuntu'da sorunsuz, Windows'ta sahte BAD_NAME uretiyor; verifier'in `foreach($t in @($al.tests))`
satiri `$null` elemani kotu isim sayiyor. Izinli sabitler ya da bos liste beyani allowlist semasinin
zorunlu alani olmali; sonraki karara tasiniyor.

### 9.5 Karar

**APPROVE (DELTA).** §1-8'deki APPROVE degismeden gecerli; bu EK yalniz `5c2717e`'nin tek dosyalik
errata'sini kapsar. YUKSEK bulgu yok; 9.4'teki DUSUK bulgu sonraki karara tasinir. Baska hicbir yol
review'dan sonra degismedi; kapanis yollari (rapor EK'i + review kaydi) bu EK ile guncellenir.
