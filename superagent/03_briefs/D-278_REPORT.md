# D-278 RAPOR — sınırlı merge yetkisi

## Gerçek Durum (kanıta bağlı)
Yalnız kural metni değişti; ürün kodu, CI ve karar kapısı değişmedi. Bağımsız inceleme YAPILMADI, o yüzden `gate` kırmızı beklenir. Merge operatörün.

## Değişen
- `ROLE_SEPARATION.md` §8: C-3 istisnası eklendi, C-1 ile çelişen cümleler daraltıldı.
- `AGENTS.md`: C-3'e atıf.
- `DECISION_LOG.md`: sona tek satır.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `AGENTS.md` | 138/145 | `032acbe7930cd0fde135594df807c4303004eb18af7a9d35efdc1dd4fb5d2e69` |
| `superagent/00_charter/ROLE_SEPARATION.md` | 103/115 | `27d669428c8b11b30fcbfeee6f21a27a6f13bfbeb9f51893986a77de88d0525d` |
| `scripts/office_verifier_d278.ps1` | 121/135 | `73ccf1730de99b43107ceb0721982d12d4eac143acbd9d8d40c5f11aee6e0941` |
| `superagent/03_briefs/D-278_BRIEF.md` | 50/90 | `ae5dda1dd634e03f09e6925dc7c469f5fafee19c222dfa784782cbe389db5649` |
| `superagent/03_briefs/D-278_allowlist.json` | 48/60 | `c5b665690ab6b38afb928c039e2dd5ef45138bd692da7d557b1f447421dc2e7b` |
| `superagent/04_docs_memory_context/qa_reports/D-278.json` | 16/32 | `d127b6462c28e7b6345e7466e70f430ecf7d4a764a6aa1ce71e03c22d9893c8d` |

## Açık riskler
- C-3 koşullarını platform zorlamaz.
- Listedeki PR'larda BUILDER ile COMMITTER aynıdır ve merge anında insan kontrolü yoktur.

## TRAP raporu
T1: allowlist dışı dosya değişmedi. T5: dosyalar limit içinde. T6: yerel sonuç PASS sayılmadı.
