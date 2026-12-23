# D-238 DELTA REVIEW — eec66e6a11d0f08fc5379b5eb4541d11e07496a5

## Gercek Durum (kanita bagli)

Delta (onceki tur `6c1b0e0` -> `eec66e6`) yalniz iki dosyadan olusuyor (`git diff --stat 6c1b0e0..HEAD`):
`superagent/03_briefs/D-238_REPORT.md` (3 satir: sha256 degeri + "C46..C61" -> "C54..C61" duzeltmesi) ve
`tools/office_control.py` (1 satir: `invalid_pilot` hint metni notrlestirildi, `next_step` ve error degeri
DEGISMEDI). Uretim mantigi, HTTP kodlari, error degerleri, token/CORS/path kontrolleri bu delta'da degismedi.

Olculen:
- `tools/office_control.py` = 691 satir (allowlist limiti 700, pay 9) — limit icinde.
- `python3 tools/office_control.py --self-test` exit=0; C54..C61 dahil tum kontroller `[OK]`, C14 "tum testler gecti".
- `grep -c 'chk("C'` = 48; raporun "48" iddiasi ile tutarli.
- `sha256sum D-238_INDEPENDENT_REVIEW.md` = `af42efe430920fc376de87482b0a7807a0d3cd9a8dbb724c9321ff754a392fb4`;
  `D-238-review.json:8` `report_sha256` ile BIREBIR ayni -> kayit/dosya butunlugu mekanik tutuyor.
- `git merge-base --is-ancestor a0991ea HEAD` -> ANCESTOR_OK: review kaydinin `reviewed_sha`'si artik HEAD'in atasi
  (onceki turun "0350414 HEAD degil" durumu kapandi).
- ANCAK review'dan (`a0991ea`) SONRA iki commit korunan kod dosyasini degistirdi: `6c1b0e0` (devin-review r2,
  /pair kataloglari + invalid_pilot teshisi) ve `eec66e6` (invalid_pilot notr hint). `tools/office_control.py`
  kapanis yolu degildir -> `ci_gate.py:413-418` kosulu ("review'dan sonra yalniz kapanis yollari degisti")
  saglanmiyor; kapi fail-closed oldugu icin bu bir ATLATMA degil, MERGE BLOKAJIDIR.
- Not (olcum kaydi): gorev metnindeki "onceki incelenen commit" SHA'si 41 hanedir ve git'te cozulmuyor
  (`git diff --name-status 6c1b0e0...` exit=128); gercek SHA `6c1b0e0d6fc99240df64507fc4bd2994937dabc8`.
  Delta bu SHA'ya gore olculdu.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: review kapsami disindaki kodla merge | `qa_reports/D-238-review.json:5` (reviewed_sha a0991ea) vs `tools/office_control.py:42` (delta) | `ci_gate.py:413-418` reviewed_sha ancestor + kapanis-yolu disi degisiklik -> FAIL (fail-closed) | Atlatma YOK; merge blokaji var (O-1) |
| Kapi girdilerini PR'in yazmasi (allowlist/tests/regresyon) | `D-238_allowlist.json:20-22`, `scripts/ci_regression.txt:1` | `ci_gate.py` tests->regresyon tabani; delta bu dosyalara dokunmuyor | Degismedi (kapsam-disi O-2) |
| Donmus dosya gorunmeden degisme (rename/harf/8.3) | delta kapsami | `--no-renames`, harf duyarli, korunan liste BASE'den | Delta'da donmus dosya yok |
| Kullanici makinesinde kod: token/subprocess/path/CORS/egress | `tools/office_control.py` (tum dosya) | C1-C45 guvenlik testleri yesil; delta yalniz sabit hint metni | Yeni yuzey yok |
| Gizli deger sizmasi (hint icine token/ic durum) | `tools/office_control.py:42` (yeni hint) | C57 token/`.token`/`C:\`/`/home/`/kimlik-modeli terimi taramasi | Yeni metin temiz (olculdu: self-test C57 [OK]) |
| Kayit butunlugu: review/verify/DECISION_LOG sahteciligi | `D-238-review.json:8`, `D-238_INDEPENDENT_REVIEW.md` | `report_sha256` bayt-esitligi mekanik tutuyor | Koken mekanik kanitlanamaz (beyanli `review_provenance` gap) |
| Verifier sablon muafiyeti (bayt-esitlik) | `scripts/office_verifier_d238.ps1` | `ci_gate.py` sablon esitligi | Bu turda YENIDEN OLCULMEDI -> UNVERIFIED (kosulmadi) |

## B) Bulgular

### Onceki tur bulgularinin durumu

| Onceki bulgu | Durum | Kanit |
|---|---|---|
| O-1 review kaydi HEAD'i kapsamiyor (reviewed_sha 0350414) | KISMEN KAPANDI -> yeniden O-1 | `git merge-base --is-ancestor a0991ea HEAD` = ANCESTOR_OK; ancak `6c1b0e0`+`eec66e6` korunan kodu degistirdi (`git diff --stat 6c1b0e0..HEAD`) |
| D-1 rapor "C46..C61" yanlis aralik | KAPANDI | `D-238_REPORT.md` diff: "C54..C61 olarak yeniden numaralandi" |
| D-2 rapor sha256 kisaltilmis/belirsiz | KISMEN | Deger guncellendi (`c8fd0e5a520b8f12`) ama hala 16 hex ve dosya adi yok |
| C61 self-referential kaynak taramasi (kapsam disi, D-241 adayi) | ACIK (beyanli) | `tools/office_control.py:661`; raporda r5 O-1 + D-241 adayi |
| O-2/O-4/O-5 (regresyon tabani, BOOTSTRAP sablon fallback, verifier_ok yuzey kontrolu) | ACIK (kapsam disi) | Delta bu yollara dokunmuyor |

### Yeni bulgular

**O-1 — ORTA — Review kaydi review-sonrasi korunan kod degisikligini kapsamiyor**
Dosya:satir: `superagent/04_docs_memory_context/qa_reports/D-238-review.json:5` (`reviewed_sha: a0991ea...`)
karsisinda `tools/office_control.py:42` (delta'da degisen `invalid_pilot` hint satiri) ve `6c1b0e0`'in
`/pair` katalog + teshis duzeltmeleri.
Senaryo: Bagimsiz review `a0991ea` uzerinde tamamlanmis; sonrasinda iki commit korunan kod dosyasini
degistiriyor. AGENTS.md §1b / ROLE_SEPARATION "review'dan sonra kapanis yollari disinda degisiklik DELTA
REVIEW ister" kosulu mekanik olarak saglanmiyor. Etki: kapi fail-closed oldugu icin ATLATMA yok, MERGE
BLOKAJI var; ancak kayit "guncel kod incelendi" izlenimi veriyor ve operatorun merge guven capasi zayifliyor.
UNVERIFIED (kosulmadi): `ci_gate.py:209-215` `closing()` govdesi bu turda okunmadi; `tools/office_control.py`
kapanis kumesine girseydi kapi yesil verebilirdi (satir 275 yorumu ve 827-828 testi kapanis kumesinin sabit
oldugunu dusunduruyor, ama mekanik teyit edilmedi).
Onerilen duzeltme: (a) review kaydini HEAD (`eec66e6`) uzerinde yeniden uret ve `report_sha256`'yi yeniden
hesapla, ya da (b) `6c1b0e0`/`eec66e6` duzeltmelerini review ONCESINE al. Merge denemesinden once yapilmali.

**D-1 — DUSUK — Review raporu kendi O-1 metninde eski SHA'yi tasiyor**
Dosya:satir: `superagent/03_briefs/D-238_INDEPENDENT_REVIEW.md` (baslik `a0991ea...`, O-1 paragrafi
"reviewed_sha = 0350414... HEAD (a0991ea) degil").
Senaryo: Kayit `reviewed_sha=a0991ea` iken raporun bulgu metni 0350414'u anlatiyor; okuyucu hangi SHA'nin
incelendigini karistirabilir. `report_sha256` bu dosyayla bayt-esit oldugu icin kapi bunu olcmuyor.
Onerilen duzeltme: O-1 metnini guncel SHA'ya gore yeniden yaz (tarihce notu olarak tutulacaksa "r7 turunda
0350414 icin" diye acikca etiketle).

**D-2 — DUSUK — Rapor sha256 olcumu hala dogrulanabilir degil**
Dosya:satir: `superagent/03_briefs/D-238_REPORT.md:4` ("sha256:c8fd0e5a520b8f12").
Senaryo: Deger 16 hex'e kisaltilmis ve hangi dosyaya ait oldugu satirda acik degil; `sha256sum
tools/office_control.py` bu turda olculmedi -> UNVERIFIED (kosulmadi).
Onerilen duzeltme: tam 64 hex + dosya adi yaz.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)

1. **C61 self-referential kaynak taramasi (ORTA, D-241 adayi).** `tools/office_control.py:661` donmus error
   degerlerini dosyanin kendi metninden regex ile topluyor; iddia literallerinde gecen degerler uretim noktasi
   silinse bile kumeyi tamamliyor. Builder bunu r5 O-1 olarak beyan etmis. Master'da zaten mevcut, delta
   exposure'i artirmiyor -> PR bulgusu sayilmadi.
2. **Regresyon listesi taban, delta degil (ORTA, D-24x adayi).** `scripts/ci_regression.txt:1` = `office_control 41`
   iken gercek `chk("C` sayisi 48; builder sifir yeni test eklese de kosul saglanir. Delta bu dosyaya dokunmuyor.
3. **`review_provenance` CAPABILITY_GAP (ORTA, beyanli).** Kapi `reviewer`/`builder` alanlarinin beyan oldugunu
   ve kokeni mekanik kanitlayamadigini AGENTS.md'de yaziyor; telafi operatorun merge karari. Delta buyutmuyor.
4. **Squash-merge kaynakli `reviewed_sha` kaybi (gozlem).** Squash sonrasi `commit_sha` master'da bulunmaz;
   `tree_sha` + `run_url` kalici kanittir. Yapisal sonuc, PR bulgusu degil.
5. **Zincir ara kayitlari (gozlem).** Cok-turlu review'da ara kayitlarin HEAD'i kapsamamasi tek basina bulgu
   degildir; nihai kayit kapanis commit'inde son turla degisir. O-1 bu nedenle "kayit guncelligi" olarak ORTA
   tutuldu, kapi atlatmasi olarak sayilmadi.

## C) Sonuc

YUKSEK: 0 ORTA: 1 DUSUK: 2

Incelenen tam SHA: `eec66e6a11d0f08fc5379b5eb4541d11e07496a5` (base `origin/master`, onceki tur
`6c1b0e0d6fc99240df64507fc4bd2994937dabc8`).
Onceki tur sayimlari: yuksek=0 orta=1 dusuk=2 (O-1 tasindi, D-1 kapandi, D-2 kismen).

**Merge tavsiyesi: KOSULLU / BLOKAJ.** Delta'nin kendisi guvenli: yalniz bir sabit hint metni ve rapor
duzeltmesi; HTTP kodlari, error degerleri, token/CORS/path kontrolleri ve basari yollari degismedi; self-test
48/48 yesil, satir 691<=700, `report_sha256` dosyayla bayt-esit. Ancak O-1 nedeniyle review kaydi review-sonrasi
korunan kod degisikligini kapsamiyor; `ci_gate.py:413-418` fail-closed oldugu icin gate KIRMIZI verecektir.
Merge'den once ya review kaydi `reviewed_sha=eec66e6` ile yeniden uretilmeli ya da `6c1b0e0`/`eec66e6`
duzeltmeleri review oncesine alinmalidir. D-1/D-2 rapor metninde duzeltilmeli (davranis etkisi yok).

## D) KANIT

komut: git diff --name-status 6c1b0e09240df64507fc4bd2994937dabc8..eec66e6a11d0f08fc5379b5eb4541d11e07496a5 | exit: 128
komut: git rev-parse HEAD | exit: 0
komut: git log --oneline -6 | exit: 0
komut: git diff --name-status origin/master..HEAD | exit: 0
komut: git rev-parse 6c1b0e0 | exit: 0
komut: git diff --stat 6c1b0e0..HEAD | exit: 0
komut: git diff 6c1b0e0..HEAD | exit: 0
komut: wc -l tools/office_control.py && grep -c 'chk("C' tools/office_control.py | exit: 0
komut: python3 tools/office_control.py --self-test | exit: 0
komut: grep -n '"error"' tools/office_control.py | head -40 | exit: 0
komut: git merge-base --is-ancestor a0991ea1c245d0a4dc2e0a20adec6f5b3a774daa HEAD && echo ANCESTOR_OK | exit: 0
komut: sha256sum superagent/03_briefs/D-238_INDEPENDENT_REVIEW.md | exit: 0
komut: grep -n "reviewed_sha" -A 18 scripts/ci_gate.py | head -50 | exit: 0
komut: grep -n "CLOSING\|kapanis\|closing" scripts/ci_gate.py | head -20 | exit: 0

## KANIT-ek (harness tamlik zorlayicisi — reviewer raporunda kisaltilmis/eksik komutlar)
komut: git diff 6c1b0e09240df64507fc4bd2994937dabc8..eec66e6a11d0f08fc5379b5eb4541d11e07496a5 | exit: 128

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
