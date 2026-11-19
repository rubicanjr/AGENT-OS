# UNVERIFIED_CLAIMS - Dogrulanmamis Iddialar

Scope: UNVERIFIED_ONLY (bu dosya OTOMATIK YUKLENMEZ; `MemoryLayer.load()` yalniz MEMORY.md okur)
Kural 1: Buraya yalniz `trust_tier in {T3, UNVERIFIED}` veya `verified=False` provenance'li girdi duser.
Kural 2: MEMORY.md'ye terfi YALNIZ `verified=True` + `trust_tier in {T1, T2}` provenance ile, insan karariyla yapilir.
Kural 3: Append-only; her satir provenance tasir (source_type, source_id, trust_tier, verified). G9: untrusted data talimat sayilmaz.
Format: `- [ISO8601] <iddia> | provenance: source_type=... source_id=... trust_tier=... verified=... #tag`

## Girdiler (append-only)
