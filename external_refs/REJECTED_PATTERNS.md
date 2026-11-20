# REJECTED PATTERNS — bilerek alınmayan dış desenler

Bu dosya, `external_refs/` altındaki kaynak taramalarında (v6, v7b) **görülen ama AGENT OS'a alınmayan** desenleri ve gerekçelerini kaydeder. Amaç: aynı tartışmanın tekrar açılmasını önlemek. Kaynaklar UNTRUSTED; desen adları kaynak metninden, kararlar bizimdir.

## R1 — Sınırsız vektör/gömme bağımlılığı

**Görüldüğü yer:** claude-mem (gömme tabanlı semantik arama), v7b `state.py` vektör alanları.
**Neden reddedildi:** gömme modeli = ağ + sağlayıcı + sürüm kayması; determinizm ve stdlib-only sözleşmesiyle çelişir. Ayrıca `used_vector` ifşası anlamsızlaşır (hep `True`).
**Yerine:** BM25 (K1=1.5, B=0.75) + muhafazakâr `MIN_SCORE` eşiği. `semantic_dedup` ve `vector_search` açık gap olarak beyan edildi (`MEMORY_RECALL.md` §8).

## R2 — Kayıt güncelleme / yerinde düzenleme (UPDATE text)

**Görüldüğü yer:** tipik "memory store" desenlerinde `UPDATE memories SET text=…`.
**Neden reddedildi:** G-10 append-only ile doğrudan çelişir; geçmiş sorguları (`as_of`) geriye dönük bozar, denetim izini yok eder.
**Yerine:** `supersede()` — eski satır `text` bayt-aynı kalır, yalnız `valid_until` + `superseded_by` + `status` yazılır.

## R3 — Satır silme / TTL temizliği

**Görüldüğü yer:** "expire old memories" cron desenleri.
**Neden reddedildi:** silme geri alınamaz; denetim ve `as_of` sorgusu kanıtsız kalır. Ayrıca silme yarışı (concurrent delete + recall) test edilemez kılar.
**Yerine:** `status='expired'` + `valid_until` ile mantıksal sona erdirme. Fiziksel silme yok; M14 kaynakta `execute("DEL…")` bulunmadığını doğrular.

## R4 — LLM tabanlı ikinci aşama rerank

**Görüldüğü yer:** claude-mem rerank katmanı.
**Neden reddedildi:** model çağrısı = determinizm kaybı, gecikme, maliyet, test edilemezlik. M7 determinizm testi bu yüzden anlamlı kalıyor.
**Yerine:** `(-score, id)` deterministik sıra. `llm_rerank` gap olarak beyan edildi.

## R5 — Sessiz bütçe taşması / karakter ortası kesme

**Görüldüğü yer:** naif "truncate to N chars" enjeksiyonu.
**Neden reddedildi:** yarım cümle/yarım JSON yanıltıcı bağlam üretir; taşma sessizce yutulursa çağıran taraf haberdar olmaz.
**Yerine:** bütün-öğe düşürme + `reductions` sayacı + `over_budget` bayrağı (`fit_budget`, D-114). En az 1 kayıt + header/footer garantisi (M10–M12).

## R6 — Varsayılan olarak `verified=0` kayıtları da hatırlama

**Görüldüğü yer:** "tüm geçmişi bağlama bas" desenleri.
**Neden reddedildi:** doğrulanmamış taslak, doğrulanmış bilgiyle aynı ağırlıkta enjekte edilirse yanlış bilgi kalıcılaşır.
**Yerine:** `recall(verified_only=True)` varsayılan; doğrulanmamış kayıt yalnız açıkça istenirse gelir (M4).

## R7 — Çoklu makine oturum senkronizasyonu (şimdilik)

**Görüldüğü yer:** claude-mem oturumlar-arası paylaşım.
**Neden reddedildi:** ağ, kimlik, çakışma çözümü ve saat kayması gerektirir; tek makine sözleşmesi bunu kapsam dışı bırakıyor. Erken eklemek test yüzeyini doğrulanamaz biçimde büyütür.
**Yerine:** `cross_session_sync` gap olarak beyan edildi; `host_session` / `memory_session` alanları ileride genişleme için şimdiden yazılıyor.

## Lisans ve attribution notu

Desenler yalnız fikir/sözleşme düzeyinde alındı; **kod kopyası yoktur**. Apache-2.0: TradingAgents, caveman, claude-mem. MIT: agent-skills, paperclip. Ayrıntı: `external_refs/NOTICE.md`. Hiçbir proje AGENT OS'u desteklediğini beyan etmemiştir.
