# OFFICE VIEW — masaustu gosterim katmani (D-121)

**Modul:** `tools/office_view.py` (189 satir) · stdlib-only (tkinter lazy) · `office_stream` **salt-okunur import** (0 satir degisiklik).

## 1. Mantik / cizim ayrimi (TRAP-T9)

| Katman | Icerik | Test |
|---|---|---|
| **Saf** (tkinter yok) | `status_color()`, `compute_layout()`, `board_columns()`, `waiting_count()` | V1..V5, V8 — headless kosar |
| **GUI** (lazy `import tkinter`) | `render()`, `_draw()`, `smoke()` | V10 `--smoke`, V6 lazy kaniti |

`import office_view` tkinter yuklemez (V6 subprocess ile kanitli). Headless makinede `--smoke` SKIP + exit 0 (capability gap, fail-closed DEGIL).

## 2. Durum renkleri (v9 §5 → renk+ikon)

| Durum | Hex | Isaret |
|---|---|---|
| SCHEDULED | `#9e9e9e` gri | — |
| IN_PROGRESS | `#4caf50` yesil | — |
| WAITING_DECISION | `#f5c518` sari | **"?" balonu** (Agent Space G1) |
| ON_HOLD | `#ff9800` turuncu | — |
| DONE | `#2196f3` mavi | — |

## 3. Masa yerlesimi (G6 deterministik)

`DESKS`: rol basina sabit yuva, `ROLES` sirasina gore `x = 40 + i*170`, `y = 40`. Ayni rol cok task isliyorsa **son event'in** `task_id`/durumu gosterilir (V3). Cikti sirasi `ROLES` sabittir; ayni girdi ayni listeyi verir (V2).

## 4. Kanban (D-117 uyumu)

`board_columns()` 5 kolonu `stream.State` enum sirasinda dondurur — `office_stream.board()` ile ayni sira (G6). Pencere altinda mini kanban: `STATE (n)` + ilk 6 task.

## 5. Salt-okuyucu kurali + tek istisna

`read_events`/`states`/`board`/`waiting` hicbir zaman yazmaz; V11 boyut+satir sayisini once/sonra olcer (m=0). **Tek istisna:** pencere kapatilirsa `SYSTEM / viewer_closed` olayi `stream.emit` ile yazilir (islem gecmisi). Viewer state **degistirmez**; olay yalniz kapanis kaydidir.

## 6. Yenileme

`root.after(REFRESH_MS=3000, tick)` — dosya 3 sn'de bir salt-okunur (inotify yok, stdlib). "Yenile" butonu `after` beklemeden cizer; "Kuyruk" butonu `waiting()` listesini popup'ta gosterir.

## 7. CLI

`--self-test` (V1..V12) · `--layout-test` (saf katman tablosu) · `--smoke` (1 sn pencere) · `--show` (kanban) · `--render [path]`.

## 8. Capability gaps

`headless_gui_untested` (piksel testi yok) · `single_user_view` (tek pencere) · `poll_not_watch` (3 sn polling) · `no_asset_images` (emoji/renk; 3D/asset YOK — lisans tuzagindan kacinma).
