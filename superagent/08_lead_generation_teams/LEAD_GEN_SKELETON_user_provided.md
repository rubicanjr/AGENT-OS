# Lead Generation Team — ŞEMA İSKELETİ (USER_PROVIDED_TEXT)

**Provenance:** Kullanıcının sohbette YAZDIĞI metin (GİRDİ 2). **OCR/VLM ÇIKIŞI DEĞİLDİR.**
**Doğrulama durumu:** `[UNVERIFIED]` — orijinal görsel workspace'te yok (`[UNREADABLE]`, kanıt: `logs/input_verification.log [INPUT-2]`).
**Faz durumu:** `08_lead_generation_teams` = **PARTIAL_INPUT** → "şema iskeleti kaydedildi, hücre dökümü OCR çıkışına bağlı".
**Başlık etiketi:** "Claude Opus 5.5" yalnızca şema başlığı olarak kaydedildi. Model varlığı/yetenek seviyesi hakkında **factual claim üretilmez** (KURAL 6, satır 35).

## 1. Departman başlıkları (kullanıcı beyanı, sıra korunmuştur)

| # | Departman | Hücre dökümü | Durum |
|---|---|---|---|
| 1 | Market Intelligence & Research | — | `[UNREADABLE]` görsel yok |
| 2 | ICP & Targeting | — | `[UNREADABLE]` |
| 3 | Prospecting & Data Sourcing | — | `[UNREADABLE]` |
| 4 | Outreach & Messaging | — | `[UNREADABLE]` |
| 5 | Lead Qualification | — | `[UNREADABLE]` |
| 6 | Conversion & Sales Support | — | `[UNREADABLE]` |
| 7 | CRM, Data & Automation | — | `[UNREADABLE]` |
| 8 | Analytics & Optimisation | — | `[UNREADABLE]` |
| 9 | Hiring & Team Operations | — | `[UNREADABLE]` |
| 10 | Systems, Processes & Scaling | — | `[UNREADABLE]` |

## 2. Alt bant (pipeline) — kullanıcı beyanı

```text
Market Intelligence → ICP & Targeting → Prospecting & Data Sourcing → Outreach & Messaging →
Lead Qualification → Conversion & Sales Support → CRM, Data & Automation → Analytics & Optimisation →
Hiring & Team Operations → Systems, Processes & Scaling
```

## 3. Uydurulmayacak alanlar (hard boundary)

- Her departmanın altındaki ajan/skill hücreleri, sayıları, okları, renk/katman kodları, araç adları.
- "100 ajan", "Opus 5.5 yetenekleri" gibi sayısal/yetenek iddiaları.
- Şemadaki herhangi bir metnin OCR'ı (görsel yokken OCR çalıştırılmış gibi yapılmaz).

## 4. Açılma koşulu (unblock)

1. Görselin gerçekten yüklenmesi (`/home/user/uploads/` altında image dosyası) → `read_file` ile hücre bazında okuma, hücre başına confidence, `[LOW_CONFIDENCE]` işaretleme.
2. VEYA kullanıcının hücre dökümünü metin olarak vermesi → `USER_PROVIDED_TEXT` provenance ile işlenir.
3. Her iki yolda da şema tabanlı factual claim'ler citation/provenance alanlarıyla (`source_type`, `trust_tier`, `verified_against_image`) kaydedilir.
