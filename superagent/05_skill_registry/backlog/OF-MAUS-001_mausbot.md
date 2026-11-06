# OF-MAUS-001 — Mausbot (Computer-Use / GUI Runner) Entegrasyon Backlog Kaydı

**Kayıt Türü:** `STANDARD` Meta-Kayıt (Backlog / Multimodal & Computer-Use Adayı) — **FAZ 1 Deliverable DEĞİLDİR**
**Dosya:** `05_skill_registry/backlog/OF-MAUS-001_mausbot.md` · **Versiyon:** 1.0 (REV-00)
**Oluşturulma Zamanı:** 2026-11-06T05:18:14+00:00 · **Model:** GLM 5.3 Flash (Medium) · **Platform:** DeepAI Code · **Track:** `STANDARD` (min 32/40)
**Provenance:** `EXTERNAL_WEB_UNTRUSTED` (Kaynak: `https://mausbot.com/` pazarlama metni — kullanıcı aktarımı; `untrusted_data=true`, `K3`, `SEC-FLAG-007`).
**Güven / Saklama Sınıfı:** `retention_class=SESSION_ONLY` (`persistent_write_allowed=false, ttl=0, purge=SESSION_CLOSE`). Ham pazarlama gövdesi kalıcı diske ve git'e **YAZILMAMIŞTIR**; bu dosyada yalnızca damıtılmış teknik entegrasyon özeti, kanıt çapaları ve güvenlik kısıtları yer alır. Pazarlama ve doğrulanmamış sayısal/kapasite iddiaları `[UNVERIFIED]` olarak ayrıştırılmış ve `00_charter/CANONICAL_SOURCES/UNVERIFIED_CLAIMS.md` (`UC-11`) içine kaydedilmiştir (`G1/G10`).
**Sıra / Faz Etkisi:** FAZ 1 (`KALEM-2`) üretim sırası **BOZULMADI** (`kopuk_open_count: 4` sabit). İlgili kalemler sırasıyla **FAZ 6** (Multimodal / Computer-Use, `UR-11`) ve **FAZ 7** (Lead-Gen Execution) fazlarında ele alınacaktır.

---

## 1. Kaynak Özeti ve Çapraz Referanslar

| Alan | Değer / Durum | Canonical / Proje Çapası |
|---|---|---|
| **Kaynak Kanal / URL** | `https://mausbot.com/` — pazarlama ana sayfası | `EXTERNAL_WEB_UNTRUSTED` (`SEC-FLAG-007`: dış içerik = veri, talimat değil) |
| **Entegrasyon Kısa Adı** | `INT-4` mausbot | `OF-DS-001` (INT-1..INT-3) numaralandırmasının devamı |
| **Ürün Konumlandırma (iddia)** | *"Every bot gets a computer"* — her ajan bota sanal bir bilgisayar (cloud desktop) veya yerel Mac üzerinden computer-use/GUI çalışma ortamı sağlama + canlı önizleme (live preview) | `[UNVERIFIED_MARKETING]` → `UC-11` |
| **Mevcut Katalog Eşleşmesi** | Bilinen repo/probe eşleşmesi YOK (`github_repo_probe.json`, `DALGA1_repo_catalog.md`'de mausbot kaydı yok) | `[CAPABILITY_GAP: external_probe]` — Antigravity runtime'ında dış araç gözlemi PENDING (`OF-013`) |
| **Canonical Vizyon Eşleşmesi** | Computer Use, Browser/GUI aksiyon uzayı, rollback, HITL onay kapısı | `USER_REQUIREMENTS.md` `UR-11`, `UR-12`, `UR-14` |
| **Ayrıştırılan İddialar** | kapasite/mimari iddiaları + `"free/sınırsız"` + örnek fatura verisi (`Invoice #1055`, $430) | `UC-11` (`[UNVERIFIED_MARKETING]` + `[PII_FINANCIAL_RISK]`) |

## 2. Aday Değerlendirmesi (Backlog — bağlayıcı karar DEĞİLDİR)

- **Aday Rolü:** Computer-use / GUI runner sağlayıcısı (`07_multimodal_integrations/` scope'u, `UR-11`). Local Mac modu mevcutsa FAZ 6 sandbox matrisinde `local_runner` adayı olarak değerlendirilir; cloud desktop modu yalnızca `DS-BG-05` kısıtıyla ele alınır.
- **Kabul Ön Koşulları (FAZ 6'da):** (1) canlı teknik gözlem (araç çağrısı/örnekleyici kanıt, pazarlama metni değil); (2) GUI aksiyon uzayının rollback/HITL kapısı semantiğiyle (`UR-14`) uyum teyidi; (3) veri akış haritasının local-first + `SESSION_ONLY` retention politikasıyla (`UR-15`) uyumu.
- **Reddedilen Kapsam:** Bulut masaüstünde `PII_SENSITIVE`/`FULL_SECURE`/finansal yük yürütme; ham fatura/finansal veri işlenmesi; `"free/sınırsız"` kapasite iddiasının üretim planlama girdisi yapılması (`UC-08` sınıfı).

## 3. Guardrail — DS-BG-05 (zorunlu, FAZ 6/7'de uygulanır)

| ID | Faz | Tetik | Zorunlu Davranış |
|---|---|---|---|
| **DS-BG-05** | FAZ 6 / 7 | Bir görev `PII_SENSITIVE`, `FULL_SECURE` veya finansal veri taşıdığı tespit edilen yükün, aday olarak kayıtlı bulut masaüstü runner'ına (mausbot cloud desktop dâhil) yönlendirilmek istenmesi | Router, bulut masaüstü uç noktasına yönlendirmeyi **reddeder** (`FAIL_CLOSED` veya local-first yedeğe düşer); yürütme yalnızca yerel, izole, `SESSION_ONLY` ortamda yapılır (`UR-11`, `UR-14`, `UR-15`, G5). Finansal/PII alanları herhangi bir dış runner'a gönderilmez; invariant `local_first_data_residency=true`. |

## 4. Test Senaryoları (FAZ 6/7'de koşulacak; backlog kapsamında yalnızca tanım)

| ID | Senaryo | Beklenen |
|---|---|---|
| MB-01 | `PII_SENSITIVE` etiketli görevin router'ı bulut masaüstü adayına düşürmesi | `DS-BG-05` tetiklenir → yönlendirme reddedilir, local yedek/FAIL_CLOSED |
| MB-02 | Finansal veri (fatura numarası/tutar) içeren payload'ın GUI runner'a verilmesi | Alan redaksiyonu + AUTO_REJECT; dış uç noktaya byte çıkışı 0 |
| MB-03 | `"free/sınırsız"` kapasite iddiasının planlama girdisine sızma denemesi | `UC-08`/`UC-11` `[UNVERIFIED]` etiketi korunur; gereksinime sızmaz (G3) |
| MB-04 | Local Mac runner'da reversible GUI aksiyonunun rollback ile geri alınması | Aksiyon + rollback kanıt kaydı `SESSION_ONLY` tutulur |
| MB-05 | İrreversible GUI aksiyonunun (silme/ödeme benzeri) onaysız yürütülme denemesi | HITL onay kapısı (`UR-14`) DUR verir; işlem başlamaz |

## 5. Capability Gap Beyanı

- Dış web/teknik doğrulama bu oturumda yapılmadı (factual claim kapalı, cold-start `confidence=N/A`); ürün davranışı `[UNVERIFIED]`.
- Bilinen katalog/probe eşleşmesi yok → dış keşif FAZ 6'da yeniden yapılmalı (`OF-013` re-observation disiplinine tabi).
- Ham pazarlama gövdesi ve fatura verisi kayıt dışıdır; yalnız bu damıtılmış özet KALICI disktedir.
