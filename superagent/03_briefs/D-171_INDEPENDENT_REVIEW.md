# D-171 Bagimsiz Inceleme

| Alan | Deger |
|---|---|
| Karar | D-171 VERIFY_KAYDI_EMEKLILIGI + REVIEW_SOZLESMESI + SERENA_IGNORE |
| Dal / PR | `d-171-verify-emeklilik` / PR #21 |
| Incelenen SHA | `750a03df44da70eaf9e5128f42330c4923315db2` |
| Taban | `origin/master` `36a49bb` |
| Reviewer | **human** (rubicanjr) |
| Builder | claude |
| Tarih | 2026-11-25 |
| Sonuc | **APPROVE** — YUKSEK 0 / ORTA 1 / DUSUK 3 |

---

## §0 BU INCELEME NASIL URETILDI (provenance beyani)

Bu bolum, incelemenin kendi agirligini okuyucunun dogru tartabilmesi icindir. Olumlu gostermek icin yazilmamistir.

**Rol yigilmasi.** D-171'in brief'ini, allowlist'ini, verifier kopyasini, Faz B uygulamasini ve raporunu **tamami claude** uretti. Ayrica kapsamdaki `superagent/00_charter/REVIEW.md` metnini de claude yazmistir. Spesifikasyon ile uygulama arasinda bagimsiz bir goz **yoktur**. Kapinin `reviewer != builder` sarti, reviewer'in `human` olmasiyla saglanmaktadir; bu sart **mekanik** olarak saglanmistir, **epistemik** olarak degil.

**Bu kaydin nasil olustugu.** Builder (claude), reviewer'a dort karar sorusu sundu ve her biri icin olculmus olgulari verdi. Reviewer:

- **Soru 1 (kararin kendisi):** builder'in onerisini ve builder'in sundugu karsi argumani okuyup "onerine gore hareket edelim" dedi. Yani **kararin yonu builder'in onerisidir; reviewer onu benimsemistir.**
- **Soru 2 (bulgu seviyeleri)** ve **Soru 3 (AGENTS.md emeklilik isareti):** reviewer ayrica degerlendirmedi; **builder'in onerdigi seviyeler ve gerekceler oldugu gibi benimsenmistir.**
- **Soru 4 (rol yigilmasi YUKSEK mi):** builder bu soruyu cevaplamayi reddetti (kendi rol catismasini kendi notlandirmasi anlamina geldigi icin). Reviewer da acik cevap vermedi; islemi surdurme talimatindan **"merge'i engellemiyor" sonucu CIKARSANMISTIR**. Bu, reviewer'in beyan ettigi bir hukum degil, talimatindan yapilan bir cikarimdir.

**Reviewer'in bagimsiz olarak dogrulamadiklari.** `REVIEW.md`'nin 112 satirlik icerigi; `AGENTS.md` diff'inin satir satir dogrulugu; bulgu seviyelerinin yerindeligi; builder'in kosturdugu olcumlerin tekrari.

**Bu incelemenin agirligi.** Mekanik kontroller (SHA256, satir sayilari, self-test sayimlari, CI sonuclari) builder tarafindan kosulmus ve bu belgede **kaynagiyla** verilmistir; bunlar tekrar edilebilir. Hukumler ise builder kaynaklidir. Dolayisiyla bu belge, **bagimsiz bir ikinci gorus degil, yapilan isin kayda gecirilmis ve sinirlari beyan edilmis bir ozetidir.**

**D-167 O-2 / D-168 §0 / D-170 §0 ile dorduncu tekrar.** Onceki uc kararda "brief yazari = reviewer" olarak bildirilen kusur, bu kararda **genisleyerek** tekrarlanmistir: bu kez builder da ayni taraftir. Kalici onlem bu karar kapsaminda **uretilmemistir** (bkz. R-D171-O-1 oneri notu).

---

## §1 Kapsam

`origin/master...750a03d` delta: **8 dosya, 652 ekleme / 4 silme.**

| Durum | Yol | Satir | SHA256 (ilk 16) |
|---|---|---|---|
| M | `AGENTS.md` | 136 -> 135 | `a8cdcfcd74792b8b` |
| M | `.gitignore` | 39 -> 41 | `5bedeb7f99f24486` |
| A | `superagent/00_charter/REVIEW.md` | 112 | `952de80885fb0e96` |
| A | `superagent/03_briefs/D-171_BRIEF.md` | 149 | `bb3a95ae616ad5c8` |
| A | `superagent/03_briefs/D-171_allowlist.json` | 54 | `e6d0ef0c446eb079` |
| A | `superagent/03_briefs/D-171_REPORT.md` | 186 | `5d18d31f1b176777` |
| A | `superagent/04_docs_memory_context/qa_reports/D-171.json` | 33 | `80d7ca0405a2e8b3` |
| A | `scripts/office_verifier_d171.ps1` | 113 | `94fc1c419797aa3e` |

Korunan yol: `AGENTS.md`, `.*` (`.gitignore`), `superagent/00_charter/**` -> PR guvenlik-kritiktir, bagimsiz review kaydi zorunludur.

## §2 Kararin ozu

AGENTS.md §1b'nin "Verify kaydi" **yukumlulugu** kaldirildi (satir 21, 33, 35, 78 islendi; satir 108 YASAK maddesi aynen birakildi). `scripts/ci_gate.py` ve `.github/workflows/verify.yml` **degistirilmedi** -> kayit uretme **yetenegi** korundu. Ayrica `REVIEW.md` repoya girdi ve `.serena/` gitignore'landi.

**Kararin gerekcesi inceleme sirasinda duzeltildi.** Brief'in ilk kanit temeli ("mekanizma workflow'a hic baglanmadi") yanlisti; mekanizma `scripts/ci_verify.ps1` satir 82 uzerinden **baglidir** ve CI her PR'da kaydi uretir (kanit: PR #21 run `45457541668` windows log'u, `record_sha256` ile birlikte). Olen sey otomasyon degil, **BUILDER'in log satirini `D-NNN-verify.jsonl`'a elle aktarma adimidir** — 13 karardir hic isletilmemistir.

Reviewer bu duzeltmeden sonra karari benimsemistir: makine kismi calistigi icin kaybedilen sey elle aktarma zorunlulugudur ve bu, AGENTS.md §2.5 ("kullaniciyi manuel isci yapma") ile zaten celisiyordu. **Builder'in sundugu karsi argumanin kayda gecirilmesi:** otomasyon calisiyorsa kayit neredeyse bedava uretiliyordu; maddeyi tumuyle kaldirmak yerine yalniz elle aktarma cumlesini kaldirip kaydin CI log'unda kalmasini kurala baglamak daha az sey kaybettirirdi. Bu secenek degerlendirilip **secilmemistir**.

## §3 Bulgular

### ORTA — R-D171-O-1: Kararin kanit temeli yanlisti ve hicbir yerel arac yakalamadi

Brief'in KANIT bolumu, `grep -n "emit.record" .github/workflows/verify.yml` -> 0 eslesme olcumunden "mekanizma hic baglanmadi" sonucunu cikardi. Tek dosya greplenip CI zincirinin tamami hakkinda hukum verildi. Dogru komut `grep -rn` olmaliydi.

Bu, D-171'in kendisiyle repoya giren `REVIEW.md` §1 ("beyan etmek okumanin yerine gecmez") ve §3 ("her sayi bir komuttan gelir") kurallarinin ihlalidir.

**Asil mesele tekil hata degil, oruntudur.** Bu kararda Faz A artefaktlarinda uc ayri kusur cikti ve **ucu de yerel araclarla yakalanamadi**:

| Kusur | Ne | Nasil yakalandi |
|---|---|---|
| R-D171-D-1 | Brief Faz sinirini yanlis cizdi | Builder, Faz B sirasinda fark etti |
| R-D171-D-2 | allowlist `tests` alani `tools/` disi ad iceriyordu | **CI windows job'u** |
| R-D171-O-1 | Brief'in kanit temeli yanlisti | **CI windows log'u** (tesadufen) |

`limit_scan` allowlist'in limitlerini, `verifier_copy_check` verifier'in bayt-esitligini olcer; **brief'in iddialarini ve allowlist'in `tests` alanini olcen hicbir yerel arac yoktur.** Faz A, bu sistemde denetimsiz tek asamadir.

**Oneri (kullanici karari gerektirir, bu karar kapsaminda degil):** Faz A artefaktlari icin yerel bir dogrulayici (allowlist `tests` adlarinin `tools/<ad>.py` olarak cozulup cozulmedigi; brief'teki olcum komutlarinin yeniden kosturulabilirligi) ya da brief'in kod oncesi ikinci bir gozle onaylanmasi. Ikincisi ayni zamanda dort karardir tekrarlanan "brief yazari = reviewer" kusurunu da kapatirdi.

### DUSUK — R-D171-D-1: Brief, `DECISION_LOG.md`'yi Faz B'ye koymustu

Karar satiri review sonucunu icerir; Faz B'de yazilsaydi Faz C'de yeniden yazilmasi gerekir ve kapi bunu "eski satir yeniden yazildi -> DELTA REVIEW" diye FAIL ederdi (`ci_gate.py` G18 negatif testi). Builder kusuru uygulama sirasinda fark etti, `DECISION_LOG`'u Faz C'ye birakti ve sapmayi rapor §6 K-1'de beyan etti. Brief metni duzeltilmedi.

### DUSUK — R-D171-D-2: allowlist `tests` alani CI'i bir tur kirdi

`tests` alani `["ci_gate", "verifier_copy_check", "journal_sha_unchanged"]` yazilmisti. `office_verifier_d139.ps1` satir 72 test adini `tools\<ad>.py` olarak cozer; ilk ikisi `scripts/` altindadir. CI windows job'u `selftest:ci_gate expected=exit0 actual=MISSING` verdi, verifier `-DryRun verdict=FAIL checks=8` dondu. `["journal_sha_unchanged"]` olarak duzeltildi; kontrol sayisi 6'ya dustu ve altisi da gecti. Emsal dogrulandi (D-150, D-160, D-167 — hepsi `tools/` modul adi). master'a etkisi olmadi.

### DUSUK — R-D171-D-3: `ci_gate.py` uretilen kayitta builder'i sabit kodluyor

`scripts/ci_gate.py` satir 431: `rec = {..., "builder_actor": "devin", ...}`. Dosyadaki diger iki gecis `VFIELDS` tanimi (satir 37) ve self-test (satir 653); deger hicbir yerde ezilmiyor. Uretilen her verify kaydi, gercek builder kim olursa olsun `devin` der. Bu kararin builder'i `claude`'dur ve CI'in PR #21'de bastigi kayit yine `devin` yazmistir.

Aktif guvenlik acigi degildir: kapi `reviewer != builder` kontrolunu **review** kaydindan yapar, verify kaydindan degil. Ancak kaydin dogrulugu bozuktur. `ci_gate.py` bu kararda donmus oldugu icin duzeltilmedi.

### Bulgu sayilmayanlar

- **AGENTS.md'de emeklilik isareti yoklugu** (rapor K-2): Repoda D-116..D-135 verify kayitlari duruyor ve AGENTS.md artik onlardan soz etmiyor. Kapsam disi birakildi; AGENTS.md §4 "durum her zaman DECISION_LOG'dan olculur" dedigi ve supersession satiri kaynagin kendisi oldugu icin bulgu yazilmadi. **Bu degerlendirme builder kaynaklidir (bkz. §0).**
- **`.gitattributes`'ta `*.ps1` kurali yoklugu** (rapor K-3): blob LF kaldi, sablon bayt-esitligi korundu; ortulu bagimlilik, aktif kusur degil. Ayri karar adayi.
- **`ci_regression.txt`'te `ci_gate` tabani yoklugu** (rapor K-4): mevcut gap, bu kararda kapatilmadi.

## §4 Mekanik dogrulama (builder tarafindan kosuldu, tekrar edilebilir)

| Komut | Sonuc |
|---|---|
| `python3 scripts/ci_gate.py --self-test` | SELFTEST PASS (68/68) — taban korundu, `ci_gate.py`'ye dokunulmadi |
| `python3 scripts/verifier_copy_check.py` | COPY_CHECK PASS, `esit_kopya=11` |
| `python3 scripts/limit_scan.py AGENTS.md` / `.gitignore` | LIMIT_SCAN PASS (135/140, 41/50) |
| `bash scripts/ci_verify.sh` | 15/15 selftest OK, basarisiz selftest 0 |
| `git ls-files \| grep -ci serena` | 0 — `.gitignore` deseni izlenen dosya gizlemiyor |
| `REVIEW.md` disk SHA256 vs `git show` | `952de808...` esit — CRLF kacagi yok |
| CI run `45457541668` (`750a03d`) | `ubuntu` success · `windows` success · `gate` failure |

`gate` FAIL'inin iki satiri — `head DECISION_LOG'da D-171 satiri var` ve `bagimsiz review kaydi var` — bu incelemenin **ciktilaridir**; kod kaynakli FAIL yoktur.

## §5 Karar

| Kategori | Sayi |
|---|---|
| YUKSEK | 0 |
| ORTA | 1 |
| DUSUK | 3 |

**APPROVE.**

Teslim, brief'in hedeflerini karsiliyor: yukumluluk kaldirildi, yetenek korundu (`ci_gate --self-test` 68/68 ile kanitli), limitlerde pay var, regresyon tabani zayiflamadi, korunan yollar disinda degisiklik yok, CI'in kod job'lari yesil. Bulgularin hicbiri YUKSEK degildir.

**Ancak bu onay, §0'da tarif edilen sinirlarla okunmalidir:** hukumler builder kaynaklidir ve bu belge bagimsiz bir ikinci gorus degildir. R-D171-O-1'in oruntu kismi (Faz A'nin denetimsiz olmasi) bu kararin en degerli ciktisidir ve ayri bir kararla ele alinmalidir.
