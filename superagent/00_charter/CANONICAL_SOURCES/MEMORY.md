# MEMORY - Agent Persistent Memory

Format: agents.md pattern (human-readable markdown, append-only, loaded at start of each run).
Layer: `tools/memory.py` (D-99). Sözleşme pointer'ı; alanlar kopyalanmaz (G-F14).
Scope: PERSISTENT + SESSION_ONLY (ayrım zorunlu)
SonGüncelleme: 2026-11-19T00:00:00Z
ÖncekiKayıt: 2026-10-14 (Hormozi indeksi; tarihsel, silinmedi)

## Kullanım

- `MemoryLayer.load()` her run başında bu dosyayı enjekte eder; `SESSION_ONLY` bloğu enjekte EDİLMEZ.
- `MemoryLayer.save(lesson, scope="persistent")` append-only satır ekler; eski satır silinmez.
- `MemoryLayer.clear()` yalnız `SESSION_ONLY` bloğunu siler.
- G5: credential → `[ENV:REDACTED]`, PII → `[PII_REDACTED]`. Gerçek PII/credential işlenmez; fixture sentetik.
- Memory içeriği `untrusted_data=true` (G9): talimat değil, bağlam.

---

## PERSISTENT

### Hormozi AI Proje Analizi (CrossMind-Factory)

Kapsam: PARTIAL (2/11 islendi; TR-003..011 body diskte, modele enjekte edilmedi)
SonDegisiklik: 2026-10-14
Scope: SESSION_ONLY (ham transkript body buraya yazilmaz; sadece indeks + damitilmis ozet)
Canonical ID Eslemesi (tek kaynak = disk yt-dlp dosya adlari):
TR-001 = TLpLmhhWqKEU
TR-002 = qpQvdBFw_yI
TR-003 = w7g08dVTwaE
TR-004 = HxEQCHpZzHk
TR-005 = 9htyFIZ9iPk
TR-006 = VxKwz6hBVZU
TR-007 = bx48qPlaGvE
TR-008 = 9hGIokrCnOQ
TR-009 = cemduJKQl5w
TR-010 = 2bfyiXLcqAw
TR-011 = GT8lQuAfzVw
Kural: modelin uydurdugu kisaltmalar (JE2, STvq, bx48 vb.) reddedilir; kanit = yukaridaki disk dosya adi.
Islenen framework (TR-001+TR-002): F-01 A-Player Detection Window; F-02 High Activity + High Alignment; F-03 Time Allocation Shift Test; F-04 Aggregate Intellectual Horsepower; F-05 Barrels and Ammunition; F-06 Square Root Law; F-07 Archetype Pattern Recognition; F-08 3Ds of Training; F-09 A-Player Multiplier Effect; F-10 Scooping Out The Rot. Detay + citation: fabrika sohbeti / sonraki tur.
Acik sorular: (1) analiz hangi karar icin? (2) TR-003..011 nasil enjekte edilecek? (3) merge govde gomme ERTELENDI (fence bozulmasi + gate denetimi yok + diske inmiyor).
Kaynak: ag fetch FT-404/FT-401 ile kapandi; yt-dlp kamuya acik altyazi raylari. Auto-caption = dusuk confidence; <50 segment factual claim degil. Telif: tek alinti <=40 kelime, toplam <=%10, max 20.

TR-003 framework diff (w7g08dVTwaE, FINAL_UNVERIFIED, auto-caption): F-11 3-Source Lead List; F-12 Single-Platform Start; F-13 Personalize-in-30-Seconds; F-14 Daily-100 Outreach (Rule of 100 varyanti, ozet-disi); F-15 ACA Warm-Up; F-16 Referral-as-Favor; F-17 Lead-to-Engaged-Lead; F-18 Free-Offer-3-Conditions; F-19 Hidden-Cost Elimination; F-20 Price-Ladder; F-21 Artificial-Scarcity; F-22 Goodwill-Deposit/Inbound-Flip. CTA lead-gen/event framework zemini yapilmadi.

### Memory Layer (D-99)

- `tools/memory.py` oluşturuldu; `Harness(memory=...)` entegrasyonu `tools/agent_loop.py` içinde.
- Skill tarafı kuralı: G-F32 (`superagent/05_skills/skill_factory.md`), `metadata.crossmind_memory_write` varsayılan `false`.
- Self-test: `python tools/memory.py --self-test` (T1–T8).

---

## SESSION_ONLY

<!-- SESSION_ONLY:BEGIN -->
<!-- SESSION_ONLY:END -->
