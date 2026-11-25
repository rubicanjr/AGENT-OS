# D-174 BAGIMSIZ REVIEW — EVAL_TASK_RUNNER (gorev seti kosucusu iskeleti)

- **Karar:** D-174 · **Reviewer:** `claude` (ARCHITECT/VERIFIER) · **Builder:** `deepseek`
- **Incelenen SHA:** `7e36cf05a502aab39882530718b89e948b6dd5ec`
- **Taban:** `master @ ece880fb4082f3ca637bf3a6f042b36b36d61554` (`merge-base --is-ancestor` = EVET)
- **PR:** #24 · **Tarih:** 2026-11-25
- **Karar:** **APPROVE** — yuksek 0, orta 4, dusuk 3

Her sayi bagimsiz calisma agacinda (`git worktree`, detached `7e36cf0`) yeniden olculdu.
Olculmeyenler §6'da.

---

## 1. Durma kosullari ve TRAP'ler

| Kosul | Olcum | Sonuc |
|---|---|---|
| TRAP-A `superagent/05_skills/eval/**` degisti mi | `git diff --name-only ece880f..7e36cf0` -> bu yol **yok** | UYULDU |
| TRAP-B canli model / ag / anahtar | S10 kaynak taramasi `bulunan=0`; kendi okumam: `import hashlib, json, os, re, shutil, sys, tempfile` — ag modulu yok, `subprocess` yok, `os.environ` yok. HEAD **`.git` dosyalarindan** okunuyor (alt arac cagrilmiyor) | UYULDU |
| TRAP-C `measurement_status` degisti mi | `NOT_RUN` (degismedi); arac dosyaya yazmiyor (S11) | UYULDU |
| TRAP-D `ci_regression.txt` adi cozuluyor mu | Eklenen satir `eval_task_runner 15`; `tools/eval_task_runner.py` **var**; `--self-test` exit 0, 15 `[OK]`. Mevcut 16 satirin hicbiri degismedi (17 satir) | UYULDU |
| TRAP-E `tools/eval_runner.py` degisti mi | diff'te **yok** | UYULDU |
| `DECISION_LOG` Faz B'de degisti mi | diff'te **yok** (G18 guvenli) | UYULDU |

## 2. Bagimsiz olcumler

| Olcum | BUILDER beyani | Benim olcumum | Uyum |
|---|---|---|---|
| `eval_task_runner.py --self-test` | 15/15 | **SELFTEST PASS (15/15)**, exit 0 | EVET |
| Satir sayisi | 312 | **312** | EVET |
| `limit_scan` eval_task_runner | 312/320 pay=8 | **312/320 pay=8** PASS | EVET |
| `limit_scan` ci_regression | 17/20 | **17/20 pay=3** PASS | EVET |
| `limit_scan` verifier_d174 | 113/115 | **113/115 pay=2** PASS | EVET |
| `ci_gate.py --self-test` | 68/68 | **68/68** | EVET |
| `verifier_copy_check` | — | **esit_kopya=14, COPY_CHECK PASS** | — |
| `ci_regression.txt` blob satir sonu | — | **CR=0, 17 satir** (CRLF bulasmasi YOK) | — |
| Gercek degisiklik (dogru tabana gore) | — | **7 dosya, 935 ekleme, 0 silme** | — |

BUILDER'in bildirdigi hicbir sayi yanlis cikmadi.

## 3. Bagimsiz mutasyon testleri

Her mutasyon kaynaga uygulandi (kalip sayisi 1 olarak dogrulandi), self-test kosuldu, dosya geri yuklendi.

| # | Mutasyon | Olculen |
|---|---|---|
| MUT-1 | `mock_kolu` puan uretsin (`puan: 5`) | S7 + S8 FAIL — **YAKALANDI** |
| MUT-2 | `status_of` hep `MEASURED` donsun | S8 FAIL — **YAKALANDI** |
| MUT-3 | sema ihlalinde `return 1` -> `return 0` | S12 FAIL — **YAKALANDI** |
| MUT-4 | rubrik anahtar kontrolu `if keys != {...}` -> `if False` | **15/15 GECTI — YAKALANMADI** (R-D174-O-1) |
| MUT-5 | STALE karsilastirmasi -> `elif True` | **15/15 GECTI — YAKALANMADI** (R-D174-O-2) |

5 mutasyonun 3'u yakalandi.

## 4. Tasarim degerlendirmesi

- **Saflik gercek.** Agi degil, alt araci bile kullanmiyor: HEAD `.git/HEAD` + ref dosyasi + `packed-refs`
  okunarak cozuluyor, `gitdir:` yonlendirmesi (worktree) dahil. `subprocess` hic yok.
- **Puan uretmeme sozlesmesi kodda kilitli.** `mock_kolu` `puan: None` sabitliyor, `status_of` buradan
  `NOT_RUN` turetiyor; MUT-1 ve MUT-2 ikisini de yakaliyor.
- **`status_of` uclusu `tools/eval_runner.py:39-42` ile ayni semantikte** — iki arac ayri ama durum dili ortak.
- **STALE bir FAIL degil beyan.** Dogru karar: bayatlik olculup raporlaniyor, exit kodunu etkilemiyor.
- **Determinizm kurulmus:** `sorted()` anahtarlar, `set` uzerinde iterasyon yok; S9 bayt-esitligi olcuyor.
- **ARCHITECT errata'si dogru uygulanmis:** `kaynak` bos olabilir (18/3 raporlaniyor), rubrik **anahtarlari**
  denetleniyor. BUILDER ayrica S13/S14/S15'i kendisi ekledi (brief asgariydi).

## 5. BULGULAR

### YUKSEK: 0

### ORTA

**R-D174-O-1 — rubrik anahtar denetleyicisi test edilmiyor (bagimsiz bulgu)**
MUT-4: `rubrik_ihlal` icindeki `if keys != {"5", "3", "0"}` kosulu `if False` yapildiginda **15/15 gecer**.
S4 yalnizca *bugunku verinin temiz oldugunu* dogruluyor; *denetleyicinin calistigini* degil. S12'nin bozuk
fikstur'u `rubrik` alanini tamamen kaldiriyor, yani **yanlis anahtar kumesi** yolu hic kosulmuyor.
Sonuc: ileride `{"10","5","0"}` anahtarli bir gorev eklenirse arac sessizce gecirir.
**Oneri:** S4'e, anahtarlari bozulmus gecici bir fikstur ekle (`{"10","5","0"}`) ve `exit 1` bekle.

**R-D174-O-2 — STALE mantiginin SIFIR test kapsami (bagimsiz bulgu)**
MUT-5: `elif sha_of(base) and head.startswith(sha_of(base))` kosulu `elif True` yapildiginda **15/15 gecer**.
Brief §4.5 STALE'i zorunlu kildi ve bugun dogru calisiyor (`STALE: EVET`), ama hicbir iddia onu olcmuyor.
Kirilirsa arac sonsuza dek `STALE: HAYIR` der ve **bayat gorev setiyle olcum yapilir** — STALE'in engellemek
icin var oldugu hatanin ta kendisi. Bu, D-173'teki R-D173-O-2 ile **ayni orunudur**: her iki kararda da test
edilmeyen sey, brief'in en onemli saydigi davranisti.
**Oneri:** iki iddia — (a) `olcum_tabani` HEAD'e esitlenmis gecici fikstur -> `STALE: HAYIR`;
(b) farkli SHA -> `STALE: EVET`. Limit pay 8 oldugu icin sikisik; gerekirse limit artirimi beyan edilir.

**R-D174-O-3 — dal bayat tabandan kesildi (SUREC hatasi; ARCHITECT/COMMITTER)**
Dal `630467a` uzerinde acilmisti; `ece880f` (D-173 squash merge) dalda yoktu. O hâliyle merge edilseydi
**D-173'un tamami geri alinirdi** (brief, review, rapor, allowlist, QA kayitlari, `office3d_anim.js` A* kodu,
DECISION_LOG satiri). Kok neden: Faz A komutlarinda `git fetch` / `git pull --ff-only` adimini **ben** atladim —
ustelik D-172'de birebir ayni hata yasanmis ve "dal + HEAD'i dogrula" kalici onlemi kaydedilmisti.
**BUILDER bunu bagimsiz olarak buldu** (`esit_kopya` 14/13 farkinin kok nedenini arastirirken) ve rapora yazdi.
Duzeltildi: `git merge origin/master` -> `7e36cf0`; `ancestor_ok=True`; dogru tabana gore diff
**7 dosya / 935 ekleme / 0 silme**.
**Kalici onlem:** her Faz A komut bloğu `git fetch origin` + `git pull --ff-only` ile baslayacak ve
dal acildiktan sonra `git merge-base --is-ancestor origin/master HEAD` dogrulamasi yapilacak.

**R-D174-O-4 — model kimligi kayitli degil; saglayici oturum icinde modeli DEGISTIRDI (yonetisim)**
Rapor builder'i yalniz `deepseek` olarak yaziyor; **surum yok**. Olculen gercekler:
(a) kullanilan model `deepseek-ai/deepseek-v4.1-flash`, akil yurutme seviyesi `High`;
(b) saglayici 410 dondu: *"has reached its end of life on 2026-11-16T08:00:00Z"* — yani model **9 gundur EOL**;
(c) harness oturum icinde **sormadan** `deepseek-ai/deepseek-v4.1-flash -> z-ai/glm-5.3-flash` takasi yapti,
efor `High` -> `Default` dustu.
**Atif bu kararda temiz:** son dosya yazimi `15:20:28`, model takasi `~15:26`; GLM **hicbir commit atmadi**
(dal ucu takastan once `1f67540`'ti). Ama kayit bunu gostermiyor.
Bu, raporun **E9** maddesidir (surum pinleme + model degisiminde canary). Build ortasinda olsaydi PR'da hangi
satirin hangi modele ait oldugu **belirlenemezdi**.
**Oneri (D-175):** model kimligi + surumu + efor seviyesi her Faz B raporunda zorunlu alan; oturum icinde
degisirse **durma kosulu**.

### DUSUK

**R-D174-D-1** — `sha_of` ilk hex eslesmesini alir (`SHA_RE = [0-9a-f]{7,40}`). `olcum_tabani` bugun
`"master @ a11c484"` oldugu icin dogru calisiyor; icinde baska bir hex dizisi bulunan bir deger
(or. `"deadbeef @ a11c484"`) yanlis SHA secerdi. Bugun etkisiz.

**R-D174-D-2** — `dolu()` sayilar icin `isinstance(v, (int, float))` dondurur, yani `0` da "dolu" sayilir.
Su an yalniz `sinif` alani icin cagriliyor (string), etkisiz. Ileride sayisal alana uygulanirsa hatali olur.

**R-D174-D-3** — `qa_reports/D-174.json` -> `dogruluk: 3`, gerekcesi *"bagimsiz review YOK"*. Bu review ile
kosul degisti ama QA Faz B artefakti oldugu icin guncellenmeyecek. Kayit sirayi dogru yansitiyor; not amacli.

## 6. OLCMEDIKLERIM (durustluk beyani)

- `bash scripts/ci_verify.sh` tam kosumunu **ben yapmadim**. TRAP-D icin belirleyici olani ayri olctum:
  modul yolu cozuluyor (`tools/eval_task_runner.py` var), `--self-test` exit 0 ve tam **15** `[OK]` basiyor,
  asgari esik `15`. CI'in ubuntu/windows job'lari bunu kendi kosacak.
- **Arac gercek bir model kosmadi ve kosmamalidir** (TRAP-B). Dolayisiyla "olcum isliyor mu" sorusu bu
  kararda **cevaplanmadi** — kapsam zaten iskelet. `measurement_status` `NOT_RUN` kaliyor.
- Gorev setinin **icerigini** denetlemedim (gorevler bugunku agaca gore hâlâ gecerli mi). STALE bunu
  *isaret ediyor*, cozmuyor. `tasks_public.json` `olcum_tabani = master @ a11c484`, HEAD `7e36cf0` -> **STALE**.
- `hidden_manifest.json` **acilmadi** (ne BUILDER ne reviewer tarafindan). Oturum export taramasi
  (`hidden_manifest`, `05_skills.eval`) **0 eslesme** vermisti.

## 7. KARAR

**APPROVE.** Yuksek bulgu yok. Bes TRAP'in besi de uyuldu; BUILDER'in her sayisi bagimsiz kosumda dogrulandi;
arac gercekten salt-okur ve saf (ag yok, alt arac yok, puan uretmiyor).

Dort ORTA bulgunun ikisi **test kapsami** (O-1, O-2 — benim mutasyonlarimla bulundu), biri **benim surec
hatam** (O-3, BUILDER buldu), biri **harness yonetisimi** (O-4, D-175'e tasiniyor).

**COMMITTER'a (Faz C):** DECISION_LOG satirinda su ucu beyan et — (1) dalin bayat tabandan kesilip
`ece880f` ile duzeltildigi, (2) builder modelinin `deepseek-v4.1-flash` (efor `High`) oldugu ve oturum
sonunda saglayicinin `glm-5.3-flash`'a takas yaptigi ama **hicbir commit'in GLM'e ait olmadigi**,
(3) `measurement_status`'un **`NOT_RUN` kaldigi** — bu karar olcum kosmadi, iskelet kurdu.
