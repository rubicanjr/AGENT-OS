# D-232 — bulut toplayici push-tetikli uzun-poll dongusu (cron_cadence gap kapanisi)

## Baglam
Olcum (2026-12-21/22 gece): 10dk cron 9 saatte yalniz 2 kez ateslendi (22:54Z, 03:42Z) — GitHub
schedule dakika-olcekli cadence icin guvenilmez [CAPABILITY_GAP: cron_cadence]. Zincir ilerlemesi
submission'dan sonra saatlerce bekleyebilir. Operator karari 2026-12-22: push-tetikli uzun-poll
tasarimi uygulanacak (builder-push alternatifi reddedildi — builder audit zincirine yazmaz).

## Tasarim (revize — tur-1 review sonrasi)
1. Tetikleme: workflow_dispatch. (a) Windows tarafi: sync.push() basarili her push sonrasi best-effort
   `gh workflow run pilot_collect.yml --ref master` (Popen, beklenmez, hata sessiz — watchdog taban).
   (b) Bulut zinciri: butce dolup hala aktif kart varsa ve son tur temizse cloud chain() ayni dispatch'i
   GITHUB_TOKEN ile atesler. workflow_dispatch tanimi HER ZAMAN master'dan alinir — pilot-state agaci
   yurutme uzerinde hicbir etkiye sahip degil. GHA icinde sync dispatch KAPALI (kendini besleyen kuyruk yok).
   ILK TASARIM VE NEDEN TERK EDILDIGI: `on: push` branches=[pilot-state] — review Y-1/O-4:
   (i) push event'inde workflow DOSYASI itilen ref'in agacindan alinir — pilot-state'e yazabilen aktor
   gate/review/secret korumasini bypass ederek keyfi workflow kosturabilirdi; (ii) sync mktree tek-dosya
   agac urettigi icin pilot-state'te workflow dosyasi zaten YOK — tetikleyici hic ateslenemezdi.
2. office_pilot_cloud.py dongu modu: aktif IN_PROGRESS/pending kart kaldikca PILOT_COLLECT_INTERVAL
   (varsayilan 60sn) bekleyip yeniden tarar; PILOT_COLLECT_BUDGET (varsayilan 2400sn) dolunca sessiz cikar
   (devamlilik sonraki tetikten; watchdog cron saatlik). Her turda locked() yeniden — sync pull
   yeni submission'lari/kapanislari dogal olarak yakalar. Hata semantigi: cikarken son turda
   degerlendirme hatasi varsa acik FAIL (3), yoksa sessiz yesil — mevcut N-1 kurali korunur.
3. `if` kosulu degismedi (master). timeout-minutes 45 (butce 40dk + pay). Cron saatlik watchdog'a iner.
   permissions'a actions:write eklendi (zincir dispatch'i; token zaten run-ici ephemeral).
4. concurrency grup ayni (cancel-in-progress: false) — yazma yarisi yok.

## Kabul testleri
- test: ilk tur running/working (terminal degil), ikinci tur waiting_for_user+gecerli cikti ->
  dongu ikinci turda verified yazar (interval/butce env ile kisaltilmis).
- test: hep non-terminal -> butce dolunca cikis, terminal yazim YOK, sonuc yesil.
- test: mevcut tek-gecis davranislari (35 test) aynen yesil.
- test: kalici hata -> exit 3 (son-tur semantigi); gecici hata sonra temiz -> yesil.
- test: env gecersiz/sinir disi -> exit 2. chain/dispatch best-effort (GHA degilse cagrilmaz).
- workflow_pin_check statik kontrolu yesil.

## Riskler
- Dakika-capi ucretsiz Actions dakikasi: public repo 0 USD (olculu).
- Windows gh auth'suz ise dispatch sessiz duser — saatlik watchdog taban garanti (kabul edildi).
- Zincir + watchdog disinda tetik yok; submission ile dispatch arasi birkac saniye.
- Beyan: pilot-state dalinin korunan yol listesinde olmamasi ayri gap olarak not edildi (dal icerigi
  makine-uretimi tek dosya; yurutme uzerinde etkisi yok — dispatch modeli bu yuzeyi kapadi).
- actions:write yetki genislemesi GEREKCE: chain dispatch'i kosan kod DEVIN secret'lariyla ayni adimdadir.
  Ayri job'a bolme alternatifi olculdu; blast radius sinirli (dispatch'lenebilir tek workflow pilot_collect'in
  kendisi — verify/promote zinciri dispatch ile tetiklenemez, tur-3 O-3 teyidi) ve token run-ici ephemeral
  oldugundan operator kabuluyle job-seviyede kaldi: [CAPABILITY_GAP: actions_write_token_in_step_env].
- halef dispatch blokeli+gorunur (run timeout=30, hata stderr) — sessiz zincir kopmasi yok; basarisizlikta
  watchdog cron devralir (tur-3 O-2 kapatildi).
- actions:write GENISLETILMIS beyan (tur-4 O-2): izin dispatch'in yani sira run iptali/rerun/log-silme de verir;
  verify/gate kanit butunlugu teorik yuzey. Operator kabulu: token run-ici ephemeral, adim kodu review'lu ve
  dar kapsamli; ayri job'a bolme maliyeti kazancin uzerinde. [CAPABILITY_GAP: actions_write_token_in_step_env]
- zincir sonlanim analizi (tur-4 O-3): saatlik cron depth'i sifirlar, cap tek basina mutlak sinir degil —
  ancak evaluate() her non-active oturum durumunu terminal yazar, builder oturumlari max_acu_limit ile sinirli
  oldugundan kart IN_PROGRESS'te sinirsiz KALAMAZ; zincir pratikte kart omruyle sinirlidir. Public repo = 0 USD
  (olculu). Kalan: takili-karta kesintisiz kapsama maliyeti operatorce kabul edildi.

## Durma kosulu
Yuksek review bulgusu; evaluate/record akisinda davranis degisikligi gereksinimi (kapsam disi).
