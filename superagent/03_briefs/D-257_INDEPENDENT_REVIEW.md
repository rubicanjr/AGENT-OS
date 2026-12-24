# D-257 KISA DELTA INCELEME — bagimsiz reviewer

## Gercek Durum (kanita bagli)

Incelenen commit: 6051e05d01124635e2f3e4a9e2629065d8b01cbf (base 8999a2735cf0d2b63b870c1f729cb76ec949a08f). Bu turda urun kodunda degisen tek satir `office3d/office3d_console.js:218` (`readSignal` yedek yolu); ayrica `scripts/ci_verify.sh` D-256 dali ile birlesme cozumu (satir 52-53) ve `D-257_REPORT.md` olcum metinleri geldi. Onceki tur sayimlari: yuksek=0 orta=2 dusuk=5.

Olculen dort soru:

1) **Yedek yol dogru mu?** `office3d/office3d_console.js:218`:
   `const readSignal = ms => AbortSignal.any ? AbortSignal.any([reads.signal, AbortSignal.timeout(ms)]) : AbortSignal.timeout(ms);`
   `AbortSignal.any` yoksa yalniz sure siniri kullanilir; `reads.signal` zincire girmez, yani `abortReads()` (satir 217) bu motorda ucus halindeki istegi kesmez. Bu durumda eski yanitlar yine de dusuyor, cunku iptal tek savunma degil:
   - `fetchDetail`: `mine = () => detailKey === key && pilotEpoch === epoch` (satir 317), yanit sonrasi `if (!mine()) return;` (satir 327); `clearPilot` `detailKey = ""` ve `pilotEpoch++` yapiyor (satir 222-227).
   - `fetchInspect`: `if (inspectKey !== key || pilotEpoch !== epoch) return;` (satir 354).
   - `refreshPilot`: `const version = ++readVersion` (satir 409) ve `if (version !== readVersion) return;` (satir 414); `clearPilot` `readVersion++` (satir 228).
   Sonuc: yedek yolda **durum bozulmasi yok**, yalniz kaynak birikmesi korumasi (O-1) devre disi. Yedek yol HICBIR testte kosulmuyor: `grep -n "AbortSignal" scripts/office3d_d257_test.mjs` exit 1 (eslesme yok), yani test yalniz `AbortSignal.any`'li yolu olcuyor.

2) **O-2 red gerekcesi dogru mu?** Kismen. `showPilot` icinde `fetchDetail` satir 278'de kosulsuz, `fetchInspect` satir 282'de `if (det && !inceleme)` kosuluyla cagriliyor; `det` satir 280'de `reviewState && reviewState.task === card.task_id`. `clearPilot` -> `hideReview()` (satir 89) `reviewState = null` yaptigi icin **resume sonrasi ilk `showPilot` gecisinde `fetchInspect` cagrilmiyor**; `reviewState` ancak `fetchDetail` yanitindan sonra (satir 329) kuruluyor ve `refreshPilot()` (satir 333) ikinci gecisi tetikliyor. Yani "ikisi ayni senkron akista cagrilir" ifadesi yalniz `reviewState` zaten dolu olan yoklama gecisleri icin dogru. Buna ragmen O-2'nin REDDI dogru sonucla duruyor: eski inceleme yaniti `inspectKey !== key` (satir 354) ile dusuyor, ayrica `fetchDetail` basindaki `abortReads()` (satir 316) ayni `reads` denetleyicisini paylastigi icin eski inceleme istegini de kesiyor. `refreshPilot`'a ulasmadan donuyor. Yani gerekce ifadesi duzeltilmeli, karar degismemeli.

3) **Birlesme iki testi de kosuyor mu?** Evet: `scripts/ci_verify.sh:52` `sub "office3d_d257_test" node scripts/office3d_d257_test.mjs`, `:53` `sub "office3d_d256_test" node scripts/office3d_d256_test.mjs`; toplam 18 `sub` satiri. D-256 dali silinmedi, D-257 satiri eklendi.

4) **Yeni yuksek/orta risk?** Yeni YUKSEK yok. Kapi atlatma, yetki yukseltme, gizli deger, kayit sahteciligi, donmus dosya degisikligi yok. `scripts/office_verifier_d257.ps1` D-256 sablonuyla `diff` ciktisinda yalniz baslik ve `$did` satirinda farkli (iddia dogrulandi). Limitler: konsol 674/690, test 183/200, `ci_verify.sh` 82/90, verifier 121/135, brief 122/200, allowlist 52/110, rapor 73/110 — hepsi sinir icinde.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma / fail-open | `scripts/ci_verify.sh:52-53`, `scripts/office_verifier_d257.ps1:1-121` | Kapi BASE'deki `ci_gate.py` ile kosar; verifier `-DryRun` kayit yazmaz; `github-actions` aktoru yerel verifier'da reddedilir (satir 8) | YOK (bu PR'da kapi zayiflatilmadi; test eklendi) |
| Eski yanit yeni durumu ezmesi | `office3d/office3d_console.js:317,327,354,409,414` | `detailKey`/`inspectKey` + `pilotEpoch` + `readVersion` uc katman | DUSUK: yedek yolda iptal yok, yalniz anahtar/epoch denetimi |
| Ucus halinde istek birikmesi (O-1) | `office3d/office3d_console.js:217-218` | `AbortController` + `AbortSignal.any` | ORTA: `AbortSignal.any` yoksa iptal kapali, test edilmiyor |
| Yetki reddi sonrasi kartin kendiliginden donmesi | `office3d/office3d_console.js:145,165,517` | `setOnline(false, true)` -> `clearPilot`, `resumeTask=""` | YOK (test R6/D-1 kapsiyor) |
| Donmus dosya / rename gizleme | diff kapsami (7 dosya) | allowlist + `ci_gate.py --frozen-only` | YOK (kapsam disi degisiklik yok) |
| Kayit butunlugu (verify/review) | `qa_reports/D-257-review.json`, `DECISION_LOG.md` | kapanista eklenecek (bu turda bulgu sayilmaz) | Kapsam disi |

## B) Bulgular

**O-1 — ORTA — `office3d/office3d_console.js:218` + `scripts/office3d_d257_test.mjs` (tamami)**
Senaryo: `AbortSignal.any` bulunmayan motorlarda (eski Chromium/WebView) `readSignal` yalniz `AbortSignal.timeout(ms)` dondurur; `abortReads()` ucus halindeki `/pilot` okumalarini kesmez. Kopma-donus dalgalanmasinda her okuma kendi zaman asimina (10 sn kart, 40 sn ayrinti/inceleme) kadar acik kalir; sunucu tarafinda is birikir. Durum bozulmasi yok (epoch/anahtar denetimleri calisiyor), yalniz O-1 kaynak korumasi devre disi. Brief R7 ("6 kopma-donuste en cok 1 acik istek") kosulsuz yaziyor; `D-257_REPORT.md` "AbortSignal.any yoksa ... iptal kapali kalir" diyerek bunu beyan ediyor ama test dosyasinda `AbortSignal` referansi yok (grep exit 1), yani yedek yol UNVERIFIED (kosulmadi).
Onerilen duzeltme: testte `globalThis.AbortSignal.any` gecici olarak silinip ayni R7 denetimi kosulsun; beklenen sonuc "en cok 1 acik istek" yerine "iptal yok, epoch/anahtar eski yaniti dusuruyor" olarak ayri bir denetim olsun. Brief R7 metni kosullu hale getirilsin.

**D-1 — DUSUK — `superagent/03_briefs/D-257_REPORT.md` (Ikinci inceleme / O-2 satiri)**
Senaryo: Red gerekcesi "showPilot yeni kart olayinda fetchDetail ve fetchInspect'i ayni senkron akista cagirir" diyor; oysa `fetchInspect` yalniz `det` dolu iken cagriliyor (`office3d/office3d_console.js:280-282`) ve `clearPilot`/`hideReview` `reviewState`'i siliyor (satir 89, 222-227). Resume sonrasi ilk gecisde yalniz `fetchDetail` kosar; `fetchInspect` ikinci gecisde (satir 333 -> 416) cagrilir. Karar (RED) dogru, gerekce ifadesi yanlis.
Onerilen duzeltme: gerekce "eski inceleme yaniti `inspectKey`/`pilotEpoch` denetimiyle (satir 354) ve `fetchDetail` basindaki `abortReads()` (satir 316) ile dusuyor" olarak yazilsin.

**D-2 — DUSUK — `superagent/03_briefs/D-257_BRIEF.md` (LIMIT tablosu) / `D-257_REPORT.md` (Limitler)**
Senaryo: `ci_verify.sh` icin "Simdi 81" yaziyor; olculen deger 82 (`wc -l`). Limit 90 oldugu icin ihlal yok, yalniz beyan sayisi bir eksik. Ayni sekilde brief "42 denetim" derken dosyada 31 literal `check(` cagrisi var; fark dongulerden geliyor (3 tur x 3 dugme, 2 durum kodu, 3 okuma turu) ve kosuldugunda 42'ye ulasmasi tutarli — bu kisim bulgu degil, yalniz satir sayisi duzeltilmeli.
Onerilen duzeltme: LIMIT tablosunda 81 -> 82.

YUKSEK bulgu yok. Kapi atlatma, yetki yukseltme, gizli deger sizmasi, kullanici makinesinde istenmeyen kod, kayit sahteciligi sinifinda bulgu yok.

## Kapsam-disi mimari gozlemler (D-24x karar adayi)

- `[CAPABILITY_GAP: ci_tanimi_pr_icinden]` (AGENTS.md'de beyanli): `pull_request` olayinda `ci_verify.sh` PR'in surumudur; bu PR'a test satiri eklemek exposure'i artirmiyor, azaltiyor. D-24x adayi: `ci_verify.sh`'in `sub` yardimcisinin exit kodunu yutmadiginin negatif testi (bu turda kosulmadi, UNVERIFIED).
- `[CAPABILITY_GAP: branch_protection_yok]` (beyanli): merge disiplini platformca zorlanmiyor; bu PR'in exposure'u degil.
- Squash-merge sonrasi `reviewed_sha`'nin master tarihinde bulunmamasi yapisal sonuc; bulgu degil.

## C) Sonuc

YUKSEK: 0 ORTA: 1 DUSUK: 2

Incelenen tam SHA: 6051e05d01124635e2f3e4a9e2629065d8b01cbf

Merge tavsiyesi: **kosullu EVET**. Urun kodundaki tek satirlik yedek yol dogru ve eski yanitlar epoch/anahtar denetimleriyle dusuyor; birlesme iki testi de kosuyor; yeni YUKSEK yok. O-1 icin yedek yolun test edilmesi (veya brief R7'nin kosullu yazilmasi) kapanistan once eklenmeli; D-1/D-2 metin duzeltmeleri ayni kapanis commit'inde yapilabilir. Eksik review kaydi, QA kaydi ve DECISION_LOG satiri kapanista eklenecek — bulgu sayilmadi.

## D) KANIT

komut: git log --oneline -3 && git rev-parse HEAD | exit: 0
komut: grep -n "readSignal\|abortReads\|pilotEpoch\|function showPilot\|fetchInspect\|fetchDetail\|refreshPilot\|resumePilot\|suspendPilot" office3d/office3d_console.js | exit: 0
komut: sed -n '210,300p' office3d/office3d_console.js | exit: 0
komut: sed -n '400,420p' office3d/office3d_console.js && grep -n "d256\|d257" scripts/ci_verify.sh | exit: 0
komut: sed -n '305,360p' office3d/office3d_console.js | exit: 0
komut: grep -n "reviewState" office3d/office3d_console.js | exit: 0
komut: wc -l office3d/office3d_console.js scripts/office3d_d257_test.mjs scripts/ci_verify.sh scripts/office_verifier_d257.ps1 superagent/03_briefs/D-257_BRIEF.md superagent/03_briefs/D-257_allowlist.json superagent/03_briefs/D-257_REPORT.md | exit: 0
komut: sed -n '600,640p' office3d/office3d_console.js | exit: 0
komut: diff scripts/office_verifier_d257.ps1 scripts/office_verifier_d256.ps1 | head -20; grep -c "^sub " scripts/ci_verify.sh | exit: 0
komut: grep -n "showPilot(\|let rows\|rows =" office3d/office3d_console.js | exit: 0
komut: grep -n "AbortSignal" scripts/office3d_d257_test.mjs | exit: 1
komut: grep -c "check(" scripts/office3d_d257_test.mjs | exit: 0
komut: grep -n "test_pilot_genel\|test_office_pilot" scripts/ci_verify.ps1 scripts/ci_regression.txt | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
