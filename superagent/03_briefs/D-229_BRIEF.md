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

## Tasarim karari (aday)
`AGENT_OS_PILOT_CLOUD=1` env'i varken scan lenient-mode: validate_close receipt dosyasi kontrolunu
atlar ama closure satirinin diger TUM yapisal dogrulamalari aynen kalir (alanlar, operator, zaman,
zincir eslesmesi). Lenient mod yalniz GHA workflow'unda set edilir; Windows'ta hic set edilmez —
Windows strict kalmaya devam eder (receipt silinirse/forged satir varsa fail-closed). Bulutun yazdigi
satirlar Windows'a donduginde Windows strict-scan ile yeniden dogrulanir — zincir butunlugu korunur.

Alternatifler ve red gerekceleri:
- receipt'leri gite senkronlama: icerik redundant ama token_dir disariya acilir, cok dosyali mktree
  karmasasi; lenient kadar kucuk degil.
- receipt'leri bulutta yeniden uretme: locked() icinde uretim Windows'ta privilege-proof'u oldurur
  (sahte satira otomatik receipt mintlenir) — env-gate'siz guvenli degil, env-gate'liyse lenient ile ayni
  yuzey ama daha cok kod.
- closure satirlarini pilot-state'ten dislama: zincir butunlugunu bozar.

## Kapsam (ongoru)
- tools/office_pilot.py: validate_close + scan lenient parametresi (env okuma tek noktada, ~10 satir)
- .github/workflows/pilot_collect.yml: env AGENT_OS_PILOT_CLOUD=1 (+1 satir)
- tools/test_office_pilot.py: closure'li journal + receipt'siz ortam testleri (env'li gecer, env'siz duser)
- Degismez: Windows davranisi, receipt yazimi, kapatma akisi.

## Kabul testleri
1. closure'li journal receipt'siz ortamda: env=1 scan OK, env yok ValueError.
2. forged closure (yapisal bozuk) env=1'de bile reddedilir.
3. 27+ mevcut test aynen gecer (Windows strict davranisi degismedi).
4. Gercek pilot journal kopyasi uzerinde scan env=1 ile OK (pre-flight tekrari).

## Durma kosulu
FULL_SECURE on-incelemede lenient modun forge yuzeyini genislettigine dair YUKSEK bulgu -> kullaniciya don.
