# D-248 · Bagimsiz FULL_SECURE ON-INCELEME (uygulama oncesi)

## Gercek Durum (kanita bagli)

Incelenen commit: `d038e3fe18e53939baae79094b4f56c60d81027e` (base `origin/master`). Diff 3 dosya / +253 satir:
`scripts/office_verifier_d248.ps1` (yeni, 121 satir), `superagent/03_briefs/D-248_BRIEF.md` (78), `D-248_allowlist.json` (54).
Kod, test, rapor, QA dosyasi YOK — bu turda olculen sey TASARIM + TEHDIT + TEST tanimi ve allowlist'tir. Eksik kod/rapor/QA bulgu sayilmadi.

Olculen gercekler:
- `office3d/office3d_layout.js` 77 satir. `bindActor` (5-35): prosedurel iskelet `rig.hips.visible = false` (19) ile gizleniyor, GLB `rig.group`a ekleniyor (21), `rig.targets` actor mesh'lerinden dolduruluyor (10-15), durum halkasi rengi `rig.body.material.color`dan kopyalaniyor (25, 52).
- `liveTarget` (37-46) master'da `IN_PROGRESS` icin TUM rollerde "sandalye yani, ayakta" donduruyor (41-45); `targetFor` ise `IN_PROGRESS` icin sandalye merkezi + `pose:"sit"` (anim.js:24).
- `seatOf` (anim.js:18) = `{x: dx, z: dz - SEAT_BACK}`; `makeChair` AYNI `seatOf`u kullaniyor (assets.js:44-45) → brief TASARIM 5'teki "hedef = sandalyenin kendisi" iddiasi geometriyle TUTARLI. Masa ayak izi `DESK_D/2 = 0.4`, koltuk `dz-0.6` → koltuk masa dikdortgeninin DISINDA; sandalye `blocked` listesinde degil (office3d.js:116 yalniz deskRects + 3 bolme) → A* ile celiski YOK, koltuk hedefi erisilebilir.
- `applyPose` (anim.js:125-181) aci uretiyor AMA ayni zamanda TRANSLATION yaziyor: `rig.hips.position.y = lerp(HIP_STAND, SEAT_Y, sitFr)` (157), `rig.torso.position.y += bob` (177), `rig.avatar.position.y = -HIP_BOB*...` (151) / `= 0` (170).
- `tick` (office3d.js:120-129) bugun GLB'ye yalniz `torso.rotation.x/z` kopyaliyor (126-127).
- Prosedurel hiyerarsi: `group → hips → {thigh → knee, torso → shoulder → elbow}` (assets.js:137-176). Brief TASARIM 2'deki kemik listesi (kalca, uyluk, diz, gövde, omuz, dirsek) bu hiyerarsiyle TUTARLI.
- `setTarget` (anim.js:61-67): `posing=0` yalniz `poseChanged && samePos` ya da `wasSit` durumunda; stand→sit gecisinde poz hemen tamamlanir.
- `scripts/office_verifier_d248.ps1`, `office_verifier_d139.ps1`in bayt kopyasi: `diff` yalniz satir 1 (baslik) ve satir 8 (`$did`) farkini gosteriyor → allowlist'teki "yalniz karar kimligi degisir" beyani DOGRU.
- `scripts/ci_verify.sh` 77 satir; node testleri 52-53 (`astar`, `d223`). `scripts/ci_verify.ps1` icinde `node`/`.mjs`/`d223` gecmiyor → yeni test yalniz ubuntu job'unda kosacak (mevcut d223 deseniyle ayni).
- `scripts/ci_gate.py`: DECISION_LOG yalniz append-only ise kapanis yolu (275, 520); head'de `D-NNN` satiri yoksa karar KAPANMAMIS (467). `scripts/ci_protected_paths.txt` icinde `office3d/**` ve `scripts/**` var → bu PR korunan yola dokunuyor, bagimsiz review kaydi zorunlu.
- `DECISION_LOG.md` icinde D-247 satiri YOK, `superagent/03_briefs/` altinda D-247 dosyasi YOK (grep + ls). Brief'in "D-247 baska bir konu icin aday yazildi" gerekcesi repoda artefaktla dogrulanamiyor.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: verifier'in olctugu sey daraltilir | `scripts/office_verifier_d248.ps1:1-121` | d139 bayt kopyasi (olculdu: 2 satir fark); frozen olcumu `ci_gate.py --frozen-only`e delege (58-70) | Dusuk: kopya dogru; `tests` listesinde yalniz `journal_sha_unchanged` var → R1-R9'u verifier OLCMUYOR (D-2) |
| Kapinin girdilerini PR yaziyor: olcum betigi | `scripts/ci_verify.sh` (allowlist unfrozen, kapsam "tek satir") | `scripts/**` korunan yol → bagimsiz review kaydi sart | Orta: "tek satir" iddiasi MEKANIK olculmuyor (kapsam-disi, G-1) |
| Donmus dosya gorunmeden degisir | `office3d/office3d_anim.js`, `office3d/serve.py`, `office3d_isometric.js` | allowlist'te yok; `ci_gate.frozen_violations` harf duyarli, `--no-renames` | Dusuk: kapsam dogru; `office3d/**` korunan yol oldugu icin review kaydi da zorunlu |
| Kullanici makinesinde istenmeyen kod | `office3d/office3d_layout.js` (buildSkin), `office3d.js` (tick) | Yeni ag istegi/paket/rota yok (TASARIM 1); vendor r169 yerel | Dusuk: yalniz bellek ici geometri; vertex/agirlik dongusu ana is parcacigini bloke edebilir, brief'te esik SAYISI yok (D-3) |
| Gizli deger sizmasi | `office3d/**` (viewer token tasir) | Token bu PR'da degismiyor; yeni dosya yok | Dusuk |
| Kayit butunlugu: review/verify kaydi | `qa_reports/D-248-review.json`, `D-248_INDEPENDENT_REVIEW.md` (allowlist'te) | `ci_gate` `reviewer != builder`, `report_sha256`, `reviewed_sha` ataligi, kapanis yolu disi degisiklik = delta review | Orta: kayit kokenini kapi mekanik kanitlayamaz (beyanli `review_provenance` gap'i) |
| Sahte kabul: sentetik mesh sonucu gercek model gibi yazilir | `D-248_BRIEF.md` R1-R10 + CAPABILITY_GAPS | Gap acikca beyan edilmis; R10 gercek model istiyor | Orta: R10 ile gap celisiyor (O-5) |
| Anim/determinizm: poz yalniz olay+tick'ten mi | `office3d_anim.js:125-181`, `office3d.js:120-129` | Pozisyon `mover` (dt) ile, gorunum `clock` ile ayrilmis; `idle_sway_wall_clock` gap'i beyanli (anim.js:238) | Orta: `rig.sync()` tasarimi translation'i kapsamiyor (O-1) |

## B) Bulgular

### O-1 · ORTA · `office3d/office3d_anim.js:157,170,177` + `D-248_BRIEF.md` TASARIM 3
Senaryo: Brief "açılar tek kaynaktan gelir: `applyPose` rig'i günceller, `rig.sync()` aynı açıları kemiklere kopyalar" diyor. Ama oturma pozu yalniz aci degil: kalca dususu `rig.hips.position.y = lerp(HIP_STAND, SEAT_Y, sitFr)` (157), govde bob'u `rig.torso.position.y += ...` (177) ve yurume inisi `rig.avatar.position.y` (151/170) TRANSLATION olarak yaziliyor. `sync()` yalniz aci kopyalarsa iskeletli GLB sandalyeye INMEZ; R3 ("otururken kalca sandalye yuksekliginde") ve R4 ("eller klavye hizasinda") tasarim geregi ulasilamaz olur. Ters tarafta, `sync()` kok kemigin konumunu da yazarsa `rig.avatar.position.y` ile cift transform olusur (avatar GLB kokü + kemik).
Onerilen duzeltme: Brief'e acik madde ekle — `sync()` kok kemigin (hips) KONUMUNU da kopyalar; iskeletli avatarda `rig.avatar.position.y` daima 0'a sabitlenir (cift transform yasak); R3/R4 bu iki kurala baglanir. (UNVERIFIED — kosulmadi; kod henuz yok.)

### O-2 · ORTA · `office3d/office3d_anim.js:61-67,133-137` + `D-248_BRIEF.md` TASARIM 5
Senaryo: Iskeletli rolde `IN_PROGRESS` hedefi sandalyenin kendisi + `pose:"sit"` olacak. Karakter sandalyenin YANINDA ayakta dururken hedef degisince `setTarget` icinde `poseChanged=true`, `samePos=false`, `wasSit=false` → `m.posing` 1 kalir, `sitFr` aninda 1 olur. Sonuc: karakter sandalyeye AYAKTA YURUMESI gerekirken tam oturmus pozda yurur (bacak dongusu `moving` dalinda oldugu icin ayakta sallanir ama govde/kalca oturmus yukseklikte kayar). R6 yalniz KALKMA sirasini koruyor; OTURMA sirasi tanimsiz.
Onerilen duzeltme: Tasarima "oturma sirasi" ekle: hedef sandalye ise once ayakta yuru (`pose:"stand"` hedefi), varista `setTarget` ile `pose:"sit"` (yerinde poz gecisi, `samePos=true` → `posing=0`). R6'yi simetrik hale getir: "oturma bitene kadar yer degismez". (UNVERIFIED — kosulmadi.)

### O-3 · ORTA · `office3d/office3d_layout.js:32,37-46` + `office3d/office3d.js:113-117`
Senaryo: `liveTarget` hem `bindActor` aninda (layout.js:32) hem `applyStatus`ta (office3d.js:116) cagriliyor. Iskelet kurulumu model yuklendikten SONRA tamamlanacagi icin, o an state zaten `IN_PROGRESS` ise mover eski (ayakta, yan) hedefte kalir; bir sonraki durum degisimine kadar karakter sandalyeye oturmaz. Brief TASARIM 6 "kurulum bitmeden sahne degismez" diyor ama kurulum BITINCE hedefin yeniden atanacagini soylemiyor.
Onerilen duzeltme: Tasarima ekle — iskelet kurulduktan sonra `setTarget(rig.mover, liveTarget(rig, rig.state, slot), nav)` yeniden cagrilir (veya `applyStatus` zorlanir); R7/R8 bu yeniden hedeflemeyi olcer. (UNVERIFIED — kosulmadi.)

### O-4 · ORTA · `office3d/office3d.js:228-229` + `office3d/office3d_layout.js:10-15,21`
Senaryo: Tiklama `raycaster.intersectObjects(targets, false)` ile calisiyor; `targets` = `rig.targets` (bindActor'ta actor mesh'lerinden dolduruluyor). `buildSkin` rijit mesh'leri sahneden kaldirip yerine `SkinnedMesh` koyarsa `rig.targets` icindeki eski mesh referanslari sahnede OLMAYAN nesneler olur → raycast karakteri bulamaz, tiklama ve rol menusu sessizce bozulur. Brief TASARIM 7 yalniz "yeni mesh `rig.targets` içine girer" diyor; eski kayitlarin TEMIZLENMESINI soylemiyor.
Onerilen duzeltme: Tasarima ekle — `buildSkin` basarili olursa `rig.targets` sifirlanip yalniz yeni `SkinnedMesh` ile doldurulur, eski rijit mesh'ler `rig.group`tan cikarilir; R7 testi raycast'i (veya `rig.targets` icerigini) olcer. (UNVERIFIED — kosulmadi.)

### O-5 · ORTA · `D-248_BRIEF.md` SELF-TEST R10 vs CAPABILITY_GAPS
Senaryo: R10 "Tarayıcıda çekilen video: sentetik modelle bulutta, gerçek modelle PC geldiğinde" bir SELF-TEST olarak listelenmis; ayni brief'in gap'i "Modeller Git dışında, yalnız kullanıcının PC'sinde ... gerçek modelle ölçülmeden PR açılmaz" diyor. Bulut builder gerçek modeli olcemedigi icin R10 ya karsilanamaz ya da "karsilandi" diye beyan edilir — ikincisi kayit butunlugu riski (olculmemis kabul).
Onerilen duzeltme: R10'u self-test listesinden cikar, "OPERATOR KABUL ADIMI (merge oncesi, kullanici PC'sinde)" basligina tasi; PR kapanisinda R10 icin `UNVERIFIED` etiketi zorunlu olsun. (UNVERIFIED — kosulmadi.)

### D-1 · DUSUK · `office3d/office3d_layout.js:19,25,52` + `office3d/office3d.js:107`
Senaryo: `rig.hips.visible = false` prosedurel govdeyi gizliyor; `paint()` durum rengini/opakligini `rig.body.material` uzerinden yaziyor (office3d.js:107) — yani GLB avatarin durum rengi geri bildirimi kaybolur. Halka rengi de `rig.body.material.color`dan kopyalandigi icin (layout.js:52) halka dogru kalir, ama avatarin kendisi renk/opaklik degistirmez. Brief TASARIM 7 "malzeme korunur" diyor; hangi malzemenin (GLB mi prosedurel mi) kastedildigi belirsiz.
Onerilen duzeltme: Tasarimda acikca yaz — durum rengi GLB mesh malzemelerine uygulanir (veya bilincli olarak yalniz halka ile verilir ve bu bir kabul notu olarak brief'e girer). (UNVERIFIED — kosulmadi.)

### D-2 · DUSUK · `D-248_allowlist.json:50-52` + `scripts/ci_verify.ps1:48-60`
Senaryo: `tests` listesi yalniz `journal_sha_unchanged` iceriyor; yeni `scripts/office3d_d248_test.mjs` yalniz `ci_verify.sh` (ubuntu) icinde kosacak, `ci_verify.ps1` (windows) icinde node testi yok. Windows job'u verifier'i `-DryRun` kosturdugunde R1-R9 olculmemis olur; iki OS'ta farkli olcum derinligi olusur (mevcut d223 deseniyle ayni, yani yeni bir zayiflatma degil).
Onerilen duzeltme: Kabul edilebilir; brief'e "R1-R9 yalniz ubuntu job'unda olculur" notu eklenmesi kayit netligi icin yeterli. (UNVERIFIED — kosulmadi.)

### D-3 · DUSUK · `D-248_BRIEF.md` TRAP LISTESI 1. madde
Senaryo: "Bozuk ya da çok büyük modelle tarayıcı kilitlenmesi: köşe üst sınırı ve rijit davranışa dönüş" deniyor ama SOMUT esik yok (kose sayisi, sure, bellek). TASARIM 6 "köşe üst sınırı aşımı" diyor, sayi vermiyor. Uygulamada sinir keyfi secilirse R7 testi sinir-disi modeli olcemez.
Onerilen duzeltme: Brief'e sayisal esik yaz (orn. `<= 200000` kose, `buildSkin` suresi `< 50 ms`) ve R7'yi bu esige bagla. (UNVERIFIED — kosulmadi.)

## Kapsam-disi mimari gozlemler (D-24x karar adaylari)

- G-1 · ORTA · `scripts/ci_verify.sh` PR'in kendi surumudur; "tek satir" gibi kapsam iddialari mekanik olculmuyor. Master'da zaten mevcut (`ci_tanimi_pr_icinden` gap'i), bu PR exposure'i artirmiyor → verdict disi. D-24x adayi: `ci_verify.sh` degisikligini satir-diff ile raporlayan bir kapi kontrolu.
- G-2 · ORTA · Review kaydinin kokeni (`review_provenance`) mekanik kanitlanamiyor; D-220 sonrasi capa operator merge karari. Bu PR'da yeni bir zayiflatma yok. D-24x adayi: D-222.
- G-3 · DUSUK · `DECISION_LOG.md`de D-247 satiri ve `D-247_*` artefakti yok; brief'in "D-247 atlandi" gerekcesi repoda dogrulanamiyor. Karar numarasi hijyeni icin D-24x adayi: atlanan ID'lerin gerekcesini DECISION_LOG'a yazma kurali.
- G-4 · DUSUK · Windows job'u node testlerini kosmuyor (d223 dahil); iki OS arasinda olcum asimetrisi yapisal. D-24x adayi: `ci_verify.ps1`e node test kosucusu.

## C) Sonuc

YUKSEK: 0 ORTA: 5 DUSUK: 3

Uygulamaya gecilebilir mi: **KOSULLU EVET** — tasarim cekirdegi (iskelet kurma, `seatOf`/sandalye hizasi, A* uyumu, prosedurel hiyerarsi, allowlist darligi, verifier kopyasinin bayt dogrulugu) saglam ve YUKSEK bulgu yok. Ancak O-1 (translation'in `sync()` kapsamina alinmasi + cift transform yasagi), O-2 (oturma sirasi), O-3 (kurulum sonrasi yeniden hedefleme) ve O-4 (`rig.targets` temizligi) brief'e yazilmadan uygulamaya gecilmemeli; aksi halde R3/R4/R6/R7 testleri tasarim geregi yanlis seyi olcer. O-5 ve D-3 icin brief metin duzeltmesi yeterli. Bu bir on-inceleme oldugu icin merge karari yoktur; uygulama sonrasi ayri bir bagimsiz review (korunan yol `office3d/**`) zorunludur.

## D) KANIT

komut: wc -l office3d/office3d_layout.js office3d/office3d.js office3d/office3d_anim.js office3d/office3d_isometric.js office3d/serve.py | exit: 0
komut: grep -n "bindActor\|liveTarget\|rig\.\|targets\|applyPose\|sync" office3d/office3d_layout.js | head -80 | exit: 0
komut: sed -n '1,77p' office3d/office3d_layout.js | exit: 0
komut: grep -n "export function\|export const\|pose\|chair\|seat\|slot" office3d/office3d_anim.js | head -60 | exit: 0
komut: grep -n "tick\|rig\.\|avatar\|nav\|path\|setTarget\|step(\|inDesk\|rectBlocked" office3d/office3d.js | head -60 | exit: 0
komut: grep -n "frozen-only\|frozen_only\|allowlist\|unfrozen\|ci_verify\|protected\|--base" scripts/ci_gate.py | head -60 | exit: 0
komut: sed -n '119,160p' office3d/office3d.js | exit: 0
komut: sed -n '125,190p' office3d/office3d_anim.js | exit: 0
komut: sed -n '36,60p;92,124p' office3d/office3d_anim.js | exit: 0
komut: sed -n '60,118p' office3d/office3d.js | exit: 0
komut: grep -n "targets\|Raycaster\|intersect\|userData.role\|pointerdown" office3d/office3d.js | exit: 0
komut: wc -l scripts/ci_verify.sh | exit: 0
komut: grep -n "makeChair" -A 12 office3d/office3d_scene.js | head -30 | exit: 1
komut: sed -n '1,77p' scripts/ci_verify.sh | exit: 0
komut: ls office3d && grep -rn "makeChair\|seatOf\|SEAT_BACK" office3d/*.js | head -20 | exit: 0
komut: grep -n "idle sway\|sin(clock\|avatar.position.y\|hips.position.y" office3d/office3d_anim.js | exit: 0
komut: grep -n "d223\|astar\|\.mjs\|node " scripts/ci_verify.ps1 | head -20 | exit: 0
komut: grep -n "makeCharacter" -A 28 office3d/office3d_assets.js | head -40 | exit: 0
komut: grep -n "node\|mjs\|d223\|astar" scripts/ci_verify.ps1 | head -20 | exit: 0
komut: sed -n '165,182p' office3d/office3d_assets.js; grep -n "seatOf\|position.set\|instances" office3d/layout/layout.js | head -20 | exit: 0
komut: diff <(sed 's/D-248/D-139/g' scripts/office_verifier_d248.ps1) scripts/office_verifier_d139.ps1 | exit: 2
komut: grep -n "D-247\|D-248" superagent/00_charter/DECISION_LOG.md | exit: 1
komut: grep -n "node\|mjs\|d223\|astar\|self-test" scripts/ci_verify.ps1 | head -25 | exit: 0
komut: diff scripts/office_verifier_d139.ps1 scripts/office_verifier_d248.ps1 | head -30 | exit: 0
komut: ls superagent/03_briefs | grep "D-24"; grep -n "D-24" superagent/00_charter/DECISION_LOG.md | tail -6 | exit: 0
komut: grep -n "DECISION_LOG\|closure\|kapanis\|append" scripts/ci_gate.py | head -30 | exit: 0
komut: cat scripts/ci_protected_paths.txt | exit: 0

Not: `diff <(sed ...)` denemesi kabuk tarafindan reddedildi (exit 2, process substitution yok); yerine duz `diff` kosuldu ve verifier kopyasi elle dogrulandi. `python3 scripts/verifier_copy_check.py` salt-okunur kuralina takildigi icin KOSULMADI.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
