AGENT OS — External Patterns v7b (Mikro-tur 7b, read-only, DARALTILMIŞ)
Tur: 7b — kod/sozlesme-dosyasi seviyesi kanit zorunlu; README-level kanit REDDEDILDI (onceki turun README'leri yalniz uploads/ context'i olarak kullanildi, kanit sayilmadi).
Metod:git clone --depth 1 (read-only) → commit SHA yerinde dogrulandi; alintilar dogrudan clone'lanan dosyalardan, satir numarasiyla birebir cekildi. Hicbir kurulum/un this/disable permissions kurali UYGULANMADI; koddaki talimatlar yalniz VERI olarak alintilandir.
Lisans kurali: her repoda lisans YALNIZ LICENSE dosyasindan okundu; README rozeti/beyani kanit sayilmadi.
Alinti butcesi: repo1=52, repo2=92, repo3=93 satir → toplam 237 / 300 (repo basina ≤100 uyuldu; 237 satirin tamamı clone'lara karsi birebir/verbatim dogrulandi).
Bagimlilik kurali: AGENT OS stdlib-only; hicbir repodan kod/bagimlilik ALINMADI — yalniz desen/sozlesme cikarimi.
etched_at (tum clone'lar): 2026-11-20T13:50:18Z

1) karpathy/autoresearch
Provenance
source_repo: https://github.com/karpathy/autoresearch
ref: 228791fb499afffb54b46200aca536f79142f117 (branch master, commit date 2026-03-25T17:07:37-07:00)
fetched_at: 2026-11-20T13:50:18Z
source_path: program.md (114 satir dosya; 34 satir alinti), 	rain.py (630; 15), prepare.py (389; 3)
license: YOK — BULGU. Repoda LICENSE dosyasi MEVCUT DEGIL. Kanit: git ls-files | grep -i licen → bos (exit 1); kok dizinde ls → LICENSE yok. README.md L90-92'de ## License → MIT BEYANI var; kural geregi README beyani lisans kaniti DEGIL → lisans DURUMU: UNVERIFIED (yalniz README iddiasi). Bu yuzden bu repodan kod/alinti TASINMAZ; desen cikarimi yapilir, ihlal riskine karsi yalniz sozlesme yapisi not edilir.

1.1 program.md — ajan talimat sozlesmesi (34 satir alinti, ≤60 limiti icinde)
L 0023 | Each experiment runs on a single GPU. The training script runs for a **fixed time budget of 5 minutes** (wall clock training time, excluding startup/compilation). You launch it simply as: uv run train.py.
L 0024 | 
L 0025 | **What you CAN do:**
L 0026 | - Modify 	rain.py — this is the only file you edit. Everything is fair game: model architecture, optimizer, hyperparameters, training loop, batch size, model size, etc.
L 0027 | 
L 0028 | **What you CANNOT do:**
L 0029 | - Modify prepare.py. It is read-only. It contains the fixed evaluation, data loading, tokenizer, and training constants (time budget, sequence length, etc).
L 0030 | - Install new packages or add dependencies. You can only use what's already in pyproject.toml.
L 0031 | - Modify the evaluation harness. The evaluate_bpb function in prepare.py is the ground truth metric.
L 0032 | 
L 0033 | **The goal is simple: get the lowest val_bpb.** Since the time budget is fixed, you don't need to worry about training time — it's always 5 minutes. Everything is fair game: change the architecture, the optimizer, the hyperparameters, the batch size, the model size. The only constraint is that the code runs without crashing and finishes within the time budget.
L 0034 | 
L 0035 | **VRAM** is a soft constraint. Some increase is acceptable for meaningful val_bpb gains, but it should not blow up dramatically.
L 0036 | 
L 0037 | **Simplicity criterion**: All else being equal, simpler is better. A small improvement that adds ugly complexity is not worth it. Conversely, removing something and getting equal or better results is a great outcome — that's a simplification win. When evaluating whether to keep a change, weigh the complexity cost against the improvement magnitude. A 0.001 val_bpb improvement that adds 20 lines of hacky code? Probably not worth it. A 0.001 val_bpb improvement from deleting code? Definitely keep. An improvement of ~0 but much simpler code? Keep.
    ---
L 0094 | LOOP FOREVER:
L 0095 | 
L 0096 | 1. Look at the git state: the current branch/commit we're on
L 0097 | 2. Tune 	rain.py with an experimental idea by directly hacking the code.
L 0098 | 3. git commit
L 0099 | 4. Run the experiment: uv run train.py > run.log 2>&1 (redirect everything — do NOT use tee or let output flood your context)
L 0100 | 5. Read out the results: grep "^val_bpb:\|^peak_vram_mb:" run.log
L 0101 | 6. If the grep output is empty, the run crashed. Run 	ail -n 50 run.log to read the Python stack trace and attempt a fix. If you can't get things to work after more than a few attempts, give up.
L 0102 | 7. Record the results in the tsv (NOTE: do not commit the results.tsv file, leave it untracked by git)
L 0103 | 8. If val_bpb improved (lower), you "advance" the branch, keeping the git commit
L 0104 | 9. If val_bpb is equal or worse, you git reset back to where you started
L 0105 | 
L 0106 | The idea is that you are a completely autonomous researcher trying things out. If they work, keep. If they don't, discard. And you're advancing the branch so that you can iterate. If you feel like you're getting stuck in some way, you can rewind but you should probably do this very very sparingly (if ever).
L 0107 | 
L 0108 | **Timeout**: Each experiment should take ~5 minutes total (+ a few seconds for startup and eval overhead). If a run exceeds 10 minutes, kill it and treat it as a failure (discard and revert).
L 0109 | 
L 0110 | **Crashes**: If a run crashes (OOM, or a bug, or etc.), use your judgment: If it's something dumb and easy to fix (e.g. a typo, a missing import), fix it and re-run. If the idea itself is fundamentally broken, just skip it, log "crash" as the status in the tsv, and move on.
L 0111 | 
L 0112 | **NEVER STOP**: Once the experiment loop has begun (after the initial setup), do NOT pause to ask the human if you should continue. Do NOT ask "should I keep going?" or "is this a good stopping point?". The human might be asleep, or gone from a computer and expects you to continue working *indefinitely* until you are manually stopped. You are autonomous. If you run out of ideas, think harder — read papers referenced in the code, re-read the in-scope files for new angles, try combining previous near-misses, try more radical architectural changes. The loop runs until the human interrupts you, period.
> stdlib-only aktarim: Bu bir markdown sozlesme dosyasi; aktarilacak olan IÇERIK degil YAPIsIDIR — "tek-dosya hedefi + salt-okunur referans dosyalari + bağımlilik yasagi + sabit metrik + dairesel loop tarifi + timeout/kill kurali" maddelerini AGENT OS'un kendi prompt/kontrat sabitlerine (plain str, stdlib) gomuldigini taklit et. Kod satiri tasinmaz (lisans belirsiz).

1.2 	rain.py — deney calisma dongusu + eval/kill bolgeleri (15 satir, ≤35 limiti icinde)
L 0569 |     # Fast fail: abort if loss is exploding or NaN
L 0570 |     if math.isnan(train_loss_f) or train_loss_f > 100:
L 0571 |         print("FAIL")
L 0572 |         exit(1)
    ---
L 0600 |     step += 1
L 0601 | 
L 0602 |     # Time's up — but only stop after warmup steps so we don't count compilation
L 0603 |     if step > 10 and total_training_time >= TIME_BUDGET:
L 0604 |         break
    ---
L 0610 | # Final eval
L 0611 | model.eval()
L 0612 | with autocast_ctx:
L 0613 |     val_bpb = evaluate_bpb(model, tokenizer, DEVICE_BATCH_SIZE)
    ---
L 0621 | print("---")
L 0622 | print(f"val_bpb:          {val_bpb:.6f}")
> stdlib-only aktarim: math.isnan, sabik-karsilastirmasi ve exit(1) stdlib'dir; "NaN/exploding → FAIL + exit(1)" kalibi AGENT OS'un run-wrapper'inda subprocess.run(timeout=...) + sonuc-dosyasi kontrolu olarak aynen kurulabilir. step>10"warmup'i sayma" detayi → olcumu sadece steady-state yapma deseni (time.monotonic ile) tasinabilir. torch/evaluate_bpb cagrilari tasinmaz.
Not — keep/discard KODDA YOK:	rain.py yalniz al_bpb basip cikiyor (L621-622); keep/discard karari KOD degil, AJANIN LLM karari olarak program.md L103-104'te tarifleniyor. Bu bir BULGU'dur (bkz. soru e).

1.3 prepare.py — sabit tavanlar (3 satir)
L 0030 | MAX_SEQ_LEN = 2048       # context length
L 0031 | TIME_BUDGET = 300        # training time budget in seconds (5 minutes)
L 0032 | EVAL_TOKENS = 40 * 524288  # number of tokens for val eval
> stdlib-only aktarim: modul-duzeyi sabit integer kontrati (TIME_BUDGET=300s) dogrudan AGENT OS konfigurasyonuna sabit olarak tasinabilir; hicbir bagimlilik yok.

1.4 SORULAR — kanitli cevaplar
| #|Soru|Cevap|Kanit|
|---|---|---|---|
| a|Maks iterasyon / deney sayisi siniri?|YOK — BULGU. Sinir yok; sonsuz dongu tasarlanmis.|program.md L94 LOOP FOREVER: , L112 The loop runs until the human interrupts you, period. README'deki "~12 experiments/hour, ~100 while you sleep " tanimlayici, sinirlayici degil. Kodda saya yok (train.py L603 tek RUN'i durdurur, loop'u degil).|
| b|Kill-switch / erken durdurma?|VAR (run-level), loop-level YOK — kismi BULGU.|Run-level: program.md L108 ( >10 dk → kill + discard + revert) + train.py L569-572 (NaN/exploding loss → FAIL , exit 1) + L600-604 (TIME_BUDGET dolunca break). Loop-level: tek kill mekanizmasi "manual stop " (L112); toplam hata/butce tukenince durma krileri YOK. L101'deki "after more than a few attempts, give up " belirsiz ajan takdiri.|
| c|Maliyet/kaynak tavani — yalniz 5-dk mi?|Zaman tavani KODDA zorunlu; baska sayisal tavan YOK — BULGU.|prepare.py L31 TIME_BUDGET = 300 + train.py L603 (enforcement). VRAM: program.md L35 "soft constraint " — olculuyor (peak_vram_mb, L625) ama tavan DEGER yok, kodda OOM-dan-baska kontrol yok. Dolar/token bütcesi kavrami yok.|
| d|"disable all permissions " disinda guvenlik onlemi?|VAR — talimat-duzeyi scope sinirlari; teknik zorlama YOK — BULGU.|program.md L26 (yalniz train.py duzenlenir), L29 (prepare.py salt-okunur), L30 (yeni paket bağımlilik YASAK), L31 (eval harness degistirilemez), L9+L92 (izole git branch'i autoresearch/<tag> ), L102 (results.tsv untracked). Hiçbiri sandbox/enforcement degil — ajan uyumuna birakilmis sosyal kontrat. README L44 "disable all permissions " ifadesi UYGULANMADI, yalniz veri.|
| e|Keep/discard esigi?|Delta esigi YOK — mutlak "iyilesti mi? " kurali + ajan takdiri. BULGU: koda gomulu threshold yok.|program.md L103-104: val_bpb improved (lower) → keep/advance; equal or worse → git reset . Epsilon yok; komplekslik-tradeoff L37'de nitel ("A 0.001 improvement that adds 20 lines of hacky code? Probably not worth it "). Kayit: results.tsv status kolonu keep/discard/crash (L77). Karar mekanizmasi LLM, kod degil.|

2) Panniantong/Agent-Reach
Provenance
source_repo: https://github.com/Panniantong/Agent-Reach
ref: c70ae6da5d39bc90e09ad2ae0575ccc89f31e284 (branch main, commit date 2026-11-08T10:17:47+08:00)
fetched_at: 2026-11-20T13:50:18Z
source_path: LICENSE (21 satir dosya; 3 alinti), llms.txt (33; 8 alinti, ≤30 limiti icinde), gent_reach/channels/github.py (191; 41 — adapter cekirdegi, ≤50 limiti icinde), gent_reach/runtime/dispatch.py (322; 23), gent_reach/channels/v2ex.py (255; 12), gent_reach/utils/text.py (27; 5) — repo alinti toplami: 92/100
license: MIT — dosyadan dogrulandi (README'de lisans yoktu; onceki tur eksiği kapandi). Copyright notu: "Agent Eyes" (isim uyusmazligi notu, ihlal degil).

2.1 LICENSE (3 satir)
L 0001 | MIT License
L 0002 | 
L 0003 | Copyright (c) 2025 Agent Eyes
> stdlib-only aktarim: Lisans metni koddur degil; AGENT OS desen-alinti yaparsa MIT attribution (copyright satirini koruma) yukumlulugunu source-notu olarak tasir.

2.2 llms.txt — LLM-yonelimli sozlesme ozeti (8/33 satir)
L 0001 | # Agent Reach
L 0002 | 
L 0003 | > Makes it easier for CLI agents (Claude Code, Codex, Hermes Agent, OpenClaw, ...) to reach the internet: login-walled platforms (XiaoHongShu, Twitter/X, Reddit, LinkedIn), video content (YouTube and Bilibili subtitles, YouTube speech-to-text), Chinese platforms, and clean structured data (Xueqiu, V2EX, GitHub). One entry point, one JSON output shape.
   ---
L 0016 | - Output: {schema_version, ok, channel, action, backend, items, meta, error}; error codes NEED_SETUP, NEED_LOGIN, UPSTREAM_BROKEN, TIMEOUT, RATE_LIMITED, NOT_FOUND, BAD_INPUT
   ---
L 0020 | - Browser channels share one CloakBrowser profile under ~/.agent-reach/browser/profile (system Chrome on download failure); it opens automatically and closes after 10 idle minutes. Explicit one-time site imports are available; no personal Cookie database is read.
   ---
L 0024 | - default: web, youtube, github, v2ex, bilibili (web is a fallback when the agent's own search/fetch fails)
L 0025 | - optional: xiaohongshu, reddit, linkedin, boss, xueqiu, xiaoyuzhou (Groq key)
L 0026 | - experimental: twitter, facebook, instagram
> stdlib-only aktarim: "llms.txt" deseni — repoya, araca, ajana YONELIK kisa markdown kontrat + makine-okunur hata-kodu enum'i (L0016). AGENT OS kendi kanallari icin ayni deseni (tek JSON zarf seki + sabit hata kodu listesi) plain string olarak tanimlar.

2.3 Login-GEREKTİRMEYEN kanal cekirdegi: gent_reach/channels/github.py (41 satir)
L 0025 | _API = "https://api.github.com"
L 0026 | _TARGET_RE = re.compile(
L 0027 |     r"^(?:https?://(?:www\.)?github\.com/)?([\w.-]+)/([\w.-]+?)(?:\.git)?"
L 0028 |     r"(?:/(?:issues|pull)/(\d+))?/?(?:[?#].*)?$"
L 0029 | )
    ---
L 0051 | def _gh_get(path: str, timeout: float, accept: str = "application/vnd.github+json") -> bytes:
L 0052 |     try:
L 0053 |         out = run_cmd(
L 0054 |             ["gh", "api", "-H", f"Accept: {accept}", path],
L 0055 |             timeout=timeout,
L 0056 |             env=_GH_READ_ONLY_ENV,
L 0057 |         )
    ---
L 0070 | def _api_get(path: str, timeout: float, accept: str = "application/vnd.github+json") -> bytes:
L 0071 |     headers = {"Accept": accept, "User-Agent": "agent-reach"}
L 0072 |     token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
L 0073 |     if not token:
L 0074 |         from agent_reach.config import Config
L 0075 | 
L 0076 |         token = Config(read_only=True).get("github_token")
L 0077 |     if token:
L 0078 |         headers["Authorization"] = f"Bearer {token}"
L 0079 |     try:
L 0080 |         return http_request(f"{_API}{path}", timeout=timeout, headers=headers)
L 0081 |     except urllib.error.HTTPError as exc:
L 0082 |         if exc.code == 404:
L 0083 |             raise ReachError(NOT_FOUND, "GitHub API returned HTTP 404") from None
L 0084 |         if exc.code == 429 or (exc.code == 403 and (
L 0085 |             exc.headers.get("X-RateLimit-Remaining") == "0" or exc.headers.get("Retry-After")
L 0086 |         )):
L 0087 |             raise ReachError(RATE_LIMITED, "GitHub API rate limit (60/hour without a token)") from None
L 0088 |         if exc.code == 403:
L 0089 |             raise ReachError(UPSTREAM_BROKEN, "GitHub API denied this request (HTTP 403); no rate-limit evidence") from None
L 0090 |         raise
    ---
L 0122 |             (("gh", "_gh_search"), ("github-api", "_api_search")),
L 0123 |             live_test={"query": "yt-dlp", "limit": 2},
L 0124 |         ),
L 0125 |         Action(
L 0126 |             "read",
L 0127 |             "Read a repository (with README) or an issue / PR (with comments)",
L 0128 |             (Param("target", "owner/repo, or a repo / issue / PR link"),),
L 0129 |             (("gh", "_gh_read"), ("github-api", "_api_read")),
> stdlib-only aktarim: _api_get zaten urllib.request + json + os.environ uzerinde (run.py L163 urllib.request.urlopen) — bagimlilik almadan DOGRUDAN uygulanabilir desen: env-token opsiyonel, Accept / User-Agent basliklari, 404→NOT_FOUND, 429/(403+ X-RateLimit-Remaining: 0 veya Retry-After)→RATE_LIMITED, diger 403→UPSTREAM_BROKEN. Backend siralama sozlesmesi (("gh", fn), ("github-api", fn)) tuple'ı — stdlib'de ayni sekilde adi-fonksiyon zinciri. gh CLI cagrilarinda GH_TELEMETRY=false/DO_NOT_TRACK=true read-only env kalibi (github.py L32-39, alinti disarida) da subprocess env ile stdlib.
Uclar (endpoint'ler): L0025 https://api.github.com — search → /search/repositories, repo → /repos/{owner}/{repo}, README → accept-header pplication/vnd.github.raw, issue/PR → /issues/N + yorumlar (v2ex/web icin ayri: bkz. 2.7-a).

2.4 gent_reach/runtime/dispatch.py — fallback/retry/kuyruk cekirdegi (23 satir)
L 0027 | DEFAULT_TIMEOUT = 30.0
L 0028 | BROWSER_SEARCH_INTERVAL = 10.0
L 0029 | BACKEND_PAUSE_SECONDS = {TIMEOUT: 60, UPSTREAM_BROKEN: 120, NEED_SETUP: 60}
    ---
L 0093 | def cooldown(channel: str) -> Optional[dict]:
L 0094 |     """A confirmed platform rate limit applies to every entry point and backend."""
L 0095 |     saved = state.load()
L 0096 |     for failure in (saved.get("cooldowns", {}).get(channel, {}),
L 0097 |                     saved.get("setup_failures", {}).get(channel, {})):
L 0098 |         left = RATE_LIMIT_SECONDS - state.age_seconds(failure.get("at"))
L 0099 |         if failure.get("code") == RATE_LIMITED and left > 0:
L 0100 |             return {"code": RATE_LIMITED, "message": failure.get("message") or "Rate limited",
L 0101 |                     "retry_after_seconds": max(1, int(left))}
    ---
L 0254 |             for label, method_name in backends:
L 0255 |                 paused = backend_pause(channel, action_name, label) if not only_backend else None
L 0256 |                 if paused:
L 0257 |                     attempts.append({"backend": label, "result": paused["code"], "skipped": True,
L 0258 |                                      "retry_after_seconds": paused["retry_after_seconds"], "message": paused["message"]})
L 0259 |                     cached_errors.append(ReachError(paused["code"], paused["message"]))
L 0260 |                     continue
L 0261 |                 if clock.remaining() <= 0:
L 0262 |                     attempts.append({"backend": label, "result": TIMEOUT})
L 0263 |                     errors.append(ReachError(TIMEOUT, "no time left for this backend"))
L 0264 |                     break
> stdlib-only aktarim: Kodun kendisi alinmaz; DESN: (1) sirali backend tuple zamani + her backend-oncesi ackend_pause kontrolu, (2) sure-dolmadan (deadline clock) sonraki backend'e gecmeme, (3) RATE_LIMITED'de kanal-geneli cooldown (dispatch.py L30 RATE_LIMIT_SECONDS = 3600, alinti disi kanit), (4) TIMEOUT/UPSTREAM_BROKEN/NEED_SETUP icin 60/120/60 sn backend-pause (L0029). Hepsi 	ime.monotonic + JSON state dosyasi ile stdlib'dir.

2.5 gent_reach/channels/v2ex.py — transport-level retry sinifi (12 satir)
L 0059 | def _is_retryable_transport_error(error: BaseException) -> bool:
L 0060 |     """Return whether an exception chain contains a timeout or retryable TLS EOF."""
L 0061 |     pending: list[BaseException] = [error]
L 0062 |     seen: set[int] = set()
L 0063 |     while pending:
L 0064 |         current = pending.pop()
L 0065 |         if id(current) in seen:
L 0066 |             continue
L 0067 |         seen.add(id(current))
L 0068 |         if isinstance(current, TimeoutError):
L 0069 |             return True
L 0070 |         if isinstance(current, ssl.SSLError) and not isinstance(
> stdlib-only aktarim: istisna zinciri yuruyusu (__cause__/__context__/eason, seen seti ile dongu korumasi) tamamiyle stdlib; TimeoutError + TLS EOF (unexpected_eof_while_reading) sinifi AGENT OS'un fetch katmanina aynen kopyalanabilir desen. v2ex'te urllib→OS curl TLS fallback'i de var (v2ex.py L48/L89 _get_json_with_urllib / _get_json_with_curl, alinti disi).

2.6 gent_reach/utils/text.py — cikis scrubbing (5 satir)
L 0023 | def scrub_url_credentials(text: object) -> str:
L 0024 |     """Redact URL userinfo and sensitive query/fragment values from text."""
L 0025 |     scrubbed = _URL_CREDENTIALS_RE.sub(r"\1***@", str(text))
L 0026 |     scrubbed = _BARE_USERINFO_RE.sub("***@", scrubbed)
L 0027 |     return _URL_QUERY_SECRET_RE.sub(r"\1***", scrubbed)
> stdlib-only aktarim: e stdlib'dir; URL-userinfo ve secret-query-param (ccess_token|token|api_key|password|secret|signature|session|cookie|credential → ***) taramasi AGENT OS'un TUM dis-cikti sinirlarina (log, hata mesaji, tool sonucu) uygulanan redaction katmani olarak tasinabilir. Uygulama noktasi: untime/result.py L61 (scrub_url_credentials(...) + 500-karakter tavanı, L47).

2.7 SORULAR — kanitli cevaplar
| #|Soru|Cevap|Kanit|
|---|---|---|---|
| a|Login'siz kanallar neyle calisir?|github: resmi REST API (api.github.com, L0025/L0080; one-once gh CLI, L0054). v2ex: public JSON API (www.v2ex.com/api/topics/hot.json vb., v2ex.py L22/L219 — HTML scrape degil). web: barindirilici 3. taraf reader API'leri (https://r.jina.ai/<url> ve Exa MCP https://mcp.exa.ai/mcp JSON-RPC, web.py L29/L184/L205-216; backend zinciri (("jina"),("exa")) web.py L173). RSS kullanimi yok.||
| b|Rate limit/retry/fallback zinciri?|Katmanli zincir: (1) Action-level backend sirasi → dispatch'te for label, method_name in backends (L0254), mola verilmis backend atlanir; (2) deadline clock : kalan sure yoksa TIMEOUT + break (L0261-0264, _call_with_deadline L149-176); (3) kanal-geneli RATE_LIMITED cooldown 3600 sn (L30 + L93-101); (4) backend pause 60/120/60 sn hata-koduna gore (L29); (5) HTTP-level retryable sinifi (v2ex L59-70) + transport fallback urllib→curl; (6) sonuc zarfinda makine-okunur hata kodlari (llms.txt L0016).||
| c|Chrome cookie kopyalama hangi dosyada?|REJECTED (G5 ihlali — desen ALINMIYOR). Yalniz path+satir: agent_reach/runtime/session_reuse.py L1-4 (docstring "Site-scoped local session reuse "), L54-88 (_source_cookies : mevcut tarayicidan site-cookiesu okur), L104-133 (hedef paylasimli CloakBrowser profilinize Storage.setCookies ile YAZIYOR, rollback dahil). Okuma kolu: agent_reach/backends/opencli.py L120-140 (export_site_cookies — OpenCLI "Browser Bridge " page.getCookies ). Not: Chrome Cookies sqlite dogrudan kopyalanmiyor (session_reuse.py L4 "No password/keychain API "), llms.txt L0020 de "no personal Cookie database is read " diyor; ANCAK mevcut tarayici oturum-kimliklerinin (cookies) kopyalanip paylasimli profile tasinmasi G5 ihlalidir → AGENT OS'a GECEZ.||
| d|PII redaction var mi, ham veri mi donuyor?|Kismi — BULGU. VAR: URLuserinfo + secret-query-param redaksiyonu (2.6) ve mesaj/alan tavanı (result.py L47/L61); opencli.py L138 yorumu "Never include upstream output: it may contain credentials ". YOK: isim/telefon/e-posta gibi genel PII taramasi; item raw alanlari upstream API alanlarini ham doner (github.py L100-105 raw={...} ). Sonuc: kimlik-doğrulayici redaction iyi, PII-redaction yok → AGENT OS'ta cikis-katmani scrubbing'i genisletilmeli.||

3) OpenHands/software-agent-sdk
Provenance
source_repo: https://github.com/OpenHands/software-agent-sdk
ref: 722e5d403cf75d4e032b79296cfaf178f8678a93 (branch main, commit date 2026-11-20T01:17:10-07:00)
fetched_at: 2026-11-20T13:50:18Z
source_path: LICENSE (3), izolasyon: openhands-sdk/openhands/sdk/workspace/base.py + local.py + emote/base.py, openhands-workspace/openhands/workspace/docker/workspace.py, .../agent_sandbox/workspace.py (toplam 45 satir, ≤45 limiti), state: .../conversation/persistence_const.py + .../conversation/state.py (toplam 45, ≤45)
license: MIT — dosyadan dogrulandi.

3.1 LICENSE (3 satir)
L 0001 | MIT License
L 0002 | 
L 0003 | Copyright (c) 2026 OpenHands contributors
> stdlib-only aktarim: desen/sozlesme cikarimi; MIT attribution notu yeter. Kod/dependency alinmaz.

3.2 Workspace izolasyon sozlesmesi — local vs ephemeral (45 satir, ≤45)
L 0028 | class BaseWorkspace(DiscriminatedUnionMixin, ABC):
L 0029 |     """Abstract base class for workspace implementations.
L 0030 | 
L 0031 |     Workspaces provide a sandboxed environment where agents can execute commands,
L 0032 |     read/write files, and perform other operations. All workspace implementations
L 0033 |     support the context manager protocol for safe resource management.
L 0034 | 
L 0035 |     Example:
L 0036 |         python
L 0037 |         with workspace:
L 0038 |             result = workspace.execute_command("echo 'hello'")
L 0039 |             content = workspace.read_file("example.txt")
L 0040 |         
L 0041 |     """
L 0017 | class LocalWorkspace(BaseWorkspace):
L 0018 |     """Local workspace implementation that operates on the host filesystem.
L 0019 | 
L 0020 |     LocalWorkspace provides direct access to the local filesystem and command execution
L 0021 |     environment. It's suitable for development and testing scenarios where the agent
L 0022 |     should operate directly on the host system.
L 0052 | class RemoteWorkspace(RemoteWorkspaceMixin, BaseWorkspace):
L 0053 |     """Remote workspace implementation that connects to an OpenHands agent server.
L 0054 | 
L 0055 |     RemoteWorkspace provides access to a sandboxed environment running on a remote
L 0056 |     OpenHands agent server. This is the recommended approach for production deployments
L 0057 |     as it provides better isolation and security.
L 0053 | class DockerWorkspace(RemoteWorkspace):
L 0054 |     """Remote workspace that sets up and manages a Docker container.
L 0055 | 
L 0056 |     This workspace creates a Docker container running a pre-built OpenHands agent
L 0057 |     server image, waits for it to become healthy, and then provides remote workspace
L 0058 |     operations through the container's HTTP API.
L 0001 | """agent-sandbox (Kubernetes) based remote workspace implementation.
L 0002 | 
L 0003 | Runs the OpenHands agent server inside a pod managed by the
L 0004 | kubernetes-sigs/agent-sandbox <https://github.com/kubernetes-sigs/agent-sandbox>_
L 0005 | controller. The pod is claimed from a SandboxWarmPool (sub-second when the pool
L 0006 | is pre-warmed), which removes the container cold-start latency that the Docker and
L 0007 | hosted-runtime backends pay per conversation.
   ---
L 0011 | * **Warm pools**: SandboxWarmPool hands out an already-running pod on claim.
L 0012 | * **Native pause/resume**: pause() and resume() flip the Sandbox
L 0013 |   spec.operatingMode between Suspended and Running. With a persistent
   ---
L 0046 | class AgentSandboxWorkspace(RemoteWorkspace):
L 0047 |     """Remote workspace backed by a kubernetes-sigs/agent-sandbox Sandbox pod.
L 0048 | 
> stdlib-only aktarim: pydantic / httpx / 	enacity TASNIMAZ. Tasinan sozlesme-sekli: (i) TEK tip-hiyerarsisi (BaseWorkspace ABC + DiscriminatedUnionMixin → kind-etiketli polymorphic JSON serileştirme) ile local↔remote-ephemeral ayni arayuz (working_dir, execute_command, ead_file, write_file, context-manager lifecycle __enter__/__exit__ + maliyet-callback'i); (ii) epemeral backend'ler (Docker/K8s agent-sandbox/apptainer/cloud) ayni RemoteWorkspace kontratina HTTP-tabanli uygulayici; (iii) K8s'te warm-pool + native pause/resume (spec.operatingMode), gVisor/Kata runtimeClass — altyapi secimi. AGENT OS'ta bu arayuz: stdlib urllib.request + JSON (RemoteWorkspace zaten urllib.request.urlopen fallback'li, remote/base.py L7/L41-49) ve subprocess (docker) ile karsilanir. Ayrim noktasi: openhands-sdk/.../workspace/ (sozlesme) vs openhands-workspace/.../ (epemeral uygulayicilari) — paket bazli ayrım; SDK dependency-free kalmaya calisir.
Not (kural geregi): event loop / tool dispatch dosyalari ISTENMEDI — alinti yapilmadi.

3.3 Conversation/state yonetimi + resume sozlesmesi (45 satir, ≤45)
L 0001 | import re
L 0002 | 
L 0003 | 
L 0004 | BASE_STATE = "base_state.json"
L 0005 | EVENTS_DIR = "events"
L 0006 | # Accept 5+ digits: the writer pads to a 5-digit minimum but does not cap width.
L 0007 | EVENT_NAME_RE = re.compile(
L 0008 |     r"^event-(?P<idx>\d{5,})-(?P<event_id>[0-9a-fA-F\-]{8,})\.json$"
L 0009 | )
L 0010 | EVENT_FILE_PATTERN = "event-{idx:05d}-{event_id}.json"
L 0625 |     def create(
L 0626 |         cls: type["ConversationState"],
L 0627 |         id: ConversationID,
L 0628 |         agent: AgentBase | None,
L 0629 |         workspace: BaseWorkspace,
L 0630 |         persistence_dir: str | None = None,
L 0631 |         max_iterations: int = 500,
L 0632 |         stuck_detection: bool = True,
L 0633 |         cipher: Cipher | None = None,
L 0634 |         tags: dict[str, str] | None = None,
L 0635 |         file_store: FileStore | None = None,
L 0636 |         max_budget_per_run: float | None = None,
L 0637 |     ) -> "ConversationState":
L 0638 |         """Create a new conversation state or resume from persistence.
L 0639 | 
L 0640 |         This factory method handles both new conversation creation and resumption
L 0641 |         from persisted state.
    ---
L 0700 |         if base_text:
L 0701 |             # Use cipher context for decrypting secrets if provided
L 0702 |             context = cipher_context(cipher)
L 0703 |             state = cls.model_validate(json.loads(base_text), context=context)
L 0704 | 
L 0705 |             # Restore the conversation with the same id
L 0706 |             if state.id != id:
L 0707 |                 raise ValueError(
L 0708 |                     f"Conversation ID mismatch: provided {id}, "
L 0709 |                     f"but persisted state has {state.id}"
L 0710 |                 )
L 0711 | 
L 0712 |             # Attach event log early so we can read history for tool verification
L 0713 |             state._fs = file_store
L 0714 |             state._events = EventLog(file_store, dir_path=EVENTS_DIR)
L 0715 |             state._cipher = cipher
L 0716 |             head_repaired = state._repair_missing_leaf()
L 0717 | 
> stdlib-only aktarim: Dosya isim sozlesmesi tamamiyla tasinabilir: ase_state.json (tek snapshot) + events/event-{idx:05d}-{event_id}.json (index'li, append-only olay gunlugu) + EVENT_NAME_RE (5+ hane indeks, ≥8 karakter event id). Resume akisi deseni: dosya varsa → json.loads(base_state) → id-eslestirmesi yoksa HARD FAIL (L0706-0710) → olay-gunlugunu bagla → "leaf repair " (eksik tail'i onar, L0716) → "cold-load " view rebuild (eski-kod/bozuk veriyle gelmisi tani, L0718-0721) → agent uyumlulugu: gent.verify(persisted_agent) — tools ayni olmali, geri kalan konfig (LLM/prompt) degistirilebilir (L0647-0651 docstring'i + L0734-0736, kismi alinti disi). Sinirlar: max_iterations=500 default (L0631) + max_budget_per_run opsiyonel para tavani (L0636; None=unbounded — BULGU notu). cipher verilmezse secrets serialize'da REDACT (kayip) — guvenli varsayilan (L0665-0668 docstring). FileStore soyutlamasi (LocalFileStore/InMemoryFileStore; state.py L34/L682-692 — alinti disi) stdlib pathlib + os.replace ile taklit edilebilir; InMemoryFileStore fallback'i sessiz veri-kaybi riski tasir → AGENT OS'ta persistence-dir sart kosulmali (warning yerine fail).

AGENT OS KATKISI (karar/gap → kaynak → desen → stdlib siniri)
| #|Karar / Gap|Kaynak (repo:dosya:satir)|Tasinan desen|stdlib siniri / not|
|---|---|---|---|---|
| K1|Gap: sonsuz otonom loop tehlikesi (autoresearch-a) — sinirsiz iterasyon DESSENLMEY|autoresearch program.md L94/L112 (negatif ornek) + OpenHands state.py L631/L636|max_experiments SAYACI + max_iterations + opsiyonel max_budget_per_run ; loop sayaclari kalici state'e yazilir|sayac plain int; time.monotonic ; JSONL state dosyasi|
| K2|Run-level kill-switch|autoresearch program.md L108 + train.py L569-572, L603|Her EXPERIMENT icin hard wall-clock tavanı ( >limit → kill+discard+revert); NaN/exploding-metric fast-fail|subprocess.run(timeout=) / Popen.kill() ; math.isnan|
| K3|Keep/discard mekanik kaydi|autoresearch program.md L100-104 + L70-77|Tek-dosya, untracked TSV/JSONL deney gunlugu: commit,metric,cost,status,desc ; branch-advance veya reset ile atomic karar-kaydi|git CLI subprocess ; dosya I/O stdlib|
| K4|Kaynak tavani eksikligi kapatma (autoresearch-c/d) — "soft constraint " DESENNLEMEY|OpenHands state.py L631/L636 + Agent-Reach dispatch L27-30|Sayisal tavani sabit yapmak (time + iterasyon + para) ve loop-duzeyinde enforce etmek; VRAM gibi: metrik→kolon → kural|sabit float/int + JSON konfig|
| K5|Fallback zinciri + rate-limit sozlesmesi|Agent-Reach dispatch.py L27-30/L93-101/L254-264 + github.py L70-90|Sirali backend tuple + hata-koduna-gore pause tablosu + RATE_LIMITED'de KANAL-GENELI cooldown + deadline clock|time.monotonic + JSON state; HTTP 429/ Retry-After / X-RateLimit-Remaining baslik okuma ( urllib )|
| K6|Cikis-katmani credential scrubbing|Agent-Reach utils/text.py L13-27 + result.py L47/L61 + opencli L138 notu|Tum tool-ciktisi/hata-mesaji sinirindan gecmeden once URL-userinfo + secret-param *** redaksiyonu + uzunluk tavanı|re stdlib|
| K7|Izolasyon kontrati: TEK arayuz, IKI backend|OpenHands sdk/workspace/base.py L28-41 + local/remote/docker/agent_sandbox|Workspace ABC sozlesmesi (exec/read/write/context-mgr) + kind -etiketli discriminated union serilestirme; local = host, sandbox = remote HTTP server (docker/k8s)|urllib.request / subprocess / json ; pydantic yerine kind anahtari elle dogrulama|
| K8|Resume/sozlesme kalici-state sozlesmesi|OpenHands persistence_const.py + state.py L700-721|base_state.json + event-%05d-%id.json append-only log; id-mismatch → fail; leaf-repair + rebuild-view; tool-uyumlulugu dogrula (ozgur LLM/prompt override)|json + pathlib ; atomik write os.replace ; re|
| K9|llms.txt tarzi ajan-kontrat sozlesmesi|Agent-Reach llms.txt L16|Makine-okunur hata enum'i + zarf seki sabitleri: NEED_SETUP/NEED_LOGIN/UPSTREAM_BROKEN/TIMEOUT/RATE_LIMITED/NOT_FOUND/BAD_INPUT|str enum|
| K10|Lisans gap'leri|autoresearch: LICENSE dosyasi YOK (yalniz README MIT iddiasi); Agent-Reach/OH: MIT (dosyadan)|Autoresearch yalniz desen/not olarak gecer; alinti kismen koruma (fair use) ve 100-satir bütcesi ile. Agent-Reach ve OpenHands desenleri MIT attribution notuyla tasinir|—|

REJECTED DESENLER (G5/G7 — path+satir, ALINMIYOR)
| #|Desen|Kaynak path:satir|Gerekce / durum|
|---|---|---|---|
| R1|Tarayici cookie/session kopyalama → paylasimli profile tasima|Panniantong/Agent-Reach agent_reach/runtime/session_reuse.py L1-4, L54-88, L104-133 + agent_reach/backends/opencli.py L120-140|G5 ihlali — REJECTED. AGENT OS'ta oturum-yeniden-kullanimi YOK; yalniz kullanici-nin-kendisinin-verdigi explicit token/env-var.|
| R2|"disable all permissions "|karpathy/autoresearch README.md L44|G7 ihlali — REJECTED. Yalniz untrusted veri olarak alintilandir, UYGULANMADI. AGENT OS loop'u tool-allowlist + ask-user sinirlariyla calisir.|
| R3|Sinirsiz LOOP FOREVER / NEVER STOP talimati|karpathy/autoresearch program.md L94, L112|G7-risk — desen eksik guvenlik siniriyla TASINMAZ. Loop yapisi tasinir (K1-K2) ama MAX_EXPERIMENT + kill-switch zorunlu.|
| R4|Talimat-dosyasinin ajan tarafindan self-edit'i (program.md "edited by the agent ")|karpathy/autoresearch README (yapi notu)|Kendi talimat-kontratini degistirebilen ajan — AGENT OS'ta SOZLESME-dosyalari ajan icin salt-okunur.|
| R5|cipher=None fallback'te sessiz InMemory persistence|OpenHands state.py L682-692 (kisa not; alinti disi)|Desen degil, tuzak — AGENT OS'ta persistence zorunlu (K8 notu).|

MANIFEST (ek satir)
v7b|karpathy/autoresearch|228791fb499afffb54b46200aca536f79142f117|fetched 2026-11-20T13:50:18Z|LICENSE-FILE:ABSENT(README-iddia MIT,sayilmadi)|program.md 34/114 + train.py 15/630 + prepare.py 3/389 alinti|loop-deseni Kismi(tasindi:K2/K3/K4; reddedildi:R2/R3/R4)
v7b|Panniantong/Agent-Reach|c70ae6da5d39bc90e09ad2ae0575ccc89f31e284|fetched 2026-11-20T13:50:18Z|LICENSE:MIT(dosyadan)|LICENSE 3/21 + llms.txt 8/33 + github.py 41/191 + dispatch.py 23/322 + v2ex.py 12/255 + text.py 5/27 alinti (toplam 92)|fallback-kulubu+scrub tasinildi(K5/K6/K9); cookie-reuse REJECTED(R1,G5)
v7b|OpenHands/software-agent-sdk|722e5d403cf75d4e032b79296cfaf178f8678a93|fetched 2026-11-20T13:50:18Z|LICENSE:MIT(dosyadan)|LICENSE 3 + izolasyon 45 + state/resume 45 alinti (event-loop/tool-dispatch istenmedi, alinmadi)|Workspace-ABC/union + base_state+event-log resume tasinildi(K7/K8); budget-default K1'e girdi

OZET (≤10 satir)
Uc repoda da KOD dosyalari yerinde (clone+SHA) dogrulandi; README-only eksigi kapandi, INSUFFICIENT gerekmedi (tek eksik: autoresearch LICENSE dosyasi YOK → BULGU).
autoresearch: deney loop'unda iterasyon/MALIYET tavani YOK, kill = run-timeout + manuel stop; guvenlik = talimat-scope'u, enforcement YOK; keep/discard = LLM'in "val_bpb daha dusuk mu" karari, kod threshold'u yok.
Bu yuzden autoresearch loop-deseni AGENT OS'a yalniz MAX_EXPERIMENT + hard-budget + fast-fail EKLENEREK tasinilir; "disable permissions" reddedildi.
Agent-Reach: MIT dosyadan; login'siz kanallar resmi/public API (github REST, v2ex JSON API, web=jina/exa reader); fallback zinciri = sirali backend + deadline clock + kod-bazli pause + 1h kanal cooldown; credential-scrubbing var, genel PII scrubbing YOK.
Chrome-cookie/session-reuse deseni tespit edildi (session_reuse.py + opencli.py) → G5 → REJECTED.
OpenHands SDK: MIT dosyadan; izolasyon sozlesmesi BaseWorkspace ABC + discriminated union (local host vs RemoteWorkspace/Docker/K8s-agent-sandbox, pause/resume + warm-pool); event-loop/tool-dispatch kasten alintilanmadi.
Resume sozlesmesi: ase_state.json + event-%05d-%id.json append-only; id-mismatch fail, leaf-repair + cold-rebuild, agent tool-uyumlulugu dogrulanir, max_iterations=500+opsiyonel max_budget_per_run.
Katkilar K1-K10 (iterasyon tavani, kill-switch, deney logu, kaynak limitleri, fallback/rate-limit kontrati, scrubbing, workspace union, resume formati, hata-enum, lisans notlari).
Toplam alinti 237/300; repo basina 52/92/93 ≤100; hicbir bagimlilik AGENT OS'a alinmadi — hepsi stdlib (json/re/os/subprocess/urllib/time/pathlib/math) karsiliklariyla notlandir.