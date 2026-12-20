# D-219 · CI'ı self-hosted runner'a taşıma

Taban `bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a`; dal `d-219-self-hosted-ci`. BUILDER ölçümü, Windows 11.

## Ne değişti
- verify.yml: ubuntu, windows, gate ve promote job'larının `runs-on` alanı `[self-hosted, agentos]`.
- ubuntu ve gate: bash varsayılanı, `python3` kısayolu (RUNNER_TEMP), `GIT_CONFIG_*` ile yalnız bu job'larda autocrlf=false; ubuntu/gate ayri `lin` klasorune checkout edilir (windows job'unun CRLF calisma agacini paylasmamak icin).
- Job adları, adımlar, izinler, token dağılımı ve gate kodu değişmedi. AGENTS.md §5 CI satırı güncellendi.

## Runner
- 2026-12-20: DeepSeek incelemesi Y-1 (host sırları) ve Y-2 (kalıcı runner) verdi; kullanıcı oturumundaki runner durduruldu ve silindi.
  Yerine her job için yeni Windows Sandbox + ephemeral kayıt (host_loop.ps1); sandbox'a yalnız Python, Git, Node, gh salt okunur ve tek kullanımlık anahtar dosyası eşlenir.
  Sandbox yavaş olduğu için timeout'lar 40/60/15 dk. Runner betikleri repoda: scripts/ci_runner/ (host_loop.ps1, runner_in_sandbox.ps1, runner.wsb).
  Kayıt anahtarı yerine JIT yapılandırma (generate-jitconfig): yalnız o tek runner için geçerli, sandbox'a salt okunur verilir ve host 90 sn içinde siler (DeepSeek delta Y-2).
  Y-1 (ölçüm adımları PR'ın değiştirebildiği workflow'da): workflow korunan yol; onu değiştiren her PR bağımsız incelemeye ve operatör merge'üne tabi.
  Her job ilk adımda `USERNAME=WDAGUtilityAccount` ve `C:\io` varlığını doğrular; değilse FAIL (DeepSeek Y-1/Y-2/Y-3 delta yanıtı).
- `C:ctions-runner`, actions/runner v2.339.1 win-x64; SHA256 `f9db00513c1fd98332b2a58c3a4ddc9598074e90f729f465c71a3057048ec54d` sürüm notlarıyla eşleşti.
- Kayıt anahtarı `gh api` ile alındı, yazdırılmadı. Runner `agentos-local` online; servis değil, kullanıcı oturumunda arka plan süreci.

## Yerel kanıt (BUILDER ölçümü; PASS ilanı değil)
- `python tools/brief_precheck.py superagent/03_briefs/D-219_BRIEF.md` -> BULGU=0.
- `python scripts/verifier_copy_check.py` -> COPY_CHECK PASS.
- Asıl kanıt bu PR'ın kendi koşusudur (aşağıda CI bağlantısı PR açıklamasında).

## CAPABILITY GAP
[CAPABILITY_GAP: linux_ci] ubuntu ve gate job'ları gerçek Linux değil, Windows Git Bash.
[CAPABILITY_GAP: independent_review] Bağımsız inceleme YAPILMADI.

## Dosyalar

| Yol | Satır / sınır | SHA-256 |
|---|---:|---|
| .github/workflows/verify.yml | 157/170 | 850094cbd3f541305c0fc976fbc41b59a972aae31f36da28e1d9e6cba866800f |
| AGENTS.md | 138/140 | 8134c3f7d506d63b80e6c3fdb769332b898218dcb4de5511a9bb7637b384f492 |
| superagent/03_briefs/D-219_BRIEF.md | 65/80 | a80c90278c990478e34192abb9519adf0846a6e8f046da3ee72fe7f4f09d09bf |
| superagent/03_briefs/D-219_allowlist.json | 52/75 | cf7551fe819d5b1976f07c78d4a58df49f56307d2862f8a0bb434905a19a7ffa |
| scripts/office_verifier_d219.ps1 | 113/125 | a4be8872f4a183e7ba43f9b72d7dc85d90c009fbfd9b23d0f37e870f4732a1f1 |
| scripts/ci_runner/host_loop.ps1 | 12/40 | 4e3cf333bd49178c70102fd5589a4d69c11b8538a095747d2ef68db976ad810f |
| scripts/ci_runner/runner_in_sandbox.ps1 | 14/40 | f932821e28fbdd9bba81812439d282e117b6ad0995c9da9866b7051c69ce857f |
| scripts/ci_runner/runner.wsb | 13/30 | e15179eeedb55819643d06596500aaf0530f8f9cbf72281417ec65cd82bc894e |
| superagent/04_docs_memory_context/qa_reports/D-219.json | 7/28 | 2cc74fd9c2246f27be9de5f2a07680f1058c78a2a06aa9b6c945a2f42c9629bf |

## Kapanış durumu
Commit ve PR BUILDER'a aittir. İnceleme imzası, DECISION_LOG satırı ve merge operatöre aittir.
