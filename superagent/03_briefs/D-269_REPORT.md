# D-269 RAPOR — konsol girişinde ad=değer reddi

## Gerçek Durum (kanıta bağlı)
Konsol isteği artık `api_key=...`, `password: ...`, `şifre: ...` biçimli değerde 400 `message_contains_secret` döner. `desk-Setup2024` ve `risk-Analizi2024x` reddedilmez. `has_secret` ve maskeleme değişmedi. Taban `a8ea0a7`. Ölçümler Linux'ta, uydurma değerle. Bağımsız inceleme YAPILMADI. Windows, gerçek tarayıcı ve gerçek sağlayıcı: UNVERIFIED.

Ölçüm betikleri ve ham çıktıları teslimdeki `D-269_OLCUM.md` ekindedir; depoya girmez.

## Diğer yollar
`has_secret`, `mask_strict`'in metni değiştirip değiştirmediğidir; aralarında fark yok. Eski ve yeni `has_secret`, `mask_strict`, `mask_secrets`, `mask_value` 111.192 depo satırında ve 24.009 sentetik metinde aynı sonucu verdi (0 fark). `agent_runner`, `compaction_policy` ve `privacy_log` dosyaları değişmedi; S11 bunu sınar.

## Kalıp seçimi: yanlış ret
| Metin | Geniş küme (`mask_secrets`) | Yalnız rakam şartı | Seçilen |
|---|---|---|---|
| Kalıbı ayarlarken kullanılan 155 örnek | 37 | 9 | 2 |
| Zorlayıcı liste 1 (50 örnek; bir kez ayara katıldı) | 16 | 16 | 7 |
| Zorlayıcı liste 2 (50 örnek; ayara katılmadı) | 17 | ölçülmedi | 11 |
| Depodaki 111.192 satır | 30 | ölçülmedi | 12 |
| Commit metinleri, 3.243 satır | ölçülmedi | ölçülmedi | 0 |

- Zorlayıcı listelerin her cümlesi bilerek `token:` ya da `password:` ile başlayıp alışılmadık bir sözcükle sürer. Gerçek oran değildir, en kötü durumdur.
- Depodaki 12 satırın hiçbiri düz yazı değil: dokuzu kod ve belge örneği (`?token=abc12345`), üçü dış README'deki gerçek görünümlü `sealed_token`. Depoda bu adlardan biri ve ayraç geçen 152 satır var; kalanları bu kuralla reddedilmedi.
- Kabul gerekçesi: ret, metin hiçbir yere yazılmadan döner ve kullanıcı metni düzeltip yeniden gönderir. Oran operatöre yüksek gelirse seçenekler aşağıda.

## Kalıp seçimi: yakalama
Değer türü başına 2.000 uydurma metin; İngilizce ad / Türkçe ad, yüzde.

| Değer | Geniş küme | Seçilen |
|---|---|---|
| Harf + rakam, hex, `Uydurma2345`, 8+ rakam | 100 / 0 | 100 / 100 |
| İşaretli (`!@#*+?.`) | 93,1 / 0 | 89,2 / 88,6 |
| Yalnız karışık harf | 57,3 / 0 | 94,5 / 93,3 |
| Yalnız küçük harf | 58,9 / 0 | 0 / 0 (beyanlı) |

Yalnız küçük harfli değer `password=required` ve `token=string` ile aynı biçimdedir.

## `sk-` yanlış reddi
| Ölçüm | Sonuç |
|---|---|
| Denenen 9 ad: önce / sonra ret | 8 / 0 |
| Yalın `sk-` anahtarı, 8-48 karakter, uzunluk başına 20.000 | 0 kaçan |
| `desk` gibi sözcüğe boşluksuz bitişik, 19 karakter ve üstü | 0 kaçan |
| Aynısı, 8 / 10 / 12 / 16 karakter (20.000'de) | 119 / 56 / 18 / 3 kaçan (beyanlı) |

**Neden yalnız konsolda:** Aynı istisna maskeye konunca self-test sabit tohumla geçti, ama `desk-Setup2024` D-261'in `beyanli` listesinde olmayan bir fark olarak açıldı; 200.000 rastgele metinde 92 beyansız fark çıktı. Kabul etmek `beyanli` listesini genişletmek, yani testi gevşetmek olurdu.

## Süre
22 zorlayıcı girdinin en yavaşı (`token=` yinelemesi): 30 KB 0,05 sn, 300 KB 0,54 sn, 1,2 MB 2,5 sn; doğrusal. Konsol gövdesi en çok 8 KB'dir (`MAXBODY`).

## Testler
| Komut | Sonuç |
|---|---|
| `python3 -B tools/redaction.py --self-test` | 49 OK (45), çıkış 0 |
| `python3 -B tools/test_gizli_girdi.py --self-test` | 11 OK (8), çıkış 0 |
| Yeni `test_gizli_girdi.py`, eski kod | S9 ve S10 düşüyor (`failures=2`) |
| 10 bozma denemesi | 10'u yakalandı |
| `bash scripts/ci_verify.sh` (geçici klon) | Ürün testlerinin hepsi geçti; çıkış 1. Düşen yalnız karar kapısı: DECISION_LOG satırı ve inceleme kaydı yok |

S11 ve G3 eski davranışın korunduğunu denetler, eski kodda da geçer. G1 ve G2 yeni işlevi sınar. "`YAZI` istisnası her biçimde" bozması ilk turda kaçtı; G1'e iki örnek eklenince yakalandı.

## Operatör seçenekleri
1. **Bu yama (önerilen).**
2. **Daha az yanlış ret:** `ad: değer` biçimi yalnız tırnaklıysa ya da `=` ile yazılırsa reddedilir. `şifre: Uydurma123` geçer.
3. **Daha sıkı:** `=` sonrası her sözcük reddedilir. `password=gizliparolam` yakalanır, `password=required` da reddedilir.

## DECISION_LOG satır önerisi
Kapanışta, inceleme sonucu eklenerek yazılır. Dosyaya yazılmadı.

```
| **D-269** | 2026-12-24 · konsol isteginde ad=deger (`api_key=`, `password:`, `sifre:`, `parola:`) reddedilir: `redaction.giris_gizli`, yalniz `office_control._gizli` cagirir; `has_secret` ve maskeleme degismedi (`agent_runner`, `compaction_policy`, `privacy_log` ayni) · `desk-Setup2024` gibi adlar konsolda reddedilmez, maskede eski kural surer · yanlis ret olculdu: depo 12/111192 satir, commit metni 0/3243 · LIMIT SUPERSESSION: redaction 270->320, test_gizli_girdi 200->215, DECISION_LOG 368->372; ci_regression 40 satir, sinir 43 ayni · acik: yalniz kucuk harfli parola, `sifre: Ahmet-123`, ayracsiz yazim, Windows · bagimsiz inceleme: <inceleyici> `<sha>` yuksek <n> orta <n> dusuk <n> |
```

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/redaction.py` | 303/320 | `7031a001849a21708bef3da24a4b7ba7e718fee27e717b309733527d917ed32f` |
| `tools/office_control.py` | 790/800 | `3b3e6dbbb3abac039f3b2612495bce7ce31e059cbc2fd37692e0dc141f9227da` |
| `tools/test_gizli_girdi.py` | 196/215 | `4430444e215834ec58fc5f101bf27524feccce68b08d0aa1dddcfce336312f5c` |
| `scripts/ci_regression.txt` | 40/43 | `1a6a5bb45b5d534c39b59a21b34fbb3941fe2d2d588504b544d8a3780e11083a` |
| `scripts/office_verifier_d269.ps1` | 121/135 | `9c4285a5663d0c2f70135fe475dd368e3323559851ae2d693c495dda1d2000df` |
| `superagent/03_briefs/D-269_BRIEF.md` | 80/140 | `61da7f023e0adc7891e469dc983019420d28e33a0e7c3b315d06ab2afd3b4095` |
| `superagent/03_briefs/D-269_allowlist.json` | 54/80 | `19f34a966ee44bc4b07e5f09891fa47d3a01da5d319a809d3274d869aa45bdfe` |
| `superagent/04_docs_memory_context/qa_reports/D-269.json` | 16/32 | `6f1cac8562de9d7b7313fc8d1af3e4302f17485423d9f2e9b7d9d3c00c9e0cfa` |

## TRAP raporu
T1 dondurulmuş dosyaya yazılmadı · T4 yalnız koşulan ölçümler yazıldı · T6 verify kaydı yok · T9 mevcut testler değişmedi · T13 yeni paket yok.

## Açık kalanlar
Brief'teki gap'ler. Depoya commit, push, PR, verify kaydı ve denetim YAPILMADI.

## Kapanış: bağımsız inceleme (deepseek; ilk tur `4d0429a`: yüksek 0, orta 2, düşük 4; delta `60e1ea1`: yüksek 0, orta 0, düşük 2)
- İlk tur O-1, O-2 ve D-1 düzeltildi; delta hepsini KAPANDI saydı. O-1: `token: D-gizliDeger123` artık reddedilir, `token: D-125` geçer.
- D-2/D-3 kabul (yalnız yanlış ret, sızma yok): `token: D205-abc` ve `token: INC-1234` reddedilir; gerçek kimlikler bu biçimde değildir.
- D-2..D-4 (ilk tur) kabul: `_KEY.replace` kırılganlığı G1 ile korunur; `=`/`:` ayracı farkı ve `_GIRIS_SK` sabit listesi beyanlı yanlış-ret sınıfındadır.
- Windows, gerçek tarayıcı ve canlı HTTP yolu: UNVERIFIED.
