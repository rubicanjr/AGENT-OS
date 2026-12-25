# Canli kullanim L2 (kesinti sonrasi devam) — GEN-03 kabul kaydi (2026-12-24)

Operator karari: GEN-03 KABUL (Rubi). Operator denemeyi 16:10 +03 "GEN-03 baslasin" mesajiyla onayladi; kabul kararini 16:36 +03 mesajiyla Devin'e devretti.
Denemeyi ve kabul dugmesini operatorun konsolunda Devin (BUILDER) yuruttu; onay pencerelerini Devin yanitlamadi, operatorun yanitladigi varsayiliyor.
Bagimsiz olcum degildir. Bu kaydin operatorce merge'i kabulu onaylar.
Ortam: operatorun Windows 11 bilgisayari, `AGENT-OS-MAIN`, surum `4a65659f66c7a394484c50c1f1c7ce97f0ac2264` (D-252 dahil), Devin Desktop tarayici sekmesi.
Kaynak kayit: yerel `.d209-pilot/pilot.jsonl` (Git disinda), 37 satir, SHA256 `68f5f50b983dd612d134d7029fb5218a01aa90091469f37718b34327d1b4c4d7`.
Gorev: yalniz okuma, tek gonderim, limit 1 ACU. Saatler UTC.

| Olcut | Kanit | Sonuc |
|---|---|---|
| Calisirken kapanma | 13:18:58 IN_PROGRESS; 13:19:10 uc servis kapandi; 13:20:41 acildi; gunlukte `GEN-03 surduruluyor`, oturum ayni | GECTI |
| Kapaliyken bitme | 13:21:08 yeniden kapandi; gorev 13:25'te bitti; 13:30:06 acildi; 13:30:41 WAITING_DECISION, `operator_review` | GECTI |
| Kapaliyken kayit degismedi | Iki kapali aralikta gunluk SHA256'si ayni (`cdb036e4...`) | GECTI |
| Tek oturum | Gunluk: SCHEDULED 1, IN_PROGRESS 1, farkli oturum 1, claim 1. Saglayici listesi: gonderimden sonra acilan 1 oturum | GECTI |
| Cikti kaybolmadi | Kartta `adet=6 satir=164 py=52`, SHA256 `d9eaa4f0...`; `git show 4a65659:tools/office_pilot_kurtarma.py` ile onceden hesaplanan degerle ayni | GECTI |
| Kapanis | seq 37 DONE, `closed_accepted`, 2026-12-24T13:36:52Z | KABUL |

## Sayim

Eski D205 olcusunde canli kullanim 2/6 (L2, L4) olarak kalir. Bugun kullanilan normal ofis (GEN seridi) icin alti kalem de kismiydi; L2 bu kayitla kabul edildi: 1/6. Iki sayi toplanmaz.

## Acik kalanlar

- Yalniz ofis servisleri kapatildi. Bilgisayarin tamamen kapanmasi, uyku, ag kesintisi ve gonderim cevabinin kaybolmasi (`submission_uncertain`) canli denenmedi.
- Hazirlikta ofis guncellemesi (`git merge --ff-only`) disaridan yarida kesildi: dosyalar ve index yeni surumdeydi, `HEAD` eskide kaldi, iki `.lock` dosyasi kaldi. Index'in hedef surumle ayni oldugu olculdukten sonra kilitler kenara tasindi ve dal `update-ref` ile hedefe alindi; dosya kaybi yok. Guncelleyici bu durumu kendisi onarmiyor.
- Sekme yenilenince konsol eslesmesi dustu; yeni tek kullanimlik biletle baglandi.
- Saglayici API'si `acus_consumed` icin 0.0 dondurdu; gercek tuketim dogrulanmadi.
