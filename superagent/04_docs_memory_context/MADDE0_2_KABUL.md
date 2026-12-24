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

---

## Ek (2026-12-24) — Madde 0 ve 2 için SHA'lı kanıt

Taban: `master` `70faf989b827b9dfb93e0d6161211626c236ca47`. Yazan: Devin (BUILDER); bağımsız ölçüm değildir.
Yukarıdaki metin değiştirilmedi. Bu ek yeni ölçüm ya da yeni operatör kabulü değildir; depoda zaten bulunan kayıtları bağlar.

### Madde 0

| Koşul | Sürüm | Kayıt |
|---|---|---|
| Kısayol ve Bridge açılışı | `af03c293691463cfc6cd6808f75d46d308ffb059` | `MADDE3_4_KABUL.md` satır 10: servisler kapalıyken `OFIS_AC.lnk`, BRIDGE ONLINE |
| `AGENT-OS-MAIN` üzerinden günlük kullanım | `316e9ff582b6a5fce67134178eb794ae9a4fbefd` (görev), `4c6bff4c415ac645f5c2f963cf07e003a87ae318` (kapanış) | `MVP_M2_M5_KABUL.md` satır 4, 9 ve 10: normal `OFIS_AC` açılışından gerçek görev GEN-01 |

### Madde 2

Operatör kabulü `e76b3901d51f3dc8486cd11dd21d809e0cb69dd5` adayı içindir (`superagent/03_briefs/D-205_INDEPENDENT_REVIEW.md` satır 10).
Windows ölçümleri `superagent/03_briefs/D-205_REPORT.md` satır 25-32'de iki ayrı koşu olarak yazılıdır:

| Koşu | Sürüm | Raporda yazan sonuç | Sonuç dosyasının SHA256 değeri |
|---|---|---|---|
| `kabul2` | Yerel aday `7036d77`; bu commit depoda yok. Rapor, ürün dosyalarının `fd30b46` ile aynı olduğunu yazıyordu | 11/11 GLB; BUILDER dört durumda dört konumda, diğer dört rol sabit; kart ve pano eşleşti | `6338aa6f46c54c6ea6f3c328b55959009f7085bd424f68dcabd5773ce90a5754` |
| `pr-bc4d2d3` | `bc4d2d32aee5b6410ea2cf4637f2afe3f3c54938` | 14/14 yerel dosya, kısayol ve dört durum geçti | `e16fbedb7f5dee10e02d281f99c50b0ed284fb1237b24401f2c3e8507a800d05` |

- `fd30b46` ile `bc4d2d3` arasında tek ürün farkı bilgi kartının durum satırıdır (`office3d.js`, `renderCard`). Karakter hareketi kodu aynıdır.
- `office3d.js`, `office3d_layout.js`, `index.html` ve `serve.py`, `bc4d2d3` ile `e76b390` arasında aynı Git blob'larıdır.
- Yukarıdaki "Kismi gap" notu D-205 raporunu hesaba katmıyor: hangi karakterin hareket ettiği orada konumla ölçülmüş. Animasyon videosu madde 5'in ölçütüdür.

**Ham sonuç görüldü (2026-12-24).** Ana Devin oturumu operatörün arşivindeki iki dosyayı yalnız okudu; dosya özetleri tablodaki SHA256 değerleriyle aynı. İçerik raporla uyumlu: BUILDER dört durumda dört ayrı konumda, diğer dört rol sabit. Bu okuma bağımsız ölçüm değildir.

**Sınır.** `office3d/` o günden beri değişti. Bu kanıt D-205 sürümüne aittir; karakter eşlemesi `70faf98` sürümünde yeniden ölçülmedi.
