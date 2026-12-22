# D-232 RAPOR — push-tetikli uzun-poll bulut toplayici

## Degisen dosyalar (satir, sha256[:16])
- tools/office_pilot_cloud.py — 68, 28b004ae28ac2ff6 (dongu modu: INTERVAL/BUDGET env, tur-basi locked() yeniden)
- tools/test_office_pilot.py — 817, af2e67bcd570c7d9 (2 yeni test: bekle-verify, butce-asimi terminal yazmaz)
- .github/workflows/pilot_collect.yml — 33, 5e29e51657cbb37c (push tetigi pilot-state, saatlik watchdog cron, timeout 45dk, event-aware if)
- scripts/office_verifier_d232.ps1 — 113, ae18402862282370 (d139 bayt-kopyasi, id degisimi)
- superagent/03_briefs/D-232_BRIEF.md — 34, c2a86397dba31791
- superagent/03_briefs/D-232_allowlist.json — 21, 50b4694a1752e4e1

## Olcumler
- Self-test: 37/37 OK — yerel olcum (agent-VM); CI yesil kaniti PR run'inda, bu rapora baglanmadi: UNVERIFIED.
- Dongu testi 1: ilk tur running/working, ikinci tur waiting_for_user+gecerli cikti -> verified yazildi (zincirde WAITING_DECISION verified). Olculdu.
- Dongu testi 2: hep non-terminal -> butce (2sn) dolunca cikis 0, terminal yazim YOK (remote journal bayt-esit). Olculdu.
- Cron saatlik watchdog'a indirildi: "17 * * * *" — dakika-capi 0 USD (public repo).
- Butce 2400sn < timeout 45dk — tek tur iceri/disa uyumlu.

## Limitler
Tum dosyalar limit icinde (max_lines 400 asim yok).

## Ek olcum (kapanis)
- verify.yml tetikleyici olcumu: yalniz pull_request+push (verify.yml:8-10) — "verify/promote zinciri
  dispatch ile tetiklenemez" beyani VERIFIED (tur-5 O-2 UNVERIFIED notu kapatildi).

## TRAP
T1 (olcum once: cron cadence olcumu brief'te kayitli) uyuldu; T6 (kendi PASS'imi ilan etmedim — CI bekleniyor); test gevsetilmedi.

## Gap'ler
- dispatch+zincir ancak merge sonrasi ilk gercek submission'da dogrulanabilir: [CAPABILITY_GAP: dispatch_zincir_canli_dogrulama_merge_sonrasi]
- tur-2 review kabul beyanlari (operator karari: cozum maliyeti kazancin uzerinde, gap olarak not edildi):
  [CAPABILITY_GAP: frozen_listesi_gate_olmuyor] — ci_gate yalniz unfrozen okur; frozen->unfrozen gecisi mekanik denetimsiz (tur-2 O-1)
  [CAPABILITY_GAP: global_boyut_tavani_yok] — max_files/max_lines hicbir kapi tarafindan olculmuyor; per-file limits verifier'da (tur-2 O-2)
  [CAPABILITY_GAP: actions_write_token_in_step_env] — chain dispatch icin GH_TOKEN adim env'inde; ephemeral run-token, contents:write zaten mevcut (tur-2 O-3)
  [CAPABILITY_GAP: skipped_run_yesil_gorunur] — master disi ref'le elle dispatch skip+yesil (tur-2 D-3)
- zincir derinlik siniri CHAIN_MAX=6 (~4sa), butce tavani 2400sn timeout iliskisiyle olculu (tur-2 O-4/O-5 kapatildi)
- commit/verify/denetim yapilmadi — CI yesil kaniti bekleniyor.
