# COMPACTION POLICY — D-114 sözleşmesi (S0–S4 · fail-closed · CCR · ölçerek-fit)

**Durum:** yürürlükte · **Kod:** `tools/compaction_policy.py` (189 satır, limit 210) · **Test:** `python tools/compaction_policy.py --self-test` → C1–C18, exit 0
**Kural:** G-10 append-only. Mevcut dosyalar DEĞİŞMEZ; bu modül yeni katmandır. stdlib-only, ağ yok.

## 1. Sınıf merdiveni ve fail-closed

| Sınıf | byte_safe | requires_ccr | reversible | Kapsam |
|---|---|---|---|---|
| S0 | evet | hayır | evet | kullanıcı promptu, `record`, kod — hiç dokunulmaz |
| S1 | evet | hayır | evet | kod tespiti (`code_read_only`) — salt okunur |
| S2 | hayır | evet | evet | yapısal: json / jsonl / csv / log |
| S3 | hayır | evet | evet | eval kapılı; kapı yok → uygulanmaz |
| S4 | hayır | evet | evet | kayıplı: md / prose (yalnız `allow_lossy=True`) |

**Fail-closed sözleşmesi:** parse hatası, bilinmeyen tür, bilinmeyen mod, CCR yazma hatası, azaltma yok, credential varlığı — her hata yolunda dönen `out` **orijinal ile byte-aynıdır** ve `ok=False`. Bilinmeyen sınıf (`safety_info`) `fail_closed=True`, `requires_ccr=True`, `reversible=False` döner. Sessiz kısmi çıktı yok.

## 2. Operasyon API'si

| Op | Girdi → Çıktı | Sözleşme |
|---|---|---|
| `compress(data, mode, allow_lossy, source, kind)` | metin → zarf | `auto` \| `simulate` \| `record`; `record` = S0 passthrough. Zarf: `out/ok/cls/dropped/handle/bytes_before/bytes_after/reason/kind` |
| `retrieve(handle)` | handle → `bytes` \| `None` | handle yok/okunamaz → `None`; uydurma çıktı yok |
| `detect(data)` | metin → tür | saf fonksiyon, veriyi değiştirmez, deterministik |
| `stats()` | — → sayaç | `calls/passthrough/compressed/bytes_saved/by_kind`, `inferred=True` (tokenizer yok) |
| `simulate` | `mode="simulate"` | dönüşümü ölçer, CCR **yazmaz**, `projected_after` verir; `ok=False` |

`reason`: `adopted`, `not_text`, `user_prompt_immutable`, `record_passthrough`, `unknown_mode`, `unknown_kind`, `code_read_only`, `eval_gated_s3_no_gate`, `lossy_not_allowed`, `credential_present`, `parse_error`, `no_reduction`, `simulate_no_ccr`, `ccr_write_failed`.

## 3. `md_compact` dörtlüsü

1. **Remove** — ardışık tekrar satırlar ve fazla boş satırlar düşer (baş/son boş satırlar atılır, bloklar arası tek boş satır kalır).
2. **Preserve-EXACTLY** — fenced kod, girintili kod, inline kod, URL, dosya yolu, komut (`--flag`), sayı, frontmatter, başlık metni, tablo yapısı **byte-exact** korunur.
3. **Preserve-Structure** — başlık hiyerarşisi, tablo sütun çizgileri, liste işaretleri korunur.
4. **Compress** — yalnız düz gövde metninde boşluk normalizasyonu uygulanır; korunan satır hiç yeniden yazılmaz.

## 4. Yol izinleri ve kullanıcı promptu

- **ALLOW:** `.md` `.txt` `.typ` `.typst` `.tex` ve uzantısız (ör. `README`)
- **DENY:** `.py` `.js` `.ts` `.json` `.yaml` `.yml` `.toml` `.env` `.lock` `.css` `.html` `.xml` `.sql` `.sh`
- `*.original.md` her zaman atlanır; emin olunmayan uzantı → `False`.
- `source="user_prompt"` → S0, `ok=True`, `reason="user_prompt_immutable"`, çıktı girdiyle byte-aynı. Kullanıcı metni hiçbir modda yeniden yazılmaz.

## 5. CCR (Geri Alınabilir Kayıplı Sıkıştırma)

- Dizin **ağaç dışında**: `COMPACT_CCR_DIR` veya `tempfile.gettempdir()/agent_os_ccr`.
- Sıra: dönüşüm → CCR yazımı (sha256 + `.original`) → `handle` döner. Yazım başarısızsa **passthrough**.
- **Credential reddi:** `sk-…`, `ghp_…`, `Bearer …`, `AKIA…` varsa `reason="credential_present"`, `handle=None` — sır CCR'ye de yazılmaz.

## 6. `fit_budget` (ölçerek-fit)

`render(items)` uzunluğu `limit`e inene kadar **bütün öğe** düşürülür; yarım kesme yok. Sıra: `sacrifice_order` (sabit fedakarlık sırası), yoksa en uzun iç öğe. Header/footer ve en az 1 iç öğe yaşar (`kept` ≥ 2). `over_budget` sessizce yutulmaz, raporda döner.

## 7. Kazanım oranları — [ESTIMATED — üretici beyanı]

Beyan edilen aralıklar **ölçülmüş üretim verisi değildir**; duman fixture'ları küçük olduğu için oranlar temsilî değildir — gerçek ölçüm `token_accounting` gap'i kapanmadan beyan edilemez.

| Girdi | Beyan edilen | Duman (allow_lossy=True) |
|---|---|---|
| md (boşluk/tekrar) | ~%30–75 | %6,1 (115→108 B) |
| prose | ~%20–40 | %29,8 (57→40 B) |
| jsonl | ~%10–25 | %12,9 (31→27 B) |
| json | ~%10–20 | %17,4 (23→19 B) |

## 8. Capability gaps (beyan)

- `compaction_runtime_wiring` — dondurulmuş `tools/compaction.py` bu motoru çağırmıyor; modül kütüphane olarak duruyor.
- `token_accounting` — gerçek tokenizer yok; sayaçlar bayt ve `inferred=True`.
- `provider_hints` — sağlayıcı cache / prompt-cache ipucu gönderimi yok.
- `s3_eval_gate` — S3 için eval kapısı yok → `eval_gated_s3_no_gate` ile daima reddedilir (local+mock).
