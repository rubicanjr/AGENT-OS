# D-245 BRIEF — oturum iptali saglamlastirma (D-244 r3 N-3..N-6)

## KARAR ID
D-245 · `--revoke-all` yarim kalmaz, varsayilan olarak acik ve kaba zaman damgasinda da gorulur.

## ROL
ARCHITECT (Faz A). Guvenlik-kontrol duzlemi: FULL_SECURE — uygulama on-incelemeden (yuksek=0) SONRA yazilir.
Dal D-244 dalinin ustundedir; D-244 merge edilmeden merge edilmez.

## HEDEF
D-244 final incelemesinin dort dusuk bulgusunu kapat. Oturum, bilet ve onay semantigi degismez.

## KANIT
`D-244_INDEPENDENT_REVIEW.md` N-3..N-6; `tools/office_pairing.py` `revoke_all`, `_stamp`, `_check_revoked`;
`tools/office_control.py` `make_server`.

## DONDURULMUS
office3d/**, tools/office_pilot.py, tools/office_pilot_cloud.py, tools/office_pilot_sync.py, .github/workflows/**

## TRAP LISTESI
T1..T16 (`TRAP_LIST.md`) okundu. T5: pay birak. T6: PASS yalniz CI ile.

## TASARIM
1. N-3: `revoke_all` damgayi IKI kez yayinlar: once yayin, sonra anahtar + store silme, sonra ikinci yayin.
   Ilk yayin basarisizsa hicbir dosya silinmez, komut hata verir (O-1). Ilk yayin acik servisi hemen dusurur; ikinci yayin,
   ilk yayin ile silme arasinda acilip eski anahtari yuklemis servisi dusurur. Ikinci yayin hata verirse komut da hata verir.
2. N-4: `Pairing(revoke_path="auto")` = store ile AYNI dizindeki `pairing.revoked`; gecici store kullanan test gercek dizine
   bakmaz. `revoke_path=None` yalniz `store=None` iken gecerlidir, aksi `ValueError` (O-6). `make_server` parametreyi
   tasir, varsayilani `"auto"` (O-2).
3. N-5: damga mtime'i `max(simdi, onceki mtime + 2 sn)`. Inode tek basina yetmez: A -> B -> C yayinlarinda C, A'nin inode'unu
   alabilir; FAT zaman cozunurlugu 2 sn. Icerik okunmaz: Windows'ta acik okuma tutamaci `os.replace`'i engeller.
4. N-6: davranis korunur, beyan edilir: iptalden sonra ayni surecte acilan oturum gecici anahtarladir ve bir sonraki
   restart'ta duser. Komut ciktisi bunu soyler.

## TEHDIT ANALIZI
- T-1 iptal basarili gorunup etkisiz kalir: madde 1-3.
- T-2 damga mtime'i gelecege kayar: yalniz esitlik karsilastirilir, sure hesabinda kullanilmaz.
- T-3 token dizinine yazabilen aktor damgayi degistirir: yalniz oturum dusurur (fail-closed); ayni aktor token'i okur.
- T-4 test izolasyonu: `make_server(0)` testleri store'u zaten token dizininden okur; damga acilistaki degerle karsilastirilir,
  onceden var olan damga testi etkilemez.
- T-5 acik servis silmeden sonra store'u eski index'lerle geri yazar: anahtar silindigi icin index'ler eslesmez (O-5).

## LIMIT + HEDEF
- tools/office_pairing.py: limit <=330 (D-244'teki 320'nin supersession'i), hedef <=325
- tools/office_control.py: limit <=700 (degismez), hedef <=699
- tools/test_pairing_store.py: limit <=370 (D-244'teki 345'in supersession'i), hedef <=360
- scripts/ci_regression.txt: limit <=35; bu brief <=100; rapor <=70

## ARTEFAKT LISTESI
1. `tools/office_pairing.py`
2. `tools/office_control.py`
3. `tools/test_pairing_store.py`
4. `scripts/ci_regression.txt`
5. `scripts/office_verifier_d245.ps1` — d139 kopyasi
6. `superagent/03_briefs/D-245_BRIEF.md`, `D-245_allowlist.json`, `D-245_PRE_REVIEW.md`, `D-245_REPORT.md`, `D-245_INDEPENDENT_REVIEW.md`
7. `superagent/04_docs_memory_context/qa_reports/D-245.json`, `D-245-review.json`
8. `superagent/00_charter/DECISION_LOG.md` — karar satiri (ekleme)

## SELF-TEST LISTESI
- R1: ilk yayin (gecici yazma ya da `os.replace`) basarisizsa hata; anahtar ve store bayt bayt korunur, acik oturum yasar.
- R2: `Pairing(...)` ve `make_server(...)` `revoke_path` verilmeden iptali uygular; `store` varken `None` reddedilir.
- R5: ilk yayin ile silme arasinda acilan servis de iptali gorur.
- R3: damga mtime'i 2 sn'ye yuvarlansa ve inode/boyut geri donusse de art arda iptaller gorulur.
- R4: D-244 testleri (gecici kip, gercek servis iptali) gevsetilmeden gecer.

## CAPABILITY GAPS
- [CAPABILITY_GAP: iptal_damgasi_dosya_sistemi] — iptalin gorulmesi token dizinindeki dosya meta verisine baglidir.
- Iptal istek aninda olculur; bos servis bir sonraki istege kadar oturumu bellekte tutar (istek gelmeden kullanilamaz).

## ON-INCELEME YANITI
`D-245_PRE_REVIEW.md` (deepseek, `01528e1`, yuksek 0). O-1 madde 1 + R1 · O-2 madde 2 + T-4 · O-3 REDDEDILDI: inode geri donusu
madde 3'te · O-5 T-5 · O-6 madde 2 · O-7 allowlist limitleri · O-8 yukarida. G-1: `authorize` ayni istekte denetler; degisiklik yok.

## REDDEDILENLER
- Iptal sonrasi anahtari ayni surecte kaliciya cevirmek: `D-244` R7 sozlesmesini degistirir, getirisi kucuk.

## CIKTI
Yollar + satir + SHA256 + self-test + QA + TRAP raporu; commit yalniz karar dalinda, merge operatorde.
