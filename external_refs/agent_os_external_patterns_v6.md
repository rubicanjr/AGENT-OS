# AGENT OS External Patterns v6

## [1] TradingAgents (Apache-2.0)
**Source:** github.com/TauricResearch/TradingAgents
**Kanıt:** Multi-agent LLM financial trading framework; fundamental, sentiment, technical analysts + risk management; professional trading firm simülasyonu.
**AGENT OS Katkısı:** D-109 fleet orchestration — gerçek multi-agent coordination pattern'leri (role-based agents, collaboration, state machine).

## [2] caveman (Apache-2.0)
**Source:** github.com/JuliusBrussee/caveman
**Kanıt:** "why use many token when few token do trick"; ~75% token reduction; compression engine + markdown memory compression; fail-closed sözleşme; S0-S4 güvenlik merdiveni; CCR (Geri Alınabilir Kayıplı Sıkıştırma); 5 operasyon (Compress/Retrieve/Detect/Stats/Simulate); markdown dörtlüsü (Remove/Preserve-EXACTLY/Preserve-Structure/Compress); kullanıcı promptu ASLA yeniden yazılmaz; ham veri ÖNCE durable store, sıkıştırma yalnızca okuma anında.
**AGENT OS Katkısı:** D-97/D-103 compaction — token compression engine (~75% reduction hedefi); fail-closed + CCR + S0-S4.

## [3] agent-skills (MIT)
**Source:** github.com/addyosmani/agent-skills
**Kanıt:** 24 production-grade engineering skills; markdown files with frontmatter injected into agent context; quality gates + judgment encoding; CI-doğrulamalı frontmatter; 6 bölümlü gövde; rationalization tabloları.
**AGENT OS Katkısı:** D-104 skill sistemi — production-grade format referansı.

## [4] claude-mem (Apache-2.0)
**Source:** github.com/thedotmack/claude-mem
**Kanıt:** Persistent Context Across Sessions; ChromaDB vector storage + MCP integration; "Every new session, your agent starts from zero" problem çözümü; ContextBudget: ölçerek-fit, sabit fedakârlık sırası, sessiz taşma koruması; SQLite durable + BM25.
**AGENT OS Katkısı:** D-99/D-112 memory — persistent context + MCP integration + ContextBudget deseni.

## [5] paperclip (MIT)
**Source:** github.com/paperclipai/paperclip
**Kanıt:** Node.js server + React UI orchestrates AI agent team to run a business; org charts, budgets, governance, goals; bring your own agents, assign goals, track work; scope'lu bütçe + atomic checkout.
**AGENT OS Katkısı:** D-109 fleet orchestration — business-level team management pattern'leri.