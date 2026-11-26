# D-183 BRIEF — REVIEWER_KAYIT_DEFTERI (KRITIK_REVIEWER model-agnostik)

ARCHITECT: claude (`claude-opus-5`) · BUILDER: DSH · VERIFIER: claude · COMMITTER: rubicanjr
Tarih: 2026-11-26

## 0. NEDEN SIMDI — ZAMAN TUZAGI

`.github/workflows/verify.yml:3` olculdu: `gate` job'u **PR kodunu kosturmaz**, kapiyi daima
`origin/master`'daki `scripts/ci_gate.py` ile olcer. Bu bilincli bir guvenlik tasarimidir (kotu niyetli
bir PR kendi kapisini gevsetemez) ve iki sonucu vardir:

1. `KRITIK_REVIEWER`'i degistiren PR, master'in **eski** kurali ile olculur. Bu yuzden bu karari
   `reviewer: claude` ile onaylamak **bugun mumkundur**.
2. Ayni mekanizma tersten isler: claude erisilemez olduktan sonra bu degisikligi yapan PR yine
   master'daki **mevcut** kurali (`claude|human`) arar. Claude yoksa ve human review yazmiyorsa
   **bu degisiklik bir daha asla gecemez; depo kalici olarak donar.**

Bu nedenle D-183'un penceresi bugundur. Ertelenirse karar degil, imkansizlik olur.

## 1. KARAR

`KRITIK_REVIEWER` sabit demeti kaldirilir. Yerine repoda duran bir **reviewer kayit defteri** gelir.
Kodda **hicbir model/saglayici adi gecmez** — gercek anlamda model-agnostik. Ancak kimlik serbest
degildir: kapi, kimligi kayit defterinde arar. Bar koddan veriye tasinir, kaldirilmaz.

**Reddedilen secenek — tam agnostik** (`reviewer` herhangi bir dize, tek sart `reviewer != builder`):
kapiyi imza kontrolune indirger. D-182'de olculdu — ayni PR uzerinde iki bagimsiz review'dan biri dort
gercek kusur buldu, digeri (claude) hicbirini bulmadi. Review kalitesi olculebilir sekilde degiskendir;
bar kaldirilamaz, yalnizca tasinabilir.

## 2. KAPSAM

| Dosya | Islem | Limit |
|---|---|---:|
| `scripts/ci_gate.py` | kayit defteri okumasi + self-test | 900 |
| `superagent/00_charter/REVIEWER_REGISTRY.json` | YENI dosya | 60 |
| `superagent/05_skills/yordam/references/review_yordami.md` | **genisletme** (mevcut 47) | 220 |
| `scripts/office_verifier_d183.ps1` | YENI (D-139 sablonu, bayt-esit) | 115 |
| `scripts/ci_regression.txt` | `ci_gate` sayisi guncellenir | — |

`superagent/05_skills/yordam/` D-178'de kuruldu ve `review_yordami.md` zaten 47/220. **Yeni skill
acilmaz**, mevcut dosya genisletilir. Ayni isi iki yerde tutmak OF-016'nin tersidir.

## 3. REVIEWER_REGISTRY.json SEMASI

```json
{"version": 1, "reviewers": [
  {"kimlik": "claude", "model": "claude-opus-5", "url_tipi": "claude_session",
   "kritik": true, "yeterlilik": {"karar": "D-183", "tarih": "2026-11-26", "skor": "tarihsel", "not": "D-139..D-182 arasi 18 review"}},
  {"kimlik": "human", "model": "human", "url_tipi": "bos_ya_da_https",
   "kritik": true, "yeterlilik": {"karar": "D-183", "tarih": "2026-11-26", "skor": "muaf", "not": "insan onayi"}},
  {"kimlik": "devin-separate-session", "model": "devin/swe-2.1", "url_tipi": "devin_session",
   "kritik": false, "yeterlilik": {"karar": "D-175", "tarih": "2026-11-20", "skor": "-", "not": "kritik degil"}}
]}
```

**`url_tipi` bir enum'dur, regex DEGILDIR.** Gecerli degerler yalniz: `claude_session`,
`devin_session`, `bos_ya_da_https`, `yok`. Her biri `ci_gate.py` icinde **sabit** bir desenle
eslesir. Veri dosyasindan ham regex okunmasi YASAKTIR (ReDoS ve davranis enjeksiyonu yuzeyi).

**Kayit defteri `TRUST` (= `origin/master`) uzerinden okunur**, PR head'inden DEGIL. Aksi halde bir PR
kendini deftere ekleyip kendini onaylayabilirdi. Bu, `verify.yml`'deki "PR kodu kosturmaz" ilkesinin
veri tarafindaki karsiligidir ve bu kararin **en kritik tek satiridir**.

Defter korunan yoldadir (`superagent/00_charter/**`), yani deftere yeni reviewer eklemek de
bagimsiz review gerektirir. Kendi kapisindan gecer.

## 4. ci_gate.py DEGISIKLIGI

Mevcut (satir 29-31):
```python
REVIEWERS = {"claude": ..., "human": ..., "devin-separate-session": SESSION_RE}
KRITIK_REVIEWER = ("claude", "human")
```

Yeni davranis:
- `URL_TIPI = {"claude_session": CLAUDE_SESSION_RE, "devin_session": SESSION_RE,
  "bos_ya_da_https": re.compile(r"^(https://\S+)?$"), "yok": re.compile(r"^$")}` — kodda sabit.
- `registry(root)` fonksiyonu defteri `TRUST`'tan okur. Defter yoksa / bozuk JSON ise / `version != 1`
  ise **fail-closed**: kritik PR'da hicbir reviewer gecerli sayilmaz ve kapi FAIL verir, sessizce
  eski demete donmez.
- `who in REVIEWERS` yerine `who` defterde mi; `who in KRITIK_REVIEWER` yerine o kaydin
  `kritik is True` mu (truthy degil, **tam True**).
- `url_tipi` tanimsiz bir degerse o kayit **gecersizdir** (atlanmaz, FAIL verir).
- Mevcut tum kontroller aynen korunur: `reviewer != builder`, `builder` alt-kimlik yasagi
  (`bld.startswith(who + "-")`), `report_sha256`, `reviewed_sha` metinde geciyor, `kanit >= 3`,
  her kanit komutu raporda metin olarak geciyor (D-175 K1-K4). **Hicbir kosul gevsetilmez.**

## 5. YETERLILIK SINAVI — CEVAP ANAHTARI REPODA DURMAZ

Aday reviewer, repoda hali hazirda duran artefaktlar uzerinde kosturulur (ornegin
`tools/brief_precheck.py`, `tools/kanit_dogrula.py`, gecmis brief'ler). **Hangi kusurlarin var oldugu
repoya yazilmaz.** Anahtar COMMITTER'da kalir; deftere yalnizca `skor` ve `tarih` islenir.

Gerekce: gizli degerlendirme setleri builder'a verilmez (mevcut kural). Anahtar repoda olsaydi aday
onu okuyup sinavi gecerdi ve olcum anlamsizlasirdi.

Sinav yordami `review_yordami.md` icine yazilir: nasil kosturulur, skor nasil hesaplanir, hangi esik
`kritik: true` getirir. **Esik bu brief'te sayiyla sabitlenmez** — COMMITTER dort DSH oturumunu
kosturduktan sonra gozlenen dagilima gore belirler ve defter kaydina yazar.

## 6. review_yordami.md GENISLETMESI (47 -> <=220)

Bugun olculen ve yazili olmayan tuzaklar eklenir; her biri **kural + neden + dogdugu olay**:

1. Her `kanit[].komut` review raporunda **birebir metin** olarak gecmeli (`ci_gate.py:348`).
   Dogdugu olay: D-182 EK'inde raporda gecmeyen bir kanit eklendi, kapi FAIL verdi.
2. `report_sha256`, `D-NNN_INDEPENDENT_REVIEW.md`'nin sha256'sidir; rapor her degistiginde
   yeniden hesaplanir. Dogdugu olay: D-182 EK.
3. `reviewed_sha` head'in **atasi** olmali (`ci_gate.py:350`), esiti degil.
4. **Squash merge bu zinciri kirar**; dal silinince commit erisilemez olur. Dallar silinmez,
   her kapanan karar icin `review/D-NNN` etiketi atilir. Dogdugu olay: 2026-11-26 prune'unda
   18 kayittan hicbiri kaybolmamisti ama hepsi erisilemezdi (etiket push'u 129 nesne yazdi).
5. `reviewed_sha` gercekten incelenen commit olmali. Dogdugu olay: D-180'de `FETCH_HEAD` okundu
   ama sha bayat remote-tracking ref'ten alindi; kapi yakaladi.
6. Mutasyon testi **karar govdesini** olcer, **girdi ayristirma katmanini olcmez**. Her arac en az
   bir hatali tip, bir eksik alan ve bir tuhaf noktalama ile kosturulmali. Dogdugu olay: D-182'de
   dort kusurun dordu de girdi katmanindaydi ve claude'un review'u hicbirini bulmadi.
7. Dogru yeri bulmak sonuc degildir. Dogdugu olay: ayni review "kacan uc mutasyonun ucu de arguman
   ayristirma yolunda" yazdi, sonra o yolun icine bakmadi; kusur tam oradaydi.
8. ARCHITECT'in yazdigi kayit dosyalari da (review JSON, DECISION_LOG satiri) olculmeden
   gonderilmez. Dogdugu olay: D-182 EK (madde 1 ile ayni kok).

## 7. FAZ A TABAN BLOGU

```
git fetch origin
git merge origin/master -m "D-183: master merge"
git merge-base --is-ancestor origin/master HEAD
```
Merge commit'i `-m` ile verilir; editor acilmaz. `yerel_kapi` merge commit'ini ayirt etmedigi icin
(bilinen bulgu) yalniz o commit `--no-verify` ile atilabilir; gerekce raporda yazilir.

## 8. KABUL KRITERLERI

1. `python3 scripts/ci_gate.py --self-test` exit 0; **en az 10 YENI test** defter davranisini kapsar:
   defter yok / bozuk JSON / `version != 1` / kimlik defterde yok / `kritik` eksik / `kritik` truthy
   ama True degil / `url_tipi` tanimsiz / `url_tipi` uyusmuyor / kritik olmayan kimlik kritik PR'da /
   gecerli kayit -> PASS.
2. `python3 scripts/ci_gate.py --self-test` OK sayisi **taban olan 78'den az olmamali**; on yeni
   test ile beklenen **>=88**. Olculen sayi raporda yazilir. (Bkz. §11 ERRATA — ilk hali yanlisti.)
3. `scripts/office_verifier_d183.ps1`, `office_verifier_d139.ps1`'in yalniz karar kimligi degistirilmis
   **bayt-esit** kopyasidir; `python3 scripts/verifier_copy_check.py` exit 0.
4. `scripts/` altinda **baska hicbir dosya** degismez.
5. Mevcut hicbir kapi kosulu gevsetilmez: bu karar **yalniz sikilastirma ve veriye tasima**dir.
   Kanit: degisiklik oncesi/sonrasi `--self-test` sayilari ve kaldirilan/gevsetilen kosul listesi (bos olmali).
6. `git diff --numstat origin/master...HEAD` ciktisinda **icerik satiri silinmez**; `ci_gate.py` icinde
   `KRITIK_REVIEWER`/`REVIEWERS` satirlarinin yerini alan yapisal degisiklik haric. Silinen her satir
   raporda tek tek gerekcelendirilir. (D-184'te "silme 0" ulasilamaz bir kriter olarak yazilmisti;
   tekrarlanmaz.)
7. `REVIEWER_REGISTRY.json` uc tohum kayit ile gelir (`claude`, `human`, `devin-separate-session`).
   **Hicbir yeni reviewer bu kararda deftere eklenmez** — sinav sonrasi ayri kayit degisikligi ile eklenir.

## 9. TUZAKLAR

- **TRAP-A:** Defter PR head'inden okunursa karar GECERSIZDIR. `TRUST` zorunludur.
- **TRAP-B:** `kritik` alani `if entry.get("kritik")` ile kontrol edilirse `"hayir"` dizesi truthy olur
  ve kapi acilir. `is True` zorunludur.
- **TRAP-C:** Defter okunamadiginda eski demete geri donulmez. **Fail-closed.**
- **TRAP-D:** `url_tipi` degeri regex olarak derlenmez. Enum'dur.
- **TRAP-E:** `scripts/**` tamamen dondurulmaz; `office_verifier_d183.ps1` ve `ci_regression.txt`
  allowlist'te acilmistir. (Bu tuzak D-177/D-178/D-180/D-182'de dort kez yapisal imkansizlik uretti.)

## 10. BEYAN

Brief (Faz A) ve bagimsiz review ayni taraftan: claude. **Dokuzuncu tekrar.** Bu kararin kendisi bu
tekrarin sebebini ortadan kaldirmayi amaclar; gecis donemi oldugu icin kacinilmazdir ve raporda
beyan edilir.

---

## 11. FAZ A-2 ERRATA — 2026-11-26 15:50 (kabul kriteri 2)

**Kusur:** Kriter 2 "`scripts/ci_regression.txt` icindeki `ci_gate` sayisi olculen tam sayiya
esitlenir" diyordu. Bu **yapisal olarak imkansizdir.**

**Olculen:** `scripts/ci_verify.sh:30` regresyon dongusu yalniz `tools/<ad>.py` okur:

```
out="$("$PY" "tools/$m.py" --self-test 2>&1)"
```

`ci_gate.py` ise `scripts/` altindadir ve dongunun disinda, satir 40'ta **esiksiz** kosturulur:

```
sub "ci_gate --self-test" "$PY" scripts/ci_gate.py --self-test
```

`ci_regression.txt`'e `ci_gate <sayi>` eklemek donguye `tools/ci_gate.py` aratir; dosya yoktur ve
CI kirilir. `ci_verify.sh` bu brief'te **donmustur**, dolayisiyla builder bir sayac mekanizmasi da
ekleyemez. Kriter, builder'i cikissiz birakiyordu.

**Duzeltilmis kriter 2:** `ci_gate --self-test` OK sayisi tabandan (olculen **78/78**, 835 satir)
dusmemeli; on yeni test ile **>=88** beklenir. Sayi raporda yazilir.

**`scripts/ci_regression.txt` artik DONMUSTUR** ve degistirilmeyecektir. Allowlist guncellendi.
Degistirildiyse geri alinmalidir.

**AG YOKSA:** `git fetch origin` basarisiz olursa (sandbox'ta ag kapali olabilir) bu durum raporda
beyan edilir ve `git merge-base --is-ancestor origin/master HEAD` sonucu kanit olarak yazilir.
Ag yoklugu kararin gecerliligini bozmaz; **gizlenmesi bozar.**

**Kok neden ve ARCHITECT bulgusu:** Bu, ayni oturumda yazilan **besinci** ulasilamaz kabul kriteridir
ve bu sinifta **ikincidir** (D-184'te "silme sayisi 0" ayni hataydi). Desen net: kabul kriteri
yazilirken *saglanabilir mi* diye olculmuyor. D-183 backlog'una **dokuzuncu madde**: her kabul
kriteri, brief gonderilmeden once en az bir komutla saglanabilirligi gosterilmeli — `brief_precheck`
bunu kontrol etmiyor (metni okur, uygulanabilirligi olcmez).
