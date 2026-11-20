# MEMORY RECALL — D-115 sözleşmesi (append-only · zamansal geçerlilik · ölçerek-fit enjeksiyon)

**Durum:** yürürlükte · **Kod:** `tools/memory_recall.py` (218 satır, limit 220) · **Test:** `python tools/memory_recall.py --self-test` → M1–M16, exit 0
**Kural:** G-10 append-only. Satır silinmez, `text` bayt-aynı kalır. stdlib-only (sqlite3, re, hashlib, math), ağ/LLM çağrısı yok.

## 1. Neden bu katman

D-112 `incident_log` olay kaydı tutar, D-114 `compaction_policy` bağlamı sıkıştırır; ikisi de **hatırlama** yapmaz. D-115 kalıcı, sorgulanabilir, zaman-geçerli bellek ekler: ne biliniyor, ne zaman doğrulandı, ne zaman geçersizleşti.

## 2. Depo şeması (SQLite)

`memories` tablosu: `id, text, created_at, valid_from, valid_until, supersedes, superseded_by, verified, source, host_session, memory_session, status`.

- `status` CHECK kısıtlı: `active` | `superseded` | `expired`. Başka değer yazılamaz.
- `id` = `sha256(redakte_metin)[:16]` → **içerik-adresli** kimlik; aynı metin ikinci kez satır açmaz. `memory_session` UNIQUE → replay/crash tekrarında mükerrer yazım yok.
- Yazma yolu: `BEGIN IMMEDIATE` ile kilit **aramadan önce** alınır, lookup + insert tek işlemde.

## 3. Operasyon API'si

| Op | Girdi → Çıktı | Sözleşme |
|---|---|---|
| `add(text, verified, source, host_session)` | metin → `id` | ham metin durable; sıkıştırma yok; redaction **yazımdan önce**; idempotent |
| `supersede(old_id, new_id, as_of)` | iki id → `bool` | `valid_until` + çift yönlü link + `status='superseded'`; `text` DEĞİŞMEZ |
| `recall(query, limit, as_of, verified_only)` | sorgu → hit listesi | BM25 + eşik; `limit` ≤ `RECALL_MAX`; deterministik sıra |
| `inject(query, budget_chars, as_of)` | sorgu+bütçe → zarf | sabit fedakarlık sırası + `fit_budget`; `used_vector=False` |
| `get(id)` / `count()` | — | tek satır / toplam satır |

`inject` zarfı: `{text, kept, reductions, over_budget, used_vector}`. `over_budget` sessizce yutulmaz.

## 4. Zamansal geçerlilik

`recall(as_of=T)` yalnız `status='active'` **ve** `valid_from <= T` **ve** (`valid_until` boş **veya** `valid_until > T`) satırları görür. Gelecek tarihli kayıt geçmiş sorguda görünmez (M6); supersede edilmiş kayıt hiç görünmez (M5). Silme yok, yalnız zaman penceresi daralır.

## 5. BM25 ve parametreler

| Parametre | Değer | Kaynak |
|---|---|---|
| `K1` | 1.5 | caveman `mem/bm25.go` (v6 [2]) |
| `B` | 0.75 | caveman `mem/bm25.go` (v6 [2]) |
| `MIN_SCORE` | 1.0 | **bizim seçimimiz** `[ESTIMATED]` — kaynak parametresi DEĞİL |
| `RECALL_MAX` | 12 | sayısal tavan (v7b `state.py` L631/L636) |

- Sıralama anahtarı `(-score, id)` → aynı girdi aynı çıktı (M7).
- `score < MIN_SCORE` → `[]`. Eşik **muhafazakâr**: hatırlamamak, yanlış hatırlamaktan iyidir. Tokenizer `[a-z0-9çğıöşü]+`, küçük harfe indirger.

## 6. Enjeksiyon bütçesi (sabit fedakarlık sırası)

`SACRIFICE = ("full_body", "low_score", "old_entry")` — **veri**, kod dalı değil; sıra değiştirilemez.

1. **full_body** — kayıt sayısı korunur, yalnız gövde ilk satıra iner + `[body omitted]`. Yarım kesme yok.
2. **low_score** — en düşük skorlu öğe bütün olarak düşer.
3. **old_entry** — en eski `created_at` öğe bütün olarak düşer.

Her adımda **en az 1 kayıt hayatta kalır**; header/footer hiç düşmez. Son söz `fit_budget` (`compaction_policy`, D-114 — yerel kopya YASAK): `kept` boş kalırsa sözleşme gereği ilk kayıt geri konur ve `reductions` artar. Metin asla karakter ortasından kesilmez.

## 7. G5 credential redaction

`sk-…`, `ghp_…`, `Bearer …`, `AKIA…` ve `password/secret/token/api_key = …` desenleri `[ENV:VAR]` ile değiştirilir. Redaction **yazımdan önce** yapılır: ham sır ne DB'ye ne `id`'ye girer (M3 byte düzeyinde doğrular).

## 8. Capability gaps (beyan)

- `vector_search` — yalnız BM25; `used_vector=False` her zaman, gömme/model yok.
- `semantic_dedup` — dedupe içerik-hash düzeyinde; anlamca yakın farklı metin ayrı satır kalır.
- `llm_rerank` — ikinci aşama sıralama yok.
- `markdown_index_rebuild` — markdown indeksi yok; kayıtlar yalnız `add()` ile girer.
- `cross_session_sync` — tek makine, tek DB; makineler arası eşitleme yok.

## 9. Reddedilen desenler

Dış kaynaklarda bulunup **bilerek alınmayan** desenler ve gerekçeleri: `external_refs/REJECTED_PATTERNS.md` (R1–R7).
