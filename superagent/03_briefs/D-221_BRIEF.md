# D-221 · Pilot ve runner testlerini merge sonrası regresyona al

## KARAR ID
D-221 · d-221-regresyon-kapsami · master `bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a` · korunan yol (scripts/**) → bağımsız inceleme zorunlu.
Faz A tabanı · git fetch origin master, git pull --ff-only origin master,
git merge-base --is-ancestor origin/master HEAD (worktree `origin/master`'dan açıldı).

## ROL
Devin ARCHITECT ve BUILDER (AGENTS §1b otonom mod, PR'a kadar). CI doğrular. Bağımsız inceleme `deepseek` ya da `human`. Merge operatörün.

## HEDEF
D-209/D-210 pilot sözleşmesi (`tools/test_office_pilot.py`), eşleştirme (`tools/office_pairing.py`) ve runner (`tools/test_agent_runner.py`)
testleri yalnız kendi PR'larının windows dry-run'ında koşuyordu; merge sonrası master push'unda hiç koşmuyor. Bu karar üçünü de her CI
koşusuna ekler. Ek olarak `ci_verify.sh` Windows CRLF checkout'ta regresyon satırını okuyamıyordu; satır sonu `\r` atılır.

## KANIT
- `scripts/ci_verify.ps1` satır 66-75 allowlist testlerini yalnız `CI_EVENT=pull_request` ve PR'ın kendi kararı için koşar.
- master `bd3f0d5`'te `test_office_pilot|office_pairing|test_agent_runner` eşleşmesi: `ci_verify.sh` 0, `ci_verify.ps1` 0, `ci_regression.txt` 0.
- `D-210_allowlist.json` `tests` listesi bu testleri içerir; D-210 açığı "Mevcut oturum sonucunun otomatik toplanması açık" (DECISION_LOG D-210).
- Yerel ölçüm (Windows 11, Python 3.11.9, `bd3f0d5` klonu): `test_office_pilot` 20 test OK (86 sn), `office_pairing` OK=24, `test_agent_runner` OK=13.
- CRLF: `PYTHON=python bash scripts/ci_verify.sh` Windows worktree'de 23 modülün tamamında "asgari OK sayisi yok/gecersiz" verdi (`min` sonunda `\r`).
- Scope Ladder 1: mevcut regresyon mekanizması yeterli; yeni araç, paket, ağ yok.

## DONDURULMUS
İzin listesi dışındaki bütün yollar. `scripts/ci_gate.py`, `scripts/ci_protected_paths.txt`, `.github/**`, `tools/**` değişmez.

## TRAP LISTESI
- T1 donmus dosya REDDET · T2 QA yalnız 5/3/0, 8 kriter · T3 PowerShell placeholder yok · T4 ölçülmeyen sayı yok.
- T5 limit payı · T6 verify kaydını BUILDER yazmaz · T8 test gevşetilmez: mevcut asgari sayılar değişmez, yalnız yeni satır eklenir.
- T11 PS 5.1 uyumu: yeni satır mevcut `Sub` yardımcısını kullanır · T13 sır yok · journal'a yazılmaz.

## LIMIT + HEDEF
Sınırlar izin dosyasındadır; ölçüm raporda.

## ARTEFAKT LISTESI (tek tek sayili)
1. `superagent/03_briefs/D-221_BRIEF.md` · kapsam · 70
2. `superagent/03_briefs/D-221_allowlist.json` · yol, limit, test · 60
3. `scripts/office_verifier_d221.ps1` · D-139 şablonunda yalnız karar numarası · 125
4. `scripts/ci_regression.txt` · yalnız `office_pairing 24`, `test_agent_runner 13` eklenir · 30
5. `scripts/ci_verify.sh` · `test_office_pilot` alt testi, CRLF satır sonu, yerel çalıştırma notu · 80
6. `scripts/ci_verify.ps1` · `test_office_pilot` alt testi (`Sub`) · 90
7. `superagent/03_briefs/D-221_REPORT.md` · ölçümler · 70
8. `superagent/04_docs_memory_context/qa_reports/D-221.json` · BUILDER öz değerlendirmesi · 30
9. `superagent/00_charter/DECISION_LOG.md` · yalnız operatör karar satırı
10. `superagent/03_briefs/D-221_INDEPENDENT_REVIEW.md` · yalnız bağımsız inceleyici raporu
11. `superagent/04_docs_memory_context/qa_reports/D-221-review.json` · yalnız bağımsız inceleme kaydı

## SELF-TEST LISTESI
R1 · ubuntu: `selftest:office_pairing (OK>=24)` ve `selftest:test_agent_runner (OK>=13)` satırları OK.
R2 · ubuntu ve windows: `test_office_pilot --self-test` satırı OK (exit 0).
R3 · `regresyon modul sayisi` 21 → 23; mevcut 21 modülün asgari sayısı değişmez (`ci_gate` regresyon üst-küme kontrolü).
R4 · `journal_sha_unchanged` ve `calisma agaci temiz` OK (testler repoda kalıntı bırakmaz).
R5 · Windows CRLF worktree'de `PYTHON=python bash scripts/ci_verify.sh` regresyon satırlarını okur.
R6 · `verifier_copy_check (repo)` PASS; verifier `-DryRun -BaseRef origin/master` PASS.

## CAPABILITY GAPS
[CAPABILITY_GAP: ci_execution] Barındırılan runner'lar faturalama engeliyle başlamıyor (run 50627627439); CI kanıtı engel kalkınca üretilir.
[CAPABILITY_GAP: pilot_resume] Yeniden başlatmada sonuç toplama (D-210 açığı) bu kararın kapsamı dışında.

## REDDEDILENLER
- `structured_output` regresyonu: D-217 merge edilmeden eklenemez (#68).
- D-213 Node testleri (`d213_tests_ci_disi`): #66 merge edilmeden eklenemez.

## CIKTI
Yollar, satır, SHA256 ve ölçümler `D-221_REPORT.md`'de. Commit ve PR BUILDER dalında; verify kaydı CI'ya, inceleme kaydı kullanıcıya, merge operatöre aittir.
