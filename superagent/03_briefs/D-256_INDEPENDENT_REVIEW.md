# D-256 DELTA BAGIMSIZ GUVENLIK INCELEMESI

## Gercek Durum (kanita bagli)

- Incelenen commit: `c54b4039a71b9970715c324f80d039c25203051b` (HEAD dogrulandi). Base: `4976c7efdf8b45bbd1d320776603363196b25ee8`. Aradaki tek ara commit `ea83bb7` = "inceleme bulgulari O-1, O-2, D-3, D-4, D-5" (5 dosya, +14/-9).
- O-1 KAPANDI: `D-256_REPORT.md` SHA256 tablosundaki 7 deger ve 7 satir sayisi dosyalardan birebir uretildi (343/177/80/121/90/49/12). Hicbir sapma yok.
- O-2 KAPANDI: `scripts/office3d_d256_test.mjs:131` artik `over.length ? ... : NaN` donuyor. K4 assert'i `worst("clear", Math.min) > -0.01`; NaN ile `Math.min` NaN, `NaN > -0.01` false -> FAIL. Fail-open (eskiden `Math.min()` = Infinity -> PASS) gercekten kapandi.
- D-3 KAPANDI: `office3d/office3d_layout.js:63` `if (!(span > 1e-6)) return null;` — sifir kol yuksekliginde acikca null.
- D-4 KAPANDI: `D-256_allowlist.json` icinde `D-256_PRE_REVIEW.md` yok (49 satir, 11 unfrozen girdisi).
- D-5 KAPANDI: `diff scripts/office_verifier_d251.ps1 scripts/office_verifier_d256.ps1` yalniz 2 satir fark (baslik + `$did`), exit 1. Brief'teki "D-251 dogrulayicisinin kopyasi" ifadesi tutarli.
- Test GEVSETILMEDI: `ea83bb7` test dosyasinda tek satir degistirdi (NaN). K1<2, K2>=0.85, K3<2.5, K4>-0.01, K5<0.06, K6<0.015, K7<0.02, K8<2, K9<0.3 esikleri brief ile ayni; hicbiri gevsetilmedi, test sayisi 30'dan dusmedi.
- Test fail-closed: `buildSkin` null -> `rig.sync` yok -> "iskelet kuruldu" FAIL; `rings` bos -> NaN -> K2/K4/K6 FAIL; `whole` bos -> NaN -> K3 FAIL; `typed` false -> K8 FAIL. Hicbir NaN yolu PASS uretmiyor.
- Limitler: allowlist limitleri (360/200/90/135/130/80/120/400/32/60) ile gercek satirlar (343/177/80/121/90/49/64/-/12/-) uyumlu; asim yok.
- Kapsam: diff'teki 8 yolun tamami allowlist `unfrozen` icinde; `DECISION_LOG.md` diff'te yok (beyan edildigi gibi kapanista eklenecek). `office3d_anim.js`, `office3d.js`, `serve.py`, `office3d_d248_test.mjs` degismedi.
- `scripts/ci_verify.sh` diff'i yalniz 1 satir EKLIYOR (test silinmiyor/gevsetilmiyor).
- KOSULMADI: `node scripts/office3d_d256_test.mjs` ve `node scripts/office3d_d248_test.mjs` harness tarafindan salt-okunur sayilmadigi icin kosulamadi. Raporun "30/30", "taban 11 FAIL", "D-248 39/39" ve gercek GLB olcumleri (5,45->1,44 vb.) UNVERIFIED (kosulmadi).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: test fail-open | `scripts/office3d_d256_test.mjs:131,160-176` | NaN -> karsilastirma false -> FAIL; `rig.sync` yoksa FAIL | Dusuk: NaN yollari kapatildi, kosum UNVERIFIED |
| Kapi girdilerini PR'in yazmasi | `scripts/ci_verify.sh:51`, `D-256_allowlist.json:44-47` | Gate allowlist/korunan liste/regresyon tabanini BASE'den okur; bu PR yalniz test EKLER | Beyanli `CAPABILITY_GAP: ci_tanimi_pr_icinden` (onceden var) |
| Donmus dosya gizli degisimi | tum diff | 8/8 yol allowlist'te; `--no-renames`, harf duyarli gate | Dusuk |
| Kullanici makinesinde kod | `office3d/office3d_layout.js` (tarayici) | Ag/egress/subprocess/token yok; yeni paket/CDN yok; `node:module` register yalniz test dosyasinda | Dusuk |
| Kayit butunlugu | `D-256_REPORT.md`, `qa_reports/D-256.json` | PR'da verify kaydi YOK (D-256-verify.jsonl mevcut degil) -> sahte PASS yazilmamis; SHA tablosu dogrulandi | Dusuk |
| Determinizm | `office3d_layout.js:57-79,126-131` | `sleeveEdges` yalniz rest mesh'ten, bir kez; poz `state`+`clock`+`mover`'dan | Dusuk |
| FK tutarliligi | `office3d_layout.js:147-152,215-236` | Kemik hiyerarsisi upper->roll,roll / fore->roll,roll; agirliklar `first+k` ile ayni sirada | Dusuk |

## B) Bulgular

**D-1 · DUSUK · `office3d/office3d_layout.js:130,232`** — Donme kemikleri `arm.axis` (rest pozundaki omuz->el ekseni) etrafinda donuyor; yazma pozunda ust kol baska yonde oldugu icin eksen yaklasik. Gorsel/okunurluk; onceki turdan ACIK, beyan edilmis. Oneri: ekseni posed kemik yonunden turet ya da yorumda "rest ekseni" diye netlestir. (UNVERIFIED: gorsel etki kosulmadi.)

**D-2 · DUSUK · `office3d/office3d_layout.js:113`** — `along` yalniz (x,y) duzlemi mesafesi; z bileseni yok, dugum dagilimi yaklasik. Onceki turdan ACIK, beyan edilmis. Oneri: 3B mesafe ya da yorumda sinirlama. (UNVERIFIED.)

**D-6 · DUSUK · `D-256_allowlist.json:44-47` + `scripts/office_verifier_d256.ps1:60-84`** — Kararin kendi K1-K9 testi (`office3d_d256_test.mjs`) verifier'in olctugu `tests` kumesinde degil; yalniz `ci_verify.sh` uzerinden ubuntu job'unda kosuyor. Windows `-DryRun` adiminda bu test olculmuyor. Repo genelinde yerlesik desen (D-248 ile ayni), bu PR'in getirdigi yeni zayiflik degil. Oneri: node testlerini de verifier'in olcum kumesine alacak ortak mekanizma (D-24x adayi).

**D-7 · DUSUK · `scripts/office3d_d256_test.mjs:158-176`** — K9 assert'i yalniz oturma fazindaki sicramayi olcuyor (`sitting`); kalkis sicramasi (~0,6 m) `jump` icinde raporlaniyor ama assert edilmiyor. Brief'te "tabanda da ayni" diye beyan edilmis, yani durust; ancak test adi "yuru-otur-yaz" ile sinirli oldugu icin okuyucu kalkisi kapsadigini sanabilir. Oneri: kalkis icin ayri, beyanli bir esik (or. K10) ekle. (UNVERIFIED: kosulmadi.)

**D-8 · DUSUK · `D-256_REPORT.md:36-44`** — Gercek GLB'de azami kenar uzamasi 11,77 kat ve K1 (2 kat) siniri tek tek kenarlar icin saglanmiyor; kabul operatorun gorsel kontrolune birakilmis. Durustce beyan edilmis, sahte kabul yok; yalniz "hedef tam karsilandi" izlenimi vermemeli. Oneri: kapanis kaydinda bu kalinti acikca "kabul edilen kusur" olarak isaretlensin. (UNVERIFIED: gercek GLB Git disinda.)

Yeni YUKSEK/ORTA bulgu YOK. Duzeltme commit'i (`ea83bb7`) yeni hata getirmiyor: `span` guard'i, NaN guard'i ve allowlist temizligi disinda davranis degismedi.

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)

- `CAPABILITY_GAP: ci_tanimi_pr_icinden` — PR kendi `ci_verify.sh` test satirini yaziyor; workflow/olcum betiklerini etkisizlestiren bir PR'i yalniz CODEOWNERS durdurur. Onceden var, bu PR exposure'i artirmiyor (yalniz test ekliyor).
- `CAPABILITY_GAP: review_kaydi_builder_yazar` — review kaydinin kokeni mekanik kanitlanamiyor; guven capasi operatorun merge karari.
- `CAPABILITY_GAP: branch_protection_yok` — `master` zorunlu check'leri platformca zorlanmiyor.
- Squash-merge sonrasi `reviewed_sha`'nin master tarihinde bulunmamasi yapisal sonuctur; bulgu sayilmadi.
- Bu PR'da `D-256-verify.jsonl`, `D-256-review.json`, `D-256_INDEPENDENT_REVIEW.md` ve `DECISION_LOG.md` satiri yok; kapanis artefakti olarak eklenecegi beyan edildi — bulgu sayilmadi.

## C) Sonuc

YUKSEK: 0 ORTA: 0 DUSUK: 5

Incelenen tam SHA: `c54b4039a71b9970715c324f80d039c25203051b` (base `4976c7efdf8b45bbd1d320776603363196b25ee8`).

Merge tavsiyesi: **Kosullu EVET.** Onceki turun O-1, O-2, D-3, D-4, D-5 bulgulari kanitla kapandi; test gevsetilmedi; NaN olcumu fail-closed; SHA tablosu tutuyor; yeni YUKSEK/ORTA yok. Merge oncesi zorunlu: (1) `verify` uc job'unun bu SHA'da yesil olmasi, (2) korunan yola dokunuldugu icin `D-256-review.json` + `D-256_INDEPENDENT_REVIEW.md` kapanis kayitlarinin eklenmesi, (3) `DECISION_LOG.md` D-256 satiri, (4) operatorun kendi Windows'unda gorsel kabul adimi (UNVERIFIED). D-1/D-2 acik gorsel notlar merge engeli degil.

## D) KANIT

komut: git rev-parse HEAD && git log --oneline -3 | exit: 0
komut: sha256sum office3d/office3d_layout.js scripts/office3d_d256_test.mjs scripts/ci_verify.sh scripts/office_verifier_d256.ps1 superagent/03_briefs/D-256_BRIEF.md superagent/03_briefs/D-256_allowlist.json superagent/04_docs_memory_context/qa_reports/D-256.json && wc -l office3d/office3d_layout.js scripts/office3d_d256_test.mjs scripts/ci_verify.sh scripts/office_verifier_d256.ps1 superagent/03_briefs/D-256_BRIEF.md superagent/03_briefs/D-256_allowlist.json superagent/04_docs_memory_context/qa_reports/D-256.json | exit: 0
komut: sed -n '110,175p' office3d/office3d_layout.js | exit: 0
komut: grep -n "^export\|export function\|export const" office3d/office3d_anim.js | head -30 | exit: 0
komut: sed -n '1,60p' office3d/office3d_layout.js | exit: 0
komut: grep -n "weights" office3d/office3d_layout.js | exit: 0
komut: git show ea83bb7 --stat | exit: 0
komut: git show ea83bb7 -- scripts/office3d_d256_test.mjs | head -100 | exit: 0
komut: diff scripts/office_verifier_d251.ps1 scripts/office_verifier_d256.ps1 | exit: 1
komut: ls tools/office_view.py scripts/office_view.py scripts/verifier_copy_check.py | exit: 2
komut: ls -l superagent/03_briefs/D-256_INDEPENDENT_REVIEW.md superagent/04_docs_memory_context/qa_reports/D-256-review.json superagent/04_docs_memory_context/qa_reports/D-256-verify.jsonl | exit: 2
komut: grep -n "frozen-only\|allowlist\|add_argument" scripts/ci_gate.py | head -40 | exit: 0
komut: grep -n "self-test\|__main__\|argv" tools/office_view.py | head -20 | exit: 0
komut: grep -n "office_view\|office3d_d256" scripts/ci_regression.txt scripts/ci_verify.sh | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
