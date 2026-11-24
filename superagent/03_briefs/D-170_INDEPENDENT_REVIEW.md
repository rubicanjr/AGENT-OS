# D-170 Bagimsiz Inceleme (VERIFIER)

| Alan | Deger |
|---|---|
| Karar | D-170 TESLIM_SCRIPTI (`tools/teslim_plan.py` + `scripts/teslim.ps1`) |
| Dal | `d-170-teslim-scripti` (PR #20) |
| Incelenen SHA | `d5da93b589f2de7e93eecc9e03d9881b47f3ccc9` |
| Taban | `origin/master` (`75ef3a8`) |
| Reviewer | claude (VERIFIER) |
| Builder | devin |
| Tarih | 2026-11-24 |
| Karar | **APPROVE** — YUKSEK 0 / ORTA 0 / DUSUK 2 |

---

## §0 ROL NOTU (beyan)

**Bu kararin brief'ini (`D-170_BRIEF.md`) ben yazdim; kod sonrasi bagimsiz incelemeyi de ben yapiyorum.** Dolayisiyla "spesifikasyon dogru muydu?" sorusu bu incelemede bagimsiz bir gozle sinanmamistir; yalniz "kod spesifikasyona ve AGENT OS ilkelerine uyuyor mu?" olculmustur.

Bu, D-167 O-2 ve D-168 §0 ile **ayni yinelemeli durumdur** (ucuncu tekrar). Kalici onlem onerisi: brief yazari ile kod sonrasi reviewer'in ayrilmasi ya da brief'in kod oncesi ikinci bir gozle (human ya da ayri model) onaylanmasi. Bu oneri kullanici karari gerektirir, bu incelemenin kapsaminda degildir.

---

## §1 Kapsam ve korunan yol belirlemesi

`origin/master...HEAD` delta (8 yol):

| Durum | Yol |
|---|---|
| M | `scripts/ci_regression.txt` |
| A | `scripts/office_verifier_d170.ps1` |
| A | `scripts/teslim.ps1` |
| A | `superagent/03_briefs/D-170_BRIEF.md` |
| A | `superagent/03_briefs/D-170_REPORT.md` |
| A | `superagent/03_briefs/D-170_allowlist.json` |
| A | `superagent/04_docs_memory_context/qa_reports/D-170.json` |
| A | `tools/teslim_plan.py` |

**Korunan yol belirlemesi:** `ci_protected_paths.txt` (base'den okundu) `scripts/**` desenini icerir. `scripts/teslim.ps1` ve `scripts/ci_regression.txt` bu desene girer -> **PR guvenlik-kritiktir**, bagimsiz review kaydi zorunludur ve reviewer yalniz `claude` ya da `human` olabilir (`ci_gate.py` satir 325). Bu kayit o sarti karsilar.

`scripts/office_verifier_d170.ps1` sablonla bayt-esit oldugu icin (§5) AGENTS.md Faz A/5 geregi tek basina korunan yol tetikleyicisi SAYILMAZ; ancak yukaridaki iki yol zaten tetikliyor.

Degisen 8 yolun tamami `D-170_allowlist.json` `unfrozen` listesinde (§7).

---

## §2 SHA256 ve satir sayisi dogrulamasi

Devin raporundaki olcumler bu oturumda `d5da93b` agacinda yeniden olculdu:

| Yol | Satir | SHA256 (ilk 16) | Rapor ile |
|---|---|---|---|
| `tools/teslim_plan.py` | 194 | `a17e992e25d025b0` | ESIT |
| `scripts/teslim.ps1` | 47 | `2a921117daed6151` | ESIT |
| `scripts/office_verifier_d170.ps1` | 113 | `b783b766e467b85b` | ESIT |
| `superagent/03_briefs/D-170_BRIEF.md` | 189 | `c53bc6d538078cd4` | ESIT |
| `superagent/03_briefs/D-170_allowlist.json` | 65 | `b6e21b367e356071` | ESIT |
| `scripts/ci_regression.txt` | 15 | `22b8016cbd9fc552` | ESIT |

Tam SHA256'lar (bu oturumda `sha256sum` ile olculdu):

```
a17e992e25d025b082eea251b10ac2a14c9d8f9339013bd694cc77377600e6a8  tools/teslim_plan.py
2a921117daed6151d1d660f938aee5ee0da3244197c6dbe7c139b6cf23bf6022  scripts/teslim.ps1
b783b766e467b85bc3d10e481d599710f4ee4312015683b104879f131735155b  scripts/office_verifier_d170.ps1
c53bc6d538078cd4967a25545ee4ad798b14c1c7a4b5b72eb8dba2bf1cf7d2cd  superagent/03_briefs/D-170_BRIEF.md
b6e21b367e35607112de786744da225466db6fc7e9f3551e6b2d3d104487accb  superagent/03_briefs/D-170_allowlist.json
22b8016cbd9fc5523c7318bf2bce89c3cb17211cc370960de8c4c0507927eb6f  scripts/ci_regression.txt
```

6/6 olcum raporla esit. Rapor uydurma olcum icermiyor.

---

## §3 `tools/teslim_plan.py` (194 satir, stdlib-only)

Olculen davranislar:

| Kontrol | Olcum | Sonuc |
|---|---|---|
| Self-test | `python3 tools/teslim_plan.py --self-test` -> `TESLIM_PLAN SELFTEST PASS (22/22)`, exit 0 | PASS |
| `subprocess.run` sayisi | 4 (`git status`, self-test `git init`, self-test `powershell teslim.ps1`, R12 kaynak kontrolu) | beklendigi gibi |
| Keyfi shell | `shell=True` yok; argv listesi kullaniliyor (T15) | PASS |
| JOURNAL muafiyeti | satir 78 `if path == JOURNAL: continue` (TRAP-D170-C: ne eklenir ne reddedilir) | PASS |
| Yol guvenligi | `SAFE_RE` ile tek satira guvenle yazilamayan yol reddedilir (R16: cift tirnak, ASCII disi, ters bolu, son bosluk, satir sonu) | PASS |
| `AD` kurali | indekse eklenmis + calisma agacinda silinmis -> ihlal (R20); eklenirse indeks kaydi kaybolacagi icin fail-closed | PASS |
| Cakisma (UNMERGED) | `DD AU UD UA DU AA UU` -> ihlal | PASS |
| unfrozen disi yol | ihlal, exit 1 | PASS |
| `.git` yoksa | exit 2, **ust depoya tirmanmaz** (R18) | PASS |
| Gecersiz karar kimligi | exit 2 (R19) | PASS |
| Gonderme/PR | R21: `teslim.ps1` icinde yorum disi `git push`/`gh` YOK (harf ve `.exe` farki dahil olculur) | PASS |
| Limit | allowlist 230, olculen 194, **pay 36** (INC-06) | PASS |

**Not (olculmeyen):** `--self-test` ciktisi `[BILGI] W1-W8 ... yalniz Windows'ta kosar; bu kosuda OLCULMEDI` satirini basiyor. Bu incelemenin olcumu Linux'ta yapildi; W1-W8 **bu incelemede olculmedi**.

---

## §4 `scripts/teslim.ps1` (47 satir)

Linux'ta `*.ps1` kosmaz. Asagidaki tespitler **kod okumasi** (dosya:satir) ile yapildi; calisma zamani davranisi yalniz CI windows job'unda (parse + verifier dry-run) dogrulanir. **Gercek masaustunde kosulmadi** (AGENTS.md §5 beyani).

| Kontrol | Yer | Sonuc |
|---|---|---|
| `Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)` | satir 1 | PASS (INC-01) |
| Parametre siniri | satir 14: `$args.Count -gt 2`, `^D-[0-9]{3}\z`, mesajda `"` ve `\` yasak | PASS |
| Plan ciktisi self-validation | satir 24: yol sayisi `TESLIM_PLAN PASS plan=N` ozetiyle **bire bir** uyusmali + her yol guvenli karakter araliginda; aksi halde exit 2, **hicbir sey eklenmez** | PASS |
| Dal kurali (fail-closed) | satir 28: `^d-NNN-[A-Za-z0-9._/-]+\z`; uyusmazsa DUR, script dal **acmaz/degistirmez** | PASS |
| Onay kanali | satir 31: `[Console]::IsInputRedirected` -> onay yalniz klavyeden; yonlendirilmis girdide DUR | PASS |
| Yol enjeksiyonu | satir 36/38: `git --literal-pathspecs add/commit -- $yol`; yol asla desen ya da secenek olarak yorumlanmaz | PASS |
| `git add -A` yok | yalniz `$yol` listesi (AGENTS.md Faz C sarti) | PASS |
| on_kontrol | satir 41-42: ciktisi aynen gosterilir, `exit=` yazilir, **engel degil** (kapanmamis kararda dogasi geregi FAIL verir) | PASS (bilincli) |
| Gonderme | satir 46: `Write-Host ('git push origin ' + $dal)` — dosyadaki **tek** `git push` gecisi ve yalnizca ekrana yazim; script push ETMEZ, PR ACMAZ | PASS |
| Limit | allowlist 70, olculen 47, pay 23 | PASS |

Sira dogru: `git add` (36) -> `git commit` (38) -> `on_kontrol` (41). `on_kontrol` git nesnelerini okudugu icin commit'ten SONRA kosmasi gerekir; kod bu sirayi tutuyor.

---

## §5 `scripts/office_verifier_d170.ps1` (113 satir)

`python3 scripts/verifier_copy_check.py` -> `COPY_CHECK PASS`, exit 0:

```
[OK] sablonla bayt-esit (sablon D-139 -> D-170): scripts/office_verifier_d170.ps1
OZET sablon=office_verifier_d139.ps1 esit_kopya=10 kapsam_disi=10
```

Dosya, `scripts/office_verifier_d139.ps1` sablonunun `D-139` -> `D-170` ikamesiyle **bayt-esittir**. AGENTS.md Faz A/5 ve D-161 sarti karsilanir; `-DryRun` / `-BaseRef` destegi ve D-161 journal fail-closed davranisi sablondan devralinir.

**Duzeltme (bu incelemenin kendi hatasi):** Bu dosyayi ilk taslakta "D-129 oruntusu" olarak yazmistim; olcum sablonun **D-139** oldugunu gosterdi. Ad bellekten yazilmisti, olcumle duzeltildi (AGENTS.md §2.8).

Limit: allowlist 115, olculen 113, **pay 2** — dar. Dosya sablona bayt-bagli oldugu icin bagimsiz buyumesi mumkun degil; bu nedenle bulgu olarak yazilmadi, ancak sablon buyurse tum kopya limitlerinin birlikte artirilmasi gerekir (bilgi).

---

## §6 `scripts/ci_regression.txt` (15 satir)

- `origin/master`'a gore delta: **tek satir** `+teslim_plan 22` (15. satir). Onceki 14 satir degismedi.
- Olculen: satir 15 = `teslim_plan 22`; self-test gercek olcumu 22 -> taban esit, zayiflatma yok.
- `ci_gate.py` "regresyon listesi base'in ust kumesi, asgari OK sayilari dusmedi" sartini karsilar.
- **Sira dogru:** taban satiri review'dan ONCE eklendi; D-168 O-1'deki "review sonrasi regresyon satiri -> delta review" gecikmesi bu kararda tekrarlanmadi.

---

## §7 `superagent/03_briefs/D-170_allowlist.json` (65 satir)

- `decision` = `D-170`, sema D-129 (`decision, unfrozen, unfreeze_scope, limits, frozen, tests`).
- `unfrozen`: 12 yol. Degisen 8 yol + kapanis yollari (`DECISION_LOG.md`, `D-170_REPORT.md`, `D-170_INDEPENDENT_REVIEW.md`, `D-170-review.json`, `D-170-verify.jsonl`) listede.
- **`qa_reports/D-170-review.json`** listede (`.jsonl` degil, `.json`) -> `ci_gate.py` satir 310'un bekledigi yol ile esit. Bu kayit allowlist ihlali uretmez.
- `unfreeze_scope` anahtarlari `unfrozen` ile ortusuyor.
- `limits`: 3 yol icin olculdu (§3, §4, §5); hepsi limit altinda.

---

## §8 `D-170_REPORT.md` §5.4(b) duzeltmesi (son commit `d5da93b`)

Duzeltilen cumle: `teslim.ps1`'in `20110d8` surumunde **onek kurali (`d-NNN-`) VARDIR**; eksik olan ad kismindaki **karakter siniridir**. Bunu yalniz W8 olcer (W7 onek kuralini olcer ve o surumde gecer), W8 ise yalniz Windows'ta kosar. Bu bilesim (eski `teslim.ps1` + bugunku testler) Windows'ta **kosulmadi**; W8'in orada FAIL verecegi kod okumasiyla beklenir ama **olculmedi**, ve Windows'ta OK sayisi tabani yoktur.

Kod okumasiyla karsilastirildi: ifade dogrudur ve olculmeyeni olculmus gibi sunmuyor. Durust sinir beyani. KABUL.

---

## §9 Bulgular

### DUSUK — R-D170-D-1: Brief 189 satir commit edildi, ozgun metin 207 satirdi

Brief yapistirma kanaliyla iletildigi icin markdown kirpildi; repoya 189 satir girdi. Icerik bu incelemede okunarak dogrulandi, anlam kaybi tespit edilmedi. Devin raporunda da beyan edilmis.

**Kalici onlem:** brief'ler dosya olarak (ek) iletilmeli, sohbete yapistirilarak degil. (D-167/D-168'de de gorulen kanal sorunu.)

### DUSUK — R-D170-D-2: Brief "26 *.ps1" diyor, `origin/master`'da 27

Olculdu: `git ls-tree -r --name-only origin/master | grep -c '\.ps1$'` -> **27**. Brief 26 yaziyor. Brief yazildiktan sonra master ilerledi; brief metni eski sayimda kaldi. Kod etkisi yok.

### Bulgu olmayan, pozitif: brief'te istenmeyen uc fail-closed iyilestirme

Devin brief kapsaminin otesinde, hepsi **fail-closed yonde** uc koruma ekledi:

1. **`[Console]::IsInputRedirected`** (satir 31) — onayin boru/yonlendirme ile otomatiklestirilmesini engeller. Brief yalniz "EVET yaz" diyordu; bu olmadan `echo EVET | teslim.ps1` calisirdi.
2. **`--literal-pathspecs`** (satir 36/38) — yolun git deseni ya da secenek olarak yorumlanmasini engeller.
3. **Plan ciktisi self-validation** (satir 24) — yol sayisi plan ozetiyle bire bir uyusmazsa hicbir sey eklenmez; `teslim_plan.py` ile `teslim.ps1` arasindaki ayristirma sapmasini yakalar.

Ucu de brief'in niyetini zayiflatmadan sikilastiriyor. Kabul edilir ve kayda gecirilir.

### GOZLEM (bulgu degil) — G-1: arac, kararla ilgisiz izlenmeyen yollari YOK SAYMAZ, REDDEDER

Bu kapanisin kendi teslimi sirasinda VERIFIER makinesinde olculdu. Calisma agacinda kararla ilgisiz iki izlenmeyen yol vardi (`.serena/` arac onbellegi ve `superagent/00_charter/REVIEW.md` — kendi karari bekleyen dosya). `teslim_plan.py D-170` ciktisi:

```
[IHLAL] unfrozen'da yok: .serena/
[IHLAL] unfrozen'da yok: superagent/00_charter/REVIEW.md
[FAIL] 2 ihlal; plan URETILMEDI          exit 1
```

Bu **spesifikasyona uygundur** (brief'in istedigi fail-closed davranis; sessizce disarida birakmak yerine operatore gosterir) ve bu nedenle Devin'e bulgu olarak yazilmamistir. Ancak pratik sonucu kayda gecirilmelidir: **repoda rutin izlenmeyen artefakt bulundugu surece arac plan URETMEZ.** `office_events.jsonl` muafiyeti (TRAP-D170-C) dogru calisti — journal `M` durumunda oldugu halde ne plana girdi ne ihlal uretti.

Secenekler (kullanici karari, bu kararin kapsami disi): (a) `.serena/` gibi arac onbelleklerini `.gitignore`'a eklemek — `.gitignore` korunan yol (`.*`), ayri karar gerekir; (b) araca "ilgisiz izlenmeyen yolu ihlal degil UYARI say" kipi eklemek — fail-closed'i zayiflatir, onerilmez; (c) mevcut davranisi korumak ve teslim oncesi agaci temizlemek.

Bu kapanis commit'i bu nedenle `teslim.ps1` ile degil, acik yol listeli duz `git add`/`commit` ile yapilmistir (AGENTS.md Faz C: `git add -A` YOK).

### Ayrica: brief kusurlarinin builder tarafindan yakalanmasi

Devin, brief'teki uc kullanilabilirlik kusurunu (verify-kayit yolunun plani bloklamasi; dal uyusmazliginda uyar-ve-devam et davranisinin commit'leri ortada birakmasi; `on_kontrol`'un engelleyici adim olmasi) tespit etti ve kullanici onayiyla duzeltti. Bu, §0'daki "brief bagimsiz goz gormedi" eksigini **kismen** telafi eder; tam telafi degildir cunku bulgular kodlama sirasinda, tasarim incelemesiyle degil, ortaya cikti.

---

## §10 Beklenen CI durumu

`d5da93b`'de `gate` job'unun FAIL vermesi **beklenir** ve bu bir kod sorunu DEGILDIR:

- `DECISION_LOG.md`'de `| **D-170** |` satiri yok -> "karar KAPANMAMIS" (`ci_gate.py` satir 374).
- `qa_reports/D-170-review.json` yok -> "bagimsiz review kaydi var" kontrolu FAIL (satir 312).

Her ikisi de bu incelemenin **kapanis ciktilaridir**. Kapanis commit'i (review kaydi + review raporu + DECISION_LOG satiri) eklendikten sonra gate'in yesile donmesi beklenir; uc dosyanin tamami `ci_gate.closing(170)` kumesindedir, bu yuzden DELTA REVIEW tetiklemez.

---

## §11 Karar

| Kategori | Sayi |
|---|---|
| YUKSEK | 0 |
| ORTA | 0 |
| DUSUK | 2 |

**APPROVE.**

Gerekce: teslim araci salt-okur plan + acik onay + yalniz plan yollari commit zincirini fail-closed kuruyor; push ve PR yetkisi kullanicida kaliyor; olculen her SHA256 ve satir sayisi raporla esit; self-test 22/22 bagimsiz kosuldu; verifier sablona bayt-esit; limitlerde pay var; regresyon tabani zayiflamadi. Iki DUSUK bulgu brief metni ile ilgilidir, kod davranisini etkilemez.

**Olculmeyen (beyan):** `scripts/teslim.ps1` ve `scripts/office_verifier_d170.ps1` calisma zamani davranisi Linux'ta kosulamaz; bu incelemede kod okumasi + sablon bayt karsilastirmasi ile degerlendirildi. W1-W8 Windows testleri bu incelemede OLCULMEDI; CI windows job'u parse + dry-run dogrulamasini yapar, gercek masaustu kosusu ayridir.

---

## §12 Bu incelemede kosulan olcumler

```
python3 tools/teslim_plan.py --self-test          -> TESLIM_PLAN SELFTEST PASS (22/22), exit 0
python3 scripts/verifier_copy_check.py            -> COPY_CHECK PASS, exit 0 (esit_kopya=10)
python3 scripts/limit_scan.py tools/teslim_plan.py -> LIMIT_SCAN PASS (230/194, pay 36)
python3 scripts/limit_scan.py scripts/teslim.ps1   -> LIMIT_SCAN PASS (70/47, pay 23)
git diff --name-status origin/master...HEAD        -> 8 yol (1 M, 7 A)
git ls-tree -r --name-only origin/master | grep -c '\.ps1$' -> 27
sha256sum (6 dosya)                                -> rapor ile 6/6 esit
teslim_plan.plan("D-170") gercek agac durumuyla     -> TESLIM_PLAN FAIL, 2 ihlal, exit 1 (§9 G-1)
python3 scripts/review_precheck.py D-170 (kapanis commit'i uzerinde) -> CI_GATE PASS / PRECHECK PASS, exit 0
```
