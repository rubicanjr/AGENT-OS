# D-258 RAPOR — kilitli pilotun kurtarilmasi

## Gercek Durum (kanita bagli)
Kod ve testler hazir. Verify/denetim/merge YAPILMADI. Operatorun gercek gunlugunde kilit yok; arac gercek bir kilitte DENENMEDI. Saglayici testlerde sahtedir.

## Olcumler (kod commit'i `b2c3d471e3644e597f8493c386c35680645e36f3`)
- Linux: `test_pilot_kilit` 15, `test_pilot_kurtarma` 30, `test_office_pilot` 42, `test_pilot_genel` 42, `test_pilot_inceleme` 16, `test_pairing_store` 23, `office_control` 62 OK.
- Operator PC'si (Windows 11, Python 3.11), gecici dizin: `test_pilot_kilit` 15/15, 14 sn.
- Hata enjeksiyonu (kodu yazan oturumun olcumu): arac gercek alt surecte olduruldu; 32 kesintinin 25'i tamamlandi, 7'si yarim gunluk satiri oldugu icin reddedildi. Yeni POST 0.
- Kaldirilan 13 korumanin 13'unu de testler yakaladi (ayni oturumun olcumu).

## Bagimsiz inceleme (deepseek): yuksek 0, orta 3, dusuk 4
| Bulgu | Durum |
|---|---|
| O-1 yarim rezervasyonda SHA 0 ile doldurulur, kartta isaret yok | Kabul edilen sinir. Arac "gercek SHA DEGILDIR" yazar; ozgun baytlar iz kaydindadir |
| O-2 POST surerken arac claim'i sahipsiz gorur | DOGRULANMADI. `_gonder` claim'i ve `SCHEDULED` kartini AYNI kilit altinda yazar; POST basladiginda claim kartlidir. Kosulan deneme: POST icinden teshis ve `--kurtar` cagrildi, ikisi de `KILIT YOK` dondu, dosyalar degismedi, kart `IN_PROGRESS` oldu |
| O-3 esitleme yalniz ortam degiskeninden anlasilir | Kabul edilen sinir: `[CAPABILITY_GAP: esitleme_tespiti]`. Esitleme kapali; D-253'te ele alinir |
| D-1 yarim yazimda "KILIT YOK" der | Kabul; bekleyen karti D-252 taramasi tamamlar |
| D-2 claim yasi kesin kanit degil | Kabul; supheli claim reddedilir |
| D-3 POST penceresi testte yok | Kabul; yukaridaki deneme repoda kalici test degildir |
| D-4 kapanis dosyalari yokken verifier duser | Beklenen akis |

## Satir / SHA256
| Dosya | Satir/limit | SHA256 |
|---|---|---|
| `tools/office_pilot_kilit.py` | 315/340 | `f010cec7cd9001c9e31c46d7a6899db29e9ca6942236c4893475d98a30627698` |
| `tools/test_pilot_kilit.py` | 341/380 | `6563637954fa60bc2a3040b31287d04d2b1bb15e25a6e8ff6874df6df89726be` |
| `scripts/ci_regression.txt` | 32/36 | `967eb989b4f9c292bc5aab3759fdc7463e5fbac8389effd5be35f8fa75e84618` |
| `scripts/ci_protected_paths.txt` | 45/48 | `96eeaec6b299f96c3d07cf464dac87353c2c9c65150a8b090142880cc3155e7e` |
| `scripts/office_verifier_d258.ps1` | 121/135 | `3b514dca026298c30ed212eaf473bd5af3734f3a498598c877bf0a1cb15ba85e` |
| `superagent/10_operations_runbooks/D-210_PILOT.md` | 107/125 | `2da42ecce7f728feeefe8755cbe4d00fc784bfa2796c0720d9de9b46b76d726c` |

## TRAP raporu
T1 donmus dosyaya yazilmadi · T4 yalniz kosulan olcumler yazildi · T5 limit artislari DECISION_LOG'da · T6 verify kaydi yok · T9 mevcut testler degismedi · T13 yeni paket yok.

## Acik gap'ler
Brief'teki gap'ler aynen gecerlidir.
