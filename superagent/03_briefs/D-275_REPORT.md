# D-275 RAPOR — Fleet çıktı özeti ve deneme sınırı

## Gerçek Durum (kanıta bağlı)
İki hata da ölçülerek doğrulandı ve `tools/fleet.py` içinde düzeltildi. Taban `bcefc0e`; Linux, sentetik veri. Bağımsız inceleme YAPILMADI. Windows: UNVERIFIED.

## Önce / sonra
Komut: `python3 -B olc275.py <eski fleet.py>` (depo dışı betik).

| Ölçüm | Eski | Yeni |
|---|---|---|
| Yanlış SHA256 ile `accept` | `ok: True`, `completed`, 1 başarı olayı | `output_rev_mismatch`, `dispatched`, 0 başarı olayı |
| Ardından aynı denemede doğru özet | — | `ok: True`, `completed` |
| Başarısız görev için 10 atama isteği | 10 deneme verildi | 3 verildi, sonra `deneme_siniri:3/3` |
| Aynı denemede art arda ret | 10/10, sınır yok | Aynı (beyanlı gap) |

## Testler
| Komut | Sonuç |
|---|---|
| `python3 -B tools/fleet.py --self-test` | 31 OK (25), çıkış 0 |
| Eski davranış, yeni testler | F26, F27, F29 düşüyor |
| 10 bozma denemesi | 10'u yakalandı |
| `python3 -B tools/agent_runner.py --fleet-demo` | `completed`, çıkış 0 |
| `bash scripts/ci_verify.sh` (geçici klon) | Ürün testlerinin hepsi geçti; çıkış 1. Düşen yalnız karar kapısı: DECISION_LOG satırı ve inceleme kaydı yok |

F25, F28 ve F30 eski davranışta da geçer: ret nedenlerini, özet işlevini ve sınırın bir erken olmadığını denetler. Var olan testlerde yalnız üç `output_rev` girdisi değişti, koşul değişmedi.

## DECISION_LOG satır önerisi
Kapanışta, inceleme sonucu ve operatör onayıyla yazılır. Dosyaya yazılmadı.

```
| **D-275** | <tarih> · `fleet.accept`: `output_rev` teslim edilen dosyalarin ozeti (`output_digest`) degilse `output_rev_mismatch`, kabul izi yazilmaz; serbest revizyon adi artik gecmez · `fleet.dispatch`: ayni gorev en cok 3 deneme (`MAX_ATTEMPTS`, MASTER_FABRIKA:919), sonra ValueError `deneme_siniri:3/3` · D-197 ozet bagi tamamlandi · LIMIT SUPERSESSION: fleet 520->560, DECISION_LOG 372->376 · acik: ayni denemede accept tekrari sinirsiz, yeni gorevle asma, FLEET_CONTRACT guncel degil, Windows · bagimsiz inceleme: <inceleyici> `<sha>` yuksek <n> orta <n> dusuk <n> |
```

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/fleet.py` | 546/560 | `5c0691218e8a9435be64ce9351bb8a0bee10b011742e386842810f16f7a7c6fc` |
| `scripts/ci_regression.txt` | 40/43 | `eb8ec3afd7aba67aa623783952c7210d639c45768669eadbca599be8ce20da23` |
| `scripts/office_verifier_d275.ps1` | 121/135 | `216918ac5890c50be4c580b7bbe997bfbe544c7b7ab326a4d6f4c13752c27f0b` |
| `superagent/03_briefs/D-275_BRIEF.md` | 85/140 | `9294a1c3709d8df44e29d4461c0ff279c0f53d7c83385e09efebb8129cb497ef` |
| `superagent/03_briefs/D-275_allowlist.json` | 47/80 | `f46c50c69fb8d5a58129dac315b309faa58739cda51fd62c317b7228653e3cc8` |
| `superagent/04_docs_memory_context/qa_reports/D-275.json` | 16/32 | `e9cf90503157e7fec82297f5372897cc59c1c73075aebefe56a627c1ffa35a51` |

## TRAP raporu
T1 dondurulmuş dosyaya yazılmadı · T4 yalnız koşulan ölçümler yazıldı · T6 verify kaydı yok · T9 test koşulu gevşemedi · T13 yeni paket yok.

## Açık kalanlar
Brief'teki gap'ler. Depoya commit, push, PR, verify kaydı ve denetim YAPILMADI.

## Kapanış: bağımsız inceleme (deepseek `d5d8584`: yüksek 0, orta 1, düşük 2)
- O-1 kabul: özet denetimi kendi kendine tutarlılık ölçer; baytların kaynağı kanıtlanmaz. Eski davranışta hiç denetim yoktu, PR ekliyor. `[CAPABILITY_GAP: kotu_niyetli_dogrulayici]` olarak beyanlı; işçi-worktree bağı ayrı karar.
- D-1 kabul: `output_digest` docstring'i tam değil.
- D-2 kabul: deneme bütçesi her atamayla tükeniyor; brief "en çok 3 kez atanır" ifadesiyle tutarlı.
- Windows: UNVERIFIED.
