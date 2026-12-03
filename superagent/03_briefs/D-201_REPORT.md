# D-201 REPORT — REVIEW_PREP

## Degisen dosyalar
- tools/review_prep.py — YENI, 254/260 satir
- scripts/office_verifier_d201.ps1 — D-139 ikameli bayt-esit kopya
- scripts/ci_regression.txt — append: `review_prep 16` (liste kuculmedi)
- brief/allowlist/report/qa + DECISION_LOG append

## Self-test kaniti
`python tools/review_prep.py --self-test` → 16/16 OK, exit=0 (Windows, Python 3.11.9).
Pozitif: gecerli md+json tum kontrollerden gecer. Negatifler (hepsi FAIL uretiyor):
TODO isareti, yanlis decision_id, float yuksek, sahte reviewer, alt-kimlik builder, eksik alan,
sha metni yok, kanit<3, kanit exit!=0, komut md'de yok, CRLF/LF hash esitligi, yanlis dal, url ihlali.

## Kirmizi kanit (motivasyon)
D-199 review denemesinde elle hazirlik 4 ayri hata uretti: yanlis dal (d-189'da staged),
hash uyumsuzlugu (dosya hash sonrasi editlenmisti), md'de reviewed_sha metni eksik, sema alanlari
eksik (decision_id/modeller/kanit/session_url). Hicbiri insanin inceleme kalitesiyle ilgili degil;
tamamı mekanik — arac bu sinifi kapatir.

## Sinir beyani
- Arac hukum yazmaz; INSAN_HUKUM_TODO dururken finalize fail-closed.
- Arac commit/push yapmaz. ci_gate/registry/korunan-yol degismedi; gate GEVSEMEDI.
- Kalan risk: insan incelemeden hukum yazabilir — mekanik olarak engellenemez; bu aracin kapsami
  mekanik hata sinifiyla sinirlidir (brief'te beyan).

## TRAP raporu
T2: hukum yok, olcum var (16/16 cikti). T6: PASS ilan edilmedi; yalniz CI yesili PASS sayilir.
T8: belirsizlikte fail-closed (finalize hata durumunda json yazmaz).

commit/verify/denetim yapilmadi — olcum CI windows job'unda dry-run ile dogrulanacak.

## Delta (adversarial denetim sonrasi guclendirme — kullanici Faz-3 talimati)
Eklenen korumalar (hepsi pozitif+negatif testli, self-test 16->26):
- Lock: paralel finalize/prepare O_EXCL kilit ile engellenir (T20/T21)
- atomic_write: temp+os.replace, yari-m yazim gozlemlenemez (T17) — TEK dosya atomik;
  iki dosyanin BIRLIKTE atomikligi garanti DEGLDIR (bilincli sinir; md+json cifti icin kabul riski raporlandi)
- kanit whitelist: yalniz diff --check sabiti + tools/*.py --self-test semasi kosar; sema-disi exit=-2 (T18/T19)
- BOM fail-closed; CRLF hash git blob semantigiyle (T12)
- staged!=worktree tespiti: commit'e bayat icerik gitmesi engellenir (T22-T24; strip bug'i delta'da bulundu+duzeltildi)
- mevcut json koruma: ayni icerikse idempotent skip; farkliysa veya bozuksa FAIL (yetkisiz overwrite yok)
- base-freshness: origin/master atasi kontrolu erken uyari
- reviewer parametresi registry validasyonlu; human HARDCODE kimlik dogrulama DEGILDIR —
  arac kimlik dogrulayamaz, kayit ancak insanin kendisi kosarsa gecerli (ciktida acik uyari)
SUPERSESSION BEYANI: review_prep.py limit 260->380 (korumalarin testleri zorunlu; test azaltilmadi).
Kalan riskler (dürüst): kilit sistem temp'inde — repo-bazli degil; crash sonrasi bayat kilit elle silinir;
kanit komutlari builder'in kodunu kosar — kotu niyetli self-test'i arac bilemez (tek savunma gercek insan diff incelemesi).
