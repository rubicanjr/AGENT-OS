# D-249 RAPOR — normal ofisten gorev, sonuc kartta, operator kapanisi

## Gercek Durum (kanita bagli)

Uygulama tamamlandi; commit yalniz bu karar dalinda. Merge OPERATORDE — bu rapor hicbir seyi kabul ILAN ETMEZ.
Windows masaustu dogrulamasi YAPILMADI: yalniz CI windows job'unda parse+dry-run olculecek; gercek acilis operator denemesinde.

## Yollar + satir + SHA256 (ilk 16)

| Yol | Satir | SHA256/16 |
|---|---|---|
| `tools/office_pilot.py` | 729 | dc694da8adcffedb |
| `tools/office_control.py` | 716 | 25d123f093e43618 |
| `office3d/office3d_console.js` | 568 | 476e1a6e9bae4c3e |
| `scripts/ofis_servis.py` | 783 | 37efc30e99b940d3 |
| `tools/test_pilot_genel.py` | 509 | 168aa3bd9ae5e11d |
| `.gitignore` | 58 | 2e9b39c83640295c |
| `scripts/ci_regression.txt` | 29 | cf8af5dbe926a162 |
| `scripts/office_verifier_d249.ps1` | 121 | e9b9a50eb43cd30e |
| `superagent/03_briefs/D-249_BRIEF.md` | 125 | 3cf3bf2eb0a8cd44 |
| `superagent/03_briefs/D-249_allowlist.json` | 68 | 8fad63a2a2de9d71 |

## On-inceleme kapanislari (r1: 2 yuksek 7 orta; r2: yuksek 0, 4 orta 5 dusuk)

- Y-1 KAPANDI: REVIEW_CLOSE_FIELDS ayri kapali sema; valid_proof/CLOSE_FIELDS/matches/UNCERTAIN bayt degismedi
  (kanit: `git diff eab2f44..HEAD -- tools/office_pilot.py` icinde bu fonksiyonlarin govdesi ayni; D205 testleri 42/42 bayt degismeden geciyor).
- Y-2 KISMI KAPANDI: approval pairing challenge'i journal'a bagli + journal-capinda tekil (scan her iki kipte olcer — guard DISI);
  detail_nonce yapisal denetimi her iki kipte. Kalan: lenient kipte makbuz yapisal — [CAPABILITY_GAP: genel_kapanis_bulut_makbuz] beyanli.
- r2 O-1: test_gen_kapanis_reddedilir gevsetilmedi — aynen geciyor (close_task artik blanket-red degil ama matches() UNCERTAIN
  sarti operator_review GEN'i yine reddediyor; test_r6b bu semantigi acik olcuyor).
- r2 O-2/O-3: D-24x adayi olarak not edildi (verifier olcum kumesi PR'dan geliyor; verifier frozen olcumu PR ci_gate'i ile).
- r2 O-4: repo public OLCULDU 2026-12-23: `curl -s api.github.com/repos/rubicanjr/AGENT-OS` -> `"private": false`;
  anonim `git ls-remote` master SHA dondurdu; anonim check-runs 404 degil 403 (rate-limit) — endpoint erisilebilir.
  AGENTS.md'deki eski 'private' olcumu artik gecersiz. Anonim siniri (60/saat/IP) icin 60 sn cache + kart basina tek getirme var.
- r2 O-5 KAPANDI: approval tekilligi lenient guard disinda; test_r4b lenient kipte cift approval'in reddini olcuyor.

## Self-test sayimlari (hepsi bu dalda, Linux)

- test_pilot_genel: 39/39 [OK] (R1-R8 + r1c uctan-uca kontrol akisi + r4b lenient tekillik) — exit 0
- test_office_pilot: 42/42 [OK] BAYT DEGISMEDEN (R11/D205 regresyon kaniti)
- office_control --self-test: tumu PASS (C14)
- ofis_servis --self-test: PASS 40/40
- Yerel ci_verify.sh: self-test/regresyon adimlari yesil; karar kapisi bu rapor yazilirken henuz kirmizi (kapanis kayitlari + commit bekleniyor — beklenen sira)

## TRAP raporu

T1-T16 okundu. T5 pay: pilot 729/745, control 716/740, console 568/590, servis 783/800, test 509/520. T6: PASS YALNIZ CI ile — bu raporda PASS iddiasi YOK.

## Bulunan gercek hata (uctan-uca testin degeri)

r1c entegrasyon testi ilk kosuda yakaladi: review akisi submission dalina dusuyor, KeyError task_text -> 503.
Duzeltme: submission/review ayrimi (`not closing and not reviewing`). Pilot-katman testleri bunu goremiyordu — kontrol katmani testi sartti.

## Hipotezlerin durumu

H1 olculdu (R1/R2 journal bayt ayni) · H3 olculdu (R3 scan fail-closed) · H5 olculdu (R5 nonce'suz red) · H6 olculdu (anahtar esitligi)
H2/H4 Windows canli kabulde olculecek — bu PR'da KAPANMADI.

## Acik gap'ler

[CAPABILITY_GAP: genel_kod_uretimi] · [CAPABILITY_GAP: cloud_branch_drift_olculmez] · [CAPABILITY_GAP: genel_kapanis_bulut_makbuz]
· verifier journal_sha kok journal'dadir (pilot journal makine-yerel) · Windows gercek acilis olculmedi.

## Beyan

commit/verify/denetim bu rapor anina kadar yapilmadi; bundan sonra yalniz allowlist kapanis yollari yazilir.
