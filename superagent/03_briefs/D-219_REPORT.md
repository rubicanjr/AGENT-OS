# D-219 · CI'ı self-hosted runner'a taşıma

Taban `bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a`; dal `d-219-self-hosted-ci`. BUILDER ölçümü, Windows 11.

## Ne değişti
- verify.yml: ubuntu, windows, gate ve promote job'larının `runs-on` alanı `[self-hosted, agentos]`.
- ubuntu ve gate: bash varsayılanı, `python3` kısayolu (RUNNER_TEMP), `GIT_CONFIG_*` ile yalnız bu job'larda autocrlf=false; ubuntu/gate ayri `lin` klasorune checkout edilir (windows job'unun CRLF calisma agacini paylasmamak icin).
- Job adları, adımlar, izinler, token dağılımı ve gate kodu değişmedi. AGENTS.md §5 CI satırı güncellendi.

## Runner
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
| .github/workflows/verify.yml | 144/150 | 4d150be40b462ac94d1159ff78f0ae6a1c1b1f2edc0362768cd6ac441bc7ca06 |
| AGENTS.md | 138/140 | 8134c3f7d506d63b80e6c3fdb769332b898218dcb4de5511a9bb7637b384f492 |
| superagent/03_briefs/D-219_BRIEF.md | 64/80 | da31eaaf5d921a01c4da5a900b89fe849e034afe1d9900fbd726990013f0ad80 |
| superagent/03_briefs/D-219_allowlist.json | 38/75 | 285653a002561c0495b5713126e3102bcd4e081cd0f9bd1e145ad8089f5cd827 |
| scripts/office_verifier_d219.ps1 | 113/125 | a4be8872f4a183e7ba43f9b72d7dc85d90c009fbfd9b23d0f37e870f4732a1f1 |
| superagent/04_docs_memory_context/qa_reports/D-219.json | 7/28 | 2cc74fd9c2246f27be9de5f2a07680f1058c78a2a06aa9b6c945a2f42c9629bf |

## Kapanış durumu
Commit ve PR BUILDER'a aittir. İnceleme imzası, DECISION_LOG satırı ve merge operatöre aittir.
