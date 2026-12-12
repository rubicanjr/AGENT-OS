# D-204 RAPOR

- tools/office_health.py YENI (159 satir): probe/probe_all + 7-durum sozlesmesi; ofis_servis import-safe yeniden kullanim.
- Self-test 13/13 PASS exit=0 (H1-H13: tum durumlar, seam+gercek-mini-sunucu uctan uca, bayat-kanit uretilmez H12).
- Gercek bug yakalandi: surec-olmayan pid icin pid_canli hic set edilmiyordu -> H9 kirmizi yesil duzeltmesiyle kanitlandi.
- Canli probe: bridge READY (http200+sema+ok) gercek sistemde olcmu.
- ci_regression +office_health 13. Windows/Linux uyumlu (ag yalniz 127.0.0.1, stdlib).
- Bagimsiz review YAPILMADI; commit sonrasi CI olcer.

## delta-2 — adversarial dogrulama (8 bulgu)
- B1 DOGRULANDI+fix: JSON-obje-olmayan 200 probe'u AttributeError ile cokertiyordu -> isinstance guard, DEGRADED. H14.
- B2 DOGRULANDI+fix: viewer bos-govde 200 READY uretiyordu -> bos-govde DEGRADED. H15.
- B3 KISMEN: sahte/yabanci health yaniti tamamen engellenemez (kriptografik baglanti yok) — sahiplik ayri kanit olarak aciga cikarildi; tokenli dogrulama watchdog tasarimina birakildi.
- B4 DOGRULANDI+fix: ERISIM+health200 READY uretiyordu -> artik sahiplik='erisim_reddi' AYRI alan; readiness != sahiplik (direktifle uyumlu). H16.
- B5 DOGRULANDI+fix: bozuk pid kaydi sessizce yok sayiliyordu -> probe_all sahiplik='kayit_bozuk' isaretler.
- B6 DOGRULANDI+fix: urlopen redirect takip + sistem proxy riski -> _NoRedirect opener + bos ProxyHandler. H17 (302'ye gitmez).
- B7 DOGRULANDI+fix: 'if svc else True' auto-pass kalibi -> svc zorunlu, yoksa FAIL.
- B8 DOGRULANDI+fix: trickle sunucusunda toplam sure sinirsizdi -> toplam deadline; H18 olculen 4.8s < 6s.
- 18/18 PASS exit=0. Limit 200->230 supersession beyanli.
## delta-3 — tip dogrulama
- RED: `{"ok":true,"journal":null}` ve `events:"3"` READY kabul ediliyordu (anahtar-varlik kontrolu).
- Fix: sema key->type sozlugu; `type(v) is tip` strict kontrol; H19/H20 red-green. 20/20 PASS. regression 13->20, limit 211/230.

## delta-4 — DSH O-1/O-2/O-3 sozlesme duzeltmeleri
- O-1: tum durum dallari ayni anahtarlari dondurur (durum/neden/sahiplik/detay) — H21.
- O-2: svc import yoksa kayitli pid HIC olculmemistir -> STOPPED degil UNKNOWN — H22.
- O-3: erisim_reddi/olculememis sahiplik + saglikli yanit -> READY degil DEGRADED (readiness sahiplikle karistirilmaz) — H23; kayitsiz READY korunur.
- Negatifler: bozuk pid kaydi (H24), port_test/svc istisnalari (H25, exception guard). 25/25 PASS. regression 20->25, limit 230->245 supersession beyanli.
- KNOWN_RESIDUAL: _http deadline tek-read socket-timeout kadar yumusak (ust sinir ~2x timeout); sahte health yaniti kriptografik baglanti disinda.

## delta-5 — D-203 sonrasi uyum + olcum belirsizligi kapanisi
- Master entegrasyonu sonrasi `ofis_servis` primitifleri ayni kaldi: ERISIM/canli/port_acik/pid_oku mevcut; `ofis_servis --self-test` 40/40 PASS exit=0 olculdu.
- RED: port_test istisnasi ve svc.canli istisnasi her ikisi de STOPPED raporluyordu (`port_test_exception_durum STOPPED`, `canli_exception_durum STOPPED`); bu kesinlik uydurma riskiydi.
- Fix: port/pid olcum hatasi kapali/olu kaniti sayilmaz; UNKNOWN doner, sahiplik dogrulanamadi isaretlenir. H26/H27 hedefli regresyon. Readiness/liveness ayrimi degismedi: READY icin sema+HTTP200 sart, PROCESS_RUNNING/STARTING yalniz liveness sinyali.
- GREEN: `office_health --self-test` 27/27 PASS exit=0. regression 25->27; limit 245->270 supersession (olculen 253). Hata durumlari basari olarak raporlanmiyor: erisim reddi UNKNOWN/DEGRADED, health bozuk/500 UNHEALTHY/DEGRADED.
- Kalan kapsam-disi gapler: watchdog entegrasyonu ve health yanitinin kriptografik baglanmasi; mevcut kabul olcutlerini engellemez.
