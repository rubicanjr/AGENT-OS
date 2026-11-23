# D-161 BRIEF — VERIFIER_JOURNAL_FAIL_CLOSED: verifier sablonu ve `master`'daki kopyalari journal yokken "degismedi" saymasin

> Revizyon 3 (2026-11-23 23:38 +03): taban `a926027` (PR #8 merge'i sonrasi); kapsam kullanici karariyla sablon + `master`'daki dort kopyaya genisledi (ROL). Onceki revizyon SHA256 `05114c632566d8fba85e44e178c4538396490acfd363c893d9a889a9660c62fa`.
> Durum: FAZ A (ARCHITECT). Kod YAZILMADI. Bu brief, AGENTS.md §3 FULL_SECURE geregi KOD ONCESI bagimsiz guvenlik incelemesine sunulur (tehdit listesi + kabul testleri). Inceleme sonucu ve kullanici onayi gelmeden Faz B baslamaz.

## KARAR ID
D-161 · Verifier sablonunun (`scripts/office_verifier_d139.ps1`) ve `master`'daki dort kopyasinin (`d145`, `d149`, `d151`, `d152`) journal butunluk kontrolunu fail-closed yapmak: journal yok, dosya degil ya da okunamiyorsa kontrol FAIL. Kaynak bulgu: PR #15 on review'u Y-1 (YUKSEK).

## ROL
ARCHITECT: Devin (bu brief + allowlist + kabul testleri). BUILDER: Devin, YALNIZ bagimsiz inceleme + kullanici onayindan sonra. REVIEWER: `claude` (kod oncesi incelemeyi Claude yapacak; kullanici karari; kod yazmaz). VERIFIER: CI (`windows` job'u). COMMITTER: kullanici.
Karar numarasi ve kapsam kullanici karari (2026-11-23 21:04): "D-161'i Y-1 sablon duzeltmesi icin onayliyorum. Once brief, izin verilen dosyalar ve kabul testlerini hazirla. Kodlamadan once bagimsiz guvenlik incelemesine sun."
Kapsam genislemesi kullanici karari (2026-11-23, PR #8 merge'inden sonra): "D-161 kapsami: sablon + master'daki TUM mevcut kopyalar (d139, d145, d149, d151, d152) ayni kararda." Bu karar, 21:04'teki "Kapali kararlarin eski kopyalari kalsin" kararinin YERINE gecer. `d129` kullanicinin listesinde YOK (REDDEDILENLER).
Devin merge ETMEZ; review / verify / DECISION_LOG kaydi YAZMAZ.

## HEDEF
Verifier, journal'in VAR oldugunu ve testler boyunca DEGISMEDIGINI olcer; bunlardan birini olcemiyorsa PASS veremez. Bugun journal iki okumada da yoksa `NOFILE=NOFILE` esit sayilir ve kontrol gecer; normal modda PASS verify kaydi eklenip commit kapisi kosulabilir. Hedef davranis (kullanici karari 21:04):
1. Journal eksik, okunamiyor ya da yol bir dizin -> `journal_sha_unchanged` FAIL.
2. Normal modda bu durumda SON kayit FAIL olur (mevcut E2 kurali: FAIL her zaman eklenir).
3. `-DryRun` hicbir kayit yazmaz.
4. Var olan ve degismemis BOS (0 bayt) dosya gecerlidir.
5. Test, `-TestDir` altindaki SABIT sahte journal ile kosar; gercek `office_events.jsonl`'a dokunulmaz.
6. Bu davranislar Windows CI'da (`windows` job'u, PS 5.1) olculur.
7. `master`'daki dort kopya (`d145`, `d149`, `d151`, `d152`) ve yeni `d161`, duzeltilmis sablonla karar kimligi disinda bayt-esit olur; kopyalar elle duzenlenmez, sablondan uretilir.

## KANIT
Taban `origin/master @ a926027b296864e7fa45bfc8a282bbdbe86c7e67` (PR #8 / D-149 merge'i). Olcumler bu oturumda yapildi; onceki taban `ddbe097` ile `ci_gate.py`, `ci_verify.ps1`, `ci_verify.sh`, sablon ve sablon testi blob'lari AYNI (olculdu), satir atiflari gecerli; "okundu" = kod okundu, KOSULMADI (bu VM'de PowerShell yok).

| Ne | Olcum | Nasil |
|---|---|---|
| Sablon | `scripts/office_verifier_d139.ps1`, 105 satir, ASCII | KOSULDU (`wc`, `file`) |
| Acigin satirlari | L54 ve L72: journal yoksa `'NOFILE'`; L73: kosul `$shaBefore -eq $shaAfter` | okundu |
| Kontrol kosulsuz | L73 `tests` listesinden bagimsiz her kosuda eklenir (L58 yalniz adi atlar) | okundu |
| Normal modda devami | Tum kontroller PASS ise L92-L96 PASS kaydi ekler, L102 `role_gate --check D-NNN commit` kosar | okundu |
| Ikinci savunma hatti | YOK: journal'i kenara tasinmis atilabilir klonda `ci_gate.py --frozen-only` yerel modda ve `--base HEAD` modunda `FROZEN_VIOLATIONS=0`, exit 0 | KOSULDU (`ddbe097`'de; `ci_gate.py` `a926027`'de ayni blob) |
| Neden | `ci_gate.py:224-225`: journal yolu degisen listesindeyse yalniz `worktree=False` iken ihlal | okundu |
| CI'daki telafi | `ci_verify.ps1:31` "journal mevcut" + L58 `$jVar -and ...`; `ci_verify.sh:21` `[ -f office_events.jsonl ]` | okundu |
| `-TestDir` cagiranlar | yalniz `scripts/office_verifier_e2_test.ps1` (L18, L42, L45, L49) | KOSULDU (`git grep`) |
| Sablon ve kopyalari (`master`) | `d139` (sablon), `d145`, `d149`, `d151`, `d152`: her biri 105 satir, 2 `NOFILE`; karar kimligi `D-NNN` yapilinca BESI de ayni SHA256 (`6a322a20e21ce05b...`) | KOSULDU |
| Sablondan FARKLI eski desen | `d129`: 78 satir, 2 `NOFILE`, `-DryRun`/`-TestDir` YOK (0 esleme); sablon kopyasi degil | KOSULDU |
| Diger verifier dosyalari | `scripts/office_verifier_d*.ps1` toplam 15; `d116`..`d125`, `d134`, `d135` (9 dosya) `NOFILE` tasimaz | KOSULDU (`git grep -l NOFILE`) |
| Acik PR kopyalari | `d150` (PR #10, head `2b245e7`), `d160` (PR #15, head `42e5907`); ikisi de sablonla bayt-esit (kimlik haric) | KOSULDU (SHA256 karsilastirma) |
| Kopyalarin limiti | D-139 ve D-145 allowlist'lerinde verifier limiti 115; D-149, D-151, D-152 allowlist'lerinde verifier limiti YOK | KOSULDU |
| Mevcut sablon testi | `scripts/office_verifier_e2_test.ps1`, 57 satir, E1-E12; eksik journal senaryosu YOK | okundu |
| Kapinin sablon girdisi | `ci_gate.py:403`: sablon ONCE `origin/master`'dan okunur; L408-L409 bayt-esit yeni verifier korunan yol sayilmaz | okundu |
| Gercek journal | git'te izleniyor; SHA256 `6d196e4addbca732bd8f1461f77daec3675d05fece76d5720baefe4e780b4f4c` | KOSULDU |
| Gercek D-139 verify kaydi | `superagent/04_docs_memory_context/qa_reports/D-139-verify.jsonl` `master`'da YOK (dizinde 11 `*-verify.jsonl`, D-116..D-135) | KOSULDU (`git ls-files`) |

## TEHDIT LISTESI (inceleme icin)

| No | Tehdit | Bugun | Bu karardaki onlem | Kalan risk |
|---|---|---|---|---|
| H1 | Journal yok -> kontrol PASS -> yerel PASS kaydi + commit kapisi | ACIK (Y-1) | Kontrol YALNIZ iki okuma da `^[0-9A-F]{64}$` ise ve esitse gecer | T7 kapanana kadar tek savunma hatti bu kontrol |
| H2 | Journal yolu dizin / dosya degil | `Test-Path` tur ayirmiyor; `Get-FileHash` davranisi olculmedi | `-PathType Leaf` degilse `NOT_A_FILE` -> FAIL | Sembolik bag/junction: hedef dosyaysa hash'lenir (kapsam disi) |
| H3 | Journal okunamiyor (kilit, ACL) -> istisna -> script kayit yazmadan olur; eski PASS son kayit olarak kalir | ACIK (okundu: L7 `Stop`, L54 korumasiz) | Okuma `try/catch` icinde; hata -> `UNREADABLE` -> FAIL kaydi eklenir | Kilit iki okuma arasinda kalkarsa `UNREADABLE=<sha>` -> esit degil -> FAIL |
| H4 | Okuma hatasi yutulur, deger bos/`$null` kalir, iki bos deger esit sayilir | Olasi | Kabul kosulu deger BICIMINE bagli (64 hex); bos, `$null` ve her sentinel FAIL | — |
| H5 | Journal iki okuma arasinda silinir/degisir | `<sha>=NOFILE` esit degil -> FAIL (bugun de) | Degismez; yeni kosul da FAIL verir | Test YOK (kanca gerekir); mantikla gosterildi |
| H6 | `-TestDir` kancasi gercek kosuda journal kontrolunu atlatmak icin kullanilir | Yeni yuzey | `-TestDir` modu gercek verify kaydina YAZMAZ (L19) ve kapiyi KOSMAZ (L99); CI cagrisi (`ci_verify.ps1:69`) `-TestDir` vermez ve o dosya donmus + korunan yol | Insan `-TestDir` ciktisindaki `exit 0`'i gercek olcum sanabilir (ciktiya "TEST MODU" satiri eklemek reviewer karari; +1 satir) |
| H7 | Test gercek journal'a ya da gercek verify kaydina dokunur (TRAP-T7) | — | Sahte journal yalniz gecici dizinde; gercek journal basta ve sonda mevcut + SHA256 ayni; gercek `D-139-verify.jsonl` basta yoksa sonda da yok, varsa SHA256 ayni; test bu dosyayi olusturmaz (E22, S10) | — |
| H8 | Test artigi (kilit tutamagi, gecici dizin) CI'da "calisma agaci temiz" kontrolunu bozar ya da kilitli dosya birakir | — | `finally`: kilit kapatilir, sahte journal/dizin silinir (`-Recurse` YOK) | Test sureci oldurulurse gecici dizin kalir (bugun de oyle) |
| H9 | Sablon degisince acik PR'lardaki 2 kopya (`d150`, `d160`) eski acigi tasir | D-161 merge'unden sonra dogar | Kullanici karari: D-161'den sonra PR #10 ve PR #15 kopyalari guncellenir (asagida SIRA) | Guncellenene kadar o PR'larin yerel verifier'i acik |
| H10 | Kapanmis kararlarin `master`'daki kopyalari (`d145`, `d149`, `d151`, `d152`) ve eski desen `d129` acigi tasir | ACIK (6 dosyada 2'ser `NOFILE`) | Dort kopya bu kararda yeni sablondan yeniden uretilir (S1, S2). `d129` icin YOK | `d129` acik kalir: sablon kopyasi degil, kullanicinin listesinde yok; ayri karar ister |
| H11 | Yerel modda frozen olcumu journal silinmesini gormez (T7) | ACIK (olculdu) | YOK (kullanici karari: ayri takip) | Ayri karar |
| H12 | PR, sablonu ve sablonun testini birlikte degistirir (kapi girdisini PR yaziyor) | Yapisal | `gate` BASE'deki `ci_gate.py` ile kosar; sablon ve test korunan yol -> bagimsiz review zorunlu; E1-E12 beklentileri degismez | Reviewer diff'i satir satir olcmeli |
| H13 | Kapanmis dort kararin verifier'i, o kararlarin bagimsiz review'undan SONRA degisir | Yeni yuzey (kapsam genislemesi) | Kopyalar elle yazilmaz; sablonla bayt-esitlik olculur (S2); dort dosya da korunan yol -> D-161 review'u kapsar; baska satir degismez (S5) | Kopyalarin davranisi CI'da AYRICA kosulmaz (yalniz parse); guvence = sablon testi + bayt-esitlik |
| H14 | Kopyalar ileride yine sablondan ayrisir | Kapi yalniz YENI verifier'in esitligini olcer (`ci_gate.py:408-409`) | YOK (bu kararda kalici esitlik kontrolu eklenmez; `ci_gate.py` donmus) | Ayri karar (T7 ile birlikte dusunulebilir) |

## TASARIM (UYGULANMADI, KOSULMADI)
Sablonda yalniz journal bolumu degisir. Taslak (PS 5.1; `??`/ternary yok):

```powershell
$journal = Join-Path $root 'office_events.jsonl'
if($TestDir -ne ''){ $journal = Join-Path $td 'office_events.jsonl' }
function JSha($p){
  try {
    if(-not (Test-Path -LiteralPath $p)){ return 'MISSING' }
    if(-not (Test-Path -LiteralPath $p -PathType Leaf)){ return 'NOT_A_FILE' }
    return (Get-FileHash -LiteralPath $p -Algorithm SHA256 -ErrorAction Stop).Hash
  } catch { return 'UNREADABLE' }
}
$shaBefore = JSha $journal
# ... testler (degismez) ...
$shaAfter = JSha $journal
AddChk 'journal_sha_unchanged' 'same' "$shaBefore=$shaAfter" (($shaBefore -cmatch '^[0-9A-F]{64}$') -and ($shaBefore -ceq $shaAfter))
```

Degismez kural (invariant): PASS <=> iki okuma da 64 haneli buyuk harf hex VE birbirine esit. Diger her deger FAIL.
`Get-FileHash`'in kilitli dosyada sonlandirici hata urettigi varsayimi `UNVERIFIED (kosulmadi)`; yanlis cikarsa H4 kurali yine FAIL verir, hangi deger yazildigini E17 olcer.
Kopyalar: `d145`, `d149`, `d151`, `d152` ve yeni `d161`, duzeltilmis sablon metninde `D-139` -> `D-NNN` degisimiyle URETILIR (sablonda `D-139` 2 kez gecer: L1 yorum, L8 `$did`); elle satir duzenlemesi YOK.
Test dosyasi: gecici dizine sabit sahte journal (`<TestDir>\office_events.jsonl`, tek satir `{"e":"d161-sahte-journal"}` + LF, BOM'suz UTF-8) E1'den ONCE yazilir; E13-E22 eklenir.

## KABUL TESTLERI

Davranis testleri (`scripts/office_verifier_e2_test.ps1`, CI `windows`). E12 sonunda durum: 3 kayit, son kayit PASS, allowlist "iyi".

| No | Sahte journal durumu | Mod | Beklenen |
|---|---|---|---|
| E1-E12 | sabit, mevcut | (mevcut) | 12/12 `[OK]`, beklentiler DEGISMEDEN |
| E13 | YOK | `-DryRun` | exit 1; verify dosyasi SHA256 ayni; ciktida `FAIL:` ile baslayan TAM 1 satir, o satir `journal_sha_unchanged` ve `actual=MISSING=MISSING` icerir |
| E14 | YOK | normal | exit 1; kayit 3 -> 4; son kayit `FAIL`; son kayitta `pass=false` olan TAM 1 kontrol: `journal_sha_unchanged` |
| E15 | yol bir DIZIN | `-DryRun` | exit 1; verify dosyasi ayni; `actual=NOT_A_FILE=NOT_A_FILE` |
| E16 | yol bir DIZIN | normal | exit 1; kayit 4 -> 5; son kayit `FAIL` |
| E17 | OKUNAMIYOR (test sureci dosyayi `FileShare.None` ile acik tutar) | `-DryRun` | exit 1; verify dosyasi ayni; `actual=UNREADABLE=UNREADABLE` |
| E18 | OKUNAMIYOR | normal | exit 1; kayit 5 -> 6; son kayit `FAIL` |
| E19 | BOS (0 bayt), degismemis | `-DryRun` | exit 0; kayit 6 |
| E20 | BOS (0 bayt), degismemis | normal | exit 0; kayit 6 -> 7; son kayit `PASS`; `journal_sha_unchanged` `actual` = `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855` iki kez |
| E21 | — | — | ilk 3 kayit E12 sonundaki satirlarla bayt-esit (append-only) |
| E22 | — | — | IKI kosul birlikte: (a) gercek `office_events.jsonl` test BASINDA ve SONUNDA mevcut (dosya) ve SHA256'si ayni; (b) gercek `qa_reports/D-139-verify.jsonl` basta YOKSA sonda da YOK, basta VARSA SHA256'si ayni. Test bu dosyayi hazirlik icin OLUSTURMAZ; yalniz varligini ve SHA256'sini okur. Bugun `master`'da bu dosya YOK (olculdu) |

Statik / CI kabul olcutleri:

| No | Olcum | Beklenen |
|---|---|---|
| S1 | `git grep -c NOFILE -- scripts/office_verifier_d139.ps1 scripts/office_verifier_d145.ps1 scripts/office_verifier_d149.ps1 scripts/office_verifier_d151.ps1 scripts/office_verifier_d152.ps1 scripts/office_verifier_d161.ps1` | 0 esleme: cikti BOS ve `git grep` cikis kodu 1 (cikis kodu 0 = esleme var, >1 = hata; ikisi de FAIL). Bugun: bes dosyada 2'ser esleme, cikis kodu 0 (olculdu; `d161` henuz yok) |
| S2 | `d145`, `d149`, `d151`, `d152`, `d161` dosyalarinin her biri (kendi `D-xxx`->`D-NNN`) ile yeni sablon (`D-139`->`D-NNN`) | 5 karsilastirmanin 5'i bayt-esit |
| S3 | `-TestDir` veren cagri (`scripts/`, `.github/`, `tools/`; verifier kopyalari haric) | yalniz `office_verifier_e2_test.ps1` |
| S4 | Kapsam DISI 10 verifier (`d116`, `d117`, `d118`, `d121`, `d122`, `d124`, `d125`, `d129`, `d134`, `d135`) blob SHA'lari | `master` ile ayni (`d129` blob `b4ec217adce2afcb293f72d6a423dde94f10425f`) |
| S5 | Sablon ve dort kopyanin `master`'a gore diff'i | bes dosyada AYNI hunk'lar; yalniz journal bolumu + L5 yorumu; L7-L50, L56-L69, L75-L105 0 satir |
| S6 | `python3 scripts/ci_gate.py --frozen-only --allowlist superagent/03_briefs/D-161_allowlist.json --base origin/master` | `FROZEN_VIOLATIONS=0` |
| S7 | CI `windows` | tum `scripts/*.ps1` parse OK (bes degisen dosya dahil), `E2_TEST PASS` (22 `[OK]`), `DRYRUN D-161 verdict=PASS`, `CI_VERIFY PASS` |
| S8 | CI `ubuntu` | `CI_VERIFY PASS`; regresyon listesi kuculmedi |
| S9 | CI `gate` | review kaydi + DECISION_LOG satiri gelene kadar KIRMIZI (beklenen); baska FAIL yok |
| S10 | Test dosyasindaki yazma/silme cagrilari (`WriteAllText`, `New-Item`, `File::Open`, `Remove-Item`) | hedef yollarin TAMAMI `$td` altinda; `qa_reports` ve repo kokundeki `office_events.jsonl` icin yalniz `Test-Path` / `Get-FileHash` |

Test edilemeyen: H5 (iki okuma arasinda silinme). Gercek masaustu kosumu YOK.

## DONDURULMUS
`tools/**` · `office3d/**` · `.github/**` · `scripts/ci_gate.py` · `scripts/ci_verify.ps1` · `scripts/ci_verify.sh` · `scripts/ci_protected_paths.txt` · `scripts/ci_regression.txt` · kapsam disi 10 verifier (`d129` ve `d116`..`d135` arasi 9 dosya) · `scripts/**` geri kalani · `superagent/05_skills/**` · `superagent/07_eval/**` · `superagent/00_charter/**` (kapanista tek DECISION_LOG satiri haric; kullanici yazar) · `AGENTS.md` · `office_events.jsonl`.

## TRAP LISTESI
T1 donmus=0 satir (S4, S5, S6; kapsam disi 10 verifier dahil) · T2 QA 5/3/0 · T3 placeholder yok · T4 olculmeyen sayi `[ESTIMATED]` · T5 limit payi (asagida) · T6 BUILDER verify/review/commit kaydi YAZMAZ · T7 testler gercek journal'a YAZMAZ (E22) · T9 E1-E12 gevsetilmez · T10 kanit dosya:satir · T11 PS'e Python yapistirilmaz · T13 yeni bagimlilik yok · T15 keyfi shell/path yok (journal yolu sabit ad; `-TestDir` repo ici zorunlu, L18) · T16 token yok.

## LIMIT + HEDEF
| Dosya | Bugun | Limit | Hedef | Not |
|---|---|---|---|---|
| `scripts/office_verifier_d139.ps1` | 105 | 115 | <=113 `[ESTIMATED]` | D-139 limiti (115) DEGISMEZ; sigmazsa bicim-only sikistir, olmazsa DUR |
| `scripts/office_verifier_d161.ps1` | yok | 115 | = sablon | bayt-esit kopya |
| `scripts/office_verifier_d145.ps1` | 105 | 115 | = sablon | D-145 limiti (115) DEGISMEZ |
| `scripts/office_verifier_d149.ps1` | 105 | 115 | = sablon | D-149 allowlist'inde limit yoktu; burada sablon limiti uygulanir |
| `scripts/office_verifier_d151.ps1` | 105 | 115 | = sablon | D-151 allowlist'inde limit yoktu |
| `scripts/office_verifier_d152.ps1` | 105 | 115 | = sablon | D-152 allowlist'inde limit yoktu |
| `scripts/office_verifier_e2_test.ps1` | 57 | 100 | <=95 `[ESTIMATED]` | D-139 limiti 65 idi: SUPERSESSION (65 -> 100); DECISION_LOG'da beyan gerekir (kullanici yazar) |

## ARTEFAKT LISTESI (tek tek sayili)
1. `superagent/03_briefs/D-161_BRIEF.md` — bu brief (Faz A).
2. `superagent/03_briefs/D-161_allowlist.json` — izin listesi (Faz A).
3. `scripts/office_verifier_d139.ps1` — sablon duzeltmesi (Faz B), limit 115.
4. `scripts/office_verifier_e2_test.ps1` — E13-E22 (Faz B), limit 100.
5. `scripts/office_verifier_d161.ps1` — yeni sablonun kopyasi (Faz B), limit 115.
6. `scripts/office_verifier_d145.ps1` — yeni sablondan yeniden uretim (Faz B), limit 115.
7. `scripts/office_verifier_d149.ps1` — yeni sablondan yeniden uretim (Faz B), limit 115.
8. `scripts/office_verifier_d151.ps1` — yeni sablondan yeniden uretim (Faz B), limit 115.
9. `scripts/office_verifier_d152.ps1` — yeni sablondan yeniden uretim (Faz B), limit 115.
10. `superagent/03_briefs/D-161_REPORT.md` — rapor (Faz B sonu).
11. `superagent/04_docs_memory_context/qa_reports/D-161.json` — QA self-report (Faz B sonu).
12. `superagent/03_briefs/D-161_INDEPENDENT_REVIEW.md` — kullanici commit eder.
13. `superagent/04_docs_memory_context/qa_reports/D-161-review.json` — kullanici commit eder.
14. `superagent/00_charter/DECISION_LOG.md` — tek D-161 satiri; kullanici yazar.

## SELF-TEST LISTESI
- R1: `scripts/office_verifier_e2_test.ps1` -> E1-E22, `E2_TEST PASS`, exit 0 (yalniz CI `windows`).
- R2: `office_verifier_d161.ps1 -DryRun -BaseRef origin/master` -> `verdict=PASS`, exit 0 (yalniz CI `windows`).
- R3: `python3 tools/role_gate.py --self-test` -> exit 0 (bugun: exit 0, son satir R15).
- R4: `python3 scripts/ci_gate.py --self-test` -> exit 0 (dosya degismez; regresyon).
- R5: `bash scripts/ci_verify.sh` -> `CI_VERIFY PASS`.
- R6: S1-S6 ve S10 statik olcumleri.

## SIRA (kullanici karari, PR #8 merge'i sonrasi; bu kararin allowlist'i DISINDA, ayri adimlar)
1. D-161 tamamlanir ve kullanici merge eder.
2. PR #15 (`d160`) ve PR #10 (`d150`): her birine `master` merge edilir (rebase yok), verifier kopyasi yeni sablona esitlenir (iki allowlist'te de verifier yolu `unfrozen`'da; olculdu). Yeni head, `git rev-parse HEAD` ciktisindan BIREBIR (40 hane) kopyalanarak bildirilir.
3. PR #10 ve PR #15: review kaydi yok -> guncel SHA uzerinden bagimsiz inceleme. PR #8 (D-149) merge edildi; `d149` kopyasi bu kararin kapsamindadir.
4. T7 (H11) ayri takip edilir. PR #15 o zamana kadar `42e5907`'de bekler.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: windows_dogrulama]` Linux VM'de `*.ps1` kosmaz; davranis yalniz CI `windows` job'unda olculur, gercek masaustunde olculmez.
- `[CAPABILITY_GAP: toctou_testi_yok]` H5 icin test yok.
- `[CAPABILITY_GAP: frozen_olcumu_journal_silmeyi_gormuyor]` H11/T7; bu kararda kapanmaz.
- `[CAPABILITY_GAP: d129_eski_desen]` H10; `d129` ayni acigi tasir, bu kararda kapanmaz.
- `[CAPABILITY_GAP: kopya_davranis_testi_yok]` H13; dort kopyanin davranisi kosulmaz, guvence sablon testi + bayt-esitliktir.
- `[CAPABILITY_GAP: kalici_sablon_esitligi_kontrolu_yok]` H14.
- `[CAPABILITY_GAP: branch_protection_yok]` AGENTS.md §1b; degismedi.

## REDDEDILENLER
- `d129`'un guncellenmesi: kullanicinin kapsam listesinde yok; eski desen (78 satir, `-DryRun`/`-TestDir` yok) oldugu icin sablondan uretilemez, elle duzenleme ister. Ayri karar.
- `ci_gate.py` (T7) duzeltmesi: ayri takip; dosya 794/800 satir.
- `ci_verify.ps1`/`.sh` icindeki ayri `NOFILE` degiskeni: o kontrol `$jVar -and` / `[ -f ]` ile korumali; kapsam disi.
- Bos journal'in FAIL sayilmasi: kullanici karari "gecerli say".
- PR #10 ve PR #15 dallarina bu kararda dokunmak: SIRA adim 2, D-161 merge'unden sonra.

## CIKTI
Faz A ciktisi: bu brief + allowlist (commit'siz). Kod, verifier kopyasi, rapor ve QA kaydi Faz B'de.
Bagimsiz review: KOD ONCESI inceleme ISTENDI, henuz YAPILMADI. Commit / merge / verify kaydi / review kaydi / DECISION_LOG: BUILDER YAPMAZ.
