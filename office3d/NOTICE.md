# NOTICE — D-123 OFFICE 3D VIEWER

## Ucuncu taraf bilesen

**three.js** — r169 (`three.module.min.js`)
- Telif: `Copyright 2010-2024 Three.js Authors`
- Lisans: **MIT** (`SPDX-License-Identifier: MIT`)
- Kaynak: `https://unpkg.com/three@0.169.0/build/three.module.min.js`
- Vendor yolu: `vendor/three.module.min.js`
- Boyut: **687458 bayt**
- SHA256: `F7CEE3C7533449A1505CC12CB5128B89E3D4FD3D7EA62B05F9F5464A217472EE`
- Indirme: tek seferlik `curl` (build zamaninda). **CDN runtime import YOK** — importmap yerel dosyaya isaret eder.

MIT lisans metni: `https://github.com/mrdoob/three.js/blob/r169/LICENSE`

## Asset beyani

Bu projede **harici 3D model, doku, sprite veya gorsel dosyasi YOKTUR.**
Sahnedeki tum geometri kodda prosedurel uretilir:

| Nesne | Primitif |
|---|---|
| Zemin | `PlaneGeometry` |
| Grid | `GridHelper` |
| Mavi cerceve | `EdgesGeometry` + `BoxGeometry` + `LineSegments` |
| Masa / monitor / koltuk | `BoxGeometry` |
| Karakter govde | `CapsuleGeometry` |
| Karakter kafa | `SphereGeometry` |
| "?" balonu | `CanvasTexture` + `Sprite` (canvas 2D ile cizilir) |

**Stil referansi kullanici ekran goruntusudur (fikir duzeyinde).** O projenin `.glb`
modelleri CC BY-NC 4.0 lisansli oldugu icin **kullanilmadi, kopyalanmadi, indirilmedi.**
Yalniz gorsel dil (low-poly beyaz ofis + renkli kapsul karakter) ilham alindi; geometri
sifirdan kodla uretildi.

## Bridge sozlesmesi atfi

Veri kaynagi: **D-122 OFFICE_BRIDGE** (`tools/office_bridge.py`, `http://127.0.0.1:8765`).
Kullanilan endpoint'ler ve beklenen sekiller:

| Endpoint | Beklenen |
|---|---|
| `GET /events` | `Event[]` — 9 alan (`seq,ts,decision_id,task_id,role,action,status,detail,evidence_sha256`) |
| `GET /board` | `{columns:[5], rows:[[state,task,decision,role,status],...]}` |
| `GET /waiting` | `string[]` |
| `GET /health` | `{ok,journal,events}` |

Olay semasi: **D-117 OFFICE_EVENT_CONTRACT** (`tools/office_stream.py`). Kritik ayrim:
`status` = `OK|RED|BLOCKED` (kayit durumu), is akisi durumu **`action` = `TRANSITION:<STATE>`**
icinde tasinir. Viewer durumu yalniz `action`'dan okur.

## Read-only beyani

Viewer journal'a **YAZMAZ.** Yalniz `GET` istekleri atar. Yazma yolu kodda yoktur.
`POST/PUT/DELETE/PATCH` bridge tarafinda 405 ile reddedilir (D-122 B6).
