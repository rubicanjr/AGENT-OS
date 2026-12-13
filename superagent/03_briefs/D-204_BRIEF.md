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
## D-203 entegrasyonu (delta-7)
- Dis API `bridge` (8765 /health), `viewer` (8899 /) ve `control` (8767 /health). D-203 ucuncuyu `kontrol` diye kaydeder; eski `control` da okunur. Iki anahtar ayni kaydi tasiyorsa kabul edilir.
- Celiskili kayitlar veya profil ile uyusmayan PID portu: kayit secilmez; yalniz ilgili serviste dogrulanamadi + UNKNOWN (kapali) / DEGRADED (saglikli HTTP). Kontrol yanitindaki port da profille eslesmelidir.
- Viewer dolu 200 donse bile kayitli PID olu veya dogrulanamiyorsa DEGRADED. Kayit yoksa saglikli yanit READY/kayitsiz; sahiplik iddiasi degildir.
- CLI: dolu `AGENT_OS_STATE_DIR` oncelikli; aksi halde `ofis_servis.durum_dizini()`. Python `probe_all(None)` bilerek kayitsiz kalir. PID dosyasina uretimde yazilmaz.
## Test
H1-H29 korunur. H30-H46 gercek `pid_yaz`/`pid_oku`, servis/profil, sahiplik ve hata matrisi. H47-H48 izole CLI, H49 hatali baslangic. Regression 29->49.
H50-H52 D-203 asgari kayit semasini (pid + olusturma), PID yeniden kullanimini ve dolu dosyada kayitsiz servisi ayri olcer. Regression 49->52.
## HTTP olcumu (delta-8)
- Yalniz 127.0.0.1; proxy ve yonlendirme yok. Baglanti, gonderim, basliklar ve govde tek `time.monotonic()` butcesini paylasir. Her ham okumada yalniz kalan sure kullanilir.
- Acik portta protokol hatasi, eksik aktarim, 8192 baytin asilmasi veya timeout: HTTP kaniti yok, UNHEALTHY. Diger servisler olculur. Tam 200 yanitinda mevcut sema ve sahiplik kurallari gecerlidir.
- H1-H52 korunur. H53-H65 gercek TCP: hata izolasyonu, yavas baslik/govde, kaynak kapanisi, gecerli 200, chunk ve boyut sinirlari. H56/H57/H64: 200 ms, 140-450 ms araligi ve sonuc bos olmali. Regression 52->65.
## Bagimsiz review
Yeni aday icin bagimsiz inceleme kaydi bekleniyor.
