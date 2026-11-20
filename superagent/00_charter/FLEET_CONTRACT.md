# FLEET_CONTRACT — D-109 filo/sub-agent orchestration sozlesmesi

**Durum:** STANDARD track. Kanit: `external_refs/fleet_spawn_patterns.md`
(AO `cab1f8d` + hermes `5b3cb30` + orca.dev WEB). Uygulama: `tools/fleet.py`,
`tools/prompt_assembly.py`. `[ESTIMATED]` = sozlesme modelledi, canli kosum yok.

## 1. Sema tablosu

| Nesne | Alanlar | Kural |
|---|---|---|
| Run | `run_id`, `objective`, `inbox` | durable namespace; worker yerlesimi yapmaz (orca "Core model" b1) |
| Task | `task_id`, `spec`, `deps`, `parent`, `gate` | durum **kaydedilmez**, olgulardan **turetilir** |
| Dispatch | `dispatch_id`, `task_id`, `worker`, `parent`, `depth`, `done` | bir task'in tek denemesi; yasam dongusu otoritesi |
| Message | `delivery_id`, `kind`, `task_id`, `dispatch_id`, `outcome`, `body`, `acked` | FIFO inbox; `worker_done`/`heartbeat`/`question` |
| Gate | `question`, `options` | acikken task `blocked`; `gate_resolve` ile devam |

**Task durum makinesi:** `pending → ready → dispatched → completed|failed|blocked`.
`completed`/`failed` terminal. Gecersiz gecis `ValueError` (fail-closed).

**Nested depth:** parent zinciri > `MAX_DEPTH=4` ise spawn reddi (orca default 4).

## 2. worker_done sozlesmesi

1. **Exactly once** — ayni `dispatchId`'den ikinci `worker_done` → `duplicate_done` RED.
2. **outcome zorunlu** — `succeeded|failed`; baska deger `invalid_outcome`.
3. **taskId + dispatchId birlikte zorunlu** — eksikse `task_and_dispatch_required`.
4. **Stale retry korumasi** — `dispatchId` task'in en son dispatch'i degilse `stale_dispatch` RED
   (orca: "stale retries cannot complete the wrong dispatch").
5. **Group adres YASAK** — `@all|@idle|@claude|@codex|@worktree:` → `group_address_forbidden`.
6. **heartbeat** de ayni `taskId`+`dispatchId` ikilisini tasir.
7. **scrub** — payload'daki credential kalibi `[ENV:REDACTED]`'a cevrilir (G5).

Coordinator `check()` en eski ack'lenmemis teslimati doner; `ack(deliveryId)` tuketir (FIFO).

## 3. Worktree / branch adlandirma

| Kural | Deger |
|---|---|
| worktree yolu | `worktrees/<project-id>/<session-id>` (oturum omru sabit) |
| gecici branch | `ao/<session-id>/root` |
| kalici branch | `ao/<slug>/root`, slug 2–3 kelime, ≤24 karakter |
| ASCII kelime yok | slug = session-id (gecici branch korunur) |
| push edilmis gecici branch | rename **SKIP** (aksi halde agent'in `git push`'u baska remote branch adlandirir) |
| terminasyon oncesi | `git status --porcelain` bos degilse remove **RED** (AO L1359 "Never force-delete dirty worktrees") |

Gercek `git worktree add/remove` yalniz `--real-git` opt-in ile; varsayilan KAPALI.

## 4. Terminasyon guardrail'leri (AO L964)

Terminasyon **yalniz** uc kosul birlikte saglanirsa: (a) runtime **ve** process dead,
(b) son aktiviteden beri `ACTIVITY_WINDOW` (300 s) gecmis, (c) merged PR ownership yok.
Biri eksikse `False` — oturum yasamaya devam eder.

## 5. Prompt tier sirasi (hermes L27-63 + L796-833)

`stable → context → volatile`. Worktree/cwd/branch gibi **tur degisken** satirlar yalniz
`volatile`'da; `stable+context` = paylasilan cache prefix'i (worktree'ler arasi ayni).
Cache breakpoint: en fazla 4; `system_and_3` = BP1 system + son 3 non-system mesaj.
`skills_index_delta` degisim varsa one-shot not uretir; degisim yoksa bos string doner,
prefix byte-byte korunur.

## 6. CDC lite

`change_log.jsonl` append: `session.created`, `task.created|dispatched|succeeded|failed`,
`gate.opened|resolved`, `message.acked`. `tail(cursor)` poller simulasyonu; durable facts
saklanir, status turetilir.

## 7. Capability gaps

- `real_worker_execution` — worker'lar mock; gercek surec/PTY spawn yok
- `remote_federation` — `--on <host>` yok (yalniz yerel)
- `git_worktree_real` — `--real-git` opt-in, Windows/OneDrive'da test edilmedi
- `controller_handoff_real` — handoff sozlesmesi modellendi, canli TUI/Chat devri yok
