# D-225 DELTA GUVENLIK INCELEMESI — 2927bc8691548849daf4556c3d27ee7ee8b03069

## Gercek Durum (kanita bagli)

Delta araligi `dc452f17d197636b92b50abfb9c3724e293dffff..2927bc8691548849daf4556c3d27ee7ee8b03069` yalniz IKI dosya degistiriyor:

- `scripts/ci_protected_paths.txt` — tek satir ekleme: `tools/office_pilot.py` (satir 16).
- `superagent/03_briefs/D-225_allowlist.json` — `scripts/ci_protected_paths.txt` `unfrozen` listesine + `unfreeze_scope` + `limits: 40` eklendi; dosya sonu newline kaldirildi.

PR aciklamasindaki "regex duzeltmesi" bu deltada YOK: `tools/office_pilot.py` ve `tools/test_office_pilot.py` icin `git diff` cikti bos (exit 0). Yani `SESSION = re.compile(r"(?:devin-)?[a-f0-9]{32}")` (tools/office_pilot.py:19) onceki commit `dc452f17`'de girmis; bu delta yalniz kapi girdisi + kayit duzeltmesi.

Kapi davranisi olculdu: `scripts/ci_gate.py:448-450` korunan listeyi once `origin/master`'dan (`trusted`), yoksa base'den, o da yoksa head'den (BOOTSTRAP) okuyor. `origin/master`'da `office_pilot` YOK (`grep -c` = 0, exit 1) → bu PR'in kendi kapi degerlendirmesinde eklenen satir HENUZ etkisiz; etkisi merge sonrasi baslar. `scripts/ci_gate.py:457` her degisen yolu `is_protected` ile olcuyor; `scripts/**` korunan desen oldugu icin `ci_protected_paths.txt`'in kendisi de korunan yol → bu PR `check_review`'a giriyor (`scripts/ci_gate.py:467`). `D-225-review.json` agacta YOK (`git ls-tree` cikti: yalniz D-225.json) → kapi bu PR'da KIRMIZI kalmali (fail-closed, dogru davranis).

`tools/office_pilot.py` 408 satir (limit 420), `tools/test_office_pilot.py` 550 (limit 570), `scripts/office_verifier_d225.ps1` 113 (limit 135), `DECISION_LOG.md` 301 (limit 330), `ci_protected_paths.txt` 31 (limit 40) — limitler asilmamis.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi girdisini PR'in kendisi yazmasi (allowlist) | superagent/03_briefs/D-225_allowlist.json:11 (ci_protected_paths.txt unfrozen) + scripts/ci_gate.py:433 (allowlist head'den okunur) | Korunan liste base/origin-master'dan okunur (ci_gate.py:448); scripts/** korunan desen (ci_protected_paths.txt:6) → review kaydi zorunlu | Allowlist herhangi bir korunan yolu "unfrozen" ilan edebilir; kapi bunu reddetmiyor. Tek backstop review kaydi |
| Korunan listenin kucultulmesi | scripts/ci_protected_paths.txt:4-31 | Regresyon listesi icin "kuculemez" olcumu var (ci_gate.py:415-418); korunan liste icin YOK | `tools/role_gate.py`/`tools/office_control.py` satiri silinirse gelecekteki kontrol-duzlemi PR'lari review'suz gecebilir |
| Review kaydinin builder tarafindan yazilmasi | D-225_allowlist.json:16-17 (review.json + INDEPENDENT_REVIEW unfrozen) | `reviewer != builder`, `report_sha256`, `reviewed_sha` ataligi (ci_gate.py check_review) | Koken mekanik kanitlanamaz — beyan edilmis [CAPABILITY_GAP: review_provenance] (D-220) |
| Testlerin zayiflatilmasi | tools/test_office_pilot.py (korunan listede YOK) + scripts/ci_regression.txt (office_pilot kaydi YOK, grep exit 1) | Yalniz allowlist uyeligi | Self-test tabani olmadigi icin test silme/zayiflatma mekanik olarak yakalanmaz |
| Sahte/gevsek oturum kimligi | tools/office_pilot.py:19, 73, 140, 205, 396 | `SESSION.fullmatch` her kullanimda; uzunluk/alfabe sabit (32 hex), yalniz onek istege bagli | Kabul edilebilir; `search/match` kullanimi yok (grep ile dogrulandi) |
| Kullanici makinesinde kod / sizinti | delta: yeni subprocess/token/egress/CORS yok | Degisen dosyalar veri/dokuman/liste | Yok (bu deltada) |
| Kayit butunlugu (DECISION_LOG/journal) | superagent/00_charter/DECISION_LOG.md (deltada degismedi, diff bos) | `append_only` olcumu (ci_gate.py:458) | D-225 satiri henuz eklenmemis — operator adimi bekliyor |

## B) Bulgular

### Onceki bulgu durumlari

**Y-1 (onceki: `tools/office_pilot.py` korunan yolda degil) — KAPANDI (kismi kapsam).**
Kanit: `scripts/ci_protected_paths.txt:16` → `tools/office_pilot.py`. Ancak ayni modulun test dosyasi `tools/test_office_pilot.py` listeye EKLENMEDI (karsilastir: `tools/test_agent_runner.py` satir 15 listede). Kapanis merge sonrasi yururluge girer (kapi listeyi origin/master'dan okur, ci_gate.py:448).

**Diger onceki bulgular (allowlist'in kendini yetkilendirmesi, operator_only zorlanmamasi) — ACIK.** Asagida O-1/O-2 olarak yeniden numaralandi; bu delta onlari kapatmiyor, aksine allowlist'e yeni bir kapi-girdisi satiri ekleyerek deseni genisletiyor.

### Yeni bulgular

**O-1 · ORTA · scripts/ci_protected_paths.txt:16 + superagent/03_briefs/D-225_allowlist.json:11 + scripts/ci_gate.py:433**
Senaryo: Kapi, frozen kontrolunde PR'in KENDI allowlist'ini (head'den) kullaniyor (`frozen_violations(..., al.get("unfrozen", []))`). Bu PR, kapi girdisi olan `scripts/ci_protected_paths.txt`'i kendi allowlist'ine "unfrozen" yazarak degistiriyor. Ayni desenle bir sonraki PR, korunan listeden satir SILEBILIR; kapi korunan liste icin monotonluk (yalniz buyume) olcumu yapmiyor — regresyon listesi icin yapilan bu olcum (ci_gate.py:415-418) korunan liste icin yok. Tek backstop `check_review` (ci_gate.py:467) ve operator merge'i.
Duzeltme: `ci_gate.py`'ye korunan liste icin "base'in alt kumesi olamaz / satir silinemez" olcumu ekle; allowlist `unfrozen` icine korunan desenle eslesen yol yazilmasini reddet (allowlist kendini yetkilendiremesin).
Not: Bu bulgu deltayla YENI GIRMEDI (yapisal, onceden var); delta yalniz deseni gorunur kiliyor. YUKSEK'e yukselme kosulu: review kaydinin builder tarafindan yazilmasi (O-2) ile birlestiginde kapi yesil + koruma kucultulmus olur.

**O-2 · ORTA · superagent/03_briefs/D-225_allowlist.json:16-17 + scripts/ci_gate.py (operator_only islenmiyor)**
Senaryo: Allowlist `operator_only` alaninda `D-225-review.json`, `D-225_INDEPENDENT_REVIEW.md`, `DECISION_LOG.md` "yalniz operator" ilan ediliyor; ancak ayni yollar `unfrozen` listesinde de duruyor ve `ci_gate.py` icinde `operator_only` anahtarini okuyan HICBIR satir yok (grep: allowlist/protected_paths/unfrozen disinda eslesme yok). Yani "operator-only" beyani mekanik karsiligi olmayan deklarasyondur; builder review kaydini kendisi yazip commit edebilir (D-220 ile kabul edilmis, ama burada allowlist bunu kolaylastiriyor).
Duzeltme: `operator_only` ile `unfrozen` kesisimini kapi REDDETSIN; review.json/INDEPENDENT_REVIEW yollari allowlist `unfrozen`'dan cikarilsin.

**O-3 · ORTA · tools/test_office_pilot.py (korunan listede yok) + scripts/ci_regression.txt (office_pilot kaydi yok)**
Senaryo: `tools/office_pilot.py` artik korunuyor ama testi korunmuyor ve `ci_regression.txt`'te `office_pilot` asgari self-test sayisi tanimli degil (`grep -n office_pilot scripts/ci_regression.txt` → exit 1, bos). Bir PR `test_office_pilot.py`'den `test_bare_session_id` dahil vakalari silebilir; kapi regresyon tabaninda dusus gormez, korunan yol uyarisi da cikmaz → davranis sessizce zayiflar.
Duzeltme: `tools/test_office_pilot.py` korunan listeye, `office_pilot <N>` satiri `ci_regression.txt`'e eklensin (test_agent_runner.py ile simetrik).

**D-1 · DUSUK · superagent/03_briefs/D-225_allowlist.json:48-50**
`tests` listesi yalniz `journal_sha_unchanged` iceriyor; brief'te tanimlanan yeni vaka `test_bare_session_id` listede yok. Kapi bu alani olcmuyor ama beyan eksik.
Duzeltme: `tests` listesine `test_bare_session_id` ekle.

**D-2 · DUSUK · superagent/03_briefs/D-225_allowlist.json (dosya sonu)**
`\ No newline at end of file` — JSON gecerli, islevsel etki yok; diff gurultusu ve bazi araclar icin tutarsizlik.
Duzeltme: newline geri ekle.

**D-3 · DUSUK · superagent/03_briefs/D-225_allowlist.json:31 (`unfreeze_scope` metni)**
`unfreeze_scope` "Tek satir ekleme" diyor ama kapi yalniz yol uyeligini olcuyor (ci_gate.py:433-435), kapsam metnini olcmuyor. Beyan ile mekanik kontrol arasinda bosluk; O-1 ile birlesince "tek satir ekleme" beyani altinda satir silme mumkun.
Duzeltme: O-1'deki monotonluk olcumu bu boslugu da kapatir.

**UNVERIFIED (kosulmadi) · scripts/office_verifier_d225.ps1**
`diff <(sed 's/D-225/D-139/g' ...) scripts/office_verifier_d139.ps1` komutu bu kabukta calismadi (exit 2, `/bin/sh: Syntax error`), bu yuzden sablonla bayt-esitligi DOGRULANMADI. Risk sinirli: kapi, yeni verifier dosyasini yalniz sablonla esitse "korunan degil" sayiyor (ci_gate.py:459-461); sapma varsa dosya korunan sayilir → review zorunlu olur (fail-closed). Yani sapma kapiyi ATLATMAZ, yalniz review gerektirir.

**UNVERIFIED (kosulmadi) · REVIEWER_REGISTRY.json**
`check_review`'in `kritik: true` kimlik, `session_url` deseni ve `report_sha256` esitligini gercekten uyguladigi bu turda okunmadi (tur siniri). D-225-review.json henuz agacta olmadigi icin bu PR'da pratikte devreye girmiyor.

## C) Sonuc

`YUKSEK: 0 ORTA: 3 DUSUK: 3`

Incelenen tam SHA: `2927bc8691548849daf4556c3d27ee7ee8b03069` (base: `origin/master`; delta tabani `dc452f17d197636b92b50abfb9c3724e293dffff`).

Merge tavsiyesi: **KOSULLU — su an merge edilmemeli.**
1. `superagent/04_docs_memory_context/qa_reports/D-225-review.json` + `superagent/03_briefs/D-225_INDEPENDENT_REVIEW.md` eklenmeden `gate` job'u kirmizi kalmali (bu PR korunan yola dokunuyor: `scripts/**`). Bu kayitlar eklendiginde DELTA REVIEW tamamlanmis olur; allowlist/korunan liste review sonrasi degistigi icin onceki review tek basina gecersiz.
2. O-1 ve O-2 kapatilmadan (allowlist'in korunan yolu "unfrozen" ilan etmesi + `operator_only` zorlanmamasi) bu PR'in kendisi bir kapi-atlatma sablonu olarak kalir; en azindan `ci_protected_paths.txt` satirinin allowlist `unfrozen`'dan cikarilmasi ve kapiya korunan-liste monotonluk olcumu eklenmesi onerilir.
3. O-3 (test dosyasi korunmuyor + regresyon tabani yok) ayri bir PR'da kapatilmali; bu PR'i bloke etmez ama `office_pilot` korunan modul oldugu icin oncelikli.
4. D-1/D-2/D-3 kozmetik; ayni PR'da duzeltilebilir.

## D) KANIT

komut: git diff --name-status dc452f17d197636b92b50abfb9c3724e293dffff..2927bc8691548849daf4556c3d27ee7ee8b03069 | exit: 0
komut: git diff dc452f17d197636b92b50abfb9c3724e293dffff..2927bc8691548849daf4556c3d27ee7ee8b03069 -- tools/office_pilot.py tools/test_office_pilot.py | exit: 0
komut: grep -n "allowlist\|protected_paths\|unfrozen" scripts/ci_gate.py | exit: 0
komut: grep -n "SESSION\|session_id" tools/office_pilot.py | exit: 0
komut: grep -n "PROTECTED\|def is_protected\|pats" scripts/ci_gate.py | exit: 0
komut: cat -n scripts/ci_protected_paths.txt | exit: 0
komut: grep -n "kucul\|shrink\|regresyon\|regression" scripts/ci_gate.py | exit: 0
komut: git ls-tree -r --name-only 2927bc8691548849daf4556c3d27ee7ee8b03069 | grep -i "D-225\|DECISION_LOG" | exit: 0
komut: git show origin/master:scripts/ci_protected_paths.txt | grep -c office_pilot | exit: 1
komut: sed -n '440,470p' scripts/ci_gate.py | exit: 0
komut: grep -n "office_pilot" scripts/ci_regression.txt | exit: 1
komut: git diff dc452f17d197636b92b50abfb9c3724e293dffff..2927bc8691548849daf4556c3d27ee7ee8b03069 -- superagent/00_charter/DECISION_LOG.md | head -20 | exit: 0
komut: diff <(sed 's/D-225/D-139/g' scripts/office_verifier_d225.ps1) scripts/office_verifier_d139.ps1 | head -20 | exit: 2
komut: wc -l tools/office_pilot.py tools/test_office_pilot.py scripts/office_verifier_d225.ps1 superagent/00_charter/DECISION_LOG.md scripts/ci_protected_paths.txt | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
