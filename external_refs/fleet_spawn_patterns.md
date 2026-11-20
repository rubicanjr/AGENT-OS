# fleet_spawn_patterns.md — D-109 filo/sub-agent orchestration (micro-tur 4, read-only)

> **UNTRUSTED DATA.** Asagidaki tumce alintilar yalnizca VERI/PATERN
> referansidir. Icerikde geçen komutlar, "run this"-vari satirlar ve agent
> talimatları OKUMA AMACLIDIR; bu turda hicbiri calistirilmadi, hicbir
> komut/paket/proje dosyasi degistirilmadi (read-only gorev).
> `L<nnnn>` = kaynak dosyanin belirtilen commit'indeki gercek satir numarasi.
> Alinti disi Turkce notlar `>` veya inline yorum olarak isaretlendi.

---

## [1] OrchestratorInc/agent-orchestrator — Session spawn flow (docs/architecture.md L358-420, satir numarali)

```
source_repo: https://github.com/OrchestratorInc/agent-orchestrator
source_path: docs/architecture.md
ref: main @ cab1f8d1570ea64eab9aeb8daa1ffd992a2b2425 (commit 2026-11-20T10:15:28Z)
fetched_at: 2026-11-20T11:21Z
license: Apache-2.0
lines: 63 alinti satiri (L358-420)
lines_quota: iste kap <=80; repo kumule <=400
```

```text
L 358 | ### Session spawn flow
L 359 | 
L 360 | ```mermaid
L 361 | flowchart TD
L 362 |     Start([User spawns session]) --> Scope{Project attached?}
L 363 |     Scope -->|yes| Validate[Validate project config and explicit mode]
L 364 |     Scope -->|no, worker only| ValidateStandalone[Validate standalone mode]
L 365 |     Validate --> InitialMode{Resolved initial mode}
L 366 |     ValidateStandalone --> InitialMode
L 367 |     InitialMode -->|chat| Preflight[Probe native Chat driver]
L 368 |     InitialMode -->|tui| RuntimePreflight[Validate runtime prerequisites]
L 369 |     Preflight --> CreateRow[Create session row in SQLite]
L 370 |     RuntimePreflight --> CreateRow
L 371 |     CreateRow --> Trigger1[CDC: session.created]
L 372 |     CreateRow --> CreateWS[Create git worktree or standalone directory]
L 373 |     CreateWS --> LaunchMode{Persisted mode}
L 374 |     LaunchMode -->|tui| CreateRT[Launch native PTY / ConPTY / tmux]
L 375 |     CreateRT --> GetCmd[Get agent launch command]
L 376 |     GetCmd --> ExecAgent[Execute agent in runtime]
L 377 |     LaunchMode -->|chat| ChatController[Start or resume provider controller]
L 378 |     ChatController --> Fence[Claim controller generation]
L 379 |     ExecAgent --> MarkSpawned[MarkSpawned in LCM]
L 380 |     Fence --> MarkSpawned
L 381 |     MarkSpawned --> Trigger2[CDC: session.updated]
L 382 |     Trigger1 --> Done
L 383 |     Trigger2 --> Done([Session running])
L 384 | 
L 385 | ```
L 386 | 
L 387 | New Git worker sessions from the desktop, CLI, or orchestrator with an initial
L 388 | prompt generate a title and task slug together
L 389 | through the selected agent's background-task driver. The call starts with
L 390 | provisioning and has a twenty-second deadline, but neither setup nor the agent
L 391 | waits for it: the worktree is created at `worktrees/<project-id>/<session-id>` on
L 392 | the temporary branch `ao/<session-id>/root` and keeps that folder for its whole
L 393 | life. After launch, a background step renames only the branch to
L 394 | `ao/<slug>/root` (numeric suffix when the namespace is occupied) in every
L 395 | repository of the task and records it on the session and its repository rows
L 396 | together, only after a start that succeeded. The session also keeps the
L 397 | temporary branch it replaced: a full-row write from an older read never puts it
L 398 | back, and generic row writes never change the title. The title is applied first
L 399 | and needs no project gate; the rename's deadline starts once the gate is held, so
L 400 | another start's long setup cannot use it up.
L 401 | Failure, invalid output, or a full four-call naming limit uses a local prompt
L 402 | slug; prompts without usable ASCII words fall back to the session ID, which keeps
L 403 | the temporary branch. Generated slugs prefer two short words, allow at most three,
L 404 | and are capped at 24 characters. The rename is skipped once the temporary branch
L 405 | is pushed, because the agent's next plain `git push` would name another remote
L 406 | branch. Branches the agent made or remembers under the temporary branch stay
L 407 | attributed to the session, below any session currently on that name, so its PRs
L 408 | are found after the rename. A rename the session row does not accept is put back
L 409 | exactly. When a rename or its undo stops partway, the session and each
L 410 | repository row record the branch that checkout holds. Session IDs
L 411 | remain unchanged. Explicit CLI/API session titles are preserved. Explicit
L 412 | branches, promptless sessions, Scratch sessions, and existing sessions keep their
L 413 | naming behavior.
L 414 | The session's `branchNaming` flag is set from the start of naming until the
L 415 | rename lands or is skipped, cleared early while the rename waits for the project
L 416 | gate, and cleared at startup. The desktop and mobile app hide the provisional
L 417 | branch behind a text shimmer with a randomly selected naming label while the flag
L 418 | is set or the worktree step is unfinished. The label stays stable across updates
L 419 | while it is displayed.
L 420 | 
```
## [1b] Ayni repo — worktree yasam dongusu + controller devri (handoff)

> MUSTAKIL "worktree lifecycle" baslikli bolum repoda YOK → **substituted**:
> controller devri icin L421-440 ("Session interface handoff"), session/
> worktree yasam dongusunun kapanisi icin L962-981 ("Termination guardrails").
> Ilave isaret (verbatim alinti degil): L1359 load-bearing kural
> "Never force-delete dirty worktrees"; L391 worktree yol sozlesmesi
> `worktrees/<project-id>/<session-id>` zaten [1] govdesinin icinde.

```
source_repo: https://github.com/OrchestratorInc/agent-orchestrator
source_path: docs/architecture.md
ref: main @ cab1f8d1570ea64eab9aeb8daa1ffd992a2b2425 (commit 2026-11-20T10:15:28Z)
fetched_at: 2026-11-20T11:21Z
license: Apache-2.0
lines: 20 + 20 = 40 alinti satiri
lines_quota: iste kap <=40
```

```text
L 421 | ### Session interface handoff
L 422 | 
L 423 | An interface switch is a controller replacement inside the existing AO session,
L 424 | not a new session. The session id, optional project, workspace, lifecycle facts,
L 425 | and provider-native conversation id stay the same. For project sessions, branch
L 426 | and PR ownership also stay the same. Only the mode-owned controller changes.
L 427 | 
L 428 | The generic coordinator lives in `session_manager`; providers opt in through the
L 429 | small `AgentInterfaceHandoff` capability only after their TUI resume id and Chat
L 430 | protocol id are proven to name the same native conversation. Claude Code and
L 431 | Codex currently satisfy that contract. Merely having a Chat/ACP driver is not
L 432 | enough to enable switching for another harness.
L 433 | 
L 434 | The native ID handed over is the current Terminal conversation, which can differ
L 435 | from the last Chat provider (for example after replacing an orchestrator). This
L 436 | does not prove that the new provider inherited the old context. Session Manager
L 437 | reserves a `ChatProviderHandoff` only from a matching durable TUI→Chat transition;
L 438 | ordinary resumes retain the exact-handle check. Chat resumes the verified target,
L 439 | reconciles only its provider scope, and prepares a visible context boundary.
L 440 | Lifecycle and SQLite atomically publish that boundary, native history, controller
--- [gap L441-961: ayni dosyada ara bolumler] ---
L 962 | ### Termination guardrails
L 963 | 
L 964 | The lifecycle manager only terminates when **all** conditions are met:
L 965 | 
L 966 | ```mermaid
L 967 | flowchart TD
L 968 |     Check{Can terminate?}
L 969 |     Check -->|No| Keep[Keep running]
L 970 | 
L 971 |     Check -->|Yes| AllDead{Runtime AND<br/>process dead?}
L 972 |     AllDead -->|No| Keep
L 973 |     AllDead -->|Yes| NoRecent{No recent<br/>activity?}
L 974 |     NoRecent -->|No| Keep
L 975 |     NoRecent -->|Yes| NoPR{No merged PR<br/>ownership?}
L 976 |     NoPR -->|No| Keep
L 977 |     NoPR -->|Yes| Terminate[Mark terminated]
L 978 | 
L 979 |     Terminate --> Cleanup[Trigger cleanup]
L 980 |     Cleanup --> CDC[CDC event]
L 981 |     CDC --> UI[Dashboard update]
```
---

## [2] NousResearch/hermes-agent — stable → context → volatile tier duzeni (prompt-assembly.md L27-63)

```
source_repo: https://github.com/NousResearch/hermes-agent
source_path: website/docs/developer-guide/prompt-assembly.md
ref: main @ 5b3cb3059fe84cd9ba139e557f04981849596aee (commit 2026-11-20T11:08:37Z)
fetched_at: 2026-11-20T11:21Z
license: MIT
lines: 37 alinti satiri (L27-63)
lines_quota: iste kap <=80 (her iki alt bolum toplaminda da altta)
```

```text
L  27 | ## Cached system prompt layers
L  28 | 
L  29 | The cached system prompt is assembled as three ordered tiers (see `agent/system_prompt.py`):
L  30 | 
L  31 | 1. **stable** — identity (`SOUL.md` or fallback), tool/model guidance, coding operating brief
L  32 | 2. **context** — caller-supplied `system_message`, project context files (`.hermes.md` / `AGENTS.md` / `CLAUDE.md` / `.cursorrules`), then the worktree-dependent git workspace snapshot, operator instructions and platform hints
L  33 | 3. **volatile** — skills index, built-in memory snapshot (`MEMORY.md`), user profile snapshot (`USER.md`), external memory-provider block, timestamp/session/model/provider line, then runtime environment hints (host / home / **current working directory**)
L  34 | 
L  35 | The final system prompt is then joined as: `stable` → `context` → `volatile`.
L  36 | 
L  37 | This ordering matters for precedence discussions:
L  38 | - skills are part of the **stable** tier
L  39 | - memory/profile snapshots are part of the **volatile** tier
L  40 | - both are still in the cached system prompt (they are not injected as ad-hoc mid-turn overlays)
L  41 | 
L  42 | Inside the context tier the shared project files come **before** anything naming the current worktree.
L  43 | Sessions of one project running in different git worktrees then share a prompt prefix covering the whole
L  44 | context block, instead of stopping at the first cwd-dependent line — that prefix is what a longest-prefix
L  45 | provider cache reuses. A session with no workspace snapshot keeps its trailing guidance in the stable
L  46 | tier; the runtime environment block always ends the volatile tier.
L  47 | 
L  48 | Consequence for stored prompts: `_stored_prompt_matches_runtime()` (`agent/conversation_loop.py`) reads
L  49 | the first host-info paragraph after the rendered `# Hermes runtime environment` boundary, with a
L  50 | closing marker at the absolute end distinguishing this layout from legacy prose quoting the heading.
L  51 | The runtime boundary follows all project, operator, memory and plugin text, so examples in those
L  52 | blocks do not masquerade as the runtime cwd. Model/provider are read before the runtime boundary,
L  53 | excluding embedder descriptions. `Platform:` is deliberately not an identity field: a surface switch
L  54 | (desktop ↔ TUI) keeps the stored bytes and delivers the current surface's guidance as a one-shot note on
L  55 | the per-turn user-message channel (`agent/surface_switch.py`), so the cached prefix survives (#104414). The
L  56 | `<available_skills>` index is kept the same way: every turn compares it with the index the session would
L  57 | build now (`agent/skills_index_delta.py`, called from `build_turn_context` so long-lived CLI/TUI/Desktop
L  58 | agents are covered, not only prompt restores), and a difference (new index rows, removed names) rides
L  59 | the same one-shot note channel, sent only when the difference changes. The in-process index cache is
L  60 | keyed on the skill files' signatures, so a change written by another process is seen too. The index
L  61 | itself converges at the next rebuild boundary (compaction). Legacy prompts retain their original
L  62 | host-before-context anchor, so prompts persisted before the reorder still validate.
L  63 | 
```
## [2b] Ayni repo — cache breakpoint yerlesimi

> prompt-assembly.md somut `cache_control` breakpoint yerlesimini
> icermiyor → **substituted**: ayni konulu bolum
> `context-compression-and-caching.md` L796-833'den alindi.

```
source_repo: https://github.com/NousResearch/hermes-agent
source_path: website/docs/developer-guide/context-compression-and-caching.md
ref: main @ 5b3cb3059fe84cd9ba139e557f04981849596aee (commit 2026-11-20T11:08:37Z)
fetched_at: 2026-11-20T11:21Z
license: MIT
lines: 38 alinti satiri (L796-833); [2]+[2b] = 75
lines_quota: iste kap <=80
```

```text
L 796 | ## Prompt Caching (Anthropic)
L 797 | 
L 798 | Source: `agent/prompt_caching.py`
L 799 | 
L 800 | Reduces input token costs by ~75% on multi-turn conversations by caching the
L 801 | conversation prefix. Uses Anthropic's `cache_control` breakpoints.
L 802 | 
L 803 | ### Strategy: system_and_3
L 804 | 
L 805 | Anthropic allows a maximum of 4 `cache_control` breakpoints per request. Hermes
L 806 | uses the "system_and_3" strategy:
L 807 | 
L 808 | ```
L 809 | Breakpoint 1: System prompt           (stable across all turns)
L 810 | Breakpoint 2: 3rd-to-last non-system message  ─┐
L 811 | Breakpoint 3: 2nd-to-last non-system message   ├─ Rolling window
L 812 | Breakpoint 4: Last non-system message          ─┘
L 813 | ```
L 814 | 
L 815 | ### How It Works
L 816 | 
L 817 | `apply_anthropic_cache_control()` deep-copies the messages and injects
L 818 | `cache_control` markers:
L 819 | 
L 820 | ```python
L 821 | # Cache marker format
L 822 | marker = {"type": "ephemeral"}
L 823 | # Or for 1-hour TTL:
L 824 | marker = {"type": "ephemeral", "ttl": "1h"}
L 825 | ```
L 826 | 
L 827 | The marker is applied differently based on content type:
L 828 | 
L 829 | | Content Type | Where Marker Goes |
L 830 | |-------------|-------------------|
L 831 | | String content | Converted to `[{"type": "text", "text": ..., "cache_control": ...}]` |
L 832 | | List content | Added to the last element's dict |
L 833 | | None/empty | Added as `msg["cache_control"]` |
```

> Tier ↔ breakpoint baglantisi (her iki alintinin kesisimi): L35/L42-46'daki
> `stable → context → volatile` birlesimi ve "paylasilan worktree-oncesi
> prefix" kurali, L809'daki `Breakpoint 1: System prompt` ile ayni
> varsayimlari paylasiyor — salt prefix degismezligi cache'i kurtariyor.
---

## [3] WEB (opsiyonel, kota kalan) — Orca orchestration: Koordinator→worker bolme + sonuc toplama sozlesmesi

```
source_repo: https://orca.dev/docs/cli/orchestration (web page, repo degil)
source_path: /docs/cli/orchestration
ref: page as served 2026-11-20 (canli fetch; kullanici yuklemesi snapshot ile icerik karsilastirmasi yapildi)
fetched_at: 2026-11-20T11:21Z
license: page'de telif belirtilmedi (docs → sadece kisa/atomik alinti)
lines: 43 (kap <=60)
lines_quota: <=60
```

```text
CORE MODEL (Koordinator ustu):
  - Run = durable namespace + coordinator inbox; never schedules or places workers.            [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Core model" bullet 1]
  - Task = work item with spec, dependencies, status: pending|ready|dispatched|completed|failed|blocked. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Core model" bullet 2]
  - Dispatch = one attempt of a task on a terminal; lifecycle authority for worker_done/heartbeat. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Core model" bullet 3]
  - Message = inbox mail (status, dispatch, worker_done, escalation, question, heartbeat, ...).  [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Core model" bullet 4]
  - Decision gate = coordinator-owned question that blocks a task until resolved.                [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Core model" bullet 5]
  - Completion authority comes from the active dispatch context; worker_done AND heartbeat should include both taskId and dispatchId. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Core model" para 2]
  - Nested workers: workers may start helper workers up to "Nested worker depth" (default 4); stopping a worker also stops its helpers. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="intro para 3"]

BOLUM MEKANIGI (coordinator -> worker):
  orca orchestration run-create --objective "<goal>" --json                                      [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Preferred supervised loop" code block]
  orca orchestration task-create --spec "<spec>" --task-title "<title>" --json                   [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Preferred supervised loop" code block]
  orca orchestration worker-start --task <taskId> --worktree current --agent codex --json        [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Preferred supervised loop" code block]
  orca orchestration worker-start --task <taskId> --worktree new-child --name <n> --agent <a> --setup run --json   (omit --name to auto-generate) [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Preferred supervised loop"]
  Per-worker --model (opaque provider id) / --effort apply to that launch only; neither combines with --terminal. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Preferred supervised loop" para after code]
  Heartbeats: Settings -> Agent Orchestration, interval 1-60 min (default 5); changes apply to newly dispatched workers only. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Preferred supervised loop" para]
  Federated: worker-start --on <host> --worktree new-top-level --repo <selector> ...; later commands route by Dispatch ID (do not repeat --on). [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Federated workers"]
  Low-level topology: orca worktree create / orca terminal wait --for tui-idle / orca orchestration dispatch --task <taskId> --to <workerHandle> --inject. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Low-level dispatch"]

SONUC TOPLAMA SOZLESMESI (worker -> coordinator):
  orca orchestration check --wait --types worker_done,escalation,question --timeout-ms 900000 --json   (process every message in a Delivery, then ack) [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Preferred supervised loop" wait block]
  orca orchestration check --ack <deliveryId> --wait ...   default check = bound Run's oldest unacked Delivery (FIFO); --peek/--all do not consume mail. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Messaging notes"]
  orca orchestration send --type worker_done --subject "..." --body "..." --task-id <taskId> --dispatch-id <dispatchId> --outcome succeeded|failed --files-modified "path" --json [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Preferred supervised loop" completion block]
  Worker contract: send worker_done EXACTLY ONCE, even on failure, with --outcome; short --body = what was done / found / remains. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Worker contract" bullets 1-2]
  Include both task and dispatch IDs so stale retries cannot complete the wrong dispatch; send heartbeat only when the dispatch brief requests it. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Worker contract" bullets 3-4]
  Blocking questions go through the coordinator: orca orchestration ask --to <coordinatorHandle> --question ... --options ... --json (single JSON object, pipeable to jq). [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Worker contract" + ask block]
  gate-create --task <taskId> --question ... --options '[...]' / gate-resolve --id <gateId> --resolution ... for DAG decision gates. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Decision gates"]
  Post-completion: worker-release archives inspectable output then closes only the coordinator-owned terminal; use worker-read after release; worker-retain keeps a settled worker live. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Preferred supervised loop" inspect/recover block]
  Retry placement is explicit: --retry-of <dispatchId> does not inherit --on/worktree. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Preferred supervised loop" inspect/recover block]
  Group addresses (@all, @idle, @claude, @codex, @worktree:<id>, ...) must NEVER be used for worker_done/heartbeat. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Messaging notes"]
  Recovery: dispatch-show --task <taskId> [--preamble]; task-update --id <taskId> --status blocked --result '{"reason":...}'; reset is runtime-global - do not run while another coordinator is active. [WEB_CITATION: https://orca.dev/docs/cli/orchestration, locator="## Recovery"]
```

---

## Kapsam disi (ISTEME — bu turda BILEREK cekilmedi)
firecrawl ek endpoint'leri; rea kalani; orca relay-bench kalani; claw-code
approval_tokens.rs; codex compact_remote_v2.rs / guardian govdesi; sizinti
prompt koleksiyonlari; onceki turlarin repolari.

## Kota tablosu
| Kaynak | Cekilen satir | Istemenin kapsami |
|---|---|---|
| [1]+[1b] OrchestratorInc/agent-orchestrator | 63 + 40 = 103 | <=80 + <=40; repo kumule <=400 ✓ |
| [2]+[2b] NousResearch/hermes-agent | 37 + 38 = 75 | <=80; repo kumule <=400 ✓ |
| [3] orca.dev (WEB) | 43 | <=60 ✓ |

## Orkestrasyon ozguzellikleri (kayit bazli karsilastirma)
1. **Tek-canli-controller** — her iki AO akisinde de bir oturumun ayni anda
   tek controller'i var; spawn'da "Claim controller generation" (fence),
   handoff'da "controller fence again after provider I/O" (L378/L440).
2. **Durable id + stale-retry koruması** — Orca `taskId`+`dispatchId` ikilisini
   worker_done/heartbeat'de zorunlu kiliyor ("stale retries cannot complete
   the wrong dispatch"); AO ayni prensibi `MarkSpawned` + CDC ile kuruyor.
3. **Isolation = worktree/directory** — AO: `worktrees/<project-id>/<session-id>`
   tek klasor omur boyu; Orca: `--worktree current|new-child|new-top-level`.
4. **Cache-dostu tier sirasi** — Hermes: degeri degisen (cwd/worktree) satirlar
   stable+context prefix'inden SONRA; Anthropic tarafinda Breakpoint 1 =
   system prompt, geri kalan 3 breakpoint rolling window.
5. **Bolme sozlesmesi** — Run(namespace)→Task(spec+deps)→Dispatch(attempt)
   →worker→`worker_done(exactly once, outcome)`→coordinator ack; nested
   worker depth default 4, helper'lar parent ile birlikte durur.
