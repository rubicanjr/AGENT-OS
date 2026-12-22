# D-232 — bulut toplayici push-tetikli uzun-poll dongusu (cron_cadence gap kapanisi)

## Baglam
Olcum (2026-12-21/22 gece): 10dk cron 9 saatte yalniz 2 kez ateslendi (22:54Z, 03:42Z) — GitHub
schedule dakika-olcekli cadence icin guvenilmez [CAPABILITY_GAP: cron_cadence]. Zincir ilerlemesi
submission'dan sonra saatlerce bekleyebilir. Operator karari 2026-12-22: push-tetikli uzun-poll
tasarimi uygulanacak (builder-push alternatifi reddedildi — builder audit zincirine yazmaz).

## Tasarim
1. Workflow tetikleyici ekle: `on: push` branches=[pilot-state]. Submission sync-push'u collect'i
   aninda baslatir. Toplayicinin kendi yazma push'u da tetikler — hizli-cikis (aktif kart yok)
   birkac saniye, sonsuz dongu yok (yeni yazim olmazsa zincir uzamaz).
2. office_pilot_cloud.py dongu modu: aktif IN_PROGRESS/pending kart kaldikca PILOT_COLLECT_INTERVAL
   (varsayilan 60sn) bekleyip yeniden tarar; PILOT_COLLECT_BUDGET (varsayilan 2400sn) dolunca sessiz cikar
   (devamlilik sonraki tetikten; watchdog cron saatlik). Her turda locked() yeniden — sync pull
   yeni submission'lari/kapanislari dogal olarak yakalar. Hata semantigi: cikarken son turda
   degerlendirme hatasi varsa acik FAIL (3), yoksa sessiz yesil — mevcut N-1 kurali korunur.
3. `if` kosulu: push event'i pilot-state'ten ise kosar, diger event'lerde master sarti aynen.
   timeout-minutes 45 (butce 40dk + pay). Cron saatlik watchdog'a iner.
4. concurrency grup ayni (cancel-in-progress: false) — yazma yarisi yok.

## Kabul testleri
- test: ilk tur running/working (terminal degil), ikinci tur waiting_for_user+gecerli cikti ->
  dongu ikinci turda verified yazar (interval/butce env ile kisaltilmis).
- test: hep non-terminal -> butce dolunca cikis, terminal yazim YOK, sonuc yesil.
- test: mevcut tek-gecis davranislari (35 test) aynen yesil.
- workflow_pin_check statik kontrolu yesil; if-kosul degisikligi CI'da dogrulanir.

## Riskler
- Dakika-capi ucretsiz Actions dakikasi: public repo 0 USD (olculu).
- Uzun job boyunca yeni push'lar queued bekler (cancel-in-progress false); hizli-cikis maliyeti ihmal.

## Durma kosulu
Yuksek review bulgusu; evaluate/record akisinda davranis degisikligi gereksinimi (kapsam disi).
