# D1-D13 KANIT MATRISI

## D1 Mimari/orkestrasyon (agirlik 0,10)

**Rubrik tanimi:** Brief, raporu kullanıcının elindeki ayrı bir rapor olarak tanımlar (`superagent/03_briefs/D-177_BRIEF.md:12`) ve bu boyutu "Mimari/orkestrasyon" olarak listeler (`superagent/03_briefs/D-177_BRIEF.md:61`); bu bölüm yalnız doğrulanabilir kanıt indeksidir (`superagent/03_briefs/D-177_BRIEF.md:52`).

**Kanit:**
- `tools/agent_loop.py:3` — harness akışında budget, guard, policy, approval, execute ve verification adımları birlikte tanımlı.
- `tools/office_dispatch.py:2` — dispatcher, VERIFIER sonrası COMMITTER zincirini tanımlar.
- `tools/fleet.py:2` — coordinator, worker sözleşmesi, worktree izolasyonu ve CDC lite katmanını tanımlar.
- `superagent/ROADMAP_EXECUTION_PLAN.md:15` — model çağrıları için L0-L5 gateway katmanlarını tanımlar.
- `komut: python3 tools/office_dispatch.py --self-test` — exit 0 beklenir; modül CI regresyonunda `scripts/ci_regression.txt:3` ile izlenir.

**YOK:**
- `tools/fleet.py:6` — capability gap listesinde real_worker_execution ve remote_federation yazıyor; bağımsız production çalıştırma kanıtı bu depoda sunulmuyor.

## D2 Bellek/baglam (agirlik 0,07)

**Rubrik tanimi:** Brief, raporu kullanıcının elindeki ayrı bir rapor olarak tanımlar (`superagent/03_briefs/D-177_BRIEF.md:12`) ve bu boyutu "Bellek/baglam" olarak listeler (`superagent/03_briefs/D-177_BRIEF.md:61`); bu bölüm yalnız doğrulanabilir kanıt indeksidir (`superagent/03_briefs/D-177_BRIEF.md:52`).

**Kanit:**
- `tools/memory.py:3` — memory katmanında load, append-only save ve SESSION_ONLY silme davranışları tanımlı.
- `tools/memory.py:45` — provenance şeması eksik veya geçersiz olduğunda kayıt BLOCKED durumuna düşer.
- `tools/memory_recall.py:2` — zaman-geçerli durable memory recall ve enjeksiyon bütçesi tanımlı.
- `tools/memory_recall.py:18` — SQLite şeması `memories` tablosunu `created_at TEXT NOT NULL` alanıyla başlatır.
- `tools/compaction_policy.py:68` — credential içeren veri compression'a alınmaz.
- `komut: python3 tools/memory_recall.py --self-test` — exit 0 beklenir; asgari OK eşiği `scripts/ci_regression.txt:8` içinde yazılı.

**YOK:**
- `external_refs/REJECTED_PATTERNS.md:8` — embedding tabanlı vektör arama bilerek reddedilmiş; yerine BM25 kullanımı `external_refs/REJECTED_PATTERNS.md:9` satırında yazılı.

## D3 Tool/skill (agirlik 0,08)

**Rubrik tanimi:** Brief, raporu kullanıcının elindeki ayrı bir rapor olarak tanımlar (`superagent/03_briefs/D-177_BRIEF.md:12`) ve bu boyutu "Tool/skill" olarak listeler (`superagent/03_briefs/D-177_BRIEF.md:61`); bu bölüm yalnız doğrulanabilir kanıt indeksidir (`superagent/03_briefs/D-177_BRIEF.md:52`).

**Kanit:**
- `superagent/05_skills/SKILL_REGISTRY.md:12` — skill envanteri skill_id, dosya, version, track, form ve measurement_status kolonlarını tanımlar.
- `superagent/05_skills/SKILL_REGISTRY.md:21` — her skill için spec, evals ve son rapor artefaktları ayrı tabloda bağlanır.
- `tools/skill_lint.py:2` — skill_lint şablon lint'i ve evals iskeleti üretir; LLM çağrısı yasaktır.
- `tools/skill_lint.py:70` — evals_stub yalnız iskelet üretir ve koşumu eval_runner'a bırakır.
- `tools/approvals.py:15` — varsayılan tool registry, araç kayıtlarını approval/reversible/read_only bayraklarına eşler.
- `komut: python3 tools/skill_lint.py --self-test` — exit 0 beklenir; asgari OK eşiği `scripts/ci_regression.txt:10` içinde yazılı.

**YOK:**
- `superagent/05_skills/SKILL_REGISTRY.md:82` — registry_automation gap'i, skill frontmatter'ından otomatik envanter çıkarma aracı olmadığını beyan eder.

## D4 Guvenilirlik (agirlik 0,13)

**Rubrik tanimi:** Brief, raporu kullanıcının elindeki ayrı bir rapor olarak tanımlar (`superagent/03_briefs/D-177_BRIEF.md:12`) ve bu boyutu "Guvenilirlik" olarak listeler (`superagent/03_briefs/D-177_BRIEF.md:61`); bu bölüm yalnız doğrulanabilir kanıt indeksidir (`superagent/03_briefs/D-177_BRIEF.md:52`).

**Kanit:**
- `scripts/ci_verify.sh:2` — ubuntu CI doğrulayıcısı regresyon self-testleri, CORS, JS sözdizimi, journal SHA ve kapı testlerini birlikte tanımlar.
- `scripts/ci_verify.sh:24` — regresyon listesi `modul asgari_OK` biçiminde okunur.
- `scripts/ci_regression.txt:17` — regresyon listesi `eval_task_runner 15` eşik satırını içerir.
- `.github/workflows/verify.yml:25` — ubuntu job tanımlı.
- `.github/workflows/verify.yml:37` — windows job tanımlı.
- `tools/office_bridge.py:71` — payload hatası yakalanıp 500 JSON cevabına dönüştürülür.
- `scripts/verifier_copy_check.py:4` — şablon-türevi verifier dosyaları şablonun karar numarası ikame edilmiş çıktısıyla bayt bayt karşılaştırılır.
- `scripts/verifier_copy_check.py:71` — kopya beklenen bayt dizisiyle aynıysa `same += 1` çalışır.
- `komut: python3 scripts/ci_gate.py --self-test` — exit 0 beklenir; CI içinde `scripts/ci_verify.sh:37` üzerinden çağrılır.
- `komut: python3 scripts/verifier_copy_check.py` — exit 0 ve COPY_CHECK PASS beklenir; CI içinde `scripts/ci_verify.sh:50` üzerinden çağrılır.

**YOK:**
- `superagent/ROADMAP_EXECUTION_PLAN.md:60` — production dağıtımı ve kalıcı altyapı kurulumu kapsam dışı bırakılmış; production güvenilirlik kanıtı bu depoda üretilmiyor.

## D5 Guvenlik/izolasyon (agirlik 0,13)

**Rubrik tanimi:** Brief, raporu kullanıcının elindeki ayrı bir rapor olarak tanımlar (`superagent/03_briefs/D-177_BRIEF.md:12`) ve bu boyutu "Guvenlik/izolasyon" olarak listeler (`superagent/03_briefs/D-177_BRIEF.md:62`); bu bölüm yalnız doğrulanabilir kanıt indeksidir (`superagent/03_briefs/D-177_BRIEF.md:52`).

**Kanit:**
- `tools/office_control.py:2` — niyet konsolu keyfi shell yerine sabit komut şablonlarına bağlanır.
- `tools/office_control.py:12` — control plane yalnız 127.0.0.1 ve sabit viewer origin'i ile tanımlı.
- `tools/office_control.py:16` — SAFE_RE, shell metakarakterlerini reddeden mesaj alfabesini tanımlar.
- `tools/office_control.py:79` — commit intent'i önce gate çağrısı yapar.
- `tools/role_gate.py:64` — rol için izinli olmayan action `action_not_permitted` reddi üretir.
- `tools/role_gate.py:77` — builder ile committer aynı aktörse actor_separation reddi üretilir.
- `tools/approvals.py:82` — seçilen kuralın decision değeri `EXIT` eşlemesiyle deterministik exit koduna dönüştürülür.
- `tools/office_bridge.py:4` — bridge için yazma, uzak bind ve static dosya servisi yoktur.
- `komut: python3 tools/role_gate.py --self-test` — exit 0 beklenir; asgari OK eşiği `scripts/ci_regression.txt:4` içinde yazılı.

**YOK:**
- `AGENTS.md:40` — branch protection açık değilse kuralların yalnız ajan disipliniyle uygulandığı capability gap olarak yazılı.

## D6 Gozlemlenebilirlik (agirlik 0,09)

**Rubrik tanimi:** Brief, raporu kullanıcının elindeki ayrı bir rapor olarak tanımlar (`superagent/03_briefs/D-177_BRIEF.md:12`) ve bu boyutu "Gozlemlenebilirlik" olarak listeler (`superagent/03_briefs/D-177_BRIEF.md:62`); bu bölüm yalnız doğrulanabilir kanıt indeksidir (`superagent/03_briefs/D-177_BRIEF.md:52`).

**Kanit:**
- `tools/office_stream.py:2` — office events için tek append-only olay akışı ve salt-okuyucu kanban tanımlı.
- `tools/office_stream.py:21` — Event dataclass seq, ts, decision_id, task_id ve role alanlarını taşır.
- `tools/office_stream.py:64` — append akışında validate çağrısı yapılır ve sonuç `ok`/`why` değişkenlerine alınır.
- `tools/office_stream.py:81` — bozuk JSON satırı BLOCKED sentinel olarak eklenir ve `continue` ile okuma sürer.
- `tools/tracing.py:5` — run_start, model_call, tool_call ve run_end iz türleri tanımlı.
- `tools/office_bridge.py:24` — health cevabı journal yolu ve olay sayısıyla üretilir.
- `komut: python3 tools/office_stream.py --self-test` — exit 0 beklenir; asgari OK eşiği `scripts/ci_regression.txt:2` içinde yazılı.

**YOK:**
- `tools/office_stream.py:227` — multi_writer_lock capability gap'i, paralel iki sürecin seq atlayabileceğini beyan eder.

## D7 Eval/QA (agirlik 0,08)

**Rubrik tanimi:** Brief, raporu kullanıcının elindeki ayrı bir rapor olarak tanımlar (`superagent/03_briefs/D-177_BRIEF.md:12`) ve bu boyutu "Eval/QA" olarak listeler (`superagent/03_briefs/D-177_BRIEF.md:62`); bu bölüm yalnız doğrulanabilir kanıt indeksidir (`superagent/03_briefs/D-177_BRIEF.md:52`).

**Kanit:**
- `tools/eval_task_runner.py:2` — eval_task_runner yalnız mock kolu olan bir görev seti koşucusu iskeletidir.
- `tools/eval_task_runner.py:5` — mock kayıtlarında durum NOT_RUN yazılır.
- `tools/eval_task_runner.py:60` — rubrik ihlali denetimi görev nesnesindeki `rubrik` alanını okur.
- `tools/independent_audit.py:2` — independent_audit deterministik bağımsız denetim aracıdır.
- `tools/independent_audit.py:3` — K1 commit, K2 karar satırı, K3 self-test, K4 satır limiti ve K5 donmuş dosya kontrolleri tanımlı.
- `superagent/05_skills/SKILL_REGISTRY.md:29` — measurement_status beyan kuralı ayrı başlıkta tanımlı.
- `komut: python3 tools/eval_task_runner.py --self-test` — exit 0 beklenir; asgari OK eşiği `scripts/ci_regression.txt:17` içinde yazılı.

**YOK:**
- `tools/eval_task_runner.py:6` — canlı model çağrısı ve ağ erişimi bilinçli olarak yoktur; production eval kanıtı bu araçta üretilmez.

## D8 Human control (agirlik 0,07)

**Rubrik tanimi:** Brief, raporu kullanıcının elindeki ayrı bir rapor olarak tanımlar (`superagent/03_briefs/D-177_BRIEF.md:12`) ve bu boyutu "Human control" olarak listeler (`superagent/03_briefs/D-177_BRIEF.md:62`); bu bölüm yalnız doğrulanabilir kanıt indeksidir (`superagent/03_briefs/D-177_BRIEF.md:52`).

**Kanit:**
- `AGENTS.md:18` — COMMITTER rolü kullanıcıya atanmıştır.
- `AGENTS.md:21` — PASS yalnız CI yeşil kanıtıyla ilan edilir; yerel gate veya denetim koşulmaz.
- `AGENTS.md:33` — merge koşulu son committe üç verify job'unun yeşil ve dalın base ile güncel olmasıdır.
- `AGENTS.md:34` — tüm merge'ler kullanıcıya aittir; Devin hiçbir PR'ı merge etmez.
- `tools/approvals.py:18` — approval decision variants arasında Denied, TimedOut ve Abort bulunur.
- `tools/role_gate.py:77` — actor_separation denetimi builder ile committer ayrımını zorlar.
- `komut: python3 tools/approvals.py --self-test` — exit 0 beklenir; asgari OK eşiği `scripts/ci_regression.txt:14` içinde yazılı.

**YOK:**
- `tools/approvals.py:5` — approval_timeout capability gap'i, süre yapılandırılamadığını beyan eder.

## D9 Maliyet/perf (agirlik 0,06)

**Rubrik tanimi:** Brief, raporu kullanıcının elindeki ayrı bir rapor olarak tanımlar (`superagent/03_briefs/D-177_BRIEF.md:12`) ve bu boyutu "Maliyet/perf" olarak listeler (`superagent/03_briefs/D-177_BRIEF.md:63`); bu bölüm yalnız doğrulanabilir kanıt indeksidir (`superagent/03_briefs/D-177_BRIEF.md:52`).

**Kanit:**
- `superagent/02_ai_gateway/cost_latency_budgets.yaml:37` — vendor cost alanlarının USER_PROVIDED ve UNVERIFIED olduğu yazılı.
- `superagent/02_ai_gateway/cost_latency_budgets.yaml:83` — per-task token cap alanı `USER_PROVIDED [UNVERIFIED]` olarak tanımlı.
- `superagent/02_ai_gateway/cost_latency_budgets.yaml:94` — fiyat ve telemetri gelene kadar alarm eşiklerinin pasif olduğu yazılı.
- `superagent/02_ai_gateway/cost_latency_budgets.yaml:101` — OPT-1 semantic cache hit savings stratejisi tanımlı.
- `superagent/02_ai_gateway/semantic_cache_contract.yaml:82` — cache hit ifadesi security scan PASS koşulunu AND zincirine bağlar.
- `tools/compaction_policy.py:56` — compress fonksiyonu mode, allow_lossy, source ve kind parametreleriyle tanımlı.
- `komut: python3 tools/compaction_policy.py --self-test` — exit 0 beklenir; asgari OK eşiği `scripts/ci_regression.txt:7` içinde yazılı.

**YOK:**
- `superagent/02_ai_gateway/cost_latency_budgets.yaml:27` — fiyat verisi olmadan CST-01 ve CST-03 hesaplanamaz; ölçülmüş gerçek maliyet artefaktı yoktur.

## D10 Tasinabilirlik (agirlik 0,06)

**Rubrik tanimi:** Brief, raporu kullanıcının elindeki ayrı bir rapor olarak tanımlar (`superagent/03_briefs/D-177_BRIEF.md:12`) ve bu boyutu "Tasinabilirlik" olarak listeler (`superagent/03_briefs/D-177_BRIEF.md:63`); bu bölüm yalnız doğrulanabilir kanıt indeksidir (`superagent/03_briefs/D-177_BRIEF.md:52`).

**Kanit:**
- `AGENTS.md:98` — birincil ortam Windows 11 ve PowerShell 5.1 olarak tanımlı.
- `AGENTS.md:100` — Linux ajanlarında koşulabilen self-test, CORS ve JS syntax komutları tanımlı.
- `.github/workflows/verify.yml:26` — ubuntu job çalıştırıcısı `ubuntu-24.04` olarak tanımlı.
- `.github/workflows/verify.yml:38` — windows job çalıştırıcısı `windows-2025` olarak tanımlı.
- `scripts/ci_verify.sh:18` — ubuntu doğrulayıcısı Python sürümünü denetler.
- `scripts/ci_verify.sh:20` — ubuntu doğrulayıcısı Node sürümünü denetler.
- `test: ubuntu` — `.github/workflows/verify.yml:25` içinde tanımlı.
- `test: windows` — `.github/workflows/verify.yml:37` içinde tanımlı.

**YOK:**
- `.github/workflows/verify.yml:25` — workflow'da ubuntu job tanımlı; `.github/workflows/verify.yml:37` ile birlikte yalnız ubuntu ve windows işletim sistemi job'ları görünür, macOS job artefaktı bu workflow'da yoktur.

## D11 DX/operasyon (agirlik 0,05)

**Rubrik tanimi:** Brief, raporu kullanıcının elindeki ayrı bir rapor olarak tanımlar (`superagent/03_briefs/D-177_BRIEF.md:12`) ve bu boyutu "DX/operasyon" olarak listeler (`superagent/03_briefs/D-177_BRIEF.md:63`); bu bölüm yalnız doğrulanabilir kanıt indeksidir (`superagent/03_briefs/D-177_BRIEF.md:52`).

**Kanit:**
- `scripts/ofis_ac.ps1:1` — OFIS_AC bridge, viewer ve kontrol servislerini tek çift-tık akışında başlatır.
- `scripts/ofis_doktor.ps1:1` — OFIS_DOKTOR ölçüm, teşhis ve çözümü tek komutta toplar.
- `scripts/ofis_doktor.ps1:24` — ölçümlerden sonra ayrı bir TESHIS bölümü başlatılır.
- `scripts/on_kontrol.ps1:2` — on_kontrol commit sonrası ve push öncesi koşulan salt-okur sarmalayıcıdır.
- `tools/teslim_plan.py:2` — teslim_plan teslim edilecek yolları salt-okur hesaplar ve doğrular.
- `tools/yerel_kapi.py:2` — yerel_kapi yerel ajan commit'ini pre-commit hook'undan denetler.
- `komut: python3 tools/teslim_plan.py --self-test` — exit 0 beklenir; asgari OK eşiği `scripts/ci_regression.txt:15` içinde yazılı.

**YOK:**
- `superagent/ROADMAP_EXECUTION_PLAN.md:91` — operasyon fazı `⏳` durumunda; `alerting_incident_postmortem.md` ve `dashboard_spec.md` bu fazın planlanan artefaktları olarak listelenir.

## D12 Yonetisim/uyum (agirlik 0,04)

**Rubrik tanimi:** Brief, raporu kullanıcının elindeki ayrı bir rapor olarak tanımlar (`superagent/03_briefs/D-177_BRIEF.md:12`) ve bu boyutu "Yonetisim/uyum" olarak listeler (`superagent/03_briefs/D-177_BRIEF.md:63`); bu bölüm yalnız doğrulanabilir kanıt indeksidir (`superagent/03_briefs/D-177_BRIEF.md:52`).

**Kanit:**
- `superagent/00_charter/DECISION_LOG.md:5` — karar tablosu soru, karar, uygulanan durum ve etki kolonlarını tanımlar.
- `superagent/00_charter/DECISION_LOG.md:51` — D-09 kararı provenance ve price_data disiplinini kayda bağlar.
- `superagent/manifests/open_findings_register.json:21` — register kaynakları arasında roadmap şablonu listelenir.
- `superagent/manifests/open_findings_register.json:25` — yarım kalan işin açık finding sayılacağı ve kapanışın kanıtla olacağı yazılı.
- `UNVERIFIED_CLAIMS.md:3` — doğrulanmamış iddiaların otomatik yüklenmediği yazılı.
- `AGENTS.md:125` — dış repolardan kod kopyalanmaz; yalnız sözleşme, şema ve desen çıkarılır.
- `AGENTS.md:126` — lisans doğrulaması LICENSE dosyasından yapılır ve CC BY-NC içerik yasaktır.
- `komut: python3 scripts/review_precheck.py --self-test` — exit 0 beklenir; CI içinde `scripts/ci_verify.sh:47` üzerinden çağrılır.

**YOK:**
- `README.md:42` — OF-009 satırı lead-gen PII ve outreach için hukuk/uzman incelemesini açık iş olarak listeler.

## D13 Ekosistem/dayaniklilik (agirlik 0,04)

**Rubrik tanimi:** Brief, raporu kullanıcının elindeki ayrı bir rapor olarak tanımlar (`superagent/03_briefs/D-177_BRIEF.md:12`) ve bu boyutu "Ekosistem/dayaniklilik" olarak listeler (`superagent/03_briefs/D-177_BRIEF.md:64`); bu bölüm yalnız doğrulanabilir kanıt indeksidir (`superagent/03_briefs/D-177_BRIEF.md:52`).

**Kanit:**
- `superagent/02_ai_gateway/vendor_lock_in_risk_register.md:20` — vendor portföyü ve OpenRouter fallback havuzu kayıt altına alınmış.
- `superagent/02_ai_gateway/vendor_lock_in_risk_register.md:39` — vendor kayıt tablosu license, residency, geopolitical, api stability, fallback ve lock-in kolonlarını içerir.
- `superagent/02_ai_gateway/vendor_lock_in_risk_register.md:52` — mitigation_matrix başlığı tanımlı.
- `superagent/02_ai_gateway/model_registry.yaml:19` — model registry population_status değeri NOT_POPULATED olarak yazılı.
- `external_refs/REJECTED_PATTERNS.md:1` — alınmayan dış desenler ve gerekçeleri ayrı dosyada kayıtlı.
- `external_refs/fleet_spawn_patterns.md:15` — dış kaynak referanslarında source_repo alanı tutulur.
- `external_refs/fleet_spawn_patterns.md:19` — dış kaynak referanslarında license alanı tutulur.
- `komut: python3 tools/fleet.py --self-test` — exit 0 beklenir; asgari OK eşiği `scripts/ci_regression.txt:13` içinde yazılı.

**YOK:**
- `superagent/02_ai_gateway/vendor_lock_in_risk_register.md:79` — local_model ve live_telemetry capability gap'leri açıkça yazılı; lokal temel model ve canlı telemetri kanıtı yoktur.
