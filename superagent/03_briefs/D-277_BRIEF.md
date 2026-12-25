# D-277 — İkinci provanın üç düşük bulgusu: pilot_busy metni, yetki beklemesi, masadan kalkış

## Gerçek Durum (kanıta bağlı)
Taban `bcefc0e` (`d-269-ad-deger`). **[ÖLÇÜLDÜ]** = Linux, gerçek Chrome, sahte sağlayıcı, uydurma değer. Windows ve gerçek sağlayıcı: UNVERIFIED.

## KARAR ID
D-277 · PROVA2 Y-4, Y-5, Y-6.

## ROL
ARCHITECT + BUILDER: Devin. VERIFIER: GitHub Actions. COMMITTER: operatör. Bağımsız inceleme YAPILMADI.

## HEDEF
Ekran, açık kart yüzünden gelen reddi ve yetki hatasındaki beklemeyi açıklasın. Karakter masadan yalnız bir kez kalksın.

## KANIT [ÖLÇÜLDÜ]
| Bulgu | Neden | Dosya:satır (taban) |
|---|---|---|
| Y-4 | Sunucu `pilot_busy` ile metin göndermiyor; konsol `(bos)` yazıyor. Ret, claim ve sağlayıcı çağrısından önce geliyor: POST 1'de kaldı | `office_control.py:371`, `office3d_console.js:229`, `office_pilot.py:791` |
| Y-5 | 401/403 beklemesi 300 sn; ekran süreyi yazmıyor. Anahtar düzeldikten sonraki 60 sn'de 0 okuma | `office_pilot_kurtarma.py:14`, `office_pilot_durum.py:20` |
| Y-6 | Uygulama kare atlamıyor. Kalkış 0,4 sn sürüyor, prova çekimi 2,5 sn'de bir kare alıyordu | `office3d_anim.js:12`, `:95-98` |
| Y-6 eki | Varışta poz geçişi eski pozdan başlıyor: BUILDER girişte boşluğa oturup ikinci kez kalkıyor | `office3d_anim.js:119` |

## TASARIM
1. **Y-4:** `render()` yalnız `pilot_busy` için ve sunucu metni yoksa sabit metin yazar. Metin iki nedeni de kapsar (açık kart, onay sırasında değişen kart), çünkü sunucu ikisini ayırmaz.
2. **Y-5:** metne "Ofis 5 dk arayla yeniden dener; anahtarı değiştirdiyseniz OFIS_KAPAT, sonra OFIS_AC" eklendi. Çalışan servis anahtarı kendi ortamından okur (`office_pilot.py:75`); dışarıda değişen değeri görmez. R12 süreyi `SINIR["yetki"]` değerine bağlar.
3. **Y-6:** kalkış animasyonu değişmedi. Varışta `posePrev = "stand"`: yürüyen karakter ayakta varır, oturacaksa ayaktan oturur.

## DONDURULMUS
Allowlist dışındaki her yol; özellikle `tools/office_control.py`, `tools/office_pilot_kurtarma.py`, `office3d/office3d_layout.js`.

## TRAP LISTESI
T1-T16 (`TRAP_LIST.md`) geçerlidir. T9: mevcut test değişmedi.

## LIMIT + HEDEF
Sınırlar allowlist'tedir. LIMIT SUPERSESSION: `office3d/office3d_console.js` 770->780 (D-276 ile aynı değer; iki yama birlikte 772 satır).

## ARTEFAKT LISTESI
Allowlist'teki `unfrozen` yolları.

## SELF-TEST LISTESI
`scripts/office3d_d277_test.mjs`: B1-B4 ret metni, A1 kalkış 60 ve 10 kare/sn'de görünür ve varışta oturma yok, A2 masaya oturuş, A3 yoldan dönüş.
`tools/test_pilot_durum.py`: R12 bekleme süresi.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: glb_sahnesi]` GLB modelleri depoda yok; ölçüm standart karakterledir. GLB yolunda `office3d_layout.js:207` aynı düzeltmeyi zaten yapıyor; ekranda ölçülmedi.
- `[CAPABILITY_GAP: seyrek_cekim]` 2,5 sn aralıklı çekim kalkışı yine kaçırabilir. Canlı denemede video ya da en çok 0,2 sn aralık gerekir.
- `[CAPABILITY_GAP: solma]` Durum değişince BUILDER ilk kalkış karesinde griye döner (opaklık 0,45). Kalkış görünür ama soluk; tasarım değişmedi.
- `[CAPABILITY_GAP: mesgul_nedeni]` Ekran hangi kartın engellediğini yazmaz.

## REDDEDILENLER
- Kalkışı uzatmak: atlanan kare yok; görsel davranışı kanıtsız değiştirirdi.
- `office_control.py`'ye metin eklemek: istenmedi, konsolda tek satır yetiyor.
- 401/403 beklemesini kısaltmak: bilinçli tasarım (D-252); istek sayısını artırır.

## CIKTI
Yama ve `D-277_REPORT.md`. Push, PR ve canlı deneme YAPILMADI.
