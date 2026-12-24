# D-259 BAGIMSIZ GUVENLIK INCELEMESI (KISA DELTA)

## Gercek Durum (kanita bagli)

Incelenen commit: d16e096abad8bf7ca34a61d22327435f4b275345 (base 7405d09b634c594b49725dc3e50b4918e1b9f79f). Onceki tur 075072a'ya gore degisen URUN kodu yalniz `scripts/ofis_guncelle.py`; diger 5 dosya (brief, allowlist, rapor, QA json, verifier sablonu) degismedi. Delta uc noktadan olusuyor:

1. `scripts/ofis_guncelle.py:156` — `yarim_durum()` bitmemis islem listesine `BISECT_LOG` ve `sequencer` eklendi. Davranis yalniz DAHA FAZLA durumu "yarim" sayacak yonde degisti (fail-closed yonunde); yan etki yok.
2. `scripts/ofis_guncelle.py:200-201` — `if rc: return dur(...) if son == simdi else 1` sessiz `return 1` dalina acik mesaj eklendi. Onceki tur O-2'nin kapandi. `guncelle()` fonksiyonuna dokunulmadi (diff'te guncelle() hunisi yok), yani "guncelle() davranisi degismez" beyani diff ile tutarli.
3. `scripts/ofis_guncelle.py:370-377` — R11 testi: `globals()["git"]` gecici olarak sarilip `switch` cagrisi (1,"") donduruyor; `try/finally` ile geri aliniyor. Test, gecisin gercekten oldugu ama git'in hata dondurdugu durumu taklit ediyor ve "belirsiz" mesajini + exit 1'i olcuyor. Test sonrasi `gecis(w, False, ...)` ile depo master'a donduruluyor, yani sonraki R10 blogu temiz baslangictan kosuyor.

Olcumler: `python3 scripts/ofis_guncelle.py --self-test` -> SELFTEST PASS (36/36), exit 0. `scripts/ofis_guncelle.py` 414 satir (allowlist limiti 420), `scripts/office_verifier_d259.ps1` 121 satir (limit 135) — limitler icinde.

Dogrulanan iddialar:
- O-1 red gerekcesi DOGRU: `scripts/ci_gate.py:251` journal'in PR icinde degismesini (unfrozen'da yazsa bile) ihlal sayiyor; `git log -- office_events.jsonl` son degisikligi 5225235 (D-134) gosteriyor. Yani `master` ile `refs/ofis/onceki` arasinda journal icerigi ayni olmak zorunda; farkli olsaydi `git switch` yerel degismis dosya yuzunden reddeder ve artik acik mesajla exit 1 verilir. O-1'in reddi savunulabilir.
- O-5 red gerekcesi DOGRU: `scripts/ci_verify.sh:38` ve `scripts/ci_verify.ps1:49` `ofis_guncelle --self-test`'i zaten kosuyor; verifier `tests` listesine eklemek ayni olcumu ikinci kez kosardi. Allowlist'teki `office_view` modulu mevcut (`tools/office_view.py`).
- `son` bos donerse (rev-parse hatasi): `rc==0` ise "gecis YARIDA KALDI" + exit 1; `rc!=0` ise "gecis sonucu belirsiz" + exit 1. Her iki yolda da fail-closed; yalniz mesajda SHA bos kaliyor (D-1).
- Kapi atlatma yonu: delta hicbir kapiyi, allowlist'i, korunan yol listesini, workflow'u veya verify kaydini degistirmiyor; yeni subprocess/token/egress/CORS yuzeyi yok (`git()` cagrisi degismedi, `GIT_TERMINAL_PROMPT=0` korunuyor). Exposure ARTMIYOR.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma (fail-open yesil) | scripts/office_verifier_d259.ps1:33-38, 60-70 | limit/frozen/journal olcumleri; bos cikti + exit 0 artik FAIL; `ci_gate.py --frozen-only` tek kaynak | Kapi BASE'deki ci_gate.py ile kosar; verifier icerigi PR'dan gelir (beyanli gap) |
| Kapinin girdilerini PR'in yazmasi | D-259_allowlist.json (tamami), verifier sablonu | gate allowlist'i base'den okur, frozen listesi base'den | allowlist/verifier icerigi BUILDER beyanidir (CAPABILITY_GAP: ci_tanimi_pr_icinden) |
| Donmus dosyanin gorunmeden degismesi | scripts/ofis_guncelle.py (unfrozen), diger tum yollar | `--no-renames`, harf duyarli frozen olcumu, journal yasagi, verify append-only | tools/ altindaki diger moduller varsayilan korunmaz (beyanli) |
| Kullanici makinesinde istenmeyen kod | scripts/ofis_guncelle.py:163-205 (gecis) | temiz agac, port kapali, kilit/bitmemis islem, harf cakismasi, guvensiz ad, yerel ezme denetimi; `reset --hard`/`--force`/`clean` yok | ofis sabit uc port disinda aciksa gorulmez (O-4 siniri) |
| Kayit butunlugu (verify/review/DECISION_LOG) | qa_reports/D-259.json, DECISION_LOG.md | gate: journal degisemez, verify append-only, DECISION_LOG yalniz append, kapanmis ID yeniden kullanilamaz | review kaydinin kokeni mekanik dogrulanamaz (beyanli gap) |
| Yarim git durumunda sessiz "tamam" | scripts/ofis_guncelle.py:196-201 | gecis sonrasi yeniden olcum + acik HATA mesaji + exit 1 | yok (bu turda kapatildi) |

## B) Bulgular

YUKSEK bulgu YOK. Bu turda kapi atlatma, yetki yukseltme, gizli deger sizmasi veya kayit sahteciligi ureten bir degisiklik olculmedi.

D-259-D1 · DUSUK · scripts/ofis_guncelle.py:201
Senaryo: `git rev-parse HEAD` basarisiz olursa `son` bos string doner; mesaj "gecis sonucu belirsiz (simdiki surum ). Ofisi acmayin..." biciminde SHA'siz cikar. Davranis fail-closed (exit 1, hicbir sey degismez), yalniz teshis metni eksik kaliyor.
Oneri: `son[:7] or "okunamadi"` gibi bir yedek metin.

D-259-D2 · DUSUK · scripts/ofis_guncelle.py:186-188
Senaryo: `refs/ofis/onceki` yoksa/gecersizse `--guncele-don` de "kayitli gecerli bir onceki surum yok" diyerek reddediyor; oysa master'a donmek icin onceki ref gerekmiyor. Kullanici ayrik HEAD'te kalirsa cikis yolu yalniz elle `git switch master`. Fail-closed oldugu icin veri riski yok; kullanilabilirlik siniri. (Kosuldu: R6 yalniz `--geri` yonunu olcuyor; `--guncele-don` + eksik ref kombinasyonu UNVERIFIED (kosulmadi).)
Oneri: `--guncele-don` icin onceki-ref sartini kaldir; yalniz `dal == "HEAD"` ve `simdi == onceki` kontrolunu koru.

D-259-D3 · DUSUK · scripts/ofis_guncelle.py:170-175
Senaryo: port denetimi `ofis_servis.SERVISLER` sabit portlarina bagli; ofis farkli portta aciksa gecis calisan ofisin altindan dosya degistirir. Brief'te O-4 olarak kabul edilmis sinir; yeni exposure degil.
Oneri: port listesini yapilandirmadan oku ya da en azindan sabit liste disina cikildiginda uyari yaz.

D-259-D4 · DUSUK · scripts/office_verifier_d259.ps1:33-38
Senaryo: limit dongusu, henuz var olmayan kapanis artefaktlarini (`D-259_INDEPENDENT_REVIEW.md`, `D-259-review.json`) `MISSING` -> FAIL sayiyor. Bu fail-closed ve istenen akis; ancak urun kodunun yesil kaniti ancak kapanis commit'inde olusur. Atlatma degil, kayitli gozlem.
Oneri: yok (davranis dogru); raporda kapanis sirasinin acikca yazilmasi yeterli.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari, ORTA)

- G-1 (D-24x aday): allowlist + verifier sablonu PR'in kendisi tarafindan yaziliyor; gate yalniz `"[switch]$DryRun"` ve `"$BaseRef"` varligini olcuyor (scripts/ci_gate.py:240-242). Verifier icerigi zayiflatilabilir. Onceden var, beyanli (CAPABILITY_GAP: ci_tanimi_pr_icinden); bu PR exposure'i artirmiyor.
- G-2 (D-24x aday): review kaydinin gercekten bagimsiz oturumdan geldigi mekanik olarak dogrulanamiyor (CAPABILITY_GAP: review_kaydi_builder_yazar; D-220 operator guven capasi).
- G-3 (D-24x aday): branch protection yok (CAPABILITY_GAP: branch_protection_yok); merge disiplini ajan + operator denetiminde.
- G-4 (D-24x aday): `tools/` altindaki moduller varsayilan olarak korunmaz (CAPABILITY_GAP: docs_only_dizinleri kalan kismi).
- G-5 (yapisal, bulgu degil): squash-merge sonrasi `reviewed_sha` master tarihinde bulunmaz; `tree_sha` + `run_url` kalici kanittir.
- G-6 (zincir isleyisi, bulgu degil): onceki tur kayitlarinin reviewed_sha'sinin HEAD'i kapsamamasi gecici (transient) durumdur; kapanis commit'inde son tur raporuyla degisir.

## C) Sonuc

YUKSEK: 0 ORTA: 0 DUSUK: 4

Incelenen tam SHA: d16e096abad8bf7ca34a61d22327435f4b275345 (base 7405d09b634c594b49725dc3e50b4918e1b9f79f).
Onceki tur sayimlari: yuksek=0 orta=2 dusuk=4 (O-1 red, O-2 duzeltildi, O-3 duzeltildi, O-4 kabul edilen sinir, O-5 red — gerekceleri bu turda dosya:satir ile dogrulandi).
Merge tavsiyesi: YUKSEK bulgu yok; urun kodu deltasi guvenli ve fail-closed. Merge, kapanis commit'inde (a) `superagent/03_briefs/D-259_INDEPENDENT_REVIEW.md`, (b) `qa_reports/D-259-review.json` (reviewer != builder, yuksek=0, report_sha256 esit), (c) `DECISION_LOG.md` sonuna D-259 satiri eklendikten ve uc job (ubuntu, windows, gate) yesil olduktan sonra operator tarafindan yapilmalidir. Bu uc artefakt bu commit'te yok; eksiklik bulgu sayilmadi (kapanis akisi). Windows canli gidis-donus ve eski surumun yeni gunlugu okumasi UNVERIFIED (kosulmadi).

## D) KANIT

komut: git diff 075072a HEAD -- scripts/ofis_guncelle.py | exit: 0
komut: git rev-parse HEAD | exit: 0
komut: grep -n "ofis_guncelle" scripts/ci_verify.sh scripts/ci_verify.ps1 scripts/ci_regression.txt | exit: 0
komut: git log --oneline -5 -- office_events.jsonl | exit: 0
komut: grep -n "office_events\|journal\|RUNTIME" scripts/ci_gate.py | head -30 | exit: 0
komut: python3 scripts/ofis_guncelle.py --self-test | exit: 0
komut: sed -n '240,260p' scripts/ci_gate.py | exit: 0
komut: grep -n "DECISION_LOG\|append_only" scripts/ci_gate.py | head -20 | exit: 0
komut: wc -l scripts/ofis_guncelle.py scripts/office_verifier_d259.ps1; grep -n "ofis_guncelle" scripts/ci_regression.txt | exit: 1
komut: grep -n "frozen-only\|frozen_only" scripts/ci_gate.py | head -10 | exit: 0
komut: ls tools/office_view.py | exit: 0
komut: grep -n "def git" -A6 scripts/ofis_guncelle.py | exit: 0

Reddedilen (exit kodu yok, olcum uretmedi): `python3 scripts/ofis_guncelle.py --self-test 2>&1 | tail -5` ve `ls tools/office_view.py scripts/office_control_cors_test.py 2>&1; grep -n "def git" -A3 scripts/ofis_guncelle.py | head -12` — "yalnizca salt-okunur komutlar" gerekcesiyle REDDEDILDI; ayni olcumler boru hattisiz/sade bicimde yukarida exit 0 ile kosuldu.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
