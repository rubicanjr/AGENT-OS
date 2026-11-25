# D-175 BAGIMSIZ REVIEW — REVIEW_KANIT (review kaydina kanit ve model kimligi)

- **Karar:** D-175 · **Reviewer:** `claude` (`claude-opus-5`) · **Builder:** `devin` (`devin/swe-2.1`)
- **Incelenen SHA:** `047f25a2023332774af79234a1aaea184c9f6289`
- **Taban:** `master @ 9f0ceee9b636076ff2f96c3e6abac38942d353b9` (`merge-base --is-ancestor` = EVET)
- **PR:** #25 · **CI run:** 45665619115 · **Tarih:** 2026-11-25
- **Karar:** **APPROVE** — yuksek 0, orta 3, dusuk 3

Her sayi bagimsiz calisma agacinda (`git worktree`, detached `047f25a`) yeniden olculdu. Olculmeyenler §6'da.

---

## 1. Durma kosullari / TRAP'ler

| Kosul | Olcum | Sonuc |
|---|---|---|
| TRAP-A `REVIEWERS` / `KRITIK_REVIEWER` degisti mi | diff'te **yok**; sabitler satir 29-31'de degismemis | UYULDU |
| TRAP-B `emit_record` / `VFIELDS` / VERIFY_RECORD | diff'te **yok** | UYULDU |
| TRAP-C 68 self-test korunuyor mu | **78/78** (68 + T1..T10). Silinen test **0** | UYULDU |
| TRAP-D donmus yollar | `AGENTS.md`, `.gitattributes`, `tools/**`, `ci_verify.*`, `ci_regression.txt`, `REVIEW.md`, `ROLE_SEPARATION.md` -> diff'te **hicbiri yok** | UYULDU |
| TRAP-E `DECISION_LOG` Faz B'de | diff'te **yok** (G18 guvenli) | UYULDU |

**Silinen satirlarin tamami (6) tek tek incelendi** ve hicbiri bir kontrol degildir:
2'si `ci_gate.py` fikstur satiri (`body`, `rec`), 2'si `review_precheck.py` fikstur satiri,
2'si sablonun satir 42-43'u (yerine genisletilmisleri kondu). **Gevsetilen kontrol yok.**

## 2. Bagimsiz olcumler

| Olcum | BUILDER beyani | Benim olcumum | Uyum |
|---|---|---|---|
| `python3 scripts/ci_gate.py --self-test` | 77/77 | **SELFTEST PASS (78/78)** | sayi **bayat**, bkz D-1 |
| `python3 scripts/review_precheck.py --self-test` | 20/20 | **SELFTEST PASS (20/20)** | EVET |
| `ci_gate.py` satir | 828 | **835** | **bayat**, bkz D-1 |
| `review_precheck.py` satir | 222/240 pay 18 | **222/240 pay 18** | EVET |
| `REVIEW_BRIEF_TEMPLATE.md` satir | 45/60 | **45/60 pay 15** | EVET |
| `office_verifier_d175.ps1` | 113/115 | **113/115 pay 2** | EVET |
| `python3 scripts/verifier_copy_check.py` | PASS | **COPY_CHECK PASS** | EVET |
| Degisen dosya | 8 | **8 (547 ekleme, 6 silme)** | EVET |

## 3. Bagimsiz mutasyon testleri — **6/6 YAKALANDI**

Her mutasyon kaynaga uygulandi (kalip sayisi 1 olarak dogrulandi), self-test kosuldu, dosya geri yuklendi.

| # | Mutasyon | Olculen |
|---|---|---|
| M1 | `mok = lambda v: True` (K1 etkisiz) | T1 + T2 FAIL (76/78) — **YAKALANDI** |
| M2 | K2 kosulu -> `True` (model raporda aranmasin) | T3 + T10 FAIL (76/78) — **YAKALANDI** |
| M3 | `len(kn) >= 3` -> `>= 1` | T5 FAIL (77/78) — **YAKALANDI** |
| M4 | `and not isinstance(e.get("exit"), bool)` silindi | T7 FAIL (77/78) — **YAKALANDI** |
| M5 | K4 kosulu -> `True` (komut raporda aranmasin) | T8 FAIL (77/78) — **YAKALANDI** |
| M6 | **REGRESYON**: eski `yuksek == 0` kontrolu -> `True` | G15 + G68 FAIL (76/78) — **YAKALANDI** |

**Bu, uc kararda ilk kez kapsam bosluğu bulamadigim test kumesi.** D-173'te 3/4, D-174'te 3/5 yakalanmisti
ve her ikisinde de kacan sey brief'in en onemli saydigi davranisti (M12 semantigi, STALE mantigi).
D-175'in brief'i T1-T9'u **tablo halinde** zorunlu kildi; oruntu tekrarlamadi. M6 ayrica eski kontrollerin
hala korunduğunu gosteriyor — yeni testler eskilerin yerini almamis.

## 4. Tasarim degerlendirmesi

- **Yalniz sikilastirma, olculdu.** Dort yeni `r.chk` eklendi; hicbir mevcut kosul zayiflatilmadi (§1).
- **`bool` tuzagi kapatilmis.** `isinstance(e.get("exit"), int) and not isinstance(e.get("exit"), bool)` —
  Python'da `True` bir `int`'tir; mevcut `yuksek` kontrolu ayni kalibi kullaniyor. T7 bunu kilitliyor.
- **Lone surrogate savunmasi (BUILDER'in kendi eklemesi).** `enc()` yardimcisi `UnicodeEncodeError`'i
  yakalayip `None` donduruyor; boylece JSON'a `\ud800` koyan bir kayit **kapiyi cokertmek yerine FAIL**
  aliyor. Brief bunu istemiyordu; T10 ile birlikte eklenmis. Gercek bir saldiri yuzeyi ve dogru kapatilmis.
- **Kayit <-> rapor baglantisi dogru kalipta.** K2/K4, mevcut `reviewed_sha`'nin raporda metin olarak
  aranmasi kalibini izliyor. Kayit artik "kim inceledi" damgasi degil, **hangi komutun hangi cikis koduyla
  kosuldugunun rapora bagli beyani**.
- **Sablon degisikligi minimum.** Yalniz satir 42-43; reviewer enum'u, korunan-yol kurali ve delta review
  bolumu aynen duruyor. `REVIEW.md` ve `ROLE_SEPARATION.md`'ye dokunulmamis (ikisi de olculdu).
- **Fikstur bakimi gevsetme degil.** `review_precheck.py` diff'i **yalniz** `body` ve `rec`; kontrol
  mantigi, `[FAIL]` kosullari ve 20 P-testi aynen duruyor.

## 5. BULGULAR

### YUKSEK: 0

### ORTA

**R-D175-O-1 — ARCHITECT hatasi (BENIM): olcmedigim seyi "olctum" diye beyan ettim**
Faz A-2 errata'sinda su cumleyi yazdim: *"Bagalasim yuzeyi bu defa olculdu ... tam olarak iki dosya."*
Taramam `grep -rln ... scripts/ tools/ .github/` idi; **`superagent/` altini hic kapsamadi.**
`superagent/00_charter/REVIEW_BRIEF_TEMPLATE.md` **satir 42** review kaydinin JSON semasini **gomulu**
tasir. BUILDER bunu buldu, **durdu** ve bana getirdi (TRAP-D175-D) — Faz A-3 errata'si bu yuzden gerekti.
Birinci errata (A-2, `review_precheck.py`) de ayni hatanin ilk ornegiydi: ilk brief'i yazarken
`ci_gate.py`'nin kendi fikstur ureticisini olcup `review_precheck.py`'ninkini aramamistim.
**Siniflandirma:** olcmemek bir hata; **olcmedigini olctum demek daha agir bir hata**, cunku karsi tarafa
yanlis guvence verir. Devin bana guvenip devam etseydi master bilerek kirik bir ara duruma girerdi
(sablonu izleyen her yeni review kaydi K1-K4'ten FAIL alirdi).
**Kalici onlem:** "bagalasim yuzeyi olculdu" cumlesi yalnizca **repo kokunden**, `.git` disinda,
tum dizinleri kapsayan bir taramadan sonra yazilacak; brief'e taramanin **komutu** eklenecek.
Bu, D-175'in kendi getirdigi `kanit` alaninin ARCHITECT tarafindaki karsiligidir.

**R-D175-O-2 — limit supersession mekanizmasi hala yok (D-174 R-O-4'un TEKRARI)**
Olcum:
```
$ python3 scripts/limit_scan.py scripts/ci_gate.py
[FAIL] D-139_allowlist.json limit=800 guncel=835 ASIM=35
[FAIL] D-145_allowlist.json limit=800 guncel=835 ASIM=35
[OK]   D-175_allowlist.json limit=900 guncel=835 pay=65
```
BUILDER **dogru** ele aldi: rapor §1b'de ciktiyi verip supersession beyan etti ve DECISION_LOG'a birakti.
Ancak bu, D-174'te `office3d_anim.js` icin yasananin **birebir tekrari** (D-151 160 vs D-173 200).
Iki kararda ust uste tekrarlayan bir borc artik tekil bir gozlem degil: **merge sonrasi
`limit_scan scripts/ci_gate.py` kosan herkes, mesru sinirlari icindeki bir dosya icin FAIL gorecek.**
`D-139_allowlist.json` ve `D-145_allowlist.json` kapali kararlarin artefaktlari ve korunan yol;
duzeltmesi D-175'in kapsami degil.
**Oneri:** allowlist'e `supersedes: ["D-139","D-145"]` alani ve `limit_scan`'in bunu DECISION_LOG
beyaniyla eslemesi. Bu artik kendi karari hak ediyor.

**R-D175-O-3 — K2 ve K4 ham alt-dize eslemesi; kontrolun gucu girdi uzunluguna bagli (bagimsiz bulgu)**
`mok` yalnizca `0 < len(v) <= 120` ister; asgari anlamli uzunluk yok. Dolayisiyla
`builder_model: "a"` ya da `kanit[].komut: "ls"` gibi bir deger neredeyse her rapor govdesinde
alt-dize olarak bulunur ve K2/K4 **onemsiz biçimde** gecer.
Bugun etkisiz (gercek degerler `devin/swe-2.1`, `python scripts/ci_gate.py --self-test` gibi uzun), ama
kararin **amaci** kaydi anlamli kilmaksa, kontrolun bu kadar kisa girdilerde bos gecmesi amaca aykiri.
**Oneri:** `builder_model`/`reviewer_model` icin asgari uzunluk (or. >=3) ve `komut` icin >=6;
ya da alt-dize yerine satir-sinir eslemesi. Tek satirlik degisiklik, yeni iki T testi.

### DUSUK

**R-D175-D-1 — rapor ve QA son turdan onceki sayilari tasiyor (D-174 R-D-1'in TEKRARI).**
Rapor §1b ve §1 tablosu `ci_gate.py` icin **828** diyor; olculen **835**. QA `kanit` notu **77/77** diyor;
olculen **78/78**. Son commit (`047f25a`, sablon + T10) sonrasi yenilenmemis. Limit icinde (835/900),
islevsel etki yok; **kayit bayat**. Bu, ikinci kararda tekrarlayan bir aliskanlik: son commit'ten sonra
rapor sayilari yeniden olculmuyor.

**R-D175-D-2 — `knok` K3 ve K4'te paylasiliyor.** Tek bir `kanit` kusuru iki ayri `[FAIL]` satiri uretir
(K3 "liste >=3..." ve K4 "her komut raporda..."). Teshisi bulandirir; kozmetik.

**R-D175-D-3 — QA `dogruluk: 3` gerekcesi "bagimsiz review + verify yok".** Bu review ile kosul degisti
ama QA bir Faz B artefaktidir ve guncellenmeyecek. Kayit sirayi dogru yansitiyor; not amacli.
(D-174'te ayni not dusulmustu.)

## 6. OLCMEDIKLERIM (durustluk beyani)

- `bash scripts/ci_verify.sh` tam kosumunu **ben yapmadim**. CI'in ubuntu ve windows job'lari PASS verdi
  (windows `checks=7`, 6'dan artti — sablon verifier kapsamina girdi). Belirleyici olanlari ayri olctum:
  `ci_gate --self-test` 78/78, `review_precheck --self-test` 20/20.
- **Yeni kontrollerin gercek bir PR'da calistigini olcmedim.** CI kapiyi `origin/master`'dan kosuyor, yani
  bu PR'da hala **eski** kapi degerlendirildi. Yeni K1-K4 ilk kez D-175 merge edildikten SONRAKI kararda
  canli calisacak. Bu, kararin dogasi geregi boyle; ilk canli dogrulama D-177'de gorulecek.
- Bu review kaydi (`D-175-review.json`) **yeni semayi bilerek sagliyor** (`builder_model`, `reviewer_model`,
  `kanit`) — eski kapi bunlari zorunlu kilmiyor, ilk ornek kayit olsun diye yazildi.
- Sablonun **insan tarafindan izlenebilirligini** olcmedim: satir 42 artik uzun bir JSON; okunabilirligi
  dusmus olabilir. Bicimsel bir gozlem, bulgu degil.

## 7. KARAR

**APPROVE.** Yuksek bulgu yok. Bes TRAP'in besi uyuldu; silinen alti satirin hicbiri kontrol degil;
alti bagimsiz mutasyonun **altisi da** yakalandi (regresyon mutasyonu dahil); BUILDER'in bildirdigi
sayilardan yalniz ikisi bayat (828/77 yerine 835/78), digerleri birebir dogrulandi.

Uc ORTA bulgunun **ikisi D-175'in disinda**: O-1 benim olcum beyanim hatam, O-2 iki karardir tekrarlayan
altyapi borcu. Yalniz **O-3** bu kararin kendi kodunda kapatilmasi onerilen bir zayiflik ve tek satirlik.

**COMMITTER'a (Faz C):** DECISION_LOG satirinda **D-139/D-145 (800) -> D-175 (900) limit supersession'i**
ve **BUILDER modelinin `devin/swe-2.1` oldugu** beyan edilmelidir.
