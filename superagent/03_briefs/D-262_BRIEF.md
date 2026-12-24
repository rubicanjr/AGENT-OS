# D-262 — `windows` CI işinde yinelenen iki test koşusunu ve gereksiz bir beklemeyi kaldırma

Taban: `master` `7bfe484180dc70e21fae02f2e8855f0eb4243d63`.

## KARAR ID
D-262 · FULL_SECURE (`scripts/` ve `tools/test_office_pilot.py` korunan yol).

## ROL
ARCHITECT + BUILDER: Devin. Bağımsız inceleme zorunlu, uygulamadan önce YAPILMADI. VERIFIER: GitHub Actions. Merge operatörün.

## HEDEF
Hiçbir denetimi çıkarmadan `windows` işini kısaltmak. Aynı işte ikinci kez koşan iki test modülü tek koşuya iner; bir testin 60 sn'lik gerçek beklemesi 1 sn olur.

## KANIT
- `scripts/ci_verify.ps1:36-45`: döngü `ci_regression.txt` içindeki her modülü `python tools\<modul>.py --self-test` ile koşar; çıkış kodu 0 değilse iş kırmızı olur. `test_office_pilot` ve `test_pilot_genel` bu listededir.
- `scripts/ci_verify.ps1:59-60`: iki `Sub` satırı aynı iki dosyayı aynı komutla yeniden koşar ve yalnız çıkış koduna bakar.
- Altı koşunun günlüğünde iki turun test listesi ve sonuçları birebir aynıdır (42 ve 42 test).
- Liste küçülemez: modül çıkarmak ya da tabanı düşürmek PR kapısında kırmızıdır (`scripts/ci_gate.py:460`, testleri G20 ve G21).
- 60 sn'nin kaynağı: `tools/office_pilot_cloud.py:59` (`PILOT_COLLECT_INTERVAL` varsayılanı 60) ve `:99` (`time.sleep(interval)`). `test_sync_roundtrip_cloud` bu değeri vermediği için üretim aralığını bekler; aynı dosyadaki öteki döngü testleri 1 verir.
- Bekleme ölçülen davranışın parçası değildir: uyku başladığında sonuç günlüğe yazılmış ve gönderilmiştir. Uykudan sonraki tur yalnız "aktif kart yok" der ve çıkar.

## TASARIM
1. İki `Sub` satırı silinir.
2. `Sub`, test düşünce `[OK]` olmayan standart çıktıyı da yazıyordu; döngü yazmıyordu. Bu ayrıntı kaybolmasın diye döngüye aynı tek satır eklenir.
3. `test_sync_roundtrip_cloud` ortamına `PILOT_COLLECT_INTERVAL=1` eklenir. İddialar ve ürün varsayılanı (60 sn, 2400 sn bütçe) değişmez.
4. Başka satır değişmez: iş adları, `ci_regression.txt`, süre sınırı, `-DryRun` adımı ve çıkış kodu aynıdır.

`ubuntu` işinde de aynı yineleme var (yaklaşık 73 sn). Merge'i bekleten iş o olmadığı ve `ci_verify.sh` D-254'te değiştiği için dokunulmaz.

## DONDURULMUS
Allowlist dışındaki her dosya; özellikle `verify.yml`, `ci_verify.sh`, `ci_gate.py`, `ci_regression.txt`, `office_pilot_cloud.py` ve öteki bütün testler.

## TRAP LISTESI
T1-T16 geçerlidir. Özellikle T4, T5, T6, T9.

## LIMIT + HEDEF
Sınırlar allowlist'tedir. LIMIT SUPERSESSION: `ci_verify.ps1` için son sınır 135 idi, 90'a iner (dosya 85 satır). `test_office_pilot.py` son sınırı 920'de kalır (dosya 888 satır). `DECISION_LOG.md` 376: D-254, D-255, D-259 ve D-260 satırlarına pay.

## ARTEFAKT LISTESI
Allowlist'teki `unfrozen` yolları.

## SELF-TEST LISTESI
- Var olan bütün denetimler. Yeni test dosyası yoktur.
- Kırmızı kanıtı (elle, geçici kopyada): iki modüle ayrı ayrı bilerek düşen test eklenir ve bir modül açılışta çökertilir; iş her üçünde çıkış 1 vermelidir. Aynı kopya düşen test olmadan çıkış 0 vermelidir.
- Bekleme kanıtı (elle, geçici kopyada): ürün kodu dört ayrı yerden bozulur; test her birinde düşmelidir. `git` yavaşlatılınca test geçmelidir.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: windows_ps51]` Yeni betik Windows PowerShell 5.1'de koşulmadı; ilk PR koşusu ölçer.
- `[CAPABILITY_GAP: kosucu_farki]` Koşucu hızı değişkendir; kazanç aralık olarak verilir.

## REDDEDILENLER
- Döngüyü atlayıp `Sub` satırlarını tutmak: yeni modüllerin listeden koşma kuralını bozar.
- Süre sınırını yükseltmek: süreyi kısaltmaz.
- `ci_gate --self-test` hızlandırması: güvenlik kapısı, ayrı karar ister.
- Testleri paralel koşmak: Windows'ta ayrılığı ölçülmedi; rapordaki seçenek 4.

## CIKTI
Yama ve `D-262_REPORT.md`. Commit, PR ve CI başlatma bu işin dışındadır.
