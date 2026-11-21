# OFFICE DISPATCHER — otopilot katmani (D-118)

**Modul:** `tools/office_dispatch.py` (161 satir) · stdlib-only, ag/LLM yok · D-116 `role_gate` + D-117 `office_stream` **salt-okunur import** (0 satir degisiklik).

## 1. Neden

D-116 rol ayrimi ve D-117 olay sozlesmesi vardi ama zincir **elle** kosuluyordu: VERIFIER script'i ayri, commit ayri, audit ayri. Dispatcher bu ucu tek komuta indirir. BUILDER otomatiklesmez (TRAP-T8).

## 2. Adimlar (sirali)

| # | Adim | Basarisizlik |
|---|---|---|
| a | `dispatch_start` olayi (role=SYSTEM) | — |
| b | `scripts/office_verifier_<did>.ps1` kosulur | script yok -> `ON_HOLD/BLOCKED` |
| c | cikti parse: **son** `gate_exit=` satiri | satir yok -> DENY (fail-closed) |
| d | DENY -> `ON_HOLD` + FAIL | — |
| e | `role_gate.check(commit)` interlock | DENY -> `ON_HOLD` + FAIL |
| f | DECISION_LOG satiri (varsa skip) | — |
| g | `git add -A` + `git commit` | exit!=0 -> `ON_HOLD` |
| h | `independent_audit.py --decision <did>` | exit!=0 -> `ON_HOLD` |
| i | audit 0 -> `TRANSITION:DONE` + PASS | — |

## 3. VERIFIER script naming

`decision_id` -> dash silinir, kucuk harf: `D-118` -> `scripts/office_verifier_d118.ps1`. Script onceden kurulmus olmali (gap `verifier_script_required`); D-118+ icin template yok.

## 4. COMMITTER adimlari

Yalniz gate ALLOW **ve** interlock ALLOW sonrasi: log satiri -> `git add -A` -> `git commit -m "<did>: office dispatch"` -> audit. Commit mesaji sabittir; `nothing to commit` cikisi hata sayilmaz.

## 5. Batch semantigi

`--batch id1,id2,...` sirali kosar, **FAIL-stop**: ilk FAIL'de durur, kalan kosulmaz. Cikti JSON listesi; tum PASS degilse exit 1.

## 6. Olay yayinlama

Her adim D-117 sozlesmesine uyar: `dispatch_start` -> `TRANSITION:DONE` veya `TRANSITION:ON_HOLD`. `task_id = decision_id`. Olay yazimi basarisizsa adim `steps`'te `...:BLOCKED` gorunur, sessiz yutulmaz (v9 §11).

## 7. BUILDER gap'i

Dispatcher BUILDER'i **cagirmaz** — Kilo Code oturum API'si yok (TRAP-T8). Zincir VERIFIER+COMMITTER'dir; BUILDER manuel kalir. D-119'da degerlendirilir.

## 8. Capability gaps

`builder_manual` · `verifier_script_required` · `no_rollback` (git commit geri alma yok) · `single_machine` (distributed dispatch yok).
