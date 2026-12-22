# D-236 RAPOR — gate sertlestirme

## Degisen dosyalar
- scripts/office_verifier_d*.ps1: 66 mevcut kopyanin filo-genic yeniden uretimi (yeni sablondan,
  round-trip 66/66 dogrulandi) — verifier_copy_check filo capinda bayt-esitlik zorluyor, sablon
  degisimi zorunlu olarak filo yenilemesi demek
- scripts/ci_gate.py (901 -> 914 satir): tests-in-regression kurali + 2 negatif test (G69/G70)
- scripts/office_verifier_d139.ps1 (113 -> 117 satir): bos-cikti fail-closed
- superagent/03_briefs/D-236_PRE_REVIEW.md: FULL_SECURE artefakti (kosuldu — Y-1/O-1/O-2/O-3 bulgulari revizyona islendi)

## Self-test sayimlari (yerel, CI olcer)
- ci_gate --self-test: 90/90 PASS (88 -> 90, yeni negatif testler)

## FULL_SECURE disposisyonlari
- Y-1 (yapisal kor nokta: verifier scripts/ testi kosamaz): dogru teshis; ci_gate --self-test zaten
  ci_verify.sh:37'de her PR'da kosuyor — kural davranislari orada olculuyor. PR-kontrollu-test sinifi
  tum sistemde ayni; telafi bagimsiz review + operator merge (beyanli gap)
- O-1: ayri harness dosyasi yok — negatif testler gomulu harness'a yazildi (artifact listesi duzeltildi)
- O-2: ozel adlar (cors_H18_H23, journal_sha_unchanged) kuraldan acik istisna — G70 ile olculuyor
- O-3: sablon-pin muafiyeti tasarimdan cikti — pin zaten mevcuttu (ci_gate.py:457-459 olcumu),
  degisen sablon turevleri protected-path sayilip review'a duser; kapi deligi yok

## Olcum duzeltmesi
sablon-pini mekanizmasi ZATEN VAR imis (D-235 r5/r6 review'lari ve brief'in ilk surumu kacirmisti) —
D-236 yalniz tests-in-regression + bos-cikti maddelerine daraldi.

## Gap'ler
- [GAP: harness_json_runner] — test sayiminin beyan-vs-olcum derin cozumu, D-237 adayi
- [GAP: pr_kontrollu_test_sinifi] — self-test'ler PR kodundan kosar; telafi review+merge disiplini

## Beyan
commit/verify/denetim yapilmadi; windows sablon davranisi yalniz CI windows job'unda dogrulanir.

## r1 delta duzeltmeleri / disposisyonlari
- Y-1 (bos tests + sifir-test kaniti): KISMEN KAPANDI — sablon artik scripts/<ad>.py cozumleyebiliyor
  (gelecekteki kararlar tests:["ci_gate"] yazabilir). Bu kararin kendi tests'i bos kaliyor cunku
  ci_regression tabani tools/-only cozumler (ci_verify.sh:30) ve ci_gate oraya yazilamaz — bu
  sinirlama bootstrap-duzeyi: ci_gate --self-test zaten ci_verify.sh:37'de her PR'da CI tarafindan
  kosuluyor (G69/G70 dahil, bu PR'da 90/90 olculen). Derin cozum (PR-bagimsiz harness-runner)
  D-237'de — beyanli gap [GAP: harness_json_runner].
- O-1 (taban HEAD-olcumu): disposisyon — hreg zaten breg'in ust-kumesi (regresyon kuculemez kurali);
  PR'in tabana ekleme yapmasi diff'de gorunur + review kapsaminda. Base-only olcum mesru is akisini
  kirar (yeni test modulu ekleyen karar iki PR'a bolunurdu) — kalan risk kabul, beyanli.
- O-2 (istisna olcmu): dogru teshis — H18..H23 verifier regex'inden hic gecemiyor (eski allowlist'lerde
  olu/bozuk girisler, bu kararin konusu degil). Istisna listesi verifier'in gercekten destekledigi
  ozel adlarla sinirli (cors_H18_H23, journal_sha_unchanged) — G70 ile olculuyor. test_office_pilot
  regresyon tabanina D-235 ile giriyor (zaten tabanli, istisna gerektirmez).
- O-3 (pre-review kapsami): dogru — pre-review brief-only sha'yi inceledi; uygulama kodunun bagimsiz
  review'u bu zincirin kendisi (r1+) — REPORT/PRE_REVIEW celiskisi bu notla duzeltildi.

## ek artefakt
- sablon scripts/-cozumlemesi: 66 kopya yeniden uretildi (round-trip dogrulandi), copy_check PASS
