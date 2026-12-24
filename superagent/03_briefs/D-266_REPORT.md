# D-266 RAPOR — iz kaydı ve yazılamayan devam kaydı

## Gerçek Durum (kanıta bağlı)
`trace.jsonl` artık maskeli yazılıyor, `tracing.py` değişmedi. Eski `checkpoint.json`'dan yanlış devam gerçek bir yoldu ve düzeltildi. Taban `bce3ae8` + D-265 yaması. Ölçümler Linux'ta, uydurma değerle. Bağımsız inceleme YAPILMADI; Windows koşusu yok. Yazan ve okuyan yerler brief'in KANIT bölümündedir.

## Davranış
| Durum | Önce | Sonra |
|---|---|---|
| İzdeki hata metni | Bağlantı cümlesi ve e-posta açık | Maskeli |
| İzdeki kimlik, sayı, SHA, olay sırası | Aynen | Aynen |
| Kayıt yazılamadı | Sessiz; eski kayıt durur, devam yanlış adımları atlar | Eski kayıt silinir, koşu `checkpoint_yazilamadi` hatasıyla döner |
| Kayıt yazıldı | Hatasız duraklar | Aynı |

Davranış değişikliği: onay beklerken kaydı yazılamayan koşu artık `ok: false` döner.

## Testler
- `agent_loop` 26 (21); hepsi geçti. Modül CI regresyon listesinde yoktu, eklendi.
- Eski davranışla D266-1, D266-3, D266-4 ve D266-5 düşüyor. D266-2 iki durumda da geçer; bozulma denetimidir.
- 6 bozma denemesinin 6'sı yakalandı.
- Tam `ci_verify.sh` (geçici klon): ürün testlerinin hepsi geçti. Çıkış 1; düşen yalnız karar kapısıdır: DECISION_LOG satırı ve inceleme kaydı yok.

## DECISION_LOG satır önerisi
Kapanışta, inceleme sonucu eklenerek yazılır. Dosyaya yazılmadı.

```
| **D-266** | 2026-12-24 · iz kaydi `agent_loop.MaskeliTracer` ile yazilmadan once maskelenir; `tracing.py` ve denetim K5 degismedi; kimlik, sayi ve SHA aynen · `checkpoint.json` yazilamazsa eski kayit silinir ve kosu hatayla doner (eski kayittan yanlis devam olculdu) · `agent_loop` CI regresyon listesine eklendi · acik: checkpoint'te plan kimligi yok, silinemeyen eski kayit, Windows · bagimsiz inceleme: deepseek `e2fc6be` yuksek 0 orta 2 dusuk 3; delta `84879b0` yuksek 0 orta 3 (gerekceli kabul / kayit) dusuk 4 |
```

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/agent_loop.py` | 397/400 | `679958b2a0f88458fc5bec3ed15b898382702311027b3f084cdbbee1f658668b` |
| `scripts/ci_regression.txt` | 35/38 | `d82e41aa8ce5684cd25fa650e5d7c8eb175f96c8dfc24512f4b83a25cd92dee1` |
| `scripts/office_verifier_d266.ps1` | 121/135 | `239c58d472fe35c4c963a4a6fb3c8aa71802027b3ab24f2b1d6dc298259db32b` |
| `superagent/03_briefs/D-266_BRIEF.md` | 79/140 | `a3a51ca64f31d3eaf2719a1ca4f1c8605f2eabe0377425348ad3c39c4b261d34` |
| `superagent/03_briefs/D-266_allowlist.json` | 47/80 | `0f6a39ebd680955aa089d93913c23a71694176e66eaa6394a36ff44c55043366` |
| `superagent/04_docs_memory_context/qa_reports/D-266.json` | 16/32 | `8823c0602803f6bb3277cdca32302f8863bda9d113c5750c21ef57be6b3056b0` |

## TRAP raporu
T1 dondurulmuş dosyaya yazılmadı · T4 yalnız koşulan ölçümler yazıldı · T6 verify kaydı yok · T9 mevcut testler değişmedi · T13 yeni paket yok.

## Açık kalanlar
Brief'teki gap'ler. Depoya commit, push, PR, verify kaydı ve denetim YAPILMADI.

## Kapanış: bağımsız inceleme (deepseek, `e2fc6be`: yüksek 0, orta 2, düşük 3)
- İnceleme öncesi ek: maskelenemeyen durum da "yazılamadı" sayılır; D266-3 bunu ölçer.
- O-1 kabul: dosya tektir ve başarılı her yazım önceki koşunun kaydını zaten siler. Yazılamadığında silmek, devam noktasını kaybettirir ama yanlış adımdan devamı önler.
- O-2 beyan: kaydı yazılamayan duraklama `ok: false` döner ve `eval_runner` onu başarısız ölçüm sayar; `error` alanı nedeni ayırır.
- D-1 beyanlı; D-2 yeni değil (`scrub` da özyinelidir); D-3 kabul: test sayısını `ci_regression.txt` ölçer.

Delta inceleme (`84879b0`: yüksek 0, orta 3, düşük 4)
- D266-2 kararsızdı: iki ayrı anda alınan `elapsed` milisaniyede karşılaştırılıyordu (80 koşuda 26 hata). Artık yalnız tipi ölçülür, değeri ölçülmez. Düzeltmeden sonra seri 60 koşuda hata yok.
- Paralel 200 koşuda 2 kez "trace dosyasi yazildi" düştü: D-96'dan beri sabit geçici dosya adı paylaşılır. CI seri koşar; değiştirilmedi.
- O-1 bu kayıtla kapandı. O-2: D-265 dosyaları D-265 merge edilince farktan çıkar; PR ondan sonra açılır.
- İlk turun O-2'si açık sınır olarak kalır: `paused: true` ile `ok: false` birlikte dönebilir.

Sınır güncellemesi (delta `e0afe8f`: yüksek 0, orta 1, düşük 1)
- LIMIT SUPERSESSION: ci_regression 38->41, DECISION_LOG 366->370. Dallar sırayla birleşince ortak listeler uzuyor; eski sınır verifier'ı düşürüyordu. Pay: 1-3 satır.
