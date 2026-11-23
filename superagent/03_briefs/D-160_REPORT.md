# D-160 REPORT — SKILLS_AUDIT_FIX (ONAY: 1, 2, 6, 7, 8, 10, 11, 12, 13, 14, 19)

Taban: `origin/master` `ddbe0978c7423eaa71fbc3ad05a85ad196b684c3`. Çalışma ağacı: `/home/ubuntu/agentos_run/wt_skills` (detached). **Merge, verify kaydı, bağımsız review YAPILMADI.** Dal commit'i ve PR kullanıcının 2026-11-23 onayıyla Devin tarafından açıldı. `DECISION_LOG.md` ve `SKILL_REGISTRY.md` değişmedi.

## 1. Değişen dosyalar (6)

| Dosya (`superagent/05_skills/`) | Satır önce → sonra | Bayt önce → sonra | SHA256 önce | SHA256 sonra |
|---|---|---|---|---|
| `skill_factory.md` | 1071 → 1071 | 70306 → 69387 | `f6592de15e9d193e6b0b15adb8005db571e8a071194e1fd3c714399d5425b1fb` | `ff8b510ff1f9092e071d459e8148d7c33e290be3e670142758d583ce173ea4c7` |
| `skill_social_monitoring.md` | 345 → 345 | 17961 → 17951 | `f77af220502782821eaf30c33ddfccdafea9e2835f95109a09dbf444e697ef86` | `3a67372ccde52a786aa577b141fe1cf8e46d898be82b2205cba692b80606e284` |
| `skill_social_monitoring_microtest_spec.json` | 56 → 56 | 47998 → 47973 | `2865c6634a44aadf6394430342196a1ed17b03b657cf9f33c9eed3592a13e010` | `98a66ab47dac33f41c4bdb2db576e0446d5c225316e6df2eeeb36fb8b14711f6` |
| `agent_packages/skill_social_monitoring.agent_package.json` | 38 → 46 | 21125 → 21355 | `1fa7e2eff9d5e0f82ca4e193ca5b0267826074f13c382b1eef7d5759f498cfd9` | `73bfac14b69bda321077cbd7ade911dcfeed51f7db10cdbc09ecb87c93e34a28` |
| `skill_ops_playbook.md` | 101 → 101 | 4566 → 4565 | `58ebf4db89cda4a3549ae8fbac425e6a6ea1f74e1218b86007b524da56f0020b` | `aab627cf95b5838c838d7040e5200fa9aa29da8d2fd6d5533190ac71cceb6c9c` |
| `skill_template_v2.md` | 120 → 120 | 5083 → 5083 | `23dd3be4c08ebf5340e5f55063ca3eb130e1a8395cfb79018f69c8943493def9` | `f57eff7e453d59b68b6d3ee54750b2f34b340010ee1a7d812bd95b1dfa5d5111` |

Altı dosyada da BOM yok, CRLF 0 (önce de öyleydi). Tam diff: `FAZ_B_tam.diff` (353 satır).

## 2. Bulgu no → diff

| No | Dosya | Değişen satır | Eski → yeni |
|---|---|---|---|
| 1 | `skill_factory.md` | 63 satır (589–705 içinde) | Bozuk diziler → cp1252/UTF-8 geri dönüşümünün verdiği metin. Örnek L589: `## D-87 â€” Skill Factory v1.6.0 Eki` → `## D-87 — Skill Factory v1.6.0 Eki`. Sonrasında dosyada bozuk dizi imzası 0. |
| 2 | `skill_factory.md` | L6, L16 | L6 `crossmind_current_version: "1.4.0"` → `"1.9.0"`. L16 `1.4.0 (D-85, [G-F22-G-F25 eki](#d-85--skill-factory-v140-eki))` → `1.9.0 (D-99, [G-F32 eki](#d-99--skill-factory-v190-eki-memory-layer-integration))`. |
| 6 | `skill_social_monitoring.md` | L29 | `**Versiyon:** 1.0.0` → `**Versiyon:** 1.1.0` |
| 7 | `skill_social_monitoring.md` | L341 | `"E5": "satır sayısı = disk (aşağıdaki tabloda)"` → `"E5": "satır sayısı = disk"` |
| 8 | `skill_social_monitoring.md` | L240 | `Manuelle izleme (Mod 1)` → `Manuel izleme (Mod 1)` |
| 10 | `skill_social_monitoring.md` | L109 | `free tier (1500/15dk).` → ``free tier (1500/15dk) `[UNVERIFIED]`.`` Sayı değişmedi. |
| 6, 7, 8, 10 (zincir) | `…_microtest_spec.json` | L24, L29, L34 | Aynı dört düzeltme spec'teki skill kopyalarına: v1 kolu (L29) 4 yer; control (L24) ve v2 (L34) 3'er yer (No 8'in satırı o kollarda yok). |
| 11 | `…_microtest_spec.json` | L6 | `control = govde EKSI '## G-F10 v1 Formu' blogu (…); coverage/PII/garanti bolumleri govdede kalir cunku bunlar teknik sozlesmedir. … v2 = govde EKSI v1 form + pozitif rapor sozlesmesi formu.` → `control = govde EKSI tum D-93 ekleri (Coverage Beyani, PII Redaction, Kapsam Garantisi Dili YASAK, G-F10 v1 Formu, D-93 Kabul Kriterleri; notr 'Davranis Politikasi' ile degistirilmis). v1 = govde (v1 form dahil). v2 = control + pozitif rapor sozlesmesi formu.` |
| 12 | `skill_ops_playbook.md` | L75 | `I1..I12` → `I1..I15` |
| 13 | `skill_ops_playbook.md` | L78 | `cikitisinda` → `ciktisinda` |
| 14 | social paketi | araç çıktısı | `python3 tools/agent_packager.py --pack …` (exit 0). Eski/yeni fark: `system_prompt` 4 satır ve `guardrails` 1 satır (No 6, 7, 8, 10'un yansıması); `metadata.created_at` `2026-11-19T08:34:38Z` → `2026-11-23T17:05:53Z`; 4 yeni metadata alanı (`precedence_policy`, `routing_preflight`, `skill_type`, `verbosity`). Elle yazılan satır 0. |
| 19 | `skill_template_v2.md` | L16, L117 | `Mevcut 4 skill` → `Mevcut 3 skill` (2 yer) |

Spec sonrası ölçüm: v1 kolu = skill dosyası (bayt-eşit); control = skill − 117 satır + 3 satır (önceki ile aynı sayı); v2 = control + 15 satır (aynı).

## 3. Onayın sözünden farklı yaptığım iki şey (kararın gerekiyor)

1. **Spec'in control ve v2 kolları.** Onay metni "spec v1 kolu" diyordu. No 6, 7, 10'un satırları control ve v2 kollarında da birebir duruyor. Yalnız v1'i güncelleseydim control ile v1 arasına D-93 bloklarından bağımsız 3 fark girer, spec'in L20'deki kendi tanımı (`control_system = dosya govdesi EKSI tum D-93 ekleri`) bozulurdu. Bu yüzden üç kolu da güncelledim. İstemezsen control ve v2'deki 6 yeri geri alırım.
2. **Dürüstlük notu: ölçüm kaydını yanlışlıkla ezdim ve geri yazdım.** Spec'in yüklendiğini görmek için `tools/eval_runner.py … --backend mock --reps 1` koştum; araç `skill_social_monitoring_microtest_spec_report.json`'ı (D-94 ölçüm kaydı) üzerine yazdı. Dosyayı `git show HEAD:<yol>` ile aynı baytlarla geri yazdım; SHA256 `220f935f9edf17df69979cb519d20e644fed7359a70eb0758841b82331a7702e` = A0 değeri. Önlem: bu ağaçta `eval_runner`'ı bir daha repo içi spec yoluyla koşmuyorum.

## 4. Dokunulmayan 10 dosya

SHA256'ları `HEAD` blob'u ve `audit_A0.txt` ile aynı (ölçtüm): crypto `SKILL.md`, `evals.json`, `microtest_spec.json`, `microtest_results.json`, `microtest_spec_results.json`; `skill_social_monitoring_evals.json`, `…_microtest_spec_report.json`, `social_monitoring_feed.json`, `social_monitoring_responses.json`; `agent_packages/skill_premium_elevation.agent_package.json`. `office_events.jsonl` de değişmedi. `git status --short` yalnız 6 satır (yukarıdaki 6 dosya).

## 5. Koşulan komutlar ve exit kodları

| Komut | Exit | Sonuç |
|---|---|---|
| `skill_lint.py skill_factory.md` | 1 | yalnız `legacy v1 … migration ZORUNLU DEGIL` (önce de 1) |
| `skill_lint.py skill_social_monitoring.md` | 1 | aynı gerekçe (önce de 1) |
| `skill_lint.py skill_ops_playbook.md` | 0 | PASS |
| `skill_lint.py skill_template_v2.md` | 0 | PASS |
| JSON parse: spec | 0 | |
| JSON parse: social paketi | 0 | |
| `skill_lint.py --self-test` | 0 | 12 OK |
| `incident_log.py --self-test` | 0 | 15 OK |
| `agent_packager.py --self-test` | 1 | `FileNotFoundError: /tmp/d100_agent_package.json`; `master`'da da aynı (D-157), bu değişiklikle ilgisiz |
| `agent_packager.py --pack` (social) | 0 | |
| `bash scripts/ci_verify.sh` | 1 | 46 `[OK]`; tek `[FAIL]` "calisma agaci temiz (git status satir=6)", commit atılmadığı için |

Test gevşetilmedi; hiçbir test dosyası değişmedi. Windows tarafı (`ci_verify.ps1`) koşulmadı.

## 6. Uygulanmayan / ertelenen bulgular ve açık noktalar

- **Uygulanmadı (onay dışı):** No 3 (premium paketi; D-157'ye bağlı), 4, 5, 15, 16 (ayrı karar), 9, 17, 18 (değişiklik önerilmedi).
- **No 2'nin artığı:** `skill_factory.md:19` hâlâ `Yukarıdaki 1.3.0/1.4.0 satırları tarihsel kayıttır` diyor; L16 artık 1.9.0 olduğu için "1.4.0" ifadesi karşılıksız kaldı. Onay kapsamında olmadığı için dokunmadım.
- **Social ölçüm kaydı artık önceki spec metnine ait:** `…_microtest_spec_report.json` (kilo, 3 tekrar, `MEASURED`) spec'in 8 satırı değişmeden önce üretildi. Yeniden koşmadım, durumu değiştirmedim.
- **Paket `metadata.skill_type: behavioral`:** aracın varsayılanı (`agent_packager.py:109`); kaynak skill v1 ve `crossmind_skill_type: technique`. Araç davranışı, elle düzeltmedim.
- **`SKILL_REGISTRY.md` için ayrı öneriler (uygulanmadı):** L17 fabrika sürümü `1.8.0 (D-92 eki)` → 1.9.0; L95 fabrika SHA256'sı (zaten eskiydi) → yeni değer; L214 `Mevcut 4 skill` → 3.
- **Süreç:** `superagent/05_skills/**` korunan yol; PR bağımsız review kaydı olmadan `gate`'ten geçmez. Brief, allowlist ve verifier kopyası yazıldı (D-160); `ci_gate.py --frozen-only` FROZEN_VIOLATIONS=0.
- `[CAPABILITY_GAP: windows_dogrulama]` bu turda Windows'ta hiçbir şey koşulmadı.
