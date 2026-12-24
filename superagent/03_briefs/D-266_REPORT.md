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
| **D-266** | 2026-12-24 · iz kaydi `agent_loop.MaskeliTracer` ile yazilmadan once maskelenir; `tracing.py` ve denetim K5 degismedi; kimlik, sayi ve SHA aynen · `checkpoint.json` yazilamazsa eski kayit silinir ve kosu hatayla doner (eski kayittan yanlis devam olculdu) · `agent_loop` CI regresyon listesine eklendi · acik: checkpoint'te plan kimligi yok, silinemeyen eski kayit, Windows · bagimsiz inceleme: <inceleyici> `<sha>` yuksek <n> orta <n> dusuk <n> |
```

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/agent_loop.py` | 390/400 | `906354c08da35d97168af25f263ed6621834bd732d50465e5af6e34145c0a89b` |
| `scripts/ci_regression.txt` | 35/38 | `d82e41aa8ce5684cd25fa650e5d7c8eb175f96c8dfc24512f4b83a25cd92dee1` |
| `scripts/office_verifier_d266.ps1` | 121/135 | `239c58d472fe35c4c963a4a6fb3c8aa71802027b3ab24f2b1d6dc298259db32b` |
| `superagent/03_briefs/D-266_BRIEF.md` | 79/140 | `a3a51ca64f31d3eaf2719a1ca4f1c8605f2eabe0377425348ad3c39c4b261d34` |
| `superagent/03_briefs/D-266_allowlist.json` | 47/80 | `c6b19b9eb0f76e800d3c7e201b9618fe622083790cc79263317dc88a8870c3ee` |
| `superagent/04_docs_memory_context/qa_reports/D-266.json` | 16/32 | `8823c0602803f6bb3277cdca32302f8863bda9d113c5750c21ef57be6b3056b0` |

## TRAP raporu
T1 dondurulmuş dosyaya yazılmadı · T4 yalnız koşulan ölçümler yazıldı · T6 verify kaydı yok · T9 mevcut testler değişmedi · T13 yeni paket yok.

## Açık kalanlar
Brief'teki gap'ler. Depoya commit, push, PR, verify kaydı ve denetim YAPILMADI.
