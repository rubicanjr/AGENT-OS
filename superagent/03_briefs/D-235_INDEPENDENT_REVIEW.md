# D-235 DELTA REVIEW — 5a927129a7c6fe2f9451902ae08f7ae89e6c551a..2cd1a3d49665df84db6b9708d76488082dedd038

## Gercek Durum (kanita bagli)

Delta TEK dosyadan olusuyor: `scripts/office_verifier_d235.ps1` (M). `git diff --name-status` ciktisi yalniz bu satiri dondurdu; `scripts/ci_gate.py` ve `scripts/ci_regression.txt` icin delta diff'i BOS (bu iki dosya PR'in onceki turlarinda degismis, bu turda degismedi).

Delta'nin icerigi, `origin/master:scripts/office_verifier_d139.ps1` sablonunun `D-139` -> `D-235` degisimiyle BAYT-ESIT kopyasidir (olculdu: `tmpl_eq True`). Yani bu turda yeni olcum mantigi ICAT EDILMEDI; d235 verifier'i master'daki guvenilen sablonla hizalandi. Sablonda zaten bulunan uc davranis bu turda d235'e tasindi:
- `scripts/office_verifier_d235.ps1:17` — `DirectorySeparatorChar` tabanli repo-disi TestDir kontrolu (Windows/Linux ayrimi).
- `scripts/office_verifier_d235.ps1:73` — `$mod` cozumlemesi `tools\` yoksa `scripts\` altina dusuyor.
- `scripts/office_verifier_d235.ps1:76-80` — self-test icin "exit 0 VE cikti bos degil" kosulu (`exit0+output`), bos-cikti fail-open'u kapatiyor.

Kapi tarafinda bu hizalamanin sonucu: `scripts/ci_gate.py:521-523` sablon-pini muafiyeti, base'de OLMAYAN ve sablonla bayt-esit olan `office_verifier_dNNN.ps1` dosyasini korunan yol saymiyor. Muafiyet yalniz `blob(root, base, p) is None` (yeni dosya) kosulunda gecerli; mevcut bir verifier'i degistirmek her zaman korunan yoldur. Sablon okunamazsa `tmpl = b""` olur ve karsilastirma yalniz bos dosyada eslesir -> fail-closed (`scripts/ci_gate.py:516`).

Kayit butunlugu olculdu: `qa_reports/D-235-review.json` icindeki `report_sha256` = `6701303772981ea18ae79b48b3ec1846a6dd611e3a0f31c8631fcce4d28c8011`, rapor dosyasinin `sha256sum` ciktisiyla AYNI; `reviewed_sha=11414351...` HEAD'in ATASI (`ancestor_ok`); `reviewer=deepseek` != `builder=devin`; verdict satiri raporda TAM BIR KEZ (`D-235_INDEPENDENT_REVIEW.md:65`), `D-235_REPORT.md` icinde verdict-formatli satir YOK.

Kritik surec gozlemi: `scripts/office_verifier_d235.ps1` kapanis yolu DEGIL (`scripts/ci_gate.py:209-215` `closing()` listesinde yok). Dolayisiyla review'dan (1141435) sonra bu dosyanin degismesi `contributed()` (`scripts/ci_gate.py:265-278`) tarafindan "kapanis yolu olmayan degisiklik" olarak yakalanir ve DELTA REVIEW zorunlu olur. Bu tur, mekanizmanin dogru calistiginin kanitidir: kapi bu PR'i yeni review kaydi yazilmadan YESIL gecirmez.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Olcum aracinin review sonrasi degistirilmesi (olcumu yumusatma) | `scripts/office_verifier_d235.ps1:1-118` | `ci_gate.py:265-278` `contributed()` + `:416-417` "review'dan sonra yalniz kapanis yollari" -> DELTA REVIEW | Delta review turu tamamlanana kadar agac gate'te KIRMIZI; kapanis commit'i cozer |
| Sablon-pini muafiyetiyle korunan yoldan kacma | `ci_gate.py:521-523` | Muafiyet yalniz YENI dosya + bayt-esit sablon; sablon `origin/master`dan (`ci_gate.py:35,516`) | Sablonun kendisi zayifsa zayiflik devralinir (pre-existing) |
| Verifier'in "calisti mi" olcumunun zayifligi | `ci_gate.py:240-242` `verifier_ok` yalniz `[switch]$DryRun` + `$BaseRef` string'i arar | Sablon bayt-esitligi + review zinciri | String varligi ile davranis ayni sey degil (pre-existing) |
| Self-test'in kosmadan gecmesi | `office_verifier_d235.ps1:76-80` | exit 0 + cikti uzunlugu > 0 | Tek karakter cikti yeterli (pre-existing, master sablonunda ayni) |
| Test adinin `scripts/` altina yonlendirilmesi | `office_verifier_d235.ps1:73` | `^[a-z0-9_]+$` ad filtresi + regresyon tabani (`ci_gate.py:478-493`) | `scripts/*.py` icinde self-test'i olmayan dosya secilebilir (pre-existing) |
| Sahte/tutarli review kaydi | `qa_reports/D-235-review.json` | `report_sha256` + `reviewed_sha` atalik + `reviewer != builder` + tek verdict satiri | `[CAPABILITY_GAP: review_provenance]` — beyanli, D-220 operator capasi |
| Kullanici makinesinde kod / token / egress | Delta'da YOK (yalniz .ps1 olcum betigi) | — | Delta bu yuzeyi degistirmiyor |

## B) Bulgular

### Onceki tur bulgularinin durumu (drill11, reviewed_sha 1141435)

Onceki turun verdict'i `yuksek=0 orta=2 dusuk=3` idi. Bu turda olculen: onceki bulgularin konusu olan `scripts/ci_gate.py`, `tools/office_pilot.py`, `tools/test_pilot_genel.py`, `tools/test_office_pilot.py`, `scripts/ci_regression.txt` dosyalari DELTA'DA DEGISMEDI (`git diff --name-status` yalniz verifier'i dondurdu). Bu nedenle onceki ORTA/DUSUK bulgular bu delta tarafindan ne kapatildi ne de agirlastirildi: durum onceki turdaki gibi ACIK/KISMEN'dir; bu turda yeniden olculmedi (UNVERIFIED: kosulmadi). Onceki turun YUKSEK bulgusu yoktu; bu turda da YUKSEK sinifina giren yeni bir sey olculmedi.

### Yeni bulgular (bu delta)

**D-1 — DUSUK — `scripts/office_verifier_d235.ps1:76-80`**
Senaryo: Sablon hizalamasiyla d235 verifier'i artik "exit 0 VE bos olmayan cikti" istiyor. D-235 allowlist `tests` listesi `test_pilot_genel` ve `test_office_pilot`; bu iki modulun self-test ciktisi bos ise olcum FAIL'e doner. Yon fail-closed oldugu icin guvenlik regresyonu degil, fakat PR'in kendi olcumunu etkileyebilir.
Durum: UNVERIFIED (kosulmadi) — modullerin cikti urettigi bu turda olculmedi; CI windows job'u `-DryRun` ile gorecektir.
Oneri: kabul kaniti olarak CI windows job log'unda `selftest:test_pilot_genel ... outlen>0` satirini PR kapanisinda goster.

**D-2 — DUSUK — `qa_reports/D-235-review.json` (`reviewed_sha=1141435`) vs HEAD `2cd1a3d`**
Senaryo: Kayit HEAD'i kapsamiyor; `scripts/office_verifier_d235.ps1` kapanis yolu olmadigi icin gate su an DELTA REVIEW ister.
Durum: Bu, zincirin TASARLANMIS ara durumudur (kayit reviewed_sha'si geride, kapanis commit'i son tur raporuyla degistirir). Tek basina bulgu degil; kapanis commit'i bu raporun sha256'siyla yazilmazsa gate kirmizi kalir.
Oneri: kapanis commit'inde `reviewed_sha` bu turun commit'ine cekilsin, `report_sha256` bu raporun bayt-ayni ozeti olsun.

**D-3 — DUSUK — `superagent/00_charter/DECISION_LOG.md` (delta'da degismedi)**
Senaryo: Kapanis satirinin icerigi (karar durumu/ID) bu turda okunmadi; kapsam disiplini geregi yalniz delta dosyasi incelendi.
Durum: UNVERIFIED (kosulmadi).
Oneri: kapanis commit'inde DECISION_LOG satirinin yalniz EKLEME oldugu (`ci_gate.py:274` `append_only`) CI gate ciktisindan dogrulansin.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari, PR verdict'ine SAYILMAZ)

1. **ORTA — `scripts/ci_gate.py:240-242`**: `verifier_ok()` yalnizca iki alt-dizgi varligina bakiyor; verifier'in gercekten `-DryRun`/`-BaseRef` davranisini uyguladigini olcmuyor. Master'da zaten mevcut; bu PR exposure'i artirmiyor (sablon pini ile ayni zayifligi devraliyor). D-24x adayi.
2. **ORTA — `scripts/office_verifier_d139.ps1:76-80` (sablon)**: "cikti bos degil" kontrolu tek karakterle saglanir; self-test'in gercekten N test kosturdugu olculmuyor. Pre-existing; d235 bu turda sablona hizalandigi icin ayni sinir devralindi. D-24x adayi.
3. **ORTA — `scripts/office_verifier_d139.ps1:73` (sablon)**: `scripts\` fallback'i, allowlist `tests` girdisinin `tools/` disindaki bir betige cozulmesine izin veriyor; regresyon tabani bunu kismen sinirliyor. Pre-existing. D-24x adayi.
4. **ORTA — `[CAPABILITY_GAP: review_provenance]`**: tutarli sahte review kaydi mekanik olarak engellenemez; `report_sha256`/`reviewed_sha`/`reviewer != builder` yalniz tutarsiz sahteciligi yakalar. AGENTS.md'de beyanli, D-220 ile operator merge kararina capali. Bu PR exposure'i AZALTIYOR (G-1/G-2/G-6 tutarsizlik sinifini kapatti). D-241 adayi.
5. **DUSUK — squash-merge yapisal izi**: `reviewed_sha`'nin master tarihinde bulunmamasi squash'in dogal sonucudur; bulgu degil.

## C) Sonuc

YUKSEK: 0 ORTA: 0 DUSUK: 3

Incelenen tam SHA: `2cd1a3d49665df84db6b9708d76488082dedd038` (delta tabani `5a927129a7c6fe2f9451902ae08f7ae89e6c551a`).

Merge tavsiyesi: **Kosullu EVET.** Delta, olcum aracini guvenilen master sablonuyla bayt-esit hizalar; yeni yetki/egress/token yuzeyi acmiyor, kapi semantigini zayiflatmiyor ve kapi bu degisikligi dogru sekilde DELTA REVIEW'a tabi tutuyor. Kapanis icin zorunlu: (a) bu raporun bayt-ayni hali `D-235_INDEPENDENT_REVIEW.md` olarak yazilsin, (b) `qa_reports/D-235-review.json` `reviewed_sha`'si kapanis oncesi HEAD'e cekilsin ve `report_sha256` bu raporla esitlensin, (c) CI `ubuntu`+`windows`+`gate` uc job kapanis commit'inde YESIL olsun, (d) D-1 icin windows log'unda `outlen>0` kaniti gorulsun. Merge operatorundur (C-1).

## D) KANIT

komut: git diff --name-status 5a927129a7c6fe2f9451902ae08f7ae89e6c551a..2cd1a3d49665df84db6b9708d76488082dedd038 | exit: 0
komut: git diff 5a927129a7c6fe2f9451902ae08f7ae89e6c551a..2cd1a3d49665df84db6b9708d76488082dedd038 -- scripts/ci_gate.py scripts/ci_regression.txt | exit: 0
komut: python3 -c "a=open('scripts/office_verifier_d139.ps1',encoding='utf-8-sig').read();b=open('scripts/office_verifier_d235.ps1',encoding='utf-8-sig').read();print('tmpl_eq',a.replace('D-139','D-235')==b)" | exit: 0
komut: git show origin/master:scripts/office_verifier_d139.ps1 | grep -n "outlen\|scripts\\\\\|DirectorySeparatorChar" | exit: 0
komut: sed -n '505,535p' scripts/ci_gate.py | exit: 0
komut: sed -n '205,220p' scripts/ci_gate.py | exit: 0
komut: sed -n '263,300p' scripts/ci_gate.py | exit: 0
komut: sha256sum superagent/03_briefs/D-235_INDEPENDENT_REVIEW.md | exit: 0
komut: cat superagent/04_docs_memory_context/qa_reports/D-235-review.json | exit: 0
komut: grep -nE "YUKSEK: [0-9]+ ORTA: [0-9]+ DUSUK: [0-9]+" superagent/03_briefs/D-235_INDEPENDENT_REVIEW.md superagent/03_briefs/D-235_REPORT.md | exit: 0
komut: git merge-base --is-ancestor 11414351c52772d1f08ca0bdf19f154f863b69e4 HEAD && echo ancestor_ok | exit: 0
komut: git log --oneline -3 && cat scripts/ci_regression.txt | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
