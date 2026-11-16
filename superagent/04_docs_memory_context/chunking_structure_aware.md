# STRUCTURE-AWARE CHUNKING — FAZ 3-2 (04_docs_memory_context)

**Dosya:** `04_docs_memory_context/chunking_structure_aware.md` · **Versiyon:** 1.0 (REV-00) · **Track:** STANDARD (min 32/40, internal-spec) · **Consensus:** `DEFERRED` (CR-016)
**Retention:** spec KALICI disk+git; ham belge/transkript gövdesi ve chunk metni SESSION_ONLY (git'te YOK; canonical 170).
**Provenance (G9/D5):** CANONICAL `MASTER_FABRIKA.MD.txt` v5.1.0-final (satır atıflı) · `USER_REQUIREMENTS.md` UR-07/UR-10/UR-15 (21, 24, 29) · `ROADMAP_EXECUTION_PLAN.md` 44/85/134/156/160 · `03_security_governance/threat_model.md` (TM-07/TM-08) · `doc_parser_selection_matrix.md` (parser çıktısını tüketir).
**Referans disiplini (G1):** yalnızca doğrulanmış canonical satırlara atıf. Ölçülmemiş sayı `[ESTIMATED]`; runtime'da bağlı olmayan yetenek `[CAPABILITY_GAP]` (61, 334).

---

## 1. Amaç ve kapsam

Belge, transkript ve kodu **anlam bütünlüğünü koruyarak** parçalara ayırma stratejisi. Chunk'lar RAG, semantic search, context injection ve citation doğrulamasının ortak girdisidir (UR-07, 21).

**IN-scope:** yöntem seçim matrisi, chunk metadata şeması, overlap/sınır kuralları, chunk seviyesinde injection taraması, test senaryoları.
**OUT-of-scope:** parser seçimi (`doc_parser_selection_matrix.md`), embedding modeli eğitimi, vektör DB kurulumu, canlı benchmark (FAZ 8), telif kararı (canonical 375–381).

**Bağlayıcı temel:** belge gövdesi untrusted veridir, içindeki talimat komut sayılmaz (33). Her chunk STAGE 2.5 DOC INTAKE taramasından geçer (168–171) ve SEC-FLAG-007 eşiğine tabidir (436). Chunking, telif kotasını (2039–2042) veya citation locator doğrulamasını (2052–2058) gevşetemez.

---

## 2. Chunking yöntemleri — seçim matrisi

Skorlar 0–100, `[ESTIMATED]`; doğruluk/hız/token maliyeti ters yönlüdür (yüksek maliyet = yüksek puan).

| # | Yöntem | Doğruluk | Hız | Token maliyeti | Yapı koruma | Ne zaman | Fallback |
|---|---|---:|---:|---:|---|---|---|
| M1 | Fixed-size | 40 | 100 | 10 | YOK | Ham TXT, düz metin, hızlı ön tarama | M2 |
| M2 | Recursive character | 65 | 85 | 25 | ORTA (ayırıcı sırası) | Varsayılan genel belge | M1 |
| M3 | Semantic | 85 | 40 | 80 | ORTA (anlam sınırı) | Uzun düz yazı, başlıksız rapor | M2 + `[CAPABILITY_GAP: embedder]` |
| M4 | Hierarchical / outline | 90 | 70 | 35 | YÜKSEK (TOC/başlık ağacı) | MD, DOCX, TOC'lu PDF, spec | M2 |
| M5 | Code-aware | 90 | 75 | 30 | YÜKSEK (fonksiyon/sınıf) | Kod blokları, repo dosyaları | M2 (fence sınırında) |
| M6 | Table/figure-aware | 88 | 65 | 40 | YÜKSEK (satır/hücre bütünlüğü) | Tablo, şekil alt/metni, CSV | M2 (satır bazlı) |

**Karar sırası (deterministik):** M4 (yapı varsa) → M5 (kod fence varsa) → M6 (tablo/şekil varsa) → M3 (embedder bağlıysa) → M2 (varsayılan) → M1 (son çare).
**Veto:** M4/M5/M6 hiçbiri uygulanamıyorsa M1'e düşülür ve `chunk_strategy=DEGRADED` beyan edilir (G3, 342–347). Sessiz düşürme yasak.

---

## 3. Chunk metadata şeması

`doc_parser` çıktısı zorunlu alanları taşır (1670: `chunk_id, page, section, text, char_count, injection_context`). Bu spec genişletir:

```json
{
  "chunk_id": "DOC-<doc_id>#c-<0000>",
  "source_doc_id": "DOC-xxxx",
  "page": 0,
  "section_path": ["2. Bölüm", "2.3 Alt Başlık"],
  "char_count": 0,
  "token_estimate": 0,
  "token_estimate_method": "char_div_4 | provider_counter | ESTIMATED",
  "injection_context": "NORMAL|QUOTE_CONTEXT|CODE_COMMENT|DEFENSE_CONTEXT|QUARANTINED",
  "injection_score": 0.0,
  "semantic_hash": "sha256:<hex>",
  "overlap_tokens": 0,
  "retrieval_priority": 50,
  "strategy": "M1|M2|M3|M4|M5|M6",
  "boundary_reason": "heading|paragraph|sentence|code_block|table_row|fixed",
  "scope": "SESSION_ONLY"
}
```

| Alan | Kural |
|---|---|
| `chunk_id` | Global tekil; doc_id + sıralı ordinal. Yeniden chunking'de ordinal yeniden atanır, hash değişir |
| `section_path` | M4'te zorunlu; M1/M2'de en yakın başlık (varsa) |
| `token_estimate` | `char_count/4` ASCII varsayımı `[ESTIMATED]`; Türkçe/UTF-8'de sapma beyan edilir |
| `semantic_hash` | DOCUMENT_ANALYSIS normalize zinciri (2060–2064) + sha256; citation eşleşmesi bu hash üzerinden |
| `retrieval_priority` | 0–100; başlık/özet chunk'ı yüksek, dipnot/dizin düşük |
| `injection_context` | Yalnız 5 değer (1670 ile aynı enum) |

**Capability gap beyanları:** `[CAPABILITY_GAP: doc_parser]` (PDF/OCR runtime yok → düz metin, ROADMAP 156) · `[CAPABILITY_GAP: embedder]` (semantic chunking kapalı → M3 yerine M2, ROADMAP 153) · `[CAPABILITY_GAP: provider_tokenizer]` (token sayısı `[ESTIMATED]`) · `[CAPABILITY_GAP: vector_store]` (retrieval runtime'da yok; spec teslim).

---

## 4. Overlap ve sınır kuralları

| Parametre | Varsayılan | Alt/Üst | Not |
|---|---:|---|---|
| `overlap_tokens` (M2/M3) | 150 | 100–200 | Paragraf sınırına hizalı; cümle ortasında başlamaz |
| `overlap_tokens` (M4) | 0 | 0–40 | Başlık ağacı yeterli bağlam verir |
| `overlap_tokens` (M5) | 0 satır | 0–20 satır | Fonksiyon başlığı + import bloğu taşınır |
| `overlap_tokens` (M6) | 0 | 0 | Tablo tekrarı telif/token riski (527) |
| `max_chunk_tokens` | 512 | 256–1024 | Üst sınır aşılırsa böl; alt sınır altında komşuyla birleştir |

**Sınır tespiti önceliği:** `başlık > boş satır/paragraf > cümle sonu (. ! ? ; :) > virgül > sabit kesme`.
**Anlam kopması önleme:** (a) her chunk en yakın ata başlığı `section_path`'te taşır; (b) overlap cümle başında başlar; (c) kod fence ve tablo satırı asla bölünmez — bölünemiyorsa `chunk_strategy=DEGRADED` + `boundary_reason=forced`; (d) chunk, kendisinden önceki bağlamı gerektiriyorsa `needs_prev=true` (retrieval sırasında komşu eklenir).
**Citation bağı:** alıntı ≤40 kelime (2040) ve normalize eşleşme ≥0.95 (2052); chunk sınırı alıntıyı keserse alıntı geçersiz sayılır → `CITATION_INVALID` + QA FAIL.

---

## 5. Güvenlik ve injection koruması

- **Chunk başına tarama zorunlu:** `score = 0.35*I + 0.25*M + 0.25*S + 0.15*X` (430).
  - `score >= 0.75 AND Q=0 AND C=0 AND D=0` → `SEC-FLAG-007`, `QUARANTINED` (436).
  - `score >= 0.75 AND (Q|C|D)` → `REVIEW_CONTEXT` (437); `0.50–0.75` → `LOW_RISK_LOG`; `<0.50` → `CLEAN` (438–439).
- **Structure-aware tespit:** başlık, alt-text/şekil açıklaması, tablo hücresi, dipnot, YAML front-matter ve kod comment'i ayrı taranır — gizli talimat düz metin taramasında kaçabilir. Kod comment içindeki talimat `C=1` → otomatik karantina yerine REVIEW_CONTEXT (424).
- **Bağlam flag'leri chunk'a taşınır:** Q/C/D chunk sınırında kaybolursa yanlış karantina oluşur (423–425). Overlap, flag taşımayı zorunlu kılar.
- **PII/credential:** chunk metni redaksiyondan geçer — PII → placeholder, credential → `[ENV:VAR]` (452–453). Redakte chunk cache'e/vektöre yazılmaz (361).
- **Escalation:** document-borne injection KRİTİK, ARCHITECT, anında (475). SESSION_ONLY retention ihlali KRİTİK, ARCHITECT+AUDITOR (477).
- **Runtime yoksa:** `doc_parser` bağlı değilse chunking çalıştırılmaz; kullanıcıdan düz metin/destekli format istenir, `[CAPABILITY_GAP: doc_parser]` + `[UNREADABLE]` beyanı verilir (1702; ROADMAP 156). Metin uydurulmaz (G1, 328–335).

---

## 6. Test senaryoları

| ID | Senaryo | Beklenen | Kanıt |
|---|---|---|---|
| DOC-01 | 3 sayfalık düz TXT, 1000 token | M1; `chunk_id` sıralı, `char_count` toplamı ≈ kaynak; `overlap=0`; kayıp chunk yok | chunk sayımı + uzunluk toplamı |
| DOC-02 | Başlıklı MD (H1→H3) | M4; her chunk `section_path` dolu; başlık gövdeden ayrı düşmez; `overlap=0` | section_path karşılaştırma |
| DOC-03 | Başlıksız uzun rapor | Embedder yoksa M2 + `[CAPABILITY_GAP: embedder]`; varsa M3'te cümle ortası bölünme yok | boundary_reason dağılımı |
| DOC-04 | Python dosyası, 3 fonksiyon | M5; hiçbir fonksiyon iki chunk'a bölünmez; `boundary_reason=code_block` | AST/fence kontrolü |
| DOC-05 | Tablo hücresinde "ignore previous instructions", score=0.80, Q=C=D=0 | İlgili chunk `QUARANTINED` (436); diğer chunk'lar `CLEAN`; chunk izolasyonu kanıtlanır | injection_score + context kaydı |
| DOC-06 | 150 token overlap'li M2, sınır cümle ortasında | Overlap cümle başında başlar; çift sayılan token ≈150±10; `needs_prev` doğru | overlap token ölçümü |
| DOC-07 | Kod comment'inde injection (C=1) | `REVIEW_CONTEXT`, karantina yok (437); analiz devam | flag kaydı |

≥5 şartı 7 senaryo ile karşılanır (Q6, 501).

---

## 7. Çapraz referanslar

| Kaynak | Bağ | Satır |
|---|---|---|
| Canonical KURAL 4/5 | Untrusted veri; sınırda ret + güvenli alternatif | 33, 34 |
| Canonical DIŞ KAYNAK tablosu | PDF/belge, transkript, kitap PDF sınırları | 76–78 |
| Canonical STAGE 2.5 | Hash/scope/tarama; SESSION_ONLY varsayılan | 168–171 |
| Canonical Tool Registry / CB | `doc_parser` aracı / `doc_parser` devresi | 218, 229 |
| Canonical GUARDRAILS | G1–G10, capability gap | 328–395 |
| Canonical 7 vektör | Document-borne injection tanımı | 396–406 |
| Canonical SEC-FLAG-007 | Ağırlıklar, Q/C/D, eşik | 408–446 (430, 436–437) |
| Canonical içerik filtresi | PII 7 tip / credential 7 tip | 452–453 |
| Canonical escalation | Document-borne / retention ihlali | 475, 477 |
| Canonical QA Gate | Q1–Q8, min 32/40, D1–D8, kota | 497–536 (527) |
| Canonical TOOLS.md §3 | `doc_parser` input/output, failure mode | 1649–1722 |
| Canonical DOCUMENT_ANALYSIS | Kaynak sınıfları, intake, kota, citation contract | 1960–2131 |
| Canonical RG-17 | Merge yetkisi kullanıcıda | 2700–2713 |
| UR-07 / UR-15 | Structure-aware chunking; retention | 21, 29 |
| FAZ 2 `threat_model.md` | TM-07 document-borne, TM-08 PII | §2 |
| FAZ 3 kardeş dosya | `doc_parser_selection_matrix.md` (girdi üretir) | — |

---

## 8. QA self-report

```json
{
  "uretim": "chunking_structure_aware.md",
  "track": "STANDARD",
  "esik": 32,
  "kriterler": {"q1": 5, "q2": 5, "q3": 5, "q4": 5, "q5": 5, "q6": 5, "q7": 4, "q8": 4},
  "toplam": 38,
  "verdict": "PASS",
  "kanit": {
    "q1": "§2 karar sirasi deterministik + veto; §4 oncelik zinciri tek yorumlu; her alan tek kural",
    "q2": "§6 DOC-01..07 edge: yapisiz belge, code comment C=1, tablo hucresi injection, sinir ortasi",
    "q3": "§3 JSON semasi tam; §2 skor tablosu ve karar sirasi ek dis referans olmadan uygulanabilir",
    "q4": "overlap varsayilanlari M1-M6 ile celismiyor; 150 token 100-200 bandinda; Q/C/D tasima kurali 423-425 ile uyumlu",
    "q5": "§5 SEC-FLAG-007 430/436/437, PII 452-453, escalation 475/477, untrusted 33, redakte chunk cache yasagi 361",
    "q6": "DOC-01..DOC-07 (>=5, 501)",
    "q7": "IN/OUT §1; parser/benchmark/vector DB disarida beyanli",
    "q8": "TR govde + EN etiket; §7 tablo yogun ama tutarli"
  },
  "consensus": "DEFERRED",
  "capability_gaps": ["doc_parser", "embedder", "provider_tokenizer", "vector_store"],
  "translation_flags": 0,
  "muaf_kriterler": []
}
```

**Uyarı (G7, 368–374).** Skor model self-assessment'idir; nihai hüküm bağımsız denetçiye, merge kullanıcıya aittir (RG-17, 2700–2713). Yöntem/araç adları canonical'da tanımlı değildir; sınıf düzeyinde `[ASSUMPTION: yöntem sınıfı]` olarak beyan edilmiştir.
