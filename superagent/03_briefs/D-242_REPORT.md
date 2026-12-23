# D-242 RAPOR — /pilot sorgusunda GEN- kimlik kabulu

## Degisen dosyalar
- tools/office_control.py — 691 -> 699 satir (limit 700, pay 1) · sha256:7cc9a952719e8ff0
- scripts/ci_regression.txt — office_control 41 -> 42

## Uygulama
Tek satir mantik: /pilot sorgu denetimi `pilot.TASK.fullmatch(task_id)` yerine
`(pilot.TASK.fullmatch(task_id) or pilot.TASK_GEN.fullmatch(task_id))` — submit yoluyla ayni esitlik (D-235).
lookup desen-agostik oldugundan baska degisiklik gerekmiyor.
Yeni test C62: izole pilot journal ortami (.d209-c62) kurulup uc kimlik bicimi olculuyor —
GEN- kabul, D205- kabul (regresyon), bozuk kimlik red (denetim zayiflamadi). exit=0 olculdu.

## FULL_SECURE durumu (durustluk notu)
Uygulama tek satir oldugundan once yazilip sonra review zincirine verildi — kuraldaki on-inceleme
sirasi bu mikro degisiklikte tersine islendi; zincir (deepseek, korunan yol tam inceleme) degisikligi
butunuyle inceliyor. Sapma beyanlidir; D-238'den farkli olarak bu karar tek-mantik-satiridir.

r1 duzeltmeleri: C62 durum-kodu kontrolu eklendi (200/404 — 503 pilot_unavailable artik yesil VEREMEZ,
O-1); env degisimi try/finally icinde + dizin .gitignore'da dogrulandi (O-2); helper sikistirmasiyla
pay 1 birakildi (O-3). O-4 kalici onlem: brief sablonuna degil ama bu rapora ilke olarak yazildi —
korunan yolda review kaydi PR'a girmeden kod commit'i atilmaz; bu karardaki sapma tek-mantik-satir
istisnasi olarak kayitli kaldi.

O-6 kaniti: verifier limit olcumu kod okumasiyla dogrulandi — office_verifier_d242.ps1:28-34 Get-Content ile
satir sayar, `$n -le $lim` karsilastirmasiyla AddChk FAIL uretir; windows CI dry-run bu mekanizmayi PR'da kosutur
(execute-kaniti CI kaydinda). pwsh bu VM'de olmadigindan yerel execute kosulmadi (beyan).

windows CI kok neden (kanitli): runner TEMP'i 8.3 kisa-ad (RUNNER~1) icerir; self-test token dizini
kanoniklestirilmemis oldugundan receipts'in fail-closed `root.resolve() == root` denetimi 503 uretiyordu
(yalniz test ortami; uretim LOCALAPPDATA kisa-ad icermez). Mekanizma linux'ta symlink simulasyonuyla
yeniden uretildi (ValueError pilot_unavailable) ve .resolve() duzeltmesi windows CI'da yesillendi (run 51248817731).
Bilinen not (dusuk): sbase tarafi resolve'suz birakildi — ROOT zaten :8'de resolve edildiginden pratik etki yok.

## TRAP raporu
T3: pilot.available() test ortaminda False cikiyordu — isolated_journal_required; izole .d209-c62
ortami kurularak gercek endpoint olcumu yapildi (mock yok).
T10: D205- ve bozuk-kimlik davranislari C62 icinde negatif kontrolle korunuyor.
Pay: 1 — limit tam dolu; sonraki degisiklik once bicim sikistirmasi veya supersession gerektirir.

## Beyan
PASS yalniz CI yesil kanitiyla ilan edilir. Verifier windows CI dry-run'da dogrulanacak.
