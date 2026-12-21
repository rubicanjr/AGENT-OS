# D-227 BRIEF — bulut toplayici: pilot journal git tasimasi + GHA cron collect

Karar: madde 7 (bilgisayardan bagimsiz calisma) ilk dilimi. Operator onayi: 2026-12-21, fizibilite
analizi C+D hibrit secildi (MADDE7_FIZIBILITE.md). FULL_SECURE — PAT/egress/subprocess yuzeyi.

## Olcum (mevcut durum)

- office_pilot.py 418 satir: submit() kart acar, collect() kontrol servisinde thread olarak 120x5sn poll eder.
- Journal yerel dosya `.d209-pilot/pilot.jsonl`; scan() tum zinciri dogrular (seq, sha16, transition, claim).
- Bilgisayar kapaliysa collect() calismaz — state machine durur. Builder bulutta calismaya devam eder.
- GitHub public repo: Actions dakikasi ucretsiz/sinirsiz. Cron best-effort (gecikme olabilir).

## Tasarim

1. **tools/office_pilot_sync.py (yeni, <=230):** git tasima katmani. `git fetch/push` ile
   `pilot-state` dalinda journal yansisi. pull: fetch + show origin/pilot-state:pilot.jsonl.
   push: commit yalniz pilot.jsonl, retry maks 3 (remote cek + commit yeniden kur; rebase YOK). Subprocess: sabit argv,
   shell yok, timeout 20sn, cwd=ROOT. Ortam degiskeni yoksa no-op (geriye uyumlu).
2. **office_pilot.py degisiklik (<=+40):** append_card sonrasi sync_push(), locked() girisinde
   sync_pull() — AGENT_OS_PILOT_SYNC=1 ise. AGENT_OS_PILOT_SYNC=1 iken submit() yerel
   collect thread'i BASLATMAZ (bulut ilerletir, yazici cakismasi olmaz; tek bayrak).
3. **tools/office_pilot_cloud.py (yeni, <=150):** tek gecis toplayici. pull; scan; her
   IN_PROGRESS kart icin BIR poll (dongu yok — cron tekrarlar); degisim varsa record + push;
   cik. Hic aktif kart yoksa saniyede cik (maliyet ~0). Tum hata yollari mevcut verdict
   sozlugune (builder_stopped/result_unavailable) ya da sessiz cikisa (sonraki cron duzeltir).
4. **.github/workflows/pilot_collect.yml (yeni, <=60):** trigger YALNIZ schedule (cron */10)
   + workflow_dispatch. pull_request/push tetikleyicisi YOK. permissions: contents:write.
   concurrency: pilot-collect (overlap yok). secrets: DEVIN_API_KEY, DEVIN_ORG_ID,
   AGENT_OS_PILOT_QUOTA_ONLY env'e; hicbiri loglanmaz.
5. **test_office_pilot.py (<=+60):** sync no-op geriye uyum + cloud tek-gecis testleri
   (mock fetch: waiting_for_user+output -> verified; degisim yok -> journal degismez).

## Tehdit listesi (FULL_SECURE)

- T1 secret sizintisi: workflow pull_request'te tetiklenmez; script env'i asla printlemez;
  hata mesajlari token icermez (api() zaten boyle). Olcum: workflow yaml'da trigger listesi.
- T2 GITHUB_TOKEN yetki: permissions yalniz contents:write; push yalniz pilot-state dalina.
  master'a push YOK (refspec sabit). Olcum: yaml permissions + sync push refspec regex.
- T3 supply chain: checkout@v4 pin'li degil — actions/*@v4 major-pin kabul (repo mevcut
  verify.yml ile ayni pratik). Kendi kodumuz disinda adim yok; pip/npm YOK (stdlib only).
- T4 journal manipulasyonu: scan() zincir dogrulamasi degismez — bozuk journal fail-closed
  (toplayici cikis yazar, sonraki cron tekrar dener; journal duzelmezse islem durur = dogru).
- T5 yazici cakismasi: yerel kontrol SYNC=1 iken collect thread'i yok; submit
  senkron yazarlari (SCHEDULED/IN_PROGRESS) ve bulut ilerleme yazarlari ayni dosyaya git
  uzerinden sirayla yazar; push reddi retry ile cozulur. scan() deterministik — yarismali
  interleaving bile gecerli zincir uretir ya da push reddedilir.
- T6 kullanici makinesi: sync yerelde de aktif olabilir (kontrol submit'i push eder) — sabit
  argv git, shell yok, repo ici cwd, kullanici dosyasina dokunma yok.

## On-inceleme (FULL_SECURE, deepseek) bulgulari ve cozumleri — tasarim buna gore GUNCELLENDI

- Y1 (workflow_dispatch secret sizintisi): cozum = GitHub environment `pilot` + deployment
  branch kisiti yalniz master. Secret'lar repo degil environment'ta; baska dalda dispatch
  secret alamaz. Workflow `environment: pilot` kullanir.
- Y2 (GITHUB_TOKEN master push): master branch protection olcumu zorunlu — 'require PR'
  yoksa operator acar (ayar adimi rapora yazilir). Sync push refspec zaten sabit pilot-state.
- Y3 (journal sahteleme): scan() tutarlilik olcer, koken dogrulayamaz — kabul edilen sinir.
  Azaltici: uretim API capraz dogrulamasi verified icin zorunlu (blob-pinning); repo write
  yetkisi yalniz operator; bulut yazimlari Actions run log ile denetlenebilir. Kalan risk
  beyan edilir, sertlestirme ayri karar.
- Y4 (eszamanli append cakismasi): TASARIM DEGISIKLIGI — git merge/rebase YOK. Push reddinde
  local commit TAMAMEN atilir, remote cekilir, scan yeniden kosulur, olay yeni durumda
  yeniden-hesaplanir (deterministik) ya da gereksizlesir. Cakisma imkansiz: hic merge yok.
- Y5 (unpushed kayit kaybi): append+push TEK kilitli kritik bolgede; push nihai basarisizsa
  yerel dosya remote durumuna dondurulur ve islem fail-closed duser. Push'lanmamis yerel
  olay hic var olmaz — pull hicbir yerel kaydi ezemez.

## Kabul testleri

- self-test: mevcut pilot testleri degismeden PASS (sync kapali geriye uyum) + yeni cloud testleri.
- CI uc job yesil; gate: office_pilot korunan yol — bagimsiz review kaydi zorunlu.
- Kabul pilotu (ayri operasyon, bu PR'dan sonra): kart ac -> bilgisayar kapali -> cron ilerletir
  -> journal'da verified. Bu PR yalniz mekanizmayi kurar; madde 7 kabulu ayri olcumdur.

## Sinirlar

- Konsol okuma senkronu YOK (D-228 adayi). Journal public gorunur — operator karari (secret'siz icerik).
- Retry siniri/acil durdurma/geri alma bu PR'da mekanizma olarak degil, kabul pilotu sirasinda olculur.
- Degisen dosyalar: 2 yeni modul + 1 workflow + office_pilot kucuk degisiklik + test.

TRAP: T1-T16 gozden gecti — test gevsetme yok, yeni paket yok, hubris yok: cron best-effort
biliniyor, kabul pilotu gercek olcumle ayrica kanitlanacak.
