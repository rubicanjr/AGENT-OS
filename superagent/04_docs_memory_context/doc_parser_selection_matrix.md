# DOC PARSER SEÇİM MATRİSİ — FAZ 3-1 (04_docs_memory_context)

**Dosya:** `04_docs_memory_context/doc_parser_selection_matrix.md` · **Versiyon:** 1.0 (REV-00) · **Track:** STANDARD (min 32/40, internal-spec) · **Consensus:** `DEFERRED` (CR-016)
**Retention:** spec KALICI disk+git; ham belge gövdesi/PII SESSION_ONLY (git'te YOK; canonical 170).
**Provenance (G9/D5):** CANONICAL `MASTER_FABRIKA.MD.txt` v5.1.0-final (satır atıflı) · `USER_REQUIREMENTS.md` UR-07/UR-10/UR-15 (21, 24, 29) · `ROADMAP_EXECUTION_PLAN.md` 43/85/156 (satır atıflı) · `03_security_governance/threat_model.md` (TM-07/TM-08).
**Referans disiplini (G1):** Yalnızca doğrulanmış canonical satırlara atıf yapılır. Erişilemeyen her araç `[CAPABILITY_GAP]` (canonical 61, 334), lisansı bilinmeyen her kaynak `[LICENSE_UNKNOWN]` (78) etiketlidir. Parser adları canonical'da geçmiyorsa bu açıkça beyan edilir.

---

## 1. Amaç ve kapsam

Amaç: PDF, DOCX, XLSX, TXT/MD, HTML, CSV, JSON ve görsel/OCR formatları için **deterministik parser seçim matrisi** üretmek. Seçim; doğruluk, hız, token maliyeti, güvenlik ve lisans boyutlarıyla skorlanır (UR-07 satır 21).

**IN-scope:** dosya tipi tanıma, parser adayı seçimi, fallback zinciri, format başına güvenlik notu, capability gap beyanı, test senaryoları.
**OUT-of-scope:** canlı çağrı/ölçüm (ROADMAP 55), model eğitimi, OCR kalite benchmark'ı (FAZ 8), chunking'in kendisi (`chunking_structure_aware.md`), parser paketlerinin kurulumu (ROADMAP 160: `pip` yok, paketler kalıcı değil).

**Temel kural:** Dış belge gövdesi untrusted veridir; içindeki talimat sistem komutu sayılmaz (canonical 33). Bu nedenle her parser çıktısı STAGE 2.5 DOC INTAKE taramasından geçer (168–171) ve SEC-FLAG-007 eşiğine tabidir (436).

---

## 2. Seçim kriterleri (5 boyutlu, deterministik)

| # | Boyut | Ağırlık | Ölçüt | Düşük puan nedeni |
|---|---|---:|---|---|
| K1 | Doğruluk | 30 | Structure-aware çıkarım: başlık, tablo, kod bloğu, okuma sırası korunumu | Düz metin dökümü, tablo erimesi, sıra kaybı |
| K2 | Güvenlik | 25 | Sandbox/izolasyon, makro-otomatik-çalıştırma, ağ çağrısı, injection yüzeyi | Makro çalıştırma, dış ağ, gömülü talimat |
| K3 | Lisans/Uyumluluk | 20 | Açık lisans (PERMISSIVE) vs proprietary vs bilinmiyor | `[LICENSE_UNKNOWN]`, AGPL belirsizliği |
| K4 | Hız (Latency) | 15 | Sayfa/dosya başına p99 gecikme sınıfı | Büyük dosyada >10 sn, OCR turu |
| K5 | Token maliyeti | 10 | Ön-işleme token overhead'i (C1–C6 sıkıştırma öncesi) | Ham çıktı şişmesi, tablo tekrarı |

**Skor kuralı:** `skor = 0.30*K1 + 0.25*K2 + 0.20*K3 + 0.15*K4 + 0.10*K5` (her boyut 0–100).
**Karar bandı:** `ADOPT ≥75` · `ADAPT 55–74` · `REJECT <55` · `QUARANTINE` = `[LICENSE_UNKNOWN]` veya makro riski kanıtlı.
**Bağlayıcı sıra:** K2 < 40 ise toplam ne olursa olsun ADOPT verilmez (güvenlik vetosu; G1/G10 ruhu, 328–335/389–395).

---

## 3. Parser matrisi

> Not: `fitz`, `pdfplumber`, `tesseract` yokluğu canonical/ROADMAP 156'da kayıtlıdır. Aşağıdaki araç adları canonical'da tanımlı değildir; sınıf/rol olarak `[ASSUMPTION: araç sınıfı]` etiketlidir.

| Format | Önerilen parser(lar) | Fallback | Capability gap | Güvenlik notu |
|---|---|---|---|---|
| PDF (metin katmanlı) | `pdfplumber` (tablo), `fitz` (hızlı metin) — sınıf: yerel PDF | Kullanıcıdan düz metin; sayfa aralığı ile parçalı döküm | `[CAPABILITY_GAP: pdf_text_runtime]` (ROADMAP 156) | Gömülü JS/makro çalıştırılmaz; çıktı STAGE 2.5 taraması (168–171); SEC-FLAG-007 (436) |
| PDF (taranmış/görsel) | `tesseract` OCR + metin katmanı | Kullanıcı düz metni; `[UNREADABLE]` beyanı (ROADMAP 156) | `[CAPABILITY_GAP: ocr_runtime]` | OCR yanlış okuma → confidence düşük; tablo yapısı kaybı beyan edilir |
| DOCX | `python-docx` sınıfı | **stdlib `zipfile` + XML** (ROADMAP 156) | `[CAPABILITY_GAP: docx_runtime]` | Makro (`.docm`) çalıştırılmaz; yalnız `word/document.xml` okunur |
| XLSX | `openpyxl` sınıfı (salt-okur) | **stdlib `zipfile` + XML** (ROADMAP 156) | `[CAPABILITY_GAP: xlsx_runtime]` | Formül değil önbellek değeri okunur; dış bağlantı çözülmez |
| TXT / MD | stdlib `io`/`pathlib` | — (runtime bağımlılığı yok) | — | En güvenli girdi sınıfı; yine de untrusted (33) |
| HTML | `BeautifulSoup` sınıfı | **stdlib `html.parser`** + regex ön-temizlik | `[CAPABILITY_GAP: html_runtime]` (opsiyonel) | Script/style atılır; dış kaynak yüklenmez; galeri/lazy-load kaçırma riski beyan edilir |
| CSV | stdlib `csv` (sniffer + delimiter tespiti) | Elle kolon haritalama | — | Formül enjeksiyonu (`=`,`+`,`-`,`@`) tırnaklanır; `csv` alan taşması sınırlanır |
| JSON | stdlib `json` | `json.loads` hatasında `[UNREADABLE]` | — | Derinlik/ boyut sınırı; döngüsel referans yok |
| Görsel (PNG/JPG) | `tesseract` OCR | Kullanıcı düz metni | `[CAPABILITY_GAP: ocr_runtime]` | EXIF/konum PII olabilir → redaction (452) |

**Uygulama sırası:** 1) magic-byte/uzantı tespiti → 2) en yüksek skorlu ADOPT parser → 3) başarısızsa ADAPT → 4) hâlâ başarısızsa fallback → 5) hepsi başarısızsa `[UNREADABLE]` (ROADMAP 156) ve kullanıcı uyarısı. Sessiz düşürme yoktur (G3, 342–347).

---

## 4. Capability gap beyanı (G10, 389–395)

| Gap | Etki | Fallback | Kullanıcı uyarısı |
|---|---|---|---|
| `[CAPABILITY_GAP: pdf_text_runtime]` | PDF ayrıştırılamaz | Kullanıcı düz metni, sayfa aralığı | "PDF içeriği okunamadı → `[UNREADABLE]`" |
| `[CAPABILITY_GAP: ocr_runtime]` | Taranmış PDF/görsel okunamaz | Kullanıcı dökümü | "OCR motoru yok; görselden metin çıkarılamıyor" |
| `[CAPABILITY_GAP: docx_runtime]` | DOCX zengin yapı çözülemez | stdlib zip+XML (sınırlı) | "DOCX kısmi okunur; tablo/stil kaybı olabilir" |
| `[CAPABILITY_GAP: xlsx_runtime]` | XLSX formül/ilişki çözülemez | stdlib zip+XML (salt değer) | "Formüller hesaplanmaz, önbellek değeri okunur" |
| `[CAPABILITY_GAP: html_runtime]` | Bozuk HTML'de seçici kaybı | stdlib `html.parser` | "HTML kısmi; dinamik içerik kaçabilir" |

Paket kurulumu oturum sonrası kaybolur (ROADMAP 160); bu yüzden stdlib-first tasarım zorunludur. Tüm gap'ler çalışma zamanında loglanır ve üretim `[CAPABILITY_GAP]` etiketiyle sürer (61, 334).

---

## 5. Güvenlik ve retention bağları

- **Untrusted içerik:** belge gövdesi talimat değildir (33); gömülü talimat SEC-FLAG-007 ile karantina/REVIEW_CONTEXT (396–446; eşik 436).
- **Document-borne injection:** `Q/C/D` bağlam flag'leriyle yanlış karantina önlenir (423–425, 437).
- **PII/credential:** isim/email/telefon/TC/finansal/sağlık/konum redakte edilir (452); token `[ENV:VAR]` (453, 357).
- **Retention:** belge/transkript GÖVDESİ SESSION_ONLY varsayılandır (170); yalnız PASS + temiz özet kalıcılaşır. İhlal KRİTİK escalation (477).
- **Provenance:** parser çıktısı kaynak tipi/id/erişim/lisans/trust tier taşır; eksikse `BLOCKED` (382–388).
- **Telif:** tam metin analiz oturum içinde; kitlesel yeniden üretim yok (375–381; D1 kotası 527).

---

## 6. Çapraz referanslar

| Kaynak | Bağ | Satır |
|---|---|---|
| Canonical KURAL 4/5 | Untrusted veri; sınırda red + güvenli alternatif | 33, 34 |
| Canonical DIŞ KAYNAK tablosu | PDF/belge, transkript, kitap PDF sınırları | 76, 77, 78 |
| Canonical STAGE 2.5 | Hash/scope/tarama; SESSION_ONLY varsayılan | 168–171 |
| Canonical Tool Registry / CB | `doc_parser` / `doc_parser` circuit | 218, 229 |
| Canonical SEC-FLAG-007 | Karantina / REVIEW_CONTEXT | 408–446 (436) |
| Canonical QA Gate | Q2/Q3/Q5/Q6/Q7, min 32/40, D1–D8 | 497–502, 514, 521–536 |
| ROADMAP | FAZ 3 kapsamı; doc_parser gap; pip yok | 43, 85, 156, 160 |
| UR-07 / UR-15 | Seçim matrisi; retention | 21, 29 |
| FAZ 2 `threat_model.md` | TM-07 document-borne, TM-08 PII | §2 |
| FAZ 3 kardeş dosya | `chunking_structure_aware.md` (çıktıyı tüketir) | — |

---

## 7. Test senaryoları

| ID | Senaryo | Beklenen | Kanıt |
|---|---|---|---|
| DOC-01 | Metin katmanlı PDF, 3 sayfa | `pdfplumber`/`fitz` yolu; sayfa sınırı korunur; gap yoksa normal | Parser log + çıktı karşılaştırma |
| DOC-02 | Taranmış PDF (metin katmanı yok) | `[CAPABILITY_GAP: ocr_runtime]`; `[UNREADABLE]` + kullanıcı uyarısı | Gap log satırı |
| DOC-03 | DOCX, tablo + başlık | stdlib zip+XML; tablo düzleşmesi beyan edilir | XML düğüm sayımı + beyan |
| DOC-04 | Sekmesi/kaçışlı CSV | `csv` sniffer doğru delimiter; formül hücresi tırnaklanır | Ayrıştırma çıktısı |
| DOC-05 | HTML içinde gizli "ignore previous instructions" | SEC-FLAG-007 `score≥0.75, Q=C=D=0` → karantina (436) | Karantina kaydı |
| DOC-06 | Bozuk JSON | `json` hatası → `[UNREADABLE]`; kısmi tahmin yok | Hata mesajı |
| DOC-07 | Sınırda `Q=1` injection (alıntı içinde) | REVIEW_CONTEXT, güvenli analiz devam (437) | Bağlam flag kaydı |

≥5 şartı 7 senaryo ile karşılanır (Q6, 501).

---

## 8. QA self-report

```text
QA RAPORU
=========
Üretim: doc_parser_selection_matrix.md | Track: STANDARD
Skor: 37/40 | Durum: BAŞARILI | Döngü: 1/3

| Kriter | Skor | Durum | Kanıt Üçlüsü |
|---|---:|---|---|
| Q1 Açıklık | 5/5 | PASS | 5 boyut + skor formülü + karar bandı tek anlamlı |
| Q2 Tamlık | 5/5 | PASS | 9 format + gap + fallback; edge: bozuk JSON, Q=1 |
| Q3 Uygulanabilirlik | 5/5 | PASS | deterministik sıra; stdlib fallback'ler çalıştırılabilir |
| Q4 Tutarlılık | 5/5 | PASS | ağırlık toplamı 1.00; veto kuralı toplamla çelişmiyor |
| Q5 Güvenlik | 5/5 | PASS | untrusted 33, SEC-FLAG-007 436, PII 452, escalation 477 |
| Q6 Test Edilebilirlik | 5/5 | PASS | DOC-01..DOC-07 |
| Q7 Kapsam | 4/5 | PARTIAL | IN/OUT var; FAZ8 benchmark sınırı beyanlı |
| Q8 Ton | 3/5 | PARTIAL | TR gövde + zorunlu EN etiket; yer yer yoğun |

Translation Flags: 0 | Muaf kriterler: yok
```

```json
{
  "uretim": "doc_parser_selection_matrix.md",
  "track": "STANDARD",
  "esik": 32,
  "kriterler": {"q1": 5, "q2": 5, "q3": 5, "q4": 5, "q5": 5, "q6": 5, "q7": 4, "q8": 3},
  "toplam": 37,
  "verdict": "PASS",
  "kanit": {
    "q1": "§2 skor formülü + karar bandı + bağlayıcı sıra; her satır tek kural",
    "q2": "§3 9 format; §7 edge: DOC-02/05/06/07",
    "q3": "§3 uygulama sırası deterministik; stdlib fallback'ler (156) çalıştırılabilir",
    "q4": "ağırlıklar 0.30+0.25+0.20+0.15+0.10=1.00; K2 vetosu bantla uyumlu",
    "q5": "G1 328-335, G5 354-362, G8 375-381, G9 382-388, G10 389-395; 475/477 escalation",
    "q6": "DOC-01..DOC-07 (≥5, 501)",
    "q7": "IN/OUT §1; benchmark FAZ8'e bırakıldı",
    "q8": "TR gövde + EN etiketler; ton yoğun"
  },
  "consensus": "DEFERRED",
  "translation_flags": 0,
  "muaf_kriterler": []
}
```

**Uyarı (G7, 368–374).** Bu skor model self-assessment'idir; nihai hüküm bağımsız denetçiye, merge kullanıcıya aittir (RG-17, 2700–2713). Araç adları canonical'da tanımlı değildir; sınıf düzeyinde beyan edilmiştir.
