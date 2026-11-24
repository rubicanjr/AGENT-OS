# D-161 BAGIMSIZ REVIEW (Claude, VERIFIER) - 2026-11-24

reviewer: claude
builder: devin
reviewed_sha: 9d9c235f9ee8f46eefef8e275bf03ff8f1e00fe2
dal: d-161-verifier-journal-missing | base: master a926027 (PR #8 / D-149 merge'i)
kaynak: GitHub commit diff (1e42450), head blob'lari (raw), CI run 45264572731 (ubuntu/windows/gate log'lari)
karar: APPROVE (YUKSEK 0, ORTA 0, DUSUK 3)
kod oncesi inceleme: APPROVE (YUKSEK 0 / ORTA 2 / DUSUK 2); kosullar O-1, O-2, D-1 bu head'de karsilandi (asagida).

## 1. ACIGIN KAPANMASI (Y-1, kararin asil riski)

Sablon `scripts/office_verifier_d139.ps1` (113 satir, ASCII, LF):
- L54: `-TestDir` modunda journal `<TestDir>\office_events.jsonl`; ayni satirda `TEST MODU (gercek kayit/kapi YOK)` ciktisi (O-1).
- L55-L61 `JSha`: yol yok -> `MISSING`; dosya degil -> `NOT_A_FILE`; `Get-FileHash -ErrorAction Stop` istisnasi ya da 64-hex olmayan sonuc -> `UNREADABLE`. `[string]$null` bos dizeye doner, o da `UNREADABLE`.
- L81: PASS <=> `$shaBefore -cmatch '^[0-9A-F]{64}$'` VE `$shaBefore -ceq $shaAfter`. Sentinel'lerin hicbiri 64-hex degil; iki sentinel esit olsa da FAIL. Eski `NOFILE=NOFILE` fail-open'i kapandi.
- Diff yalniz 4 hunk: L5 yorum, L52-L62 journal okuma, L79-L81 karsilastirma. Diger satirlar 0 degisiklik (commit 1e42450 diff'i okundu).

## 2. KOPYALAR (O-2)

Head'de 6 verifier (d139, d145, d149, d151, d152, d161) her biri 6824 bayt, karar kimligi 2 kez geciyor; kimlik `D-NNN` yapilinca 6'si da TEK SHA256: `d359543ed5f6cb8d4af2f03313f7755542a4749f57b797907046cdc73030a5a6` (OLCULDU, blob'lar uzerinden). Dosya SHA256'lari REPORT tablosuyla esit. Commit diff'inde 5 dosyanin hunk'lari ayni.

## 3. TEST (E13-E22)

`scripts/office_verifier_e2_test.ps1` (96 satir, limit 100) OKUNDU:
- Sahte journal yalniz gecici dizinde (`_e2_tmp_<guid>`); E1'den once yazilir. Gercek journal ve gercek `D-139-verify.jsonl` yalniz `Test-Path`/`Get-FileHash` ile okunur (S10 tutuyor).
- E13 tam 1 `FAIL:` satiri + `MISSING=MISSING` + `TEST MODU` satiri tam 1; E14 tek basarisiz kontrolun `journal_sha_unchanged` oldugunu olcer (baska kontrolun bozulmadiginin kaniti).
- E17/E18 kilit `FileShare.None`, ayri `powershell` surecinden okuma -> `UNREADABLE`.
- E20 bos dosya PASS, `actual` bos-dosya SHA256'si iki kez. E21 append-only. E22 gercek journal basta 64-hex olmali ve degismemeli.
- E1-E12 beklentileri gevsetilmemis.
CI windows (PS 5.1) job'u bu head'de BASARILI; ubuntu BASARILI. Davranisi kendim kosmadim (Linux VM; PowerShell yok).

## 4. GATE (run 45264572731, head 9d9c235)

FAIL yalniz iki satir: `head DECISION_LOG'da D-161 satiri var` ve `bagimsiz review kaydi var`. Diger kontroller OK: dal guncel (a926027 ata), frozen_src_m=0, allowlist decision=D-161, verifier -DryRun/-BaseRef destekli, korunan yol 7 dosya (KRITIK; bu review'u gerektiriyor).

## 5. BULGULAR

### YUKSEK: yok
### ORTA: yok
### DUSUK
D-1 - Eski allowlist'lerde bayat limit (Devin Review bulgusu, REPORT §3)
`D-139_allowlist.json` ve `D-145_allowlist.json` e2_test icin 65 limitini tasiyor; dosya artik 96 satir. d139/d145 verifier'i ELLE yeniden kosulursa `line:` kontrolu sahte FAIL verir. Yon fail-closed; CI bu verifier'lari kosmuyor; repoda bu iki kararin verify kaydi yok. KARAR: kapanmis kararlarin onay kaydi (allowlist) DEGISTIRILMEZ; supersession D-161 DECISION_LOG satirinda beyan edilir. Kapanmis bir kararin verifier'ini yeniden kosmak gerekirse limit kontrolunu D-161 allowlist'i (100) gecersiz kilar.
D-2 - Test `finally` blogu gecici dizini `-Recurse` olmadan siler
Verifier gecici dizine beklenmeyen bir dosya birakirsa silme hata verir ve `_e2_tmp_*` dizini kalir. Sonuc FAIL yonunde (gizli PASS degil). Kusur degil, temizlik notu.
D-3 - Windows ile Linux arasinda journal SHA256 farki aciklanmadi
REPORT §6: CI windows `16E5E94F...`, Linux `6d196e4a...`. Muhtemel neden checkout satir sonu donusumu (UNVERIFIED). Kontrol ayni makinede once/sonra karsilastirdigi icin sonucu etkilemez.

## 6. OLCULMEYENLER (DURUSTLUK)
- .ps1 davranisi yalniz CI windows job'unun BASARILI durumuna dayanir; windows log'u satir satir okunmadi (job durumu ve REPORT'taki 22/22 beyani).
- `D-161_allowlist.json` icerigi satir satir okunmadi; kapsam icin gate'in `frozen_src_m=0` ve allowlist-gecerli kontrollerine dayanildi.
- Gercek masaustunde kosum yok.
- d129 ayni acigi tasiyor (kapsam disi, beyanli); T7 (ci_gate yerel modda journal silmeyi gormez) acik.

## 7. ONAY GECMISI
Bu review'un yazari (Claude), D-139 sablonunu ve d145/d151/d152 kopyalarini onaylarken Y-1'i yakalamadi; acik PR #15 on incelemesinde (GPT-6.2 Astra) bulundu. Bu karar o kacagi kapatir.
