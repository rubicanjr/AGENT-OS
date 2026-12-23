# D-248 DELTA BAGIMSIZ GUVENLIK INCELEMESI (r2)

## Gercek Durum (kanita bagli)

Delta kapsami `git diff --name-status 0a2ff1e..5f745c8` ile olculdu: yalniz 3 dosya degisti —
`office3d/office3d_layout.js` (M), `scripts/office3d_d248_test.mjs` (M), `superagent/03_briefs/D-248_BRIEF.md` (M).
HEAD = `5f745c8808b546da25ab966a9b1856768a0eb4ca`, calisma agaci temiz (`git status --short` bos).
`scripts/ci_verify.sh` ve `scripts/office_verifier_d248.ps1` bu delta'da DEGISMEDI; test kosusu CI'ya bagli:
`scripts/ci_verify.sh:50` -> `sub "office3d_d248_test" node scripts/office3d_d248_test.mjs`.

Bu inceleme ortaminda `node` YOK (`node scripts/office3d_d248_test.mjs` -> `/bin/sh: 1: node: not found`, exit 127).
R1-R9'un kosum sonucu bu oturumda UNVERIFIED; asagidaki davranis iddialari kaynak okumasindan cikarilmistir ve
UNVERIFIED (kosulmadi) olarak isaretlenmistir. Kapi/CI butunlugu acisindan testin kosturuldugu yer dosya:satir ile sabittir.

Onceki tur sayimlari: yuksek=0 orta=2 dusuk=4 (r1: O-1, O-2, D-1..D-4).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Bozuk/eksik geometri ile tarayici kilitlenmesi veya yarim sahne | `office3d/office3d_layout.js:16-19`, `:25`, `:29`, `:91`, `:130` | Vertex ust siniri, `!part.source` kontrolu, sonlu deger kontrolu, el-omuz mesafe esigi, agirlik toplami kontrolu; hepsi sahne degismeden `null` doner | DUSUK: sentetik modelle olculdu, gercek GLB UNVERIFIED |
| Iskelet kurulumu yarida kalirsa sahnede cift/kayip karakter | `office3d/office3d_layout.js:146-152`, `:226-231` | `bind` sahneye eklemeden ONCE; hata `try/catch` ile yutulup rijit davranisa donuluyor | DUSUK: sahne atomik, ancak bind matrisi sahne disi uzayda sabitleniyor (O-3) |
| Iskeletli rolde yanlis hedef/poz (oturmus pozda yurume) | `office3d/office3d_layout.js:164`, `:243-256` | `walking` iken `posePrev="stand"`, `sitFr=0`; oturma yalniz varistan sonra | DUSUK: yalniz iskeletli rolde duzeltildi, diger rollerde hata suruyor (beyanli) |
| Tiklama hedeflerinin kaybolmasi / yanlis role baglama | `office3d/office3d_layout.js:206-212`, `:222-225` | `rig.targets` yeni mesh'lerle degistiriliyor, `userData.role` tasiniyor | DUSUK: R7 tiklama testi var (UNVERIFIED kosum) |
| Kapi atlatma (CI/verifier olcmeden yesil) | `scripts/ci_verify.sh:50` | Test PR'in kendi dosyasi; korunan yol `office3d/**` -> bagimsiz review kaydi sart | ORTA (beyanli `CAPABILITY_GAP: ci_tanimi_pr_icinden`; bu PR exposure'i artirmiyor) |
| Kullanici makinesinde istenmeyen kod / token / egress | `office3d/office3d_layout.js` tamami | Yeni ag istegi, token, subprocess, CORS, otomatik guncelleme YOK; yalniz `THREE` ve yerel modul importlari | YOK: delta yalniz hesap/geometri kodu |

## B) Bulgular

### Onceki tur bulgularinin durumu

- **O-1 (r1) — KAPANDI.** `office3d/office3d_layout.js:91` `if (arms.some((arm) => arm.shoulder.distanceTo(arm.hand) < 0.2 * h)) return null;`
  ve `:130` `if (!Number.isFinite(total) || total < 1e-6) return null;` — ikisi de sahne mutasyonundan once.
  R7'ye "el omuzda" vakasi eklenmis (`scripts/office3d_d248_test.mjs:39-42`, `:124`).
- **O-2 (r1) — KAPANDI.** `office3d/office3d_layout.js:146-152`: `avatar.updateMatrixWorld(true)` / `hips.updateMatrixWorld(true)` /
  `new THREE.Skeleton(bones)` / `mesh.bind(skeleton)` sahneye eklemeden once; `rig.group.remove(actor)` ve `rig.group.add(...)`
  ancak bind basariliysa kosuyor. Hata yolu `:226-231` `try/catch` ile rijit davranisa donuyor. R7 "baglama hatasi" vakasi
  `bind`'i gecici olarak firlatacak sekilde yamaliyor (`scripts/office3d_d248_test.mjs:124-127`).
- **D-4 (r1) — KAPANDI.** `office3d/office3d_layout.js:25` `if (!part.source) return null;` — konumsuz mesh'te iskelet kurulmuyor.
  R7 "konumsuz mesh" vakasi `torso.geometry.deleteAttribute("position")` ile bunu hedefliyor (`scripts/office3d_d248_test.mjs:44`).
- **D-1 (r1) — KAPANDI (beyanla).** `superagent/03_briefs/D-248_BRIEF.md:97-98` kabul notu: iskeletli rolde avatar rengi degismez,
  durum yalniz halkadan okunur; `office3d/office3d_layout.js:258-262` `updateAppearance` yalniz `statusRing` rengini yaziyor.
- **D-2, D-3 (r1) — KAPANDI (beyanla).** Talimat geregi beyan yeterli; delta'da bu konularda yeni kod yok.

### Yeni bulgular

- **O-3 · ORTA · `office3d/office3d_layout.js:146-152`** — Iskelet sahne disinda baglaniyor; `bindMatrix` ve `boneInverses`
  grup uzayindan bagimsiz sabitleniyor. `mesh.bind(skeleton)` cagrisi `bindMatrix`'i `mesh.matrixWorld`'ten alir; o anda
  `avatar` hicbir ebeveyne bagli degil, dolayisiyla `bindMatrix = I`. `Skeleton` yapicisi `boneInverses`'i `hips.matrixWorld`'ten
  alir; `hips` de o anda ebeveynsiz (`:148`). Sahneye ekleme sonrasi `bone.matrixWorld = G * B` olur ve shader'da
  `bindMatrixInverse * boneMatrix * bindMatrix` = `G * B_posed * B_bind^-1`, ardindan `modelViewMatrix` bir kez daha `G`
  uygular -> grup donusumu IKI KEZ uygulanir. Bugun gorunur hata yok cunku `rig.group` hicbir yerde konumlanmiyor/dondurulmuyor
  (`grep -rn "group\.\(position\|rotation\|scale\)" office3d/*.js` yalniz `office3d_anim.js:183`'te OKUMA dondurdu; `office3d.js`
  icinde `rig.group` transformu yok). Yani uykuda hata: gruba ileride bir konum/donus verilirse iskeletli avatar iki kez
  oteleme/donme alir. **UNVERIFIED (kosulmadi)** — node yok, sayisal dogrulama yapilamadi; cikarim Three.js skinning
  formullerinden yapildi. Onerilen duzeltme: `mesh.bind(skeleton, rig.group.matrixWorld.clone())` ile acik bind matrisi ver,
  ya da bind'i sahneye ekledikten sonra al ve hata durumunda geri alacak sekilde sarmala; en azindan
  `rig.group.matrixWorld` identity degilse iskelet kurmayi reddet.
- **D-5 · DUSUK · `office3d/office3d_layout.js:164`** — `syncSkin` icinde `rig.mover.posePrev = "stand"` yaziliyor: render/sync
  fonksiyonu mover durum makinesini yan etkiyle degistiriyor. Yururken idempotent, ancak poz kaynagi artik iki yerde
  (mover + sync) tutuluyor ve yalniz iskeletli rolde duzeltiliyor; diger rollerde D-223 hatasi suruyor (beyanli).
  Onerilen: duzeltmeyi `office3d_anim.js` icinde tum roller icin yap (donmus dosya -> ayri karar) ya da yan etkiyi
  `syncSkin` disinda, `step` sonrasinda tek yerde uygula.
- **D-6 · DUSUK · `office3d/office3d_layout.js:290-294`** — Iskeletli rol icin klavye mesh'i `scene`'e ekleniyor, `rig.group`
  altina degil; `rig.group` ileride otelemeyecek diye varsayim var (O-3 ile ayni varsayim). Ayrica klavye her
  `loadLayout` cagrisinda yeniden uretilip sahneye ekleniyor; sahne yeniden yuklenirse eski klavyeler temizlenmiyor
  (sizinti riski, UNVERIFIED kosum). Onerilen: klavyeyi `rig.group` altina al ve `rig.keyboard` referansiyla tek sefer uret.

## Kapsam-disi mimari gozlemler (verdict disi, D-24x karar adayi)

- **ORTA (kapsam-disi) · `scripts/ci_verify.sh:50`** — Test satiri PR'in kendi dosyasinda; `pull_request` olayinda workflow ve
  olcum betikleri PR surumudur. Bu master'da zaten mevcut ve beyanli (`CAPABILITY_GAP: ci_tanimi_pr_icinden`); bu PR
  exposure'i ARTIRMIYOR (yeni bir kapi yuzeyi eklemiyor, yalniz bir test satiri ekliyor). D-24x adayi: olcum betiklerinin
  BASE daldan kosulmasi.
- **ORTA (kapsam-disi) · `superagent/03_briefs/D-248_allowlist.json`** — `unfrozen` listesi `scripts/ci_verify.sh` ve
  `scripts/office_verifier_d248.ps1` iceriyor; yani kapinin girdilerini PR'in kendisi yazabiliyor. Bu, D-139'un bilinen
  mimari siniridir (kapi BASE'deki `ci_gate.py` ile kosar, workflow degisikligini yalniz CODEOWNERS durdurur) ve
  `CAPABILITY_GAP: branch_protection_yok` altinda beyanlidir. D-24x adayi: allowlist'in kendisini degistiren PR'a ek
  operator onayi zorunlulugu.
- **DUSUK (kapsam-disi) · `scripts/office3d_d248_test.mjs:124-127`** — Test, `THREE.SkinnedMesh.prototype.bind` ve
  `console.warn`'i gecici olarak yamaliyor ve dongu sonunda geri ariyor; `chk` firlatirsa prototip yamali kalir. Test
  sureci sonunda exit ettigi icin pratik etkisi yok; yine de `try/finally` ile kapatilmasi onerilir.
- **DUSUK (kapsam-disi) · kayit butunlugu** — `D-248_REPORT.md`, `qa_reports/D-248.json`, `qa_reports/D-248-review.json` ve
  `DECISION_LOG.md` satiri bu commit'te YOK; talimat geregi kapanista eklenecek, bulgu sayilmadi. `D-248_PRE_REVIEW.md`
  allowlist'te `unfrozen` olarak duruyor ve r1 kaydini tasiyor; kapanis commit'inde son tur raporuyla degistirilmesi
  zincir isleyisinin normal adimidir (bulgu degil).

## C) Sonuc

YUKSEK: 0 ORTA: 1 DUSUK: 2

Incelenen tam SHA: `5f745c8808b546da25ab966a9b1856768a0eb4ca` (base `origin/master`, onceki inceleme `0a2ff1e9989201527cf89e852ae5dfba32c48202`).

Merge tavsiyesi: **KOSULLU OLUMLU.** YUKSEK bulgu yok; r1'in O-1/O-2/D-4 duzeltmeleri kodda gercekten kapanmis ve
R7'nin uc yeni vakasi (el omuzda, konumsuz mesh, baglama hatasi) hedeflenen yollari olcuyor. Ancak:
(1) `node` bu ortamda bulunmadigi icin R1-R9 kosumu UNVERIFIED — merge, PR'in SON commit'inde `ubuntu` + `windows` + `gate`
job'lari yesil olmadan yapilmamali; (2) O-3 (bind matrisi sahne disi uzayda) merge'i bloklamaz cunku bugun `rig.group`
transformu yok, fakat `rig.group`'a konum/donus veren ilk PR'da YUKSEK'e donusur — takip karari (D-24x) acilmali;
(3) gercek GLB ile operator kabul adimi (`CAPABILITY_GAP: gercek_glb_bulutta_yok`) hala UNVERIFIED, PR aciklamasinda
bu sekilde beyan edilmeli. Korunan yol (`office3d/**`) nedeniyle bagimsiz review kaydi (`qa_reports/D-248-review.json`,
`yuksek=0`) ve `needs-independent-review` etiketi merge oncesi zorunlu.

## D) KANIT

komut: git diff --name-status 0a2ff1e9989201527cf89e852ae5dfba32c48202..5f745c8808b546da25ab966a9b1856768a0eb4ca | exit: 0
komut: git rev-parse HEAD && git log --oneline -3 && git status --short | head -5 | exit: 0
komut: grep -n "group\|position.set\|matrixWorld\|bindMatrix" office3d/office3d_layout.js | head -40 | exit: 0
komut: sed -n '60,175p' office3d/office3d_layout.js | exit: 0
komut: sed -n '190,300p' office3d/office3d_layout.js | exit: 0
komut: node scripts/office3d_d248_test.mjs; echo "EXIT=$?" | exit: 0
komut: grep -n "group\|new THREE.Group\|position.set" office3d/office3d.js | head -30 | exit: 0
komut: sed -n '1,60p' scripts/office3d_d248_test.mjs | exit: 0
komut: sed -n '1,40p' office3d/office3d_layout.js | exit: 0
komut: grep -n "group\|makeCharacter\|new THREE.Group" office3d/office3d_assets.js | head -25 | exit: 0
komut: grep -n "sync\|applyPose\|rig.avatar\|rotation.x" office3d/office3d.js | head -20 | exit: 0
komut: grep -n "pose\|SEAT_Y\|HIP_STAND" office3d/office3d_anim.js | head -30 | exit: 0
komut: grep -n "\.group" office3d/office3d.js office3d/office3d_assets.js | head -20 | exit: 0
komut: sed -n '130,180p' office3d/office3d_assets.js | exit: 0
komut: grep -rn "group\.\(position\|rotation\|scale\)" office3d/*.js | head -20 | exit: 0
komut: grep -n "d248\|office3d_d248" scripts/ci_verify.sh scripts/ci_verify.ps1 | exit: 0
komut: tail -20 scripts/office3d_d248_test.mjs | exit: 0
komut: wc -l office3d/office3d_layout.js office3d/office3d.js scripts/office3d_d248_test.mjs scripts/ci_verify.sh scripts/office_verifier_d248.ps1 | exit: 0
komut: grep -n "part.source\|distanceTo(arm.hand)\|Number.isFinite(total)\|mesh.bind\|rig.group.remove\|catch (error)\|posePrev = \"stand\"" office3d/office3d_layout.js | exit: 0
komut: sed -n '40,60p' office3d/office3d_layout.js | exit: 0

Not: `node scripts/office3d_d248_test.mjs; echo "EXIT=$?"` satirinda kabuk exit kodu 0'dir (echo nedeniyle); ic ice komutun
ciktisi `/bin/sh: 1: node: not found` ve `EXIT=127` olmustur — bu nedenle R1-R9 UNVERIFIED sayilmistir.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
