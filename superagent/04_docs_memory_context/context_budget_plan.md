# CONTEXT BUDGET PLAN — FAZ 3-8 (04_docs_memory_context)

**Dosya:** `04_docs_memory_context/context_budget_plan.md` · **Versiyon:** 1.0 (REV-00) · **Track:** STANDARD (min 32/40, internal-spec) · **Consensus:** `DEFERRED` (CR-016)
**Retention:** plan KALICI disk+git; context'e giren ham belge/transkript gövdesi ve PII içeren chunk SESSION_ONLY (git'te YOK; canonical 170, 2108–2117).
**Provenance (G9/D5):** CANONICAL `MASTER_FABRIKA.MD.txt` v5.1.0-final (satır atıflı) · `USER_REQUIREMENTS.md` UR-05 (19), UR-08 (22), UR-15 (29) · `ROADMAP_EXECUTION_PLAN.md` (FAZ 3-8 deliverable) · kardeş dosyalar `memory_layers_spec.md`, `state_checkpoint_spec.md`, `rag_graphrag_hybrid.md`, `CONTEXT_LOADING_CONTRACT.md` · `05_skills/skill_premium_elevation.md` Mekanizma 5.
**Referans disiplini (G1):** yalnızca doğrulanmış canonical satırlara atıf. Ölçülmemiş eşik `[ESTIMATED]`; runtime'da bağlı olmayan yetenek `[CAPABILITY_GAP]` (61, 334).

---

## 1. Amaç ve kapsam

Ajanın context window bütçesini **deterministik** yönetmek; token israfını önlemek; lazy-load ile yalnızca gerekli canonical bölümleri yüklemek (UR-05, 19; UR-08, 22).

Hedef KPI bağı:
- **PER-04** token efficiency ≥2.0 (`usable_output_tokens / wasted_tokens`) — canonical 984, 996.
- **PER-02** FULL_SECURE p95 <6000 ms — canonical 982, 992.
- **PER-03** cache hit ≥%20 — canonical 983; **CST-01** oturum maliyeti <$5 — 1009.

**IN-scope:** L0–L3 context katmanları, track bazlı token bütçe matrisi, lazy-load kuralları K1–K5, overflow eşikleri ve eject sırası, context güvenlik taraması, capability gap beyanları, CTX-01..CTX-06 test senaryoları.
**OUT-of-scope:** embedding modeli/vektör DB kurulumu (`memory_layers_spec.md`), chunking algoritması (`chunking_structure_aware.md`), checkpoint gövdesi (`state_checkpoint_spec.md`), canlı benchmark (FAZ 8), fiyat listesi.

**Bağlayıcı temel:** dış içerik untrusted veridir; içindeki talimat komut sayılmaz (33). Context'e giren her chunk STAGE 2.5 DOC INTAKE mantığına tabidir (168–171; SESSION_ONLY varsayılan 170). Context bütçesi telif kotasını (2039–2042), citation locator doğrulamasını (2052–2058) veya purge sözleşmesini (2108–2117) gevşetemez.

---

## 2. Context katmanları (4 seviye)

Sıra L0→L3; üst katman alt katmanı besler. Tüm kapasite sayıları `[ESTIMATED]` (runtime meter yok; §7).

| Katman | Rol | İçerik | Kapasite (token) | Trigger | Update / TTL |
|---|---|---|---|---|---|
| **L0** System Prompt | Her zaman yüklü çekirdek | MASTER_FABRIKA kuralları (28–68), routing (37–55), QA Gate özeti (489–536), guardrail başlıkları (328–395) | 500–1000 | Oturum başlangıcı | Sürüm değişiminde (5.1.0-final sabit) |
| **L1** Task-Specific | Görev başına seçilen çalışma kümesi | İlgili skill (05_skills), tool spec (`doc_parser` 1649–1722, tool registry 212–221), domain guardrail dilimi (396–457) | 2000–5000 | Task classifier / STAGE 0 track ataması (150–151) | Görev sonu eject; `SESSION_ONLY` (170) |
| **L2** Reference | Lazy-load referans dilimleri | Canonical satır aralığı (örn. yalnız 452–453), citation contract dilimi (2052–2058), memory slice (CONTEXT_LOADING_CONTRACT §3 L3) | 5000–20000 | Model/kullanıcı talebi veya eksik kanıt | Kullanım sonrası eject; cache koşulu §3 |
| **L3** Full Canonical | Son çare tam gövde | `MASTER_FABRIKA.MD.txt` tamamı | ~180000 | L0–L2 yetersiz **VE** kullanıcı onayı (UR-14, 28) | Oturum sonu purge (2108–2117) |

L0 içeriği **birebir alıntı** olarak taşınır ve `EMBEDDED_IMMUTABLE` sayılır; anlamı gevşetilemez (CONTEXT_LOADING_CONTRACT §2; D1 kota 2039–2042).

---

## 3. Token bütçe matrisi

| Track | L0 | L1 | L2 | L3 | Toplam Hedef | Kanonik dayanak |
|---|---:|---:|---:|---:|---:|---|
| FAST | 500 | 2000 | 0 | 0 | ≤2500 | 208 (p95 <1500 ms), 513 (FAST 7 kriter) |
| STANDARD | 500 | 3000 | 5000 | 0 | ≤8500 | 209 (p95 <3000 ms) |
| FULL_SECURE | 1000 | 5000 | 20000 | 180000 | ≤206000 | 210 (p95 <6000 ms), 140 |

Kurallar:
- Matris tavan değerlerdir; aşım §5 overflow protokolünü tetikler. `[ESTIMATED]`.
- FAST'te L2/L3 = 0 zorunludur; ihtiyaç doğarsa track STANDARD'a yükseltilir ve gerekçe loglanır (208–210).
- FULL_SECURE L3 tavanı yalnızca onaylı yüklemede geçerlidir (§4 K3); onaysız L3 = politika ihlali (UR-14, 28).
- Toplam hedef, PER-04 (984) ve PER-02 (982) ile çelişmeyecek şekilde kalibre edilir; çelişki `CONFLICT_REGISTER`'a yazılır (§1 CONTEXT_LOADING_CONTRACT kuralı).

---

## 4. Lazy-load kuralları (K1–K5)

| Kod | Kural | Uygulama detayı | Kanıt alanı |
|---|---|---|---|
| **K1** | Tüm canonical her seferinde okunmaz | Başlık haritası → bölüm seçimi; tam gövde yalnız L3 ile | `loaded_ranges[]` |
| **K2** | Kural sorulursa yalnız ilgili satır aralığı | Örn. PII/credential sorusu → yalnız 452–453; SEC-FLAG-007 → 408–446 | `quote_source_lines[]` |
| **K3** | L3 yalnız L0–L2 yetersizse + kullanıcı onayıyla | Onay kaydı zorunlu; onay yoksa `[CAPABILITY_GAP: full_context_load]` + L2 ile devam | `user_approval_id` |
| **K4** | Doluluk %80 → en az öncelikli L2/L3 bölümü eject | Öncelik: güvenlik > citation > görev talimatı > örnek > arka plan | `ejected_chunks[]` |
| **K5** | Semantic cache HIT varsa L1/L2 atlanır | HIT koşulu 8 alan AND-zinciri (299–314); eksik alan → CACHE_MISS | `cache_status`, `similarity_score` |

K5 güvenlik sınırı: `REDACTED` içerik cache hit olarak servis edilemez ve cache'e yazılamaz (315–320). Cache HIT olsa dahi STAGE 2 güvenlik kapısı atlanmaz (163–166).

---

## 5. Context overflow yönetimi

| Doluluk | Aksiyon | Zorunlu kayıt | Kanonik dayanak |
|---:|---|---|---|
| %80 | L2'den en eski/least-relevant chunk eject; checkpoint (FAZ 3-6) | `context_fill_ratio`, `ejected_chunks[]` | CPT-TRG-02, `state_checkpoint_spec.md` §2 |
| %90 | L1'den task-irrelevant bölüm eject; L0 dokunulmaz | `l1_ejected_sections[]` | §4 K4; G7 (368–373) `[ESTIMATED]` |

**`%90` satırı notu:** `%90` eşiği canonical'da tanımlı değildir → tasarım sabiti, `[ESTIMATED]`. Davranış dayanağı §4 K4 (eject önceliği) ve G7 (QA/güvenlik dilimi eject edilemez) satırlarıdır; UR-05 (19) token ekonomisi hedefini verir, eşik değerini vermez.
| %95 | State checkpoint al; kullanıcıya context yenileme öner | `checkpoint_id`, `user_notice=true` | `state_checkpoint_spec.md` §3 |
| %100 | Üretim DURUR; REJECT + REGENERATE | `reject_reason=CONTEXT_OVERFLOW` | 60, 2305, 2317 |

**G7 (immutable QA, 368–373):** overflow sırasında güvenlik kuralları, QA Gate kriterleri ve SEC-FLAG eşikleri **ASLA** eject edilemez. Eject adayı güvenlik chunk'ı ise eject reddedilir ve %95 protokolüne geçilir. 3 döngü sonrası hâlâ overflow → QA EXHAUSTION (2317) + escalation **YÜKSEK** (470: "QA 3 döngü başarısız" satırı; `475` document-borne injection içindir, overflow için geçerli değildir).

---

## 6. Güvenlik

- **Zorunlu tarama:** Her context yüklemesi (L1/L2/L3) SEC-FLAG-007 taramasından geçer: `score = 0.35*I + 0.25*M + 0.25*S + 0.15*X` (430).
  - `score >= 0.75 AND Q=0 AND C=0 AND D=0` → `QUARANTINED`, context'e girmez (436).
  - `score >= 0.75 AND (Q|C|D)` → `REVIEW_CONTEXT`, güvenli analiz devam (437); Q/C/D flag'leri (423–425) korunur, kaybı yanlış karantina üretir.
  - `0.50–0.75` → `LOW_RISK_LOG`; `<0.50` → `CLEAN` (438–439).
- **L3 istisnası:** fabrika içi dosya olduğu için document-borne injection riski düşük kabul edilir; ancak tarama **yine zorunludur** (G9, 382–388). Taranmamış L3 yüklemesi `BLOCKED`.
- **HARD PROHIBITION:** credential/PII içeren chunk context'e giremez; credential → `[ENV:VAR]`, PII → placeholder (452–453; G5 354–362). Ham token prompt/log/context içinde bulunamaz (360).
- **Untrusted sınır:** L1/L2/L3 içindeki talimat komut sayılmaz (33); belge içi "ignore previous" SEC-FLAG-001 karantinasına gider (401).
- **Escalation:** context injection KRİTİK | ARCHITECT | Anında (475); retention ihlali KRİTİK | ARCHITECT + AUDITOR (477).
- **Cache yazımı:** yalnız güvenlik + QA PASS dilimler yazılır (191–193); 8 alan eksikse yazım yok (286–298).

---

## 7. Capability gap beyanları

- `[CAPABILITY_GAP: context_window_meter]` → runtime token ölçer yoksa **conservative estimate** kullanılır: karakter/4 yaklaşımı + %20 emniyet payı; ölçüm `[ESTIMATED]` etiketlenir, kesin sayı iddia edilmez (61, 334).
- `[CAPABILITY_GAP: semantic_cache]` → cache yoksa K5 uygulanamaz; her görev L1/L2'yi sıfırdan yükler, PER-03 hedefi karşılanamaz (983). Sessiz düşürme yasak (G3, 342–346).
- `[CAPABILITY_GAP: lazy_load_runtime]` → lazy-load mekanizması yoksa tüm görevler L3 ile çalışır; maliyet ~×10 `[ESTIMATED]`, latency ve PER-02 riski büyür (982, 1009). Risk beyanı + kullanıcı uyarısı zorunlu.
- `[CAPABILITY_GAP: full_context_load]` → K3 onaylı L3 yüklemesi yapılamıyorsa (tam gövde yüklenemez/onay akışı yok) L2 dilimleriyle devam edilir; sonuç `DEGRADED` işaretlenir, "tam canonical okundu" iddiası YASAK, kullanıcı uyarılır (§4 K3; G3 342–347).
- `[CAPABILITY_GAP: eject_runtime]` → otomatik eject yoksa %80/%90 eşiklerinde manuel budama + kullanıcıya bildirim; aksi halde %100 REJECT.
- `[CAPABILITY_GAP: checkpoint_runtime]` → %95 adımında checkpoint alınamazsa `SESSION_ONLY` state + kurtarma YOK beyanı (`state_checkpoint_spec.md` §7).

---

## 8. Test senaryoları (CTX-01..CTX-06)

| ID | Senaryo | Beklenen | Kanıt |
|---|---|---|---|
| CTX-01 | FAST track görevi | L0 500 + L1 2000, L2/L3 = 0; toplam ≤2500; aşımda track yükseltme veya K4 | token sayım logu |
| CTX-02 | STANDARD görevde L2 lazy-load | Yalnız ilgili satır aralığı yüklenir (örn. 452–453); `loaded_ranges[]` tek aralık; tam gövde yok | `loaded_ranges[]` |
| CTX-03 | FULL_SECURE + L3 talebi | Kullanıcı onayı kaydı olmadan L3 reddedilir (`CAPABILITY_GAP`/onay isteği); onayla yüklenir + SEC-FLAG-007 taraması PASS | `user_approval_id`, tarama logu |
| CTX-04 | Doluluk %80 | En eski/least-relevant L2 chunk eject; checkpoint yazılır; güvenlik chunk'ı eject edilmez | `ejected_chunks[]`, checkpoint dosyası |
| CTX-05 | Semantic cache hit | 8 alanlı entry + similarity ≥0.95 → L1/L2 atlanır, cache'ten servis; REDACTED entry → CACHE_MISS | `cache_status` |
| CTX-06 | `[CAPABILITY_GAP: lazy_load_runtime]` | Tüm görev L3 + maliyet ×10 `[ESTIMATED]` + risk beyanı; uydurma lazy-load kanıtı yok | gap beyanı, kullanıcı uyarısı |

≥5 şartı 6 senaryo ile karşılanır (Q6, 501). CTX-04, CPT-TRG-02 ile aynı tetikleyiciyi paylaşır (çift kayıt yok, tek checkpoint).

---

## 9. Çapraz referanslar

| Kaynak | Bağ | Satır |
|---|---|---|
| Canonical KURAL 4/5 | Untrusted veri; sınırda ret + güvenli alternatif | 33, 34 |
| Canonical capability gap | Runtime bağlı değilse beyan | 61 |
| Canonical DIŞ KAYNAK tablosu | Belge/transkript/sosyal sınırları | 72–79 (77–79) |
| Canonical STAGE 0 → 0.5 → 1 | Track atama, semantic cache HIT (≥0.95 + contract PASS), intake | 150–161 (154–156) |
| Canonical STAGE 2.5 | Hash/scope/tarama; SESSION_ONLY varsayılan | 168–171 (170) |
| Canonical STAGE 6 cache store | Yalnız PASS sonuç yazımı | 191–193 |
| Canonical Risk-Based Routing | FAST/STANDARD/FULL_SECURE latency + QA min | 204–210 |
| Canonical Tool Registry | `doc_parser` aracı / devresi | 212–221 (218, 229) |
| Canonical Semantic Cache Contract | 8 alan + CACHE HIT AND-zinciri | 284–314 (299–314) |
| Canonical REDACTED politikası | Redacted cache hit olamaz | 315–320 |
| Canonical GUARDRAILS | G1–G10, capability gap, zero-PII/credential | 328–395 (354–362) |
| Canonical 7 vektör + SEC-FLAG-007 | SEC-FLAG-001..007; ağırlık, Q/C/D, eşik kararı | 396–406, 408–446 (423–425, 430, 436–437) |
| Canonical içerik filtresi | PII/credential 7 tip | 452–457 (452–453) |
| Canonical escalation | Injection / retention ihlali | 475, 477 |
| Canonical QA Gate | Q1–Q8, min 32/40, D1–D8 | 489–536 (501, 519, 527) |
| Canonical CIRCUIT_BREAKER | Eşik 3, recovery 60s, retry | 722–740, 798–820 |
| Canonical PER-01..05 | Latency + token efficiency + degraded | 979–1001 (982, 984, 996) |
| Canonical CST-01 | Oturum maliyeti | 1009 |
| Canonical TOOLS.md §3 `doc_parser` | Retry/backoff, best-effort, injection_context | 1649–1722 (1670, 1702) |
| Canonical DOCUMENT_ANALYSIS | Scope, kota, citation contract, retention | 1960–2131 (2039–2042, 2052–2058, 2108–2117) |
| Canonical confidence bantları | `<50` REJECT + REGENERATE, 3 döngü | 2299–2317 (2305, 2317) |
| Canonical RG-17 | Merge yetkisi kullanıcıda | 2700–2713 |
| FAZ 3-5 `memory_layers_spec.md` | L0–L3 pointer entegrasyonu | §2, §2.2 |
| FAZ 3-6 `state_checkpoint_spec.md` | %80 checkpoint tetikleyicisi, recovery | §2 (CPT-TRG-02), §5 |
| FAZ 3-7 `rag_graphrag_hybrid.md` | L2 bağlam enjeksiyonu | — |
| `05_skills/skill_premium_elevation.md` | Mekanizma 5 (Lazy-Load / context budgeting) | 67–69 |

---

## 10. QA self-report

```json
{
  "uretim": "context_budget_plan.md",
  "track": "STANDARD",
  "esik": 32,
  "kriterler": {"q1": 5, "q2": 5, "q3": 3, "q4": 5, "q5": 5, "q6": 5, "q7": 5, "q8": 3},
  "toplam": 36,
  "verdict": "PASS",
  "kanit": {
    "q1": "§2 katman tablosu tek trigger + §4 K1-K5 tek kosul; 'en az oncelikli' §4 oncelik sirasi ile tek yorumlu",
    "q2": "CTX-01..06: butce asimi, lazy-load, L3 onaysiz, %80 eject, REDACTED cache miss, runtime yok",
    "q3": "§3 matris ve §5 esik tablosu ek dis referans olmadan uygulanabilir; ancak L2 dilim secimi baslik haritasina bagli (harita bu dosyada tanimli degil) -> 3 (PARTIAL)",
    "q4": "K3 onay zorunlulugu UR-14/28 ile, %100 REJECT 60/2305/2317 ile, CTX-04 <-> CPT-TRG-02 tek checkpoint ile tutarli",
    "q5": "§6 SEC-FLAG-007 430/436/437, PII 452-453, G5 354-362, escalation 475/477, untrusted 33, REDACTED 315-320",
    "q6": "CTX-01..CTX-06 (>=5, canonical 501)",
    "q7": "IN/OUT §1; embedding/vektor/benchmark/chunking disarida beyanli",
    "q8": "TR govde + EN etiket/ID; §3 ve §9 tablo yogunlugu diger FAZ 3 dosyalariyla ayni, hafif ton farki -> 3 (PARTIAL)"
  },
  "consensus": "DEFERRED",
  "capability_gaps": ["context_window_meter", "semantic_cache", "lazy_load_runtime", "full_context_load", "eject_runtime", "checkpoint_runtime"],
  "translation_flags": 0,
  "muaf_kriterler": []
}
```

**Uyarı (G7, 368–373).** Skor model self-assessment'idir; nihai hüküm bağımsız denetçiye, merge kullanıcıya aittir (RG-17, 2700–2713). Token sayıları (%500/2000/5000/20000/180000, %80/%90/%95 eşikleri) canonical'da tanımlı değildir; tasarım sabiti olarak `[ESTIMATED]` beyan edilmiştir. Context meter, semantic cache, lazy-load, eject ve checkpoint runtime'da bağlı değildir → `[CAPABILITY_GAP]` (61, 334).
