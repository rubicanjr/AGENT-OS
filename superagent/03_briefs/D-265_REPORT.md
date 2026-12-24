# D-265 RAPOR — olay ve devam kayıtlarında maskeleme

## Gerçek Durum (kanıta bağlı)
`incidents.jsonl` ve `checkpoint.json` artık maskeli yazılıyor; eski satırlar değişmiyor. Taban `bce3ae8`. Ölçümler Linux'ta, uydurma değerle yapıldı. Bağımsız inceleme YAPILMADI; Windows koşusu yok. Yazan ve okuyan yerler brief'in KANIT bölümündedir.

## Davranış
| Alan | Önce | Sonra |
|---|---|---|
| Olay: belirti, kök neden, düzeltme, kural metni | Açık | Maskeli |
| Olay: kimlik, sınıf, karar, sayaç, durum, zaman | Aynen | Aynen |
| Devam kaydı: mesaj metni, araç argümanları | Açık | Maskeli |
| Devam kaydı: adım, tamamlananlar, `rep`, `arm`, roller, kimlikler, `tests` sayıları, `touched_files` | Aynen | Aynen |
| Eski olay satırları | — | Bayt-aynı |

## Testler
- Sayılar: `redaction` 40 (37), `incident_log` 17 (15), `approvals` 36 (31), `agent_loop` 21 (değişmedi). Hepsi geçti.
- Eski kod yeni testle: D265-1, D265-5 ve I16 düşüyor. D265-2, D265-3, D265-4 ve I17 eski kodda da geçer; bunlar bozulma denetimidir. V1–V3 yeni işlevi sınar, eski kodda karşılığı yok.
- 14 bozma denemesinin 14'ü yakalandı.
- Tam `ci_verify.sh` (geçici klon): ürün testlerinin hepsi geçti. Çıkış 1; düşen yalnız karar kapısıdır: DECISION_LOG satırı ve inceleme kaydı yok.

## Ofis günlüğü (kod yazılmadı)
Ölçüm: konsol yolu `office_control._execute("emit")`, geçici günlük, `sk-UYDURMA00000`.

| Alan | Sonuç |
|---|---|
| `task_id`, `action`, `detail` | Kabul edilir, günlüğe açık yazılır, `/events` ve emit yanıtında görünür |
| `role`, `status` | Reddedilir (kapalı liste) |

`detail` alanı `Bearer ...` ve `token: ...` metnini de kabul eder. Bağlantı cümlesi ve e-posta `SAFE_RE` yüzünden reddedilir (`office_control.py:18`, `:184`-`:188`). Konsolun kendi düğmesi `detail` için sabit metin gönderir (`office3d_console.js:209`); değer görev ve eylem alanından ya da doğrudan istekten girer. Depodaki 10 günlük kaydının hiçbirinin `detail` alanı maskelemeyle değişmiyor.

**Yazımda maskelemek akışı bozar mı?** Pilot kartlarında evet, diğer olaylarda hayır.
- **Özetten sonra maskelemek:** `evidence_sha256` tutmaz (ölçüldü). `office_pilot.py:318` bunu reddeder; tarama durduğu için bütün pilot kartları okunamaz (koddan okundu).
- **Özetten önce maskelemek:** Özet tutar ve bugünkü pilot testleri geçer. Ama kartta rastgele üretilen onay değeri `sk-` kalıbına denk gelebilir: 200.000 uydurma kapanış kartının 20'si değişti. O zaman `append_card` yazdığı kartı aynı bulmaz ve işlem hata verir; satır günlükte kalır (koddan okundu, koşulmadı).
- **Diğer olaylar:** Tarama `D205-` ve `GEN-` dışındaki görevleri özet denetiminden önce atlar (`office_pilot.py:315`).

**Öneri (ayrı karar, `office_control.py` boşalınca):** Maskelemek yerine girişte reddet. `_bad_emit`, `task_id`, `action` ve `detail` için `redaction.has_secret` doğruysa 400 dönsün. Görev ve eylem kimliktir; maskelenirse iki ayrı görev aynı ada düşebilir. Pilot kartları bu yolla yazılamaz (`reserved_pilot_task`), kart akışı etkilenmez. `has_secret` dar kümedir, `token: ...` metnini kapsamaz. Onu kapatmak için `office_stream.append` yalnız pilot dışı olaylarda `detail` alanını özetten önce maskeleyebilir.

## `tracing.py` (kod yazılmadı)
**Neden reddediliyor:** `independent_audit.py:8`, `tools/compaction.py` ve `tools/tracing.py` dosyalarını sabit `FROZEN` listesinde tutar. K5 (`:55`-`:62`), karar commit'inin `git show --stat` çıktısında bu adlardan birini görürse BULGU verir; içeriğe ya da allowlist'e bakmaz, istisna yolu yoktur. Denetim aracı D-107 ile geldi. CI yalnız aracın kendi testini koşar; denetimi operatör elle çalıştırır.

**Hangi karar çözer:** İki yol var, ikisinde de `independent_audit.py` değişmez.
1. **Önerilen: maskelemeyi çağırana almak.** Üründe `Tracer` kuran tek yer `agent_loop.py:126`. Oradaki `Tracer`, `log` verisini önce `mask_value` ile maskeleyen bir alt sınıfla değişir. Ölçüldü: bugünkü sınıf üç satırda iki gizli değeri açık bıraktı, alt sınıf hiçbirini bırakmadı; SHA aynen kaldı, `agent_loop` testleri geçti. `tracing.py` değişmediği için K5 bulgu vermez. Yeni karar yalnız `agent_loop.py` ve testini açar. Sınır: `Tracer`'ı doğrudan kuran yeni bir kod maskelemeyi atlar.
2. **Dosyayı değiştirmek.** Operatörün, dondurmayı bu dosya ve tek commit için açıkça geçersiz sayan bir kararı gerekir. K5 yine BULGU verir; karar bunu beklenen bulgu olarak yazar.

## DECISION_LOG satır önerisi
Kapanışta, inceleme sonucu eklenerek yazılır. Dosyaya yazılmadı.

```
| **D-265** | 2026-12-24 · olay ve devam kayitlari yazilirken maskelenir (`redaction.mask_value`): `incidents.jsonl` icinde yalniz dort serbest metin alani, `checkpoint.json` icinde yalniz mesajlar; kimlik, yol, SHA, sayi ve eski satirlar aynen · maskelenemeyen durum yazilmaz, hata cagirana cikar · LIMIT SUPERSESSION: redaction 200->225 · acik: ofis gunlugu ve konsol girisi (oneri: giriste ret), tracing (oneri: agent_loop'ta maskeleme, K5 degismez), `touched_files` icindeki deger, sayi olarak duran deger, Windows · bagimsiz inceleme: <inceleyici> `<sha>` yuksek <n> orta <n> dusuk <n> |
```

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/redaction.py` | 215/225 | `9a06147ec6703cfd2554e7a81744095ae30e729a9e89908a6663400c557bff2d` |
| `tools/incident_log.py` | 168/170 | `ba1facdc37dbe78b6da854c6223a9b7d1e01372d73b35fbf669e02d49655ec03` |
| `tools/approvals.py` | 320/330 | `837c7e455e78f9e219f0f39ed80d51eb0eb4973bcf2129fe80d1e68896dd2718` |
| `tools/test_approvals.py` | 189/200 | `007232e8b8c6f4feebd961b3bda966ad56eae0494a7a9c27e57888bb38ad31f0` |
| `scripts/ci_regression.txt` | 34/38 | `c25227566db0097c58e30e9ab2001c1c15bd20a0f87d65fdfa5f188d3c93b5b3` |
| `scripts/office_verifier_d265.ps1` | 121/135 | `4f0139496ea1d570e0f096d5f0912fca4a442d5b864d0f2a0e0a71186a9b655d` |
| `superagent/03_briefs/D-265_BRIEF.md` | 95/140 | `1508f5ad3489cb4de6b62364aae9c553b5751d36e9b48bdc5343a223041f71c7` |
| `superagent/03_briefs/D-265_allowlist.json` | 56/80 | `c8141d1884102424df9c146d9a0dfc81fe2dec0ae7358217e294c3aa596d78ee` |
| `superagent/04_docs_memory_context/qa_reports/D-265.json` | 16/32 | `3f0be3c6faca98256c8e3322f05e3eaaa4cc975f0e9ce31a8a92c770ee721b4e` |

## TRAP raporu
T1 dondurulmuş dosyaya yazılmadı · T4 yalnız koşulan ölçümler yazıldı, okunan adımlar ayrıca belirtildi · T5 `incident_log` limitine 2 satır pay kaldı · T6 verify kaydı yok · T7 depodaki günlüğe yazılmadı · T9 mevcut testler değişmedi · T13 yeni paket yok.

## Açık kalanlar
- Brief'teki gap'ler.
- `tests` listesinde yalnız en hızlı modül (`incident_log`) var: karar kapısı en az bir modül ister, diğerleri `ci_regression.txt` ile aynı işte zaten koşuyor.
- Depoya commit, push, PR, verify kaydı ve denetim YAPILMADI.

## Kapanış: bağımsız inceleme (deepseek; ilk tur `50564c1`: yüksek 0, orta 2, düşük 5; delta `4312786`: yüksek 0, orta 1, düşük 4)
- İlk tur O-1/O-2 düzeltildi: maskeleme hatası artık `False` diye yutulmaz, çağırana çıkar; eski dosya kalır.
- [CAPABILITY_GAP: kisa_ve_ic_ice_deger] (delta O-1): alan adına bakan kural 4 karakterden kısa değerde ve değeri sözlük olan alanda (`{"token": {"v": "..."}}`) çalışmaz; yalnız biçimi belli değerler kapanır.
- [CAPABILITY_GAP: arac_adi]: `checkpoint.json` içindeki `tool` alanı maskelenmez.
- D-1: maskeleme hatasında koşu durur; duraklatma yolu D-266'da ele alınır.
- D-2, D-3 kabul: `approvals` ve `redaction` testleri `ci_regression.txt` ile koşar; maskelenen JSON metninin boşlukları değişir.
