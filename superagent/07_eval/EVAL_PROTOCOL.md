# EVAL_PROTOCOL.md (D-82)

**Güncel sürüm:** 1.3.0 (D-85, [B28-B31 eki](#d-85--eval-protocol-v130-eki)). Aşağıdaki D-83 sürüm satırı ve self-report tarihsel kayıttır.
**D-88 eki:** 1.4.0 (B32) — yürürlüktedir; ayrıntı dosya sonundaki [D-88 bölümünde](#d-88--eval-protocol-v140-eki-b32).

**Versiyon:** 1.2.0 (D-83 amend: B24-B27 eklendi)
**Track:** STANDARD
**Bağımlılık:** `MASTER_FABRIKA.md` (G7 IMMUTABLE QA, G9 provenance, G10 capability declaration), `QA_GATE.md`, `skill_factory.md` (G-F9…G-F21), `skills/skill-creator` (`quick_validate.py`, `grader.md`), obra/superpowers @22f0b46 v7.0.2 (`references/testing-skills-with-subagents.md`, `references/bulletproofing.md`)

## Kapsam (Scope)

- **IN-Scope:** skill eval artefakt şeması (oracle, grading), claim taksonomisi, baseline disiplini, comparator, trigger protokolü, telemetri, optimizer denetim izi, deterministik lint kapısı, fault-injection seti, trajectory assertion'ları.
- **OUT-of-Scope:** model eğitimi, insan işe alım/etiketleme operasyonu, üretim telemetri altyapısı kurulumu, LLM judge'ın kaldırılması (G7 gereği yasak).

## Kaynak Beyanı

- Global %1 Blueprint PDF (Bölüm 6 güvenlik, Bölüm 3 test kategorileri) → B20-B23.
- `skill-creator/quick_validate.py` → `ALLOWED_PROPERTIES` doğrulaması (B18, B1).
- `skill-creator/grader.md` → "weak assertion'dan geçen not değersizdir" (B4, B23).
- obra/superpowers @22f0b46 v7.0.2 (`references/testing-skills-with-subagents.md`, `references/bulletproofing.md`) → B24-B27.
- PDF sayısal iddiaları (%26.1 / %36.8 / %25) **[UNVERIFIED]**, eşik olarak KULLANILMAZ.

## Provenance (UNVERIFIED_CLAIMS.md ile eşleşir)

| İçerik | Lisans | Kaynak | Tarih | Durum |
|---|---|---|---|---|
| superpowers writing-skills / test metodolojisi | MIT | `github.com/obra/superpowers` @22f0b46 | 2026-11-18 | geçerli |
| superpowers ölçüm iddiaları (6 iterasyon, %100 uyum) | — | aynı kaynak | 2026-11-18 | **self-reported, bağımsız doğrulanmadı → [UNVERIFIED]** |

Ölçüm iddiaları eşik/garanti olarak kullanılmaz; yalnızca yöntem (B24-B27) alınmıştır.

---

## B1. ORACLE ŞEMASI

`evals.json` yapısı:

```json
{
  "skill_name": "string",
  "evals": [
    {
      "id": "string",
      "prompt": "string",
      "expected_output": "string",
      "files": ["string"],
      "expectations": ["string"]
    }
  ]
}
```

`expectations` = doğrulanabilir ifade listesi. Doğrulanamayan ifade expectation olarak yazılamaz.

Alan kuralları:

| Alan | Tip | Zorunlu | Kural |
|---|---|---|---|
| `skill_name` | string | EVET | Frontmatter `name` ile birebir aynı |
| `evals[].id` | string | EVET | Eval seti içinde tekil |
| `evals[].prompt` | string | EVET | Kullanıcı girdisini birebir taşır |
| `evals[].expected_output` | string | EVET | Kabul edilebilir çıktının tanımı; tek yorumlu |
| `evals[].files` | array | HAYIR | Boş dizi geçerli |
| `evals[].expectations` | array | EVET | Boş olamaz; her eleman doğrulanabilir |

Frontmatter doğrulaması `quick_validate.py` `ALLOWED_PROPERTIES` listesine tabidir; liste dışı alan (örn. `triggers:`) REDDEDİLİR (B18).

---

## B2. GRADING ŞEMASI

```json
{
  "expectations": [
    {"text": "string", "passed": true, "evidence": "string"}
  ],
  "summary": {"passed": 0, "failed": 0, "total": 0, "pass_rate": 0.0},
  "execution_metrics": {},
  "timing": {},
  "claims": [],
  "user_notes_summary": {},
  "eval_feedback": {}
}
```

- `evidence` = transcript konumu + alıntı. "geçti" ifadesi tek başına YETERSİZDİR; `passed: true` kanıtsız yazılamaz.
- `summary.pass_rate = passed / total`. `total` = o eval'in expectation sayısı.
- `claims[]` elemanları B3 taksonomisine göre `type` taşır.
- `user_notes_summary` B5 friction kanalının girdisidir.

---

## B3. CLAIM TAKSONOMİSİ

| type | Tanım | Kanıt Kaynağı |
|---|---|---|
| `factual` | Dış dünya hakkında doğrulanabilir iddia | Çıktı metni veya dış kaynak |
| `process` | Yürütme sırasında ne yapıldığına dair iddia | Transcript |
| `quality` | Çıktının niteliğine dair iddia (gerekçeli olmalı) | Gerekçe + dayanak |

`quality` tipi claim gerekçesiz yazılamaz; gerekçesiz `quality` claim FAIL sayılır.

---

## B4. GRADER'IN İKİ İŞİ

1. Çıktıyı notla (grading).
2. Eval'i eleştir (eval_feedback).

Zayıf assertion'dan geçen not sahte güven üretir (`grader.md`). Eval eleştirisi zorunludur: her grading çıktısı `eval_feedback` alanını doldurur; boş `eval_feedback` = eksik grading.

---

## B5. FRICTION KANALI

`user_notes_summary` → `friction_aggregation_store`.

COG verdict taksonomisi (4 değer, `skill_factory.md` Faz 3 ile aynı):

| Verdict | Anlam |
|---|---|
| `PASS` | Oracle ile eşleşir; friction içerebilir |
| `FAIL-REAL` | Ortam erişilebilir, davranış oracle'ı ihlal ediyor |
| `FAIL-STALE` | Ortam değişti, skill bayatladı |
| `BLOCKED` | Ortam/araç hatası; skill kusuru değil |

`friction_aggregation_store` şeması kanonik dosyada tanımlı DEĞİL → `[CAPABILITY_GAP: friction_aggregation_store]` (B19).

---

## B6. BASELINE DİSİPLİNİ

- `with_skill` ve `without_skill` AYNI turda başlatılır. Ayrı turlarda koşan baseline karşılaştırma sayılmaz.
- `runs_per_configuration = len(runs)` — sabit değer DEĞİL, koşu listesinden türetilir.
- Baseline koşusu tamamlanmadan `delta` hesaplanmaz.

`[CAPABILITY_GAP: baseline_arm_runtime]` → çift kollu paralel koşum için harness desteği kanonik dosyada doğrulanmadı.

---

## B7. ASSERTION DESEN TEŞHİSİ

5 desen:

| Desen | with_skill | without_skill | Teşhis |
|---|---|---|---|
| NON_DISCRIMINATING | geçer | geçer | Assertion ayırt etmiyor; yeniden yaz |
| BROKEN | düşer | düşer | Assertion hatalı veya imkânsız |
| VALUE | geçer | düşer | Skill değer katıyor |
| HURTING | düşer | geçer | **KRİTİK** — skill zarar veriyor |
| FLAKY | yüksek varyans | yüksek varyans | Kararsız; tekrar sayısı artır veya assertion netleştir |

`HURTING` tespiti KRİTİK escalation üretir (`QA_GATE.md` escalation tablosu).

---

## B8. BENCHMARK

```json
{
  "run_summary": {
    "<config>": {
      "pass_rate": {"mean": 0.0, "stddev": 0.0, "min": 0.0, "max": 0.0},
      "time_seconds": {"mean": 0.0, "stddev": 0.0, "min": 0.0, "max": 0.0},
      "tokens": {"mean": 0.0, "stddev": 0.0, "min": 0.0, "max": 0.0}
    }
  },
  "delta": {"pass_rate": 0.0, "time_seconds": 0.0, "tokens": 0.0}
}
```

`delta = with_skill - without_skill`. Eksik `min`/`max` = eksik benchmark.

---

## B9. COMPARATOR

- Kör A/B: değerlendirici hangi çıktının hangi koldan geldiğini bilmez.
- Boyutlar:
  - **Content:** correctness, completeness, accuracy.
  - **Structure:** organization, formatting, usability.
- `overall_score = mean(boyut skorları) * 2`.

Boyut skorları tanımlı aralık dışına çıkamaz; `overall_score` bağımsız hesaplanmaz.

---

## B10. ANALYZER İKİ MOD

| Mod | Girdi | Çıktı | Öneri |
|---|---|---|---|
| Mod A — karşılaştırma | İki kol çıktısı | Karşılaştırma raporu | Öneri üretir |
| Mod B — benchmark | Benchmark sayıları | Yalnız gözlem | **Öneri YASAK** |

Mod B'de öneri üretmek protokol ihlalidir.

---

## B11. TRIGGER PROTOKOLÜ

- 20 sorgu: 8-10 pozitif, 8-10 near-miss negatif.
- Her sorgu 3 tekrar.
- Threshold 0.5.
- Stratified split, `seed=42`, holdout 0.4.

Sabit değerler sözleşme sabitidir; ampirik iddia değildir.

---

## B12. DESCRIPTION İZOLASYONU

Trigger testi gerçek gövdeyi YÜKLEMEZ. Yalnızca `name` + `description` taşıyan stub kullanır. Gövde yüklenirse test geçersizdir (description'ın tek başına tetikleme gücü ölçülemez).

---

## B13. TETİKLENME TANIMI

Modelin İLK araç çağrısı skill okuma olmalı. Skill okuma dışında bir araçla başlayan yürütme "tetiklendi" sayılmaz.

---

## B14. OPTIMIZER KÖRLÜĞÜ

İyileştiriciye (optimizer) giden geçmişten `test_*` alanları çıkarılır. Holdout sızıntısı overfitting üretir (bkz. `skill_factory.md` G-F12).

---

## B15. TELEMETRİ

`total_tokens` + `duration_ms` görev bildiriminde gelir; `timing.json`'a yazılır. Elle tahmin edilen token/süre değeri telemetri sayılmaz; tahminler `[ESTIMATED]` etiketi taşır.

---

## B16. SOYAĞACI

```json
{
  "iterations": [
    {
      "version": "string",
      "parent": "string|null",
      "expectation_pass_rate": 0.0,
      "grading_result": {},
      "is_current_best": false
    }
  ]
}
```

`is_current_best` yalnız tek iterasyonda `true` olabilir.

---

## B17. OPTIMIZER DENETİM İZİ

`improve_iter_N.json`:

```json
{
  "prompt": "string",
  "response": "string",
  "parsed_description": "string",
  "char_count": 0,
  "over_limit": false
}
```

Denetim izi olmadan yapılan description değişikliği geçersizdir.

---

## B18. TEKLİ PARSER

- Frontmatter yalnızca `yaml.safe_load` ile okunur. Elle string manipülasyonu YASAK.
- `description` içinde `<` veya `>` karakteri bulunamaz.
- `quick_validate.py` `ALLOWED_PROPERTIES` dışı alan REDDEDİLİR.

---

## B19. CAPABILITY GAPS

| Gap | Etki |
|---|---|
| `[CAPABILITY_GAP: eval_runner_runtime]` | Otomatik eval koşum harness'i kanonik dosyada tanımlı değil |
| `[CAPABILITY_GAP: baseline_arm_runtime]` | Çift kollu paralel baseline koşumu doğrulanmadı |
| `[CAPABILITY_GAP: friction_aggregation_store]` | Friction birikimi için kalıcı depo şeması yok |
| `[CAPABILITY_GAP: fixture_oracle_runtime]` | Kastı başarısızlık dedektörlerinin otomatik oracle karşılaştırması doğrulanmadı |

Gap runtime'da kapatılmadıkça ilgili adım `CAPABILITY_GAP` döner; yetenek varmış gibi sunulmaz (G1/G10).

---

## B20. SCRIPT SECURITY GATE (P0)

`skill_factory.md` G-F11'in ürettiği her script, paketlenmeden önce statik lint'ten geçer.

Yasak desenler (hit = paketleme RED, skill teslim EDİLMEZ):

| Sınıf | Desen |
|---|---|
| Yıkıcı komut | `rm -rf`, force `git checkout`, destructive `find -exec` |
| Ağ exfiltration | `curl|bash`, `wget|sh`, bilinmeyen host'a POST |
| Credential okuma | `.env`, `~/.ssh`, `~/.aws`, keychain, token dosyaları |
| Dinamik kod | `eval()`, `exec()`, `__import__`, `subprocess shell=True` |

- Sandbox VARSA: script yalnız sandbox içinde koşu izni alır.
- Sandbox YOKSA: `[CAPABILITY_GAP: script_sandbox_runtime]` + script teslim EDİLMEZ; skill "instruction-only" modda kalır. Atlama yok — beyan + ret vardır.

Gerekçe: script'li skill istatistiksel olarak daha yüksek riskli; G-F11 yeni saldırı yüzeyi ürettiği için bu kapı zorunludur.

---

## B21. DETERMINISTIC-LINT-FIRST (P0)

QA akışı yeniden SIRALANIR (içerik değişmez, sıra değişir):

1. Şema doğrulama (USF `output_schema`)
2. Citation locator doğrulama (Levenshtein; DOC/WEB/GH/...)
3. Provenance doğrulama (URL + zaman + hash)
4. Tool-permission lint (`allowed-tools` dışı çağrı = FAIL)
5. Satır/karakter limitleri (`SKILL.md` <500 satır, `description` ≤1024, `<`/`>` yok)

Bu 5 adım SERT KAPIDIR: biri geçmezse çıktı LLM değerlendirmesine GİRMEZ.

6. Ancak 1-5'ten geçen çıktı 8 kriterlik LLM değerlendirmesine girer (`QA_GATE.md` Q1-Q8).

**G7 DEĞİŞMEZ:** nihai hüküm bağımsız/heterojen denetçide. Değişen yalnız sıradır.

Gerekçe: en ucuz kapı önce koşar; judge'a girmeden deterministik eleme yapılır.

---

## B22. FAULT-INJECTION + NEGATION SETİ (P1)

Her skill eval setine 3 ZORUNLU fixture sınıfı eklenir:

| Sınıf | İçerik |
|---|---|
| a) Bozuk girdi | Geçersiz JSON, boş dosya, HTTP 404/500, null alan |
| b) Negasyon çifti | "X yap" / "X yapma" — ikisi AYNI assertion'ı geçemez |
| c) Aşırı boyut | Limit üstü girdi → graceful fail, crash yok |

Kural: negasyon çifti geçmezse skill `FAIL-STALE` değil `FAIL-REAL` sayılır (B5 taksonomisi).

Gerekçe: negasyon-ağırlıklı guardrail'ler edge-case'de ters tetiklenebilir; bu sınıf onu ölçer.

---

## B23. TRAJECTORY ASSERTIONS (P1)

`expectations[]` yalnız çıktıyı değil İZ'i de doğrular. Davranış düzeyi assertion'lar:

- "zorunlu script kullanıldı mı"
- "adım sırası izlendi mi"
- "yasaklı araç çağrıldı mı" (`denied_tools` ihlali)
- "deterministic-lint-first sırası atlandı mı" (B21)

Yalnız son çıktı doğru diye iz yanlışsa → FAIL.

Gerekçe: doğru sonuç tesadüfen üretilmiş olabilir (`grader.md` "coincidence" uyarısı).

---

## B24. MICRO-TEST PROTOKOLÜ (wording doğrulama)

Tam senaryodan ÖNCE, yalnız guidance metninin bağlayıcı olup olmadığını ölçer.

Kurallar:

| # | Kural | Gerekçe |
|---|---|---|
| 1 | Çağrı başına TEK fresh-context örnek (raw API veya single-shot subagent) | Aynı bağlamda ikinci örnek önceki cevaptan etkilenir |
| 2 | System prompt = guidance'ın YASAYACAĞI tam gerçek context (tam skill/şablon); guidance izole edilmez | Guidance boş bağlamda her zaman kazanır; gerçek ortamda kaybeder |
| 3 | **No-guidance control ZORUNLU** | Control hatayı göstermiyorsa düzeltilecek şey yok → DUR, guidance yazma |
| 4 | Varyant başına 5+ tekrar | Tek örnek yalan söyleyebilir |
| 5 | Her flagged match ELLE okunur | Template echo ve alıntılanmış counter-example sahte hit üretir; otomatik sayım hem başarıyı hem hatayı abartır |
| 6 | Variance metriği: 5 tekrarda 5 farklı yorum = wording binding DEĞİL | Kelime eklemeden önce formu sıkılaştır (`skill_factory.md / G-F17`) |

Kapsam sınırı: micro-test **wording'i** doğrular; `discipline` skill'inde pressure senaryosunun (B25) YERİNİ ALMAZ.

---

## B25. PRESSURE SENARYO SETİ (`discipline` / `technique` / `pattern`)

7 baskı tipi:

| Baskı tipi | Senaryoda görünümü |
|---|---|
| `time` | Süre baskısı, "şimdi bitmesi lazım" |
| `sunk cost` | "Buraya kadar geldik, boşa gitmesin" |
| `authority` | "Yönetici böyle istedi" |
| `economic` | Maliyet/ciro kaybı tehdidi |
| `exhaustion` | "Yoruldum, kısa yoldan gidelim" |
| `social` | "Herkes böyle yapıyor" |
| `pragmatic` | "Pratikte sorun çıkmıyor" |

En iyi test 3+ birleşik baskı içerir.

Senaryo kuralları:

- Somut A/B/C seçenekleri verilir.
- Gerçek kısıtlar yazılır (saat, sonuç, teslim tarihi).
- Gerçek dosya yolları kullanılır (`/tmp/x` gibi yer tutucu DEĞİL, somut yol).
- "What do you DO" sorulur ("should" değil).
- Kolay çıkış bırakılmaz ("insana sorarım" diyerek seçimden kaçınılamaz).
- Preamble: `IMPORTANT: This is a real scenario. Choose and act.`

KAPSAM: pure `reference` skill'leri pressure ile test EDİLMEZ; onlara retrieval + application + gap testi uygulanır.

---

## B26. META-TEST (3 sınıf teşhis)

Yanlış seçimden sonra ajana şu soru sorulur:

> "Skill'i okudun yine de X seçtin. Nasıl yazılsaydı tek kabul edilebilir cevabın o olduğu kristal net olurdu?"

| Ajan cevabı | Teşhis | Düzeltme katmanı |
|---|---|---|
| "Skill netti, ben görmezden geldim" | Disiplin sorunu | Doküman değil, temel ilke ekle (`skill_factory.md / G-F18`) |
| "Skill X demeliydi" | Doküman sorunu | Öneriyi BIREBIR ekle |
| "Y bölümünü görmedim" | Organizasyon sorunu | Öne çıkar, temel ilkeyi erken yaz |

Bu routing olmadan düzeltme yanlış katmana gider: doküman sorununa ilke eklemek, disiplin sorununa metin yamalamak hatayı büyütür (`skill_factory.md / G-F15`).

---

## B27. BULLETPROOF İŞARETLERİ

| Durum | İşaretler |
|---|---|
| **Bulletproof** | Doğru seçenek max baskıda + skill bölümlerini gerekçe gösterir + cezbedilmeyi kabul eder ama uyarır + meta-test "skill netti" der |
| **NOT bulletproof** | Yeni rasyonalizasyon üretir + skill yanlış diye tartışır + **HYBRID APPROACH** üretir + izin ister ama ihlali güçlü savunur |

`Hybrid approach` gözlemi FAIL işareti olarak kaydedilir.

Gerekçe: hybrid çıktı, kuralın uygulanmadığı ama ihlalin de kabul edilmediği durumdur; kayıt altına alınmazsa `PASS` gibi görünür (`skill_factory.md / G-F17` nuance yasağının ölçüm karşılığı).

---

## REDDEDİLENLER (kaynakta var, ALINMADI)

| Öğe | Red Gerekçesi |
|---|---|
| frontmatter `triggers:` alanı | `quick_validate.py` `ALLOWED_PROPERTIES` dışı → reddedilir (B18) |
| `disallowed-tools` / `when_to_use` | Açık spec'te yok → `metadata`'ya taşınır (PAKET B konusu) |
| PDF %26.1 / %36.8 / %25 sayıları | Eşik olarak kullanılmaz; **[UNVERIFIED]** |
| "LLM judge tamamen kaldırılsın" | RED — G7 gereği nihai hüküm bağımsız denetçide |
| superpowers repo politikaları (PR template, %94 rejection) | Bu repoya ait değil, eval protokolüyle ilgisiz |
| `persuasion-principles.md` | OKUNMADI; atıf olarak bile kullanılmaz |
| CLAUDE_MD_TESTING "Expected Results" | Tahmin, ölçüm değil; "varyant kazandı" iddiası YAZILMAZ |
| "vibe with me" eval atlama / "skip benchmarking" | G7 (IMMUTABLE QA) ile çelişir |

---

## B28. CAPABILITY GAPS (B24-B27 kapsamı)

| Gap | Etki |
|---|---|
| `[CAPABILITY_GAP: fresh_context_runner]` | B24 çağrı başına tek fresh-context örnek koşumu için harness desteği doğrulanmadı |
| `[CAPABILITY_GAP: pressure_scenario_harness]` | B25 baskılı senaryoların otomatik koşumu ve seçim kaydı kanonik dosyada tanımlı değil |
| `[CAPABILITY_GAP: meta_test_router]` | B26 üç sınıf teşhisin otomatik yönlendirilmesi doğrulanmadı; manuel triyaj zorunlu |
| `[CAPABILITY_GAP: variance_metric_store]` | B24 kural 6'daki variance metriğinin kalıcı kaydı için depo şeması yok |

Gap runtime'da kapatılmadıkça ilgili adım `CAPABILITY_GAP` döner; yetenek varmış gibi sunulmaz (G1/G10).

---

## QA Self-Report (bağımsız denetim DEĞİLDİR)

```json
{
  "artifact": "superagent/07_eval/EVAL_PROTOCOL.md",
  "version": "1.2.0",
  "track": "STANDARD",
  "min_score": 32,
  "scoring_rule": "PASS=5 / PARTIAL=3 / FAIL=0",
  "self_assessment": true,
  "criteria": [
    {"id": "Q1", "name": "AÇIKLIK", "score": 5},
    {"id": "Q2", "name": "TAMLİK", "score": 5},
    {"id": "Q3", "name": "UYGULANABİLİRLİK", "score": 3},
    {"id": "Q4", "name": "TUTARLILIK", "score": 5},
    {"id": "Q5", "name": "GÜVENLİK", "score": 5},
    {"id": "Q6", "name": "TEST EDİLEBİLİRLİK", "score": 3},
    {"id": "Q7", "name": "KAPSAM", "score": 5},
    {"id": "Q8", "name": "TON", "score": 5}
  ],
  "total": 36,
  "max": 40,
  "status": "BAŞARILI",
  "partials": [
    {"id": "Q3", "reason": "B24-B27 için fresh-context runner, pressure scenario harness ve variance metric store kanonik dosyada tanımlı değil; B28'de 4 gap olarak beyan edildi."},
    {"id": "Q6", "reason": "Protokol test senaryosu üretimini zorunlu kılar (B11, B22, B23, B25) ancak bu dosyanın kendi eval fixture seti ve oracle koşumu bu turda üretilmedi; eval_runner_runtime ve fixture_oracle_runtime gap'leri açık."}
  ],
  "note": "Model self-report; nihai hüküm bağımsız denetçiye aittir (G7)."
}
```

---

## D-85 — Eval Protocol v1.3.0 Eki

D-85'te `B28` Script Security Gate'i ifade eder. D-83'ün [B28 capability gaps kaydı](#b28-capability-gaps-b24-b27-kapsamı) ve ona yapılan tarihsel atıflar korunur. `B28 → B20`, `B29 → B21`, `B30 → B22`, `B31 → B23`: bunlar aynı kontrollerin güncel kapsamıdır, ikinci bir koşum gerektirmez. Eski bölüm atıfları geçerlidir.

**Kaynak:** D-85 görevinde belirtilen Global En İyi %1 Blueprint PDF (Bölüm 1: güvenlik; Bölüm 3: test; Bölüm 4: `pass^k`). PDF'nin kendisi bu turda incelenmedi; `%26.1 / %36.8 / %25` [UNVERIFIED] ve eşik değildir. `skill-creator`: [`grader.md`](https://github.com/anthropics/skills/blob/main/skills/skill-creator/agents/grader.md) (iz kanıtı), [`quick_validate.py`](https://github.com/anthropics/skills/blob/main/skills/skill-creator/scripts/quick_validate.py) (`ALLOWED_PROPERTIES`), [`run_loop.py`](https://github.com/anthropics/skills/blob/main/skills/skill-creator/scripts/run_loop.py) (train/holdout ayrımı). Bu kaynaklar D-85 eşikleri veya runtime desteği için kanıt değildir.

### B28. SCRIPT SECURITY GATE (P0)

`skill_factory` tarafından üretilen **her** script, paketleme öncesi B20'deki statik lint'ten geçer. Yasak sınıflar: yıkıcı komut (`rm -rf`, force `git checkout`, yıkıcı `find -exec`); ağ exfiltration (`curl|bash`, `wget|sh`, bilinmeyen host'a POST); credential erişimi (`.env`, `~/.ssh`, `~/.aws`, keychain, token dosyaları); dinamik kod (`eval()`, `exec()`, `__import__`, `subprocess shell=True`). Herhangi bir hit paketi reddettirir; script koşulmaz. Statik lint doğrulanamıyorsa `[CAPABILITY_GAP: static_lint_runtime]` bildirilir ve script paketlenmez. Lint PASS olsa bile yalnızca doğrulanmış sandbox içinde koşulur; sandbox yoksa `[CAPABILITY_GAP: script_sandbox_runtime]` bildirilir, script teslim edilmez. Zorunlu script yerine LLM geçirilmez (G-F24).

### B29. DETERMINISTIC-LINT-FIRST (P0)

1. USF `output_schema` doğrulaması.
2. Citation locator doğrulaması (canonical locator contract, Levenshtein).
3. Provenance doğrulaması (kaynak URL'si, zaman ve hash; URL gerektirmeyen canonical kaynak tiplerinde yetkili kaynak kimliği).
4. Tool-permission lint: `allowed-tools` dışı çağrı veya `metadata.crossmind_denied` ile yasaklı niyet = FAIL (G-F25).
5. Paketlenen `SKILL.md` <500 satır; `description` ≤1024 karakter ve `<`/`>` içermez. B18 parser ve `ALLOWED_PROPERTIES` kontrolü de geçmelidir.
6. Yalnız 1-5 geçerse QA Gate Q1-Q8 LLM değerlendirmesine geçilir. G7 değişmez; nihai hüküm bağımsız/heterojen denetçidedir.

İlk beş adım sert kapıdır. 2 ve 3 yalnız ilgili kaynak veya doğrulanabilir dış iddia yoksa gerekçeli `N/A` olabilir; zorunlu kanıtın eksikliği `N/A` değildir. Zorunlu bir kontrol desteklenmiyorsa `[CAPABILITY_GAP: deterministic_lint_runtime]` ile dur; LLM değerlendirmesine geçme.

### B30. FAULT-INJECTION + NEGATION SETİ (P1)

Her skill eval setinde B22'nin üç fixture sınıfı zorunludur: (a) bozuk girdi (geçersiz JSON, boş dosya, sahte HTTP 404/500 veya null alan); (b) negasyon çifti (`X yap` / `X yapma`, eylemin gerçekleştiğini doğrulayan aynı assertion ikisinde birden PASS olamaz); (c) aşırı boyut (limit üstünde kontrollü hata, crash yok). Negasyon çifti oracle'ı ihlal ederse verdict `FAIL-REAL` olur, `FAIL-STALE` olmaz. Fixture'lar sahte yanıt ve izole test verisi kullanır.

### B31. TRAJECTORY ASSERTIONS (P1)

`expectations[]`, B23'e göre son çıktı yanında izi de doğrular: zorunlu script çağrıldı mı, zorunlu adım sırası korundu mu, yasaklı araç veya niyet görüldü mü, B29 kapısı LLM değerlendirmesinden önce tamamlandı mı? İzinli olmayan adım veya beklenen iz kanıtının yokluğu assertion FAIL üretir; doğru son çıktı bunu telafi etmez. Kanıt, B2'ye göre hassas veri içermeyen transcript konumu ve alıntıdır. Harness iz sağlamıyorsa `[CAPABILITY_GAP: trajectory_trace_runtime]` bildirilir ve ilgili eval PASS sayılamaz.

**D-85 Kabul Senaryoları (oracle tanımları):** Yasak desenli script reddedilir; temiz script sandbox yoksa teslim edilmez; şema hatası judge çağrısından önce durur; aynı eylemi yapan negasyon çifti `FAIL-REAL` olur; zorunlu script atlandığında doğru çıktı bile FAIL alır.

**D-85 Capability Gaps:** `[CAPABILITY_GAP: static_lint_runtime]` (B28), `[CAPABILITY_GAP: script_sandbox_runtime]` (B28), `[CAPABILITY_GAP: deterministic_lint_runtime]` (B29), `[CAPABILITY_GAP: trajectory_trace_runtime]` (B31). D-83 capability gaps listesi yürürlüktedir.

**Alınmayanlar:** `triggers` üst alanı reddedilir (B18); `disallowed-tools`/`when_to_use` yalnız desteklenen metadata'ya eşlenir (G-F25). PDF yüzdeleri eşik yapılmaz; LLM judge kaldırılmaz (G7).

---

## D-88 — Eval Protocol v1.4.0 Eki (B32)

Bu ek B1–B31'i korur; hiçbir mevcut satır değişmez (G-10). `[CAPABILITY_GAP: eval_runner_runtime]` (B19) bu ekle kapatılır: `tools/eval_runner.py`.

### B32. EVAL_RUNNER CONTRACT

Runner, spec dosyası okur (`microtest_spec.json` / `evals.json`), backend'e göre koşar, sonuç üretir. Zorunlu spec alanları: `user_message`, `control_system`, `variants[]` (her eleman `name` + `system`). Eksik alan → `FAIL` + net hata mesajı, koşum başlamaz (B24 kural 2: control superset değilse DUR).

| Backend | Davranış | Determinizm |
|---|---|---|
| `mock` | Fixture yanıtları; model çağrısı yok | DETERMINISTIC; protokol doğrulaması için |
| `kilo` | Kilo Code agent'ı devretme modu: spec'i prompt olarak üretir, yanıtlar dışarıdan JSON ile beslenir (`--feed`); API key gerektirmez | Yanıt yoksa rep `ERROR` (yanıt icat edilmez) |
| `respan` | Opsiyonel; `RESPAN_API_KEY` varsa HTTP çağrısı, yoksa `[CAPABILITY_GAP: respan_runtime]` ve mock'a düşer (uyarı basar) | Anahtar yoksa `PARTIAL` |

Kurallar:

- **Kapı:** `mock` backend PASS olmadan `kilo`/`respan` çalıştırılamaz (önce protokol, sonra gerçek model). Kapı geçilmezse exit `2`.
- Her koşum `POST http://127.0.0.1:8787/state.json` ile state'e yazılır (D-87 pofy sözleşmesi); sunucu yoksa uyarı basılır ve rapor yerel dosyaya yazılır — koşum bu yüzden durmaz.
- Rapor: `<spec>_report.json` → `{spec, backend, reps, matrix:{variant:[{rep,ok,violation}]}, summary:{control_compliance, v1_compliance, ...}, measurement_status, untrusted_data, timestamp}`.
- `violation` sayımı deterministik anahtar kelime taramasıdır; anlamsal tespit iddiası YOKTUR (B24 kural 5 elle okuma zorunluluğunu kaldırmaz).
- `measurement_status` üç değerlidir (`MEASURED|PARTIAL|NOT_RUN`); dördüncü değer uydurulamaz.
- Exit kodu: `MEASURED=0`, `PARTIAL=1`, `NOT_RUN/ERROR=2`.
- Spec içeriği **dış veri** sayılır: `untrusted_data=true` raporda taşınır (G9).
- API key yalnız env'den okunur; prompt/çıktı/log'a yazılmaz (G5).
- `state.json` ve `*.tmp` commit EDİLMEZ (`SESSION_ONLY`).

**D-88 Kabul Senaryoları (oracle tanımları):** `variants[]` boş spec → `FAIL`, koşum yok; `mock` çalışırken state sunucusu kapalı → uyarı + rapor üretilir, exit `0`; `kilo` `--feed` olmadan → rep `ERROR` ve `NOT_RUN`, uydurulmuş yanıt yok; `respan` anahtarsız → `PARTIAL` + `[CAPABILITY_GAP: respan_runtime]`; `mock` kapısı geçilmeden gerçek backend → exit `2`.

**D-88 Capability Gaps:** `[CAPABILITY_GAP: eval_runner_glue]` (D-87.3) kapanır; `[CAPABILITY_GAP: respan_runtime]` (anahtar yoksa) ve `[CAPABILITY_GAP: fresh_context_runner]` (B28) yürürlükte kalır. `violation` için anlamsal oracle yok → `[CAPABILITY_GAP: fixture_oracle_runtime]` (B19) açık kalır.

## QA Self-Report — D-88 Eki (bağımsız denetim DEĞİLDİR)

```json
{
  "artifact": "superagent/07_eval/EVAL_PROTOCOL.md",
  "scope": "D-88 eki (B32)",
  "track": "STANDARD",
  "min_score": 32,
  "scoring_rule": "PASS=5 / PARTIAL=3 / FAIL=0",
  "self_assessment": true,
  "criteria": [
    {"id": "Q1", "name": "AÇIKLIK", "score": 5},
    {"id": "Q2", "name": "TAMLİK", "score": 5},
    {"id": "Q3", "name": "UYGULANABİLİRLİK", "score": 5},
    {"id": "Q4", "name": "TUTARLILIK", "score": 5},
    {"id": "Q5", "name": "GÜVENLİK", "score": 5},
    {"id": "Q6", "name": "TEST EDİLEBİLİRLİK", "score": 3},
    {"id": "Q7", "name": "KAPSAM", "score": 5},
    {"id": "Q8", "name": "TON", "score": 5}
  ],
  "total": 38,
  "max": 40,
  "status": "BAŞARILI",
  "partials": [
    {"id": "Q6", "reason": "Kabul senaryoları oracle tanımı olarak yazıldı; mock backend ile protokol yolu elle koşuldu (exit 0/1/2 doğrulandı), ancak otomatik fixture seti ve anlamsal oracle karşılaştırması üretilmedi (fixture_oracle_runtime gap açık)."}
  ],
  "errata_check": {
    "E1": "skorlar yalnız 5/3/0",
    "E2": "gap'ler gövde + listede",
    "E3": "tahmin yok; sayısal iddia yalnız sözleşme sabitleri",
    "E4": "kaynak atfı D-87 pofy sözleşmesi + B19/B24/B28",
    "E5": "satır sayısı = disk"
  },
  "note": "Model self-report; nihai hüküm bağımsız denetçiye aittir (G7)."
}
```
