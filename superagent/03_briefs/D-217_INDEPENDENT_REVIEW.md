# Gerçek Durum (kanıta bağlı)

**İncelenen commit:** `1709126fc33bcab937f20b7cd09b0215d8d90678` (HEAD, ölçüldü: `git rev-parse HEAD`). Salt-okur çalışıldı; hiçbir dosya değiştirilmedi, commit/push/PR yorumu yapılmadı.

**Ortam notu (ölçüldü, sapma):** Yerelde `origin/master = 7c0cf054cc20379698484a3ea57bcf10bc0dafc8` (sizin verdiğiniz `f814405…` değil), `merge-base = bd3f0d5f…`. `git merge-base --is-ancestor origin/master HEAD` → **exit=1**, `origin/master ^HEAD` = **48 commit**. Dal base ile güncel değil → `ci_gate` "dal guncel" kontrolü FAIL.

**Zorunlu üç komut (aynen koşuldu, iki kez — base kaymasından önce ve sonra; çıktılar aynı):**

| Komut | Çıkış |
|---|---|
| `git diff --check origin/master...HEAD` | **exit=0** (çıktı yok) |
| `git diff --stat origin/master...HEAD` | **exit=0** · 13 dosya, +909/−9 |
| `git log --oneline -5` | **exit=0** · `1709126`, `9d64538`, `1062b5c`, `492e31a`, `807f294` |

**Kapsam (`--no-renames`, rename/silme yok):** `M scripts/ci_protected_paths.txt`, `M scripts/ci_regression.txt`, `A scripts/office_verifier_d217.ps1`, `M superagent/00_charter/DECISION_LOG.md`, `A` brief/allowlist/rapor/review/QA, `M tools/agent_runner.py`, `A tools/structured_output.py`, `M tools/test_agent_runner.py`. `.github/**` ve `office_events.jsonl` **değişmedi**.

**Benim koştuğum ek ölçümler:**

| Ölçüm | Çıkış | Sonuç |
|---|---|---|
| `python tools/structured_output.py --self-test` | exit=0 | `[OK]` 32/32 |
| `python tools/test_agent_runner.py --self-test` | exit=1 | `PermissionError … tools/_d100_memory.md` (benim sandbox'ım salt-okur) → **UNVERIFIED (koşulamadı)** |
| `powershell … office_verifier_d217.ps1 -DryRun -BaseRef origin/master` | exit=1 | `DRYRUN FAIL checks=14`: `line:…D-217_REPORT.md expected=<=100 actual=107` + `selftest:test_agent_runner` (sandbox) |
| `python scripts/ci_gate.py --base origin/master --head HEAD --branch d-217-structured-output` | **exit=1** | "dal guncel" FAIL + "review'dan sonra yalniz kapanis yollari degisti (ihlal=4)" FAIL |
| `python scripts/verifier_copy_check.py` | exit=0 | `COPY_CHECK PASS`, d217 bayt-eşit |
| `is_protected(<3 tool dosyasi>)` HEAD listesi / BASE listesi | — | **True / False** (beklenen zincir) |

---

## A) Tehdit listesi

| Tehdit | Yüzey (dosya:satır) | Mevcut önlem | Kalan risk |
|---|---|---|---|
| Karar kapısı atlama | `scripts/ci_gate.py:393-469`; `scripts/ci_protected_paths.txt:13-15` | Kapi BASE'den okunur, `--no-renames`, frozen+delta+review ölçer | Liste **merge sonrası** yürürlüğe giriyor; bu PR süresince 3 tool dosyası korunmasız (O-3) |
| Kapı girdilerini PR'ın yazması | `D-217_allowlist.json:32-43`; `scripts/ci_gate.py` (limits/unfreeze_scope: **0 atıf**) | Regresyon tabanı BASE ile birleştirilir (`ci_gate.py:414-418`) | Satır limitleri yalnız PR'ın kendi verifier'ında; kapi okumuyor (D-5) |
| Donmuş dosya gizli değişimi | tüm diff | rename 0, symlink/gitlink 0, harf çakışması 0, `verifier_copy_check` bayt-eşit, journal diff'te yok | Yok (ölçüldü) |
| Kullanıcı makinesinde kod (token/egress/subprocess) | `tools/agent_runner.py:104-127`, `:152-191` | Anahtar yalnız env (`:106`,`:18`), egress env ya da sabit varsayılan (`:113`), `AGENT_OS_LIVE` opt-in (`:42-60`), diff'te yeni `subprocess/eval/exec` **yok** | Onarım çağrısı istek sayısını 2'den 4'e çıkarabilir (D-8); yeni egress hedefi yok |
| Ham model değeri sızması | `structured_output.py:110-111,127-131,170-175`; `agent_runner.py:196-201` | enum/additional/duplicate mesajları değer taşımaz (R6d/R6f ölçüldü) | Çağıranın `semantic` metni fallback'e giriyor (D-9, beyanlı) |
| Zarf/şema fail-open | `structured_output.py:133` (varsayılan `stop`), `:147-148` (None→reject), `:112-121` (additionalProperties varsayılanı) | Runner `finish_reason` zorunlu geçiriyor (`agent_runner.py:143`) | Kütüphane doğrudan çağrısında `finish_reason` ve `{}` şema hâlâ açık (D-1/D-2) |
| Kayıt bütünlüğü | `qa_reports/D-217-review.json:3` (`reviewed_sha=492e31a`), `DECISION_LOG.md:289` | Kapi SHA/`report_sha256`/delta ölçer | Kayıt bu HEAD'i kapsamıyor; kapi KIRMIZI (O-1) |
| Workflow / tedarik zinciri | `.github/workflows/verify.yml` (diff'te **yok**) | Action'lar SHA-pin (`@08c6903…`), `permissions` bloklu, PR kodu `ubuntu`/`windows`'ta token'sız, `gate` PR kodu koşmaz | `ci_tanimi_pr_icinden` sistemik gap aynen duruyor (PR dışı) |

---

## B) Bulgular

### DELTA-4 ölçümü (istenen özel odak)

| İddia | Ölçüm | Sonuç |
|---|---|---|
| **Y-1** üç LLM backend dosyası korunan listede | `scripts/ci_protected_paths.txt:13-15` (+3/−0); `is_protected` HEAD listesi **True**, BASE/master listesi **False**; master listesi 21, HEAD 24 desen | **DOĞRU** |
| Y-1 zinciri: liste BASE'den okunur → PR sırasında etkisiz, merge sonrası etkin | `ci_gate.py:448-451` (`trusted(root, base, PROTECTED)`) | **DOĞRU** — bu PR'ın kendi kapısını gevşetmiyor, sonraki PR'ları sıkıyor |
| Liste değişikliği başka kapıları gevşetiyor mu | `+3/−0`; regresyon tabanı yalnız büyüdü (`ci_regression.txt:22` +1); `ci_gate.py` diff'te **yok** (gate kodu değişmedi) | **Hayır** — saf ekleme |
| Y-1 yeni test kilidi | `ci_gate.py:872-877` `must=[…]` içinde üç yol **yok** | **EKSİK** → O-3 |
| **O-2** `schema=None` reject | `structured_output.py:147-148`; ölçüm: `validate_response('{"a":1}', None)` → `reject/schema_missing`; R7g testi `:242` | **DOĞRU, tutarlı** |
| Derinlik çözümü (R7f/R7g) | `MAX_DEPTH=100` (`:5`), `_json_depth` (`:28-41`), `_unsupported(depth)` (`:73-97`); ölçüm: derinlik 100 → `proceed`, 101 → `fallback/json_depth`; döngülü şema → `reject/schema_depth` | **DOĞRU, platform bağımsız** |
| **O-1** (eski) `finish_reason` varsayılanı | `:133` `finish_reason="stop"`; ölçüm: parametresiz çağrı → `proceed` | **HÂLÂ AÇIK**, gap olarak beyanlı (`D-217_REPORT.md:71`) |
| Yeni atlama / tutarsızlık | `{}` şema her şeyi kabul ediyor (D-1); dizi-dışı anahtar `TypeError` (D-3); runner layer0 `reject`'i `fallback+invalid_output`'a çeviriyor (D-9) | **3 yeni düşük tutarsızlık**, YÜKSEK yok |

### Bulgular tablosu

| ID | Şiddet | Yer | Senaryo | Önerilen düzeltme |
|---|---|---|---|---|
| **O-1** | ORTA | `qa_reports/D-217-review.json:3` (`reviewed_sha=492e31a`), `:4` (`yuksek=0`); HEAD `1709126` | Kayıt 492e31a'yı kapsıyor; sonrasında `tools/structured_output.py`, `tools/agent_runner.py`… (4 kapanış-dışı yol) değişti. Ölçüldü: `ci_gate` exit=1 "DELTA REVIEW gerekli". Y-1/O-2 düzeltmeleri **bağımsız review'dan geçmemiş** koda ait; `yuksek=0` kaydı bu HEAD için geçersiz | Düzeltmeler donduktan sonra **son SHA'ya bağlı yeni bağımsız review** (kayıt + filtresiz rapor); o zamana kadar merge yok |
| **O-2** | ORTA | `superagent/03_briefs/D-217_REPORT.md` (107 satır) vs `D-217_allowlist.json:40` (limit 100) | Ölçüldü: `office_verifier_d217.ps1 -DryRun` **exit=1**, `FAIL: line:…REPORT.md expected=<=100 actual=107`. Windows CI bu adımı koşuyor (`ci_verify.ps1:66-76`) → PR yeşile dönemez. Rapor ayrıca `:18` "DRYRUN PASS checks 13" diyor; bu HEAD'de artık doğru değil | Raporu ≤100 satıra sıkıştır **veya** limiti brief+allowlist'te gerekçeli supersede et; rapor `:18` ölçümünü güncelle |
| **O-3** | ORTA | `scripts/ci_protected_paths.txt:13-15` + `scripts/ci_gate.py:872-877` | Üç yol listeye eklendi ama `ci_gate` self-test'inin `must[]` listesine **eklenmedi** (ölçüldü). Sonraki bir PR bu üç satırı silse `ci_gate --self-test` yeşil kalır; koruma sessizce kaybolur (silme PR'ı `scripts/**` olduğu için review ister, ama hiçbir test kırılmaz) | `must[]`'a üç yolu ekle + "silinirse FAIL" negatif vakası (ayrı karar; `ci_gate.py` bu PR'ın allowlist'inde yok) |
| **O-4** | ORTA | `scripts/ci_regression.txt:1-22` (`test_agent_runner` **yok**; grep: `ci_verify.sh`, `ci_verify.ps1`, `verify.yml`, `ci_regression.txt` içinde 0 eşleşme) | Onarım/fallback entegrasyonunun tek testi 22 vakalık `test_agent_runner`. Kalıcı tabanda olmadığı için merge sonrası bir PR bu modülü değiştirip kendi allowlist'ine testi koymazsa hiçbir iş entegrasyonu ölçmez (önceki incelemenin D-3'ü hâlâ açık) | `test_agent_runner 22` satırını `ci_regression.txt`'ye ekle |
| **D-1** | DÜŞÜK | `structured_output.py:112-121`, `:147`; `agent_runner.py:129-134` | `{"schema": {}}` "sözleşme var" sayılıyor ve her içeriği kabul ediyor: ölçüldü → `validate_response('{"gizli":"serbest",…}', {})` = `proceed`; Runner'da `output_contract={"schema":{}}` → `fallback=False`, değer aynen döndü. `additionalProperties` varsayılanı da gevşek: ölçüldü `{"a":1,"beklenmeyen":2}` → `proceed` | `{}` şemayı da `schema_type`/`schema_empty` ile reject et; `additionalProperties` varsayılanını `False` yap (beyanlı `schema_additional_default` gap'i kapatılır) |
| **D-2** | DÜŞÜK | `structured_output.py:133` | Doğrudan kütüphane çağrısı `finish_reason` taşımazsa zarf denetimi atlanıyor (ölçüldü: `proceed`). Runner bunu tetiklemiyor (`:143` açık geçiriyor) → gap beyanlı `[CAPABILITY_GAP: finish_reason_default]` | Varsayılanı `None` yap; self-test'teki 24 çağrıyı açık `finish_reason="stop"` ile güncelle |
| **D-3** | DÜŞÜK | `structured_output.py:79` (`"…anahtari: " + k`), `:149-150` (yalnız `RecursionError` sarılı) | Dizi-dışı anahtar taşıyan programatik şema fail-closed reject yerine **istisna atıyor**: ölçüldü `validate_response('{"a":1}', {1:"x"})` → `TypeError: can only concatenate str (not "int") to str`. JSON'dan üretilemez (JSON anahtarı string) → saldırı yolu **UNVERIFIED (koşulmadı)** | `:79` içinde `str(k)`; `validate_schema` çağrısını `(TypeError, RecursionError)` ile sarıp `schema_type` reject üret |
| **D-4** | DÜŞÜK | `DECISION_LOG.md:289` vs `D-217_REPORT.md:71-72` | Beyan edilen gap listesi eksik/tutarsız: `DECISION_LOG` `finish_reason_default`'u **içermiyor**; `llm_backend_korunan_yol`'u ise aynı commit'te kısmen kapandığı hâlde "açık" sayıyor (ölçüldü: satırda 5 gap, raporda 6) | Kapanış satırını gerçek gap kümesiyle eşitle (`llm_backend_korunan_yol` → "kuyruk testi yok" biçiminde daralt) |
| **D-5** | DÜŞÜK | `D-217_allowlist.json:16` (unfrozen), `:42` (limit 35), `unfreeze_scope` (`:18-31`) içinde **yok**; `ci_gate.py` `limits`/`unfreeze_scope` **0 atıf** | Korumalı listenin kendisini değiştirme izni kapsamı beyan edilmemiş; satır limitleri yalnız PR'ın kendi verifier'ında ölçülüyor → limitler yapısal olarak "beyan" | `unfreeze_scope`'a girişi ekle; "allowlist limiti brief limitini aşamaz" kontrolünü `ci_gate`'e taşı |
| **D-6** | DÜŞÜK | `qa_reports/D-217.json:15` | Resmî öz-değerlendirme "structured_output 25/25" diyor; ölçülen **32/32**. Rapordaki sayı doğru; QA json'u ölçülmemiş sayı taşıyor (önceki incelemenin D-1'i kapanmamış) | QA json notunu 32/32 yap |
| **D-7** | DÜŞÜK | `origin/master = 7c0cf05`, `merge-base = bd3f0d5` | Dal base'in 48 commit gerisinde; `ci_gate` "dal guncel" FAIL (ölçüldü). Kapının okuduğu "BASE korunan listesi"/regresyon tabanı sizin verdiğiniz `f814405` değil, `7c0cf05`. Sonuçlar bu PR'da değişmedi ama ortam beyanı ile ölçüm uyuşmuyor | Düzeltmelerden sonra base'e merge/rebase edip **son SHA'da** yeniden ölç |
| **D-8** | DÜŞÜK | `agent_runner.py:112-127` × `:152-171` | Her `_call` 429/504'te bir kez yeniden dener; `_validated_call` en çok 2 çağrı yapar → tek turda en çok **4 HTTP isteği** (önceki davranış 2). Sınırlı ama ölçülmemiş gecikme/harcama; egress allowlist yok | Onarım turunda retry'ı kapat (tek deneme) ve toplam istek sayısını sabitle |
| **D-9** | DÜŞÜK | `agent_runner.py:180-191`, `:209-214` | Layer0 `reject` (ör. `content_filter`) runner'da `fallback=True, invalid_output=True` olarak birleşiyor (ölçüldü); kullanıcı metni "sözleşmeyi saglamadi" diyor, gerçek neden sağlayıcı reddi. Ayrıca çağıranın `semantic`/`validators` metni fallback metnine giriyor (beyanlı, operatör onayı bekliyor) | `action` alanını sonuçta koru (`rejected` vs `invalid`), fallback metnini nedene göre ayır; `verbose=False` varsayılanı |

---

## C) Sonuç

| Şiddet | Sayı | Bulgular |
|---|---|---|
| YÜKSEK | **0** | — |
| ORTA | **4** | O-1 (delta review/kayıt HEAD'i kapsamıyor), O-2 (verifier deterministik kırmızı), O-3 (yeni korunan yollar test kilidi yok), O-4 (`test_agent_runner` kalıcı regresyonda yok) |
| DÜŞÜK | **9** | D-1 … D-9 |

**İncelenen tam SHA:** `1709126fc33bcab937f20b7cd09b0215d8d90678`

**Merge tavsiyesi: HAYIR (bu hâliyle).** Gerekçeler (hepsi ölçüldü):
1. `ci_gate` **exit=1**: "dal guncel" FAIL + "review'dan sonra yalniz kapanis yollari degisti (ihlal=4)" FAIL → Y-1/O-2 düzeltmeleri için **delta review** zorunlu.
2. `office_verifier_d217.ps1 -DryRun` **exit=1**: `D-217_REPORT.md` 107 > limit 100 → windows işi kırmızı.
3. Dal base'in 48 commit gerisinde.
4. DELTA-4'ün sorduğu zincir **doğru çalışıyor**: korunan liste BASE'den okunuyor, ekleme saf (+3/−0), bu PR boyunca etkisiz, merge sonrası etkin; `schema=None` ve derinlik (R7f/R7g) tutarlı. Ancak bu kazanım **hiçbir testle kilitlenmemiş** (O-3) ve onarım entegrasyonu kalıcı regresyonda değil (O-4).

**UNVERIFIED (koşulmadı):** `tools/test_agent_runner.py --self-test` 22/22 (sandbox `PermissionError`) · ubuntu/windows/gate CI sonuçları ve `gh api` run doğrulaması · canlı sağlayıcı `finish_reason` dağılımı · NTFS'te harf varyantı davranışı · D-3 saldırı yolu.

**Çalışma ağacı uyarısı (ölçüldü, salt okunur gözlem):** `git status --porcelain` → `M superagent/03_briefs/D-217_INDEPENDENT_REVIEW.md`, `M superagent/04_docs_memory_context/qa_reports/D-217-review.json` (`reviewed_sha=9d64538`, `yuksek=1`), `?? …/D-210-verify.jsonl`. Bu kayıtlar commit'li değil; commit edilirse de `reviewed_sha` HEAD'in gerisinde kaldığı için delta review yine FAIL verir. **Bu inceleme yalnız commit'li `1709126` ağacını ölçer.**

---

## Sistemik (PR dışı)

- **[CAPABILITY_GAP: review_provenance]** — "BUILDER review kaydını yazabilir / kökeni mekanik doğrulanamaz". Operatörün 2026-12-20 D-220 kararı `origin/master` `DECISION_LOG.md:291`'de **ölçüldü** (D-220 CLOSED_WITH_GAPS, D-222 kalıcı çözüm). Bu PR'ın diff'i bu riski **artırmıyor**: `1062b5c` kaydı tutarlı (`report_sha256=0e6718…` = commit'li raporun SHA256'sı, ölçüldü; `reviewed_sha` HEAD'in atası), `DECISION_LOG.md:289` satırı kaydı ve `[CAPABILITY_GAP: review_provenance]`'i açıkça beyan ediyor. → PR bulgusu değil; **ORTA/YÜKSEK sayılmadı**.
- **[CAPABILITY_GAP: ci_tanimi_pr_icinden]** — `.github/workflows/verify.yml` bu PR'da değişmedi (ölçüldü); workflow'u değiştiren PR'ı yalnız CODEOWNERS/branch protection durdurur.
- **[CAPABILITY_GAP: branch_protection_yok]** — merge zorlaması kullanıcı disiplininde; mekanik değil.
- **[CAPABILITY_GAP: llm_backend_korunan_yol]** — bu PR ile **kısmen kapandı** (bkz. DELTA-4); kalan: kuyruk testi (O-3) ve aynı kategorideki `tools/agent_loop.py`, `tools/respan_microtest.py`, `tools/eval_runner.py` hâlâ korunan listede değil (ölçüldü: grep).

SONUC: YUKSEK=0 ORTA=4 DUSUK=9
reviewed_sha: 1709126fc33bcab937f20b7cd09b0215d8d90678
builder_model: devin (Claude Opus 5.5)
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, dsh headless read-only)
KANIT: git diff --check origin/master...HEAD | exit=0
KANIT: git diff --stat origin/master...HEAD | exit=0
KANIT: git log --oneline -5 | exit=0
