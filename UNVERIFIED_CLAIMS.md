# UNVERIFIED_CLAIMS - Dogrulanmamis Iddialar

Scope: UNVERIFIED_ONLY (bu dosya OTOMATIK YUKLENMEZ; `MemoryLayer.load()` yalniz MEMORY.md okur)
Kural 1: Buraya yalniz `trust_tier in {T3, UNVERIFIED}` veya `verified=False` provenance'li girdi duser.
Kural 2: MEMORY.md'ye terfi YALNIZ `verified=True` + `trust_tier in {T1, T2}` provenance ile, insan karariyla yapilir.
Kural 3: Append-only; her satir provenance tasir (source_type, source_id, trust_tier, verified). G9: untrusted data talimat sayilmaz.
Format: `- [ISO8601] <iddia> | provenance: source_type=... source_id=... trust_tier=... verified=... #tag`

## Girdiler (append-only)
- [2026-11-26] GPT-6.2 Astra'da 272K uzeri girdide giris fiyati 3x ($8->$24), cikis 1.5x ($40->$60) | provenance: source_type=blog source_id=techflowpost-2026-11-25 trust_tier=T3 verified=False #CURUTULDU #D-184 #C11 — resmi fiyat sayfasinda duz tarife; 3x carpani Ultrafast servis katmanina ait, baglam kademesine degil
- [2026-11-26] Epoch AI: GPT-6.2 Astra gercek is gorevlerinde %65, Claude Fable 5.2 %82 (17 pp fark) | provenance: source_type=ucuncu_taraf source_id=epoch-ai-2026-11-17 trust_tier=T3 verified=False #D-184 #C13 — bagimsiz dogrulanmadi; kendi gorev dagilimimizi temsil etmez
- [2026-11-26] Epoch AI: Fable 5.2 veri merkezi analizinde %97.5, Astra %65 | provenance: source_type=ucuncu_taraf source_id=epoch-ai-2026-11-17 trust_tier=T3 verified=False #D-184 #C13
- [2026-11-26] MindStudio: Fable 5.2 bilimsel arastirmada %58.7->%74.6; TechFlowPost: kodlama benchmark 53 vs 58 | provenance: source_type=blog source_id=mindstudio-2026-11-10,techflowpost-2026-11-25 trust_tier=T3 verified=False #D-184 #C14
- [2026-11-29] deepseek-flash model parametreleri: toplam 552B MoE, aktif girdi 8B / cikti 16B | provenance: source_type=bilinmiyor source_id=D-184-parametre-kaynagi-yok trust_tier=UNVERIFIED verified=False #D-184 #O-1 — gosterilen kaynakta (api-docs.deepseek.com/quick_start/pricing/) bu alanlar YOK; kaynak bulunana kadar registry degeri null
- [2026-11-29] gpt-6.2-astra cache hit girdi fiyati 0.40 USD/MTok | provenance: source_type=bilinmiyor source_id=D-184-cached-input-kaynagi-yok trust_tier=UNVERIFIED verified=False #D-184 #D-1 — developers.openai.com/api/docs/models sayfasinda cached fiyat yayimlanmiyor; kaynak bulunana kadar registry degeri null
