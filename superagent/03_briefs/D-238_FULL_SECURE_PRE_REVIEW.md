# D-238 BAGIMSIZ GUVENLIK REVIEW — f2bda1d00f6ba5ecf575c5d3a31cc53dba00c823

## Gercek Durum (kanita bagli)

Bu commit bir **Faz A iskeletidir**: `git diff --stat` yalniz 4 dosya ekliyor (202 satır, hepsi yeni/ekleme).
`tools/office_control.py` bu commit'te **DEGISMEDI** (olculdu: 616 satir, allowlist limiti 700). Yani PR'in
beyan ettigi asil davranis degisikligi (next_step+hint) bu SHA'da YOK; inceleme kapsami brief + allowlist +
verifier kopyasi + DECISION_LOG satiri.

Olculen gercekler:
- `scripts/office_verifier_d238.ps1` (121 satir), `scripts/office_verifier_d139.ps1`'in `D-139`→`D-238`
  ikamesiyle **bayt-esit** kopyasidir (EQUAL True). Bu, `scripts/ci_gate.py:521-523`'teki sablon muafiyetinin
  mesru oldugu anlamina gelir: gizli bir davranis farki yok. Sablon kopyasi olmasaydi dosya korunan yol
  sayilacak ve review kaydi zorunlu olacakti.
- `scripts/ci_protected_paths.txt:6` → `scripts/**` korunan yol; `scripts/office_verifier_d238.ps1` yeni dosya
  oldugu icin muafiyet dalina giriyor (base'de blob yok + sablon esitligi).
- `superagent/03_briefs/D-238_allowlist.json` tests=["office_control"]; `scripts/ci_regression.txt:1` →
  `office_control 33`. `ci_gate.py:478-493` (D-236) "tests modulleri regresyon tabaninda olmali" kosulu SAGLANIYOR.
- `DECISION_LOG.md:339` tek satir ekleme; `ci_gate.py:519` append-only muafiyeti ile korunan yol sayilmiyor.
- Verifier'in frozen olcumu `ci_gate.py --frozen-only`'a delege (verifier:47-56); `frozen_only()` (ci_gate.py:558-576)
  git olcumu basarisizsa `FROZEN_ERROR` + exit 2 → fail-closed. Journal SHA kontrolu (verifier:60-72, 96-98)
  journal yok/dosya degil/okunamiyor ise sentinel dondurup FAIL veriyor → fail-open degil.
- Verifier self-test kontrolu bos cikti + exit 0 durumunu FAIL sayiyor (verifier:88-92) → "self-test girisi
  olmayan modul sessizce gecer" fail-open'u kapatilmis (D-235 duzeltmesi tasinmis).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: verifier'i sablon gibi gosterip icini degistirme | scripts/office_verifier_d238.ps1:1-121 | ci_gate.py:521-523 bayt-esitlik muafiyeti; olculdu EQUAL True | Yok (bu commit'te esitlik kanitli) |
| Kapi girdilerini PR'in yazmasi (allowlist/tests) | D-238_allowlist.json:20-22 | ci_gate.py:478-493 tests→regresyon tabani; :489 bos liste kapali | Kismi: test SAYISI artisi zorlanmiyor (bkz. Kapsam-disi O-2) |
| Donmus dosya gorunmeden degisme | allowlist `frozen: []` (satir 19) | ci_gate.py frozen_violations + --no-renames, harf duyarli | Brief'te "DONDURULMUS" ilan edilen HTTP kodu/error degeri mekanik olarak donmus DEGIL (O-3) |
| Journal / verify kaydi sahteciligi | verifier:60-72, 96-98; ci_gate.py:250-252 | SHA256 once/sonra + append-only + journal PR'da degisemez | Yok (fail-closed) |
| Kullanici makinesinde kod: token/subprocess/path/egress | tools/office_control.py (bu commit'te degismedi) | — | Bu SHA'da yeni yuzey yok; asil risk sonraki commit'te |
| Kayit butunlugu: DECISION_LOG'da olmayan review zinciri beyani | DECISION_LOG.md:339 | ci_gate.py append-only | DUSUK: "FULL_SECURE pre-review zinciri" beyani var, D-238-review.json agacta yok (D-2) |
| Kanitsiz artefakt atfi (T1/T3) | D-238_BRIEF.md:18 | — | ORTA: D238_UYGULAMA_TASLAK.md repoda yok (O-1) |

## B) Bulgular

### O-1 — ORTA — superagent/03_briefs/D-238_BRIEF.md:18
**Senaryo:** Brief, "Hata envanteri: 26 ayri error degeri (tablo: D238_UYGULAMA_TASLAK.md ...)" diyerek bir kanit
tablosuna atif yapiyor. `grep -rn "UYGULAMA_TASLAK" superagent/ tools/ scripts/` yalnizca brief'in kendi satirini
donduruyor; dosya agacta yok. AGENTS.md §2.3 "kanit iceriden" ve TRAP T1/T3 ihlali: sonraki turlarda builder
"26 error degerinin hepsi kapsandi" iddiasini bu var olmayan tabloya dayandirabilir; bagimsiz reviewer envanteri
yeniden cikarmak zorunda kalir. Kapi bunu olcmuyor (brief icerigi mekanik denetlenmiyor).
**Onerilen duzeltme:** Tabloyu `superagent/03_briefs/D-238_ERROR_ENVANTERI.md` olarak PR'a ekle (allowlist
unfrozen'a yaz) ya da atfi kaldirip envanteri brief icine gom. Envanteri `grep -n 'error' tools/office_control.py`
ciktisiyla dosya:satir olarak belgele.
**Not:** "26" sayisi benim olcumumle dogrulanmadi — UNVERIFIED (kosulmadi): yalniz tirnakli literal eslesmesi
9 deger verdi, dinamik `git_%s_failed` ve emit alan hatalari bu sayima girmiyor.

### O-3 — ORTA — superagent/03_briefs/D-238_allowlist.json:19 (ve :17 unfreeze_scope)
**Senaryo:** Brief §DONDURULMUS "HTTP kodlari, error degerleri, basari yanitlari, token/cors/path guvenlik
kontrolleri degisemez" diyor; ancak allowlist `"frozen": []` bos ve `unfreeze_scope` yalniz serbest metin.
`ci_gate.py` frozen mekanigi `unfrozen` listesini olcer; `frozen` alani bos oldugu icin "error degeri degismesin"
kisiti **mekanik olarak zorlanmiyor**. Builder sonraki commit'te bir error degerini veya HTTP kodunu degistirse
gate yalniz satir limiti + builder'in kendi yazdigi self-test'lerle olcer; self-test'ler de builder'in kalemi.
Operator kisiti (2026-12-22) bu haliyle yalniz beyan duzeyinde.
**Onerilen duzeltme:** Ya `frozen` alanina `tools/office_control.py` icin somut kisit yaz (gate semasi bunu
desteklemiyorsa brief'e "[CAPABILITY_GAP: frozen_semantik_yok]" ekle), ya da kabul testlerini (HTTP kodu +
error degeri bit-bit karsilastirma) verifier'in `tests` listesine ayri bir modul olarak bagla ki builder'in
self-test cebinden bagimsiz olculsun.

### D-2 — DUSUK — superagent/00_charter/DECISION_LOG.md:339
**Senaryo:** Karar satiri "FULL_SECURE pre-review zinciri" beyan ediyor; ancak `D-238-review.json` ve
`D-238_INDEPENDENT_REVIEW.md` bu SHA'da yok (allowlist'te ileride eklenecek diye listeli). Kayit butunlugu
acisindan okuyucu, var olmayan bir review zincirini tamamlanmis sanabilir. Kapi bunu bloklamaz (append-only).
**Onerilen duzeltme:** Satiri "FULL_SECURE pre-review PLANLANDI (kayit henuz yok)" seklinde yaz ya da review
kaydiyla ayni commit'e koy.

### D-4 — DUSUK — superagent/03_briefs/D-238_allowlist.json:24
**Senaryo:** Dosya yeni satir ile bitmiyor ("\ No newline at end of file"). JSON parser'i etkilemez, gate
`json.load` ile okuyor (ci_gate.py:560) → islevsel etki yok; yalniz diff gurultusu ve ileride satir-bazli
araclarin (orn. `tail -1` karsilastirmalari) yanlis okuma riski.
**Onerilen duzeltme:** Sona tek `\n` ekle.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)

### O-2 — ORTA — scripts/ci_gate.py:457-458 + scripts/ci_regression.txt:1
Regresyon listesi bir **tabandir**, delta degil: `office_control 33` iken builder sifir yeni test eklese de
kosul saglanir. Brief'in "mevcut 33 + yeni en az 4 kabul testi" hedefi mekanik olarak zorlanmiyor; verifier
yalniz `exit 0 + cikti uzunlugu > 0` olcuyor (verifier:88-92). Bu davranis master'da zaten mevcut ve bu PR
exposure'i artirmiyor (office_control.py degismedi) → verdict sayimina dahil edilmedi. D-24x adayi: allowlist'e
`tests_min: {"office_control": 37}` gibi bir alt-sinir alani eklenip gate'te olculmesi.

### O-4 — ORTA — scripts/ci_gate.py:516 (BOOTSTRAP sablon fallback)
Sablon `trusted(root, base, TEMPLATE)` bulunamazsa `show(root, head, TEMPLATE)`'e dusuyor; yani sablon
master'da yoksa PR kendi sablonunu ve kendi verifier'ini birlikte getirip muafiyet alabilir. Bu, AGENTS.md'de
beyanli `[CAPABILITY_GAP: ci_tanimi_pr_icinden]` sinifinda; bu PR'da sablon master'da mevcut oldugu icin
fallback tetiklenmiyor (olculdu: EQUAL True, master'daki d139 sablonuna karsi). PR bulgusu sayilmadi.

### O-5 — DUSUK — scripts/ci_gate.py:240-242 (`verifier_ok`)
`verifier_ok` yalniz `[switch]$DryRun` ve `$BaseRef` alt-dizelerinin varligina bakiyor; olcumu gercekten
yapip yapmadigini olcmuyor. Sablon muafiyeti disindaki her verifier korunan yol oldugu icin pratikte review
kaydi devreye giriyor → bu PR'da somut sizinti yok. D-24x adayi: `-DryRun` cagrisinin exit 0/1 urettigini
gate'in kendisinin kosmasi.

### O-6 — DUSUK — zincir isleyisi
`f2bda1d` Faz A'dir; `D-238-verify.jsonl` ve review kaydi henuz yok. Cok-turlu zincirde ara kayitlarin
reviewed_sha'sinin HEAD'i kapsamamasi beklenen durumdur; bulgu degildir.

## C) Sonuc

YUKSEK: 0 ORTA: 2 DUSUK: 2

Incelenen tam SHA: `f2bda1d00f6ba5ecf575c5d3a31cc53dba00c823` (base: origin/master, `git log --oneline -3` ile
teyit edildi: f2bda1d ← f3702e7 ← 5f21f5b).

**Merge tavsiyesi:** Bu SHA icin **YUKSEK bulgu yok**; kapi atlatma, yetki yukseltme, gizli deger sizmasi veya
kayit sahteciligi tespit edilmedi. Verifier sablonu bayt-esit (kanitli), allowlist tests'i regresyon tabaninda,
frozen/journal olcumleri fail-closed. Ancak bu commit **davranis degisikligi icermiyor** (office_control.py
degismedi) — yani "next_step+hint" islevi henuz yok; bu haliyle merge edilirse karar kaydi acilmis, islev
yapilmamis olur. Tavsiye: O-1 ve O-3 giderilip (envanter artefakti + frozen kisitinin mekanik baglanmasi)
asil kod commit'i ayni PR'a eklendikten sonra merge; O-2/O-4/O-5 D-24x adayi olarak kayda gecirilsin.
Korunan yol (office_control.py) degistiginde `D-238-review.json` + `D-238_INDEPENDENT_REVIEW.md` zorunlu
olacak — bu PR'da o kayitlar yok, dolayisiyla kod commit'i eklenirse gate KIRMIZI olmali (beklenen davranis).

## D) KANIT

komut: git log --oneline -3 f2bda1d00f6ba5ecf575c5d3a31cc53dba00c823 | exit: 0
komut: python3 -c "a=open('scripts/office_verifier_d139.ps1').read().replace('D-139','D-238');b=open('scripts/office_verifier_d238.ps1').read();print('EQUAL',a==b);import difflib;print(''.join(list(difflib.unified_diff(a.splitlines(1),b.splitlines(1)))[:40]))" | exit: 0
komut: grep -n "frozen-only\|tests-in-regression\|regression\|allowlist" scripts/ci_gate.py | head -40 | exit: 0
komut: grep -n "office_control" scripts/ci_regression.txt | exit: 0
komut: sed -n '558,586p' scripts/ci_gate.py | exit: 0
komut: grep -n "sablon\|template\|bayt\|byte\|_verifier_d" scripts/ci_gate.py | head -30 | exit: 0
komut: wc -l tools/office_control.py scripts/office_verifier_d238.ps1 && grep -n "office_verifier\|scripts/\*\*\|scripts/" scripts/ci_protected_paths.txt | head -20 | exit: 0
komut: grep -n "def verifier_ok" -A 12 scripts/ci_gate.py | exit: 0
komut: ls superagent/03_briefs/ | grep -i "D238\|D-238" ; git ls-tree -r --name-only f2bda1d00f6ba5ecf575c5d3a31cc53dba00c823 | grep -i "UYGULAMA_TASLAK" | head | exit: 0
komut: sed -n '505,535p' scripts/ci_gate.py | exit: 0
komut: grep -rn "UYGULAMA_TASLAK" superagent/ tools/ scripts/ | head -5 | exit: 0
komut: grep -n "D-238" superagent/00_charter/DECISION_LOG.md | exit: 0
komut: grep -oE '"[a-z_%]+"' tools/office_control.py | sort -u | grep -cE '^"(unauthorized|pairing_failed|bad_json|bad_task_id|closure_conflict|approval_expired|pilot_busy|intent_failed|timeout|ticket_)' | exit: 0
komut: diff <(sed 's/D-139/D-238/g' scripts/office_verifier_d139.ps1) scripts/office_verifier_d238.ps1 | head -60 | exit: 2

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
