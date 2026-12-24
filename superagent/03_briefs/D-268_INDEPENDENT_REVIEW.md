# D-268 DELTA REVIEW — JWT maskeleme ve ic ice deger (f803f56 -> 6ac7efc)

## Gercek Durum (kanita bagli)

Delta kapsami olculdu: `git diff --name-status f803f56..HEAD` yalniz `M superagent/03_briefs/D-268_allowlist.json` dondurdu; `--stat` 1 dosya / 1 ekleme / 1 silme. `--numstat` ile `scripts/ci_regression.txt` ve `tools/redaction.py` icin delta satiri YOK (bos cikti) — yani bu iki dosya f803f56'dan beri degismedi. Delta tek satir: `"scripts/ci_regression.txt": 38` -> `43`.

Limit zorlamasi olculdu: `scripts/office_verifier_d268.ps1:27-34` limitleri allowlist JSON'dan okuyup `$n -le $lim` ile karsilastiriyor, dosya yoksa FAIL. `wc -l` sonucu: `scripts/ci_regression.txt` = 40 satir, `tools/redaction.py` = 256 satir (limit 270), `scripts/office_verifier_d268.ps1` = 121 satir (limit 135). Yani 38 limiti ile bu agac KIRMIZI olurdu; 43 ile YESIL. Artirim kapiyi "atlamiyor", kapiyi calisir tutuyor — ancak limitin kendisi PR'in unfrozen dosyasinda oldugu icin kapi girdisi PR tarafindan yaziliyor.

Beyan olcumu: `grep -n "D-268"` DECISION_LOG'da D-268 satiri BULMADI (yalniz `D-268_REPORT.md:42` icindeki karar satiri taslagi var) ve o satirda supersession olarak yalniz `redaction 225->270` yaziyor; `ci_regression 38->43` beyan edilmemis. `grep -i "supersession|ci_regression|43"` DECISION_LOG'da D-254/D-255/D-267 gibi kararlarda `ci_regression 35->36`, `36->38`, `38->42` supersession'larinin duzenli beyan edildigini gosteriyor — yani bu repoda limit artirimini karar satirinda beyan etmek yerlesik norm; D-268 delta'si bu normu kaciriyor.

Rapor SHA tablosu: `sha256sum` allowlist icin `f6b7d8c8...` veriyor, `D-268_REPORT.md:52` ise `8f72d940...` yaziyor. Bu, delta sonrasi tablonun eskimis olmasidir ve kapanis commit'inde yenilenecegi beyan edildi — bulgu sayilmadi (asagida D-2 notu).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi girdisini (limit) PR'in kendisi yazmasi | `superagent/03_briefs/D-268_allowlist.json:28-38` + `scripts/office_verifier_d268.ps1:27-34` | Limit allowlist'ten okunur, dosya yoksa FAIL; `ci_gate.py --frozen-only` degisen yolu denetler; supersession beyan zorunlulugu (AGENTS.md §3 Faz B/3) | Limit artirimi mekanik olarak engellenmiyor; beyan disiplini tek capa. Pre-existing (CAPABILITY_GAP: ci_tanimi_pr_icinden) |
| Regresyon listesinin sessizce buyumesi/kuculmesi | `scripts/ci_regression.txt` (40 satir) | `ci_gate.py` regresyon listesinin kuculmemesini olcer; satir limiti 43 | 3 satirlik pay birakildi; pay icinde kalan eklemeler limit kontrolune takilmaz |
| Kayit butunlugu: karar satirinda eksik supersession | `superagent/03_briefs/D-268_REPORT.md:42` | Karar satiri sablonu; DECISION_LOG'a kapanista tasinacak | Bu turda beyan eksik; kapanista duzeltilmezse kalici kayit eksik olur |
| Donmus dosyalarin gorunmeden degismesi | tum agac | `--no-renames`, harf duyarli frozen kontrolu, journal degisemez | Bu delta'da donmus dosya degisimi YOK (olculdu) |
| Kullanici makinesinde kod: token/subprocess/egress | `tools/redaction.py` (bu delta'da degismedi) | Onceki turda incelendi | Bu delta yeni yuzey acmiyor |

## B) Bulgular

**O-1 — ORTA — `superagent/03_briefs/D-268_allowlist.json:30` (ve beyan yeri `superagent/03_briefs/D-268_REPORT.md:42`)**
Senaryo: `scripts/ci_regression.txt` satir limiti 38'den 43'e cikariliyor. Dosya 40 satir oldugu icin artirim olmadan verifier `line:scripts/ci_regression.txt` kontrolunde FAIL verirdi; artirimla PASS oluyor. Bu, kapiyi atlamak degil (limit hala zorlaniyor, 40 <= 43), fakat limit bir kapi girdisidir ve PR'in kendi unfrozen dosyasinda durur. Repo normu limit artirimini karar satirinda `LIMIT SUPERSESSION` olarak beyan etmektir (DECISION_LOG'da D-254/D-255/D-267 ornekleri: `ci_regression 35->36`, `36->38`, `38->42`). D-268 karar satirinda yalniz `redaction 225->270` beyan edilmis; `ci_regression 38->43` beyan edilmemis. Sonuc: kayit butunlugunde eksik beyan; denetci limit degisikligini karar metninden goremez.
Onerilen duzeltme: karar satirina `LIMIT SUPERSESSION: redaction 225->270, ci_regression 38->43` yaz; gerekce olarak "dallar sirayla birlesince ortak liste uzuyor" ifadesini ekle. Kalici onlem: limit artirimini `ci_gate.py`'de mekanik olarak "supersession beyani yoksa RED" seklinde olc (D-24x aday).

**D-1 — DUSUK — `superagent/03_briefs/D-268_allowlist.json:30`**
Senaryo: limit 43, gercek dosya 40 satir; 3 satirlik pay birakildi. Bu pay icinde kalan eklemeler (ornegin baska bir dalin merge'inden gelen 2-3 satir) limit kontrolune hic takilmadan gecer; limitin "kuculme/buyume" sinyali zayiflar.
Onerilen duzeltme: payi daralt (41) ya da pay gerekcesini karar satirinda acikca yaz ("merge sirasinda 3 satir pay birakildi").

**D-2 — DUSUK (bulgu degil, not) — `superagent/03_briefs/D-268_REPORT.md:52`**
`sha256sum` allowlist icin `f6b7d8c8dadbe385cef202c6b0555198528ce3d745baaef77e40b4f983baf101` veriyor; rapordaki tablo `8f72d940...` gosteriyor. Delta sonrasi tablo eskimis; kapanis commit'inde yenilenecegi beyan edildi, bu nedenle verdict sayimina dahil edilmedi.

### Onceki bulgularin durumu (f803f56 turu)

Bu delta `tools/redaction.py`, `scripts/ci_regression.txt` ve `scripts/office_verifier_d268.ps1` icerigine dokunmadi (`git diff --numstat` bos). Bu nedenle:
- Onceki turun `tools/redaction.py` uzerine bulgulari (JWT bicimi, ic ice alan, duz metin yolu) **ACIK / degismedi** — kod ayni, yeni kanit yok; beyanli gap'ler `D-268_BRIEF.md` CAPABILITY_GAPS bolumunde duruyor (kisa_deger, ic_ice_diger_alan, ic_ice_duz_metin, jwt_bicimi, noktali_rastgele).
- Onceki turun limit/kayit bulgulari **KISMEN** — limit zorlamasi hala calisiyor (40 <= 43 olculdu), ancak beyan eksikligi (O-1) bu turda yeni olarak eklendi.
- Onceki turda kapanmis sayilan bulgular icin yeni kanit uretilmedi; durumlari **degismedi** olarak birakildi. Onceki tur sayimlari: yuksek=0 orta=1 dusuk=1 (bu turun kendi sayimi asagidadir).

## Kapsam-disi mimari gozlemler (D-24x karar adayi, ORTA)

1. **Allowlist/limit PR tarafindan yaziliyor** — `scripts/office_verifier_d268.ps1:27-34` limitleri PR'in unfrozen `D-268_allowlist.json`'undan okur. Bu master'da zaten mevcut (CAPABILITY_GAP: ci_tanimi_pr_icinden) ve bu PR exposure'i artirmiyor (limit hala zorlaniyor). D-24x aday: limit artirimini `ci_gate.py`'de "supersession beyani yoksa RED" olarak mekaniklestir.
2. **Squash-merge sonrasi `reviewed_sha` master tarihinde bulunmaz** — yapisal sonuc, PR bulgusu degil.
3. **Review kaydinin yeni SHA'yi tasimamasi / eksik kapanis kaydi** — kapanis commit'inde yenilenecek; bulgu degil.

## C) Sonuc

YUKSEK: 0 ORTA: 1 DUSUK: 1

Incelenen tam SHA: `6ac7efc033e3b3474ccd4567e1e4a745bdcc1d57` (base `f803f561f63395c494845992c04c8ed7aca7edbf`).
Merge tavsiyesi: **kosullu EVET** — YUKSEK bulgu yok, kapi atlatma yok (limit zorlamasi fiilen calisiyor, 40 <= 43). O-1 kapanis commit'inde karar satirina `ci_regression 38->43` supersession beyani eklenerek kapatilmali; D-1 icin pay gerekcesi yazilmali. Bu iki metin duzeltmesi yapilmadan merge edilirse kayit butunlugunde eksik beyan kalir.

## D) KANIT

komut: git diff --name-status f803f561f63395c494845992c04c8ed7aca7edbf..HEAD | exit: 0
komut: git diff --stat f803f561f63395c494845992c04c8ed7aca7edbf..HEAD && wc -l scripts/ci_regression.txt tools/redaction.py scripts/office_verifier_d268.ps1 | exit: 0
komut: grep -n -i "limit" scripts/office_verifier_d268.ps1 | exit: 0
komut: grep -n -i "supersession\|ci_regression\|43" superagent/03_briefs/D-268_REPORT.md superagent/00_charter/DECISION_LOG.md | exit: 0
komut: sed -n '20,55p' scripts/office_verifier_d268.ps1 | exit: 0
komut: grep -n "D-268" superagent/00_charter/DECISION_LOG.md superagent/03_briefs/D-268_REPORT.md | exit: 0
komut: git diff --numstat f803f561f63395c494845992c04c8ed7aca7edbf..HEAD -- scripts/ci_regression.txt tools/redaction.py | exit: 0
komut: sha256sum superagent/03_briefs/D-268_allowlist.json | exit: 0

Kosulmayanlar (UNVERIFIED): Windows'ta verifier `-DryRun` kosusu; gercek CI `gate`/`windows` job ciktilari; `ci_gate.py` regresyon-kuculme kontrolunun bu agacta fiilen kosulmasi (yalniz kod okundu, kosulmadi).

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
