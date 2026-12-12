# D-204 READINESS/LIVENESS sozlesmesi

## Hedef
PID/acik-port tek basina saglik kaniti degildir; sema-dogrulamali /health probe ile 7 durum ayrimi (PROCESS_RUNNING/STARTING/READY/DEGRADED/UNHEALTHY/STOPPED/UNKNOWN). Watchdog ve UX'in temel sozlesmesi.
## Kapsam
Yeni modul tools/office_health.py; ofis_servis primitifleri yeniden kullanilir (mukerrer yok). Mevcut servis davranisi DEGISMEZ.
## Riskler
Yeni dosya, mevcut akisa bagli degil; degrade-import (svc None) da cokmez. UNKNOWN kesinlik uydurmaz.
## Guncel sozlesme
Readiness sema-dogrulamali HTTP kanitidir; liveness ancak PROCESS_RUNNING/STARTING sinyalidir. Erisim reddi, port olcum hatasi veya pid olcum hatasi STOPPED/READY uydurmaz: UNKNOWN/DEGRADED. D-203 sonrasi `ofis_servis` primitifleri (ERISIM/canli/port_acik/pid_oku) ayni kaldi.
## Test
H1-H25 korunur. H26 port olcum hatasinin kapali sayilmadigini, H27 pid olcum hatasinin STOPPED sayilmadigini olcer. Regression 25->27.
## Bagimsiz review
YAPILMADI — korunan yol PR'i, insan review bekler.
