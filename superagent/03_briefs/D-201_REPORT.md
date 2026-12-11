# D-201 REPORT — REVIEW_PREP

## Degisen dosyalar
- tools/review_prep.py — YENI, 480/480 satir (delta-6 itibariyle; tarihsel limit supersessionlari DECISION_LOG'da)
- scripts/office_verifier_d201.ps1 — D-139 ikameli bayt-esit kopya
- scripts/ci_regression.txt — `review_prep 65` (ratchet yalniz yukari; liste kuculmedi)
- brief/allowlist/report/qa + DECISION_LOG append

## Self-test kaniti
`python tools/review_prep.py --self-test` → guncel 65/65 OK, exit=0 (CI ubuntu+windows; ilk teslim 16/16 idi, delta'lar DECISION_LOG'da).
Pozitif: gecerli md+json tum kontrollerden gecer. Negatifler (hepsi FAIL uretiyor):
TODO isareti, yanlis decision_id, float yuksek, sahte reviewer, alt-kimlik builder, eksik alan,
sha metni yok, kanit<3, kanit exit!=0, komut md'de yok, CRLF/LF hash esitligi, yanlis dal, url ihlali.

## Kirmizi kanit (motivasyon)
D-199 review denemesinde elle hazirlik 4 ayri hata uretti: yanlis dal (d-189'da staged),
hash uyumsuzlugu (dosya hash sonrasi editlenmisti), md'de reviewed_sha metni eksik, sema alanlari
eksik (decision_id/modeller/kanit/session_url). Hicbiri insanin inceleme kalitesiyle ilgili degil;
tamamı mekanik — arac bu sinifi kapatir.

## Sinir beyani
- Arac hukum yazmaz; INSAN_HUKUM_TODO dururken finalize fail-closed.
- Arac commit/push yapmaz. ci_gate/registry/korunan-yol degismedi; gate GEVSEMEDI.
- Kalan risk: insan incelemeden hukum yazabilir — mekanik olarak engellenemez; bu aracin kapsami
  mekanik hata sinifiyla sinirlidir (brief'te beyan).

## TRAP raporu
T2: hukum yok, olcum var (16/16 cikti). T6: PASS ilan edilmedi; yalniz CI yesili PASS sayilir.
T8: belirsizlikte fail-closed (finalize hata durumunda json yazmaz).

commit/verify/denetim yapilmadi — olcum CI windows job'unda dry-run ile dogrulanacak.

## Delta (adversarial denetim sonrasi guclendirme — kullanici Faz-3 talimati)
Eklenen korumalar (hepsi pozitif+negatif testli, self-test 16->26):
- Lock: paralel finalize/prepare O_EXCL kilit ile engellenir (T20/T21)
- atomic_write: temp+os.replace, yari-m yazim gozlemlenemez (T17) — TEK dosya atomik; iki dosyanin BIRLIKTE atomikligi garanti DEGLDIR (bilincli sinir; md+json cifti icin kabul riski raporlandi)
- kanit whitelist: yalniz diff --check sabiti + tools/*.py --self-test semasi kosar; sema-disi exit=-2 (T18/T19)
- BOM fail-closed; CRLF hash git blob semantigiyle (T12)
- staged!=worktree tespiti: commit'e bayat icerik gitmesi engellenir (T22-T24; strip bug'i delta'da bulundu+duzeltildi)
- mevcut json koruma: ayni icerikse idempotent skip; farkliysa veya bozuksa FAIL (yetkisiz overwrite yok)
- base-freshness: origin/master atasi kontrolu erken uyari
- reviewer parametresi registry validasyonlu; human HARDCODE kimlik dogrulama DEGILDIR — arac kimlik dogrulayamaz, kayit ancak insanin kendisi kosarsa gecerli (ciktida acik uyari)
SUPERSESSION BEYANI: review_prep.py limit 260->380 (korumalarin testleri zorunlu; test azaltilmadi).
Kalan riskler (dürüst): kilit sistem temp'inde — repo-bazli degil; crash sonrasi bayat kilit elle silinir; kanit komutlari builder'in kodunu kosar — kotu niyetli self-test'i arac bilemez (tek savunma gercek insan diff incelemesi).

## Delta-2 (Faz-4 bagimsiz delta denetimi bulgulari — kirmizi-yesil)
- CI-01 FIXED: allowlist tests artik modul adi (review_prep) — verifier '^[a-z0-9_]+$' bekliyor
- CI-02 FIXED: DECISION_LOG satirlari governance bicimi '| **D-201** | ... | ICRA | D-201 CLOSED_WITH_GAPS |'
- LOCK SAHIPLIK (kritik): eski Lock basarisiz acquire'da bile unlink yapiyordu — A'nin kilidini B silebilirdi. Kirmizi kanit T27-T29: artik token-sahiplikli; sahip degilse HICBIR SEY silmez, token calmaya karsi korumali.
- BULGU SIFIRLAMA (kritik): yuksek/orta/dusuk hardcode 0 idi — artik YALNIZ insanin raporundan parse edilir ('YUKSEK: n' tek satir); eksik/duplike -> FAIL; yuksek>0 -> onay kaydi URETILMEZ (T30-T32).
- GUVENILMEYEN KOD: kanit artik 'git show' ile export edilen SABITLENMIS commit agacinda kosar —
  commit'siz calisma dizini kodu yurutume sizamaz. Kalan gap (dürüst): incelenen kod zaten builder'in kodu;
  credential-rich ortamda yurutme riski ancak CI-kanit yeniden-kullanimiyla tam kapanir (ayri karar, acik gap).
- FAIL-CLOSED: staged_differs None/True ayrimi — belirsizlik durumunda finalize durur.
- kanit<3: sahte komut uretme YOK; modul+bagimlilik (tool_imports) gercek regresyon kaniti uretir.
- E2E durumu: derive_kanit artik bagimliliklari da ekler (office_bridge -> office_stream gibi);
  tek-modul PR'larda >=3 garantisi YOK — fail-closed + insan ek kanit yolu acik birakildi.
SUPERSESSION: limit 380->480 (koruma+test zorunlulugu). self-test 33/33 exit=0.

## Delta-3 (P0 konsolidasyon — F01..F07, master 18ae3562 merge)
- `tools/review_prep.py`: 479/480 satir (limit degismedi), LF sha256 `865921e10f4fae26dad9b75a6be6700111907235cfa61320dafb2077609ad86d`.
- F01: `kanit_argv()` shell/shlex kaldirildi, `sys.executable` + bosluklu yol + timeout testi (T34).
- F02: `--kanit=<cmd>` CLI eklendi (yalniz whitelist + agacta mevcut modul; `>=3` sert, sahte komut yok) (T35).
- F03: `scaffold()` bulgulari ayri satirlara aldi (`YUKSEK: ?\nORTA: ?\nDUSUK: ?`), round-trip testi (T36).
- F04: `is_critical_pr()` + `validate_docs(..., critical=True)` (`kritik is True`), `--builder`/`--builder-model` (T37-T38).
- F05: `Lock` fd close-before-unlink + `O_NOFOLLOW` + regular-file dogrulamasi (T20-T21, T27-T29).
- F06: `export_tree()` yalniz `100644/100755` blob + `safe_rel()` traversal engeli; `derive_kanit()` canli HERE okumaz (T39-T40).
- F07: Brief/Report/DECISION_LOG/ci_regression (33->40) guncellendi; allowlist `unfreeze_scope` tarihsel 16 notu korunur (limit degismedi).
- 44/45 vs 33/33: repo git gecmisinde `44/45` NOT_FOUND (olasi harici DSH harness; DSH yerel alana erisim yok, kayip test yok).
- Olcum (Linux Ubuntu, Python 3.10.12): `python3 tools/review_prep.py --self-test` -> 40/40 OK, exit 0. Yerel Windows: NOT_RUN (CI windows job'u ayri olcecek). Bagimsiz review: YOK (`D-201-review.json` insanda).

## Delta-4 (R02/R06 onayli final kapatma)
- R02 FIXED: `cmd_finalize` artik `report_sha256` degerini dogrulanan `lf_raw` bellek baytlarindan hesaplar (diskten tekrar okuma/TOCTOU kapali; `tools/review_prep.py` 480/480 satir, 40/40 self-test).
- R06 FIXED: `D-201_allowlist.json` `unfrozen`/`unfreeze_scope`'a yalniz `D-201_INDEPENDENT_REVIEW.md` ve `D-201-review.json` eklendi (43/55 satir); izole `/tmp` E2E gate pozitif/negatif dogrulandi.
- Acik kalan riskler (R01/R03/R04/R05): whitelist sandbox DEGILDIR; credential bulunan ortamda guvenilmeyen aday kod calistirilmaz; merge blocker karari bagimsiz reviewer'dadir. Provenance: ortam `Devin`, model `Gemini 4 Neon` (kesin surum ortamdan dogrulanamadi / UNVERIFIED).

## delta-5 — DSH Y-1/O-1/O-2 (63/63 test, 479/480 satir)
- Y-1 RED/GREEN: numerik run_id provenance-URL baglantisiz sahte-CI kaniti kabuldu -> `evidence_run_binding` ret + `dogrulama:dogrulanmamis_harici_beyan` + finalize uyarisi (T65/T66). RESIDUAL: run'in varligi offline dogrulanamaz; gate'te CI-run dogrulamasi AYRI KARAR (ci_gate korunan).
- TOCTOU repro: token-okuma->unlink penceresinde P2 kilidi silinebildi (enjekte). Accidental kapatma token-kontrolunde; tam kapatma yalniz fd-held locking ile olur, R05 sozlesmesini degistirir — AYRI KARAR onerisi; bu turda kod degismedi. O-2: url_ok ci_gate desenleriyle birebir esitlendi.
- delta-6/7 (yerel aday, push yok): D-1 kok-dizin non-md paritesi ve D-2 transitif kanit bagimliligi kapatildi; delta-7'de coklu-import dependency tespiti T33/T68 karsi-ornekleriyle ve POSIX FIFO/special-file icin O_NONBLOCK fail-closed ret T51 ile dogrulandi. self-test 65/65 exit=0; rapor gercek 80/80 satir (splitlines ve newline sonu). TOCTOU/external-evidence kimlik baglanti riskleri ayri karar olarak acik. delta-8 (bagimsiz denetim B-1/B-2/B-3): T51 Windows'ta uydurma PASS yerine gercek olcum (aygit=NUL olculur; symlink/fifo POSIX yoksa NOT_RUN) — 65/65 korundu; DECISION_LOG delta-6/7 kaydi + regression erratum + master->aday bayt-prefix; B-4/B-5 ACIK bulgu. delta-9 (B-4/B-5 kapanisi): lock_dir olusturma hatasi kontrollu durma (traceback yok; `lock_dir_unavailable` + False — T69, RED: fix'siz delta-8'de FAIL/exit=1, GREEN: 66/66 exit=0); bicim-only sikistirma ile 480/480 korundu (test/kontrol silinmedi); brief Kapsam guncel olcumle uyumlu, tarihsel bolumler etiketli; regression 65->66. Push/merge YOK.
