# Gerçek Durum (kanıta bağlı)

Salt-okur inceleme. Çalışma dizini `C:\Users\rubic\Projects\AGENT-OS-MAIN`, `HEAD = 492e31a972ee8bd426b04b2d9985360acb7d0afd`, `origin/master = bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a` (base, head'in atası — `ci_gate` ölçtü). Hiçbir dosya değiştirilmedi, commit/push/PR yorumu yapılmadı.

**Zorunlu üç komut (aynen koşuldu):**

| Komut | Çıkış | Sonuç |
|---|---|---|
| `git diff --check origin/master...HEAD` | **exit=0** | çıktı yok (boşluk hatası yok) |
| `git diff --stat origin/master...HEAD` | **exit=0** | 9 dosya, +699/−9 |
| `git log --oneline -5` | **exit=0** | `492e31a`, `807f294`, `62c23f0`, `1e3c2a5`, `bd3f0d5` |

**Kapsam (9 yol, `--no-renames`; rename/silme YOK — `git diff --name-status`):** `M scripts/ci_regression.txt`, `A scripts/office_verifier_d217.ps1`, `A` brief/report/allowlist/QA, `M tools/agent_runner.py`, `A tools/structured_output.py`, `M tools/test_agent_runner.py`. `DECISION_LOG.md` ve `.github/**` **değişmedi** (`git diff --stat -- .github/` boş; `DECISION_LOG` içinde `D-217` yok).

**Koşulan ölçümler:**

| Ölçüm | Çıkış | Sonuç |
|---|---|---|
| `python tools/structured_output.py --self-test` (Py 3.11.9) | exit=0 | `[OK]` 30/30 — raporun 30/30 iddiası **DOĞRU** |
| `python scripts/verifier_copy_check.py` | exit=0 | `COPY_CHECK PASS`, `esit_kopya=42`; `office_verifier_d217.ps1` D-139 şablonuyla bayt-eşit (tasarıma uygun) |
| `python scripts/ci_gate.py --frozen-only --allowlist …D-217_allowlist.json --base origin/master` | exit=0 | `FROZEN_VIOLATIONS=0` |
| `python scripts/ci_gate.py --base origin/master --head HEAD --branch d-217-structured-output` | **exit=1** | `CI_GATE FAIL`: (a) `head DECISION_LOG'da D-217 satırı var` FAIL, (b) `bağımsız review kaydı var … D-217-review.json` FAIL; ayrıca `[KRİTİK] korunan yol değişti: scripts/ci_regression.txt` |
| `ci_gate.contributed(base, 62c23f0, HEAD, 217)` | — | `['scripts/ci_regression.txt','tools/agent_runner.py','tools/structured_output.py','tools/test_agent_runner.py']` → review commit edilse bile **DELTA REVIEW** şart (kontrol FAIL verir) |
| `ci_gate.is_protected(<değişen yol>)` | — | `tools/agent_runner.py=False`, `tools/structured_output.py=False`, `tools/test_agent_runner.py=False`; `scripts/ci_regression.txt=True` |
| `validate_response('{"a":1}', {})` (finish_reason verilmeden) | — | `action=proceed` → **varsayılanla yeşil** (O-2) |
| `validate_response(..., finish_reason=None)` / `'X-SENTINEL-9f'` | — | `fallback` / mesaj `finish_reason bilinmiyor` — D-5 **DOĞRU** |
| `semantic`/`validators` istisnası `RAW-SENTINEL-7` | — | mesaj yalnız `ValueError` — D-2 **DOĞRU** |
| `Runner` ile `output_contract=None`, `schema:"bozuk"` | — | `reject` + `invalid_output` → D-4 (null) **DOĞRU** |
| `Runner._max_attempts()` (`max_attempts=99` / `"x"`) → 2 / 2; `_validated_call` sahte `_call` ile | 2 çağrı | onarım tavanı 1 (toplam 2 çağrı) **DOĞRU** |
| `python tools/test_agent_runner.py --self-test` | **PERMISSION DENIED** | `tools/_d100_memory.md` yazımı read-only sandbox'ta engellendi → **UNVERIFIED (koşulmadı)** |

---

## A) Tehdit listesi

| Tehdit | Yüzey (dosya:satır) | Mevcut önlem | Kalan risk |
|---|---|---|---|
| Karar kapısı atlama (frozen/allowlist) | `scripts/ci_gate.py:420-468` (değişmedi), `D-217_allowlist.json:3-16` | Kapi BASE'den okunur; `--no-renames`, harf duyarlı unfrozen; ölçüldü `FROZEN_VIOLATIONS=0` | Kapi bu HEAD'de KIRMIZI (fail-closed); atlama yok |
| Kapı girdilerini PR'ın yazması | `D-217_allowlist.json:31-41` (limitler), `:45-49` (test listesi) | Limitler allowlist'ten okunur; regresyon tabanı BASE ile birleşimden; korunan liste BASE'den | Limit/test seti PR'a ait — BUILDER kendi ölçüm tavanını yazar (taban düşürülemez, artırılamaz; ölçüldü zayıflayan yok) |
| Donmuş dosyanın gizli değişimi | `scripts/office_verifier_d217.ps1` (yeni, bayt-eşit), `scripts/ci_regression.txt:22` (+1 satır, 21→22) | `verifier_copy_check` + gate frozen ölçümü | Yok (ölçüldü); rename/harf varyantı 0 |
| LLM backend / egress / kimlik bilgisi yolu | `tools/agent_runner.py:104-127` (`urllib`, `ENV_BASE`), `:152-191`; `tools/structured_output.py` (tamamı) | `live_allowed()` opt-in, anahtar yalnız env, `scrub`, url profili sabit varsayılan | **Korunan listede değil** (`is_protected=False`): bu iki dosya için bağımsız review mekanik olarak zorunlu değil (O-1) |
| Kullanıcı makinesinde istenmeyen kod | Diff'te `subprocess`/`eval`/`exec`/yeni ağ hedefi YOK (grep: yalnız `urllib` ve mevcut `open`) | Değişmeyen `live_allowed` + env anahtarı | `ENV_BASE` ile egress yönü env'den değiştirilebilir (bu PR'da değişmedi) |
| Ham model değeri sızması | `structured_output.py:118-122` (zarf metni), `:130`, `:148-153`; `agent_runner.py:161-162, 186-189` | `fr` yalnız sabit sözlükten; enum/additional/duplicate mesajları değer taşımaz (R6d/R6f, ölçüldü) | Çağıranın `semantic`/`validators` metni fallback'te kullanıcıya gider (D-2, beyan edilmiş) |
| Zarf fail-open (bilinmeyen finish_reason) | `structured_output.py:113` (varsayılan `"stop"`), `:121-122` | `COMPLETE` allowlist; `None`/`""`/bilinmeyen → fallback | **Kütüphane API'sinde argüman atlanırsa yeşil** (O-2) |
| Kayıt bütünlüğü | `D-217_REPORT.md`, `qa_reports/D-217.json`; `DECISION_LOG` değişmedi; journal değişmedi | Gate verify kaydını append-only + CI kanıtı ister; review `report_sha256` + `reviewed_sha` atası ölçülür | Bu PR'da kayıt eklenmedi; sahte PASS yok |
| Workflow / tedarik zinciri | `.github/workflows/verify.yml` **değişmedi** | action'lar SHA-pin (`checkout@08c6903…`), `permissions` bloklu, secret yok, `gate` PR kodunu koşmaz | Mevcut `ci_tanimi_pr_icinden` gap'i aynen duruyor (PR dışı) |
| Derinlik / kaynak tüketimi (DoS) | `structured_output.py:33-36` (JSON), `:127-128` (şema) | `RecursionError` → `json_depth` fallback / `schema_depth` reject (R7a/R7d ölçüldü, 3000 seviye) | Yok (ölçüldü) |

---

## B) Bulgular

### O-1 · ORTA · Güvenlik-kritik LLM backend dosyaları korunan yolda değil
**Yer:** `tools/agent_runner.py:104-127,152-191`; `tools/structured_output.py:1-227`; `scripts/ci_protected_paths.txt` (değişmedi).
**Kanıt (ölçüldü):** `ci_gate.is_protected("tools/agent_runner.py")` = `False`, `is_protected("tools/structured_output.py")` = `False`. Bu PR'da review zorunluluğunu doğuran tek yol `scripts/ci_regression.txt` (`is_protected=True`) — yani regresyon satırı olmadan aynı backend değişikliği **incelemesiz** geçebilirdi.
**Senaryo:** Bir sonraki PR `structured_output.validate_response`'ı (ör. enum/type kontrolünü) sessizce gevşetir; `scripts/ci_regression.txt`'ye dokunmazsa `gate` job'u "korunan yola dokunulmadı → review zorunlu değil" der ve yeşil verir.
**Not:** `D-217_BRIEF.md`/`D-217_REPORT.md:58` bu durumu `[CAPABILITY_GAP: llm_backend_korunan_yol]` olarak **doğru** beyan ediyor; ancak "ayrı karar gerekir" ifadesi, AGENTS.md §1b'nin "token, egress, LLM/chat backend'e dokunan her iş güvenlik-kritiktir" kuralının bu dosyalarda **mekanik karşılığı olmadığını** hafifletiyor.
**Önerilen düzeltme:** `scripts/ci_protected_paths.txt`'ye `tools/agent_runner.py`, `tools/structured_output.py`, `tools/test_agent_runner.py` eklenmesi (ayrı karar + BASE-side değişiklik); ek olarak `ci_gate` self-testine bu üç yol için `G50` benzeri zorunlu-pozitif vaka.

### O-2 · ORTA · `validate_response` varsayılan `finish_reason="stop"` → zarf denetimi çağrıda atlanabilir
**Yer:** `tools/structured_output.py:113`.
**Kanıt (koşuldu):** `validate_response('{"a":1}', {})` → `action=proceed` (yani hiç zarf gözlenmeden yeşil); `finish_reason=None` açıkça verilirse `fallback`. `R7b`/`R5` testleri de bu varsayılanı "normal" kabul ediyor.
**Senaryo:** Yeni bir çağıran (bu PR sonrası `validate_response`'ı doğrudan kullanan herkes) `finish_reason` taşımayı unutur; kesilmiş/yarım model yanıtı "tamam" sayılıp güvenilir kayda yazılır. Bu, O-3/D-4 ile kapatıldığı beyan edilen fail-open sınıfının kütüphane sınırında geri açılmasıdır.
**Durum:** Runner yolu bunu **tetiklemiyor** (ölçüldü: `Runner.validate_output` `res.get("finish_reason")` geçiriyor, `None` → `fallback`). Bugün erişilebilir exploit yok; API sözleşmesi fail-open.
**Önerilen düzeltme:** Varsayılanı `finish_reason=None` yap (o da `fallback`); zorunlu argüman haline getir; `R5`/`R7b` testlerini açık `finish_reason="stop"` ile düzelt.

### D-1 · DÜŞÜK · QA öz-raporu güncel değil (25/25 ↔ 30/30)
**Yer:** `superagent/04_docs_memory_context/qa_reports/D-217.json:15`.
**Kanıt (koşuldu):** Dosya "structured_output 25/25" diyor; gerçek self-test **30/30** (`[OK]` sayısı ve `len(ok)==30` kapısı). `D-217_REPORT.md:14` doğru sayıyı (30/30) veriyor.
**Etki:** Kapı bu dosyayı okumaz; ancak bu, COMMITTER'ın okuyacağı resmî öz-değerlendirmede ölçülmemiş sayı beyanıdır (AGENTS.md §2.2 ihlali).
**Önerilen düzeltme:** QA json notunu 30/30 ile güncelle; sayıyı rapora bağla (tek kaynak).

### D-2 · DÜŞÜK · `semantic`/`validators` metni fallback'te kullanıcıya gidiyor (beyan edilmiş, onay bekliyor)
**Yer:** `tools/structured_output.py:132-145`; `tools/agent_runner.py:186-189`.
**Kanıt (koşuldu):** İstisna metni artık taşınmıyor (yalnız `type(e).__name__`) — D-2 fixi **DOĞRU**. Ancak çağıranın döndürdüğü iş kuralı mesajı (`issue(...)`) `error_message()` üzerinden hem onarım isteğine hem `[FALLBACK:invalid_output]` kullanıcı metnine giriyor. Brief satır 18 iki karşılaştırılan değeri ister; rapor satır 40 ham model değerini yasaklıyor.
**Senaryo:** Çağıran `issue("$.total","business", f"{total} != {beklenen}")` yazarsa modelin ürettiği ham sayı kullanıcıya/history'ye taşınır.
**Durum:** Raporda **açıkça** beyan edilmiş ve operatör onayı istenmiş (`D-217_REPORT.md:40`) — gizli değil. Fail-closed ilkesi gereği varsayılan "metni taşıma" olmalı.
**Önerilen düzeltme:** Operatör kararı verilene kadar `model_call` fallback metninde yalnız `loc/type` yaz; çağıran metni `verbose=True` ile opt-in olsun.

### D-3 · DÜŞÜK · Regresyon tabanına yalnız `structured_output` eklendi; runner entegrasyonu taban dışı
**Yer:** `scripts/ci_regression.txt:22`; `D-217_allowlist.json:45-49`.
**Kanıt (ölçüldü):** Regresyon tabanı `structured_output 30` içeriyor, `test_agent_runner 22` içermiyor. Ubuntu job'u yalnız `ci_regression.txt`'deki modülleri koşar (`scripts/ci_verify.sh:24-34`); `test_agent_runner` yalnız PR'ın **kendi yazdığı** allowlist `tests` listesi üzerinden windows verifier'da koşuyor.
**Senaryo:** Sonraki bir PR allowlist'ten `test_agent_runner`'ı çıkarır; onarım/fallback entegrasyonu hiçbir job'da koşmaz, taban düşmediği için kapı yeşil kalır.
**Önerilen düzeltme:** `test_agent_runner 22` satırını regresyon tabanına ekle (asgari OK sayısı düşürülemez kuralı bunu kalıcı kılar).

---

## DELTA-2 ve DELTA iddialarının ölçümü

| İddia | Ölçüm (dosya:satır) | Sonuç |
|---|---|---|
| **D-4** `output_contract: null` fail-open kapandı | `agent_runner.py:129-134` anahtar varsa obje değilse `{"schema":None}`; `:140-143` `schema_type` **reject**; `test_agent_runner.py:121-126` R11 (null dahil) | **DOĞRU** (Runner'da `reject`+fallback ölçüldü) |
| **D-4** derin şema `RecursionError` | `structured_output.py:127-128` `try/except RecursionError → layer2 schema_depth reject`; R7d 3000 seviye | **DOĞRU** |
| **D-5** `finish_reason` metni kullanıcıya taşınmıyor | `structured_output.py:118-122`: bilinmeyen → `"finish_reason bilinmiyor"`; yalnız `length/max_tokens` ve `refusal/content_filter` sabit sözlüğü yazılıyor | **DOĞRU** (ham sağlayıcı değeri taşınmıyor) |
| **D-6a** bool/int enum | `structured_output.py:90` `isinstance(v,bool)==isinstance(value,bool)`; R7e `true`↛`[1]` | **DOĞRU** |
| **D-6b** `additionalProperties` zorunluluğu kapsam dışı | Beyan var (`REPORT:57`, `[CAPABILITY_GAP: schema_additional_default]`) | **BEYAN DOĞRU, GEREKÇE ZAYIF**: gerekçe "mevcut şemaları bozar"; repoda `output_contract` kullanan **hiçbir** şema yok (yalnız `test_agent_runner.py:87-126`), bozulacak şema mevcut değil. Risk gerçek ama sınırlı: şema `additionalProperties` belirtmezse modelin fazladan alanları güvenilir `value`'ya girer (`:100`) |
| **D-1** korunan liste gap'i | `is_protected=False` ölçüldü | **BEYAN DOĞRU**; O-1 olarak ayrıca derecelendirildi |
| **Önceki DELTA** O-2 / O-3 / D-2 | `62c23f0` diff'i: `RecursionError` yakalama, `COMPLETE` allowlist, `type(e).__name__` | **DOĞRU** (üçü de ölçüldü) |
| Ham model değeri: NaN/Infinity/1e400/duplicate | `parse_constant`, `parse_float=_finite_float`, `object_pairs_hook=_dup_free` (`:13-25,32`); R6a/R6b/R6c/R6g | **DOĞRU** |
| Bozuk `output_contract` fail-closed | `agent_runner.py:140-143` + R11 | **DOĞRU** |
| Onarım tavanı 1 | `:145-150` clamp 1..2; sahte `_call` ile 2 çağrı ölçüldü (max_attempts=99) | **DOĞRU** |
| Ham değer onarım isteği/fallback/history/result'a taşınmıyor | R12 işaretçisi + `enum/additional/duplicate` mesajları değersiz; **ancak** semantic metni D-2'deki gibi taşınabilir | **KISMEN** (bkz. D-2) |

---

## Sistemik (PR dışı)

- **[CAPABILITY_GAP: review_provenance]** — "BUILDER review kaydını yazabilir, kayıt kökeni mekanik doğrulanamaz" riski bu PR'ın **diff'inden doğmuyor**: `D-217-review.json`/`D-217_INDEPENDENT_REVIEW.md` bu HEAD'de **commit edilmemiş** (untracked), allowlist deseni D-210 ile aynı. Gate bu HEAD'de **kırmızı** ölçüldü (`exit=1`), yani kayıt sahteciliğiyle yeşil alınmış bir durum yok. Operator 2026-12-20 kararı (D-220, PR #72) gereği kabul edilmiş açık; kalıcı çözüm D-222 (PR #75).
- **[CAPABILITY_GAP: ci_tanimi_pr_icinden]** — `.github/workflows/verify.yml` bu PR'da değişmedi (ölçüldü); risk aynen base'de duruyor.
- **[CAPABILITY_GAP: branch_protection_yok]** — merge zorlaması hâlâ kullanıcı disiplininde.

---

## C) Sonuç

| Şiddet | Sayı | Bulgular |
|---|---|---|
| YÜKSEK | **0** | — |
| ORTA | **2** | O-1 (LLM backend korunan yolda değil), O-2 (`finish_reason` varsayılanı fail-open) |
| DÜŞÜK | **3** | D-1 (QA sayısı eski), D-2 (semantic metni taşınabilir), D-3 (regresyon tabanı eksik) |

**İncelenen tam SHA:** `492e31a972ee8bd426b04b2d9985360acb7d0afd` (base `bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a`).

**Merge tavsiyesi: HAYIR (bu hâliyle).** Gerekçeler (hepsi mekanik ölçüldü):
1. `ci_gate` bu HEAD'de **CI_GATE FAIL, exit=1** — `DECISION_LOG`'da `D-217` satırı yok ve `D-217-review.json`/`-verify.jsonl` PR'da yok. Bu iki kapanış kaydı olmadan merge koşulu sağlanmıyor.
2. Kapanış kaydı `reviewed_sha=62c23f0` ile eklenirse `contributed()` **4 kapanış-dışı dosya** gösteriyor (`ci_regression.txt`, `agent_runner.py`, `structured_output.py`, `test_agent_runner.py`) → **DELTA REVIEW** zorunlu, mevcut kayıt yeterli değil.
3. O-2 (zarf varsayılanı fail-open) merge öncesi kapatılmalı; O-1 için korunan liste kararı (ayrı karar) gerekiyor.
4. `test_agent_runner` 22/22 iddiası **UNVERIFIED (koşulmadı)** — self-test repo içine yazıyor (`tools/_d100_memory.md`), read-only sandbox `PermissionError` verdi; bu, önceki incelemede de aynı nedenle doğrulanamamıştı.

**UNVERIFIED (koşulmadı) listesi:** `ubuntu`/`windows`/`gate` CI sonuçları · `gh api` run doğrulaması · `tools/test_agent_runner.py --self-test` (22/22) · `office_verifier_d217.ps1 -DryRun` (PowerShell, bu ortamda koşulmadı) · canlı sağlayıcı `finish_reason` dağılımı · `review_precheck` zinciri.

SONUC: YUKSEK=0 ORTA=2 DUSUK=3
reviewed_sha: 492e31a972ee8bd426b04b2d9985360acb7d0afd
builder_model: devin (Claude Opus 5.5)
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, dsh headless read-only)
KANIT: git diff --check origin/master...HEAD | exit=0
KANIT: git diff --stat origin/master...HEAD | exit=0
KANIT: git log --oneline -5 | exit=0
