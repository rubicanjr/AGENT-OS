# OFFICE EVENT CONTRACT — ofisin sinir sistemi (D-117)

**Modul:** `tools/office_stream.py` (216 satir) · **Akis:** `office_events.jsonl` (repo koku, versiyonlanir) · stdlib-only, ag/LLM yok.

## 1. Neden

v9 §8: ortak olay sozlesmesi dosyasi yok; tasiyici 4 daginik mekanizma (subscribe/heartbeat/callback/DOM).
v9 §4d: sahiplik state disinda -> UI bilemez. v9 §5c: durum degisimi olay YAYMIYOR.
v9 §11: sessiz reddetme (`{}`, `return`) -> her RED olay uretir.
D-116 rolleri kagitta kaldi; bu sozlesme rolleri olay-temelli **gercek** kilar.

## 2. Olay semasi (9 alan)

| Alan | Tip | Zorunlu | Eksikse davranis |
|---|---|---|---|
| `seq` | int | yazimda atanir | — (append hesaplar) |
| `ts` | ISO8601Z str | hayir | `_now()` ile doldurulur |
| `decision_id` | str | **EVET** | `BLOCKED: missing_field:decision_id`, yazilmaz |
| `task_id` | str | **EVET** | `BLOCKED: missing_field:task_id`, yazilmaz |
| `role` | ARCHITECT/BUILDER/VERIFIER/COMMITTER/SYSTEM | **EVET** | `BLOCKED: bad_role:<x>` |
| `action` | str | **EVET** | `BLOCKED: missing_field:action` |
| `status` | OK/RED/BLOCKED | **EVET** | `BLOCKED: bad_status:<x>` |
| `detail` | str | hayir | `""` |
| `evidence_sha256` | str | hayir | `sha256(detail)[:16]` |

`task_id` zorunludur: chat -> task baglantisi kopmaz (Agent Space G2).

## 3. Durumlar (5) ve gecis kurali

`SCHEDULED` · `IN_PROGRESS` · `WAITING_DECISION` (insan onayi bekliyor, Agent Space "?") · `ON_HOLD` · `DONE`.

- Gecis yalniz `action = "TRANSITION:<DURUM>"` + `status="OK"` olayi ile olur. Durum olay disinda tutulmaz.
- Gecis olayi yoksa task `SCHEDULED` varsayilir (kanban bos kalmaz).
- **Reddedilen gecis de olay uretir**: `status="RED"` + gerekce `detail`'de. Sessiz ret YOK.
- Bilinmeyen durum (`TRANSITION:PENDING`) -> `BLOCKED: bad_state:PENDING`, dosyaya yazilmaz, crash yok.

## 4. Append-only + seq

- `append()` yalniz `"a"` modu; tek satir = tek `json.dumps` + `\n`.
- `seq = son gecerli kaydin seq + 1`; bos dosyada 1. Bozuk satirlar seq hesabinda atlanir.
- Yazim UTF-8 **BOM-SUZ** (ilk bayt `{`); okuyucu `utf-8` acar.
- [CAPABILITY_GAP: multi_writer_lock] tek yazar varsayimi; paralel iki surec seq atlatabilir (D-119).
- [CAPABILITY_GAP: rotation] dosya sinirsiz buyur; TTL/kompaksiyon yok.

## 5. Bozuk satir -> BLOCKED sentinel (fail-closed, pipeline durmaz)

`read_events()` gecersiz JSON veya eksik/yanlis alanli satir icin `PARSE_ERROR` sentinel kaydi uretir
(`role=SYSTEM`, `status=BLOCKED`, `detail=<gerekce>`) ve **okumaya devam eder**. Tek bozuk satir tum ofisi durdurmaz.

## 6. Kanban ve insan kuyrugu

- `board()` 5 kolon: `STATE | TASK_ID | DECISION | ROLE | STATUS`. Kolon sirasi sabit (G6).
- Satir sirasi `(durum sirasi, task_id, decision_id)` — ayni girdi ayni tabloyu verir.
- `waiting()` yalniz `WAITING_DECISION` task'lari listeler: insan onayi kuyrugu.

## 7. Viewer kurali (salt-okuyucu)

`--show`, `board()`, `waiting()`, `read_events()` dosyaya **hicbir zaman** yazmaz (m=0).
Salt-okuma testi O12 ile olculur: boyut ve satir sayisi once/sonra ayni.

## 8. CLI

`--self-test` (O1..O14) · `--demo` (brief -> kod -> verify -> commit -> WAITING_DECISION) · `--show` ·
`--emit <decision_id> <task_id> <role> <action> <status> [detail]`.

## 9. Capability gaps

multi_writer_lock · rotation · no_pii_scan (`detail` ham metin, G5 gerilimi) · viewer_cli_only (3D/tkinter D-121).
