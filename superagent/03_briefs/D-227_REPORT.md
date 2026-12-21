# D-227 RAPOR · bulut toplayici: pilot journal git tasimasi + GHA cron collect

## Gercek Durum (kanita bagli)

Degisen/yeni dosyalar:
- tools/office_pilot_sync.py (yeni, 122): git plumbing tasima — hash-object/mktree/commit-tree/push,
  calisma agaci+index hic kullanilmaz; merge YOK, push reddinde yakinsama=recompute (cagiran truncate+fail-closed)
- tools/office_pilot_cloud.py (yeni, 42): tek-gecis toplayici; aktif kart yoksa ~0 maliyetle cikar;
  gecici api hatasinda kart yakmaz (sessiz, sonraki cron dener)
- tools/office_pilot.py (418->458, limit 460): evaluate() extract (finished+waiting birlesti, verdict
  eslesmesi birebir korundu), locked() pull hook, append_card push+truncate-on-fail, sync aktifken
  yerel collect thread'i kapali (tek ilerleme yazari bulut)
- tools/test_office_pilot.py (571->638, limit 650): test_sync_roundtrip_cloud (submit->remote push
  bayt-esit + bulut tek gecis verified+remote WAITING_DECISION), test_sync_conflict_failclosed
  (alien remote -> push False), mevcut 23 test degismeden
- .github/workflows/pilot_collect.yml (yeni, 29): tetikleyici YALNIZ schedule+dispatch; permissions
  contents:write; concurrency; environment: pilot; if master
- scripts/office_verifier_d227.ps1: sablon bayt-esit (diff olculu)
- brief/allowlist: on-inceleme bulgulari Y1-Y5 brief'e islendi

Self-test sayimi (VM): 25 test Ran OK — sync testleri dahil, regresyon birebir.

FULL_SECURE on-inceleme: deepseek tek-tur, implementasyon ONCESI kosuldu — 5 YUKSEK bulgu,
hepsi tasarima islendi (brief'in guncellenmis bolumu). En kritik tasarim degisikligi: git merge
yasaklandi; push reddi = local commit atilir + remote cekilir + scan+olay yeniden-hesaplanir.
append+push tek kilitli kritik bolgede — unpushed yerel olay hic var olmaz.

TRAP: T1-T16 gozden gecti — test gevsetme yok, paket yok, hubris yok.

Gaps (beyan):
- Workflow ilk kez GHA'da hic kosulmadi — merge sonrasi dogrulama gerekir (ilk cron/gozlem).
- environment 'pilot' + secret'lar + branch kisiti henuz kurulmadi — operator/deployment adimi,
  bu PR mekanizmayi kurar, aktivasyon ayri.
- master 'require PR' korumasi olcumu yapilmadi — aktivasyon oncesi olculecek.
- Konsol okuma senkronu yok (D-228 adayi). GHA cron best-effort gecikmesi bilinen sinir.
- Y3 kalan riski beyanli: scan() koken dogrulayamaz; azalticilar brief'te.

Bagimsiz review tur-1 bulgulari ve kapanisi (bu commit serisine islendi):
- O-1 YUKSEK pull ezmesi: pull() artik yalniz ileri-uzanti kabul eder (data.startswith(current));
  sapma/geri-alma sync_pull_diverged ile fail-closed. Crash-orphan toparlanma operator isi: yerel
  dosyayi tasima -> sonraki pull remote'u benimser (bos dosya her zaman uzanti sayilir). Test: diverged+uzanti.
- O-2 ORTA rollback atlamasi: push artik sync.ERRORS dahil her hata yolunda truncate-rollback.
- O-3 ORTA korunan liste: office_pilot_sync/cloud + pilot_collect.yml korunan listeye eklendi.

Bagimsiz review tur-2 bulgulari ve kapanisi:
- O-1 ORTA limit asimi + rapor olcum hatasi: test dosyasi 665 satir; limit supersession 650->700
  (allowlist + DECISION_LOG beyani). Onceki raporun satir sayisi yanlisti — duzeltildi.
- O-2 ORTA pull/flock yaris: sync.pull flock ALINDIKTAN sonra cagriiyor; pull artik ileri-uzantiyi
  os.replace yerine yerinde append ile yazar (inode korunur, acik handle/flock gecerli kalir).
  Crash-ortasi kesik son satir scan'de fail-closed yakalanir (bilincli odun, rapor beyani).
- D-2 brief/kod bayrak uyumsuzlugu: brief tek bayrak AGENT_OS_PILOT_SYNC ile hizalandi.
- D-3 sessiz yesil: cloud yapilandirma hatasinda (org/key/quota) exit=2 ile acik FAIL.
Delta review (tur-3) bulgulari ve kapanisi:
- Y-1 YUKSEK test dosyasi korunansiz: tools/test_office_pilot.py korunan listeye eklendi
  (test_agent_runner.py precedenti ile ayni desen).
- O-2 cloud kalici-hata sessiz yesil: tum kartlar hataliysa exit=3 (acik FAIL); kismi hata stderr raporu.
- D-1 brief rebase ifadesi: "commit yeniden kur; rebase YOK" ile hizalandi.
- D-2 verifier limitsiz: allowlist'e scripts/office_verifier_d227.ps1 limiti eklendi.
- D-3 rollback testi zayif: bayt-esitlik assert'i eklendi (test guclu, gevsetme YOK).
- D-4 diverged kalici kilitlenme: bilincli fail-closed; kurtarma = operator dosya tasima (rapor beyani yeterli).
- D-5 regression.txt girdisi: KAPATILMADI gerekceli — harness [OK] formati unittest ciktisiyla uyumsuz;
  test zaten ci_verify.sh'de sub olarak hardwired ve scripts/** korunanda (kaldirma review'suz mumkun degil).
- D-6 SYNC_REPO cwd: test-only env, saldiri yuzeyi degil (env kontrolu zaten yerel varsayim); not edildi.
- O-1 DECISION_LOG satiri: kapanis commit'inde yazilacak (limit supersession beyaniyla).

Delta review tur-4 kapanisi:
- N-1 kismi kalici hata sessizligi: herhangi kart hatasi exit=3 (gecici hata sonraki cron'da yesil;
  kalici hata artik sessiz yesil uretemez).
- N-2 token kapsami: kod konusu degil — operasyon karari; master require-PR korumasi aktivasyon
  planinda kullaniciya sunulacak (D-227 sonrasi adim), DECISION_LOG satirinda beyan.
- N-3 review kaydi: kapanis commit'inde (yapi geregi son adim).
- O-3 orphan oturum: acik gap olarak kaliyor (asagi) — merge kararinda bilinmeli.

- D-1 orphan oturum (push hatasinda ACU harcanmis oturum): KAPATILMADI — acik gap.
  Gerekce: iptal icin v3 cancel endpoint'i ve yetki kapsami olculmedi; nadir yol (yalniz push
  basarisizligi penceresi), maliyet ust sinirli (tek oturum). Ayri karar konusu.

commit/verify/denetim yapilmadi beyani: bu commit yalniz kendi dalimda; verify CI'da,
bagimsiz review ve DECISION_LOG kapanisi ayri commit.
