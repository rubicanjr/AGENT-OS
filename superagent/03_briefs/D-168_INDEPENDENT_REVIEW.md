# D-168 BAGIMSIZ REVIEW — ONAY_KAPISI_FAIL_CLOSED

| Alan | Deger |
|---|---|
| Karar | D-168 |
| PR | #18 (`d-168-onay-kapisi-fail-closed`) |
| reviewed_sha | `0fdfa45332169891b5b3c72787dfc03abcc360f9` |
| base | `origin/master` = `be0fc4881499d7b72beaca81076b30e6f33b821f` |
| Reviewer | claude (VERIFIER) |
| Builder | devin |
| Karar | **APPROVE** |
| Bulgular | YUKSEK 0 · ORTA 3 · DUSUK 3 |

---

## 0. ROL NOTU — bagimsizlik sinirinin beyani

**D-168 brief'ini bu review'u yazan taraf (Claude, VERIFIER) yazdi.** Yani
spesifikasyonu yazan taraf, o spesifikasyona gore uretilen kodu denetliyor.
Spesifikasyonun kendisi bagimsiz bir gozle sinanmadi.

Bu, D-167 review'unun O-2 bulgusunun D-168'de tekrar etmesidir. Beyan ediliyor,
kapatilmis sayilmiyor. DECISION_LOG satirinda da yer almalidir.

Somut sonucu bu review'da gorunur hale geldi: **brief'in T-A2 testi hatali
yazilmisti** ve bunu reviewer degil BUILDER buldu (bkz. D-1). Spesifikasyon
yazarinin kendi spesifikasyonundaki kusuru gormesi beklenmemelidir.

**Review kapsami:** diff'teki **8 yolun tamami** okundu. (D-167'de 14 yolun 5'ini
okumadan onaylamistim; o eksigi Devin'in otomatik review'u buldu ve bulgu
dogruydu. Bu sefer kapsam bastan tam tutuldu. Beyan etmek okumanin yerine gecmez.)

---

## 1. Bagimsiz olcum — Devin'in iddialarini tekrarladim

Rapora guvenilmedi; her sayi bu konteynerde yeniden uretildi.

| # | Devin'in iddiasi | Benim olcumum | Sonuc |
|---|---|---|---|
| 1 | `test_approvals.py` 18 -> 31 OK, exit 0 | 31 OK, 0 FAIL, exit 0; master agacinda 18 OK | **DOGRU** |
| 2 | `approvals.py --self-test` 31 OK | 31 OK, exit 0 | **DOGRU** |
| 3 | `agent_loop.py --self-test` 21 OK (degismedi) | 21 OK, exit 0 | **DOGRU** |
| 4 | Mutasyon: eski kod -> 7 FAIL | 7 FAIL (T-A1, T-A1b, T-A2b, T-B1, T-C1, T-C2, T-C2b) | **DOGRU** |
| 5 | Mutasyon y4 (yalniz agent_loop eski) -> 3 FAIL | 3 FAIL, tam ayni testler | **DOGRU** |
| 6 | Mutasyon y5 -> 1, y6 -> 3 | `approvals.py` eski -> 4 FAIL = T-B1 (1) + T-C1/T-C2/T-C2b (3) | **DOGRU** |
| 7 | Brief SHA256 `328c6be249...` | `328c6be2492366bb19bb5d0f1bf47ad9a5c77a1da4871775db18806fe85a0cca` | **DOGRU** |
| 8 | Satirlar 332 / 306 / 156 | 332 / 306 / 156 | **DOGRU** |
| 9 | Dosya SHA256'lari (REPORT bolum 1) | `20d5fc9b...`, `c9da4a2b...`, `03ceaed3...` eslesti | **DOGRU** |
| 10 | Verifier sablonun bayt-esit kopyasi | `D-139`->`D-NNN` / `D-168`->`D-NNN` donusumunden sonra **bayt-esit**, 6824 bayt, 113 satir | **DOGRU** |
| 11 | `FROZEN_VIOLATIONS=0` | 0 | **DOGRU** |
| 12 | Journal degismedi, SHA256 `6d196e4a...` | `6d196e4addbca732bd8f1461f77daec3675d05fece76d5720baefe4e780b4f4c`, testlerden once = sonra | **DOGRU** |
| 13 | T7: yan etki yok | `git status --short` bos, `tools/checkpoint.json` yok, `/tmp/d168_ck_*` 0 adet | **DOGRU** |
| 14 | Verifier limiti 113/115 (pay 2) | 113 satir, allowlist limiti 115 | **DOGRU** |

**On dort iddianin on dordu dogrulandi.** Raporda sayi hatasi bulunmadi.

Olcum ortami: Linux konteyner, Python 3.x, stdlib. `*.ps1` kosulmadi.

---

## 2. Kodun degerlendirmesi

### Y-4 — `tools/agent_loop.py` kara liste -> beyaz liste

```python
-                if gate["status"] in ("BLOCKED", "REJECTED"):
+                if gate["status"] != "PASS":
...
-                    tr.tool(...); continue
+                    tr.tool(...)
+                    if gate["status"] in ("BLOCKED", "REJECTED"): continue
+                    break
```

**Dogru.** PAUSED akisi bu blogun USTUNDE `break` ile kapaniyor, dolayisiyla
beyaz listeye girmiyor; kontrol ettim, PAUSED davranisi degismemis.
ABORTED ve taninmayan her durum artik yurutucuye ulasmiyor. Brief'in
TASARIM 1'i birebir uygulanmis.

### Y-5 — `tools/approvals.py` onbellek sirasi

`tests_status()` artik oturum onbellegi kontrolunden ONCE kosuyor. Kirmizi test
-> onbellekte olsa bile BLOCKED. **Dogru ve brief'e uygun.**

Yan etki: `tests_status` artik onbellekli cagrilarda da kosuyor (onceden
atlaniyordu). Islev saf olcum oldugu icin dogruluk sorunu yok; maliyet farki
olculmedi, ama stdlib-only bir yolda onemsiz.

### Y-6 — `tools/approvals.py` rol filtresi

`if isinstance(d, dict) and m.get("role") == "tool":`

**Dogru.** `touched_files`'in da ayni filtreye girmesi brief'in **acik hukmudur**
(D-168_BRIEF.md:46 — "yalniz role == 'tool' olan mesajlardan tests ve
touched_files okur"). Kapsam kaymasi DEGIL; kontrol ettim.

`evidence` yolu korunmus (T-C4 PASS), `texts` metin toplama degismemis.

---

## 3. ORTA bulgular

### O-1 — Kabul testleri merge sonrasi CI kapsaminda KALMIYOR

Devin bunu REPORT §8.3'te beyan etti; **bagimsiz olarak dogruladim:**

- `scripts/ci_regression.txt`: 13 modul. `approvals` satiri **YOK** (olcum: `grep -c '^approvals'` = 0). `agent_loop` da yok.
- `scripts/ci_verify.sh` (ubuntu): yalniz `ci_regression.txt`'i donuyor (satir 34). `test_approvals.py`'yi **kosmuyor**.
- `scripts/ci_verify.ps1` (windows, satir 66-72): `office_verifier_d<num>.ps1 -DryRun` kosuyor; `$num` **PR'in kararindan** geliyor (`ci_gate.py`'den soruluyor).

Sonuc: D-168 merge edildikten sonra bir sonraki karar geldiginde windows job'u
`office_verifier_d169.ps1`'i kosar ve onun `tests` listesine bakar. **Hicbir CI
adimi `test_approvals.py`'yi kosmaz.**

Yani **uc YUKSEK fail-open bulgusunu koruyan 13 yeni iddia, merge ertesi gun
korumasiz kalir.** D-168'in var olma sebebi bu sinifta bir regresyonun fark
edilmemesiydi.

**Oneri (bu PR'da kapatilabilir, bir satir):** `scripts/ci_regression.txt`'e
`approvals 31` eklensin. Olctum: `python3 tools/approvals.py --self-test` ->
31 OK, exit 0. Gecer.

Ek gozlem: `agent_loop 21` de **ubuntu CI'da guvenle** eklenebilir. Devin'in
`agent_loop`'u verifier `tests` listesinden cikarmasi dogruydu (verifier gercek
masaustunde kosulunca `tools/checkpoint.json`'i siler), **ama bu ubuntu CI icin
gecerli degil** — orada calisma agaci zaten gecici. Iki yurutme baglami farkli;
biri icin dogru olan karar otekini baglamaz.

Bu neden YUKSEK degil: kod dogru ve su an olculmus durumda. Bulgu gelecekteki
regresyon korumasiyla ilgili. YUKSEK verip merge'i blokrsak, uc fail-open hata
master'da daha uzun kalir — bu daha kotu sonuc.

### O-2 — ABORTED'da `row["ok"]` True kaliyor

Devin REPORT §8.4'te beyan etti; dogruladim: `tools/agent_loop.py:214`
`row = {"rep": rep, "ok": not err, ...}` ve `err` yalniz `exec_fn` basarisizliginda
(satir 188) atanir. Kapi plani durdurdugunda `err` None kalir -> `ok=True`.

Yani **yurutme katmani artik fail-closed, ama sonuc sinyali degil.** `row["ok"]`
okuyan bir tuketici, iptal edilmis bir kosumu basarili sayar. Durum bilgisi
yalnizca `row["output"]` JSON metninde ve trace'te.

Regresyon DEGIL: BLOCKED/REJECTED icin master'da da `ok=True` idi; D-168 ayni
davranisi ABORTED'a genisletti. Brief `err` atamasini tanimlamiyor, Devin
uydurmamis — dogru davranis.

ONAY_KAPISI_FAIL_CLOSED adli bir kararda sonuc sinyalinin fail-open kalmasi
kayda degor. Ayri karar onerilir.

### O-3 — `ci_gate.py --event local` yanlis hedefte PASS yazabiliyor (D-168 KAPSAMI DISI)

Bu bulguyu bu review sirasinda kendi hatam uzerinden buldum.

`scripts/ci_gate.py:488`: `event, base, head, branch = "local", base or "origin/master", head or "HEAD", branch or current_branch(root)`

`--event local` ile `--base/--head` verilip `--branch` verilmezse kapi karar
ID'sini **checked-out daldan** okur. Yanlis ref'lere yoneltildiginde hata
VERMEZ:

- Denemem 1: iki `git fetch` ust uste; ikincisi `FETCH_HEAD`'i ezdi. Kapi master'i master'la karsilastirdi, `n=0` degisen dosya, **`CI_GATE PASS`** yazdi.
- Denemem 2: ref'i `origin/d-168` diye kisalttim. Dal adi `d-NNN-ad` desenine uymadi -> docs-only moda dustu -> 6 sahte ihlal uretti.
- Denemem 3: `--branch` verilince dogru sonuc geldi.

**Fail-closed bir kapinin, yanlis girdiyle PASS uretebilmesi B-ailesidir**
(olculemeyen durumda yesil verme). D-167'nin kapatmaya calistigi sinif tam budur.

Oneriler (ayri karar): (a) `--event local`'de `--base`/`--head` verilip `--branch`
verilmemisse kapi exit 2 ile REDDETSIN, sessizce tahmin etmesin; (b) degisen
dosya sayisi 0 ise PASS yerine "olculecek sey yok" uyarisi + exit 2;
(c) yerel kosum icin tek mesru giris noktasi D-167'nin `review_precheck.py`'si
olsun. Ben onu atlayip ham kapiyi elle cagirarak bu tuzaga dustum.

---

## 4. DUSUK bulgular

### D-1 — Brief'in T-A2 testi hatali; BUILDER buldu

REPORT §8.1: brief'in T-A2'si (onaylayici `FUTURE_STATE` dondurur) beyaz listeyi
KANITLAMIYOR, cunku `approvals._verdict` taninmayan onaylayici degerini
`TimedOut` -> `PAUSED` yapiyor ve arac ESKI kodda da kosmuyor.

Devin bunu olcerek gosterdi ve kapinin kendisinin taninmayan durum dondurdugu
T-A2b'yi ekledi. Mutasyon olcumumde T-A2b eski kodda FAIL veriyor — yani **yeni
test gercekten beyaz listeyi kanitliyor, brief'in testi kanitlamiyordu.**

Duzeltme dogru. **Hata brief yazarinindir (bu review'u yazan taraf).** §0'daki
bagimsizlik sorununun somut kaniti.

### D-2 — `gate["reason"]` -> `gate.get("reason")` sapmasi

Brief `gate["reason"]` yaziyordu. Devin `.get()` kullandi: taninmayan bir durumda
`reason` alani olmayabilir; `KeyError` araci yine kosturmazdi ama kosumu istisna
ile bitirirdi. **Savunmaci ve dogru.** Beyan edilmis (REPORT §2).

### D-3 — `ci_regression.txt` gerekcesi dogru ama sonucu beyan ediliyor

Brief "yalniz approvals asgari OK sayisi artarsa" diyordu; dosyada `approvals`
satiri olmadigi icin kosul saglanmadi ve dosya DONMUS birakildi. Karar dogru —
tanimsiz bir islemi uydurmaktansa durmak. Ama sonucu O-1'dir.

---

## 5. Kapi durumu ve merge sirasi

PR #18 head `0fdfa453` icin CI: **ubuntu PASS, windows PASS, gate FAIL.**

Kapiyi yerelde kostum (`--branch` ile, dogru ref'lerle). Uc FAIL:

```
[FAIL] dal guncel: base ucu head'in atasi (be0fc4881499)
[FAIL] head DECISION_LOG'da D-168 satiri var
[FAIL] bagimsiz review kaydi var: qa_reports/D-168-review.json
```

Geri kalan her kontrol yesil: `frozen_src_m=0`, allowlist gecerli (`decision=D-168`),
verifier `-DryRun`/`-BaseRef` destekliyor, D-168 base'de kapanmamis, korunan yol
(`tools/approvals.py`) dogru tespit edilmis.

**Kapi Devin bir sey yanlis yaptigi icin degil, kapanis adimlari eksik oldugu
icin kirmizi.** Tasarlandigi gibi calisiyor.

### Sira (onemli)

1. Bu review raporu + `D-168-review.json` kullanici tarafindan commit'lenir
2. `master` PR #18'e **MERGE edilir** (`--no-edit`)
3. DECISION_LOG satiri eklenir
4. CI yesil -> kullanici merge eder

**2. adim REBASE OLMAMALIDIR.** Rebase `0fdfa453`'u gecmisten siler; kapinin
`reviewed_sha ... head'in atasi` kontrolu kirilir ve bu review kaydi gecersiz olur.

Merge sonrasi delta review GEREKMEZ: `ci_gate.py:243` base ilerlemesinden gelen
farki aciken eliyor (`blob(since,p)==blob(mb,p) and blob(head,p)==blob(base,p)`).
D-160 ve D-168'in dosya kesisimi yok; kontrol ettim.

---

## 6. Olculmeyenler

- `*.ps1` dosyalari kosulmadi (bu ortamda PowerShell yok). `office_verifier_d168.ps1` yalniz bayt-esitlik olarak dogrulandi.
- Gercek masaustunde hicbir sey kosulmadi.
- Canli arac cagrisi akisi olculmedi; tum olcumler sahte yurutucu ile (Devin'in `[CAPABILITY_GAP: canli_arac_cagrisi_olculmedi]` beyani gecerli).
- CI log'lari satir satir okunmadi; job sonuclari (`check-runs` API) okundu.
- `D-168_REPORT.md`'nin 295 satiri okundu; icindeki `repro.py` ciktilari tekrar uretilmedi (mutasyon olcumu bagimsiz olarak tekrarlandi, bu yeterli sayildi).
- Rol taklidi (`role=tool` uretebilen bilesen) sinanmadi — Devin'in `[CAPABILITY_GAP: rol_taklidi]` beyani gecerli.

---

## 7. Karar

**APPROVE** — YUKSEK bulgu 0.

Uc YUKSEK fail-open bulgusu (Y-4, Y-5, Y-6) dogru sekilde kapatilmis, mutasyon
olcumuyle kanitlanmis, donmus disiplini korunmus, raporun on dort sayisal
iddiasinin on dordu dogrulanmis.

**Merge oncesi guclu oneri:** O-1 bu PR'da kapatilsin — `scripts/ci_regression.txt`'e
`approvals 31` eklensin (tek satir, olctum, gecer). Aksi halde bu kararin koruma
testleri merge ertesi gun kapsamsiz kalir.

O-2 ve O-3 icin ayri karar acilmali.

---

# 8. DELTA REVIEW — 2026-11-24, yeni head

| Alan | Deger |
|---|---|
| Onceki inceleme | `0fdfa45332169891b5b3c72787dfc03abcc360f9` |
| **Yeni reviewed_sha** | **`92557263cabd26f5db1f02597de367f226fbbf1b`** |
| base | `origin/master` = `be0fc4881499d7b72beaca81076b30e6f33b821f` |
| Delta karari | **APPROVE** (yeni YUKSEK yok; 1 yeni ORTA) |

Kapi `0fdfa453` sonrasi kapanis yolu olmayan iki degisiklik sayip DELTA REVIEW
istedi. Dogru istedi. Olculen iki yol:

```
review'dan sonra degisen (kapanis yolu degil): scripts/ci_regression.txt
review'dan sonra degisen (kapanis yolu degil): superagent/03_briefs/D-168_allowlist.json
```

Ayrica `0fdfa453..92557263` arasinda **baska hicbir kod degisikligi yok**
(olcum: `git diff --name-only -- tools/ scripts/*.py scripts/*.ps1` -> yalniz
master merge'inden gelen `office_verifier_d160.ps1`).

## 8.1 Delta 1 — `scripts/ci_regression.txt`

Degisiklik: sona **tek satir** `approvals 31`. Mevcut 13 satir aynen duruyor.

Bu benim O-1 onerimdi. Bagimsiz olarak isleyip islemedigini olctum:

`ci_verify.sh` kosulu (satir 31): `rc == 0 VE ok >= min`.

| Agac | exit | OK | `>= 31` | CI |
|---|---|---|---|---|
| Bu dal | 0 | **31** | evet | **yesil** |
| Eski kod + yeni testler | **1** | 24 | hayir | **kirmizi** |
| master'in eski test dosyasi | 0 | **18** | hayir | **kirmizi** |

Ucuncu satir kritik: test dosyasi eski haline donduruluse `exit=0` olmasina
ragmen **iddia sayisi dustugu icin** CI kirmizi veriyor. O-1'in istedigi koruma
tam olarak budur ve calisiyor.

Pay 0 (asgari 31 = olculen 31): bu bir **taban** oldugu icin dogru. Pay birakmak
test silinmesini tolere etmek olurdu. INC-06'nin "pay birak" kurali tavanlar
icindir, tabanlar icin degil.

Ek kazanim: `ci_regression.txt` korunan yol. Bundan sonra bu dosyaya her dokunus
bagimsiz review gerektirecek. Regresyon tabani kendisi de korunmus oldu.

**Delta 1 kararı: ONAY.**

## 8.2 Delta 2 — `superagent/03_briefs/D-168_allowlist.json`

Degisiklik: `scripts/ci_regression.txt` `frozen` -> `unfrozen` + `unfreeze_scope`
kaydi; `frozen_note` ve `tests_note` guncellendi.

Okudum. `unfreeze_scope` kaydi kapsami dogru daraltiyor:

> "YALNIZ ekleme: sona tek satir 'approvals 31' (kullanici onayi 2026-11-24...).
> Mevcut 13 satir DEGISMEZ; hicbir asgari dusmez."

Ve `frozen` listesindeki genel kural buna gore duzeltilmis:
`"scripts/** (yalniz office_verifier_d168.ps1 ve ci_regression.txt'e eklenen tek satir haric)"`.

Olcum dogruladi: 13 satirin hicbiri degismedi, hicbir asgari dusmedi,
`FROZEN_VIOLATIONS=0`.

`tests_note`'un duzeltilmesi de dogru: onceki metin "ubuntu job'u approvals
self-test'ini KOSMAZ" diyordu; artik kosuyor ve metin bunu yansitiyor. Eski
metin birakilsaydi allowlist gercegi yanlis anlatacakti.

**Delta 2 kararı: ONAY.**

## 8.3 YENI ORTA BULGU — O-4: O-1 onerim CI'a bir flake yuzeyi acti

`approvals 31` satiri, `tools/approvals.py --self-test`'i ubuntu job'una soktu.
O self-test `tools/test_approvals.py`'yi kosuyor ve o dosyada **sureye bagli**
bir iddia var:

```
tools/test_approvals.py:131
("Test5 paralel read_only ~tek sure", len(rp) == 3 and all(...) and par < 0.5)
```

`_slow` 0.2 sn uyuyor, uc cagri paralel kosuyor, duvar saati **0.5 sn'den kisa
olmali.** Yuklu bir CI makinesinde bu esik kod hatasi OLMADAN asilabilir.

Bu iddia D-168'den ONCE yazilmisti ve D-168 onu degistirmedi. Ama **D-168'den
once `approvals` ci_regression.txt'te olmadigi icin bu flake CI'a hic
dokunmuyordu.** Benim O-1 onerim onu CI yoluna soktu.

Niye onemli: AGENTS.md §1b'de "CI 3 denemede yesile donmuyor" bir **DURMA
KOSULU**. Sureye bagli bir test, kod hatasi olmadan bu durma kosulunu
tetikleyebilir — yani fail-closed bir sistemde yanlis pozitif duruslar uretir.

Devin'in karari dogru: esigi degistirmek mevcut bir testi gevsetmek olur ve
D-168'in brief kapsami disidir. **Uygulanmamasi dogru. Ayri karar gerekir.**

Oneri (ayri karar): Test5'i duvar saati esigi yerine **sira-bagimsiz** bir
olcumle degistirmek (or. paralel sure < sirali surenin yarisi + tolerans), ya da
sureye bagli iki testi (Test5/Test6) CI regresyon kapsaminin disinda tutacak bir
isaret eklemek. Test6 (`seq >= 0.55`) ters yonde oldugu icin yuk altinda
guvenli; yalniz Test5 riskli.

Not: Bu flake'i **yeniden uretmedim.** Sureye bagli bir testi tek kosumda
dogrulamak ya da curutmek guvenilir degil; iddia kod okumasina dayaniyor
(`:131`, `par < 0.5`, `_slow` 0.2 sn).

## 8.4 Kendi hatamin duzeltmesi

Devin'in dürüstlük notu hakli ve bana da bakiyor:

1. **`D-168_REPORT.md` §4'te `T-C4` satiri iki kez yapistirilmis.** O listeyi
   okudum ve yakalamadim.
2. Raporun mutasyon **yontem tarifi** hataliydi ("uc agac da master"); gercekte
   test dosyasi yeniydi.

Bolum 1'de "14 iddianin 14'u dogru" yazdim. **Duzeltme: SAYILARI dogruladim,
raporun yontem ANLATIMINI degil.** Kendi mutasyon olcumumu kendi yontemimle
kurdugum icin sayilar yine tuttu — bu sans degil, bagimsiz olcumun tam olarak
isine yaradigi yer. Ama raporun metnindeki iki hatayi gormem gerekirdi.

Her ikisini de Devin kendisi buldu ve beyan etti. **Iki turdur (D-167, D-168)
brief/review tarafindaki hatayi BUILDER buluyor.** §0'daki bagimsizlik
sorununun ucuncu kaniti.

## 8.5 Delta sonrasi kapi durumu

Yeni head `92557263` icin CI: **ubuntu PASS** (`selftest:approvals exit=0,
OK=31, asgari=31`, modul sayisi 14), **windows PASS** (`DRYRUN D-168
verdict=PASS checks=5`), **gate FAIL** — kalan iki eksik kapanis adimi
(DECISION_LOG satiri + review kaydi), ikisi de kullanicinin.

`dal guncel` kontrolu **kapandi** (merge, rebase degil; `0fdfa453` hala head'in
atasi — olctum).

## 8.6 Delta karari

**APPROVE.** Iki delta da dar, olculdu, allowlist disiplini korundu, yeni
YUKSEK bulgu yok. Toplam: YUKSEK 0 / ORTA 4 / DUSUK 3.

O-4 merge'i bloklamaz (mevcut bir testin ortaya cikan yan etkisi, yeni hata
degil) ama **ayri karara girmelidir** — O-2 ve O-3 ile ayni pakete uygun.
