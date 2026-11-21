# OFFICE_CONTROL — D-125 niyet konsolu (kontrol duzlemi)

`tools/office_control.py` — kullanici **NIYET (intent)** gonderir; sunucu **SABIT komut sablonuna** esler ve kosar.
**KEYFI SHELL / PATH / EXEC YOK** (T15). stdlib-only; bind yalniz `127.0.0.1:8767`.

## Endpoint tablosu

| Endpoint | Metod | Token | Donus |
|---|---|---|---|
| `/health` | GET | yok | `{"ok":true,"port":8767,"kinds":8}` |
| `/intents` | GET | zorunlu | `{"kinds":[{kind,label,needs,argv} x8]}` — UI butonlari bu semadan |
| `/intent` | POST | zorunlu | `{kind,exit,tail}` · hata `{error}` · gate DENY `{denied:true}` |
| diger | * | — | `404 not_found` |
| PUT/DELETE/PATCH | * | — | `405 method_not_allowed` |

Kodlar: `401` token yok/yanlis · `403` Origin reddi · `400` allowlist disi kind / regex disi decision_id / injection · `504` timeout.

## Token modeli

Startup'ta `secrets.token_urlsafe(24)`; stdout'a **TEK satir**: `control: http://127.0.0.1:8767  X-Office-Token: <token>`.
Karsilastirma `secrets.compare_digest`. Token **response body / journal / log'a YAZILMAZ** (C13; `_tail()` `[REDACTED]`).
UI token'i yalniz JS degiskeninde tutar; `localStorage`/`sessionStorage` YOK (gap: `token_in_dom_input`).

## Allowlist — 8 kind (sabit)

| kind | sabit argv |
|---|---|
| `status` | `office_stream.py --show` (salt-okur) |
| `health` | `GET 127.0.0.1:8765/health` (offline -> exit 1) |
| `emit` | `office_stream.py --emit <did> <task> <role> <action> <status> <detail>` |
| `verify` | `powershell -ExecutionPolicy Bypass -File scripts/office_verifier_<did>.ps1` |
| `dispatch` | `office_dispatch.py --decision <did>` |
| `gate` | `role_gate.py --check <did> commit COMMITTER rubi-committer` |
| `commit` | **once gate** -> `git add -A` -> `git commit -m "<did>: <msg>"` -> `git log -1` |
| `audit` | `independent_audit.py --decision <did> --module <m> --limit <m>=<n>` (AUDIT allowlist) |

Dogrulama: `decision_id ^D-[0-9]{3}$` · `task_id ^[A-Za-z0-9_.\-]{1,24}$` · `role` ∈ 5 rol · `status` ∈ OK/RED/BLOCKED ·
`action` ∈ `TRANSITION:<5 durum>` veya guvenli belirtec · `detail`/`message` `SAFE_RE` (`; | & $ \` > < " ' \n` **reddedilir**).

## Gate-once-commit kurali

`commit` intent'i kendi basina commit etmez: once `role_gate` kosulur. Cikisin **SON json satiri** otorite (`allowed===true`);
satir yoksa **fail-closed DENY** (server `_allowed()` + UI `gateVerdict()` ayni kural). DENY -> `{denied:true}`, `git` cagrilmaz.

## CORS ve kosum

`Access-Control-Allow-Origin` yalniz `http://127.0.0.1:8899`; **baska Origin -> 403** (C10); `Origin` yoksa (curl/CLI) izin.
Her kosum: timeout `120s` · `tail` **<=40 satir** · journal'a `SYSTEM/intent_<kind>` (detail=exit kodu). Gecersiz kind -> `400`, journal'a yazilmaz.

## Gap beyani

`single_machine_trust` (tek makine, coklu rol yok) · `token_terminal_visible` (token stdout'ta, local risk kabul) ·
`poll_not_push` (SSE yok; UI 5sn health + 2sn kuyruk) · `chat_yok` (D-126 bekliyor; gri panel + etiket, simulasyon YAPILMAZ) ·
`tkinter_konsolsuz` (`office_view.py` DONMUS; konsol yalniz 3D viewer'da) · `tail_limited` (40 satir) ·
`no_rollback` (commit geri alma yok; gate DENY onleyici).

Donmus moduller (`office_view.py`, `office_bridge.py`, `office_stream.py`, `role_gate.py`, `office_dispatch.py`): **0 satir degisiklik**.
