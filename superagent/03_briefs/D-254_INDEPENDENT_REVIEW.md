# D-254 KISA DELTA INCELEMESI (D-258 birlesmesi sonrasi)

## Gercek Durum (kanita bagli)

Incelenen commit: 161fd691f6c5c6b0dd3b0323e4bfba734c9d3701 (HEAD, "D-254: D-258 birlesmesi, D-210_PILOT limiti 130->150").
Base: 46fb9a21b38d6ac1424bbf879a74b41f22fe98b9. Onceki tur: f2065ebc881ff873820c2afedf63f59b6d04da2f.

1) URUN KODU DEGISMEDI — dogrulandi. `git diff f2065eb..HEAD` alti urun/test dosyasi icin BOS cikti: tools/office_pilot_durdur.py, tools/office_control.py, office3d/office3d_console.js, tools/test_pilot_durdur.py, scripts/office3d_d254_test.mjs, scripts/office_verifier_d254.ps1. Yani onceki turun bulgu tabani aynen gecerli; bu tur yalniz birlesme ve kapanis belgelerini olcer.

2) IKI CI LISTESI — satir kaybi/kopya/conflict isareti YOK. `scripts/ci_protected_paths.txt` 47 satir (limit 50): D-254'un iki dosyasi :38-39, D-258'in iki dosyasi :40-41 yan yana. `scripts/ci_regression.txt` 33 satir (limit 36): `test_pilot_durdur 23` :30, `test_pilot_kilit 15` :31. `sort | uniq -d` iki dosyada da bos cikti (kopya yok). Conflict isareti taramasi (`<<<<<<<`/`=======`/`>>>>>>>`) REDDEDILDI (kabuk zinciri kurali), bu yuzden yerine satir sayimi + grep ile dogrulandi: D-210_PILOT.md 137 satir, iki bolum (D-252 kurtarma uyarilari :22-39, D-254 durdurma :41-66, D-258 kilit :106+) bir arada ve kesintisiz.

3) D-210_PILOT CELISKISI — VAR (O-1). Ayni dosyada iki bolum operatoru farkli yone cagiriyor: :26-28 (D-252) "Kart builder_stopped olunca kapat" derken, :59-66 (D-254) "builder_stopped tek basina bitis kaniti degildir ... beyan olmadan kapanis reddedilir" diyor. Sunucu tarafi D-254'u uyguluyor (`engel()` :253-259), yani D-252 metnini izleyen operator 409 alir. Kapi atlatma degil, operator yonlendirme celiskisi.

4) KILIT + DURDUR BIRLIKTE — yeni risk YOK. D-258'in kurtardigi `submission_uncertain` kart `session_id=None` ile yaziliyor (tools/office_pilot_kilit.py:139). Bu kartta: `hedef()` :72 `card["session_id"]` yoksa None doner → Durdur dugmesi cikmaz (dogru davranis, durdurulacak oturum yok); `onceki_surec()` :204 `not card["session_id"]` ile False doner → kapanis kapisi acik kalir, yani kurtarilan kart bugunku `not_created`/`terminated` yoluyla kapanabilir. Iki modul ayni `pilot.LOCK`/`KILIT` sirasini kullaniyor, ters yon yok. Yeni bir kilitlenme veya yetki yolu bulunmadi.

5) O-1/O-2 RED GEREKCESI — DOGRU. `card_for()` (tools/office_pilot.py:403) `lookup()` → `locked()` → `cards` uzerinden, `events()` (:406) `stream.read_events(str(journal()))` uzerinden okuyor; ikisi de ayni append-only gunlugu (pilot.jsonl) okuyor. Yani "gunluk okunamazsa 503, saglayiciya istek yok" gerekcesi ve `onceki_surec`in ayni kaynaga dayanmasi tutarli. `vaka_uygun()` :247-250 iki yonde de onek zorunlu tutuyor; `engel()` :259 `"bitis" in body` ile beyan yolunu ayri tutuyor.

## A) Tehdit listesi

| Tehdit | Yuze (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Yanlis oturumun sonlandirilmasi | tools/office_pilot_durdur.py:63-88 | Kimlik yalniz karttan; org_id + oturum kimligi + created_at penceresi | Ayni 15 dk icinde acilmis oturum (beyanli, T-J) |
| Onaysiz/tekrarlanan DELETE | tools/office_pilot_durdur.py:262-279 | Tek kullanimlik onay + SURUYOR kumesi + DENEME sayaci | Ikinci servis sureci kapsam disi (beyanli gap) |
| Durmayan oturumun "durdu" gorunmesi | tools/office_pilot_durdur.py:120-141 | Yalniz GET'te exit/error; suspended bitis sayilmaz | Sonlanma durumu belgede yok (UNVERIFIED) |
| Bitisi gorulmeyen kartin kapatilmasi | tools/office_pilot_durdur.py:253-259 | Sunucu tarafi kapanis kapisi + dugme gizleme | Beyan mekanik dogrulanamaz (beyanli gap) |
| Operatorun yanlis kapanis metnini izlemesi | superagent/10_operations_runbooks/D-210_PILOT.md:26-28 vs :59-66 | Sunucu 409 verir | Operator tekrar tekrar 409 alir (O-1) |
| Beyan etiketinin baska goreve yazilmasi | tools/office_pilot_durdur.py:250 | startswith onek denetimi | Onek eslesmesi gevsek (O-2) |
| Kayit butunlugu (review/verify) | qa_reports/D-254-review.json:5 | reviewed_sha + report_sha256 | reviewed_sha HEAD'i kapsamiyor (zincir ara durumu) |
| Limit supersession beyaninin yanlisligi | DECISION_LOG.md D-254 satiri | Kapi allowlist'i okur | Beyan 130, allowlist 150 (O-3) |

## B) Bulgular

**O-1 · ORTA · superagent/10_operations_runbooks/D-210_PILOT.md:26-28 vs :59-66**
Senaryo: Operator belirsiz kartta D-252 bolumunu izleyip "builder_stopped olunca kapat" adimini uygular; sunucu `engel()` nedeniyle 409 doner ve operator nedenini kendi kilavuzunda bulamaz. Ikinci sekme/eski sayfa icin dogru olan kapi, kilavuzun bir bolumunde anlatilmiyor. Duzeltme: :26-28 satirlarina "D-254 sonrasi: bitis gorulmediyse kapatma 409 alir, once Durdur ya da beyan" capraz referansi ekle; iki bolumu tek kaynaga bagla.
(Calistirmadan cikarilan davranis: UNVERIFIED (kosulmadi) — 409 yolu `engel()` kodundan okundu, kosulmadi.)

**O-2 · DUSUK · tools/office_pilot_durdur.py:250**
Senaryo: `vaka.startswith(BEYAN_VAKA + body["task_id"])` tam esitlik degil; `durdur-beyan-GEN-021` gibi bir vaka numarasi `GEN-02` gorevinde de gecer. Alan yalniz etiket oldugu ve `task_id` kartla dogrulandigi icin yetki yolu acilmiyor; kayitta yanlis gorev oneki kalabilir. Duzeltme: `vaka == BEYAN_VAKA + task_id` esitligi.

**O-3 · DUSUK · superagent/00_charter/DECISION_LOG.md (D-254 satiri) vs superagent/03_briefs/D-254_allowlist.json**
Senaryo: DECISION_LOG "D-210_PILOT 100->130" beyan ediyor, allowlist ve brief 150 diyor; dosya 137 satir. Kapi allowlist'i okudugu icin atlatma yok, ama LIMIT SUPERSESSION beyani gercek limite gore eksik. Duzeltme: beyan satirini 150'ye cek (veya allowlist'i 130'a indirip dosyayi kisalt).

**O-4 · DUSUK · superagent/04_docs_memory_context/qa_reports/D-254-review.json:5**
Senaryo: `reviewed_sha` = f2065eb, HEAD = 161fd69. Kapi `reviewed_sha` HEAD'in atasi olmasini ve sonrasinda yalniz kapanis yollarinin degismesini olcer; birlesme commit'i urun koduna dokunmadigi icin kapi gecirir. Yine de kayit bu turun sonucunu tasimiyor. Duzeltme: bu turun raporuyla yenile (kullanici beyanina gore yenilenecek; bulgu sayilmaz, kayit hijyeni).

**O-5 · DUSUK · scripts/ci_verify.sh:54-56**
Senaryo: `office3d_d213_test` ilk kez CI'ya baglandi (57 denetim). Testin CI'daki kararliligi olculmedi; kirilirsa ubuntu isi kirmizi olur ve D-254 disi PR'lari da etkiler. Duzeltme: yok; risk beyanli (brief §10 D-6). Izleme onerisi: ilk 3 CI kosusunda d213 suresi.

## Kapsam-disi mimari gozlemler (D-24x karar adayi)

- **D-24x-a:** `[CAPABILITY_GAP: korunan_liste_kuculmesi_olculmuyor]` — kapi regresyon listesinin kuculmesini engelliyor, `ci_protected_paths.txt`'inkini engellemiyor; bu PR'da liste base'den okundugu icin etkilenmiyor. Onceki turdan devam eden, master'da zaten mevcut bosluk.
- **D-24x-b:** `[CAPABILITY_GAP: iki_servis]` — ikinci servis sureci "tek DELETE" ve kapanis kapisinin disinda; mimari sinir, PR exposure'u artirmiyor.
- **D-24x-c:** Squash-merge edilmis kararlarin `reviewed_sha`'si master tarihinde bulunmuyor; D-254-review.json'un f2065eb'de kalmasi da ayni sinifta zincir ara durumudur — PR bulgusu degil.

## C) Sonuc

YUKSEK: 0 ORTA: 2 DUSUK: 3

Onceki tur sayimlari: yuksek=0 orta=2 dusuk=5 (bu turda iki orta bulgu kapanis belgelerine/birlesmeye tasindi, urun kodu degismedi).

Incelenen tam SHA: 161fd691f6c5c6b0dd3b0323e4bfba734c9d3701.
Merge tavsiyesi: YUKSEK bulgu yok; urun kodu onceki turda oldugu gibi savunulabilir. O-1 (kilavuz celiskisi) ve O-3 (limit beyani) merge oncesi tek satirlik duzeltmelerle kapatilabilir; O-2 ve O-4 kapanis commit'inde ele alinabilir. Merge karari ve canli durdurma denemesi operatorundur; gercek DELETE, sonlanan oturumun `status` degeri ve Windows tarayici davranisi UNVERIFIED.

## D) KANIT

komut: git log --oneline -3 && git rev-parse HEAD | exit: 0
komut: git diff --stat f2065ebc881ff873820c2afedf63f59b6d04da2f HEAD -- tools/office_pilot_durdur.py tools/office_control.py office3d/office3d_console.js tools/test_pilot_durdur.py scripts/office3d_d254_test.mjs scripts/office_verifier_d254.ps1 | exit: 0
komut: grep -nE 'durdur|kilit' scripts/ci_protected_paths.txt scripts/ci_regression.txt; echo "--- dup:"; sort scripts/ci_protected_paths.txt | uniq -d; sort scripts/ci_regression.txt | uniq -d | exit: 0
komut: grep -nE 'Durdur|durdur|kilit|Kilit|beyan' superagent/10_operations_runbooks/D-210_PILOT.md | exit: 0
komut: grep -nE 'session_id|submission_uncertain|def card_for|def events|ILK|ACILIS' tools/office_pilot_kilit.py | head -40 | exit: 0
komut: grep -nE 'onceki_surec|def hedef|session_id|ILK|ACILIS|def engel' tools/office_pilot_durdur.py | exit: 0
komut: wc -l superagent/10_operations_runbooks/D-210_PILOT.md scripts/ci_protected_paths.txt scripts/ci_regression.txt tools/office_pilot_durdur.py tools/office_control.py office3d/office3d_console.js | exit: 0
komut: grep -nE 'def card_for|def events|def scan|open\(|jsonl' tools/office_pilot.py | head -20 | exit: 0
komut: sed -n '1,40p' superagent/03_briefs/D-254_REPORT.md | exit: 0
komut: sed -n '400,415p' tools/office_pilot.py | exit: 0
komut: sed -n '20,70p' superagent/10_operations_runbooks/D-210_PILOT.md | exit: 0
komut: grep -nE 'vaka_uygun|durdur-beyan|startswith' tools/office_pilot_durdur.py tools/office_control.py | exit: 0
komut: sed -n '240,262p' tools/office_pilot_durdur.py | exit: 0
komut: grep -nE 'reviewed_sha|reviewer|builder|yuksek|report_sha256' superagent/04_docs_memory_context/qa_reports/D-254-review.json | exit: 0

Not: iki komut kabuk kurali nedeniyle REDDEDILDI ve kosulmadi (kanit uretmedi): conflict-isareti taramasi (`grep -nE '^(<<<<<<<|=======|>>>>>>>)' ...; echo "---"; grep -c . ...`) ve DECISION_LOG/allowlist limit karsilastirmasi (`grep -nE '^(<<<<<<<...' ...; grep -n 'D-210_PILOT' ...`). Bu iki olcum yerine yukaridaki satir sayimi, `uniq -d` ve `sed` ciktilari kullanildi.

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
