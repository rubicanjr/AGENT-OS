# D-268 RAPOR — JWT maskeleme ve iç içe değer

## Gerçek Durum (kanıta bağlı)
JWT artık `mask_strict`, `has_secret` ve `mask_secrets` tarafından aynı kalıpla tanınıyor. `{"token": {"v": "..."}}` değeri `mask_value` yolunda kapanıyor. Taban `7414668`. Ölçümler Linux'ta, uydurma değerle. Bağımsız inceleme YAPILMADI. Windows: UNVERIFIED.

## Yanlış yakalama
| Girdi | Adet | Yanlış eşleşme |
|---|---|---|
| SHA, SHA256, GEN kimliği ve dosya yolu içeren satır | 300.000 | 0 |
| Düz base64 / base64url (1500 bayt) | 40.000 | 0 |
| Noktasız base64 JSON (`eyJ...`) | 100.000 | 0 |
| Depodaki satırlar, eski/yeni üç işlev | 103.704 | 0 (tek fark bu yamanın kendi testindeki JWT örneği) |
| Depodaki JSON belgeleri, eski/yeni `mask_value` | 293 | 0 |
| Noktayla ayrılmış rastgele base64url üçlü | 300.000 | 26 (beyanlı; gerçek belirteçle aynı biçimde) |

## Süre
JWT kalıbı, 14 zorlayıcı girdinin en yavaşı: 100 KB yaklaşık 0,015 sn, 1 MB yaklaşık 0,1 sn. Süre doğrusal. Normal metinde `mask_secrets` 1 MB: eski 0,406 sn, yeni 0,407 sn. `(?!eyJ)` koruması kaldırılınca self-test 300 saniyede bitmedi.

## İç içe değer
| Girdi | Önce | Sonra |
|---|---|---|
| `{"token": {"v": "<değer>"}}` | Açık | Maskeli |
| `{"token": {"type": "string", "id": ..., "count": "1200"}}` | Aynen | Aynen |
| `{"tokens": {"v": "1200"}}`, `token_count` | Aynen | Aynen |
| `{"token": "abc"}` (4 karakterden kısa) | Açık | Açık |

Bütün alt alanlar üst adı devralsaydı `type`, `id`, `count`, `sha`, `token_count` da maskelenirdi (ölçüldü); bu yüzden yalnız altı taşıyıcı ad devralır.

## Testler
- `redaction` 45 (40); hepsi geçti. Mevcut testler değişmedi.
- Eski davranışla J1, J2 ve V4 düşüyor. J3 ve B3 bozulma ve süre denetimidir.
- 8 bozma denemesinin 8'i yakalandı (biri 300 saniyelik süre aşımıyla).
- Tam `ci_verify.sh` (geçici klon): ürün testlerinin hepsi geçti. Çıkış 1; düşen yalnız karar kapısıdır: DECISION_LOG satırı ve inceleme kaydı yok.

## D-267 ile ilişki
`d-267-gizli-girdi` (`de2d252`) üzerine bu `redaction.py` geçici kopyada konarak ölçüldü: giriş denetimi (`office_control._gizli`) `detail` alanındaki JWT'yi eskiden geçiriyordu, artık yakalıyor; normal metin geçiyor. `office_control` 62 ve `test_gizli_girdi` 8 testi geçti. `office_control.py` değişmedi.

## DECISION_LOG satır önerisi
Kapanışta, inceleme sonucu eklenerek yazılır. Dosyaya yazılmadı.

```
| **D-268** | 2026-12-24 · JWT (`eyJ...` + nokta) kalibi `redaction._TOKEN` icinde; `mask_strict`, `has_secret`, `mask_secrets` ayni kalibi kullanir · noktasiz base64, SHA, GEN, yol aynen; sure dogrusal · `mask_value`: gizli adli alanin altindaki v/val/value/raw/plain/plaintext kapanir, sayac ve kimlik alanlari aynen · LIMIT SUPERSESSION: redaction 225->270 · acik: 4 karakterden kisa deger, diger alt alanlar, duz metinde ic ice deger, `eyJ` ile baslamayan baslik, Windows · bagimsiz inceleme: <inceleyici> `<sha>` yuksek <n> orta <n> dusuk <n> |
```

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/redaction.py` | 256/270 | `ce81553740683a186b93b895e24cbea1b87723c39b86570bb9296730414b6b33` |
| `scripts/ci_regression.txt` | 40/38 | `5e3d0b78697fe0522a999c4e5d9dbf2442ad07296febcd5d3d02ba3f5a01bd65` |
| `scripts/office_verifier_d268.ps1` | 121/135 | `57a7405caccd873fa47b752bf7bae7483c455fe21a8980eaad8e43619c982d62` |
| `superagent/03_briefs/D-268_BRIEF.md` | 65/140 | `03571a43bde4fa7d16205e7f19b795580aa1d35d3b92c8c540fdc5a3eccad90a` |
| `superagent/03_briefs/D-268_allowlist.json` | 47/80 | `f6b7d8c8dadbe385cef202c6b0555198528ce3d745baaef77e40b4f983baf101` |
| `superagent/04_docs_memory_context/qa_reports/D-268.json` | 16/32 | `b242efa0a97b312cd9f3e6fe5d080ce47852312e26dd775e9d0b3a9014c32b89` |

## TRAP raporu
T1 dondurulmuş dosyaya yazılmadı · T4 yalnız koşulan ölçümler yazıldı · T6 verify kaydı yok · T9 mevcut testler değişmedi · T13 yeni paket yok.

## Açık kalanlar
Brief'teki gap'ler. Depoya commit, push, PR, verify kaydı ve denetim YAPILMADI.

## Kapanış: bağımsız inceleme (deepseek; ilk tur `f803f56`: yüksek 0, orta 1, düşük 3; delta `6ac7efc`: yüksek 0, orta 1, düşük 1)
- İlk tur O-1 düzeltildi: `ci_regression.txt` birleşik dalda 40 satırdır. LIMIT SUPERSESSION: 38->43; pay sonraki iki karar içindir. Delta O-1 bu beyanla kapandı.
- D-1 ölçüldü: `jwt_` önekli ve başlığında ikinci `eyJ` olan JWT'de başlığın ilk parçası açık kalır; içerik ve imza kapanır. Kabul: başlık anahtar taşımaz.
- D-2 beyanlı: `eyJ` ile başlayan, noktayla ayrılmış rastgele metin de yakalanır ve konsolda reddedilir.
- D-3 kabul: `agent_runner` ve `compaction_policy` ortak kalıbı kullanır; JWT'ye özel testleri yoktur.
