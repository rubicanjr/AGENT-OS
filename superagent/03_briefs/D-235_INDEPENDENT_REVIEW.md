# D-235 DELTA REVIEW — Gercek Durum (kanita bagli)

Kapsam: 1fef69bce1596db0c3ee40c356b52f015d5ff3b8 -> 0bcb4ec7c9704ae471b6740b8e1154f40655f20d
Incelenen tam SHA: 0bcb4ec7c9704ae471b6740b8e1154f40655f20d (base: origin/master)

## Gercek Durum (kanita bagli)

1) DELTA TEK DOSYA. `git diff --name-status 1fef69b..0bcb4ec` ciktisi yalniz
   `M superagent/03_briefs/D-235_BRIEF.md`. Yani bu turda kod, verifier, allowlist,
   regresyon listesi veya test dosyasi DEGISMEDI; delta tamamen brief metni
   (r5/r6 disposisyon notu, +13 satir). Onceki turda incelenen kod kumesi sabit kaldi.
2) DELTA'da gizli karakter/yonlendirme yok: unicode zero-width/bidi/feff taramasi bos dondu.
3) REGRESYON TABANI BUYUDU, KUCULMEDI (kapi kurali: liste kuculemez):
   `scripts/ci_regression.txt:27` `test_pilot_genel 16` -> `23`; `:28` yeni satir
   `test_office_pilot 42`. Gercek sayimlar birebir ayni: test_pilot_genel.py 23,
   test_office_pilot.py 42. Yani brief'in "test_office_pilot'i ilk kez tabana baglayarak
   azaltiyor" iddiasi bu iki dosya icin DOGRU.
4) KAPI allowlist `tests` ANAHTARINI OKUMUYOR: `grep -n "tests" scripts/ci_gate.py` bos cikti.
   D-235_allowlist.json `tests: [test_pilot_genel, test_office_pilot]` alani yalniz beyan;
   mekanik karsiligi regresyon tabani (madde 3) ve CI kosucusudur.
5) Delta docs-only oldugu icin yeni saldiri yuzeyi eklenmedi; ancak brief metni artik
   acik YUKSEK bulgularin "degisiklik degil gate mimarisi" oldugunu ve D-236'ya devredildigini
   BEYAN ediyor. Bu beyanin mekanik kapanis kaniti yok (D-236 brief'i bu turda olculmedi).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi olcmeden yesil (test listesi beyan) | superagent/03_briefs/D-235_allowlist.json:26-29; scripts/ci_gate.py (tests anahtari yok) | scripts/ci_regression.txt tabani + CI kosucusu; taban kuculemez | ORTA: allowlist `tests` alani mekanik olarak dogrulanmiyor; yalniz taban sayilari koruyor |
| Kapi kendini yetkilendirme (verifier unfrozen) | D-235_allowlist.json:11 `scripts/office_verifier_d235.ps1` | Bagimsiz review kaydi + kapi BASE'deki ci_gate.py ile kosar | ORTA: sablon sha256 pini yok; verifier icerigi PR'dan gelir |
| Acik YUKSEK bulgularin metinle kapsam disi ilan edilmesi | superagent/03_briefs/D-235_BRIEF.md:22-33 | AGENTS.md §1b "YUKSEK -> merge YOK"; operator merge karari (D-220) | ORTA: karar merciinde metinsel ikna; mekanik kapanis yok |
| Donmus dosya gizli degisimi | delta: yalniz D-235_BRIEF.md | `--no-renames`, harf duyarli frozen olcumu (base ci_gate.py) | DUSUK: delta'da donmus yol yok |
| Kullanici makinesinde kod (token/subprocess/egress) | tools/office_pilot.py (delta disi, onceki tur) | repos parametresi kaldirildi, token provision edilmiyor (beyan) | DUSUK/UNVERIFIED: canli negatif test yapilmadi |
| Kayit butunlugu (review/verify/DECISION_LOG) | superagent/04_docs_memory_context/qa_reports/D-235-review.json (delta disi) | append-only + reviewed_sha + report_sha256 | DUSUK: delta'da kayit dosyasi degismedi |

## B) Bulgular

Onceki bulgularin durumu (delta sonrasi):

- Y-1 (onceki tur, allowlist `tests` tabansiz) — ACIK / KISMEN TELAFI.
  Kanit: `grep -n "tests" scripts/ci_gate.py` bos; buna karsilik scripts/ci_regression.txt:27-28
  tabani buyudu ve sayimlar gercek (23/42). Siddet: ORTA (onceki tur YUKSEK idi; taban
  buyumesi + sayim dogrulugu nedeniyle dusuruldu, gerekce asagida O-2).
- Y-2 (onceki tur, verifier unfrozen = kapi kendini yetkilendiriyor) — ACIK.
  Kanit: D-235_allowlist.json:11. Yapisal zorunluluk argumani (yeni dosya) gecerli ama
  sablon sha256 pini yok; telafi yalniz review kaydi. Siddet: ORTA.
- O-1 (onceki tur, sha-pin) — KAPANDI (beyan; bu turda yeniden olculmedi, delta'da
  office_pilot.py degismedi).
- O-2/O-3/D-1/D-2 (onceki tur) — D-236'ya devredildi; devir mekanik degil, beyan.

Yeni bulgular (bu delta):

O-1 | ORTA | superagent/03_briefs/D-235_BRIEF.md:22-33
  Senaryo: Brief, r5/r6 YUKSEK bulgularini "DEGISIKLIGIN degil gate mimarisinin elestirisi"
  ilan edip D-236 kapsamina devrediyor. AGENTS.md §1b "YUKSEK bulgu -> merge YOK" kurali
  metinle askiya alinmis gibi okunabilir; D-236 brief'i/allowlist'i bu turda mevcut degil,
  yani kapanis taahhudu baglayici ve olculebilir degil. Kapi bunu olcmuyor (kapi yalniz
  review kaydindaki `yuksek=0` alanina bakar; alan beyandir).
  Onerilen duzeltme: D-236 icin ayri brief + allowlist + verifier acilana kadar brief'te
  "ACIK YUKSEK" ifadesi korunmali; review kaydinda `yuksek` sayisi gercek bulgu sayisiyla
  eslesmeli ve devredilen bulgular `deferred_to: D-236` alaniyla makine-okunur yazilmali.

O-2 | ORTA | superagent/03_briefs/D-235_allowlist.json:26-29 + scripts/ci_gate.py
  Senaryo: Builder allowlist `tests` listesine kosulmayan/yeni bir modul adi yazabilir;
  kapi bu alani hic okumadigi icin (grep bos) "testler tanimli" gorunumu ile yesil alinabilir.
  Bu turda somut zarar yok: taban sayilari (23/42) gercek test sayilariyla birebir tutuyor.
  Onerilen duzeltme: ci_gate.py allowlist `tests` her elemanini ci_regression.txt'te
  arasin ve `modul >= beyan` kontrolu yapsin (D-236 kapsamindaki sertlestirme ile ayni is).

O-3 | ORTA | superagent/03_briefs/D-235_allowlist.json:11
  Senaryo: Verifier betigi unfrozen'da oldugu icin PR kendi olcum betigini degistirebilir;
  kapi BASE'deki ci_gate.py ile kostugu icin kapi kodu korunur, ama verifier'in limit/frozen
  olcumleri PR'in kendi dosyasindan gelir. Telafi: bagimsiz review kaydi + `reviewer != builder`.
  Onerilen duzeltme: verifier sablonunun sha256'sini ci_gate.py'de pinle; sablon disi sapma
  fail-closed.

D-1 | DUSUK | superagent/03_briefs/D-235_BRIEF.md:36-38
  Senaryo: "verifier'i d139 sablonunun bayt-esit kopyasi (kanitli)" ve "D-236 kapsamina
  alindi" iddialari bu turda olculmedi. UNVERIFIED (kosulmadi) — bayt-esitlik iddiasi
  dogrulanmadan "kanitli" etiketiyle yazilmis.
  Onerilen duzeltme: iddiayi `sha256sum` ciktisiyla brief'e isle veya "UNVERIFIED" isaretle.

D-2 | DUSUK | superagent/00_charter/ROLE_SEPARATION.md (gorunurluk kaydi) vs D-235_BRIEF.md:44-46
  Senaryo: ROLE_SEPARATION.md repo'nun private oldugunu/kalacagini kaydediyor; brief ise
  anonim clone'un calistigini (public) beyan ediyor. Celiskili kayit, tehdit modelini
  (anonim okuma) yanlis gosterebilir. UNVERIFIED (kosulmadi): gorunurluk bu turda olculmedi.
  Onerilen duzeltme: gorunurluk kaydini tek kaynakta guncelle (dokuman hijyeni karari).

## C) Sonuc

YUKSEK: 0 ORTA: 3 DUSUK: 2

Incelenen tam SHA: 0bcb4ec7c9704ae471b6740b8e1154f40655f20d
Delta karakteri: docs-only (tek dosya, D-235_BRIEF.md), kod/verifier/allowlist/test degismedi.

Merge tavsiyesi: Delta icin YUKSEK bulgu YOK; delta tek basina merge'i bloke etmez.
Ancak O-1 nedeniyle operator, merge kararinda r5/r6 YUKSEK bulgularinin GERCEKTEN acik
oldugunu ve D-236'nin henuz mekanik kapanis saglamadigini kabul etmelidir; brief metnindeki
"kapsam disi" ifadesi kapanis kaniti sayilmamalidir. O-2/O-3 D-236 sertlestirmesine
baglanmali; D-236 brief+allowlist+verifier olculene kadar bu sinif bulgular ACIK kalir.
Karar ve merge kullanicinindir (AGENTS.md §1b, D-220).

## D) KANIT

komut: git diff --name-status 1fef69bce1596db0c3ee40c356b52f015d5ff3b8..0bcb4ec7c9704ae471b6740b8e1154f40655f20d | exit: 0
komut: git diff 1fef69bce1596db0c3ee40c356b52f015d5ff3b8..0bcb4ec7c9704ae471b6740b8e1154f40655f20d -- tools/office_pilot.py scripts/ci_regression.txt | exit: 0
komut: git diff origin/master..0bcb4ec7c9704ae471b6740b8e1154f40655f20d -- scripts/ci_regression.txt | exit: 0
komut: git diff 1fef69bce1596db0c3ee40c356b52f015d5ff3b8..0bcb4ec7c9704ae471b6740b8e1154f40655f20d | grep -nP "[\x{200b}-\x{200f}\x{202a}-\x{202e}\x{2060}\x{feff}]" | head -5 | exit: 0
komut: grep -n "tests" scripts/ci_gate.py | head -20 | exit: 0
komut: grep -c "^def test_\|^    def test_" tools/test_office_pilot.py; grep -c "def test_" tools/test_pilot_genel.py | exit: 0

---
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu, tam+6-delta zinciri)
builder_model: devin/swe-2.1
