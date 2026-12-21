# D-221 · Rapor: pilot ve runner testleri merge sonrası regresyonda

Taban `bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a`; dal `d-221-regresyon-kapsami`; kod commit'i `5906b5e`, rapor commit'i `2f958e0` (HEAD).

## Değişiklik

- `scripts/ci_regression.txt`: `office_pairing 24`, `test_agent_runner 13` eklendi (21 → 23 modül; mevcut asgari sayılar aynı).
- `scripts/ci_verify.sh`: `test_office_pilot --self-test` alt testi; regresyon okumasında `min` sonundaki `\r` atılır (Windows CRLF checkout); başlıkta `PYTHON=python` notu.
- `scripts/ci_verify.ps1`: `test_office_pilot --self-test` mevcut `Sub` yardımcısıyla, journal SHA ölçümünden önce.
- `scripts/office_verifier_d221.ps1`: D-139 şablonunun yalnız karar numarası değişmiş kopyası.

## Yerel BUILDER ölçümü (PASS ilanı değil)

Ortam: Windows 11, Python 3.11.9, Git Bash, PowerShell 5.1.26100; worktree `_servis_tmp_d208_c09550e/wt-d221`.
- `PYTHON=python bash scripts/ci_verify.sh` (commit `5906b5e`, temiz ağaç): 65 `[OK]`; yalnız 2 FAIL: DECISION_LOG D-221 satırı ve `D-221-review.json` yok (tasarım gereği; kapanış kaydı).
  - `selftest:office_pairing (exit=0, OK=24, asgari=24)`, `selftest:test_agent_runner (exit=0, OK=13, asgari=13)`, `regresyon modul sayisi (olculen=23)`.
  - `test_office_pilot --self-test` OK; `verifier_copy_check (repo)` PASS; `calisma agaci temiz` OK; `journal_sha_unchanged` OK.
- Değişiklikten önce aynı worktree'de bash betiği 23 modülün tamamında "asgari OK sayisi yok/gecersiz" verdi (CRLF); düzeltmeden sonra okundu (R5).
- PowerShell 5.1 parse: `ci_verify.ps1` 0 hata, `office_verifier_d221.ps1` 0 hata.
- `office_verifier_d221.ps1 -DryRun -BaseRef origin/master`: `test_office_pilot` 20 test OK (99.8 sn); bu raporla QA dosyası yazılmadan önce yalnız ikisi MISSING idi.
- `ci_verify.ps1` tamamı yerelde koşulmadı; yalnız CI windows job'unda doğrulanacak.
- `tools/brief_precheck.py`: BULGU=0.

## Dosyalar

SHA-256 git blob içeriğinden (LF; CI checkout'u ile aynı) ölçüldü. Rapor kendi özetini içermez.

| Yol | Satır / sınır | SHA-256 |
|---|---:|---|
| superagent/03_briefs/D-221_BRIEF.md | 65/70 | 6672e737cad968c34799e57d0fd8a5b1fd4232fc2f33e916ff9447835d6a9d37 |
| superagent/03_briefs/D-221_allowlist.json | 48/60 | b0e73376a4645af6e0016b7f60087d31b4b2d974672b568860893ba01c0a1da1 |
| scripts/office_verifier_d221.ps1 | 113/125 | cc136fdd3e9ae77ec900769ce52641ce7570cd452d551db12f46fb5833d15b2c |
| scripts/ci_regression.txt | 23/30 | 3443401ac75156efd0068ca42ee0de96ce893fc834ec161b58d630e6ddb23920 |
| scripts/ci_verify.sh | 74/80 | c9c23d21eca53fea9c2de4d9dbfb91d4c2170458b381cfb6e8923708358a0458 |
| scripts/ci_verify.ps1 | 85/90 | b21beaff2c34fc73300f7417f5242ef5a04d9b747d5f9b9aca65c59d93428fab |

## TRAP

T1 izin dışı yol yok (`git diff --numstat origin/master HEAD` 8/8 izinli yol). T6 verify kaydı yazılmadı. T8 test gevşetilmedi.
Journal'a yazılmadı. Paket, ağ, sır yok.

## Açık

[CAPABILITY_GAP: ci_execution] Barındırılan runner'lar faturalama engeliyle başlamıyor; CI kanıtı yok.
[CAPABILITY_GAP: independent_review] Korunan yol; bağımsız inceleme yapılmadı.
CI süresi `test_office_pilot` kadar uzar (yerelde 86–100 sn).

## Kapanış durumu

Commit ve PR BUILDER dalında. Verify kaydı, bağımsız inceleme kaydı, DECISION_LOG satırı ve merge yapılmadı; bunlar CI, inceleyici ve operatöre aittir.

## Inceleme delta notu (DeepSeek `2f958e0`: YUKSEK 0, ORTA 1, DUSUK 5)
- D-1 (`/.d209-*/` gitignore kapsamı): korunan kok dosyasi, bu kararin allowlist'inde yok; ayri karar gerekir — gap olarak beyan.
- D-2: bu rapor satirlari duzeltildi (8/8 yol, HEAD `2f958e0`).
