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
1. N-3: `revoke_all` once yeni damgayi gecici dosyaya yazar, sonra anahtar ve store'u siler, en son damgayi `os.replace` ile
   yayinlar. Dizin yazilamazsa hicbir dosya silinmeden hata verir. Yayin EN SON kalir: silme ile yayin arasinda acilan
   servis zaten yeni anahtar uretir; yayin once yapilsaydi o aralikta acilan servis eski anahtari yuklerdi.
2. N-4: `Pairing(revoke_path="auto")` = `revoke_path()`; `store` ile ayni desen. `None` acikca denetimi kapatir.
   `make_server`'in `revoke_path` parametresi kalkar, tum cagiranlar denetimli olur.
3. N-5: damga dosyasinin mtime'i `max(simdi, onceki mtime + 2 sn)` yapilir; en kaba dosya sisteminde (FAT, 2 sn) bile art
   arda iki iptal farkli gorunur. Icerik okunmaz: Windows'ta acik okuma tutamaci `os.replace`'i engeller.
4. N-6: davranis korunur, beyan edilir: iptalden sonra ayni surecte acilan oturum gecici anahtarladir ve bir sonraki
   restart'ta duser. Komut ciktisi bunu soyler.

## TEHDIT ANALIZI
- T-1 iptal basarili gorunup etkisiz kalir: madde 1-3.
- T-2 damga mtime'i gelecege kayar: yalniz esitlik karsilastirilir, sure hesabinda kullanilmaz.
- T-3 token dizinine yazabilen aktor damgayi degistirir: yalniz oturum dusurur (fail-closed); ayni aktor token'i okur.
- T-4 varsayilan denetim testleri gercek dizine baglar: yalniz `lstat`, yazma yok.

## LIMIT + HEDEF
- tools/office_pairing.py: limit <=320 (degismez), hedef <=315
- tools/office_control.py: limit <=700 (degismez), hedef <=699
- tools/test_pairing_store.py: limit <=370 (D-244'teki 345'in supersession'i), hedef <=360
- scripts/ci_regression.txt: limit <=50; bu brief <=90; rapor <=70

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
- R1: damga yazilamazsa hata; anahtar ve store bayt bayt korunur, acik oturum yasar.
- R2: `Pairing(...)` ve `make_server(...)` `revoke_path` verilmeden iptali uygular.
- R3: damga mtime'i 2 sn'ye yuvarlansa ve inode/boyut ayni kalsa da art arda iki iptal gorulur.
- R4: D-244 testleri (gecici kip, gercek servis iptali) gevsetilmeden gecer.

## CAPABILITY GAPS
YOK (yeni).

## REDDEDILENLER
- Iptal sonrasi anahtari ayni surecte kaliciya cevirmek: `D-244` R7 sozlesmesini degistirir, getirisi kucuk.

## CIKTI
Yollar + satir + SHA256 + self-test + QA + TRAP raporu; commit yalniz karar dalinda, merge operatorde.
