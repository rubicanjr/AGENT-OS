# D-260 DELTA BAGIMSIZ INCELEME (4ad5ed4..834edd8)

## Gercek Durum (kanita bagli)
Delta kapsami: `git diff 4ad5ed4 HEAD --stat` -> 7 dosya, 116 ekleme / 10 silme. Bunlardan kod degisikligi YALNIZ `tools/office_pilot.py` (+15/-10 satir; `metin_dizini` cikarimi ve `submit_general` icinde kilitten once cagri). Kalan 6 dosya D-255 kapanis kayitlari (D-255_INDEPENDENT_REVIEW.md, D-255_REPORT.md, D-255-review.json, DECISION_LOG.md) ve D-260 dokuman guncellemeleri (D-260_REPORT.md, D-260_allowlist.json). D-255 kapanis kayitlari bu turun kapsami disinda birakildi (ayri inceleme).

Dogrulanan uc soru:
1) O-2 (dizin+ACL islemi günlük kilidi icinde) KISMEN kapandi. `metin_dizini` (tools/office_pilot.py:695-702) `submit_general` icinde `_gonder` cagrisindan ONCE, yani journal kilidi alinmadan kosuyor (tools/office_pilot.py:749). Boylece ilk acilistaki mkdir + `protect_directory` zinciri kilidin disina cikti. Ancak kilit ICINDE hala `metin_yaz` -> `metin_dizini` (idempotent, var olan dizinde no-op) + dosya yazimi + Windows'ta `_win_acl_write(..., owner=True)` kaliyor. Raporun "Kilit icinde yalniz tek dosya yazimi kalir" cumlesi kodla tutarli; abartili beyan yok.
2) `metin_yaz` davranisi ayni. Onceki surumde mkdir dongusu `try: ... except ERRORS: pass` icindeydi; simdi ayni dongu `with suppress(*ERRORS)` icinde (tools/office_pilot.py:698). `ERRORS` OSError'i kapsadigi icin yutulan hata kumesi degismedi; en-iyi-caba semantigi, 30 gunluk temizlik, ASCII yazim ve `_win_acl_write` yolu aynen korundu. Davranis farki yok.
3) Tablo SHA'lari DOGRU. `sha256sum` ciktisi D-260_REPORT.md tablosundaki 9 degerin 9'uyla birebir eslesti; `wc -l` sayilari da limit tablosuyla uyumlu (858/870, 769/775, 264/280, 35/38, 50/54, 121/135, 73/130, 57/80, 16/32). O-1 kapandi.

## A) Tehdit listesi
| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Ayni GEN kimligi farkli metinle gonderilip ilk gorevin soru kaydini ezmesi | tools/office_pilot.py:786-788 (`_gonder` kart `report` karsilastirmasi) | Kart ozeti (metin SHA256) karsilastirmasi, farkliysa `Conflict`; kilit icinde, claim'den once | Karsilastirilacak ozet yoksa (SORU_YOK) her metin reddedilir; beyanli |
| Soru metninin kilidin disinda yazilip yarisa girmesi | tools/office_pilot.py:749-756 (`soru()` kapanisi) | Metin yalniz kimligi ilk alan surecte, journal kilidi icinde, claim'den hemen once yazilir | `[CAPABILITY_GAP: silme_yarisi]` beyanli |
| Dizin/ACL hazirliginin kilit icinde uzun surmesi (O-2) | tools/office_pilot.py:695-702, 749 | Dizin + ilk ACL kilitten once; kilit icinde tek dosya yazimi | Windows'ta kilit suresi UNVERIFIED (kosulmadi) |
| Reddedilen gonderimde diske yan etki | tools/office_pilot.py:749 | Yalniz dizin olusturma; dosya/claim/journal yazimi yok | Bos dizin kalabilir (zararsiz) |
| Kapi girdilerinin PR tarafindan yazilmasi | scripts/ci_protected_paths.txt, scripts/ci_regression.txt | Kapi listeleri BASE daldan okunur; bu PR yalniz EKLEME yapar (silme yok) | `[CAPABILITY_GAP: ci_tanimi_pr_icinden]` beyanli, degismedi |
| Donmus dosyanin gorunmeden degismesi | delta genelinde | `--no-renames`, harf duyarli frozen olcumu; delta yalniz allowlist icindeki 7 yol | Yok (olculdu) |

## B) Bulgular

D-260-D1 · DUSUK · tools/office_pilot.py:695-702 + 749
Senaryo: mkdir + `protect_directory` cifti artik journal kilidi DISINDA kosuyor. Iki servis sureci ayni anda ilk gonderimi yaptiginda her ikisi de `directory.exists()` -> False gorup `mkdir` deneyebilir; kaybeden `FileExistsError` alir ve `suppress(*ERRORS)` ile yutar, dolayisiyla o surec `protect_directory` cagirmaz. Kazanan surec ACL'yi henuz uygulamamisken dosya yazilirsa, kisa bir pencerede dizin "yarim ACL'li" olabilir. Onceki surumde bu cift journal kilidi icinde oldugu icin surecler arasi serilestirilmisti; yani risk ESKISINDEN AZ DA OLSA ARTTI. Etki siniri: dizin `token_dir()` altinda (LOCALAPPDATA / kullanici profili), dosyanin kendisi `_win_acl_write(..., owner=True)` ile yazim aninda korunuyor; Linux'ta `mkdir(mode=0o700)`. Bu nedenle sizma yuzeyi pratikte kullanici profiliyle sinirli. Windows'taki gercek davranis UNVERIFIED (kosulmadi).
Onerilen duzeltme: `metin_dizini` icinde `mkdir(exist_ok=True)` kullan ve `protect_directory` cagrisini "dizin var mi" kontrolunden bagimsiz, idempotent olarak her cagrida kosar hale getir; boylece yarisi kaybeden surec de ACL'yi uygular.

D-260-D2 · DUSUK · tools/office_pilot.py:749
Senaryo: `metin_dizini` dogrulamadan sonra ama `_gonder` icindeki `Conflict`/`Busy` denetimlerinden ONCE kosuyor. Farkli metinle (409 `task_text_conflict`) veya mesgulken (409 `pilot_busy`) reddedilen her istek, diske bos bir `pilot-metin/<jid>/` dizini birakabilir. Veri kaybi, journal degisikligi veya yetki etkisi yok; yalniz artik dizin birikmesi. Testler (R2, R6) journal/claim/metin dosyalarinin bayt-ayni kaldigini olcuyor, bos dizinleri kapsamiyor.
Onerilen duzeltme: kabul edilebilir; istenirse dizin olusturma `soru()` icine (kilit icinde, ilk yazimdan hemen once) tasinip O-2 ile celiskisiz bir orta yol secilebilir; ya da bulgu kapatilip bos dizin davranisi test edilerek belgelenir.

D-260-D3 · DUSUK · superagent/03_briefs/D-260_REPORT.md:70
Senaryo: O-2 kapatma beyani "Duzeltildi" olarak yazilmis; gercekte yalniz dizin olusturma tasindi, dosya yazimi + Windows ACL cagrisi hala kilit icinde. Ayni paragrafta "Kilit icinde yalniz tek dosya yazimi kalir; bunun Windows suresi UNVERIFIED" denilerek durum dogru tarif ediliyor, yani celiski yok; ancak "Duzeltildi" ifadesi kismi kapanisi tam kapanis gibi okuyabilecek sekilde kisa. Kayit butunlugu acisindan sahte beyan sayilmaz (olculen durumla tutarli).
Onerilen duzeltme: "Kismen duzeltildi (dizin/ACL kilitten once; dosya yazimi kilit icinde)" ifadesine cevir.

YUKSEK sinifinda bulgu YOK: kapi atlatma, yetki yukseltme, gizli deger sizmasi, kullanici makinesinde istenmeyen kod veya kayit sahteciligi tespit edilmedi. Kapi girdileri (protected paths, regression) yalniz EKLEME yapiyor; frozen olcumu delta icindeki 7 yolun tamamini allowlist ile eslestiriyor; verify/review kaydi bu turda yok ve kapanista eklenecek (bulgu sayilmadi).

## Kapsam-disi mimari gozlemler
- D-24x aday: `metin_dizini`/`metin_yaz` icindeki `suppress(*ERRORS)` en-iyi-caba semantigi, soru metni yazilamasa bile gorevin gonderilmesine izin veriyor (D-251'den beri boyle). Bu PR exposure'i artirmiyor, azaltiyor (metin artik kilit icinde ve kimligi ilk alan surecte yaziliyor). ORTA olarak izlenmeli, bu PR'i bloklamaz.
- D-24x aday: `[CAPABILITY_GAP: windows]` — kilit icindeki `_win_acl_write` suresi ve iki surec yarisi yalniz CI'da olculecek; yerel Linux olcumu bu sinifi kapsamiyor.
- Squash-merge sonrasi `reviewed_sha`'nin master tarihinde bulunmamasi yapisal sonuc; bulgu degil.

## C) Sonuc
YUKSEK: 0 ORTA: 0 DUSUK: 3
Incelenen tam SHA: 834edd82b1579d415659f49d6553eca4f864f3b6 (base 0c4631faeae80c1b796e36ef46bcd228f24253c2; delta tabani 4ad5ed4)
Onceki tur sayimlari: yuksek=0 orta=2 dusuk=4 (4ad5ed4). Bu turda O-1 (tablo SHA) ve O-2'nin ana kismi kapandi; O-2'den tureyen yeni ve kucuk bir yaris penceresi (D-260-D1) ile iki dusuk kaydi kaldi.
Merge tavsiyesi: KOSULLU EVET — YUKSEK bulgu yok, uc DUSUK bulgu bloklayici degil. Kapanis commit'inde `qa_reports/D-260-review.json` (reviewer != builder, reviewed_sha bu HEAD'in atasi, yuksek=0, report_sha256) ve `DECISION_LOG.md` D-260 satiri eklenmeli; D-260-D1 icin `mkdir(exist_ok=True)` + idempotent `protect_directory` duzeltmesi ayni kapanista veya D-24x takip kararinda yapilmali. Windows olcumu CI'da yesil olmadan merge edilmemeli.

## D) KANIT
komut: git diff 4ad5ed4 HEAD --stat | exit: 0
komut: git diff 4ad5ed4 HEAD -- tools/office_pilot.py | exit: 0
komut: sha256sum tools/office_pilot.py tools/office_control.py tools/test_pilot_tekrar.py scripts/ci_regression.txt scripts/ci_protected_paths.txt scripts/office_verifier_d260.ps1 | exit: 0
komut: sha256sum superagent/03_briefs/D-260_BRIEF.md superagent/03_briefs/D-260_allowlist.json superagent/04_docs_memory_context/qa_reports/D-260.json | exit: 0
komut: sed -n 690,730p tools/office_pilot.py | exit: 0
komut: git diff 4ad5ed4 HEAD -- superagent/03_briefs/D-260_REPORT.md superagent/03_briefs/D-260_allowlist.json | exit: 0
komut: wc -l tools/office_pilot.py tools/office_control.py tools/test_pilot_tekrar.py scripts/ci_regression.txt scripts/ci_protected_paths.txt scripts/office_verifier_d260.ps1 superagent/03_briefs/D-260_BRIEF.md superagent/03_briefs/D-260_allowlist.json superagent/04_docs_memory_context/qa_reports/D-260.json | exit: 0
komut: grep -n "def protect_directory\|def _win_acl_write\|def token_dir" tools/office_control.py | exit: 0
komut: grep -n "suppress" tools/office_pilot.py | head -5 | exit: 0
komut: git rev-parse HEAD && git status --short | head -5 | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
