# D-229 — bulut toplayici closure-receipt dogrulama duzeltmesi

## Gercek Durum (kanita bagli)
Uretim pre-flight olcumu (2026-12-21, VM): gercek pilot journal'i (13 satir, 3 closure satiri:
seq 3/6/10 COMMITTER) sync senaryosunda scan'den dusuyor — `validate_close` receipt dosyasi ariyor,
receipt'ler `%LOCALAPPDATA%\agent_os\pilot-closures\<jid>\` altinda YALNIZ Windows'ta (tasarim: token_dir,
repo disi, D-208 privilege-proof). GHA runner'inda yoklar. Sonuc: sync aktive edilir edilmez her cron
fail-closed kirmizi, bulut ilerleme HIC calismaz. D-227 tasarim boslugu — 4 review turu yakalayamadi
(bilesenler-arasi etkilesim; unittests hep receipt'li ortamda kosuyor).

## Kok neden analizi
receipt icerigi = `canonical(closure_data)` — closure satirinin detail'inden byte-byte turetilebilir
(bilgi-teorik redundant). Dosyanin kanit degeri icerikte degil VAROLUSUNDA: kapatma yazisinin ayricalikli
yoldan (token_dir erisimi olan kontrol servisi) gectiginin yerel kaniti. Bu kanit YALNIZ kapatmanin
yapildigi makinede anlamli; baska makinede (GHA) dogrulanmasi mimari olarak imkansiz ve gereksiz —
cunku repo-write yetkisi olan zaten tum journal'i uydurabilir (Y3 provenance gap'i beyanli).

## Tasarim karari (revize — FULL_SECURE Y-1 duzeltmesi)
Env anahtariyla dogrulama gevsetme YASAK (AGENTS.md 2.4). Onun yerine:
`office_pilot.allow_lenient_close()` — modul seviyesi ozel bayrak, YALNIZ cagri ile set edilir;
icinde `require(os.environ.get("GITHUB_ACTIONS") == "true")` ikinci kilidi. scan() bayragi okur.
Lenient aktivasyonu YALNIZ tools/office_pilot_cloud.py icinden yapilir; Windows kod yollari hic cagirmaz.
Yanlislikla/devrederek aktivasyon imkansiz: ortam degiskeni tek basina yetmez, Python icinde acik cagri gerekir.

Lenient modda validate_close: receipt dosyasi VARSA icerigi yine dogrulanir (bedava siddet), YOKSA
varolus kaniti atlanir ama closure satirinin diger TUM yapisal dogrulamalari aynen kalir (alanlar,
operator, zaman, zincir eslesmesi, proofs tuketimi). scan sonundaki `require(not proofs)` IKI modda da
kosar: tuketilmemis receipt her modda tutarsizlik sayilir (lenient'ta GHA'da dizin zaten bos).

Guvenlik sinirini netlestirme: bulut hic closure YAZMAZ (office_pilot_cloud.py:46). Lenient yalniz
OKUMA dogrulamasini etkiler. Bulutun yazdigi VERIFIER/SYSTEM satirlari Windows'a dondugunde Windows
strict-scan ile yeniden dogrulanir; sahte closure satiri Windows'ta ilk strict-scan'de fail-closed
yakalanir (savunma derinligi korunur).

Reddedilen alternatifler: env-gate (Y-1), receipt'leri gite senkronlama (karmasik + token_dir disari acilir),
bulutta yeniden uretme (Windows'ta privilege-proof'u oldurur), closure satirlarini dislama (zincir bozulur).

Uygulama sirasinda kesfedilen genisleme (on-inceleme sonrasi olcumle): makine-yerel bag UC katmanli cikti —
(1) receipt varolusu, (2) closure'daki journal_id (yola-bagli anti-kopya, sha256(normcase(yol))), (3) .claim dosya zorunlulugu.
Lenient mod ucunu de muaf tutar; TASINABILIR zincir dogrulamasi aynen kalir: satir yapisi, gecis kurallari,
event_seq+event_sha256 zincir bagi (kriptografik), kanit-blob eslesmesi. Claim muafiyeti yalniz zorunlulugu kaldirir;
orphan-claim kontrolu iki modda da kosar.

[CAPABILITY_GAP: closure_provenance_bulutta_yapisal] — bulutta closure satirlari yalniz yapisal dogrulanir;
operator-ayricalik kaniti (receipt varolusu) yalniz kapatma makinesinde anlamlidir. Telafi: Windows strict
re-scan + bulut hic closure yazmaz + repo-write yetkisi zaten tum journal'i uydurabilir (beyanli Y3).

## Kapsam (ongoru)
- tools/office_pilot.py: validate_close + scan lenient parametresi (env okuma tek noktada, ~10 satir)
- .github/workflows/pilot_collect.yml: env AGENT_OS_PILOT_CLOUD=1 (+1 satir)
- tools/test_office_pilot.py: closure'li journal + receipt'siz ortam testleri (env'li gecer, env'siz duser)
- Degismez: Windows davranisi, receipt yazimi, kapatma akisi.

## Kabul testleri
1. closure'li journal receipt'siz ortamda: lenient scan OK, strict scan ValueError.
2. forged closure (yapisal bozuk) lenient'ta bile reddedilir.
3. allow_lenient_close() GITHUB_ACTIONS=true olmadan ValueError verir.
4. lenient modda mevcut receipt icerigi yine dogrulanir; bozuk receipt reddedilir.
5. 27+ mevcut test aynen gecer (Windows strict davranisi degismedi).
6. Gercek pilot journal kopyasi uzerinde lenient scan OK (pre-flight tekrari).

## Durma kosulu
On-inceleme Y-1/O-1/O-2 duzeltmeleri bu revizyona islendi. Yeni YUKSEK bulgu -> kullaniciya don.
