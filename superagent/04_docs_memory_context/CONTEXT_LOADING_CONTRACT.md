# CONTEXT LOADING & MEMORY LAYER CONTRACT

**Kaynak:** GİRDİ 3 (a/b/c) kullanıcı kararları · **Canonical dayanak:** MASTER_FABRIKA satır 1985 (DOC INTAKE), 2108 (SESSION_ONLY Retention), 284–320 (Semantic Cache Security Contract) · **Üretim:** 2026-11-04T08:53:43+00:00
**Durum:** ACCEPTED — Faz 0 charter'ına işlendi.

## 1. İki kaynak, iki rol (karıştırılmaz)

| Dosya | Rol | Yükleme rejimi | İçerik sınıfı |
|---|---|---|---|
| `MASTER_FABRIKA.MD.txt` | **Canonical üretim kuralları + kapasite kaynağı** (v5.1.0-final) | Görev bazlı **lazy-load**: başlık haritası → ilgili bölüm satır aralığı | KURAL / SPEC (trusted, sürüm sabit) |
| `MEMORY.md` | **Runtime kişiselleştirme + epizodik bellek katmanı** (kullanıcı tercihleri, geçmiş kararlar, açık bulgular) | **Lazy-load enjeksiyon**; statik referans DEĞİL | STATE (dinamik, `Scope: SESSION_ONLY`) |

Kural: `MEMORY.md` içindeki hiçbir satır canonical üretim kuralı gibi davranmaz; `MASTER_FABRIKA` içindeki hiçbir satır kullanıcı durumu gibi okunmaz. Çakışma olursa: canonical kural > memory state (ve `CONFLICT_REGISTER`'a yazılır).

## 2. Gömme (embedding) yasağı ve tek istisna

- **YASAK:** `MEMORY.md` / `MASTER_FABRIKA.MD.txt` içeriğinin ana canonical contract'a (bootloader/system metnine) gömülmesi.
- **Gerekçe (kullanıcı kararı + teknik):** token ekonomisi (bootloader madde 16), lost-in-the-middle önleme, model-agnostik portability (madde 15).
- **İSTİSNA (yalnızca bu iki sınıf satır gömülebilir):**
  1. **Hard prohibition** satırları — örn. canonical satır 34: *"Telif, ToS, DRM, paywall, login duvarı, robots engeli, kişisel veri veya güvenlik riski varsa ilgili alt talep reddedilir"*; satır 35: *"Mutlak doğruluk, sıfır hata, sınırsız erişim veya tam platform kapsamı vaat eden dil kullanılmaz."*
  2. **QA Gate immutable** satırları — örn. satır 519: *"Herhangi bir kriterde 0 puan = OTOMATİK BAŞARISIZ"*; satır 30 track eşikleri (FAST 28 / STANDARD 32 / FULL_SECURE 36).
- İstisna kapsamında gömülen satırlar **birebir alıntı** olarak, kaynak satır numarasıyla ve `EMBEDDED_IMMUTABLE` etiketiyle taşınır; anlamı gevşetilemez (D1 kota: ≤40 kelime/alıntı).

## 3. Lazy-load protokolü (uygulama)

| Adım | İşlem | Kanıt alanı |
|---|---|---|
| L1 | Görev tipini sınıfla → track belirle (FAST/STANDARD/FULL_SECURE) | `task.track` |
| L2 | Canonical başlık haritasından ilgili bölüm(ler)i seç (satır aralığı) | `loaded_ranges[]` |
| L3 | `MEMORY.md`'den yalnızca ilgili indeks satırlarını enjekte et (örn. TR-ID eşlemesi, açık sorular) | `memory_slices[]` |
| L4 | Ham gövde/transkript metnini context'e BASMA; diskte tut, özet + citation ile çalış | `body_in_context=false` |
| L5 | Kullanım sonrası `SESSION_ONLY` retention: ham body kalıcı state'e yazılmaz | `retention=SESSION_ONLY` |

Bu turda uygulanan kanıt: 152.992 B / 4.777 satırlık canonical gövde **tam basılmadı**; satır 1–85, 204–300, 487–590, 4600–4777 aralıkları + başlık haritası kullanıldı (`logs/boot_access.log`).

## 4. Transcript enjeksiyonu (GİRDİ 3b)

- `fetch_transcript` bu runtime'da **BAĞLI DEĞİL** → `[CAPABILITY_GAP]` (`yt-dlp`, `ffmpeg`, `youtube_transcript_api` yok).
- Tek meşru yol: **kullanıcı yüklemesi (dosya intake)** → `doc_parser` hattı → stage bazlı TR kuralları.
- **YASAK:** "transcript çektim" iddiası; otomatik altyazıyı yüksek confidence saymak (MEMORY.md: auto-caption = düşük confidence, `<50` segment factual claim değildir).
- Kota: tek alıntı ≤40 kelime, toplam ≤%10, max 20 alıntı (D1).
- MEMORY.md mevcut durum: TR-001/TR-002 işlendi; TR-003 framework diff `FINAL_UNVERIFIED`; TR-004..011 bekliyor.

## 5. Semantic cache ile ilişkisi

Lazy-load dilimleri cache'e yazılırsa canonical 8-alan sözleşmesi (satır 284–298) zorunludur: `security_scan_status`, `injection_status`, `pii_status`, `credential_status`, `source_track`, `similarity_score`, `written_at`, `hit_count`. Eksik alan → `CACHE_MISS`. `MEMORY.md` dilimleri `source_track` + `pii_status=REDACTED` olmadan cache'lenmez.
