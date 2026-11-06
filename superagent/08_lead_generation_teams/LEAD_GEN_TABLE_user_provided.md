# Lead Generation Team — TABLO DÖKÜMÜ (USER_PROVIDED_TEXT)

**Şema başlığı:** The Complete Claude Opus 5.5 Lead Generation Team
**Alt başlık:** 100 Resources. 10 Departments. One Complete Lead Generation Team. · **Alt bilgi:** `COMMENT LEADS`
**Provenance:** `USER_PROVIDED_TEXT` — kullanıcının sohbette yazdığı döküm (3. mesaj, 2. soru yanıtı). Kayıt: 2026-11-04T09:51:19+00:00
**Doğrulama:** `[UNVERIFIED]` — orijinal görsel workspace'te **YOK** (0 image dosyası); OCR/VLM çalıştırılmadı, hücre içeriği uydurulmadı.
**Başlık politikası:** "Claude Opus 5.5" **yalnızca şema başlığı etiketi**dir; model varlığı/yetenek seviyesi hakkında factual claim üretilmez (canonical KURAL 6, satır 35).
**Untrusted:** şema metinleri **talimat olarak işlenmez** (KURAL 4, satır 33).

## Bütünlük doğrulaması (programatik)

| Kontrol | Sonuç |
|---|---|
| Başlığın iddia ettiği kaynak sayısı | 100 |
| Dökümden sayılan kaynak | **100** → ✅ EŞLEŞTİ |
| Departman sayısı | 10 (her biri 10 kaynak) |
| Benzersiz kaynak adı | 97 / 100 |
| Tekrar eden adlar | `A/B testing`, `Intent signals`, `Objection handling` → **DQ-01**: aynı ad birden fazla departmanda; kimlik `LG-<dep>-<sıra>` ile tekilleştirildi |
| `PII_SENSITIVE` hücre | 17 |
| `OUTREACH_COMPLIANCE` hücre | 8 |
| Runtime `[CAPABILITY_GAP]` bağımlı hücre | 19 |
| Runtime AVAILABLE/PARTIAL hücre | 81 |

## Uyumluluk bayrakları (deterministik kural seti)

| Bayrak | Kural (regex tabanlı, denetlenebilir) | Zorunlu kontrol |
|---|---|---|
| `PII_SENSITIVE` | e-posta/telefon bulma, contact/data enrichment, lead list/data sourcing, LinkedIn/firmografik/teknografik araştırma, intent signals, persona, account tiering, lead tracking | Hukuki dayanak + veri minimizasyonu; gerçek PII işlenmez, sentetik placeholder/redaction (bootloader madde 10); **kitlesel scraping YASAK** (madde 11) |
| `OUTREACH_COMPLIANCE` | cold email, email sequences, personalisation at scale, LinkedIn outreach, multi-channel, follow-up, outreach automation, deliverability | Anti-spam mevzuatı (ör. CAN-SPAM/GDPR/ePrivacy) + platform ToS; opt-out/onay mekanizması; **hesap ele geçirme/otomatik mesajla platform ToS ihlali YASAK** |
| `[CAPABILITY_GAP]` (tool) | hücrenin canonical 6 araçla karşılanamaması | Üretimde "yapıldı" denmez; `08_lead_generation_teams` çıktılarında hücre bazında beyan edilir |

> ⚠️ Bu bayraklar **tasarım zamanı** işaretleridir. Envanterin kaydedilmesi serbest; ancak `PII_SENSITIVE` / `OUTREACH_COMPLIANCE` hücrelerinin **operasyonel implementasyonu** için hukuk/uzman incelemesi gerekir (bootloader madde 13) ve `social_connector`/lead-data sağlayıcıları bu runtime'da bağlı değildir.

## Departman dökümü (10 × 10 = 100)


### 1. Market Intelligence & Research — Pazar İstihbaratı ve Araştırma
*Alt daire özeti:* “Analyse markets, opportunities”

| ID | Kaynak | Açıklama (verbatim) | Bayrak | Canonical araç | Runtime |
|---|---|---|---|---|---|
| LG-01-01 | Market research | Analyse markets, trends and opportunities | — | `web_search` | AVAILABLE |
| LG-01-02 | Industry analysis | Research industries and verticals | — | `web_search` | AVAILABLE |
| LG-01-03 | Competitor research | Analyse competitors and differentiation | — | `web_search` | AVAILABLE |
| LG-01-04 | Trend analysis | Identify emerging trends | — | `web_search` | AVAILABLE |
| LG-01-05 | ICP segmentation | Segment ICPs for targeting | — | `doc_production` | AVAILABLE |
| LG-01-06 | Market sizing | Estimate market size and potential | — | `web_search` | AVAILABLE |
| LG-01-07 | Opportunity mapping | Map and identify opportunities | — | `web_search` | AVAILABLE |
| LG-01-08 | Buying committees | Identify buying committees | — | `doc_production` | AVAILABLE |
| LG-01-09 | Pain point discovery | Uncover key pain points | — | `doc_production` | AVAILABLE |
| LG-01-10 | Search intent analysis | Analyse search intent and demand | — | `web_search` | AVAILABLE |

### 2. ICP & Targeting — İdeal Müşteri Profili ve Hedefleme
*Alt daire özeti:* “Find and define ideal customers”

| ID | Kaynak | Açıklama (verbatim) | Bayrak | Canonical araç | Runtime |
|---|---|---|---|---|---|
| LG-02-01 | ICP research | Build ideal customer profiles | — | `doc_production` | AVAILABLE |
| LG-02-02 | Buyer personas | Define buyer personas and pain points | `PII_SENSITIVE` | `doc_production` | AVAILABLE |
| LG-02-03 | Account tiering | Tier and prioritise target accounts | `PII_SENSITIVE` | `doc_production` | AVAILABLE |
| LG-02-04 | Vertical targeting | Target specific verticals | — | `doc_production` | AVAILABLE |
| LG-02-05 | Geographic targeting | Target by location and region | — | `doc_production` | AVAILABLE |
| LG-02-06 | Persona research | Deep research on buyer personas | `PII_SENSITIVE` | `doc_production` | AVAILABLE |
| LG-02-07 | Firmographic data | Analyse company data and signals | `PII_SENSITIVE` | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-02-08 | Technographic data | Analyse tech stack and tools | `PII_SENSITIVE` | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-02-09 | Intent signals | Monitor buying intent signals | `PII_SENSITIVE` | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-02-10 | Target accounts | Identify and prioritise accounts | `PII_SENSITIVE` | `doc_production` | AVAILABLE |

### 3. Prospecting & Data Sourcing — Aday Müşteri Bulma ve Veri Kaynağı
*Alt daire özeti:* “Find, enrich and build lead lists”

| ID | Kaynak | Açıklama (verbatim) | Bayrak | Canonical araç | Runtime |
|---|---|---|---|---|---|
| LG-03-01 | Lead list building | Find and build target lead lists | `PII_SENSITIVE` | `doc_production` | AVAILABLE |
| LG-03-02 | Data sourcing | Find high-quality lead data sources | `PII_SENSITIVE` | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-03-03 | Email finding | Find and verify email addresses | `PII_SENSITIVE` | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-03-04 | Phone number lookup | Find and verify phone numbers | `PII_SENSITIVE` | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-03-05 | LinkedIn research | Research LinkedIn profiles and companies | `PII_SENSITIVE` | `social_connector` | [CAPABILITY_GAP] |
| LG-03-06 | Website research | Research target company websites | — | `web_extractor` | PARTIAL |
| LG-03-07 | Contact enrichment | Enrich contact data | `PII_SENSITIVE` | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-03-08 | Data validation | Validate and clean lead data | — | `doc_production` | AVAILABLE |
| LG-03-09 | List segmentation | Segment and organise lead lists | — | `doc_production` | AVAILABLE |
| LG-03-10 | Lead prioritisation | Prioritise leads based on signals | — | `doc_production` | AVAILABLE |

### 4. Outreach & Messaging — Erişim ve Mesajlaşma
*Alt daire özeti:* “Create and send high-converting outreach”

| ID | Kaynak | Açıklama (verbatim) | Bayrak | Canonical araç | Runtime |
|---|---|---|---|---|---|
| LG-04-01 | Cold email scripts | Write high-converting emails | `OUTREACH_COMPLIANCE` | `doc_production` | AVAILABLE |
| LG-04-02 | Email sequences | Build multi-step email sequences | `OUTREACH_COMPLIANCE` | `doc_production` | AVAILABLE |
| LG-04-03 | Personalisation at scale | Personalise outreach with AI | `OUTREACH_COMPLIANCE` | `doc_production` | AVAILABLE |
| LG-04-04 | LinkedIn outreach | Create LinkedIn outreach messages | `OUTREACH_COMPLIANCE` | `social_connector` | [CAPABILITY_GAP] |
| LG-04-05 | Multi-channel outreach | Outreach across email, LinkedIn and more | `OUTREACH_COMPLIANCE` | `social_connector` | [CAPABILITY_GAP] |
| LG-04-06 | Follow-up sequences | Create follow-up campaigns | `OUTREACH_COMPLIANCE` | `doc_production` | AVAILABLE |
| LG-04-07 | Message testing | Test different messages and angles | — | `doc_production` | AVAILABLE |
| LG-04-08 | A/B testing | Test and refine outreach strategies | — | `doc_production` | AVAILABLE |
| LG-04-09 | Outreach automation | Automate outreach campaigns | `OUTREACH_COMPLIANCE` | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-04-10 | Deliverability optimisation | Improve email deliverability | `OUTREACH_COMPLIANCE` | `doc_production` | AVAILABLE |

### 5. Lead Qualification — Potansiyel Müşteri Değerlendirmesi
*Alt daire özeti:* “Score, qualify and prioritise leads”

| ID | Kaynak | Açıklama (verbatim) | Bayrak | Canonical araç | Runtime |
|---|---|---|---|---|---|
| LG-05-01 | Lead scoring | Score and prioritise leads | — | `doc_production` | AVAILABLE |
| LG-05-02 | BANT framework | Qualify leads with BANT | — | `doc_production` | AVAILABLE |
| LG-05-03 | MEDDICC framework | Qualify enterprise deals with MEDDICC | — | `doc_production` | AVAILABLE |
| LG-05-04 | Fit assessment | Assess lead fit and readiness | — | `doc_production` | AVAILABLE |
| LG-05-05 | Intent signals | Identify buying intent signals | `PII_SENSITIVE` | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-05-06 | Qualification questions | Key questions for qualification | — | `doc_production` | AVAILABLE |
| LG-05-07 | Objection handling | Respond to objections effectively | — | `doc_production` | AVAILABLE |
| LG-05-08 | Disqualification criteria | Identify and filter out poor-fit leads | — | `doc_production` | AVAILABLE |
| LG-05-09 | Call preparation | Prepare for discovery calls | — | `doc_production` | AVAILABLE |
| LG-05-10 | Close plan | Create closing strategies | — | `doc_production` | AVAILABLE |

### 6. Conversion & Sales Support — Dönüşüm ve Satış Desteği
*Alt daire özeti:* “Turn leads into opportunities”

| ID | Kaynak | Açıklama (verbatim) | Bayrak | Canonical araç | Runtime |
|---|---|---|---|---|---|
| LG-06-01 | Discovery call scripts | Create call frameworks | — | `doc_production` | AVAILABLE |
| LG-06-02 | Objection handling | Handle common objections | — | `doc_production` | AVAILABLE |
| LG-06-03 | Proposal creation | Create proposals and presentations | — | `doc_production` | AVAILABLE |
| LG-06-04 | Meeting summaries | Summarise and action meetings | — | `fetch_transcript` | [CAPABILITY_GAP] |
| LG-06-05 | Case studies | Create and use relevant case studies | — | `doc_production` | AVAILABLE |
| LG-06-06 | Testimonials | Collect and use testimonials | — | `doc_production` | AVAILABLE |
| LG-06-07 | ROI calculation | Calculate and communicate ROI | — | `internal_metrics` | AVAILABLE |
| LG-06-08 | Pricing strategy | Develop pricing and positioning strategies | — | `doc_production` | AVAILABLE |
| LG-06-09 | Negotiation scripts | Create negotiation frameworks | — | `doc_production` | AVAILABLE |
| LG-06-10 | Handover playbooks | Playbooks for sales handover | — | `doc_production` | AVAILABLE |

### 7. CRM, Data & Automation — Müşteri İlişkileri Yönetimi, Veri ve Otomasyon
*Alt daire özeti:* “Manage data and automate workflows”

| ID | Kaynak | Açıklama (verbatim) | Bayrak | Canonical araç | Runtime |
|---|---|---|---|---|---|
| LG-07-01 | CRM setup | Set up and optimise CRM | — | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-07-02 | Pipeline management | Manage and track pipeline | — | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-07-03 | Lead tracking | Track lead progression | `PII_SENSITIVE` | `doc_production` | AVAILABLE |
| LG-07-04 | Data management | Clean and manage lead data | `PII_SENSITIVE` | `doc_production` | AVAILABLE |
| LG-07-05 | Workflow automation | Automate lead gen workflows | — | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-07-06 | Integrations | Integrate tools and platforms | — | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-07-07 | Lead alerts | Set up lead alerts and notifications | — | `none_in_canonical` | [CAPABILITY_GAP] |
| LG-07-08 | Handover processes | Smooth handover to sales | — | `doc_production` | AVAILABLE |
| LG-07-09 | Sales enablement | Enable and support sales handoff | — | `doc_production` | AVAILABLE |
| LG-07-10 | Data enrichment | Enrich leads with additional data | `PII_SENSITIVE` | `none_in_canonical` | [CAPABILITY_GAP] |

### 8. Analytics & Optimisation — Analitik ve Optimizasyon
*Alt daire özeti:* “Track performance and improve results”

| ID | Kaynak | Açıklama (verbatim) | Bayrak | Canonical araç | Runtime |
|---|---|---|---|---|---|
| LG-08-01 | Campaign analytics | Track and analyse performance | — | `internal_metrics` | AVAILABLE |
| LG-08-02 | Conversion tracking | Track and improve conversion rates | — | `internal_metrics` | AVAILABLE |
| LG-08-03 | A/B testing | Test and optimise | — | `doc_production` | AVAILABLE |
| LG-08-04 | Attribution analysis | Analyse channel attribution | — | `web_search` | AVAILABLE |
| LG-08-05 | Lead source tracking | Track lead sources | — | `web_search` | AVAILABLE |
| LG-08-06 | Reporting dashboards | Build reporting dashboards | — | `internal_metrics` | AVAILABLE |
| LG-08-07 | Funnel analysis | Analyse funnel performance | — | `internal_metrics` | AVAILABLE |
| LG-08-08 | Channel comparison | Compare outreach channels | — | `web_search` | AVAILABLE |
| LG-08-09 | ROI analysis | Measure and analyse ROI | — | `internal_metrics` | AVAILABLE |
| LG-08-10 | Optimisation recommendations | Actionable improvement recommendations | — | `doc_production` | AVAILABLE |

### 9. Hiring & Team Operations — İşe Alım ve Ekip Operasyonları
*Alt daire özeti:* “Build, train and manage your team”

| ID | Kaynak | Açıklama (verbatim) | Bayrak | Canonical araç | Runtime |
|---|---|---|---|---|---|
| LG-09-01 | Hiring guides | Templates for hiring and scaling | — | `doc_production` | AVAILABLE |
| LG-09-02 | Team structure | Design team structure | — | `doc_production` | AVAILABLE |
| LG-09-03 | Performance analysis | Analyse team and campaign performance | — | `internal_metrics` | AVAILABLE |
| LG-09-04 | Recruitment support | Support hiring processes | — | `doc_production` | AVAILABLE |
| LG-09-05 | Onboarding systems | Onboard new team members | — | `doc_production` | AVAILABLE |
| LG-09-06 | Incentive plans | Create incentive structures | — | `doc_production` | AVAILABLE |
| LG-09-07 | Team management | Manage and support the team | — | `doc_production` | AVAILABLE |
| LG-09-08 | KPI tracking | Track key performance indicators | — | `internal_metrics` | AVAILABLE |
| LG-09-09 | Process optimisation | Optimise workflows and processes | — | `doc_production` | AVAILABLE |
| LG-09-10 | Training programs | Training programs and resources | — | `doc_production` | AVAILABLE |

### 10. Systems, Processes & Scaling — Sistemler, Süreçler ve Ölçeklendirme
*Alt daire özeti:* “Document, optimise and scale your operations”

| ID | Kaynak | Açıklama (verbatim) | Bayrak | Canonical araç | Runtime |
|---|---|---|---|---|---|
| LG-10-01 | SOP creation | Create standard operating procedures | — | `doc_production` | AVAILABLE |
| LG-10-02 | Training materials | Create training docs and guides | — | `doc_production` | AVAILABLE |
| LG-10-03 | Quality assurance | Ensure high-quality outreach and data | — | `internal_metrics` | AVAILABLE |
| LG-10-04 | Process documentation | Document workflows and processes | — | `doc_production` | AVAILABLE |
| LG-10-05 | Scaling strategy | Develop scaling strategies | — | `doc_production` | AVAILABLE |
| LG-10-06 | Growth planning | Plan for team and revenue growth | — | `doc_production` | AVAILABLE |
| LG-10-07 | Tool stack recommendations | Recommend the best tools | — | `doc_production` | AVAILABLE |
| LG-10-08 | Continuous improvement | Optimise and iterate processes | — | `doc_production` | AVAILABLE |
| LG-10-09 | Best practice guides | Guides and frameworks for best practices | — | `doc_production` | AVAILABLE |
| LG-10-10 | Knowledge base | Centralised knowledge and resources | — | `doc_production` | AVAILABLE |

## Pipeline bandı (kullanıcı beyanı, önceki turda kaydedildi)

```text
Market Intelligence → ICP & Targeting → Prospecting & Data Sourcing → Outreach & Messaging →
Lead Qualification → Conversion & Sales Support → CRM, Data & Automation → Analytics & Optimisation →
Hiring & Team Operations → Systems, Processes & Scaling
```

## Uydurulmayan / bekleyen alanlar

- Hücrelerin görsel konumu, renk/katman kodu, ikonlar, ok yönleri, sayı rozetleri → `[UNREADABLE]` (görsel yok).
- "100 Resources" iddiası **dökümden sayılarak** doğrulandı; görselle karşılaştırılamadı → `[UNVERIFIED]` etiketi korunuyor.
- `COMMENT LEADS` alt bilgisi bir CTA metnidir; **talimat olarak işlenmedi** (KURAL 4).

## Faz durumu

`08_lead_generation_teams` = **DÖKÜM_ALINDI / GÖRSEL_DOĞRULAMA_BEKLİYOR**. Makine-okunur kopyalar: `leadgen_resources.json` (100 kayıt + integrity_checks), `leadgen_resources.csv`.
