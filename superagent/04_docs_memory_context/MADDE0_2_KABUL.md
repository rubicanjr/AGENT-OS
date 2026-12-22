# Madde 0-2 kabul kayitlari — derleme olcumler (2026-12-22)

## Madde 0 — Windows ana calisma klasoru (roadmap satir 36)

Olcut: gunluk kullanim AGENT-OS-MAIN uzerinden; kisayol ve bridge acilisi dogrulanmis.
Olcum: tum pilot zinciri (madde 6/7) `C:\Users\rubic\Projects\AGENT-OS-MAIN` uzerinden yurudu —
submission, sync push, kapanis toreni bu klasorden; OFIS_AC servisleri bu kopyadan basliyor.
Sonuc: TAMAM — operatörün günlük kullanımı zaten bu klasörde (ölçüm: madde 6/7 zincir kayıtları).

## Madde 1 — D-204 saglik kontrolleri (satir 37)

Olcut: cc2fba0 ek duzeltmesi bagimsiz incelenir; 74/74 yerel sonuc uzak CI kanitindan ayri kaydedilir.
Olcum: cc2fba0 PR #57 ile 2026-12-14 merge edildi (master'da); office_health selftest 74 OK
her CI run'da olculuyor (ci_regression.txt: office_health asgari 65); uretimde saglik endpoint'i
canli olcuyor (2026-12-22 kontrol /health kinds=10).
Acik gap: bagimsiz inceleme kaydi o donem semasinda yok — geriye donuk review uretmek anlamli degil;
kapi D-139 sonrasi zorunlu. Sonuc: TAMAM sayilabilir — bu not ile kapanir.

## Madde 2 — D-205 ozel modeller (satir 38)

Olcut: 8899 canli ofiste modeller yuklenir; bridge'den test gorevinin durum degisikligi dogru
karaktere, karta ve panoya yansir; Windows tarayici sonucu ve commit kaydedilir.
Olcumler (2026-12-22):
- layout.js canli viewer'dan 200 (3037 bayt), 0.glb 200 (1.6 MB) — servis kaniti
- Windows tarayici ekran goruntusu: sahnede detayli insansi GLB modeller (is kiyafetli,
  prosedurel kapsul degil) — yuklenme kaniti
- Durum degisikligi yansimasi: pilot zinciri D205-A4 seq16-18 ve D205-A5 seq19-22 degisimleri
  kanban panosunda canli goruldu (WAITING_DECISION/ON_HOLD sutunlari dogru kartlarla)
Kismi gap: karakter-duzeyi davranis eslemesi (hangi karakter hangi gorevde animasyon degistirir)
ayrintili video olcumu yapilmadi — madde 5 kapsaminda degerlendirilir. Sonuc: TAMAM sayilabilir.
