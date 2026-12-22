# D-233 DELTA REVIEW — 0cfe8c750c6360c4f606a5b2b0262b51d4246973..d78ecce2d44068d047996eef29c9a6dbf666183a

## Gercek Durum (kanita bagli)

Delta kapsami 7 dosya (olculdu, `git diff --name-status --no-renames`): `scripts/ci_regression.txt` (M),
`superagent/03_briefs/D-233_PRE_REVIEW.md` (A), `D-233_REPORT.md` (M), `D-233_allowlist.json` (M),
`tools/office_pairing.py` (M), `tools/test_office_pilot.py` (M), `tools/test_pairing_store.py` (M).
Commit zinciri: `d78ecce` (r1 duzeltmeleri) <- `0cfe8c7` (persist store) <- `fb62806` (iskelet) <- `cb0d945`.

Uygulama gercekten yapilmis (onceki iskelet turundan farkli):
- `tools/office_pairing.py` 236 satir; `IDLE_SECONDS=28800`, `CAP_SECONDS=7*86400`, `SAVE_THROTTLE=60`
  (satir 12-17); `store_index()` HMAC (satir 30-32); `_load()` fail-closed (satir 55-73); `_save()` atomik
  tmp+fsync+replace, 0600, O_NOFOLLOW (satir 75-104); `_ascii()` guard (satir 129-131) `active()` (133-137)
  ve `authorize()` (151-152) icinde; `_slide()` sliding+CAP (139-145).
- `tools/test_pairing_store.py` 11 test fonksiyonu (`grep -c "def test_"` -> 11); R5 artik Windows'ta
  skip etmiyor, R8 gercek throttle olcuyor, R10 tamper-end, R11 saat-geri testleri eklenmis.
- `scripts/ci_regression.txt`: `test_pairing_store 9` -> `11` (BUYUME, kuculme degil).
- `tools/test_office_pilot.py`: snapshot muafiyeti ad-bazli -> yol-bazli (`p != store`).

Kapi durumu (fail-CLOSED, olculdu): `superagent/00_charter/DECISION_LOG.md` icinde "D-233" satiri YOK
(`grep -n "D-233" ...` bos cikti, exit 0) ve `qa_reports/` altinda yalniz `D-233.json` var, `D-233-review.json`
YOK. Bu iki eksik nedeniyle `gate` job'u bu PR'i yesile ceviremez; yani kapi atlatma YOK. Ancak
`D-233_REPORT.md` "LIMIT SUPERSESSION: 230->245 ... DECISION_LOG beyanli" diyor — beyan edilen satir repoda
yok; raporun kendi iddiasi ile repo durumu celisiyor.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi girdisini (allowlist/frozen) PR'in yazmasi | D-233_allowlist.json:3-18, 40-44; ci_gate.py:237 (`show(root, head, ...)`) | Degisen yol kumesi base'e gore olculur; `scripts/**` korunan -> review zorunlu | `frozen` listesi PR tarafindan DARALTILABILIR; mekanik engel yok (yalniz regresyon listesi icin "kuculemez" kurali var) |
| Donmus dosyanin gorunmez degisimi | D-233_allowlist.json:40-44 (`tools/office_control.py` frozen'dan cikarildi) | `--no-renames` + harf duyarli unfrozen olcumu (ci_gate.py:245-258) | Ayni PR hem dosyayi degistirip hem "frozen"dan cikarabilir; korunan-yol review'i tek fren |
| Korunan yol listesinin PR tarafindan degistirilmesi | ci_protected_paths.txt (allowlist'te unfrozen); ci_gate.py:448-453 (BASE'den okunur) | Kapi listeyi BASE'den okur | Merge sonrasi yururluge girer; daraltan PR'i yakalayan kontrolun kapsami UNVERIFIED (kosulmadi) |
| Verifier'in PR'in kendi surumu olmasi | ci_gate.py:240-242 (`verifier_ok` yalniz `[switch]$DryRun` + `$BaseRef` metnini arar) | Sablonla bayt-esit olmayan verifier korunan yol sayilir | Ozel yazilmis verifier + review kaydi ile "olcmeyen yesil" uretilebilir (D-1 ACIK) |
| Kayit butunlugu (verify/review/DECISION_LOG) | DECISION_LOG.md (D-233 satiri yok); qa_reports/D-233-review.json (yok); D-233_REPORT.md:8-9 | Kapi DECISION_LOG satirini ve review kaydini zorunlu tutar (fail-closed) | Rapor metni ile repo durumu celisiyor; "review zinciri duzeltmeleri" basligi altinda PRE_REVIEW bulgulari kapanmis gibi sunuluyor |
| Kullanici makinesinde kod: token/path/egress | office_pairing.py:30-32, 75-104, 129-137 | Ham session id diske yazilmaz (yalniz HMAC index); 0600 + O_NOFOLLOW + atomik replace; yeni subprocess/egress/CORS YOK | Store guvenligi anahtar (key) kaliciligina bagli; key persist bu deltada YOK -> UNVERIFIED |
| Oturum hasar penceresi | office_pairing.py:12-13, 139-145 | Sliding idle 8s + mutlak CAP 7 gun; toplu iptal = store silme (R7); tamper-end atilir (R10) | Oturum-basi iptal ve son-kullanim damgasi yok; CAP 7 gun uzun |
| Anim/determinizm | — | Kapsamda animasyon/poz kodu yok | UYGULANAMAZ (N/A) |

## B) Bulgular

### Onceki bulgularin durumu

**O-1 · KAPANDI (kismi kanit) · D-233_BRIEF.md:49-57**
Onceki bulgu: beyan edilen artefaktlarin 4'u yoktu. Simdi `tools/office_pairing.py` (236 satir),
`tools/test_pairing_store.py` (11 test), `scripts/ci_regression.txt` (11) teslim edildi. KALAN: `scripts/ci_verify.sh`
ve `ci_verify.ps1` bu deltada DEGISMEDI (`git diff --name-status` listesinde yok) — testlerin CI'ya baglandigi
iddiasi bu deltadan dogrulanamaz -> UNVERIFIED (kosulmadi). `DECISION_LOG.md` satiri hala yok (bkz. Y-2).

**O-2 · ACIK · D-233_allowlist.json:3-18, 40-44 + ci_gate.py:237**
Onceki bulgu: kapi girdisi olan `unfrozen`/`frozen` listesini PR yazar. Bu deltada somut ornek olustu:
`tools/office_control.py` `frozen` listesinden CIKARILDI (allowlist:40-44) ve ayni dosya `unfrozen` icinde
tutuldu. Rapor bunu "D-2: allowlist frozen/unfrozen celiskisi giderildi" diye sunuyor; celiski gercekten
vardi, ancak secilen cozum yonu (korumayi kaldirmak) beyan edilmemis ve kapi `frozen` listesinin kuculmesini
mekanik olarak engellemiyor.

**O-3 · KISMEN KAPANDI · office_pairing.py:12-13, 55-73, 139-145**
Onceki bulgu: 8 saatlik sabit oturum, iptal yolu ve idle kontrolu yok. Simdi: sliding idle + mutlak CAP 7 gun,
`_load` ust sinir kontrolu (satir 66), toplu iptal (store silme, R7), tamper-end reddi (R10), saat-geri
fail-closed (R11). KALAN: oturum-basi iptal (tek oturumu dusurme) ve son-kullanim damgasi yok; CAP 7 gun
calinan bir id icin uzun hasar penceresi. Risk tasarim seviyesinde, kodda acik degil.

**D-1 · ACIK · ci_gate.py:240-242** — `scripts/ci_gate.py` bu deltada degismedi; `verifier_ok` hala yalniz
alt-dize ariyor.

**D-2 · ACIK · scripts/office_verifier_d233.ps1:22-27** — verifier bu deltada degismedi; `-TestDir` kontrolu
`\` ayiricisina bagli.

**D-3 · ACIK · D-233_BRIEF.md:15-19** — brief bu deltada degismedi; repo disi kanit referansi duruyor.

### Yeni bulgular

**Y-1 · ORTA · superagent/03_briefs/D-233_allowlist.json:40-44 + scripts/ci_gate.py:237, 245-258**
Senaryo: Kapi `frozen`/`unfrozen` listesini PR'in HEAD'inden okur. Bu PR, `tools/office_control.py`'yi
`frozen` listesinden cikararak (onceki commit'te hem `frozen` hem `unfrozen` icindeydi) kendi korumasini
kaldirdi. Ayni desenle bir PR, `frozen` listesindeki herhangi bir dosyayi (or. `tools/office_pilot.py`)
"celiski giderme" gerekcesiyle cikarip degistirebilir; kapi bunu gormez cunku `frozen` kucultmesini olcmez.
Bu PR'da kotuye kullanim kaniti YOK (office_control.py bu deltada degismedi) ama mekanizma kalici.
Duzeltme: `frozen` listesinin base'e gore KUCULTULEMEYECEGI kuralini `ci_gate.py`'ye ekle (regresyon listesi
kuralinin ayni deseni); `frozen`dan cikarma ancak ayri bir karar ID'si + `human` reviewer ile mumkun olsun.

**Y-2 · ORTA · superagent/03_briefs/D-233_REPORT.md:8-9 + superagent/00_charter/DECISION_LOG.md**
Senaryo: Rapor "LIMIT SUPERSESSION: 230->245, review duzeltmeleri; DECISION_LOG beyanli" diyor; ancak
`DECISION_LOG.md` icinde D-233 satiri YOK (olculdu: grep bos). Ayni sekilde rapor "bash scripts/ci_verify.sh:
D-233 DECISION_LOG satiri haric tum adimlar [OK]" diyerek eksigi kabul ediyor. Sonuc: limit artirimi
(230->245) beyan edilmemis bir supersession olarak kaldi ve kapi bu PR'i kirmizi verir. Kayit butunlugu
acisindan risk: sonraki okuyucu/ajan raporu "beyan tamam" sanabilir.
Duzeltme: `DECISION_LOG.md`'ye D-233 satirini (limit supersession gerekcesiyle) ekle; rapor metnini
"DECISION_LOG satiri bu PR'da eklenmistir" ile hizala; eklenemiyorsa raporu "beyan EKSIK" olarak duzelt.

**Y-3 · ORTA · superagent/03_briefs/D-233_REPORT.md:12-22 + qa_reports/ (D-233-review.json yok)**
Senaryo: Rapor "REVIEW ZINCIRI DUZELTMELERI (r1 sonrasi)" basligi altinda Y-1/Y-2/O-1..D-5 maddelerini
"kapatildi/kabul edildi" diye listeliyor. Ancak repoda `qa_reports/D-233-review.json` YOK (olculdu: dizinde
yalniz `D-233.json` var) ve `D-233_PRE_REVIEW.md` bir FULL_SECURE ON-inceleme (uygulama oncesi, sha fb62806),
bagimsiz review kaydi degil. Yani "review duzeltmeleri" olarak sunulan kapanislarin dayanagi bagimsiz bir
review turu degil, builder'in kendi on-incelemesi. `tools/office_pairing.py` ve `tools/office_control.py`
token yuzeyi oldugu icin korunan yol sayilir; review kaydi olmadan `gate` yesil olamaz.
Duzeltme: gercek bagimsiz review turu kosulsun, `D-233-review.json` (reviewer/builder/reviewed_sha/
yuksek=0/report_sha256) ve filtresiz rapor repoya girsin; PRE_REVIEW ayri artefakt olarak kalsin ve
rapor bunlari karistirmasin.

**D-4 · DUSUK · tools/office_pairing.py:75-104**
Senaryo: `_save()` artik exception firlatmiyor ve `persist_error` sayaci tutuyor, ancak sayac hicbir yerde
okunmuyor/loglanmiyor. Disk dolu/izin hatasi durumunda oturumlar sessizce yalniz bellekte kalir; operator
"kalici" sanir. Guvenlik acigi degil (oturum yine gecerli), dayaniklilik iddiasi zayiflar.
Duzeltme: `persist_error` degerini `office_control` saglik/log ciktisina (icerik sizdirmadan, yalniz sayac)
tasi; esik asiminda uyari uret.

**D-5 · DUSUK · tools/test_office_pilot.py:678-680**
Senaryo: Muafiyet artik yol-bazli (`p != store`), bu ad-bazlindan daha sikidir. Ancak `_save()` gecici dosya
deseni `pairing_sessions.store.tmp.<hex>` (office_pairing.py:84) muafiyet kapsaminda DEGIL; yarim kalmis bir
yazma sonrasi test journal-butunlugu invariant'inda yanlis pozitif verebilir. Pratikte `os.replace`/`unlink`
temizledigi icin olasilik dusuk -> UNVERIFIED (kosulmadi).
Duzeltme: muafiyeti `p == store or p.name.startswith(store.name + ".tmp.")` seklinde genislet.

**D-6 · DUSUK · tools/office_pairing.py:147-152**
Senaryo: `authorize()` once `body.pop("approval")` / `body.pop("confirm")` cagiriyor, oturum dogrulamasi
sonra geliyor. `body` dict degilse (or. liste) `AttributeError` pre-auth yola cikar. Bu satirlar bu deltada
DEGISMEDI (baglam satiri), yani yeni regresyon degil; ancak O-2 duzeltmesi "pre-auth exception yolu kapandi"
diyor, bu yol hala acik -> UNVERIFIED (body tipinin upstream'de dogrulanip dogrulanmadigi kosulmadi).
Duzeltme: `if not isinstance(body, dict): return 400` kontrolunu `pop` cagrilarindan onceye al.

**D-7 · DUSUK · tools/office_pairing.py:30-32, 55-73**
Senaryo: Store yalniz HMAC index tutuyor (ham session id yok) — iyi. Ancak oturumlarin restart'ta yasamasi
icin `key`'in de kalici olmasi gerekir; key persist kodu bu deltada YOK. Key her restart'ta uretiliyorsa
kalicilik iddiasi (R2/R9) yalniz testte gecerli olur. UNVERIFIED (kosulmadi).
Duzeltme: key kaliciligi ve saklama izinlerini (0600/ACL) ayri bir dilimde olc ve rapora dosya:satir ile yaz.

## C) Sonuc

YUKSEK: 0 ORTA: 3 DUSUK: 4

Incelenen tam SHA: d78ecce2d44068d047996eef29c9a6dbf666183a (base: origin/master; delta tabani 0cfe8c750c6360c4f606a5b2b0262b51d4246973)

Merge tavsiyesi: **MERGE ETME (bu haliyle)**. YUKSEK bulgu yok; kapi fail-closed calisiyor ve uygulama
gercek (persist store, HMAC index, atomik yazma, sliding+CAP, 11 test). Ancak uc ORTA engel var:
(1) `DECISION_LOG.md`'de D-233 satiri yok -> limit supersession beyan edilmemis, `gate` kirmizi;
(2) `qa_reports/D-233-review.json` yok -> token yuzeyine dokunan PR review kaydi olmadan yesil olamaz;
(3) allowlist `frozen` listesini daraltabiliyor (bu PR'da `office_control.py` cikarildi) ve kapi bunu olcmuyor.
Y-2 ve Y-3 kapatildiginda (DECISION_LOG satiri + bagimsiz review kaydi) ve Y-1 icin `frozen` kucultme
kontrolu eklendiginde merge edilebilir. D-4..D-7 sonraki dilime birakilabilir.

Durustluk notu: `python3 tools/test_pairing_store.py` kosma denemem "yalnizca salt-okunur komutlar" kuraliyla
REDDEDILDI; bu nedenle 11 testin gercekten gectigini KENDIM olcmedim — test sayisi yalniz `grep -c "def test_"`
ile (11) dogrulandi, gecme iddiasi UNVERIFIED (kosulmadi). Ayrica bir onceki turda kapsam disi bir
saglayici onerisi yayinladim; bu incelemenin konusu degildi ve rapora dahil edilmemistir.

## D) KANIT

komut: git diff --name-status --no-renames 0cfe8c750c6360c4f606a5b2b0262b51d4246973..d78ecce2d44068d047996eef29c9a6dbf666183a | exit: 0
komut: git log --oneline -6 d78ecce2d44068d047996eef29c9a6dbf666183a | exit: 0
komut: cat -n tools/office_pairing.py | exit: 0
komut: sed -n '1,116p' tools/office_pairing.py | exit: 0
komut: grep -n "frozen\|allowlist\|review" scripts/ci_gate.py | head -40 | exit: 0
komut: grep -n "D-233" superagent/00_charter/DECISION_LOG.md | head -5 | exit: 0
komut: ls superagent/04_docs_memory_context/qa_reports/ | grep 233 | exit: 0
komut: sed -n '245,300p' scripts/ci_gate.py | exit: 0
komut: grep -c "def test_" tools/test_pairing_store.py | exit: 0

---
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu, tam+1-delta zinciri)
builder_model: devin/swe-2.1
