# NOTICE — dış desen kaynakları (attribution)

Bu dizin ve AGENT OS sözleşmeleri aşağıdaki açık kaynak projelerden **desen/sözleşme** düzeyinde esinlenmiştir.
**Kod kopyası YOKTUR:** hiçbir kaynaktan kaynak dosya, snippet veya ikili dosya alınmamıştır. Aktarım yalnız fikir,
API şekli, sözleşme metni ve tasarım kuralı düzeyindedir; uygulama stdlib-only olarak sıfırdan yazılmıştır.

## Apache-2.0

| Proje | Kaynak | Aktarılan desen | AGENT OS kararı |
|---|---|---|---|
| TradingAgents | `github.com/TauricResearch/TradingAgents` | çok-ajanlı rol dağılımı, işbirlikli durum makinesi | D-109 fleet orchestration |
| caveman | `github.com/JuliusBrussee/caveman` | S0–S4 güvenlik merdiveni, fail-closed sözleşme, CCR, 5 operasyon (Compress/Retrieve/Detect/Stats/Simulate), md dörtlüsü, kullanıcı promptu dokunulmazlığı | D-97 / D-103 / **D-114** compaction |
| claude-mem | `github.com/thedotmack/claude-mem` | kalıcı oturumlar-arası bağlam, ContextBudget (ölçerek-fit, sabit fedakarlık sırası, sessiz taşma koruması), SQLite+BM25 durable store | D-99 / D-112 memory |

## MIT

| Proje | Kaynak | Aktarılan desen | AGENT OS kararı |
|---|---|---|---|
| agent-skills | `github.com/addyosmani/agent-skills` | frontmatter'lı markdown skill formatı, kalite kapıları, CI-doğrulamalı frontmatter | D-104 skill sistemi |
| paperclip | `github.com/paperclipai/paperclip` | org şeması, kapsamlı bütçe, atomik checkout, yönetişim | D-109 fleet orchestration |

## Kapsam notları

- Lisans metinleri bu depoya kopyalanmamıştır; ilgili projelerin kendi lisansları geçerlidir.
- Hiçbir proje AGENT OS'u desteklediğini beyan etmemiştir; bu bir türev/endorsement ilişkisi değildir.
- Desen kaynakları ölçüm değildir: kazanım oranları `[ESTIMATED — üretici beyanı]` olarak işaretlenir.
- Ayrıntılı kanıt ve satır referansları: `external_refs/agent_os_external_patterns_v6.md`.
