# D-261 DELTA GUVENLIK INCELEMESI (tur 3)

## Gercek Durum (kanita bagli)
Incelenen SHA: 26312251726a6be8c83ecceb0a33d7a0f298823e (base f90b27b9563180c067a17f8de7bb59361a494056, kok taban 7bfe484180dc70e21fae02f2e8855f0eb4243d63). Delta `git diff --name-status f90b27b..2631225` = 5 dosya: DECISION_LOG.md (M), D-261_INDEPENDENT_REVIEW.md (A), D-261_REPORT.md (M), D-261_allowlist.json (M), qa_reports/D-261-review.json (A). Yani bu turda KOD, verifier sablonu, korunan yol listesi ve regresyon listesi DEGISMEDI; degisen tek kontrol-ilgili artefakt allowlist limit satirlaridir (scripts/ci_regression.txt 38->40, scripts/ci_protected_paths.txt 48->54). Olculdu: gercek dosya uzunluklari 34 ve 46 satir, yani her iki dosya ESKI limitin de altinda; artirim bu PR'in kendi olcumunu kurtarmak icin gerekli degil. Review kaydi tutarli: `report_sha256` = 1e13e8fe57558efeae3068f189d7fc768dca2da94dbe46b57713949f3b625dcf, `sha256sum` ile birebir ayni; `reviewed_sha` f90b27b HEAD'in atasi (merge-base --is-ancestor OK); review sonrasi degisen yollar yalniz kapanis yollari + allowlist (bu delta review kapsiyor). DECISION_LOG'da D-261 satiri tek ve sona eklenmis (satir 357). Windows ve gercek saglayici kosusu YAPILMADI (UNVERIFIED).

## Onceki bulgularin durumu (dosya:satir ile)
| ID | Onceki siddet | Durum | Kanit |
|---|---|---|---|
| O-1 (e-posta kalibi daralmasi) | ORTA (6209b84) | KAPANDI | tools/redaction.py:14-46; tur 2'de E1/E4 fark=0 olculdu, bu turda kod degismedi |
| O-2..O-5 (6209b84 tur 1) | ORTA/DUSUK | KAPANDI (beyan) | D-261_INDEPENDENT_REVIEW.md:3-4, D-261_REPORT.md:62-67; bu turda kod degismedi |
| D-1 (1-7 haneli sayisal deger genis kumede acik) | DUSUK | KISMEN (beyanli gap'e alindi) | tools/redaction.py:44-46; DECISION_LOG.md:357 "1-7 haneli deger" acik olarak yaziyor |
| D-2 (dokuz sozcuk istisnasi kirilgan) | DUSUK | ACIK (beyanli) | tools/redaction.py:26-30; D-261_REPORT.md:66 |
| D-3 (beyanli() suzgeci testin icinde) | DUSUK | ACIK (beyanli) | tools/redaction.py:60-63,100-110; D-261_REPORT.md:67 |
| D-4 (mesru `password=` ornegi de maskelenir) | DUSUK | ACIK (UNVERIFIED) | tools/agent_runner.py:104-108; D-261_REPORT.md:68 |

## A) Tehdit listesi
| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi atlatma: verifier olcmeden yesil | scripts/office_verifier_d261.ps1:27-38 | limitler allowlist'ten okunur, eksik dosya FAIL; frozen olcumu ci_gate --frozen-only (:41-64) | Dusuk: bu turda sablon degismedi |
| Kapinin girdilerini PR'in yazmasi | superagent/03_briefs/D-261_allowlist.json:53-54 | limitler PR'in kendi allowlist'inden; gate frozen/regresyon tarafini BASE'den okur | Orta: limit tavanini PR kendisi yukseltebiliyor (asagi bakiniz N-1, G-1) |
| Donmus dosya gizli degisimi | delta 5 dosya | `--frozen-only --base` olcumu; bu turda frozen disi yazim yok | Dusuk |
| Kullanici makinesinde kod: token/subprocess/egress | tools/redaction.py:1-186 | dosya/ag/durum yok; bu turda degismedi | Dusuk |
| Gizli deger sizmasi (giden metin) | tools/agent_runner.py:104-108,116 | sistem metni dar, kullanici mesaji genis maske | Orta-dusuk: dar kumede ad=deger acik (beyanli) |
| Kayit butunlugu (review/DECISION_LOG/verify) | qa_reports/D-261-review.json:1-64, DECISION_LOG.md:357 | report_sha256 esit, reviewed_sha ata, verify kaydi yazilmadi (T6 beyanli) | Dusuk: sahte/geri yazilmis kayit bulunmadi |
| Limit tavaninin sessiz yukseltilmesi | D-261_allowlist.json:53-54 | DECISION_LOG supersession beyani (kural) | Orta-dusuk: bu artirim beyan edilmedi (N-1) |

## B) Bulgular (yalniz bu delta)
N-1 · DUSUK · superagent/03_briefs/D-261_allowlist.json:53-54 · Senaryo: `scripts/ci_regression.txt` 38->40 ve `scripts/ci_protected_paths.txt` 48->54 limitleri yukseltilmis; ancak gercek dosyalar 34 ve 46 satir, yani artirim bu PR'in olcumunu kurtarmak icin GEREKLI DEGIL, ileriye donuk tavan genisletmesidir. AGENTS.md §3 Faz B kurali "limit artirimi = supersession, DECISION_LOG'a beyan" iken DECISION_LOG.md:357 yalniz `agent_runner.py` 285->295, `ci_regression.txt` 36->38 ve `DECISION_LOG.md` 362->366 beyan ediyor; 38->40 ve 48->54 beyan edilmemis. Etki sinirli (iki liste de guvenlik yonunde buyuyen listeler; tavan genisletmesi kapiyi zayiflatmiyor, yalniz denetim tavanini gevsetiyor), bu yuzden DUSUK. Oneri: DECISION_LOG D-261 satirina "LIMIT SUPERSESSION: ci_regression 38->40, ci_protected_paths 48->54" ekle; ya da artirimi geri al (dosyalar eski tavanin altinda kaliyor).
N-2 · DUSUK · superagent/03_briefs/D-261_INDEPENDENT_REVIEW.md:3-4 · Senaryo: review kaydinin `reviewed_sha`'si f90b27b; sonrasinda allowlist limit satirlari degismis. Bu yol AGENTS.md'deki "kapanis yollari" listesinde (rapor, QA, review, verify, DECISION_LOG, gunluk) sayilmadigi icin teknik olarak DELTA REVIEW tetikler; bu tur o delta review'dir, yani kural ihlali YOK. Ancak allowlist'in kapanis yolu sayilmamasi, limit artiriminin review'suz gecmesine kapi birakir. Oneri: allowlist'i kapanis yolu listesine ekle ya da limit degisikligini ayrica delta review'a bagla. (Calistirilmadan cikarilan davranis: UNVERIFIED (kosulmadi) — kapi bu sinifi bugun nasil ele aliyor, ci_gate.py icinde limit/supersession anahtar sozcugu bulunamadi.)

## Kapsam-disi mimari gozlemler (D-24x karar adayi, verdict sayimina DAHIL DEGIL)
G-1 · ORTA · scripts/office_verifier_d261.ps1:27-38 — verifier limitleri PR'in kendi allowlist'inden okuyor; limit tavanini yukselten PR kendi denetim esigini de yukseltmis oluyor. Base'de de boyleydi (D-139 sablonu), bu PR exposure'i artirmiyor. D-24x adayi.
G-2 · ORTA · tools/tracing.py, tools/office_stream.py, tools/incident_log.py, tools/approvals.py — maskeleme hic yok; base'de de yoktu, brief'te gap olarak beyanli. D-24x adayi.
G-3 · gozlem · tools/agent_runner.py zaten scripts/ci_protected_paths.txt icinde; O-6 onerisi (memory, memory_recall, privacy_log, fleet, compaction_policy) hala acik, karar operatorun.

## C) Sonuc
YUKSEK: 0 ORTA: 0 DUSUK: 2
Incelenen tam SHA: 26312251726a6be8c83ecceb0a33d7a0f298823e (base f90b27b9563180c067a17f8de7bb59361a494056).
Merge tavsiyesi: MERGE (YUKSEK yok; bu turda kod/verifier/korunan liste/regresyon listesi degismedi, frozen disi yazim yok, review kaydi SHA ve rapor ozeti tutarli). Kosul: N-1 icin DECISION_LOG'a limit supersession satiri eklenmesi ya da artirimin geri alinmasi; CI uc job yesil olmali. Windows ve gercek saglayici kosusu UNVERIFIED (kosulmadi).

## D) KANIT
komut: git diff --name-status f90b27b9563180c067a17f8de7bb59361a494056..26312251726a6be8c83ecceb0a33d7a0f298823e | exit: 0
komut: git diff f90b27b9563180c067a17f8de7bb59361a494056..26312251726a6be8c83ecceb0a33d7a0f298823e -- superagent/03_briefs/D-261_allowlist.json | exit: 0
komut: wc -l scripts/ci_regression.txt scripts/ci_protected_paths.txt; grep -n 'limit\|Limit' scripts/office_verifier_d261.ps1 | head -20 | exit: 0
komut: sha256sum superagent/03_briefs/D-261_INDEPENDENT_REVIEW.md; git merge-base --is-ancestor f90b27b9563180c067a17f8de7bb59361a494056 26312251726a6be8c83ecceb0a33d7a0f298823e && echo ANCESTOR_OK; git rev-parse HEAD | exit: 0
komut: grep -n 'D-261' superagent/00_charter/DECISION_LOG.md | tail -2 | exit: 0
komut: sed -n '25,50p' scripts/office_verifier_d261.ps1 | exit: 0
komut: grep -rn '54\|40' superagent/03_briefs/D-261_REPORT.md | grep -i 'limit\|protected\|regression' | head -10 | exit: 0
komut: grep -n 'limits\|supersession\|SUPERSESSION' scripts/ci_gate.py | head -15 | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
