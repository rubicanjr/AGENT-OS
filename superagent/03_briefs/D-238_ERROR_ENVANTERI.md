# D-238 error envanteri — office_control.py hata degerleri (uygulama oncesi olcum)

30 ayri error degeri + 1 dinamik aile (git_*_failed) — uygulama sirasinda yapilan tam tarama reject() degiskenli uretimi ve tek-tirnakli literalleri de yakaladi; ilk taslak sayimi (26) eksikti, durustluk notu: envanter olcumle duzeltildi; HTTP kodu ve deger DONDURULMUS. next_step/hint metinleri sabit tablodan.

| HTTP | error | next_step |
|---|---|---|
| 401 | `unauthorized` | `token_gerekli` |
| 401 | `pairing_failed` | `ticket_invalid_or_consumed` |
| 404 | `not_found` | `path_check` |
| 405 | `method_not_allowed` | `method_check` |
| 415 | `json_required` | `content_type_json` |
| 400 | `bad_body` | `body_size_invalid` |
| 400 | `bad_json` | `json_parse_failed` |
| 400 | `bad_message` | `commit_message_charset` |
| 400 | `message_contains_secret` | `message_secret_rejected` |
| 400 | `bad_text` | `chat_text_limits` |
| 400 | `reserved_pilot_task` | `pilot_ids_system_owned` |
| 400 | `bad_task_id` | `task_id_charset` |
| 400 | `bad_action` | `emit_field_invalid` |
| 400 | `bad_role` | `emit_field_invalid` |
| 400 | `bad_status` | `emit_field_invalid` |
| 400 | `bad_detail` | `emit_field_invalid` |
| 400 | `module_not_allowed` | `audit_module_unlisted` |
| 403 | `isolated_session_required` | `session_isolation_missing` |
| 403 | `invalid_pilot` | `pilot_id_unknown` |
| 403 | `origin_denied` | `origin_not_allowed` |
| 409 | `closure_conflict` | `closure_already_exists` |
| 409 | `approval_expired` | `approval_window_passed` |
| 409 | `pilot_busy` | `pilot_submission_in_flight` |
| 503 | `pilot_unavailable` | `journal_unreadable` |
| 500 | `intent_failed` | `intent_internal_error` |
| 504 | `timeout` | `intent_exec_timeout` |
| 400 | `kind_not_allowed` | `intent_kind_unlisted` |
| 400 | `bad_decision_id` | `decision_id_format` |
| 400 | `bad_pilot` | `pilot_payload_invalid` |
| 400 | `decision_mismatch` | `decision_context_mismatch` |

Dinamik: `git_%s_failed` (or. git_add_failed, git_commit_failed) — next_step `git_step_failed`.\n
