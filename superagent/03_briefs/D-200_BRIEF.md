# D-200 BRIEF — Zamanlama ifadesi fail-closed

## Hedef
office_chat zamanlama ifadelerini SESSIZCE dusuruyordu: 'D-126 dispatch 10 dakika sonra' ok=True dispatch uretiyor ve is HEMEN kosuyordu — kullanici zamanladigini sanirken. Bu sessiz davranis guvenlik hatasi. Gercek zamanlama motoru D-131'in konusu; bu karar yalniz fail-closed ret uretir: zamanlama algilanirsa clarify 'zamanlama henuz desteklenmiyor; zamansiz yazarsan HEMEN kosulur'.

## Kirmizi kanit (taban)
Uc ifade de ok=True dondu: '10 dakika sonra', 'yarin', 'saat 15:00' — hicbiri reddedilmedi.

## Kapsam
Tek urun yolu: tools/office_chat.py (tespit + CH23/CH24 testleri). Limit 190 satir.

## Riskler
Yanlis pozitif (or. 'sonra' baska baglamda) maliyeti dusuk: clarify kullaniciyi yeniden yazmaya davet eder; yanlis negatif maliyeti yuksek (hemen calisma) — bilincli genis tespit.

## TRAP / gap
office_chat korunan yol degil (ci_protected_paths disi); yine de insan review onerilir.
