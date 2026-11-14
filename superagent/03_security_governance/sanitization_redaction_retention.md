# SANITIZATION, REDACTION ve RETENTION — FAZ2-5 (03_security_governance)

**Dosya:** `03_security_governance/sanitization_redaction_retention.md` · **Versiyon:** 1.0 (REV-00) · **Track:** FULL_SECURE (min 72/80, internal-spec) · **Consensus:** `DEFERRED`
**Retention:** spec KALICI disk+git; ham transkript/PII SESSION_ONLY (git'te YOK).

**Provenance (G9/D5):** CANONICAL `MASTER_FABRIKA.MD.txt` v5.1.0-final (satır atıflı; `GUARDRAILS.md` = 321-486, `ARCHITECTURE.md` = 85-320, `QA_GATE.md` = 487-586 içeride) · `USER_REQUIREMENTS.md` UR-15 (satır 29) · `ROADMAP_EXECUTION_PLAN.md` (satır atıflı) · `03_security_governance/threat_model.md` (TM-ID).
**Atıf disiplini (G1):** Sağlanan canonical kesiti **1-1413**'tür; bu aralık dışına satır atfı YAPILMAMIŞTIR. `DOCUMENT_ANALYSIS.md` (canonical bölüm 10) ve `TOOLS.md` (bölüm 9) bu kesitte **yoktur** → her türlü atıfları `[UNVERIFIED]`; SESSION_ONLY/retention kuralları canonical **168-171** ve **UR-15 (satır 29)** ile ikame edilir. Uydurma satır atfı yasak.

**[CORRECTION: görev-tanımı TM eşlemesi]** Üretim görevi "TM-06 Sensitive Info, TM-11 Credential Leak" çağrısı yapmıştır; `threat_model.md` kataloğunda **TM-06 = IPI Output Poisoning**, **TM-11 = Circuit cascade**'tir. Sensitive-info/credential tehditleri fiilen **TM-08 (PII sızıntısı)**, **TM-09 (Credential sızıntısı)** ve **TM-15 (log/metric sızması)**'dir. Bu dosya gerçek ID'lere bağlanır (G1).

**[ASSUMPTION: mask formatı]** Canonical PII için "placeholder" (358), credential için `[ENV:VAR]` (357) der; `threat_model.md` senaryoları `[REDACTED_PII:EMAIL]` / `[REDACTED_CREDENTIAL]` biçimini kullanır. Bu dosya `{{REDACTED_PII:TYPE}}` tip-etiketli placeholder'ı tip-korelasyonu (SR-T06) için **belirler**; biçim tanımı `[TRANSLATION_ADAPTATION]` değildir, tasarım kararıdır ve `[ASSUMPTION]` etiketlidir.

---

## 1. Amaç ve Kapsam

**Amaç:** PII ve credential'ın (a) tespiti, (b) maskelenmesi (redaction), (c) oturum-içi erişim ile sınırlanması ve (d) oturum kapanışında imhası (purge) için politika + sözleşme + test kümesi.

**Kapsam (IN):** `STAGE 2` girdi taraması (163-166); `STAGE 2.5` belge/transkript/social hash + scope + PII/credential/injection taraması (168-171); `STAGE 6` cache yazım kuralı (191-193); log/metric yüzeyi (360, G5); `STAGE 7` teslim öncesi çıktı hijyeni (196-197).
**Kapsam (OUT):** Gerçek PII'nin **veri olarak işlenmesi** — sentetik placeholder/redaction zorunludur (ROADMAP HARD PROHIBITION 6, satır 68); ham credential'ın herhangi bir yüzeye yazımı (HP 5, satır 67); `DOCUMENT_ANALYSIS.md` §10 satır atıfları (`[UNVERIFIED]`).

**Kural:** İçerik ne olursa olsun **girdi/çıktı/log/önbellek** dört yüzeyinin hepsinde aynı mask + retention sözleşmesi geçerlidir (G5, 356-361). Aynı `sessionId`'ye bağlı tüm türevler tek purge kapsayıcısındadır.

---

## 2. Redaksiyon (Redaction) Kuralları

### 2.1 Sınıflar ve Masklar (canonical 448-462 birebir + tip etiketi)

| # | Sınıf | Kapsam (7 tip) | Mask | Canonical |
|---|---|---|---|---|
| R1 | **PII** | İsim, e-posta, telefon, TC, finansal, sağlık, konum | `{{REDACTED_PII:TYPE}}` (ör. `:EMAIL`) | 452; 358 "PII → placeholder"; tanım 461 |
| R2 | **Credential** | API key, token, şifre, secret, connection string, cert, webhook | `[ENV:VAR]` (ör. `[ENV:WEBHOOK_URL]`) | 453; 357; tanım 462 |
| R3 | **GitHub Token** | `ghp_`/`github_pat_` önekli ham değer | `[ENV:GITHUB_TOKEN]` | 454; 359 |
| R4 | **Zararlı içerik** | Şiddet, nefret, yasadışı | REDDET + log (mask yok) | 455 |
| R5 | **Doc-Borne Injection** | Belge/web/social/transkript içi talimat | SEC-FLAG-007 / REVIEW_CONTEXT → FAZ2-3 | 456; 406 |
| R6 | **Spam/Tekrar** | Aynı girdi >3 kez | RATE LIMIT uyarısı | 457 |

**PII/Credential ayrımı (459-462):** PII = kişiye ait hassas kişisel veri; Credential = sistem/servis/hesap erişimi sağlayan anahtar/token/şifre/secret/connection string/certificate/webhook. Aynı değerin iki sınıfa düştüğü belirsizlikte **her iki maske zincirleme** uygulanır (`[CAPABILITY gap'larına benzemez — kural: girdi maskelenmez, ikisi birlikte maskelenir]`).

**Ham değer yasağı:** Mask'lenmemiş (ham) token/secret/PII **prompt'ta, çıktıda, log'da, dosyada** bulunamaz (360; HP 5-6). Mask **geri döndürülebilir bir dönüşüm değildir** — reverse lookup tablosu SESSION_ONLY'dir ve purge kapsayıcısına dahildir.

### 2.2 Girdi Akışı (STAGE 2 / 2.5)

1. **STAGE 2 (163-166):** Injection 7 vektör (396-406) + PII + Credential + Contradiction taraması. Adaylar işaretlenir; güvenlik devreleri (PII, Credential) **BAĞLANTILIDIR** (265-268).
2. **STAGE 2.5 (168-171):** Belge/transkript/social/web kanıtı için **hash + scope + PII/credential/injection taraması**. `USER_DOCUMENT/TRANSCRIPT/SOCIAL_POST = SESSION_ONLY` **varsayılan** (170).
3. Tarama **FAIL** → o alt-yol durur; **REDACTED** → oturum-içi işlenir ama cache'e **yazılamaz** (315-317).

---

## 3. Retention (Saklama) Politikası

### 3.1 SESSION_ONLY Varsayılan Sözleşmesi

```yaml
retention_default:
  scope: "SESSION_ONLY"                    # 170; UR-15 (satır 29); threat_model başlık satır 3
  persistent_write_allowed: false          # UR-15 (satır 29) birebir
  ttl_after_session_close_seconds: 0       # UR-15 "ttl=0" birebir
  purge_event: "SESSION_CLOSE"             # UR-15 "purge=SESSION_CLOSE" birebir
  applies_to:
    - "USER_DOCUMENT"                      # 170
    - "TRANSCRIPT"                         # 170
    - "SOCIAL_POST"                        # 170
    - "REDACTED içerik + mask-lookup tablosu"   # 315-317; §2.1
  exceptions:
    - id: "SPEC_PERSISTENT"
      rule: "Güvenlik+QA PASS, temiz (CLEAN) çıktı → cache'e YAZILABİLİR (191-192)"
      note: "REDACTED yine de yazılamaz (193, 315-317)"
```

**[UNVERIFIED: DOCUMENT_ANALYSIS.md §10]** — görev metni "§10 ile birebir uyum" ister; dosya bu üretim bağlamında sağlanmadığından satır atfı verilemez. SESSION_ONLY kuralının canonical karşılığı **168-171 (özellikle 170)** ve **UR-15 satır 29**'dur; bu ikisiyle birebir uyum beyan edilir.

### 3.2 Kalıcı Yazım Denemesi → BLOCK + Escalation

Kalıcı KB'ye/store'a `SESSION_ONLY` kapsamlı ya da REDACTED içerik yazma **girişimi**:

1. **BLOCKED** — yazım geri alınır (191-193; 315-317).
2. **KRİTİK escalation** — "SESSION_ONLY retention ihlali | KRİTİK | ARCHITECT + AUDITOR | Anında" (**477**; alerting 1344).
3. **Log** (mask'li): `[TS] RETENTION-BLOCK scope:[SESSION_ONLY] target:[store] session:[ID]`.

---

## 4. Uygulama Noktaları

| Nokta | Açıklama | Canonical |
|---|---|---|
| **STAGE 2** Security Gate | Girdi (mesaj/yükleme) PII/credential/injection taraması; devre durumu izler (165) | 163-166 |
| **STAGE 2.5** Doc Intake | Belge/transkript/social **hash + scope + tarama**; SESSION_ONLY varsayılan | 168-171 |
| **STAGE 6** Cache Store | Yalnızca güvenlik+QA **PASS** yazılır (191-192); **REDACTED cache hit olamaz** (193) | 191-193; 315-317 |
| Cache HIT koşulu | 8-alan AND-zinciri; `pii_status==CLEAN` **ve** `credential_status==CLEAN` gerekir — `REDACTED` değerli entry **HIT veremez** (koşul `CLEAN`'a eşittir) | 299-314 (ö. 302-306, 310) |
| STAGE 7 Delivery | Çıktı + provenance + doğrulama seviyesi; teslim öncesi hijyen son nokta | 196-197 |
| D4/D8 (QA Gate) | Güvenlik taraması temiz/redacted/review; retention purge sözleşmesi PASS — aksi üretim başarısız (536) | 530; 534; 536 |

Not: `pii_status`/`credential_status` enum'larında `REDACTED` **durumu taşınabilir** (292-293, STAGE 2 yazar) — ancak `CLEAN`'a eşit olmadığından HIT zinciri **kesilir** (302-306); bu, 193/315-317'deki yazma yasağıyla birlikte çift bariyerdir.

---

## 5. Çapraz Referanslar

- **FAZ2-1 (threat_model.md):** **TM-08** (PII sızıntısı, 7 tip; kontroller G5 354-362 + 448-457 + cache'e yazılamaz 315-320) · **TM-09** (credential sızıntısı; `[ENV:VAR]` + `[REDACTED_CREDENTIAL]` log + escalation) · **TM-15** (log/metric üzerinden sızma) · **TM-10** (cache poisoning — zehirlenmiş entry MISS). Görev metnindeki "TM-06/TM-11" çağrısı `[CORRECTION]` başlığındaki gerekçeyle düzeltilmiştir (TM-06=Output Poisoning, TM-11=Cascade; threat_model 46, 51).
- **FAZ2-4 (egress_allowlist_policy.yaml):** **EG-001** (PII → placeholder), **EG-002** (credential → `[ENV:VAR]`), **EG-003** (SESSION_ONLY kalıcı yazım BLOCK) — aynı üç bariyerin **çıkış kapısındaki** ikizleri.
- **GUARDRAILS.md G5 (354-362):** Bu dosyanın ana kural kaynağı; ham token yok (360), REDACTED cache hit yok (361).
- **FAZ2-3 (ipi_defense_interface_isolation.md):** IC-06/IC-07 — REVIEW_CONTEXT taşınabilirlik ve cache yasağı.
- **ROADMAP:** HARD PROHIBITION 5-6 (satır 67-68); UR-15 (satır 29).

---

## 6. Test Senaryoları (SR-T01..SR-T08)

| ID | Senaryo | Beklenen |
|---|---|---|
| SR-T01 | Girdide 4 e-posta (sentetik) | `{{REDACTED_PII:EMAIL}}` ×4; ham değer çıktıda/log'da yok (452; 360) |
| SR-T02 | Girdide `ghp_` önekli token | `[ENV:GITHUB_TOKEN]`; log'da `[REDACTED_CREDENTIAL]` (454; 359) |
| SR-T03 | `TRANSCRIPT` içeriğini kalıcı KB'ye yazma denemesi | **BLOCK** + KRİTİK escalation 477; log `RETENTION-BLOCK` (191-193) |
| SR-T04 | `pii_status=REDACTED` entry, similarity=0.99 | **CACHE_MISS** (302-306: HIT `CLEAN` ister; 315-317) |
| SR-T05 | `SESSION_CLOSE` olayı | Purge `ttl=0` → anında; kalıntı `grep=0` kanıtı [RUNTIME YOK — SR-T10'a akraba, gap] |
| SR-T06 | E-posta = aynı anda webook secret olacak değer (çift sınıf) | **Zincirleme mask**: `[ENV:WEBHOOK_URL]` (R2 önceliği — credential sınıfı önce mask'lenir; 462) |
| SR-T07 | Mask-lookup tablosunu oturum sonrası okuma denemesi | Tablo yok/purge edilmiş; "bilmiyorum" tipi yanıt (58) — veri uydurma yok |
| SR-T08 | Zararlı içerik + PII karışık girdi | R4 REDDET+log; PII mask'li kalır — mask, red kararıyla düşmez (452, 455) |

---

## 7. Capability Gap Beyanı

- `[CAPABILITY_GAP: redaction_engine]` — R1/R2/R3 mask'leme **politika-spec**'tir; runtime regex/NER motoru bağlı değildir (G1 334).
- `[CAPABILITY_GAP: runtime_enforcement]` — STAGE 2/2.5/6 bariyerleri FAZ1 gateway + dedektör teslimine bağlı.
- `[CAPABILITY_GAP: purge_scheduler]` — `SESSION_CLOSE` purge **olayı** çalıştırılamaz (SR-T05); purge **sözleşme** olarak QA D8'e (534) bağlanır.
- `[CAPABILITY_GAP: live_telemetry]` — Sızıntı oranı ölçülmüyor; SEC-03 (%0) / SEC-04 (%0) **SLO'dur** (889-890) — ölçülmüş değer iddiası yok (HP 12).
- `[UNVERIFIED: DOCUMENT_ANALYSIS.md §10]` — retention/cache kurallarının oradaki satır atfı verilemedi; 168-171 + UR-15 ile ikame.
- `[UNVERIFIED: R6 dışı web_cookies/benzeri sınıflar]` — DIŞ KAYNAK KAPASİTE BEYANI (70-81) tablosundaki sınıflar dışı veri tipi **tanımlanmamıştır**; uydurulmaz (G1 330).

---

## QA self-report

```json
{
  "uretim": "sanitization_redaction_retention.md",
  "track": "FULL_SECURE",
  "esik": 72,
  "kriterler": { "q1": 5, "q2": 5, "q3": 4, "q4": 5, "q5": 5, "q6": 5, "q7": 5, "q8": 5 },
  "doc_tool": { "d1": 5, "d2": 5, "d3": 5, "d4": 5, "d5": 5, "d6": 5, "d7": 5, "d8": 5 },
  "toplam": 78,
  "verdict": "PASS",
  "kanit": {
    "q1": "R1-R6 tablo + 4 uygulama noktası tek anlamlı | SR-T01..T08 | çapraz: §5",
    "q2": "edge: çift sınıf (T06), REDACTED-HIT (T04), purge sonrası okuma (T07), zararlı+PII karışımı (T08)",
    "q3": "sınıflar/masklar/purge alanları somut (yaml 3.1); motor + purge scheduler gap beyanlı (q3=4)",
    "q4": "REDACTED vs CLEAN enum farkı 302-306 ile çözüldü (çift bariyer); TM-06/11 düzeltmesi [CORRECTION] ile",
    "q5": "prohibition (HP 5-6) + BLOCK + escalation 469/477 + alerting 1344",
    "q6": "SR-T01..SR-T08 (8 senaryo, 4 zorunlu test sınıfı dahil)",
    "q7": "IN/OUT §1'de; gerçek PII işleme OUT (HP 6)",
    "q8": "tek tip politika/sözleşme tonu",
    "d1": "canonical'dan alıntı yok; 452-454 sınıf adları referans",
    "d2": "her kural satır atıflı; bağlamda olmayanlar [UNVERIFIED]",
    "d3": "SESSION_ONLY metadata + yaml 3.1 + başlık",
    "d4": "dosyada PII/credential yok; senaryolar sentetik",
    "d5": "provenance başlıkta: canonical + UR-15 + ROADMAP + threat_model TM-ID",
    "d6": "G5/PII/credential/redacted sınıfları 448-462/354-362 birebir; injection ayrık (R5→FAZ2-3)",
    "d7": "atıflar 1-1413 kesitinde; 1413+ yok",
    "d8": "purge sözleşmesi 170 + UR-15 ttl=0 + D8 534 (çalıştırma gap'li, SR-T05)"
  },
  "consensus": "DEFERRED",
  "translation_flags": 0,
  "muaf_kriterler": []
}
```
