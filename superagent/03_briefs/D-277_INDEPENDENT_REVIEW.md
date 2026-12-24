# D-277 DELTA BAGIMSIZ INCELEME (270a700)

## Gercek Durum (kanita bagli)
- Incelenen HEAD: 270a700df0ac291c391276f2e416a725577124e3 (git rev-parse HEAD ile olculdu).
- Delta kapsami: `git diff d-269-ad-deger...270a700` icindeki 12 dosya; hepsi D-277_allowlist.json `unfrozen` listesinde. Allowlist disi yol, rename, silme, harf varyanti YOK (diff --stat ile olculdu).
- Yeni metin `office3d/office3d_console.js:225` (MESGUL) ve `:231` (render icinde `body?.tail || (body?.error === "pilot_busy" && MESGUL)`) konumunda; sunucu metni varsa sunucu metni kazanir.
- Sunucu tarafi `pilot_busy` kaynaklari olculdu: `tools/office_pilot.py:791-792` ve `:832-833` — `if window[2] or (approved is not None and approved != window): raise Busy("pilot_busy")`. Her iki satir da `sha_al()`/claim yazimi ve `fetch(...)` cagrisindan ONCE calisir; yani "Gönderilmedi" ifadesi bu iki yol icin DOGRU (dosya:satir ile olculdu).
- `tools/office_control.py:371` `except pilot.Busy: return 409, {"error": "pilot_busy"}` — uc gonderim yolunu (inspect/genel/submit) ayni sekilde esler.
- Durdur yolu `pilot_busy` alsa da render()'a DUSMUYOR: `office3d/office3d_console.js:197` kendi metnini (`"Durdurma yapılmadı; HTTP " + r.code + " " + r.body?.error`) yazar. Yani yeni MESGUL Durdur ekranina sizmaz (olculdu).
- Incelet yolu render() kullaniyor (`office3d/office3d_console.js:458`), dolayisiyla MESGUL orada da gorunur; "Gönderilmedi" ifadesi inceleme istegi icin de anlamli.
- Test degisikligi: `scripts/office3d_d277_test.mjs:36` B1 artik `"Gönderilmedi: başka bir istek işleniyor"` + `"bekleyip yeniden gönderin"` + `!(bos)` ve `giden === 2` (istek yinelenmiyor) olcuyor. Eski kodda MESGUL olmadigi icin B1 eski kodda DUSER; olcum gevsetilmedi, yalniz metin beklentisi guncellendi.
- Kapi tarafi delta'da DEGISMEDI: `scripts/ci_gate.py`, `scripts/ci_protected_paths.txt`, `.github/workflows/*` diff'te yok. `scripts/ci_regression.txt` 13->14 (artis, kucultme yok). `scripts/ci_verify.sh:57` yalniz bir test satiri ekliyor.
- Kayit butunlugu: delta'da `*-verify.jsonl`, `D-277-review.json`, `office_events.jsonl` degisikligi YOK; sahte/yeniden yazilmis kayit gorulmedi.
- Kosulmayanlar: Windows, gercek saglayici, GLB sahnesi, `pilot_review.submit` icinin Busy'yi gonderimden once mi attigi — UNVERIFIED (kosulmadi).

## A) Tehdit listesi
| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma / fail-open | scripts/ci_verify.sh:57, scripts/office_verifier_d277.ps1:1-121 | Kapi BASE'deki ci_gate.py ile kosar; verifier `--frozen-only` + `-DryRun`; bos cikti+exit0 fail-open'u FAIL sayar (ps1:78-84) | Delta'da kapi kodu degismedi; risk artmadi |
| Kapinin girdilerini PR'in yazmasi | D-277_allowlist.json, ci_regression.txt | Regresyon listesi kuculemez (13->14); frozen olcumu allowlist disi her yolu reddeder | Allowlist kendi kapsamini beyan ediyor (bilinen, D-139) |
| Donmus dosyanin gizli degisimi | tum diff | `--no-renames`, harf duyarli; diff'te yalniz allowlist yollari | Yok (olculdu) |
| Kullanici makinesinde istenmeyen kod | office3d/office3d_console.js:225-231, tools/office_pilot_durum.py:20 | Yalniz sabit metin; token/subprocess/egress/CORS/otomatik guncelleme degisikligi yok | Yok |
| Kayit sahteciligi | qa_reports/, DECISION_LOG.md | Append-only sema; delta'da verify/review/journal dosyasi eklenmedi | Kapanis kayitlari henuz yok (bulgu degil) |
| Yaniltici yonerge (kullaniciyi yanlis isleme yonlendirme) | office3d/office3d_console.js:225 | Metin iki nedeni de kapsiyor; "yine olmazsa açık kartı kontrol edin" geri cekilme cumlesi var; claim `x` modu ile mukerrer gonderim imkansiz (office_pilot.py:806, 838) | "Birkaç saniye" uçuştaki uzun saglayici cagrisi icin kisa olabilir (O-1) |
| Anim determinizm / FK tutarliligi | office3d/office3d_anim.js:119 | Poz yalniz `step(m, dt)` tick'inden turetiliyor; `posePrev="stand"` varista idempotent atama; A1/A2/A3 testleri 60 ve 10 kare/sn'de olcuyor | GLB sahnesi UNVERIFIED (beyanli gap) |

## B) Bulgular

O-1 · DUSUK · office3d/office3d_console.js:225
Senaryo: `window[2]` (uçuştaki istek) nedeniyle gelen 409'da metin "Birkaç saniye bekleyip yeniden gönderin" diyor; saglayici cagrisi saniyeler degil dakikalar surebilir (D-252 bekleme tasarimi 300 sn). Kullanici birkac kez bosuna dener. Guvenlik etkisi yok: claim dosyasi `x` modu ile acildigi ve kart varsa mevcut kart dondugu icin (`office_pilot.py:786-790, 806`) mukerrer gonderim olusmaz; metnin ikinci cumlesi ("yine olmazsa açık kartı kontrol edin") dogru geri cekilmeyi veriyor.
Onerilen duzeltme: "Birkaç saniye" yerine "Kisa bir sure" ya da "istek bitene kadar" ifadesi; ya da sunucunun `pilot_busy` ile birlikte neden ayrimi (`in_flight` / `approval_changed`) dondurmesi (beyanli `mesgul_nedeni` gap'inin kapatilmasi).

O-2 · DUSUK · scripts/office3d_d277_test.mjs:36
Senaryo: B1 yalniz metnin ilk nedenini ("başka bir istek işleniyor") ve "bekleyip yeniden gönderin" parcasini pinliyor; ikinci neden ("kart onay sırasında değişti") ve "açık kartı kontrol edin" geri cekilme cumlesi test edilmiyor. Metin ileride yarim kalacak sekilde degistirilse B1 yine gecer. Olcum gevsetilmedi (eski kodda B1 duser), ama kapsam eksik.
Onerilen duzeltme: B1'e `m.includes("kart onay sırasında değişti")` ve `m.includes("açık kartı kontrol edin")` eklenmesi.

O-3 · DUSUK · tools/office_control.py:365-371 (davranis UNVERIFIED)
Senaryo: "Gönderilmedi" iddiasi `pilot_review.submit` (Incelet) yolunun da Busy'yi gonderimden once atmasi halinde dogru. `_gonder` (office_pilot.py:791) ve `submit` (:832) icin bu sira olculdu; `pilot_review.submit` icinin sirasi bu turda olculmedi (UNVERIFIED - kosulmadi). Eger orada Busy gonderimden sonra atilirsa ekran yanlislikla "Gönderilmedi" der.
Onerilen duzeltme: `pilot_review.submit` icinde Busy'nin claim/fetch oncesi atildigini bir testle sabitlemek (test_office_pilot.py:684 bu yolu kismen kapsiyor).

O-4 · DUSUK · superagent/03_briefs/D-277_allowlist.json:57-60
Senaryo: Verifier'in `tests` listesi yalniz `office_stream` + `journal_sha_unchanged`; degisen davranisin testleri (`test_pilot_durum`, `office3d_d277_test`) verifier olcumunde YOK, yalniz ci_verify.sh'ta kosuyor. Bu D-139 sablonunun bilinen deseni (diger D-NNN allowlist'lerinde de ayni), delta'da exposure artisi degil; ancak verifier'in "self-test'ler gecti" kaydi bu PR'in testlerini kapsamiyor.
Onerilen duzeltme: allowlist `tests` listesine degisen modulun test adini eklemek (sablon genelinde, ayri karar).

O-5 · DUSUK · tools/test_pilot_durum.py:126-128
Senaryo: `dk = kurtarma.SINIR["yetki"][1] // 60` tam sayi bolmesi; SINIR 300 degil de 350 olursa dk=5 kalir ve "5 dk arayla" metni gecer, gercek bekleme 5,83 dk olur. SINIR["yetki"] degeri bu turda olculmedi (UNVERIFIED - kosulmadi).
Onerilen duzeltme: metni tam sayi dakikaya yuvarlayan bir yardimciya baglamak ya da testte `SINIR["yetki"][1] % 60 == 0` da dogrulamak.

## Kapsam-disi mimari gozlemler (D-24x karar adayi, sayima DAHIL DEGIL)
- G-1: `pilot_busy` tek bir hata kodu; sunucu nedeni (uçuştaki istek / onay penceresi degisimi / Durdur kilidi) ayirmiyor. Istemci metni bu yuzden iki nedeni tek cumlede birlestirmek zorunda. Beyanli `[CAPABILITY_GAP: mesgul_nedeni]` bunu dogru beyan ediyor; kapatma icin sunucu tarafinda neden alani gerekir (D-24x adayi).
- G-2: `office_verifier_dNNN.ps1` sablon kopyasi oldugu icin her kararda ayni `tests` listesi boslugu (O-4) tekrar ediyor; sablon seviyesinde duzeltme D-24x adayi.
- G-3: `DECISION_LOG.md` allowlist'te ama diff'te yok; karar ID'si base DECISION_LOG'da kayitli olmadigi icin `gate` job'u bu PR'da kirmizi kalacak. Kapanis kaydi eksikligi oldugu icin bulgu sayilmadi (talimat geregi), yalniz zincir isleyisinin olcumu olarak not edildi.

## C) Sonuc
YUKSEK: 0 ORTA: 0 DUSUK: 5
Incelenen tam SHA: 270a700df0ac291c391276f2e416a725577124e3
Merge tavsiyesi: Delta odaginda YUKSEK/ORTA bulgu yok; yeni MESGUL metni sunucudaki iki `pilot_busy` nedenini de dogru kapsiyor, "Gönderilmedi" iddiasi claim/fetch sirasina uygun, Durdur ekranina sizmiyor ve B1 testi olcumu gevsetmiyor. D-1/D-2 gerekceli kabulune katiliyorum. Ancak merge icin once kapanis kayitlari (DECISION_LOG satiri, D-277-review.json + INDEPENDENT_REVIEW.md) ve `gate` job'unun yesili gerekir; bunlar yokken merge YOK. O-1..O-5 kapanis turunda ya da ayri D-24x kararinda ele alinabilir; hicbiri merge blokaji degil.

## D) KANIT
komut: git rev-parse HEAD | exit: 0
komut: sed -n '218,236p' office3d/office3d_console.js | exit: 0
komut: grep -rn "pilot_busy" tools/ office3d/ scripts/ --include=*.py --include=*.js --include=*.mjs | exit: 0
komut: sed -n '770,845p' tools/office_pilot.py | exit: 0
komut: sed -n '355,380p' tools/office_control.py | exit: 0
komut: sed -n '290,315p' tools/office_pilot_durdur.py | exit: 0
komut: grep -n "Busy\|window" tools/office_pilot.py | head -40 | exit: 0
komut: grep -n "render(\|pilot_busy\|warn(" office3d/office3d_console.js | exit: 0
komut: grep -n "window\[2\]\|window = \|window=" tools/office_pilot.py | head -20 | exit: 0
komut: sed -n '450,462p;480,490p;530,540p' office3d/office3d_console.js | exit: 0
komut: grep -n "def locked" -A 22 tools/office_pilot.py | exit: 0
komut: grep -n "Durdurma yapılmadı" -B 10 office3d/office3d_console.js | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
