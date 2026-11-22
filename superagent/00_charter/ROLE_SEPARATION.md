# ROLE SEPARATION — rol ayrimi ve commit kapisi (D-116)

**Modul:** `tools/role_gate.py` (172 satir) · **Ilke:** fail-closed · stdlib-only · ag/LLM yok.

## 1. Roller ve yetkiler (veri tablosu)

| Rol | Yetkiler | Not |
|---|---|---|
| ARCHITECT | write_brief | plan/brief yazar |
| BUILDER | write_code, run_selftest | yalniz kod + self-test; verify/commit YASAK |
| VERIFIER | run_verify, write_verify | bagimsiz dogrulama; verify kaydi yazar |
| COMMITTER | commit, run_audit | verify'i gate'ten gecirip commit atar |

- Bilinmeyen veya bos rol -> `DENY` (`unknown_role`). Varsayilan KAPALI.
- `PERMISSIONS` kod dagilimi degil, veri tablosudur; yetki koddan turetilmez.

## 2. Commit oncesi 6 kosul (hepsi zorunlu)

`check(decision_id, "commit", actor)` sirasiyla:
1. `qa_reports/D-<id>-verify.jsonl` VAR.
2. Son kayit `verdict == "PASS"`.
3. Son kayit `frozen_violations == 0`.
4. `checks[]` icinde her kayit `pass == true`.
5. COMMITTER actor != son kaydin `builder_actor` (ayrim zorunlu).
6. Son kaydin `decision_id` == istenen karar (baska kararin verify'i gecmez).

Herhangi biri saglanmazsa `DENY` + gerekce; sessiz ret YOK.

## 3. Actor kimligi

- Actor `{"id": str, "role": str}` olarak self-declared'dir.
- Kimlik dogrulama ve kriptografik imza YOK -> [CAPABILITY_GAP].
- Bos/bilinmeyen rol fail-closed DENY.

## 4. Ayni-kisi kurali

- ARCHITECT actor == VERIFIER actor SERBEST (ayni kisi olabilir).
- Yalniz BUILDER ile COMMITTER ayni olamaz (kosul 5).
- Gerekce: yazan ile onaylayan ayrilir; planlayan dogrulayabilir.

## 5. Append-only verify kaydi

- Sema: `{decision_id, verdict, frozen_violations, builder_actor, verifier_actor, verified_at, checks:[{name, expected, actual, pass}]}`.
- `write_verify()` var olan dosyaya YENI SATIR ekler; uzerine yazmaz/silmez.
- Eksik alan veya yanlis tip -> `BLOCKED` (provenance tarzi fail-closed).
- Gate SON kaydi okur; re-verify oncekini supersede eder, gecmis korunur.

## 6. Ret olayi, escalation

- Her DENY bir `reason` uretir: `verify_missing`, `verdict_not_pass`, `frozen_violations`, `checks_failed`, `actor_separation`, `decision_mismatch`, `incomplete_record`, `action_not_permitted`, `unknown_role`.
- Ret sessiz degil; JSON olarak doner (`allowed=false`, `reason`, `evidence`).
- Kilitlenmede escalation kullaniciya (RG-17); otomatik bypass YOK.

## 7. Capability gaps

- actor_identity_unverified · no_cryptographic_signing · gate_advisory_not_sandbox · session_isolation_manual · single_machine_trust

## 8. OTONOM MOD (D-139, kullanici karari 2026-11-22)

Bulut akisinda (Devin + GitHub) roller su sekilde atanir; §1-§7 yerel `role_gate.py` icin gecerli kalir, kod DEGISMEDI.

| Rol | Kim | Kanit |
|---|---|---|
| ARCHITECT + BUILDER | Devin (ayni oturum) | dal `d-NNN-kisa-ad`, PR |
| VERIFIER | GitHub Actions `verify` workflow'u (ubuntu + windows-latest) | Actions run URL'si + olculen commit SHA |
| Bagimsiz review (guvenlik-kritik) | taze baglamli AYRI Devin oturumu, kod yazmaz | tehdit listesi + YUKSEK/ORTA/DUSUK bulgular (PR yorumu / rapor) |
| COMMITTER | Devin | squash merge; YALNIZ asagidaki kosullarla |
| OPERATOR (veto) | kullanici | her an durdurur / geri aldirir |

**Merge kosullari (hepsi zorunlu):**
1. PR'in SON commit'inde `verify` workflow'unun iki job'u yesil.
2. Windows job'u PR kararinin verifier'ini `-DryRun -BaseRef origin/master` ile kosmus ve PASS vermis (limitler, `frozen_src_m=0`, self-test'ler, journal SHA).
3. Is guvenlik-kritikse bagimsiz review'da YUKSEK bulgu YOK. Review yapilamadiysa merge YOK.
4. `qa_reports/D-NNN-verify.jsonl` son kaydi `verdict=PASS`, `verifier_actor="github-actions"`, `checks` icinde run URL'si.

**Kosul 5 (BUILDER != COMMITTER) nasil karsilanir:** Bulut akisinda BUILDER ve COMMITTER ayni kimliktir (`devin`); yerel `role_gate --check D-NNN commit COMMITTER devin` bu yuzden `actor_separation` ile DENY verir ve bu BEKLENEN davranistir. Ayrim, olcen tarafin (VERIFIER = `github-actions`) ve guvenlik-kritik islerde inceleyen tarafin (ayri oturum) BUILDER'dan farkli olmasiyla saglanir. Kimlikler sahte ayristirilmaz (`devin-builder` / `devin-committer` gibi adlar YASAK).

**Verifier kayit kurali (errata E2, D-139):** olcum FAIL ise FAIL kaydi HER ZAMAN eklenir (gate SON kaydi okur -> eski PASS gecersiz kalir). `-DryRun` hicbir zaman kayit yazmaz ve gate kosmaz. Test: `scripts/office_verifier_e2_test.ps1` (E1-E9, CI windows job'u).

**Capability gaps (otonom mod):**
- [CAPABILITY_GAP: otonom_committer_equals_builder] — merge eden ile yazan ayni ajan; telafi = CI + bagimsiz review + kullanici vetosu.
- [CAPABILITY_GAP: ci_tanimi_pr_icinden] — `pull_request` olayinda workflow ve verifier PR'in kendi surumunden kosar; BUILDER kapiyi zayiflatabilir. Telafi: `.github/workflows/**`, `scripts/ci_verify.*`, verifier degisiklikleri guvenlik-kritiktir (bagimsiz review zorunlu).
- [CAPABILITY_GAP: branch_protection_yok] — `master` icin GitHub branch protection / zorunlu status check kapali; kosullar ajan disipliniyle uygulanir, platform zorlamaz.
- [CAPABILITY_GAP: verify_kaydi_imzasiz] — verify kaydini BUILDER kimligi yazar; dogrulugu yalniz kayittaki run URL'sinden denetlenebilir.
- [CAPABILITY_GAP: ofis_ac_auto_pull_guveni] — `OFIS_AC` acilista `master`'i ceker ve calistirir; `master`'a giren her sey kullanici makinesinde kosar.
