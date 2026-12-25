# D-255 DELTA INCELEME — 8e18bf6..2e0d1b03a3dc71b63011537f3112a3a240f95caa

## Gercek Durum (kanita bagli)
Delta kapsami 5 dosya / 17 ekleme / 2 silme: `tools/office_pilot_durum.py` (+2), `tools/test_pilot_durum.py` (+4/-1), `superagent/03_briefs/D-255_REPORT.md` (+10), `superagent/10_operations_runbooks/D-210_PILOT.md` (+1/-1), `superagent/03_briefs/D-255_BRIEF.md` (+1). Urun kodu degisikligi tek bir dallanma: `_okuma` icinde durdurma istenmis/bitmisken "OFIS_KAPAT" onerisini bastiran yeni `elif`. `office_control.py`, `office_pilot_kurtarma.py`, `office3d/office3d_console.js` delta'da DEGISMEDI (git diff bos). Kapi/verifier/workflow/allowlist/korunan yol listesi delta'da degismedi; yeni yetki, yeni ag cagrisi, yeni subprocess, yeni dosya yazimi yok. `python3 tools/test_pilot_durum.py --self-test` 13/13 OK (exit 0). Onceki tur sayimlari: yuksek=0 orta=2 dusuk=4.

## A) Tehdit listesi
| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma / fail-open | delta'da kapi dosyasi yok; `scripts/office_verifier_d255.ps1` degismedi | Kapi BASE'deki `ci_gate.py` ile kosar; delta kapi girdilerini degistirmiyor | Yok (delta kapsaminda) |
| Kullanicinin yanlis yonlendirilmesi (durdurma sonucunun kaybi) | `tools/office_pilot_durum.py:128-129` | Yeni elif: `sessiz > DURDU and stop and (gonderildi or bitti)` -> "once Durdurma satirina bakin" | D-254 alan adlarina bagimlilik (bkz. D-2) |
| Sizinti (saglayici degeri, kimlik, yol) | `tools/office_pilot_durum.py:120-137` | Kapali sozlukler (`HATA`, `NEDEN`, `ACIK`), sabit metin; R3 testi | Yok |
| Istek basina tam gunluk okuma (yerel DoS/gecikme) | `tools/office_pilot_durum.py:100-113` (`_zamanlar`), `:139-161` (`satirlar`) | Kilitsiz salt okuma, istek basina 1 okuma (R8) | Gunluk sinirsiz buyur; Windows olculmedi (bkz. D-1) |
| Konsolda HTML enjeksiyonu | `office3d/office3d_console.js:380` (delta disi, onceki tur) | `textContent` + `Array.isArray` kapisi; R12 | Yok |

## B) Bulgular

**O-1 (ONCEKI TUR) — KAPANDI [DOGRULANDI, kosuldu]**
`tools/office_pilot_durum.py:126-131` sirasi: (1) `stop.durum == "suruyor"` -> "Durdurma suruyor; ofisi kapatmayin"; (2) YENI: `sessiz > DURDU and stop and (gonderildi or bitti)` -> "Okuma durdu; once Durdurma satirina bakin"; (3) `sessiz > DURDU` -> "Okuma durdu; OFIS_KAPAT, sonra OFIS_AC"; (4) `sessiz > GECIKTI and hata not in ("yetki","hiz")` -> gecikti; (5) `stop and (gonderildi or bitti) and not hata` -> "Durdurma satirina bakin".
Dogrulama: durdurma istenmis/bitmis + >420 sn sessizlikte OFIS_KAPAT onerisi CIKMIYOR (yeni dal once yakaliyor); durdurma yokken (`stop=bos`, bayraklar False) OFIS_KAPAT onerisi AYNEN duruyor; "suruyor" dali hala en onde, yani durdurma surerken metin degismedi; GECIKTI dali (121-420 sn) siralamadan etkilenmedi. Test tarafi da guncellendi: `tools/test_pilot_durum.py:178-180` artik `gonderildi` ve `bitti` icin ayri ayri yeni metni, bayraksiz `stop=bos` icin eski DURDU metnini olcuyor. `test_r05_durdurma_ile_celismez` gecti (exit 0). Duzeltme dogru, dar ve geri alinabilir.

**D-1 — DUSUK — Istek basina tam gunluk okuma; gerekce olculdu ama sinir yok**
`tools/office_pilot_durum.py:100-113` (`_zamanlar` -> `pilot.journal().read_bytes().splitlines(True)`), cagri yeri `:145`. Her `/pilot` yoklamasinda (konsol 5 sn) gunlugun tamami okunup her satir `json.loads` ediliyor. O-2 gerekcesi (`D-255_REPORT.md:80`) olcum iceriyor: 10.000 satir 11 ms, 50.000 satir 65 ms (Linux, sentetik). Bu gerekce "kabul edilebilir" iddiasini tasiyor ama (a) Windows UNVERIFIED, (b) gunluk append-only oldugu icin maliyet sinirsiz buyuyor, (c) olcum medyani verilmis, p95/OneDrive/agir disk senaryosu yok. Guvenlik siniri degil (127.0.0.1 + token), bu yuzden ORTA'dan DUSUK'e indirildi. Oneri: `_zamanlar` icin son N bayt/offset tabanli okuma ya da kart basina onbellek; en azindan olcume p95 ve 200.000 satir eklensin.

**D-2 — DUSUK — Yeni dal D-254 alan adlarina sessizce bagli**
`tools/office_pilot_durum.py:128` yalniz `stop.get("gonderildi")` / `stop.get("bitti")` anahtarlarini okuyor. D-254 merge sirasinda bu adlar degisirse dal sessizce dusuyor ve operator yeniden "OFIS_KAPAT" onerisi aliyor — yani O-1 regresyonu hata vermeden geri gelir. Brief bunu `D-255_BRIEF.md` "D-254 VE D-257 ILE ORTUSME" tablosunda beyan ediyor (R5 testi duser notu), ancak test yalniz sahte `stop` sozlugu ile olcuyor; gercek `durdur.alanlar()` ciktisiyla capraz test yok. Oneri: `test_r05_durdurma_ile_celismez` icine `durdur.alanlar()` uretimiyle tek bir capraz assert (UNVERIFIED: bu capraz test kosulmadi).

**D-3 — DUSUK — Rapor tablosu ile ek celisiyor (kayit tutarliligi)**
`superagent/03_briefs/D-255_REPORT.md:44-53` satir/limit tablosu eski tabana ait (`D-210_PILOT.md` 136/145) iken ayni dosyanin eki (`:76`) "150 satirdir, limiti 145 yerine 165 oldu" diyor; brief tablosu 150/165 diyor. Ek bunu "yukaridaki tablo eski tabana aittir" diye beyan ediyor, yani sahtecilik degil, ama tek dosya icinde iki farkli sayi var. Oneri: kapanis commit'inde tabloyu guncel tabana gore yenile ya da tabloyu "ilk teslim olcumu" basligiyla ayir.

**Kapsam-disi mimari gozlemler (D-24x karar adayi, PR bulgusu degil)**
- `[CAPABILITY_GAP: review_provenance]` ve `[CAPABILITY_GAP: branch_protection_yok]` AGENTS.md'de beyanli; bu PR exposure'i artirmiyor, azaltiyor (yeni modul korunan yol listesine eklendi: `scripts/ci_protected_paths.txt:42-43`). D-24x adayi: korunan yol listesinin PR icinden buyutulebilmesi (liste BASE'den okunuyor, bu yuzden mevcut turda etkisiz).
- Squash-merge sonrasi `reviewed_sha`'nin master tarihinde bulunmamasi yapisal; bulgu sayilmadi.
- Eksik `D-255-review.json` ve `DECISION_LOG.md` satiri kapanista eklenecek; talimat geregi bulgu sayilmadi.

## C) Sonuc
YUKSEK: 0 ORTA: 0 DUSUK: 3

Incelenen tam SHA: 2e0d1b03a3dc71b63011537f3112a3a240f95caa (base 358eb9b7aad879b273dfea58dc3b072e001f4f03; delta tabani 8e18bf6).
Merge tavsiyesi: O-1 dogrulandi ve kapandi, urun kodu deltasi 2 satir ve testle kilitli, kapi/verifier/allowlist yuzeyi degismedi, 13/13 test yesil. Kalan uc bulgu DUSUK ve hicbiri kapi atlatma, yetki yukseltme, sizinti veya kayit sahteciligi degil. Kosul: kapanis commit'inde `D-255-review.json` (reviewer != builder, yuksek=0, report_sha256) ve `DECISION_LOG.md` D-255 satiri eklenmeli; CI uc job (ubuntu, windows, gate) yesil olmali. Bunlar saglanirsa merge edilebilir. Windows ve gercek saglayici olcumleri UNVERIFIED (kosulmadi).

## D) KANIT
komut: git diff --stat 8e18bf6 HEAD | exit: 0
komut: git diff 8e18bf6 HEAD -- tools/office_pilot_durum.py tools/office_control.py tools/office_pilot_kurtarma.py office3d/office3d_console.js | exit: 0
komut: git diff 8e18bf6 HEAD -- tools/test_pilot_durum.py superagent/03_briefs/D-255_REPORT.md superagent/10_operations_runbooks/D-210_PILOT.md | exit: 0
komut: python3 tools/test_pilot_durum.py --self-test | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
