# MEMORY - AGENT OS Persistent Memory
Scope: PERSISTENT (yalnizca verified girdiler) + SESSION_ONLY blok
SonGuncelleme: 2026-11-19
Format: agents.md (human-readable, append-only, agent-managed)

## Kullanim Kurallari
- memory.save() yalnizca provenance'li girdi yazar (G-F32)
- verified=False girdiler buraya DEGIL, UNVERIFIED_CLAIMS.md'ye gider
- PII/credential otomatik redaction (G5)
- SESSION_ONLY blogu oturum sonunda temizlenir

## Ogrenilen Dersler (append-only)
- D-96: loop 5 satir core; harness = budget + guard + verification + tracing
- D-97: compaction sirasi CLEAR -> SUMMARY -> OPAQUE(gap); tool_call/result pair bozulmaz
- D-98: approvals kodda, prompt'ta degil; read_only paralel, write sirali
- D-99: memory write icin provenance gate sart (OF-014, henuz acik)
- D-102: approvals V2 - exec-policy deterministik exit (0 kos / 1 onay / 2 blok), pause != cancel (checkpoint.json), resume varsayilan KAPALI, live arac opt-in (LIVE_TOOLS)

## Acik Gap'ler
- heterogeneous_verifier_runtime, pass_k_runner, fresh_context_runner
- token_meter_runtime, privacy_enforcement_glue, trace_sink_rotation
- tool_registry_runtime, test_runner_integration, in_flight_call_preemption

## SESSION_ONLY (oturum sonunda silinir)
