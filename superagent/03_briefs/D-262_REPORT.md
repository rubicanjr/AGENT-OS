# D-262 RAPOR — `windows` CI işi neden uzun sürüyor

## Gerçek Durum (kanıta bağlı)
Süreyi kuyruk değil, testlerin seri koşması ve ikisinin iki kez koşması belirliyor. Yama yinelenen iki koşuyu ve bir testteki 60 sn'lik beklemeyi kaldırır. Yeni betik Windows PowerShell 5.1'de koşulmadı: UNVERIFIED. Commit, PR, elle CI ve bağımsız inceleme YAPILMADI.
Taban: `7bfe484180dc70e21fae02f2e8855f0eb4243d63`. Yama #114'ün ucu `31e03e50082c8cdcfb89a7ff5fcfab11793c9123` üzerine de temiz uygulanır.

## Yöntem
Günlükler yalnız okundu. Test başına süre günlükte yazmaz; her satırın zaman damgasından, ardışık iki sonuç satırının farkı olarak hesaplandı. Doğrudan ölçmek için döngüye modül süresi yazdırmak yeter (öneri, yamada yok).
Kuyruk = koşunun başlama anından işin ilk günlük satırına kadar geçen süre.

## İş süresi (dk) ve kuyruk (sn)
| Koşu | `windows` kuyruk | `windows` | `ubuntu` | İki yinelenen koşu (sn) |
|---|---|---|---|---|
| #111 `ea32587` | 4 | 14,5 | 4,2 | 215 |
| `master` `a0370d3` | 4 | 15,0 | 4,4 | 229 |
| #112 `4c76d63` | 3 | 12,6 | 4,2 | 187 |
| `master` `7405d09` | 4 | 15,4 | 4,0 | 240 |
| #113 `46fb9a2` | 5 | 16,7 | 4,0 | 245 |
| `master` `7bfe484` | 5 | 18,7 | 4,0 | 289 |
| #114 `358eb9b` | 4 | 25,0 (iptal) | 4,7 | 276 |

23 koşuda `windows` kuyruğunun medyanı 5 sn, en uzunu 19 sn.

## En uzun adımlar (sn, yukarıdaki yedi koşu)
| Adım | `windows` medyan (aralık) | `ubuntu` medyan* |
|---|---|---|
| `test_office_pilot`, döngü | 159 (148-225) | 73 |
| `test_office_pilot`, ikinci koşu | 185 (149-219) | 73 |
| `ci_gate --self-test` | 178 (136-235) | 8 |
| `test_pilot_kurtarma` | 113 (94-142) | 8 |
| `test_pilot_genel`, ikinci koşu | 54 (38-70) | 0,4 |
| `ofis_guncelle --self-test` | 40 (23-49) | 2 |
| `test_pilot_genel`, döngü | 37 (30-45) | 0,4 |
| `review_precheck --self-test` | 26 (18-30) | 2 |
| `ofis_servis --self-test` | 22 (21-23) | 8 |

*`ubuntu` medyanı #114 hariç altı koşudandır.

**Neden yavaş**
- `ci_gate --self-test` 5570 kez `git` başlatır; Linux'ta sürenin %95'i süreç açılışıdır. Windows'ta süreç açmanın daha pahalı olması olası nedendir, ayrıca ölçülmedi.
- `test_sync_roundtrip_cloud` üretim bekleme değerini (60 sn) kullanır ve gerçekten bekler: `windows` 62 sn, Linux 60 sn. Aynı dosyadaki kardeş test 1 sn verir.

## Yineleme gerçekten aynı denetim mi
| Yineleme | Aynı mı | Kanıt |
|---|---|---|
| Döngü ve sondaki iki `Sub` | Evet | Aynı komut; altı koşuda test listesi ve sonuçlar birebir aynı |
| Döngü ve `-DryRun` testleri | Modül aynı, ölçüt aynı değil | `ci_gate.py:493` allowlist testlerinin regresyon listesinde olmasını ister. `-DryRun` ayrıca kararın kendi verifier'ını kanıtlar |
| PR koşusu ve merge sonrası `master` koşusu | Dosya ağacı 3/3 aynı | `promote`, `master` koşusunun `ubuntu` ve `windows` sonucunu bekler; PR'ı bekletmez |

## Seçenekler
| No | Seçenek | Kazanç | Risk | Dosya |
|---|---|---|---|---|
| 1 | **İki yinelenen `Sub` koşusunu kaldırmak (yama)** | 14 yeşil koşuda medyan 4 dk (3,0-4,8). PR medyanı 15,5'ten 11,9 dk'ya | Düşük; tek koşu kalır, düşen test işi kırmızı yapar | `ci_verify.ps1` |
| 2 | **Bir testteki 60 sn beklemeyi 1 sn yapmak (yama)** | Yaklaşık 1 dk. 1 ile birlikte PR medyanı yaklaşık 10,9 dk `[ESTIMATED]` | Düşük; test dosyası değişir | `tools/test_office_pilot.py` |
| 3 | Allowlist `tests` listesine döngüde koşan ağır modülleri yazmamak | #113'te `-DryRun` 37 sn; #114'te 219 sn sonra iptal | Düşük; karar yazarının kuralı, kod gerekmez | `D-NNN_allowlist.json` |
| 4 | Modülleri paralel koşmak | 1 ve 2'nin üstüne toplam 5,4 dk (2 işçi) ya da 3,7 dk (3 işçi) `[ESTIMATED]` | Orta; testler repo içinde geçici klasör açar, süre sınırlı testler yavaşlayabilir. Linux'ta 3 işçiyle 3/3 temiz; Windows UNVERIFIED | `ci_verify.ps1` |
| 5 | `ci_gate --self-test` süreç sayısını azaltmak | En çok 3 dk; ölçülmedi | Orta; güvenlik kapısı | `ci_gate.py` (yasak, yalnız öneri) |
| 6 | Süre sınırını 25 dk'nın üstüne çıkarmak | Yok | İptali önler, beklemeyi uzatır; çözüm değildir | `verify.yml` |

Seçenek 4'ün süreleri ölçülen modül sürelerinin işçilere dağıtılmasıyla hesaplandı; işçilerin birbirini yavaşlatması hesaba katılmadı.

**#114:** Yineleme olmasaydı `-DryRun` adımına 276 sn daha kalırdı. `-DryRun` yarıda kesildiği için bunun yeteceği söylenemez.

## 60 sn'lik bekleme
**Kaynak:** `tools/office_pilot_cloud.py:59` varsayılanı 60 ve `:99` `time.sleep(interval)`. `test_sync_roundtrip_cloud` bu değeri vermiyordu; aynı dosyadaki öteki döngü testleri 1 verir. Ürün değeri değişmedi.

**Davranışın parçası değil:** Çağrı sırası ölçüldü: sonuç değerlendirildi, sonra uyku başladı. Uyku başladığında sonuç günlükteydi. İkinci tur yalnız "aktif kart yok" deyip çıkar.

**Test hâlâ yakalıyor:** Ürün kodu geçici kopyada bozuldu.

| Bozulan yer | Test |
|---|---|
| Sonuç değerlendirilmez | Düştü |
| Sağlayıcı okunamaz | Düştü |
| Bekleyen kart görülmez | Düştü |
| Sonuç uzak kopyaya gönderilmez | Düştü |

Bu denemelerde bütçe 5 sn verildi; yoksa bozuk ürün 2400 sn'ye kadar döner. Bu, yamadan önce de böyleydi.

**Yavaş koşucu:** Test uyku süresine karşı yarışmaz ve bütçe 2400 sn kalır. Her `git` çağrısı 1,5 sn geciktirilince test 89 sn sürdü ve geçti; ayrıca arka arkaya beş kez geçti. Ara sıra düşme nedeni bulunmadı; Windows'ta ölçülmedi. Linux'ta `test_office_pilot` 42/42 geçti ve 18 sn sürdü.

## Kırmızı kanıtı
PowerShell 7.4.2 ve Linux'ta, geçici kopyada. Windows'a özgü iki denetim (5.x sürüm denetimi ve E2 testi) yalnız bu kopyada kapatıldı; çünkü Linux'ta yamadan bağımsız düşerler.

| Kopya | Düşen denetim | Çıkış |
|---|---|---|
| Yamalı, bozulmamış | Yok | 0 |
| `test_office_pilot` içine bilerek düşen test | `selftest:test_office_pilot` | 1 |
| `test_pilot_genel` içine bilerek düşen test | `selftest:test_pilot_genel` | 1 |
| `test_pilot_genel` açılışta çöküyor | `selftest:test_pilot_genel` | 1 |

Bozulmamış eski ve yeni betiğin denetim adları karşılaştırıldı: tek fark silinen iki satır. Aynı makinede süre 258 sn'den 177 sn'ye indi. Bu ölçüm bekleme değişikliğinden önce yapıldı; betik sonra değişmedi.

## Ölçülmeyenler
- Yamanın Windows PowerShell 5.1'de koşması ve gerçek kazanç: ilk PR koşusu gösterir.
- PR kapısı: commit, bağımsız inceleme kaydı ve karar satırı gerekir.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `scripts/ci_verify.ps1` | 85/90 | `68caead7f58942e286b491c79efb3eb205b6e546c1a17653e387f47eb3cf9643` |
| `tools/test_office_pilot.py` | 888/920 | `6e827da6cdf22745921a4bbe3bf941d0026b64b5e3eadc2707c51f5e5b216c25` |
| `scripts/office_verifier_d262.ps1` | 121/135 | `1ec747585117c0150c4aac54907904df3abc960ccf47ce4befe986dc3cd66b3c` |
| `superagent/03_briefs/D-262_BRIEF.md` | 58/130 | `8ab3cc3a67df439eb7cfe292c0ecc942dd90f5356746797d8e7ed7ff11bf79b1` |
| `superagent/03_briefs/D-262_allowlist.json` | 47/70 | `e78f02a129eb7d525146230142469967942282bd2fd07a61a7fc86a203351d70` |
| `superagent/04_docs_memory_context/qa_reports/D-262.json` | 16/32 | `84fb3794f31d34b81f4dcf7bfba0f8853a2fad9ead5e7cd4c0c887d062a7b1ad` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-262** | 2026-12-24 · `windows` CI suresi: `test_office_pilot` ve `test_pilot_genel` ayni iste iki kez kosuyordu; `ci_verify.ps1` sonundaki iki `Sub` satiri kaldirildi, regresyon dongusundeki kosu kaldi, dusen modulun ayrintisi donguye eklendi; `test_sync_roundtrip_cloud` uretim araligi 60 sn yerine 1 sn bekler, urun degeri degismedi · 14 yesil kosuda yineleme medyan 4 dk · is adlari, test sayilari, tabanlar ve sure siniri degismedi · LIMIT SUPERSESSION: DECISION_LOG ->376 · acik: PS 5.1 kosusu ilk PR'da olculur · bagimsiz inceleme: <SONUC> |
```

## TRAP raporu
T1: allowlist dışı dosya değişmedi. T4: hesaplanan süreler `[ESTIMATED]`. T5: bütün dosyalar limit içinde. T6: Linux sonucu PASS sayılmadı. T9: hiçbir iddia gevşetilmedi; bir testin bekleme ortam değeri değişti, test sayısı 42 ve taban aynı.

## Kapanış: bağımsız inceleme (deepseek, `35cef3a`: yüksek 0, orta 0, düşük 4)
- O-1 kabul: iki test `ci_regression.txt` döngüsünde aynı işte koşuyor; `tests` listesine eklemek kaldırılan yinelemeyi geri getirir.
- O-2 kabul: düşen testin ayrıntısının Windows günlüğüne yazılması UNVERIFIED; hata olursa iş kırmızı biter.
- O-3 kabul: yeniden deneme aralığı yalnız testte 1 sn; ürün değeri 60 sn.
- O-4: karar satırı bu kapanışta eklendi, limit aşılmadı.
