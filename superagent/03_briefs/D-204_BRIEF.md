# D-204 READINESS/LIVENESS sozlesmesi

## Hedef
PID/acik-port tek basina saglik kaniti degildir; sema-dogrulamali /health probe ile 7 durum ayrimi (PROCESS_RUNNING/STARTING/READY/DEGRADED/UNHEALTHY/STOPPED/UNKNOWN). Watchdog ve UX'in temel sozlesmesi.
## Kapsam
Yeni modul tools/office_health.py; ofis_servis primitifleri yeniden kullanilir (mukerrer yok). Mevcut servis davranisi DEGISMEZ.
## Riskler
Yeni dosya, mevcut akisa bagli degil; degrade-import (svc None) da cokmez. UNKNOWN kesinlik uydurmaz.
## Bagimsiz review
YAPILMADI — korunan yol PR'i, insan review bekler.
