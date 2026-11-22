# D-145 BRIEF — OFIS_AC_SILENT (P1b)

## KARAR ID
D-145 · OFIS_AC servisleri gizli baslatir, loglar repo disina gider, OFIS_KAPAT yalniz kendi baslattiklarini kapatir.

## ROL
ARCHITECT + BUILDER: Devin (otonom mod, AGENTS.md §1b). VERIFIER: GitHub Actions. COMMITTER: kullanici (guvenlik-kritik: `scripts/ofis_*` korunan yol; Devin MERGE ETMEZ).

## HEDEF
Kullanici emri (2026-11-22, gece emri 1.3): `scripts/ofis_ac.ps1` sunuculari GIZLI baslatsin (tek pencere, sekme cogalmasin), loglar repo disina
(`%LOCALAPPDATA%\agent_os\logs`), kapatmak icin `scripts/ofis_kapat.ps1` (yalniz kendi baslattigi surecler, PID dosyasindan). CI windows job'u ile dogrula.
Kanit: `ofis_servis.py --self-test` S01-S26 iki OS'ta (gercek surec baslatma/kapatma), ps1 parse, verifier dry-run.

## KANIT
- Mevcut davranis: `scripts/ofis_ac.ps1` (D-139 dalinda satir 15-21) her servis icin `Start-Process powershell -NoExit` ile GORUNUR pencere/sekme aciyor; servisleri kapatan betik yok.
- PowerShell bu VM'de yok: pencere gizleme PowerShell `-WindowStyle` ile yapilsaydi yerelde olculemezdi. Bu yuzden baslatma/kapatma mantigi stdlib Python'a (`ofis_servis.py`) konuldu; Linux'ta ve CI'da iki OS'ta test edilir. `.ps1` yalniz cagirir.
- Guncelleme kanali: `scripts/ofis_guncelle.py` (D-139) degismedi. Emirdeki "git pull --ff-only origin master" yerine D-139 review O-2 geregi CI-yesil `stable` dali kullaniliyor (D-139 brief R1'de beyan edildi).
- D-139 Devin Review bulgusu (guncelleme sonrasi eski servisler): artik `ofis_ac.ps1` guncelleme aldiysa KENDI baslattigi servisleri kapatip yeni kodla baslatiyor.

## DONDURULMUS
`tools/**`, `office3d/**`, `scripts/ofis_bootstrap.ps1`, `scripts/ofis_doktor.ps1`, `scripts/ofis_guncelle.py`, `scripts/ci_gate.py`, `scripts/ci_protected_paths.txt`,
`.github/**`, `AGENTS.md`, `superagent/00_charter/**` (DECISION_LOG append haric), `office_events.jsonl`, eski verifier'lar.

## TRAP LISTESI
- T1 donmus=0 satir (CI `frozen_src_m`). - T2 QA 5/3/0. - T3 placeholder yok. - T4 olculmeyen sayi yok. - T5 limit payi.
- T6 verify kaydi yalniz CI satirindan. - T7 testler journal'a yazmaz. - T9 test gevsetilmez (ps1 parse tabani 16 -> 18 = olculen dosya sayisi: SIKILASTIRMA).
- T13 yeni bagimlilik yok (stdlib: subprocess, ctypes, socket). - T15 keyfi shell/exec YOK: baslatilan komutlar sabit tablo (`SERVISLER`), kullanici girdisi komuta girmez.
- T16 token log'a yazilmaz: `office_control --serve` token'i MASKELI basar (tools/office_control.py:262); log dosyasi bu maskeli satiri icerir.
- TRAP-S1: `--kapat` yalniz PID dosyasindaki VE olusturma zamani eslesen sureci sonlandirir; port uzerinden surec ARAMAZ, ada gore surec OLDURMEZ.
- TRAP-S2: test modu (`--state-dir`, `--test-port`) yalniz repo ICI dizinle calisir; gercek `%LOCALAPPDATA%` durumuna test YAZMAZ.

## LIMIT + HEDEF
| Dosya | Limit | Olculen |
|---|---|---|
| `scripts/ofis_servis.py` | <=560 (R1: 340->560) | 517 |
| `scripts/ofis_kapat.ps1` | <=15 | 10 |
| `scripts/ofis_ac.ps1` | <=90 | 71 |
| `scripts/ci_verify.sh` | <=75 | 62 |
| `scripts/ci_verify.ps1` | <=85 | 75 |
| `scripts/office_verifier_d145.ps1` | <=115 | 105 |

## ARTEFAKT LISTESI (tek tek sayili)
1. `scripts/ofis_servis.py` — YENI.
2. `scripts/ofis_kapat.ps1` — YENI.
3. `scripts/ofis_ac.ps1` — servis baslatma blogu degisti.
4. `scripts/ci_verify.sh` — bir satir (ofis_servis self-test).
5. `scripts/ci_verify.ps1` — bir satir + parse tabani 17.
6. `scripts/office_verifier_d145.ps1` — YENI, d139 sablon kopyasi.
7. `superagent/03_briefs/D-145_BRIEF.md` — bu dosya.
8. `superagent/03_briefs/D-145_allowlist.json`.
9. `superagent/03_briefs/D-145_REPORT.md` — kapanista.
10. `superagent/04_docs_memory_context/qa_reports/D-145.json` — kapanista.
11. `superagent/00_charter/DECISION_LOG.md` — tek D-145 satiri, kapanista.
12. `superagent/03_briefs/D-145_INDEPENDENT_REVIEW.md` + `qa_reports/D-145-review.json` — bagimsiz review yapildiginda.

## SELF-TEST LISTESI
- S01 iki servis baslar, portlar acilir. - S02 PID dosyasi + olusturma zamani. - S03 cikti log dosyasinda. - S04 acik port yeniden baslatilmaz.
- S05 PID kaydi olmayan acik port bildirilir, kayda girmez. - S06 kapat: kayitli servisler kapanir. - S07 yabanci surece dokunulmaz.
- S08 PID yeniden kullanimi: surec oldurulmez. - S09 bozuk PID dosyasi: exit 1, dokunulmaz. - S10 bitmis surec: kayit temizlenir.
- S11 baslatan surec ciktiktan sonra servis yasar (ayrik surec) ve cagiranin stdout borusunu tutmaz. - S12 ayri surecten baslatilan kapanir.
- S17 ust uste tiklama: kayitli surec canliyken (port henuz kapali) ikinci surec baslatilmaz. - S03 ayni zamanda tamponsuz (`python -u`) ciktiyi olcer.
- S13 repo disi `--state-dir` reddedilir. - S14 gercek servis tablosu (3 servis, portlar, betikler mevcut). - S15 surec zamani. - S16 gecici dizin silinir.
- R1: S18 bozuk PID dosyasi `.bozuk` olarak saklanir (kod 3). - S19 6 es zamanli `--baslat` -> tam 1 servis, kayit canli sureci gosterir. - S20 sonrasinda kapat: port kapali.
- S21 kilit baska surecteyken baslat/kapat hicbir seye dokunmaz (kod 4). - S22 ~5 MB cikti ureten servis calisirken log + yedek <= 2 x limit. - S23 `log_pompa` birim testi.
- S24 sorgulanamayan surec (erisim reddi) "kapali" sayilmaz, kayit korunur. - S25 `sonlandir` kimlik denetimi. - S26 olusturma zamani + boot_id.
- CI: ps1 parse (18 dosya), 13 modul regresyonu, CORS, journal SHA, `office_verifier_d145.ps1 -DryRun`, karar kapisi.

## CAPABILITY GAPS
- [CAPABILITY_GAP: windows_masaustu_dogrulanmadi] — gercek masaustunde cift tik, pencerenin gercekten gorunmedigi, Windows Terminal sekme davranisi ve tarayici acilisi OLCULMEDI. CI yalniz sureclerin penceresiz bayrakla (`CREATE_NO_WINDOW`) baslayip yasadigini ve kapatildigini olcer.
- [CAPABILITY_GAP: ofis_kapat_kisayolu_yok] — masaustunde OFIS_KAPAT kisayolu olusturulmadi (`ofis_bootstrap.ps1` donmus; kisayol olusturma onay ister). Kullanim: `scripts\ofis_kapat.ps1`'e sag tik -> PowerShell ile calistir.
- [CAPABILITY_GAP: eski_gorunur_servisler] — onceki surumun actigi gorunur servis pencereleri PID dosyasinda yoktur; OFIS_KAPAT onlari kapatmaz, OFIS_AC "PID kaydi yok" diye bildirir.
- [CAPABILITY_GAP: pid_dosyasi_ayni_kullanici_guveni] — PID dosyasi ayni Windows kullanicisinca degistirilebilir (single_machine_trust); olusturma zamani eslesmesi yalniz kazara yanlis sureci oldurmeyi onler.
- [CAPABILITY_GAP: log_pompasi] — R1 (review O-2): servis ciktisi ara surec (`--log-pompa`) uzerinden yazilir; log 1 MB'ta `.1`'e doner, toplam <= 2 MB (S22). Bedeli: servis basina bir gizli Python sureci daha. Pompa olurse servisin yazmasi kirik boruya duser (olculmedi).
- [CAPABILITY_GAP: gizli_otomatik_yeniden_baslatma] — R1 (review O-4): guncelleme alindiginda OFIS_AC kendi servislerini kapatip YENI kodla, PENCERESIZ yeniden baslatir; servisler OFIS_AC penceresi kapandiktan sonra da yasar. Commit/dosya listesi yeniden baslatmadan SONRA gosterilir; veto (`agentos.guncelleme off`) yalniz tiklamadan once etkilidir. Yeniden baslatilan servisler PID'leriyle ekrana yazilir. Guven zinciri `stable` dalina ve `master`/`stable` branch protection'ina (kullanici ayari, ACIK) dayanir.
- [CAPABILITY_GAP: ps1_yalniz_parse] — R1 (review D-8a): `ofis_ac.ps1` ve `ofis_kapat.ps1` CI'da yalniz PARSE edilir, calistirilmaz; guncelleme -> kapat -> baslat dali, `YENI=` / `KAYITSIZ=` ayrisimi, cikis kodu uyarilari ve token bekleme butunlesmesi OLCULMEDI.
- [CAPABILITY_GAP: gercek_servisler_baslatilmadi] — R1 (review D-8b): gercek uc servis `ofis_servis` uzerinden hic baslatilmadi (S14 yalniz dosya varligini olcer). Neden: `office_control --serve` repo DISINA token dosyasi yazar ve sabit portlari kullanir; self-test kurali (repo ici gecici dizin, kalici surec yok) buna izin vermez. Boruya yonlendirilmis stdout ile `office_control.py:262`'deki ASCII disi karakterin kodlanmasi ve `kontrol.log` icerigi olculmedi.
- [CAPABILITY_GAP: gizli_kontrol_duzlemi_gostergesi_yok] — R1 (review D-8c): gizli ve uzun omurlu kontrol duzleminin calistigini gosteren bir simge/gosterge yok; durum: `python scripts\ofis_servis.py --durum`.
- [CAPABILITY_GAP: sert_sonlandirma] — R1 (review D-6): kapatma Windows'ta `TerminateProcess`'tir; kontrol o anda bir intent kosuyorsa alt sureci yetim kalir ve `intent_*` olayi journal'a yazilmayabilir. Duzgun kapanma `tools/office_control.py` degisikligi ister (donmus; ayri karar).
- [CAPABILITY_GAP: verifier_tests_listesi] — R1 (review D-8e): allowlist `tests` listesi yalniz `tools/` modullerini tasir; `ofis_servis --self-test` verifier'da degil `scripts/ci_verify.*` icinde olculur. Yerel verifier PASS'i yeni modulu OLCMEZ.
- [CAPABILITY_GAP: erisim_reddi_olculmedi] — R1 (review D-5): Windows'ta `OpenProcess` erisim reddi dali gercek bir yukseltilmis surecle olculmedi; yalniz mantik testi (S24, sahte sorgu sonucu).

## REDDEDILENLER
- PowerShell `Start-Process -WindowStyle Hidden` ile baslatma: yerelde olculemez, `-RedirectStandardOutput` ile birlikte davranisi PS 5.1'de belirsiz; Python'da `CREATE_NO_WINDOW` secildi.
- Port numarasindan surec bulup oldurmek (`Get-NetTCPConnection` / `taskkill`): emre aykiri (yalniz kendi baslattigi surecler).
- `ofis_bootstrap.ps1` ile OFIS_KAPAT kisayolu: donmus dosya + onay gerektirir.

## REVIZYON R1 — bagimsiz review (commit `78ffb40`, YUKSEK=0 ORTA=4 DUSUK=9) sonrasi
Rapor: `D-145_INDEPENDENT_REVIEW.md`. Kullanici kurali: acik bulgu varken ilerleme yok.
| Bulgu | Kapatma | Kanit |
|---|---|---|
| O-1 es zamanli baslatmada sahiplik kaybi | `--baslat` / `--kapat` isletim sistemi dosya kilidiyle (`msvcrt.locking` / `fcntl.flock`; surec olunce kendiliginden birakilir) siraya girer; kilit alinamazsa hicbir sey baslatilmaz (kod 4); kayit yazilmadan once surecin canliligi yeniden olculur | S19-S21 |
| O-2 log sinirsiz | boyut sinirli log pompasi (`--log-pompa`): servis calisirken de log + yedek <= 2 x `LOG_MAX` | S22, S23 |
| O-3 kapi merge edilmemis dala dayaniyor | SUREC (durma kosulu, asagida): PR #4, PR #2 `master`'a girmeden merge EDILMEZ; sonra `master`'a yeniden hedeflenir, CI base=`master` ile yeniden kosar; kapanis yolu disinda degisiklik olursa delta review | — (kullanici + BUILDER sureci) |
| O-4 gizli otomatik yeniden baslatma beyan edilmemis | gap eklendi; yeniden baslatilan servisler PID'leriyle ekrana yazilir. Branch protection: kullanici ayari (D-139 O-7 ile ayni), ACIK | brief gap listesi |
| D-1 `--kapat` / `--baslat` cikis kodu okunmuyor | `ofis_ac.ps1` iki cikis kodunu da okur ve uyarir | yalniz parse (CI); calistirilmadi |
| D-2 bozuk PID dosyasinda kayit sifirlaniyor | dosya `ofis_pids.json.bozuk` olarak saklanir, cikis kodu 3, uyari | S18 |
| D-3 Linux olusturma zamani benzersiz degil | deger `st:<starttime>:<boot_id>` | S26 |
| D-4 denetim ile sonlandirma arasinda TOCTOU | `sonlandir()`: Windows'ta tek `OpenProcess` taniticisinda dogrula + `TerminateProcess`; Linux'ta `pidfd` | S25 (yaris penceresinin kendisi olculemez) |
| D-5 sorgulanamayan surec "kapali" sayiliyor | erisim reddi ayri deger (`ERISIM`): kayit korunur, exit 1 | S24 (mantik; gercek erisim reddi olculmedi) |
| D-6 sert sonlandirma | gap olarak beyan (`sert_sonlandirma`) | — |
| D-7 sayilar | parse tabani 18 (olculen); brief ve PR aciklamasi duzeltildi | CI |
| D-8 gap listesi eksik | bes gap eklendi (yukarida) | — |
| D-9 `.ps1` insan-okur metne bagli | makine-okur `KAYITSIZ=` satiri; `.ps1` onu okur | S05, S11 |

## DURMA KOSULU (review O-3)
PR #4 yalniz PR #2 (D-139) `master`'a girdikten SONRA merge edilebilir. Sira: #2 merge -> #4'un base'i `master` yapilir -> dal guncellenir -> CI base=`master` ile yeniden kosar -> kapanis yollari disinda degisiklik varsa delta review. #4'u `d-139-ci-verifier` dalina merge etmek YASAK (D-145 kodu #2'nin review'unun kapsamadigi icerik olarak `master`'a tasinir).

## CIKTI
`superagent/03_briefs/D-145_REPORT.md` + `qa_reports/D-145.json`. PR base = `d-139-ci-verifier` (stacked); etiket `needs-independent-review`; Devin MERGE ETMEZ.
