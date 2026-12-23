# D-242 BRIEF — /pilot sorgusunda GEN- kimlik kabulu

## KARAR ID
D-242

## ROL
ARCHITECT+BUILDER: devin (otonom mod) · VERIFIER: GitHub Actions · COMMITTER: operator

## HEDEF
/pilot POST sorgu endpoint'i task_id bicim denetiminde yalniz D205- desenini kabul ediyor
(`pilot.TASK.fullmatch`); GEN- kartlari sorgulanamiyor. Submit yolu zaten iki deseni de kabul
ediyor (D-235); lookup desen-agostik (dict key). Aktivasyon oncesi fonksiyonel bosluk:
GEN seridinin ilk gercek kullaniminda operator kart durumunu sorgulayamaz.
Hedef: sorgu denetimi `(pilot.TASK.fullmatch(task_id) or pilot.TASK_GEN.fullmatch(task_id))` olsun.

## KANIT
- office_control.py:415 — `or not pilot.TASK.fullmatch(task_id)` → 403 invalid_pilot
- office_control.py:251 — submit yolu `pilot.TASK.fullmatch(task_id) or pilot.TASK_GEN.fullmatch(task_id)` (esitlik mevcut)
- office_pilot.py:344 lookup: dict get, desen kontrolu yok
- D-238 devin-review bulgusu BUG-1'in analizinde kesfedildi (pre-existing, ayri karar olarak islendi)

## DONDURULMUS
Degisemez: HTTP kodlari, error degerleri, D205- kabul davranisi, submit denetimi, pairing kontrolleri.
Korunan yol: office_control.py — FULL_SECURE + bagimsiz review sart.

## TRAP LISTESI
T1, T3, T6, T10 (davranis degisikligi yalniz GEN- kabulu genislemesi; baska hicbir yol degismez).

## LIMIT + HEDEF
office_control.py: 691 -> limit 700 (pay: birkac satirlik test eklentisi).

## ARTEFAKT LISTESI
1. tools/office_control.py — tek satir mantik + 1-2 self-test
2. scripts/office_verifier_d242.ps1 — sablon kopyasi
3. allowlist/report/review artefaktlari

## SELF-TEST LISTESI
1. GEN- bicimli kimlik /pilot sorgusunda 403 invalid_pilot URETMIYOR (bicim kabulu)
2. Bicim-disi kimlik (or. "XYZ") hala 403 invalid_pilot (denetim zayiflamadi)
3. D205- kimlikler degismeden kabul (regresyon)
