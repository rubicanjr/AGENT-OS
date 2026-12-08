# D-198 BRIEF — Pano masa/board tek dogruluk kaynagi

## Hedef
office_view.compute_layout masa atamasini rol basina SON olaya bagliyordu; not/noop gibi gecis tasimayan olaylar masayi baska goreve bagliyor, board (states() birikimi) farkli gorevi gosteriyordu — iki dogruluk kaynagi celisiyordu. Dar duzeltme: masa yalniz TRANSITION tasiyan son olaya baglanir; boylece masa ve board ayni kaynaktan turer.

## Kirmizi kanit (taban origin/master eafc35a)
TRANSITION:IN_PROGRESS(T-1) ardindan note(T-9) -> masa T-9 SCHEDULED gosterirken board T-1 IN_PROGRESS. Uretildi: celiski True.

## Kapsam / izin
Tek urun yolu: tools/office_view.py (filtre + V13 testi). Limit: 240 satir.

## Testler
V1-V12 korunur (V3 celismez: seed zaten yalniz TRANSITION icerir). V13: not masayi degistiremez; masa task=T-1 IN_PROGRESS, board ile tutarli.

## Riskler
Gecis hic uretmemis rol artik masada gorunmez — bilincli: masa calisma durumunu gosterir, kiyafet degil. Raporlarda beyan.

## TRAP / gap
YOK — mikro kapsam. Bagimsiz review insan; builder yazamaz.
