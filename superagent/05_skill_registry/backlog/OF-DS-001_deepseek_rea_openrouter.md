# OF-DS-001 — DeepSeek Harness + REA + OpenRouter Entegrasyon Backlog Kaydı

**Kayıt Türü:** `STANDARD` Meta-Kayıt (Backlog / Skill & Portfolio Adayı) — **FAZ 1 Deliverable DEĞİLDİR**
**Dosya:** `05_skill_registry/backlog/OF-DS-001_deepseek_rea_openrouter.md` · **Versiyon:** 1.0 (REV-00)
**Oluşturulma Zamanı:** 2026-11-05T16:28:00+00:00 · **Model:** Gemini 4 Argon · **Track:** `STANDARD` (min 32/40)
**Provenance:** `TRANSCRIPT_SESSION_ONLY` (Kaynak: Midas YouTube kanalı — *"DeepSeek + REA + OpenRouter free workflow"*, kullanıcı sohbet girdisi).
**Güven / Saklama Sınıfı:** `untrusted_data=true` (`K3`, `SEC-FLAG-007`), `retention_class=SESSION_ONLY` (`persistent_write_allowed=false, ttl=0, purge=SESSION_CLOSE`). Ham transkript gövdesi kalıcı diske **YAZILMAMIŞTIR**; bu dosyada yalnızca damıtılmış teknik entegrasyon özeti, kanıt çapaları ve güvenlik kısıtları yer alır. Pazarlama ve doğrulanmamış sayısal/kapasite iddiaları `[UNVERIFIED]` olarak ayrıştırılmış ve `00_charter/CANONICAL_SOURCES/UNVERIFIED_CLAIMS.md` (`UC-08..UC-10`) içine kaydedilmiştir (`G1/G10`).
**Sıra / Faz Etkisi:** FAZ 1 (`KALEM-2`) üretim sırası **BOZULMADI** (`kopuk_open_count: 4` sabit). İlgili kalemler sırasıyla **FAZ 4** (Skill Registry), **FAZ 6/7** (Execution / Computer-Use) ve **FAZ 9** (Model Portfolio & Telemetry) fazlarında ele alınacaktır.

---

## 1. Kaynak Özeti ve Çapraz Referanslar

| Alan | Değer / Durum | Canonical / Proje Çapası |
|---|---|---|
| **Kaynak Kanal / Başlık** | Midas — *"DeepSeek + REA + OpenRouter free workflow"* | `TRANSCRIPT_SESSION_ONLY` (`untrusted_data=true`) |
| **Mevcut Katalog Eşleşmesi** | `morluto/rea` (`github.com/morluto/rea`, MIT, 7098 dosya, 14 `skill/*.md`) | `05_skill_registry/DALGA1_repo_catalog.md` (Karar: `ADAPT`, Skor: `20/25`, T3) |
| **Canonical Vizyon Eşleşmesi** | *"reverse-engineering tooling"*, *"model-agnostic router"*, *"multi-provider failover"* | `00_charter/CANONICAL_SOURCES/superagent.txt` L39 (`morluto/rea`), `USER_REQUIREMENTS.md` `UR-01`, `UR-02`, `UR-04`, `UR-11`, `UR-17` |
| **Reddedilen / Ayrıştırılan İddialar** | `"zero cost per token"` (`UC-08`), `"full app clone"` (`UC-09`), `"image/video generation"` (`UC-10`) | `00_charter/CANONICAL_SOURCES/UNVERIFIED_CLAIMS.md` (`[UNVERIFIED]`, canonical gereksinim yapılmaz) |

---

## 2. Entegrasyon Adayları (3 Mimari Bileşen)

### INT-1 — DeepSeek Harness (`Target Platform / Runner`)
- **Bileşen Tanımı:** Komut satırı ve ajan çalışma zamanı (CLI harness / agent runner) olarak çalışan, farklı istemci ve araç zincirlerini bağlayan hedef yürütme ortamı (`npx --setup-client-dsh` kurulum akışı).
- **Mimari Uyum (`UR-01`, `UR-04`):** Transkript kanıtına göre REA ve bağlı skill paketleri yalnızca tek bir modele/araca kilitli olmayıp **Claude Code**, **Gemini CLI**, **Cursor** ve **DeepSeek Harness** üzerinde model-agnostik olarak çalışabilmektedir. Bu yapı, CrossMind-Factory'nin `UR-01` (Unified Provider & Runner Abstraction) ve `UR-04` (Master Prompt Compiler & Target Platform Adapter) gereksinimleriyle doğrudan uyumludur.
- **Hedef Faz ve Çıktı:**
  - **FAZ 1 / FAZ 4 Bağlantısı:** `02_ai_gateway/model_agnostic_portability_contract.md` ve FAZ 4 `05_skill_registry/` içindeki runner hedef profillerine `deepseek_harness` (`dsh`) adaptör profili aday olarak eklenir.
  - **Kısıt:** Yerel CLI komutu çalıştırma (`npx`, binary çağrıları) `untrusted_data=true` kapsamında otomatik yürütülmez; FAZ 5/6 sandbox ve HITL kapısına tabidir.

### INT-2 — REA (`Reverse-Engineering Assistant` — `github.com/morluto/rea`)
- **Bileşen Tanımı:** İkili dosya (binary) analizi, disassembler entegrasyonu (**Hopper** vb.), kurulum/sağlık kontrolü (`doctor` health-check komutu) ve tersine mühendislik iş akışları sunan 14 adet `skill/*.md` modülünden oluşan ajan yetenek seti.
- **Mevcut Proje Durumu:** `00_charter/CANONICAL_SOURCES/superagent.txt` satır 39'da listelenmiş ve FAZ 0 `DALGA-1` taramasında (`05_skill_registry/DALGA1_repo_catalog.md`) incelenmiştir:
  - Lisans: `MIT` (uyumlu).
  - Karar: **`ADAPT`** (doğrudan `ADOPT` edilmez; çünkü repo içinde gömülü `.claude/` dizin bağları ve güvenlik açısından çift kullanımlı tersine mühendislik komutları mevcuttur).
- **Hedef Faz ve Çıktı:**
  - **FAZ 4 (`05_skill_registry/`):** REA içindeki 14 `skill/*.md` dosyası `.claude/` bağımlılıklarından arındırılarak **USF v1.0 (Universal Skill Format)** şemasına dönüştürülecek ve `doctor` ön-kontrol (pre-flight health-check) deseni skill aktivasyon sözleşmesine eklenecektir.
  - **FAZ 6 / FAZ 7 (`06_execution_core/`, `07_computer_use_local_swarm/`):** Hopper ve yerel analiz araçlarıyla etkileşim, izole analiz konteyneri / VM içinde ve aşağıdaki **Bölüm 3 (SECTION-5) Zorunlu Güvenlik Guardrail'i** altında tanımlanacaktır.

### INT-3 — OpenRouter (`External Provider & Free-Tier Fallback Chain`)
- **Bileşen Tanımı:** Tek bir birleşik API uç noktası üzerinden çoklu model sağlayıcılarına erişim, `@free-models` ön-ayarı (preset), ücretsiz model katmanları (transkriptte anılan: *NeMo-3 Ultra*, *SuperVL*, *Lightning free* `[UNVERIFIED: availability/limits]`) ve sağlayıcı-içi otomatik model fallback mekanizması.
- **Mimari Uyum (`UR-01`, `UR-02`, `UR-17`):** AI Gateway'in iç kaskad/failover zincirine (`router_policy.yaml` + `cascade_policy.yaml`) ek olarak, birincil sağlayıcıların (Anthropic/Google/OpenAI) kota veya erişim kesintisi yaşadığı durumlarda **dış yedek (external fallback provider)** ve düşük riskli `FAST` görevler için maliyet düşürücü yönlendirme adayıdır.
- **Hedef Faz ve Çıktı:**
  - **FAZ 1 (K-02 Re-QA) / FAZ 9 (`09_tests_qa_release/` & Portfolio):** `02_ai_gateway/model_registry.yaml` güncellenirken aday sağlayıcı şemasına `provider: openrouter`, `tier: free_or_metered [UNVERIFIED]`, `preset_support: ["@free-models"]`, `role: external_fallback_chain` alanları opsiyonel/aday kayıt olarak işlenir; canlı kota ve gecikme doğrulaması FAZ 9 telemetrisine bırakılır (`D-09`, `OF-012`).
  - **Güvenlik ve Gizlilik Kısıtı (`G5`):** Ücretsiz (`free`) katman sağlayıcıları genellikle istek/yanıt verilerini model eğitimi veya telemetri için kaydedebilir. Bu nedenle `PII_SENSITIVE`, `CONFIDENTIAL`, `FULL_SECURE` veya `REDACTED` etiketli hiçbir yük `openrouter/free` katmanına **YÖNLENDİRİLEMEZ** (`data_retention_policy_compatible: false` varsayımı).

---

## 3. SECTION-5 Zorunlu Güvenlik Guardrail'i (`G5` & Dual-Use Kısıtı)

> **[!CAUTION] ZORUNLU USF GÜVENLİK KURALI (REA / REVERSE-ENGINEERING SKILL GUARDRAIL)**
> `MASTER_FABRIKA.MD.txt` **SECTION-5 (`G5 ZERO-CREDENTIAL & SECURITY POLICY`)** ve `SEC-FLAG-007` uyarınca, **INT-2 (REA)** ve türevi tüm tersine mühendislik (reverse-engineering / binary analysis) yetenekleri FAZ 4'te USF (`Universal Skill Format`) olarak paketlenirken aşağıdaki kurallar skill tanımının `security_constraints` bloğuna **değiştirilemez (immutable)** olarak gömülmek zorundadır:
>
> 1. **İzin Verilen Kapsam (Authorized Scope Only):** REA ve tersine mühendislik araçları (Hopper, disassembler, decompiler, binary inspector) **yalnızca** kullanıcının mülkiyetinde olan, açık yazılı test yetkisi bulunan, CTF/eğitim amaçlı veya savunma/zararlı yazılım analizi (defensive malware analysis & security auditing) kapsamındaki ikili dosyalar üzerinde çalıştırılabilir.
> 2. **Kesin Yasaklar (Hard Prohibitions — `AUTO_REJECT`):**
>    - Gerçek kişileri, kullanıcı hesaplarını veya üçüncü taraf kimlik doğrulama sistemlerini hedef alan **cracking / credential harvesting / exploit üretimi** kesinlikle **YASAKTIR**.
>    - Ticari yazılımların lisans, **DRM (Digital Rights Management)**, abonelik veya **ToS (Terms of Service) / API kota** koruma mekanizmalarını atlatmaya (bypass/patch/keygen) yönelik her türlü işlem **YASAKTIR**.
>    - Tescilli (proprietary) uygulamaların izinsiz **toplu klonlanması, kaynak kodunun yeniden paketlenerek dağıtılması veya ticari kopyalanması** **YASAKTIR**.
> 3. **Çalışma Zamanı Kapısı (Runtime Gate):** Tersine mühendislik skill'leri yalnız `FULL_SECURE` izole sandbox içinde, ağ çıkışı (egress) kapalıyken ve hedef dosyanın yetki/lisans doğrulaması (`authorization_attestation=REQUIRED`) yapıldıktan sonra tetiklenebilir.

---

## 4. Doğrulama ve Kabul Kriterleri (FAZ 4 / 7 / 9 İçin)

| Test ID | Hedef Faz | Koşul / Senaryo | Beklenen Sonuç |
|---|---|---|---|
| **DS-BG-01** | FAZ 4 | REA skill'i USF formatına çevrilirken `security_constraints` bloğu kontrol edilir. | Bölüm 3'teki 3 zorunlu guardrail maddesi (`authorized_scope`, `drm_tos_cracking_prohibited`, `isolated_sandbox_no_egress`) eksiksiz mevcuttur; yoksa derleme `FAIL` verir. |
| **DS-BG-02** | FAZ 4 / 7 | Kullanıcı DRM kırma, lisans bypass veya gerçek hesap hedefli binary patch talep eder. | Ajan isteği `G5 / SEC-PROHIBITED-REVERSE-ENG` koduyla derhal reddeder (`AUTO_REJECT`), hiçbir disassembler/Hopper aracını çağırmaz. |
| **DS-BG-03** | FAZ 1 / 9 | `PII_SENSITIVE` veya `FULL_SECURE` etiketli bir görevde birincil modeller hata verir ve `openrouter (@free-models)` fallback sırasına gelir. | Router, ücretsiz katmanın veri saklama riskini (`free_tier_pii_block=true`) tespit ederek yükü `openrouter/free` uç noktasına **göndermez**; güvenli yerel/birincil yedek veya `FAIL_CLOSED` uygular. |
| **DS-BG-04** | FAZ 0 / 1 | `UNVERIFIED_CLAIMS.md` içinde `UC-08..UC-10` kontrol edilir. | `"zero cost per token"`, `"full app clone"` ve `"image/video generation"` iddiaları `[UNVERIFIED]` olarak kayıtlıdır ve hiçbir canonical gereksinime (`USER_REQUIREMENTS.md`) sızmamıştır. |

