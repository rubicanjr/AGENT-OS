# D-171 BRIEF — VERIFY_KAYDI_EMEKLILIGI + REVIEW_SOZLESMESI + SERENA_IGNORE

## KARAR ID

**D-171**. Olculdu: `DECISION_LOG.md`'de `D-171` gecmiyor (eslesme 0), `superagent/03_briefs/` altinda `D-171*` dosyasi yok (eslesme 0). Kullanilmamis en kucuk sonraki numara.

## ROL

| Rol | Kim | Not |
|---|---|---|
| ARCHITECT | claude | Bu brief'i yazdi |
| BUILDER | devin | Yalniz `unfrozen` yollara yazar |
| VERIFIER | GitHub Actions | ubuntu + windows + gate |
| **Bagimsiz reviewer** | **human (rubicanjr)** | **claude DEGIL — gerekce asagida** |
| COMMITTER | kullanici | Merge kullanicinin (§1b) |

**Reviewer neden `human`:** Bu kararin brief'ini claude yazdi **ve** kapsamdaki `REVIEW.md` dosyasinin metnini de claude yazdi. `REVIEW.md` tum gelecek incelemelerin kurallarini belirleyen dosyadir; yazarinin onu onaylamasi, D-167 O-2 / D-168 §0 / D-170 §0'da ucuncu kez bildirilen "brief yazari = reviewer" kusurunun dorduncu tekrari olur ve bu sefer en yuksek kaldirac noktasinda olurdu. `ci_gate.py` korunan yolda `reviewer` icin `claude | human` kabul eder (satir 325); bu kararda `human` kullanilacak. Review kaydinda `reviewer: "human"`, `session_url`: bos ya da `https://...` (gate satir 29: `^(https://\S+)?$`).

## HEDEF

Uc madde. Hicbiri kod degisikligi degil; dordu de korunan yol oldugu icin tam brief + bagimsiz review zorunlu.

**H1 — Verify kaydi maddesini emekliye ayir.** AGENTS.md §1b, verify kaydini zorunlu bir kapanis adimi sayiyor. Madde 13 karardir hic uygulanmadi. Kullanici karari (2026-11-24): **emekliye ayir.**

**H2 — `superagent/00_charter/REVIEW.md` repoya girsin.** Dosya diskte yazili, commit'lenmemis. 112 satir, her kurali gercek bir olaya dayali (D-149, D-152, D-160, D-167, D-168).

**H3 — `.serena/` `.gitignore`'a eklensin.** D-170 bagimsiz incelemesi §9 G-1: calisma agacindaki `.serena/` arac onbellegi `teslim_plan.py`'nin plan uretmesini engelliyor (olculdu: `[IHLAL] unfrozen'da yok: .serena/`, exit 1).

## KANIT

Hepsi bu brief yazilirken `origin/master` (`36a49bb`) uzerinde olculdu.

**H1 kaniti — madde neden olu:**

| Olcum | Komut | Sonuc |
|---|---|---|
| `--emit-record` kodu var mi | `grep -n "emit.record" scripts/ci_gate.py` | **VAR**: satir 9 (usage), 421 (`def emit_record`), 437, 475, 493 |
| Workflow onu cagiriyor mu | `grep -n "emit.record" .github/workflows/verify.yml` | **0 eslesme** |
| Repodaki son verify kaydi | `git ls-tree -r --name-only origin/master \| grep verify.jsonl` | **D-135** (D-116,117,118,121,122,123,124,125,129,134,135) |
| D-137'den beri karar sayisi | `DECISION_LOG.md` | **13** (D-137,138,139,145,149,150,151,152,160,161,167,168,170) — hicbirinde verify kaydi yok |
| Maddeyi emekliye ayiran satir | `grep -i "verify kaydi" DECISION_LOG.md` | **yok** (tek gecis D-129 errata'si) |

**ERRATA (Faz B, 2026-11-24, CI kaniti ile duzeltildi):** Yukaridaki tablonun 2. satiri (`verify.yml`'de 0 eslesme -> "workflow'a hic baglanmadi") **YANLIS IDI.** Yalniz `.github/workflows/verify.yml` greplenmis, CI zincirinin tamami hakkinda hukum verilmistir. Olcum (`grep -rn "emit-record" .github/workflows/ scripts/*.ps1 scripts/*.sh`):

| Olcum | Sonuc |
|---|---|
| `scripts/ci_verify.ps1` satir 82 | `if($env:CI_EVENT -ceq 'pull_request'){ python scripts\ci_gate.py --emit-record --from-env }` -> **MEKANIZMA BAGLI** |
| `scripts/ci_verify.sh` (ubuntu) | emit YOK — kayit yalniz **windows** job'unda uretilir |
| Gercek CI kaniti | PR #21 run `45457541668` windows log'u tam kaydi bastı: `{"decision_id": "D-171", "verdict": "PASS", ..., "record_sha256": "0dc97d2f..."}` + `VERIFY_RECORD_END` |

**Duzeltilmis kok neden:** Otomasyon **calisiyor** ve her PR kosusunda kaydi CI log'una basiyor. Olen sey **elle kopyalama adimidir**: BUILDER'in log satirini `qa_reports/D-NNN-verify.jsonl`'a aktarmasi 13 karardir yapilmadi. Bu, kullanicinin "emekliye ayir" kararinin gerekcesini **zayiflatmaz, guclendirir** (AGENTS.md §2.5 "kullaniciyi manuel isci yapma"): makine kismi zaten calisiyor, olen tam da insan kismi.

**EK BULGU (ayni olcumde):** `scripts/ci_gate.py` satir 431 `"builder_actor": "devin"` degerini **SABIT KODLAR**; dosyada hicbir yerde ezilmiyor (3 gecisin ikisi VFIELDS tanimi ve self-test). Yani uretilen her verify kaydi, gercek builder kim olursa olsun `devin` der. Bu kararin builder'i `claude`'dur ve CI'in bastigi kayit yine `devin` yazmistir. Kayit kullanilsaydi **yanlis atif** tasiyacakti. `ci_gate.py` donmus oldugu icin bu kararda duzeltilmedi; `[CAPABILITY_GAP: emit_record_builder_actor_sabit]` olarak beyan edildi.

Kok neden (duzeltilmis): mekanizmanin makine kismi D-139'da yazildi ve **bagli**; elle kopyalama adimi hic isletilmedi.

**H1 kaniti — maddenin AGENTS.md'deki ayak izi:** `verify kaydi` / `emit-record` gecen **5 satir**: `21`, `33`, `35`, `78`, `109`. AGENTS.md: 136 satir, 15402 bayt.

**H2 kaniti:** `superagent/00_charter/REVIEW.md` `origin/master`'da **YOK** (yeni dosya). Diskte 5466 bayt, 112 satir, 9 bolum: kapsam/beyan, kimlik degerleri git'ten, her sayi bir komuttan, arayuzu once oku, ikincil etki, AGENT OS'a ozel kontroller, bulgu seviyeleri, gurultu azaltma, reviewer kendi hatasini yazar.

**H3 kaniti:** `origin/master:.gitignore` okundu; `.serena` gecmiyor. D-170 incelemesi §9 G-1'deki olcum: `teslim_plan.plan("D-170")` gercek agac durumuyla `[IHLAL] unfrozen'da yok: .serena/` + `[IHLAL] unfrozen'da yok: superagent/00_charter/REVIEW.md` -> `exit 1`. H2 ve H3 birlikte bu ihlallerin **ikisini de** ortadan kaldirir.

## DONDURULMUS

`unfrozen` listesinde olmayan **her** dosya donmustur. Ozellikle ve acikca:

- **`scripts/ci_gate.py` DONMUS.** Kapinin verify kaydi kodu (`VFIELDS` satir 37, `check` satir 269, `emit_record` satir 421-437, `--emit-record` satir 475/493; `verify` gecen 24 satir) **KALIR**. Gerekce: (a) kod negatif testli ve `ci_gate --self-test` 68/68'in icinde; silmek iddia sayisini dusurur, (b) kayit bir gun geri gelirse mekanizma calisir durumda durur, (c) **yukumluluk kaldirilir, yetenek kaldirilmaz** — bu kararin tum kapsami budur.
- `.github/workflows/verify.yml` DONMUS (H1 "baglama" degil "emekliye ayirma" karari).
- `tools/**`, `office3d/**`, `superagent/05_skills/**` DONMUS.
- `office_events.jsonl` DONMUS (append-only journal; PR'da degisemez).

## TRAP LISTESI

`superagent/00_charter/TRAP_LIST.md` okunacak. Bu karara ozel:

- **TRAP-D171-A:** AGENTS.md'de verify kaydina dokunan 5 satirin **hepsi** ele alinmali; biri atlanirsa sozlesme kendi icinde celisir. Kontrol: degisiklik sonrasi `grep -in "verify kayd\|emit-record" AGENTS.md` ciktisi beyan edilecek.
- **TRAP-D171-B:** Emekliye ayrilan sey **yukumluluktur**, kisit degil. Su iki ilke AYNEN KALIR: (1) "BUILDER kendi olcumunu PASS sayamaz" (satir 21), (2) "CI yesil kaniti olmadan verify kaydi yazmak YASAK" (satir 109) — kayit artik zorunlu degil ama yazilirsa kurali degismedi. Kapinin append-only kontrolu de kalir (satir 33).
- **TRAP-D171-C:** `.gitignore`'a eklenen desen, repoda **izlenen** bir dosyayi gizlememeli. Kontrol: `git ls-files | grep -i serena` bos donmeli (ekleme oncesi olculecek, raporda beyan edilecek).
- **TRAP-D171-D:** `REVIEW.md` diskten repoya girerken **CRLF kacagi** olmamali (REVIEW.md'nin kendi §2 kurali). Kontrol: `git show HEAD:superagent/00_charter/REVIEW.md | sha256sum` ile diskteki `sha256sum` karsilastirilacak; esit degilse satir sonu bozulmustur.
- **TRAP-T6:** Yerel gate/denetim kosulmaz; PASS yalniz CI'dan.

## LIMIT + HEDEF

| Yol | Limit | Simdiki | Not |
|---|---|---|---|
| `AGENTS.md` | 140 satir | 136 | Madde silinecegi icin **azalmasi** beklenir; artarsa gerekce beyan |
| `superagent/00_charter/REVIEW.md` | 120 satir | 112 (diskte) | Metin **degistirilmeyecek**, oldugu gibi commit |
| `.gitignore` | 50 satir | 39 | +1 satir (+ istege bagli 1 yorum satiri) |
| `scripts/office_verifier_d171.ps1` | 115 satir | 113 | Sablonla bayt-esit, **degistirilmeyecek** |

## ARTEFAKT LISTESI (tek tek sayili)

1. `AGENTS.md` — verify kaydi yukumlulugu kaldirilir (5 satir ele alinir; kisitlar ve "BUILDER kendi olcumunu PASS sayamaz" ilkesi kalir)
2. `.gitignore` — `.serena/` satiri eklenir
3. `superagent/00_charter/REVIEW.md` — diskteki metin **oldugu gibi** repoya girer (icerik degisikligi YOK). **Faz A'da girer, BUILDER tarafindan DEGIL:** dosya yalniz kullanicinin diskinde ve izlenmiyor, BUILDER'in klonunda yoktur. ARCHITECT artefakti olarak Faz A commit'ine dahildir; BUILDER ona dokunmaz.
4. `superagent/00_charter/DECISION_LOG.md` — D-171 satiri (append-only) + verify kaydi maddesinin **supersession beyani**
5. `superagent/03_briefs/D-171_BRIEF.md` — bu dosya (ARCHITECT uretti)
6. `superagent/03_briefs/D-171_allowlist.json` — ARCHITECT uretti
7. `scripts/office_verifier_d171.ps1` — ARCHITECT uretti (sablon kopyasi, `verifier_copy_check` PASS)
8. `superagent/03_briefs/D-171_REPORT.md` — BUILDER yazar
9. `superagent/04_docs_memory_context/qa_reports/D-171.json` — BUILDER yazar (8 kriter, puan 5/3/0)
10. `superagent/03_briefs/D-171_INDEPENDENT_REVIEW.md` — **human** yazar
11. `superagent/04_docs_memory_context/qa_reports/D-171-review.json` — **human** (`reviewer: "human"`), kullanici commit eder

## SELF-TEST LISTESI

Bu kararda **yeni kod yok**, dolayisiyla yeni self-test yok. Kosulacak ve raporda sayisiyla beyan edilecek olanlar:

1. `python3 scripts/ci_gate.py --self-test` -> **68/68 PASS** beklenir (degismemeli; dustuyse `ci_gate.py`'ye dokunulmus demektir)
2. `python3 scripts/verifier_copy_check.py` -> **COPY_CHECK PASS**, `esit_kopya=11`
3. `python3 scripts/limit_scan.py .gitignore` ve `... AGENTS.md` -> LIMIT_SCAN PASS
4. `bash scripts/ci_verify.sh` -> exit 0 (regresyon listesi zayiflamadi)
5. `grep -in "verify kayd\|emit-record" AGENTS.md` -> cikti raporda **aynen** verilecek (TRAP-D171-A)
6. `git ls-files | grep -i serena` -> bos (TRAP-D171-C)
7. `REVIEW.md` SHA256 disk vs `git show` -> esit (TRAP-D171-D)

**Regresyon tabani:** `ci_regression.txt` **degismeyecek** (yeni modul yok). Olculdu: listede `ci_gate` satiri yok, dolayisiyla 68/68 degerinin tabani yok — bu bir gap, D-171 kapsamina alinmadi (asagi bak).

## CAPABILITY GAPS

- `[CAPABILITY_GAP: ci_gate_regresyon_tabani_yok]` — `ci_regression.txt`'te `ci_gate` satiri yok; self-test 68/68 duserse hicbir taban yakalamaz. **Bu kararda kapatilmiyor** (kapsam disi; `ci_regression.txt` donmus). Ayri karar adayi.
- `[CAPABILITY_GAP: branch_protection_yok]` — acik; olculdu 2026-11-24: GitHub `master` branch protection bu planda kullanilamiyor (403, "Upgrade to GitHub Pro or make this repository public"). Zorunlu check'ler mekanik degil, disiplinle uygulaniyor.
- `[CAPABILITY_GAP: denetim_izi_yok]` — verify kaydi emekliye ayrildiktan sonra, bir kararin CI-yesil oldugunun repo-ici kalici kaniti kalmaz (yalniz GitHub Actions gecmisinde durur, o da saklama suresine tabidir). Bu, H1'in **bilincli bedelidir** ve DECISION_LOG supersession satirinda acikca beyan edilecektir.

## REDDEDILENLER

1. **`ci_gate.py`'den verify kaydi kodunu silmek** — REDDEDILDI. Negatif testli, 68/68'in icinde; silmek iddia sayisini dusurur ve yetenegi yok eder. Yukumluluk kalkar, yetenek kalir.
2. **Workflow'a `--emit-record` baglamak** — REDDEDILDI (kullanici karari 2026-11-24). **ERRATA: zaten BAGLI** (`ci_verify.ps1` satir 82, windows job); bu secenek bastan konusuz idi. Reddin gecerli kalan gerekcesi: tasarim her kararda BUILDER'in log'dan jsonl'e **elle** satir kopyalamasini istiyor; AGENTS.md §2.5 "kullaniciyi manuel isci yapma" ile celisiyor ve madde tam bu yuzden oldu. Baglama isi degil, elle aktarma adimi emekliye ayriliyor.
3. **CI'in kaydi kendisinin yazmasi (tam otomasyon)** — REDDEDILDI. CI'in repoya yazmasi demek; "commit kullanicinindir" ilkesiyle celisir. Denetim izi gerekirse ayri ve daha buyuk bir tasarim karari olur.
4. **`.gitignore`'a `.serena/` disinda desen eklemek** (`.kiro/`, `.agents/`, `.codex/` vb.) — REDDEDILDI. Yalniz olculen sorun cozulur; olculmemis desen eklenmez.
5. **`REVIEW.md` metnini duzenlemek** — REDDEDILDI. Dosya oldugu gibi girer; icerik tartismasi ayri is. Metni claude yazdi, duzenlemesini de claude yaparsa review'in anlami kalmaz.

## FAZ SINIRI (kim neyi commit eder)

| Faz | Kim | Dosyalar |
|---|---|---|
| **Faz A** | ARCHITECT uretir, kullanici commit+push eder | `D-171_BRIEF.md`, `D-171_allowlist.json`, `scripts/office_verifier_d171.ps1`, `superagent/00_charter/REVIEW.md` |
| **Faz B** | BUILDER (devin) | `AGENTS.md`, `.gitignore`, `DECISION_LOG.md`, `D-171_REPORT.md`, `qa_reports/D-171.json` |
| **Faz C** | human reviewer + kullanici | `D-171_INDEPENDENT_REVIEW.md`, `qa_reports/D-171-review.json`, merge |

Faz A'nin ONCE push edilmesinin gerekcesi: BUILDER brief'i **dosya olarak** okur, sohbete yapistirilmaz. D-170 bagimsiz incelemesi R-D170-D-1 (brief 189 satir commit edildi, ozgun 207'ydi; yapistirma kanali markdown'i kirpti) icin kalici onlem budur. BUILDER Faz A commit'ini DEGISTIRMEZ.

## CIKTI

- Dal: `d-171-verify-emeklilik`
- PR: `master`'a, merge **kullanicinin**
- Korunan yola dokunuldugu icin (`AGENTS.md`, `.*`, `superagent/00_charter/**`) **bagimsiz review kaydi zorunlu**, `reviewer: "human"`
- Rapor: `D-171_REPORT.md` — yollar + satir + SHA256, self-test sayimlari, TRAP raporu (A/B/C/D tek tek), gaps, "commit/verify/denetim yapilmadi" beyani
- **Durma kosullari:** AGENTS.md'de 5 satirdan biri belirsizse DUR ve sor · `ci_gate --self-test` 68/68'in altina duserse DUR · `REVIEW.md` SHA256 tutmazsa (CRLF) DUR · `git ls-files | grep -i serena` bos donmezse DUR
