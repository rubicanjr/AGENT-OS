# D-231 RAPOR — genel serit (hibrit pilot)

## Degisen yollar (satir / sha256-16)
| `tools/office_pilot.py` | 568 | 5108bb4227d86a63 |
| `tools/office_control.py` | 615 | c4e17f4a3dbbe662 |
| `tools/test_pilot_genel.py` | 221 | 596f5f8fbb5e629c |
| `office3d/office3d_console.js` | 516 | b1127f91c8adb955 |
| `scripts/ci_regression.txt` | 27 | e0229d4b75dc77d5 |
| `scripts/ci_verify.sh` | 77 | 32bf282e7500d3c0 |
| `scripts/ci_verify.ps1` | 86 | 7b29bca4dd776e00 |
| `scripts/ci_protected_paths.txt` | 37 | 0ddf67d0cbaa026d |
`superagent/03_briefs/D-231_BRIEF.md`, `D-231_allowlist.json` (tanimlar)

## Self-test sayimlari (yerel olcum, CI degil)
- `test_pilot_genel --self-test`: 16/16 OK
- `test_office_pilot --self-test`: 35/35 OK
- `office_control --self-test`: C14 exit 0
- `node --check office3d_console.js`: exit 0
- PASS YALNIZ CI yesil kanitiyla ilan edilir (sozlesme); bu satirlar builder olcumudur.

## Review zinciri
- r1 (tam): yuksek 0 orta 1 dusuk 6 — O-2 summary/files_changed gorunurlugu, O-1 GEN rezerve, O-3 kapanis celiskisi, O-4 test seq, O-5 regresyon
- r2 (delta): yuksek 0 orta 5 dusuk 2 — O-1 journal metin sizintisi (dizayn degisikligi: summary_sha256), O-2 limit supersession beyani, O-4 GEN kapanis yolu, O-5 guvence etiketi, D-2 fallthrough
- r3-r5 (delta): kalan bulgular kapatildi (tek-nokta dogrulama, verdict semantigi, tip guvenligi)
- r6 (final delta): yuksek 0 orta 1 dusuk 2 — orta kalemi kapanis-kayitlarinin eksikligi (bu kapanisla cozulur);
  dusukler latent regresyon onerileri (genel_terminal bool donusu, verdict detail ayrimi) — mevcut davranis
  dogru, iyilestirme ayrı karara birakildi (raporun gap bolumu)
- r5 O-3 reddedildi: test_pilot_genel.py korunan listede (ci_protected_paths.txt:33, ilk committe eklendi)

## Limit supersession beyani
`tools/office_pilot.py` 560 -> 570: review bulgularinin gerektirdigi dogrulama kodu (scan ekstra-alan
denetimi, genel_terminal, close_task GEN reddi) bicim-only sikistirmayla sigmadi; olcum 568/570.

## Acik gap'ler (operator kabulune)
- [CAPABILITY_GAP: genel_serit_readonly_mekanik_degil] — read-only yalniz prompt sozlesmesi; telafi:
  files_changed self-report + konsolda "builder beyani — dogrulanmadi" damgasi.
- [CAPABILITY_GAP: genel_serit_kriptografik_dogrulama_yok] — verified asla uretilmez, terminal
  operator_review; degerlendirme zincir disi.
- Kapanis toreni GEN icin TANIMLI DEGIL (close_task fail-closed red).
- [CAPABILITY_GAP: regression_sayaci_test_icinde] — [OK] sayaci test dosyasinin kendisinde; skip/expectedFailure
  fail-closed sifirlar (O-2 telafisi) ama sayac uretimi harness disinda degil.
- [CAPABILITY_GAP: test_korumasi_merge_sonrasi] — test_pilot_genel.py korunan listeye BU PR'da eklendi; kapi listeyi
  BASE'den okudugu icin koruma ancak merge sonrasi yururlukte (r7 O-3 duzeltme beyani).
- Builder ozet metni konsolda gorunmez (journal metinsiz kurali); operator ozeti builder oturumunda okur.

## TRAP raporu
- T6 (kendi olcumunu PASS saymak): PASS ilan edilmedi, CI bekleniyor.
- T10 (test gevsetme): test gevsetilmedi; biri duzeltildi (O-4 seq), digerleri eklendi.
- commit/verify/denetim: bu builder oturumunda verify kaydi YAZILMADI, independent audit KOSULMADI.
