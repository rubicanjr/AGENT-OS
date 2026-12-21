# D-229 RAPOR — bulut toplayici closure-receipt dogrulama duzeltmesi

## Gercek Durum (kanita bagli)
Pre-flight olcumuyle yakalanan D-227 tasarim boslugu kapatildi: closure satirlari UC makine-yerel
kanita bagliydi (receipt varolusu, journal_id yol-baği, .claim zorunlulugu); bulut hicbirini dogrulayamazdi.
Lenient-close modu eklendi: acik `pilot.allow_lenient_close()` cagrisi + GITHUB_ACTIONS=true ikinci kilidi;
yalniz office_pilot_cloud.py cagirir. Tasinabilir zincir dogrulamasi (satir yapisi, gecis kurallari,
event_seq+event_sha256 bagi, kanit-blob eslesmesi) IKI modda da aynen kosar.

## Degisen dosyalar
| yol | delta | sha256 |
|---|---|---|
| tools/office_pilot.py | +16 satir (allow_lenient_close, lenient dallar) | sha256:564f1cca23e78f18 |
| tools/test_office_pilot.py | +59 satir (3 yeni test + cloud GHA yamasi) | olcumde |
| tools/office_pilot_cloud.py | +1 satir (aktivasyon) | olcumde |

## Kabul testleri (brief 1-6)
1. OK — test_lenient_close_scan: receipt'siz strict duser, lenient gecer
2. OK — test_lenient_forged_closure: operator-forgery lenient'ta reddedilir
3. OK — test_lenient_guard: GITHUB_ACTIONS olmadan aktivasyon ValueError
4. OK — bozuk receipt icerigi lenient'ta reddedilir (ayni test icinde)
5. OK — 30/30 unittest yesil (exit=0)
6. OK — gercek pilot journal kopyasi (13 satir, 3 closure) lenient scan PASS; strict ValueError korunuyor

## Yan duzeltme
strict modda eksik receipt artik uniform ValueError (eski: KeyError) — operasyonel davranis ayni
(ikisi de ERRORS tuple'da), test edilebilirlik ve tekil hata yuzeyi icin.

## TRAP raporu
T1 (gevsetme): lenient yalniz bulut OKUMA dogrulamasini etkiler; Windows strict-scan degismedi — her
push Windows'a dondugunde strict yeniden dogrulanir. T6: PASS yalniz CI kanitiyla. Test gevsetilmedi;
1 satirlik strict-test duzeltmesi disinda mevcut testlere dokunulmadi (sync roundtrip'e GHA ortam yamasi —
bulut yolu testi oldugu icin mesru).

## gap'ler
[CAPABILITY_GAP: closure_provenance_bulutta_yapisal] — brief'te beyanli; telafi: Windows strict re-scan +
bulut hic closure yazmaz + repo-write zaten tam uydurma yetkisi (Y3 beyanli).

commit/verify/denetim yapilmadi — CI bekleniyor.

sha256 ilk16: office_pilot.py=564f1cca23e78f18 test_office_pilot.py=521b421eff7ac7ad office_pilot_cloud.py=afbb3823dba3b731
