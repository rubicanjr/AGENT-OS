# D-219 · CI'ı self-hosted runner'a taşıma

Taban `bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a`; dal `d-219-self-hosted-ci`. BUILDER ölçümü, Windows 11.

## Ne değişti
- verify.yml: ubuntu, windows, gate ve promote job'larının `runs-on` alanı `[self-hosted, agentos]`.
- ubuntu ve gate: bash varsayılanı, `python3` kısayolu (RUNNER_TEMP), `GIT_CONFIG_*` ile yalnız bu job'larda autocrlf=false; ubuntu/gate ayri `lin` klasorune checkout edilir (windows job'unun CRLF calisma agacini paylasmamak icin).
- Job adları, adımlar, izinler, token dağılımı ve gate kodu değişmedi. AGENTS.md §5 CI satırı güncellendi.

## Runner
- 2026-12-20: DeepSeek incelemesi Y-1 (host sırları) ve Y-2 (kalıcı runner) verdi; kullanıcı oturumundaki runner durduruldu ve silindi.
  Yerine her job için yeni Windows Sandbox + ephemeral kayıt (host_loop.ps1); sandbox'a yalnız Python, Git, Node, gh salt okunur ve tek kullanımlık anahtar dosyası eşlenir.
  Sandbox yavaş olduğu için timeout'lar 40/60/15 dk.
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
| .github/workflows/verify.yml | 145/150 | fadab8285fde93746be0eefadab4ef1c73b67a3b31b1aab96fddcede8cbc5b3e |
| AGENTS.md | 138/140 | 8134c3f7d506d63b80e6c3fdb769332b898218dcb4de5511a9bb7637b384f492 |
| superagent/03_briefs/D-219_BRIEF.md | 65/80 | a80c90278c990478e34192abb9519adf0846a6e8f046da3ee72fe7f4f09d09bf |
| superagent/03_briefs/D-219_allowlist.json | 38/75 | 285653a002561c0495b5713126e3102bcd4e081cd0f9bd1e145ad8089f5cd827 |
| scripts/office_verifier_d219.ps1 | 113/125 | a4be8872f4a183e7ba43f9b72d7dc85d90c009fbfd9b23d0f37e870f4732a1f1 |
| superagent/04_docs_memory_context/qa_reports/D-219.json | 7/28 | 2cc74fd9c2246f27be9de5f2a07680f1058c78a2a06aa9b6c945a2f42c9629bf |

## Kapanış durumu
Commit ve PR BUILDER'a aittir. İnceleme imzası, DECISION_LOG satırı ve merge operatöre aittir.
