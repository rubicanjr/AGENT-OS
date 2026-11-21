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
