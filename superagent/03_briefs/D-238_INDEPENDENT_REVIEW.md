# D-238 DELTA REVIEW — a0991ea1c245d0a4dc2e0a20adec6f5b3a774daa

## Gercek Durum (kanita bagli)

Delta iki dosyadan olusuyor: `superagent/03_briefs/D-238_REPORT.md` ve `tools/office_control.py`
(`git diff --name-status 0b6a380..a0991ea` -> yalniz `M` iki satir). Uretim mantigi degismedi:
degisiklik, D-238 kabul testlerinin kimliklerinin C46..C53 -> C54..C61 araligina tasinmasi ve
rapor metnindeki test-ID referanslarinin (C51/C52->C59/C60, C48->C56, C53->C61) guncellenmesi.

Olculen:
- Kimlik cakismasi KAPANDI: `grep -o 'chk("C[0-9]*' | sort | uniq -d` bos cikti; `grep -c 'chk("C'` = 48
  (raporun "48" iddiasi ile tutarli). C46..C50 artik chat testleri (`tools/office_control.py:561-569`),
  D-238 testleri C54..C61 (`tools/office_control.py:636-661`).
- Self-test yesil: `python3 tools/office_control.py --self-test` exit=0, C54..C61 dahil tum kontroller `[OK]`.
- Limit icinde: `wc -l tools/office_control.py` = 691 (allowlist limiti 700).
- Review kaydi butunlugu kismen tutarli: `report_sha256` = `ac71c4e2...8f2b2d`, repodaki
  `D-238_INDEPENDENT_REVIEW.md` sha256'si ile BIREBIR ayni. Ancak `reviewed_sha` = `0350414...` HEAD
  (`a0991ea`) degil ve delta commit'i korunan kod dosyasini (`tools/office_control.py`) degistiriyor.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: review kaydinin kapsamadigi kod ile merge | `qa_reports/D-238-review.json:5` (reviewed_sha) vs `tools/office_control.py:636-661` | `ci_gate.py` kosul 4: reviewed_sha ancestor + sonrasinda yalniz kapanis yollari; ihlalde gate KIRMIZI (fail-closed) | Atlatma yok; ancak kayit HEAD'i kapsamadigi icin gate mekanik olarak bloke eder -> merge gecici olarak durur |
| Test kimligi cakismasi ile kanit belirsizligi | `tools/office_control.py:561-569` vs `:636-661` | C54..C61 yeniden numaralandirma; `uniq -d` bos | KAPANDI |
| Donmus dosya gizli degisimi (rename/harf/8.3) | delta kapsami | `ci_gate.py --no-renames`, harf duyarli, korunan liste BASE'den | Delta'da donmus dosya yok; risk degismedi |
| Kullanici makinesinde istenmeyen kod (token/subprocess/path/CORS/egress) | `tools/office_control.py` (tum dosya) | C1-C45 guvenlik testleri; delta uretim yoluna dokunmuyor | Degisiklik yok; C13/C24-C33 token testleri yesil |
| Kayit sahteciligi (review/verify/DECISION_LOG) | `qa_reports/D-238-review.json`, `D-238_INDEPENDENT_REVIEW.md` | `report_sha256` esitligi mekanik olarak tutuyor | Koken mekanik kanitlanamaz (beyanli `review_provenance` gap) |
| Self-referential test ile sahte guvence | `tools/office_control.py:661` (C61) | Deger-bazli negatif dogrulama (bad_detail) + beyanli sinirlama | Iddia literallerinde gecen degerler icin tarama korlestirilebilir (beyanli, D-241 adayi) |

## B) Bulgular

### Onceki tur bulgularinin durumu (delta bazli)

| Onceki bulgu | Durum | Kanit |
|---|---|---|
| D-238 test ID'leri chat testleriyle cakisiyordu (C46..C53) | KAPANDI | `uniq -d` bos; C46..C50 = chat testleri `tools/office_control.py:561-569`; D-238 = C54..C61 `:636-661` |
| Rapor metnindeki test-ID referanslari eskiydi (C48/C51/C52/C53) | KAPANDI | `D-238_REPORT.md` diff: C56/C59/C60/C61 referanslari guncel |
| r4 "unauthorized icin FAIL olculdu" yanlis ifadesi | KAPANDI (durustluk notu korunuyor) | `D-238_REPORT.md` r4 paragrafi, r5 O-1 olarak kayitli |
| C61 kaynak-taramasi sinirlamasi (iddia literalleri) | ACIK (beyanli, kapsam disi) | `tools/office_control.py:661`; raporda r5 O-1 + D-241 adayi |
| Review kaydinin kapsami | ACIK -> O-1 (asagida) | `D-238-review.json:5` |

### Yeni bulgular

**O-1 — ORTA — Review kaydi HEAD'i kapsamiyor, delta korunan kod dosyasina dokunuyor**
Dosya:satir: `superagent/04_docs_memory_context/qa_reports/D-238-review.json:5` (`reviewed_sha: 0350414...`)
karsisinda `tools/office_control.py:636-661` (delta'da degisen bolge).
Senaryo: Bagimsiz review `0350414` uzerinde yapilmis; sonrasinda `a0991ea` korunan kod dosyasini
degistiriyor. AGENTS.md §1b / ROLE_SEPARATION "review'dan sonra kapanis yollari (rapor, QA, review,
verify, DECISION_LOG, gunluk) disinda degisiklik DELTA REVIEW ister" kosulu mekanik olarak saglanmiyor.
Etki: kapi fail-closed oldugu icin bu bir ATLATMA degil, MERGE BLOKAJIDIR; ancak kayit "guncel kod
incelendi" izlenimi veriyor ve operatorun merge kararinda guven capasi zayifliyor.
UNVERIFIED (kosulmadi): `0350414`'un `a0991ea`'nin ancestor'u olup olmadigi olculmedi (yalniz
`git log --oneline -3` ile son 3 commit'te bulunmadigi goruldu).
Onerilen duzeltme: (a) review kaydini HEAD'de yeniden uret (deepseek turu, `reviewed_sha=a0991ea`),
veya (b) test-ID yeniden numaralandirmasini review ONCESINE al; her iki durumda `report_sha256`
yeniden hesaplanmali. Kapi zaten kirmizi verecekse merge denemesinden once duzelt.

**D-1 — DUSUK — Rapor aralik ifadesi yanlis**
Dosya:satir: `superagent/03_briefs/D-238_REPORT.md` (r6/devin-review paragrafi, "C46..C61 olarak
yeniden numaralandi" satiri).
Senaryo: D-238 testleri C54..C61'dir; C46..C50 chat testleridir (`tools/office_control.py:561-569`).
"C46..C61" ifadesi 16 test varmis gibi okunuyor, gercekte 8. Kayit tutarliligi hatasi (davranis etkisi yok).
Onerilen duzeltme: "C54..C61" olarak duzelt; ayni paragrafta "C46..C53 pairing/chat testleriyle
cakisiyordu" ifadesini koru.

**D-2 — DUSUK — Rapor sha256 olcumu dogrulanabilir degil**
Dosya:satir: `superagent/03_briefs/D-238_REPORT.md` ("691 satir, sha256:b94338ad38dec681").
Senaryo: Deger kisaltilmis (16 hex) ve hangi dosyaya ait oldugu satirda acik degil; `office_control.py`
sha256'si bu turda olculmedi. UNVERIFIED (kosulmadi).
Onerilen duzeltme: tam 64 hex + dosya adi yaz (`sha256sum tools/office_control.py` ciktisi).

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)

1. **C61 self-referential kaynak taramasi (ORTA, D-241 adayi).** `tools/office_control.py:661` donmus
   error degerlerini dosyanin kendi metninden regex ile topluyor; iddia literallerinde gecen degerler
   uretim noktasi silinse bile kumeyi tamamliyor. Builder bunu r5 O-1 olarak beyan etmis ve kalici
   cozum onermis (runtime-response dogrulamasi / AST uretim-yolu analizi). Master'da zaten mevcut,
   delta exposure'i artirmiyor (yalniz ID yeniden numaralandirma) -> PR bulgusu sayilmadi.
2. **`review_provenance` CAPABILITY_GAP (ORTA, beyanli).** Kapi `reviewer`/`builder` alanlarinin
   beyan oldugunu ve kokeni mekanik kanitlayamadigini AGENTS.md'de acikca yaziyor; telafi operatorun
   merge karari. Delta bu gap'i buyutmuyor.
3. **Squash-merge kaynakli `reviewed_sha` kaybi (gozlem).** Squash sonrasi `commit_sha` master'da
   bulunmaz; `tree_sha` + `run_url` kalici kanittir. Yapisal sonuc, PR bulgusu degil.
4. **Zincir ara kayitlari (gozlem).** Cok-turlu review'da agactaki onceki tur kayitlarinin HEAD'i
   kapsamamasi tek basina bulgu degildir; nihai kayit kapanis commit'inde son turla degisir. O-1 bu
   nedenle "kayit guncelligi" olarak ORTA tutuldu, kapi atlatmasi olarak sayilmadi.

## C) Sonuc

YUKSEK: 0 ORTA: 1 DUSUK: 2

Incelenen tam SHA: `a0991ea1c245d0a4dc2e0a20adec6f5b3a774daa` (base `origin/master`, onceki tur `0b6a380d3f24013da3cb763229980165db81f679`).
Onceki tur sayimlari: yuksek=0 orta=1 dusuk=1 (bu turda D-1/D-2 eklendi; O-1 tasindi).

Merge tavsiyesi: **KOSULLU**. Delta'nin kendisi guvenli (uretim mantigi degismedi, kimlik cakismasi
kapandi, self-test 48/48 yesil, limit icinde). Ancak O-1 nedeniyle review kaydi HEAD'i kapsamiyor;
`ci_gate.py` kosul 4 fail-closed oldugu icin gate kirmizi verecektir. Merge'den once ya review kaydi
`reviewed_sha=a0991ea` ile yeniden uretilmeli ya da test-ID degisikligi review oncesine alinmalidir.
D-1/D-2 rapor metninde duzeltilmeli (tek satir, davranis etkisi yok).

## D) KANIT

komut: git diff --name-status 0b6a380d3f24013da3cb763229980165db81f679..a0991ea1c245d0a4dc2e0a20adec6f5b3a774daa | exit: 0
komut: git rev-parse HEAD | exit: 0
komut: wc -l tools/office_control.py | exit: 0
komut: grep -o 'chk("C[0-9]*' tools/office_control.py | sort | uniq -d | exit: 0
komut: grep -c 'chk("C' tools/office_control.py | exit: 0
komut: grep -n 'chk("C4[6-9]\|chk("C5[0-3]' tools/office_control.py | exit: 0
komut: python3 tools/office_control.py --self-test | exit: 0
komut: grep -n 'reviewed_sha\|"reviewer"\|"builder"\|yuksek' superagent/04_docs_memory_context/qa_reports/D-238-review.json | exit: 0
komut: git log --oneline -3 | exit: 0
komut: sha256sum superagent/03_briefs/D-238_REPORT.md superagent/03_briefs/D-238_INDEPENDENT_REVIEW.md | exit: 0
komut: grep -n 'sha256\|reviewed_sha' superagent/04_docs_memory_context/qa_reports/D-238-review.json | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
