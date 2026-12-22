# Madde 7 kabul kaydi — bilgisayardan bagimsiz calisma (D-209 harness + D-227/228/229/230 bulut zinciri)

Tarih: 2026-12-22 · operator karari: KABUL (asagidaki olcumlerle)

## Roadmap olcutleri (satir 43) — tek tek olcum

| Olcut | Kanit | Sonuc |
|---|---|---|
| Bilgisayar kapaliyken calisma | D205-A4: builder 2026-12-21 18:48-18:54Z arasi operatorun bilgisayari KAPALIYKEN bulutta uretti; seq 18 VERIFIER/WAITING_DECISION verified 14/14, ts 2026-12-22T04:52:35Z — zincir yazimi D-230'lu bulut toplayicidan, hicbir manuel mudahale yok | VAR (T1) |
| Kalici kuyruk | pilot journal append-only git dalinda (pilot-state); bilgisayar kapaliyken zincir bulutta ilerledi | VAR |
| Kesinti sonrasi devam | Windows kapandi-acildi; zincir bulutta surdu, verified yazimi merge+dispatch ile tamamlandi; sync pull yerel journal'i seq 18'e ilerletti | VAR |
| Acil durdurma | D205-A5: builder oturumu (f67884faa915) operator mudahalesiyle kesildi; bulut toplayici seq 21 ON_HOLD/builder_stopped yazdi — fail-closed (kesilen builder asla verified olmaz) | VAR (T4) |
| Tekrar siniri | unittest kanitli: test_sync_push_error_rollback (push hatasinda yerel satir geri alinir — fail-closed). Canli tetikleme yapay bozuculuk gerektirdiginden uretimde olculmedi | KISMI (unittest) |
| Geri alma | unittest kanitli + sync pull divergent fail-closed (test_sync_pull_diverged_failclosed). Canli olcum yok | KISMI (unittest) |
| Ek harcama 0 USD | D205-A4: 0.0 ACU olcumlu; D205-A5: 0.0 ACU; GitHub Actions public repoda ucretsiz | VAR |

## Kapatma toreni (ilk canli sinama)

seq 22 COMMITTER: D205-A5 closed_terminated — cift-asamali onay, receipt yazimi,
zincir satiri ve buluta senkron uretimde dogrulandi.

## Gece bulgulari — production kanitli duzeltmeler

D-230 (PR #85): (1) shallow-checkout scan cakilmasi — gece dogal cron'lar 22:54Z ve 03:42Z
tam bu cakilmayla FAILURE oldu (production kaniti); (2) oturum bitince dakikalar icinde
suspended/inactivity'ye dusme — evaluate'in kacirdigi pencere. Ikisi de duzeltildi ve
merge sonrasi ilk dispatch verified yazimini uretti.

## Acik gap'ler

- [CAPABILITY_GAP: cron_cadence] — dogal cron 9 saatte 2 kez ateslendi (10dk yerine ~5sa);
  ilerleme garantisi icin manual dispatch ya da event-driven tasarim (builder-push tetikli) gerekir. Tasarim notu hazir.
- T3/T5 canli olcumleri yok (unittest kanitli); operator isterse ayri test pilotuyla olculebilir.
- Journal hash 16-hex kesiti (D-117 semasi): guclendirme ayri hijyen karari.
- Master'da "require PR" korumasi yok: [CAPABILITY_GAP: branch_protection_yok] — aktivasyon onerisi bekliyor.
