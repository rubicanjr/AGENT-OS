# D-230 RAPOR — bulut toplayici gece bulgulari

## Degisen dosyalar (satir, sha256[:16])
- .github/workflows/pilot_collect.yml — 30 satir, 15baca276f22f003 (fetch-depth: 0, +1 satir)
- tools/office_pilot.py — 453, 6e01e758f116dc1a (evaluate() suspended dali, +8 satir)
- tools/test_office_pilot.py — 759, 6ffc2e709e74ec55 (3 yeni test)
- scripts/office_verifier_d230.ps1 — 113, cccc5c7c06132e0b (d139 bayt-kopyasi, id degisimi)
- superagent/03_briefs/D-230_BRIEF.md — 44, ed3cf4e4f33cdb49
- superagent/03_briefs/D-230_allowlist.json — 37, 776fa26d1382c53d

## Olcumler
- Reproduce: depth-1 clone'da eski kod `CalledProcessError 128` (git cat-file source_sha) — traceback kayitli.
- Full-depth clone'da scan OK: 5 kart, aktif D205-A4.
- Self-test: 35/35 OK (yeni: suspended-valid->verified, suspended-no-output->builder_stopped, forged x2->verified-degil, suspended-error->builder_stopped). CI run URL'i merge oncesi PR'da.
- Gercek uretim olcumu: builder oturumu 84893db5 6 dk'da tamamladi, structured_output 14/14,
  blobs_match True, verdict verified — offline dogrulama (zincire yazilmadi; yazim bulut toplayicinindir).
  UNVERIFIED: dis oturum verisi repoda degil; dogrulama agent-VM kopyasinda kosuldu, CI baglantisi yok.

## Limitler
Tum dosyalar limit icinde (pay birakildi).

## TRAP
T1 (olcum once) uyuldu; T6 (kendi PASS'imi ilan etmedim — CI bekleniyor); test gevsetilmedi.

## Gap'ler
- Workflow fix yalniz merge sonrasi ilk gercek collect run'da dogrulanabilir: [CAPABILITY_GAP: gha_collect_canli_dogrulama_merge_sonrasi]
- Cron dogal cadence'i hic olculmedi (sifir ateslenme — ayri bulgu, bu kararin kapsami disinda).
- commit/verify/denetim yapilmadi — CI yesil kaniti bekleniyor.
