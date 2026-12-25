# D-255 RAPOR — kartta "Çalışma durumu"

## Gerçek Durum (kanıta bağlı)
Kod ve testler yama olarak hazır. Taban: `master` `a0370d30db274c24d509c0ef4bef2a92e7332cbe` + `taban-D257-D254.patch`; ikisi de merge edilmedi. Bağımsız inceleme YAPILMADI. PR, verify kaydı ve merge YOK; kapı ölçümü için yalnız atılacak yerel klonda commit atıldı. Gerçek sağlayıcıya ve canlı ofise bağlanılmadı.

## Ölçümler (Linux, sahte sağlayıcı)
| Test | Sonuç |
|---|---|
| `test_pilot_durum` (yeni, R1-R11) | 13/13, yaklaşık 2 sn |
| `office3d_d213_test` (R12: 16 yeni denetim) | 73/73 |
| `test_pilot_durdur`, `test_pilot_kurtarma`, `test_pilot_genel`, `test_office_pilot`, `test_pilot_inceleme`, `test_pairing_store` | 23, 30, 42, 42, 16, 23; hepsi geçti, dosyalar değişmedi |
| `office_control`, CORS | 62 OK, çıkış 0 |
| `office3d_d223`, `d248`, `d254`, `d257` | 18, 39, 51, 42; hepsi geçti |
| `scripts/ci_verify.sh` (yerel klon) | Yalnız karar kapısı düşüyor, iki nedenle: DECISION_LOG satırı ve bağımsız inceleme kaydı yok. İkisi de istenerek yamaya konmadı |

### Değişiklik olmadan düşme
| Ağaç | Sonuç |
|---|---|
| Taban | `test_pilot_durum` yüklenmez: modül yok |
| Taban + yeni modül, bağlama yok | 13 testin 9'u düşer: R1, R2, R3, R5 (üçü), R8, R9, R10 |
| Taban konsolu | R12'nin 16 denetiminin 5'i düşer: bölüm beş kartta da görünmez |

Geçen R4, R6, R7, R11 yalnız modülün iç davranışını veya "başka yanıt değişmez" koşulunu ölçer.
Hata enjeksiyonu: bilerek konan 27 hatanın 26'sı yakalandı. Kaçan koşul gereksizdi (yarım satır SHA bağıyla zaten elenir), koddan silindi.

### Gerçek Chrome 156 + gerçek Control
| Durum | Ekrandaki "Durum" satırı |
|---|---|
| Çalışan görev | Görev çalışıyor; son başarılı okuma 0 sn önce |
| Toplayıcıya 500, 404, 401, 429 | Her birinin kendi hata metni; "çalışıyor" yok |
| Bağlantı koptu, döndü | Bölüm kartla birlikte gizlendi, taze veriyle döndü |
| DELETE sürerken ikinci sekme | Durdurma sürüyor; ofisi kapatmayın |
| DELETE 200, sağlayıcı hâlâ `running` | Durdurma satırına bakın |
| Durduruldu | Çalışma durdu, sonuç karta alınamadı |
| Sonuç hazır, sonra Kabul | Kararınız bekleniyor; Kabul edildi |
| Toplayıcı hiç çalışmıyor | 5 sn "İlk okuma bekleniyor", yaklaşık 130 sn "gecikti", yaklaşık 430 sn "durdu" |

Beklenmeyen dış ağ çağrısı 0. Sayfa sade bir test sayfasıdır; pano verisini test düzeni verir.

## Ölçülmeyenler (UNVERIFIED)
- Windows: testler, süre, kilitsiz günlük okuması ve PowerShell verifier'ı.
- Gerçek sağlayıcının durum değerleri ve ayrıntıları.
- Bilgisayar uykudan dönünce görünen metin.
- D-254 eki incelemede değişirse yeni birleşim.

## Brief v2'den sapmalar
Brief "v2 → v3 FARKLARI" bölümündedir. Kod dışı iki sonuç: konsola 2 yerine 1 satır eklendi; modül limiti 150'den 180'e çıktı.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/office_pilot_durum.py` | 159/180 | `4b59b0cbf8d9ead25f78a059d3497fd30697a6a4fca901a7a54ec58957f6236e` |
| `tools/test_pilot_durum.py` | 297/350 | `973aa47f0fd76758b57526f89d0f32c65cfc7342b33219105389247e6bb3a880` |
| `tools/office_pilot_kurtarma.py` | 173/190 | `cff659bc699d5379386763f3916805baf399d09ad8dec8523b8fc2652f472a8a` |
| `tools/office_control.py` | 766/775 | `504cd948e3a6de5596c521f276524ef62efd8d14fd2b48d5f663ba4de5d0396d` |
| `office3d/office3d_console.js` | 755/760 | `6effd5f60ae286942f619abe307489a627023d8ae819f69e1db813519151cb8a` |
| `scripts/office3d_d213_test.mjs` | 322/340 | `5a9abce12cc6ea2674c7b6c6ce06d256a9f51602bb8b0d4bbbe4dc3bd5a6b209` |
| `scripts/ci_regression.txt` | 33/38 | `1200256423329185b43452f0f7136333be9d2f9577c0125769c951ab916cb61e` |
| `scripts/ci_protected_paths.txt` | 47/54 | `ed32de3ab81ad13bdc6819e2ac0b0cced53b60a2641e1730afad087b55b7b63d` |
| `scripts/office_verifier_d255.ps1` | 121/135 | `1df80ba32d0593a205074876a2cff1615524e8be50c97d94854ab23e9d86042c` |
| `superagent/10_operations_runbooks/D-210_PILOT.md` | 136/145 | `eaaae913426b6b3e83032ea0dc94b56c03adc24ac6cdfe629ce2984340697895` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-255** | 2026-12-24 · secili pilot kartinda "Calisma durumu": sure, son basarili okuma, okuma hatasi ve bekleme nedeni; yalniz bilgi, karta yazmaz, yeni ag cagrisi yok; okuma bilgisi surec belleginde; durdurma surerken "ofisi kapat" onerilmez · LIMIT SUPERSESSION: D-210_PILOT 150->165, DECISION_LOG 358->370, ci_regression 36->38, ci_protected_paths 50->54, office3d_d213_test 320->340 · gercek Chrome + gercek Control + sahte saglayici (Linux); Windows ve gercek saglayici olculmedi · bagimsiz inceleme: <SONUC> |
```

## TRAP raporu
T1: `office_pilot.py`, `office_pilot_durdur.py` ve `ci_verify.sh` değişmedi. T4: 120, 420 sn ve 60 dk tasarım değeridir. T5: konsolda 5 satır pay kaldı. T6: verify kaydı yazılmadı. T9: mevcut denetim silinmedi, `d213` dosyasına yalnız ekleme yapıldı.

## Açık gap'ler
Brief'teki CAPABILITY GAPS listesi geçerlidir.

## Ana oturum eki: güncel tabana taşıma
Dal, D-258'i de içeren D-254 dalına (`358eb9b`, PR #114) taşındı. `ci_regression.txt` ve `ci_protected_paths.txt` çakışmasında iki tarafın satırları korundu; ürün kodu yamadaki gibidir. `D-210_PILOT.md` iki kararın bölümlerini taşıdığı için 150 satırdır, limiti 145 yerine 165 oldu. Yukarıdaki tabloda bu üç dosyanın satır ve SHA değerleri eski tabana aittir.
Yeniden koşu (Linux): `test_pilot_durum` 13, `durdur` 23, `kurtarma` 30, `kilit` 15, `genel` 42, `office_pilot` 42, `inceleme` 16, `pairing_store` 23; konsol `d213` 73, `d223` 18, `d248` 39, `d254` 51, `d257` 42; hepsi geçti.

## Bağımsız inceleme (`8e18bf6`: yüksek 0, orta 2, düşük 4) sonrası
| Bulgu | Karar |
|---|---|
| O-1 durdurma istenmişken okuma durursa "OFIS_KAPAT" öneriyordu | Düzeltildi: "Okuma durdu; önce Durdurma satırına bakın". Durdurma istenmediyse eski öneri kalır |
| O-2 her yoklamada günlüğün tamamı okunuyor | Ölçüldü, değiştirilmedi. `_zamanlar` medyanı (Linux, sentetik günlük): 10.000 satır 11 ms, 50.000 satır 65 ms. Windows UNVERIFIED |
| O-3 bozuk satırda süre "bilinmiyor" | Kabul: tahmini süre yazmaktan güvenli |
| O-4 yeni test verifier `tests` listesinde değil | Kabul: test `ci_regression.txt` ile iki işte de koşar; ikinci koşu `windows` süresini uzatır |
| O-5 tablo eski tabana ait | Yukarıdaki tablo ilk teslimin ölçümüdür; güncel satır sayıları için ekleri esas alın |
| O-6 `izle` yeniden çağrılırsa başlangıç sıfırlanır | Kabul: yeni okuma döngüsü yeni başlangıçtır |

## Kapanış: delta inceleme (deepseek, `2e0d1b0`: yüksek 0, orta 0, düşük 3)
- O-1'in kapandığını inceleyici testle doğruladı.
- D-1 kabul: günlük okuması çok büyük günlükte pahalılaşır; Windows ölçümü canlı denemeye kaldı.
- D-2 kabul: D-254 alan adları değişirse yeni metin sessizce düşer. Bu PR, D-254'ün üstündedir ve R5'in son adımı gerçek `/pilot` yolunu kullanır.
- D-3 kabul: ilk tablo ilk teslimin ölçümüdür.

## Windows CI düzeltmesi (PR #116)
- `windows` işi `test_r07_sure`'de düştü (503): test ACL yazımını sahteliyor, kapanış makbuzu ise ACL'i gerçekten doğruluyor. Ürün kodu hatası değil.
- R7 artık R10 gibi gerçek ACL yolunda koşar; hiçbir doğrulama gevşetilmedi. Hata Linux'ta sahte ACL doğrulayıcıyla üretildi, düzeltmeden sonra 13 testin hepsi geçti. Gerçek Windows sonucu CI'dadır.
- `tools/test_pilot_durum.py` son hali: 299/350, `e22a188eb79f8987d2d4fd1a47a87690a6740905dc507a36205ebf540c97b0b7`. Test dosyası değiştiği için delta inceleme gerekir.

## Bağımsız inceleme `5b4bc85` (yüksek 0, orta 2, düşük 5): BUILDER yanıtı
- O-1 KAPANDI: yeni `reviewed_sha` son kod commit'idir. O-2 KABUL (D-220): `[CAPABILITY_GAP: review_provenance]`; güven çapası operatörün merge kararıdır.
- D-1 KABUL (ölçüm yukarıda). D-2: kayıt kökeni, okuma maliyeti ve Windows kalemleri bu bölümle beyan edildi.
- D-3 ÖLÇÜLDÜ: token dizini testte geçici dizine yönlenir (`tools/test_pilot_kurtarma.py:89`). D-4 KABUL: eski tablo tarihseldir, güncel sayılar inceleme raporundadır.
- D-5 ÖLÇÜLDÜ: `scripts/ci_verify.sh:55` `office3d_d213_test.mjs` koşar; Windows betiğinde koşmaz.
- Karar satırına bu inceleme eklenmedi: incelemeden sonra satır değiştirmek kapıda yeni delta inceleme ister. Güncel sayılar `D-255-review.json` içindedir.
