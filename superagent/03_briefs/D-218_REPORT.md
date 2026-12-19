# D-218 · DeepSeek kritik inceleyici kaydı

Taban `7be5c7997937bdf0a951de165100ff7200484a91`; dal `d-218-deepseek-reviewer`. BUILDER ölçümü, Windows 11 + Git Bash.

## Operatör kararı ve kapsam

Rubi 2026-12-19'da üç seçenek arasından "Doğrudan kritik yetki"yi seçti: `deepseek` defterde `kritik: true`.
D-194'teki gölge değerlendirme ve kör yeterlilik yolu DeepSeek için atlandı; bu supersession brief'te ve defter notunda açık.
Kod değişmedi. `scripts/ci_gate.py` defteri TRUST'tan okuduğu için etki yalnız merge sonrasında başlar.
Bu PR'ın kendisi yürürlükteki defterle (`claude` ya da `human`) incelenmelidir; DeepSeek kendi geçişini inceleyemez.

## Değişiklik

- `REVIEWER_REGISTRY.json`: tek kayıt eklendi (`deepseek`, model `deepseek/deepseek-v4.1-flash:free`, `url_tipi: bos_ya_da_https`, `kritik: true`, `skor: yok`).
- `AGENTS.md` §1b ve `REVIEW_BRIEF_TEMPLATE.md`: inceleyici listesi metnine `deepseek` eklendi; başka satır değişmedi.

## Yerel kanıt (BUILDER ölçümü; PASS ilanı değil)

- Defter doğrulaması (ci_gate.reg_url ile) -> exit 0: version=1, kimlikler biricik, `deepseek` kritik=TAM True, enum tanımlı;
  boş ve https URL kabul, http ret; builder `deepseek-sub` alt kimliği ret; eski üç kayıt aynı, eklenen yalnız `deepseek`.
- `python scripts/ci_gate.py --self-test` -> exit 0, SELFTEST PASS (88/88).
- `python tools/review_prep.py --self-test` -> exit 0, `[OK]` 66, `[FAIL]` 0.
- `python tools/brief_precheck.py superagent/03_briefs/D-218_BRIEF.md` -> exit 0, BULGU=0.
- `python scripts/verifier_copy_check.py` -> exit 0, COPY_CHECK PASS.
- `office_verifier_d218.ps1 -DryRun -BaseRef origin/master` -> exit 0, DRYRUN PASS, 11 kontrol; verify kaydı yazılmadı.

## Riskler ve CAPABILITY GAP

[CAPABILITY_GAP: reviewer_qualification] DeepSeek'in bulgu yakalama oranı ölçülmedi; operatör riski kabul etti.
[CAPABILITY_GAP: reviewer_provenance] `bos_ya_da_https` boş URL'ye izin verir; kaydın DeepSeek oturumundan geldiği mekanik doğrulanmaz.
[CAPABILITY_GAP: independent_review] FULL_SECURE ön inceleme YAPILMADI; PR incelemesi claude ya da human ile yapılacak.
Kullanım koşulları (brief RISKLER): salt okunur profil, builder modeli DeepSeek olan işte kullanılmaz, `reviewer_model` gerçek sürümü taşır.

## Dosyalar

Satır ve SHA-256 LF normalize içerik üzerinden ölçüldü. Rapor kendi özetini içermez.

| Yol | Satır / sınır | SHA-256 |
|---|---:|---|
| superagent/03_briefs/D-218_BRIEF.md | 79/90 | ac94f5ba8fdc9249154bc335738491c7cb930a3d0b0950f4264249522656b573 |
| superagent/03_briefs/D-218_allowlist.json | 46/75 | 9a2d8367bc6cd5c4d662f1575144aa8f36b4031d56d06ef8ab08556409876042 |
| scripts/office_verifier_d218.ps1 | 113/125 | 2f04c619af5dbbacde25e7ac89ca6ce73893f4df697e1e3a80ba34d3530a5cc2 |
| superagent/00_charter/REVIEWER_REGISTRY.json | 10/14 | 37daea9a3bc49e103bb84cfed4725da272ece2ac74a9119ef8a59d3885308c92 |
| AGENTS.md | 138/140 | 1ce6f5d6d1b4bf69c7f399eb23f54960a5368420af200a30e64da97cf04ce1e1 |
| superagent/00_charter/REVIEW_BRIEF_TEMPLATE.md | 45/50 | 53dc23aa157671fca4031dbd13014993a2761261d71f72558492c77c3ef7f582 |
| superagent/04_docs_memory_context/qa_reports/D-218.json | 16/28 | c104377a8c9057dc5ae41f30d779c6fe293a59d9ed7d7aa278eba68c0e6af5c7 |

## Kapanış durumu

Commit ve PR BUILDER'a aittir. Bağımsız review, DECISION_LOG satırı ve merge kullanıcıya aittir.
PASS yalnız GitHub Actions `ubuntu`, `windows` ve `gate` aynı head SHA'da yeşilse ilan edilebilir.
