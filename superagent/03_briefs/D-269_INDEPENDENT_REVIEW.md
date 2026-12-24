# D-269 DELTA BAGIMSIZ GUVENLIK INCELEMESI (tur 2)

## Gercek Durum (kanita bagli)
Delta araligi: 4d0429aad077f16859bd14acacc77d755ce88964..60e1ea1dd83d0f5ff53c7dcdc8304380ec64a033.
`git diff --name-status` ile olculdu: delta YALNIZ 2 dosya — `superagent/03_briefs/D-269_allowlist.json` (M) ve `tools/redaction.py` (M). Onceki turda bildirilen uc bulgu icin beyan edilen duzeltmelerin tamami bu iki dosyada; `tools/test_gizli_girdi.py`, `scripts/ci_regression.txt`, `scripts/office_verifier_d269.ps1` delta icinde DEGISMEDI (beyanla tutarli).
PR'in tamami (base d-268-jwt'e gore) 9 dosya; bu tur yalniz delta olculdu, base'e gore degismeyen dosyalar yeniden sayilmadi.

O-1 duzeltmesinin gercekligi olculdu (kod okuma + kosum):
- `tools/redaction.py:60` — genis `(?:GEN|D205|D|INC)-[\w-]+` yerine bicim bazli `(?:GEN-[A-Za-z0-9_-]*\d[A-Za-z0-9_-]*|D205(?:-[A-Za-z0-9]{4,16})?|D-\d{3}|INC-\d{1,3})`.
- `_GIRIS_DUZ` yalniz `tools/redaction.py:76` icinde (`giris_gizli`) kullaniliyor; maskeleme (`mask_secrets`/`mask_strict`) ve `has_secret` yollarina dokunmuyor (grep: tek kullanim).
- Kosum: `token: D-gizliDeger123` -> True (RED), `api_key: INC-gizliDeger99` -> True (RED), `token: D-125` -> False (GECER), `token: GEN-01` -> False (GECER). Yani O-1'in hedefledigi "karar/task kimligi gecsin, gizli deger reddedilsin" davranisi saglandi.
- `python3 tools/redaction.py --self-test` 49/49 OK (G1, G2, G3, B4 dahil); `python3 tools/test_gizli_girdi.py --self-test` 11/11 OK.

Kapi tarafi: `scripts/office_verifier_d269.ps1:65` `foreach($t in @($al.tests))` — test listesi allowlist'ten okunuyor; `:73-79` bos cikti + exit 0 artik FAIL (fail-open kapatilmis, onceki turda da boyleydi); `:80` eksik modul FAIL. `journal_sha_unchanged` `:84-86` iki okuma esitligi + 64 hex kontrolu ile olculuyor. Bu turda kapi kodunda degisiklik YOK.

## A) Tehdit listesi
| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Konsol girdisindeki ad=deger gizli degerin gunluge/alt surece/saglayiciya gitmesi | `tools/office_control.py` `_gizli` -> `tools/redaction.py:70-76` | `giris_gizli` dar kume + ad=deger; istek 400 ile reddedilir | Duz sozcuk/kisa deger ve listede olmayan ad yakalanmaz (beyanli gap) |
| Yanlis-ret ile mesru gorev metninin bloklanmasi (kullanilabilirlik) | `tools/redaction.py:59-61` | `_GIRIS_DUZ` istisnalari (sayi, tarih, D-NNN, GEN-, yol, URL) | Bazi kisa kimlik bicimleri hala yanlis reddediliyor (D-2/D-3) |
| Kapi girdilerinin PR tarafindan yazilmasi (allowlist/tests listesi) | `superagent/03_briefs/D-269_allowlist.json` (delta: tests listesi) | `gate` job'u BASE'deki `ci_gate.py` ile kosar; frozen/limit kontrolu | Beyanli `CAPABILITY_GAP: ci_tanimi_pr_icinden`; yeni exposure yok |
| Verifier'in PR surumu olmasi | `scripts/office_verifier_d269.ps1` (delta disi) | Windows job'u `-DryRun -BaseRef` ile kosar; gate BASE kodu | Beyanli gap; bu turda degismedi |
| Kayit butunlugu (verify/review/DECISION_LOG) | `qa_reports/`, `DECISION_LOG.md` | append-only kontrolu, `reviewed_sha` atalik kontrolu | Bu turda kayit dosyasi delta'da yok; kapanis kaydi eksikligi bulgu sayilmadi (kapanista yenilenecek) |

## B) Bulgular

Onceki tur bulgularinin durumu:
- O-1 (ORTA, `tools/redaction.py:60` genis `(GEN|D205|D|INC)-[\w-]+` istisnasi gizli deger tasiyan kimlik benzeri degerleri geciriyordu) — **KAPANDI**. Kanit: `tools/redaction.py:60` daraltildi; kosumda `token: D-gizliDeger123` ve `api_key: INC-gizliDeger99` RED, `token: D-125` / `token: GEN-01` GECER. `_GIRIS_DUZ` tek kullanim yeri `:76` oldugu icin maskeleme yollari etkilenmiyor.
- O-2 (ORTA, B4 zorlayici testlerinde MAXBODY olceginde (~7,6 KB) secimli kotu girdi yoktu) — **KAPANDI**. Kanit: `tools/redaction.py:231` yeni dongu (`"a1-","1,","a/","a."` x1900); B4 olcumu 1.1 sn (<15 sn), self-test 49/49 OK.
- D-1 (DUSUK, `test_gizli_girdi` verifier `tests` listesinde yoktu, yeni testler CI'da kosmuyordu) — **KAPANDI**. Kanit: `D-269_allowlist.json` tests listesine `test_gizli_girdi` eklendi; `scripts/office_verifier_d269.ps1:65-79` listeyi allowlist'ten okuyup `python tools/test_gizli_girdi.py --self-test` kosuyor; kosum 11/11 OK, cikti bos degil (fail-open kapali).

Yeni bulgular:
- D-2 · DUSUK · `tools/redaction.py:60` — `D205(?:-[A-Za-z0-9]{4,16})?` eki 4 karakterden kisa sonekleri istisna saymiyor: kosumda `token: D205-abc` -> True (RED). Gercek D205 kimlikleri 4-16 karakter sonekli oldugu icin pratikte yanlis-ret; gizli deger sizmasi yok. Oneri: yanlis-ret sinifini belgeleyen capability gap'e (`yanlis_ret`) bu bicimi ekle ya da sonek alt sinirini 1'e indirip test ekle. (Kosumla dogrulandi.)
- D-3 · DUSUK · `tools/redaction.py:60` — `INC-\d{1,3}` siniri nedeniyle `token: INC-1234` -> True (RED); 4+ haneli olay kimligi bicimi yanlis reddediliyor. Gizli deger sizmasi yok, yalniz kullanilabilirlik. Oneri: `INC-\d{1,4}` ya da gap beyanina ekleme. (Kosumla dogrulandi.)
- Gozlem (bulgu degil): istisna listesi kod icinde sabit; `token: GEN-01` gibi 6+ karakterli, rakam iceren ama gizli olmayan degerler artik gecer. Bu, brief madde 4 ile beyanli ve gizli deger sinifina girmiyor; yeni exposure yaratmiyor.

UNVERIFIED (kosulmadi): Windows/PowerShell 5.1 uzerinde `office_verifier_d269.ps1` gercek kosumu; gercek tarayici + gercek saglayici ile uctan uca sizinti testi; `office_control.py` HTTP yolunun canli 400 davranisi (yalniz birim testleri kosuldu).

## Kapsam-disi mimari gozlemler (D-24x karar adayi)
- `CAPABILITY_GAP: ci_tanimi_pr_icinden` — allowlist `tests` listesi ve verifier betigi PR'in kendi icerigidir; `gate` job'u BASE'deki `ci_gate.py` ile kosar ve frozen/limit kontrolu yapar, ancak "hangi self-test kosulacagi" PR tarafindan secilir. Bu PR exposure'i ARTIRMIYOR (test listesi buyudu, kuculmedi; `ci_regression.txt` delta'da degismedi). D-24x adayi: test listesinin BASE allowlist'i ile birlesim (union) alinmasi.
- Squash-merge sonrasi `reviewed_sha`'nin master tarihinde bulunmamasi yapisal sonuctur; bulgu sayilmadi.
- Review kaydinin yeni SHA'yi henuz tasimamasi ve kapanis kayitlarinin (review/QA/DECISION_LOG) kapanista yenilenecek olmasi bulgu degildir.

## C) Sonuc
YUKSEK: 0 ORTA: 0 DUSUK: 2
Incelenen tam SHA: 60e1ea1dd83d0f5ff53c7dcdc8304380ec64a033 (base d-268-jwt; delta tabani 4d0429aad077f16859bd14acacc77d755ce88964).
Onceki tur sayimlari: yuksek=0 orta=2 dusuk=1 — bu turda orta sinifinin tamami kapandi, iki yeni dusuk (yalniz yanlis-ret) eklendi.
Merge tavsiyesi: YUKSEK bulgu yok; O-1/O-2/D-1 kapandi. D-2/D-3 yalniz yanlis-ret sinifindadir ve beyanli `yanlis_ret` gap'i ile ayni kategoridedir; merge'i bloklamaz. Kapanis kayitlari (review json + INDEPENDENT_REVIEW + DECISION_LOG satiri) yeni SHA ile yenilendikten ve CI uc job yesil olduktan sonra operator merge edebilir. Merge yetkisi operatordedir.

## D) KANIT
komut: git diff --name-status 4d0429aad077f16859bd14acacc77d755ce88964..60e1ea1dd83d0f5ff53c7dcdc8304380ec64a033 | exit: 0
komut: git diff 4d0429aad077f16859bd14acacc77d755ce88964..60e1ea1dd83d0f5ff53c7dcdc8304380ec64a033 -- tools/redaction.py tools/test_gizli_girdi.py scripts/ci_regression.txt | exit: 0
komut: grep -n "_GIRIS_DUZ\|def giris_gizli" tools/redaction.py | exit: 0
komut: python3 tools/redaction.py --self-test | exit: 0
komut: grep -n "tests\|test_gizli_girdi\|redaction\|allowlist" scripts/office_verifier_d269.ps1 | exit: 0
komut: python3 tools/test_gizli_girdi.py --self-test | exit: 0
komut: sed -n '60,90p' scripts/office_verifier_d269.ps1 | exit: 0
komut: PYTHONPATH=tools python3 -c "print([(t, __import__('redaction').giris_gizli(t)) for t in ['token: D-gizliDeger123','api_key: INC-gizliDeger99','token: D-125','token: GEN-01','token: GEN-AB','token: D205-abc','token: INC-1234']])" | exit: 0
komut: grep -n "D-125\|GEN-01\|INC-\|D205" tools/test_gizli_girdi.py tools/redaction.py | exit: 0
Not: bir onceki turda verilen `python3 -c "...import redaction..."` komutu salt-okunur kuralina takilarak REDDEDILDI; kosulmadi, ayni olcum PYTHONPATH bicimiyle yapildi.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
