# D-261 RAPOR — maskeleme açığı

## Gerçek Durum (kanıta bağlı)
Kod ve testler hazır. Commit, push, PR, verify, denetim ve bağımsız inceleme YAPILMADI. Windows ve gerçek sağlayıcı ÖLÇÜLMEDİ. Ölçüm tabloları `D-261_BRIEF.md` K-1 – K-5'tedir.

## Sonuç
| Yol | Önce | Sonra |
|---|---|---|
| Sağlayıcıya giden istek | Parola ve e-posta açık | İkisi de kapalı |
| `MEMORY.md` yazımı | Parola açık | Kapalı |
| `memory_recall` SQLite, sıkıştırma kopyası | Parola ve e-posta açık | Kapalı; gizli değer içeren metnin ham kopyası yazılmaz |
| `trace.jsonl`, günlük, `incidents.jsonl`, `checkpoint.json` | Açık | **Hâlâ açık** (kapsam dışı, brief'teki gap'ler) |
| Kişi adı | Açık | **Hâlâ açık** |

Sıkıştırma kopyasında yalnız e-posta içeren metin reddedilmez; eski davranış korunur.

## Testler (Linux, Python 3.10)
- `redaction` 29, `memory` 16, `memory_recall` 17, `privacy_log` 9, `fleet` 25, `compaction_policy` 19, `test_agent_runner` 23: hepsi geçti.
- Eski kalıplarla yeni testler: `memory` T2c, `memory_recall` M17, `privacy_log` D-261, `fleet` F13b, `compaction_policy` C15b, `test_agent_runner` R15 düştü.
- 20 koruma tek tek bozuldu. İlk turda 18'i yakalandı; kaçan ikisi (sistem metni, rakamsız atama) için test güçlendirildi ve ikisi de yakalandı.
- Tam `ci_verify.sh`: ürün testlerinin hepsi geçti. Çıkış 1; düşen yalnız karar kapısıdır: DECISION_LOG satırı ve bağımsız inceleme kaydı yok.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/redaction.py` | 108/130 | `18d1ebbd283a8f4ca820bdb7a4c7321798fd402d2d32f939b02dc1d1b62f3d04` |
| `tools/agent_runner.py` | 287/295 | `d817fe8e06d5a9804aba2cf1a2da99dd374016930cc8a3298df75c243c1768ee` |
| `tools/memory.py` | 218/220 | `275f10c43746609d206210826833a1b6ee251fd76329b92721d75a8a672f05b0` |
| `tools/memory_recall.py` | 219/220 | `e7b9446940e05280a61556e74b111b5ffe7e28f51187361ce20a163813c55919` |
| `tools/privacy_log.py` | 146/155 | `3a29ac2ce81efa3e5d10726bf64be85e11370e7b5776d92938a2193e4a7c660f` |
| `tools/fleet.py` | 493/520 | `f6a493996c9c950eaec795cdf9a9e7d4ecf31c739295c687642045e8b2e7480d` |
| `tools/compaction_policy.py` | 194/200 | `0581e1165956c82dd21bd709bcc1a42f439db21e870f2a07ecef3c55fe272107` |
| `tools/test_agent_runner.py` | 168/175 | `d43866fe753dc71049928af15a508f1a9ad3bf0cc1255c583c9c653cfc897c91` |
| `scripts/ci_regression.txt` | 34/38 | `b1710e8d9c9158ace0816d0cdeb00a491b4e384e9d3e154089e4021ac7302785` |
| `scripts/ci_protected_paths.txt` | 46/48 | `ee35390138fa314749febbb8f4f43603f1a08837ef2e2026e7a59e5a89b06805` |
| `scripts/office_verifier_d261.ps1` | 121/135 | `2d55d46b0be7bc9f98ade8e4c2138fd5023a2a1af5acc99bbc6d13657c9020d1` |
| `superagent/03_briefs/D-261_BRIEF.md` | 121/170 | `cf21f9127cfccdbda9d6a3c284d5b8a2b7c205aa71f371da507f069d2472f2b3` |
| `superagent/03_briefs/D-261_allowlist.json` | 71/90 | `711b9064971ab72c9732a394137390d2796e1291eb5e54ffb89af67715f209ce` |
| `superagent/04_docs_memory_context/qa_reports/D-261.json` | 16/32 | `6c903b9c69b5bb0635a9f597d3fda924e6afc08e7a90f08a010f92f56c3e87ef` |

## İnceleyicinin bakması gerekenler
1. Telefon kuralındaki daralma (brief, "Bilinçli daralmalar").
2. Sağlayıcıya giden sistem metninin de maskelenmesi.
3. `memory_recall` kimliği maskeli metinden üretilir; yeni kapsanan bir metin eski kayıtla aynı kimliği almaz, bir kez yeni satır açar.

## TRAP raporu
T1 dondurulmuş dosyaya yazılmadı · T4 yalnız koşulan ölçümler yazıldı · T5 `memory` ve `memory_recall` limitine 1-2 satır pay kaldı · T6 verify kaydı yok · T9 mevcut testler değişmedi · T13 yeni paket yok.

## Açık kalanlar
- `superagent/00_charter/MEMORY_RECALL.md` satır ve test sayısı (218, M16) eskidi; dosya bu kararın kapsamında değil.
- DECISION_LOG satırı inceleme sonucunu taşıdığı için kapanışta yazılır; LIMIT SUPERSESSION (`agent_runner.py` 285→295, `ci_regression.txt` 36→38, `DECISION_LOG.md` 362→366) orada beyan edilir.
