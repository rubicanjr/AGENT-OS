# D-231 DELTA REVIEW — aaf7aeea031c6705020aa65d0fa72c13804364f6 -> d78c8286d7e5edd6a26833386d0002eddc7c2bff

## Gercek Durum (kanita bagli)

Delta TEK dosyadan olusuyor: `git diff --name-status aaf7aee..d78c828` ciktisi yalniz `M tools/office_pilot.py`.
Degisiklik `evaluate()` icindeki GEN seridi terminal kosullarinda: `isinstance(output.get("summary"), str) and output.get("summary")`
sartlari `output.get("summary") is not None` olarak gevsetilmis, tip/bosluk dogrulamasi `genel_terminal()` icine tasinmis
(`tools/office_pilot.py:404-412` dogrulama, `:426-427` ve `:433-434` cagri). Net satir etkisi ~0 (2 satir degisti, 2 yorum eklendi);
allowlist limiti 570 asilmamis gorunuyor (olculmedi: satir sayimi kosulmadi -> UNVERIFIED).

Olculen guvenlik davranisi:
- Gecersiz `summary` (bos string, 0, dict, list) artik `genel_terminal` icinde yakalanip `ON_HOLD/result_unavailable` yaziliyor
  (`tools/office_pilot.py:406-408`). Yani "sahte kanit" yolu KAPALI; `verified` GEN seridinde uretilemiyor
  (`transition()` `:238-247` `verdict == "verified" and genel -> False`).
- Journal'a ham metin yazilmiyor: yalniz `summary_sha256` (`:410`) + `files_changed` (`:411`); `scan()` bunlari sema olarak dogruluyor
  (`:283-286`), `files_changed` icin `-1` alt siniri kabul ediliyor (`:286`).
- GEN seridinde kapanis olayi uretilemiyor: `close_task` fail-closed (`:386-387`), `scan()` `require(not genel)` (`:275`).
- Delta; token, CORS, subprocess, path, egress, LLM backend, workflow, allowlist, korunan yol listesi, regresyon listesi
  dosyalarina DOKUNMUYOR. Kapi girdilerini PR'in kendisi yazma riski bu delta icin yok.
- `tools/office_pilot.py` korunan yolda (`scripts/ci_protected_paths.txt:16`) -> bagimsiz review kaydi zorunlu; bu delta review'i
  tam da bu yuzden gerekli.

KAYIT BUTUNLUGU (onemli): `git ls-tree -r --name-only d78c828 | grep -i "D-231"` yalniz
`superagent/03_briefs/D-231_BRIEF.md` ve `superagent/03_briefs/D-231_allowlist.json` dondurdu. Yani incelenen SHA'da
`D-231_REPORT.md`, `D-231_INDEPENDENT_REVIEW.md` ve `qa_reports/D-231-review.json` YOK; buna karsin calisma agacinda
`D-231_REPORT.md` mevcut (grep exit 0). Inceledigim builder raporu commit'lenmemis calisma-agaci icerigi -> provenance UNVERIFIED.
`qa_reports/` altinda yalniz `D-231.json` var, `D-231-review.json` yok.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Gecersiz/eksik cikti ile sahte terminal kanit | tools/office_pilot.py:404-412, 426-434 | `genel_terminal` tip+bosluk kontrolu -> `ON_HOLD/result_unavailable`; GEN'de `verified` yasak (:238-247) | DUSUK: verdict etiketi degisimi (D-1) |
| Journal'a serbest metin sizmasi | tools/office_pilot.py:410, 283-286 | Yalniz `summary_sha256` + `files_changed`; `scan()` sema dogrulamasi | Yok (delta sonrasi korunuyor) |
| GEN seridinde kapanis/sahte closure | tools/office_pilot.py:386-387, 275 | `close_task` fail-closed + `scan()` `require(not genel)` | Yok |
| Kapi girdilerinin PR tarafindan yazilmasi | scripts/ci_protected_paths.txt, ci_verify.*, ci_gate.py | Delta bu dosyalara dokunmuyor | Yok (bu delta icin) |
| Review/rapor kaydinin sahte veya eksik olmasi | superagent/03_briefs/D-231_REPORT.md, qa_reports/D-231-review.json | Kapi korunan yolda review kaydi ister (fail-closed) | ORTA: kayitlar incelenen SHA'da yok (D-2) |
| Kullanici makinesinde istenmeyen kod | tools/office_pilot.py (tamam), office3d/office3d_console.js | Delta'da subprocess/ag/token/otomatik guncelleme degisikligi yok | Yok |
| Anim/determinizm | — | Bu delta animasyon/poz uretimi icermiyor | Uygulanamaz |

## B) Bulgular

### Onceki bulgularin durumu (delta bazli)
Not: `D-231_INDEPENDENT_REVIEW.md` repoda bulunmadigi icin onceki bulgu listesini dosyadan okuyamadim
(`grep ... D-231_INDEPENDENT_REVIEW.md` -> exit 1, "No such file or directory"). Asagidaki durumlar
`D-231_REPORT.md:22-23` satirlarindaki ozet + kodun kendisi uzerinden cikarilmistir.

| Onceki bulgu | Durum | Kanit |
|---|---|---|
| O-1 journal metin sizintisi (r2) | KAPANDI | tools/office_pilot.py:410 (`summary_sha256`), :283-286 (sema) |
| O-2 summary/files_changed gorunurlugu (r1) | KAPANDI | tools/office_pilot.py:283, 410-411 |
| O-3 summary str sarti / kapanis celiskisi (r1/r3) | KAPANDI | tools/office_pilot.py:406 (str sarti `genel_terminal` icinde korunuyor), :386-387 |
| O-4 GEN kapanis fail-closed (r2) | KAPANDI | tools/office_pilot.py:386-387, :275 |
| O-5 regresyon listesi / guvence etiketi (r1/r2) | UNVERIFIED (kosulmadi) | scripts/ci_regression.txt icerigi bu turda okunmadi |
| D-2 fallthrough (r2) | KAPANDI | tools/office_pilot.py:404-412 tek-nokta dogrulama, :426-427 |

### Yeni bulgular

**D-1 — DUSUK — tools/office_pilot.py:426-431 (ve :406-408)**
Senaryo: `status=running, detail="waiting_for_user"` ve `summary` gecersiz (orn. `""`, `0`, `{}`) geldiginde eski kod
`ON_HOLD/builder_stopped` yaziyordu; yeni kod `genel_terminal` uzerinden `ON_HOLD/result_unavailable` yaziyor.
Ikisi de terminal ve `WATCH` kumesinde (`:99`), dolayisiyla kapi/integrity acisindan atlatma YOK; ancak operator
"builder durdu" sinyalini kaybedip "sonuc yok" olarak gorebilir (teshis sinyali kaybi).
Oneri: `genel_terminal(card, output, detail)` seklinde `detail` gecirip gecersiz summary'de
`detail == "finished" ? result_unavailable : builder_stopped` yaz; boylece eski semantik korunur.

**D-2 — ORTA — superagent/03_briefs/D-231_REPORT.md, superagent/04_docs_memory_context/qa_reports/D-231-review.json**
Senaryo: Incelenen SHA `d78c828` agacinda builder raporu ve bagimsiz review kaydi yok
(`git ls-tree -r --name-only d78c828 | grep -i "D-231"` yalniz BRIEF + allowlist dondurdu; `qa_reports/` altinda yalniz `D-231.json`).
Allowlist bu iki dosyayi `unfrozen` olarak beyan ediyor, yani kayitlarin PR'da olmasi bekleniyor. Kapi fail-closed oldugu icin
bu bir kapi atlatma DEGIL (review kaydi yoksa `gate` yesil olamaz), fakat "kayit = inceleyicinin bayt degismemis ciktisi"
zinciri bu SHA uzerinde kurulamiyor; okudugum rapor commit'lenmemis calisma-agaci icerigi.
Oneri: rapor + review kaydi kapanis commit'inde eklenip `reviewed_sha` bu delta commit'ini (d78c828) gosterecek sekilde
kayit uretilsin; gate ancak bundan sonra yesil alinsin.

**D-3 — DUSUK — tools/office_pilot.py:426-427, 404-412**
Senaryo: Cagri kosulu artik `is not None` ile gevsek; tum tip/bosluk dogrulamasi `genel_terminal` icinde. `genel_terminal`
`record()` cagirmadan erken donerse (gelecekteki bir degisiklikte) `evaluate()` yine de `True` doner ve kart
`IN_PROGRESS`te sessizce kalir (hata yutma). Su anki kodda bu yol yok (her iki dal da `record` cagiriyor), yani
mevcut davranis dogru; risk regresyon riskidir.
Oneri: `genel_terminal` `bool` dondursun; `evaluate()` `if not genel_terminal(...): record(card, "ON_HOLD", "result_unavailable")`
seklinde sonucu kontrol etsin (tek-nokta garantisi mekanik olsun).

### Beyan edilen capability gap'ler
`D-231_BRIEF.md` iki gap'i acikca beyan ediyor: `genel_serit_readonly_zorlanmiyor` ve `prompt_injection_kontrolu_yok`.
Beyan durust ve eksiksiz gorunuyor; telafi olarak one surulen "yetki genislemesi yok + zincir-terminal operator_review"
kismen dogru: zincir-terminal kisiti mekanik olarak olculuyor (`:238-247`, `:275`, `:386-387`), read-only zorlamasi ise
mekanik degil (yalniz prompt beyani) — bu dogru beyan edilmis. `submit_general` govdesini bu turda okumadim -> UNVERIFIED.

## C) Sonuc

YUKSEK: 0 ORTA: 1 DUSUK: 2

Incelenen tam SHA: d78c8286d7e5edd6a26833386d0002eddc7c2bff (base origin/master; delta tabani aaf7aeea031c6705020aa65d0fa72c13804364f6)

Merge tavsiyesi: Delta'da YUKSEK bulgu yok, fail-open yok, korunan kapi girdileri degismemis -> kod degisikligi
guvenlik acisindan kabul edilebilir. Ancak D-2 kapanmadan (builder raporu + `qa_reports/D-231-review.json` incelenen
commit'te yok) `gate` zaten yesil olamaz; merge icin once kayitlarin commit'lenmesi, sonra bu delta review'inin
`reviewed_sha=d78c828...` ile kayda gecirilmesi gerekir. D-1 ve D-3 kapanis oncesi duzeltilmeli (dusuk, bloklamaz).

## D) KANIT

komut: git diff --name-status aaf7aeea031c6705020aa65d0fa72c13804364f6..d78c8286d7e5edd6a26833386d0002eddc7c2bff | exit: 0
komut: git log --oneline -5 d78c8286d7e5edd6a26833386d0002eddc7c2bff | exit: 0
komut: git diff aaf7aeea031c6705020aa65d0fa72c13804364f6..d78c8286d7e5edd6a26833386d0002eddc7c2bff -- tools/office_pilot.py | exit: 0
komut: grep -n "genel_terminal\|def evaluate\|TASK_GEN\|summary" tools/office_pilot.py | head -60 | exit: 0
komut: sed -n '380,460p' tools/office_pilot.py | exit: 0
komut: sed -n '230,300p' tools/office_pilot.py | exit: 0
komut: grep -n "WATCH =\|DELIVERY =\|^def record" -A8 tools/office_pilot.py | exit: 0
komut: grep -n "O-[0-9]\|D-[0-9]\|Y-[0-9]\|N-[0-9]" superagent/03_briefs/D-231_INDEPENDENT_REVIEW.md | head -40 | exit: 1
komut: grep -n "summary" tools/test_pilot_genel.py | head -40 | exit: 0
komut: ls superagent/04_docs_memory_context/qa_reports/ | grep -i 231 | exit: 0
komut: git log -1 --format=%B d78c8286d7e5edd6a26833386d0002eddc7c2bff | exit: 0
komut: grep -n "O-[0-9]\|D-[0-9]\|Y-[0-9]\|KAPANDI\|KISMEN\|ACIK" superagent/03_briefs/D-231_REPORT.md | head -40 | exit: 0
komut: git ls-tree -r --name-only d78c8286d7e5edd6a26833386d0002eddc7c2bff | grep -i "D-231" | exit: 0
komut: grep -n "office_pilot\|office_control\|ci_verify\|ci_protected" scripts/ci_protected_paths.txt | exit: 0

---
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu, tam+5-delta zinciri)
builder_model: devin/swe-2.1
