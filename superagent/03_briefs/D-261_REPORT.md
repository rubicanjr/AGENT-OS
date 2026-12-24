# D-261 RAPOR — maskeleme açığı (inceleme sonrası sürüm)

## Gerçek Durum (kanıta bağlı)
İlk sürüm (`6209b84`) bağımsız incelemede yüksek 1, orta 5, düşük 4 aldı. Bu sürüm bulguları işler; **yeniden incelenmedi**. Commit, push, PR, verify ve denetim YAPILMADI. Windows ve gerçek sağlayıcı ÖLÇÜLMEDİ.

## Bulgu kararları
| Bulgu | Karar |
|---|---|
| O-1 yüksek, e-posta daraldı | Düzeltildi. Eski kalıp aynen içeride; iki istisna: git adresi ve paket sürümü |
| O-2, D-4 ret kararı geniş | Düzeltildi. Ret yalnız dar kümeyle; ad=değer ne yanıtı ne sıkıştırmayı engeller |
| O-3 sistem metni bozuluyor | Ölçüldü, doğru. Sistem metni ve sağlayıcı yanıtı dar maskelenir; açık kalanlar brief'te |
| O-4 anahtar önünde harf | Düzeltildi. Tek istisna `task-`, `disk-` gibi dokuz sözcük + küçük harf/rakam ya da tek sözcük |
| O-5 `tests` listesi | Değişmedi (ana oturum kararı): altı modül `ci_regression.txt` ile aynı işte koşuyor, ikinci koşu `windows` süresini uzatır |
| O-6 beş modül korunan yol olsun | Öneri: `memory`, `memory_recall`, `privacy_log`, `fleet`, `compaction_policy` ayrı kararla `ci_protected_paths.txt`'e alınsın |
| D-1 `memory_recall` kimliği | Değişmedi: kimlik maskeli metinden üretilir. Yeni kapsanan metin bir kez yinelenen satır açabilir |
| D-2 `pass_word` | Eklendi; depoda yeni yanlış eşleşme 0 |

## Eski/yeni karşılaştırma
Eski kalıplar `7bfe484`'ten alındı ve testte sabit tutuldu.

| Ölçüm | Eskinin yakaladığı | Yeninin bıraktığı, beyanlı | Beyansız |
|---|---|---|---|
| Rastgele anahtar metni, 5 tohum | 422.317 metin | Sayılmadı | 0 |
| Rastgele e-posta metni, 5 tohum | 432.910 metin | Sayılmadı | 0 |
| Depo, anahtar (102.437 satır) | 15 satır | 4: `Task-Specific`, `task-irrelevant`, `task-breakdown` ×2 | 0 |
| Depo, e-posta | 21 satır | 3: `three@0.169.0` ×2, `node@10.71.0` | 0 |
| Altı modülün gerçek işlevleri, 5 tohum | 100.000 metin denendi | Sayılmadı | 0 |

Bu ölçüm bir kez beyansız fark buldu (`ask-` sözcüğü); o istisna kaldırıldı. CI'da aynı test tek tohumla koşar.

## Testler (Linux, Python 3.10)
- `redaction` 37, `memory` 16, `memory_recall` 17, `privacy_log` 10, `fleet` 25, `compaction_policy` 20, `test_agent_runner` 25: hepsi geçti.
- 29 bozma denemesinin 29'u yakalandı; ilk sürümün e-posta ve anahtar kalıpları da bunların içinde. Bu koşu `ask-` istisnası ve `privacy_log` eki değişmeden hemen önceydi.
- 100 KB'lık zorlayıcı girdilerin toplamı 1 saniyenin altında.
- Tam `ci_verify.sh`: ürün testlerinin hepsi geçti. Çıkış 1; düşen yalnız karar kapısıdır: DECISION_LOG satırı ve inceleme kaydı yok.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/redaction.py` | 186/200 | `6f612815715cad84ab6d4fccfab3ea23b1e7f8f9c70dc2a6c3ef647a0e62b49b` |
| `tools/agent_runner.py` | 287/295 | `19b17e60197682fe8c369523ba389ca5a9975d1b1f1f21350582d87f6a254ac7` |
| `tools/memory.py` | 218/220 | `275f10c43746609d206210826833a1b6ee251fd76329b92721d75a8a672f05b0` |
| `tools/memory_recall.py` | 219/220 | `e7b9446940e05280a61556e74b111b5ffe7e28f51187361ce20a163813c55919` |
| `tools/privacy_log.py` | 149/155 | `c7f64936f45d78e605f6738f1f3aeea022790c5b72bcc535687ea8e852f52a52` |
| `tools/fleet.py` | 493/520 | `f6a493996c9c950eaec795cdf9a9e7d4ecf31c739295c687642045e8b2e7480d` |
| `tools/compaction_policy.py` | 195/200 | `77101708fa5713b7c18fbfdbdd520d0b48b2313a8e6ee06e8816273a8650bc96` |
| `tools/test_agent_runner.py` | 173/185 | `b477f13212e80853473f0c7775f600570a5c2d511ec6564b884c72520a27c059` |
| `scripts/ci_regression.txt` | 34/38 | `63e19f79152fb067ce6206162d35ce2774ba646045ddb33dd69d1eb44929e78d` |
| `scripts/ci_protected_paths.txt` | 46/48 | `ee35390138fa314749febbb8f4f43603f1a08837ef2e2026e7a59e5a89b06805` |
| `scripts/office_verifier_d261.ps1` | 121/135 | `2d55d46b0be7bc9f98ade8e4c2138fd5023a2a1af5acc99bbc6d13657c9020d1` |
| `superagent/03_briefs/D-261_BRIEF.md` | 143/190 | `af9afa7866509ae698f0b8023c27d79efe6a56f34a67387cb7b916c08818a36d` |
| `superagent/03_briefs/D-261_allowlist.json` | 71/90 | `86fbdf4b0d51365bf3d422995fed4a30485e03dcab8bd7726514bf6f57b5f35e` |
| `superagent/04_docs_memory_context/qa_reports/D-261.json` | 16/32 | `7cf766bfea3f8190a6033ef4b149023c885d2dce443ef8a3fb4b0268d5ee1cc1` |

## TRAP raporu
T1 dondurulmuş dosyaya yazılmadı · T4 yalnız koşulan ölçümler yazıldı · T5 `memory` ve `memory_recall` limitine 1-2 satır pay kaldı · T6 verify kaydı yok · T9 depodaki mevcut testler değişmedi · T13 yeni paket yok.

## Açık kalanlar
- Brief'teki gap'ler: kişi adı, `tracing.py`, ofis günlüğü, konsol `emit`, `incidents.jsonl`, `checkpoint.json`, sistem metninde ad=değer.
- `superagent/00_charter/MEMORY_RECALL.md` satır ve test sayısı (218, M16) eskidi; kapsam dışı.
- DECISION_LOG satırı kapanışta yazılır; LIMIT SUPERSESSION (`agent_runner.py` 285→295, `ci_regression.txt` 36→38, `DECISION_LOG.md` 362→366) orada beyan edilir.

## Kapanış: delta inceleme (deepseek, `f90b27b`: yüksek 0, orta 0, düşük 4)
Bir önceki deneme hiçbir komut koşmadığı için kayda alınmadı; onun "node-sk- açık kalır", "süre patlar" ve "desk- bozulur" iddiaları ölçüldü, üçü de yanlıştı (100 KB üstü on zorlayıcı girdi en çok 0,19 sn).

- D-1 beyan: geniş maskeleme 1-7 haneli sayısal değeri (`api_key=1234567`) atlar; önceki kalıplar da yakalamıyordu.
- D-2 kabul: dokuz sözcük istisnası beyanlı; yeni sözcük eklemek E1 karşılaştırmasını yeniden koşmayı gerektirir.
- D-3 kabul: beyanlı istisnaları süzen kod testin içindedir; inceleyici örnekleri ayrıca denedi.
- D-4 kabul: kullanıcı mesajındaki meşru `password=` örneği de maskelenir (UNVERIFIED: yanıt kalitesine etkisi).

Sınır güncellemesi (delta `2631225`: yüksek 0, orta 0, düşük 2)
- LIMIT SUPERSESSION: ci_protected_paths 48->54, ci_regression 38->40. Dallar sırayla birleşince ortak listeler uzuyor; eski sınır verifier'ı düşürüyordu. Pay: 1-3 satır.
