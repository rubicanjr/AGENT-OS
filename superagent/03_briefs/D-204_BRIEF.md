# D-204 READINESS/LIVENESS sozlesmesi

## Hedef
PID/acik-port tek basina saglik kaniti degildir; sema-dogrulamali /health probe ile 7 durum ayrimi (PROCESS_RUNNING/STARTING/READY/DEGRADED/UNHEALTHY/STOPPED/UNKNOWN). Watchdog ve UX'in temel sozlesmesi.
## Kapsam
Yeni modul tools/office_health.py; ofis_servis primitifleri yeniden kullanilir (mukerrer yok). Mevcut servis davranisi DEGISMEZ.
## Riskler
Yeni dosya, mevcut akisa bagli degil; degrade-import (svc None) da cokmez. UNKNOWN kesinlik uydurmaz.
## Guncel sozlesme
Readiness HTTP kaniti gerektirir; PROCESS_RUNNING/STARTING yalniz liveness sinyalidir. D-203 `ofis_servis` primitifleri degismedi.
Kayitli PID + kapali port: `surec_zamani` normal None donerse STOPPED/olu/yok; ERISIM ise UNKNOWN/erisim_reddi; `surec_zamani` veya `canli` istisnasinda UNKNOWN/dogrulanamadi. Istisnada saglikli yanit bile (viewer dahil) DEGRADED.
`pid_oku` hatasi kayit yoklugu degildir: `kayit_bozuk` korunur, kapali portta UNKNOWN, saglikli yanitta DEGRADED. Hatasiz bos kayit davranisi degismez.
## Test
H1-H27 korunur. H8 bulunamayan PID'nin sahipligini de denetler. H26 port, H27 `canli`, H28 `surec_zamani` ve H29 `pid_oku` istisnalarini ayri olcer. Regression 27->29.
## Bagimsiz review
Yeni aday icin bagimsiz inceleme kaydi bekleniyor.
