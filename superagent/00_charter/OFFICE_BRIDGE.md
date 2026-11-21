# OFFICE_BRIDGE — D-122 localhost salt-okur JSON koprusu

`tools/office_bridge.py` — `office_events.jsonl` journal'ini HTTP uzerinden **salt-okur** servis eder.
Tarayici `file://` fetch edemez; kopru bu kisiti asmak icin var. **YAZMA YOLU YOK.**

## Endpoint tablosu

| Endpoint | Metod | Donus | Kaynak |
|---|---|---|---|
| `/health` | GET | `{"ok":true,"journal":"<mutlak yol>","events":<satir sayisi>}` | dosya satir sayimi |
| `/events` | GET | `Event[]` (tum alanlar, semali) | `stream.read_events()` |
| `/board` | GET | `{"columns":[5 kolon],"rows":[[state,task,decision,role,status],...]}` | `stream.states()` |
| `/waiting` | GET | `["T2",...]` yalniz `WAITING_DECISION` | `stream.waiting()` |
| diger yol | GET | `404 {"error":"not_found","path":...}` | — |
| POST/PUT/DELETE/PATCH | * | `405 {"error":"method_not_allowed"}` | `_deny` |

Bozuk JSON satiri okumayi **durdurmaz**: `PARSE_ERROR` sentinel (`status=BLOCKED`) uretilir, sonraki satirlar okunur (fail-closed). Journal yoksa `[]` / `events=0` doner — crash YOK.

## Salt-okur kurali

- `payload()` hicbir zaman yazmaz; yalniz `read_events` / `states` / `waiting` cagirir.
- Self-test B11 olcer: isteklerden once/sonra journal boyutu ve satir sayisi **degismez**.
- `log_message` kapali: journal icerigi sunucu loguna YAZILMAZ.

## Localhost-only

`HOST = "127.0.0.1"` sabit; `0.0.0.0` bind YOK (B9 olcer). Uzaga acilirsa **REJECT** — auth/TLS yok.

## Windows close davranisi (olculmus kok neden)

Windows'ta soket `close()` abortive **RST** uretiyor; istemci `ConnectionResetError` aliyor. HTTP/1.1 ve `SO_LINGER` yetmedi (0/8 -> 4-7/8 fail). Cozum `finish()` icinde: **EOF'a kadar drain -> sonra `shutdown(SHUT_WR)` -> `super().finish()`**. Olcum: drain->shutdown 0/50 fail (en kotu 25ms); shutdown->drain 9/50 fail + 5s stall (REDDEDILDI).

## Gap beyani

| Gap | Aciklama |
|---|---|
| `no_auth_no_tls` | localhost guveni; auth/TLS yok, uzaga acilirsa REJECT |
| `poll_not_push` | SSE/WebSocket yok; istemci polling yapar (D-123 adayi) |
| `cors_wildcard` | `Access-Control-Allow-Origin:*` — yerel salt-okur veri icin kabul, beyanli |
| `single_journal` | tek journal dosyasi servis edilir; coklu journal yok |

`[UNMEASURED]` CORS/`file://` kisiti genel bilgi; bu turde tarayici ile olculmedi.

## D-123 koprusu

`poll_not_push` gap'i D-123 adayidir: SSE/WebSocket push katmani. Mevcut GET sozlesmesi korunur,
push eklendiginde `/board` + `/waiting` semasi **degismez** (geriye uyumlu).
