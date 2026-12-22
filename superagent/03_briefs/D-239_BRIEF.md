# D-239 BRIEF — windows CI timeout 15→25

## Hedef
windows job'u timeout-kill ile iptal ediliyor (2 ölçülmüş vaka: 15m4s/15m8s'de cancelled, #92 r1 ve #93 r2).
Regresyon tabanı 13→28 modüle büyüdü (D-231/233/234/235); job süresi ~11 dk + runner varyansı = 15 dk marjında yapısal flaky.

## Kapsam
Tek satır: `.github/workflows/verify.yml` windows `timeout-minutes: 15` → `25`. ubuntu/gate/promote dokunulmaz.

## Ölçüm
- vaka kanıtı: run 51128879232 (15m8s cancelled), run 51139518080 (15m4s cancelled) — ikisi de tam timeout sınırında
- geçen koşular: 7-11 dk (PR #90); marj <4 dk — varyansla aşılıyor

## Riskler
- risk yok denecek: timeout yalnız üst sınır; test mantığı/sonucu değişmez. 25 dk = ölçülen p99'un ~2 katı marj.

## Durma koşulu
review'da YUKSEK bulgu.
