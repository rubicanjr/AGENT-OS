# AGENT OS — OFFICE 3D VIEWER (D-123)

Tarayicida low-poly 3D ofis sahnesi. Veri kaynagi **yalniz** D-122 bridge.
Cekirdek (`tools/*.py`, `superagent/*`) **0 satir degisiklik**.

## Calistirma

**1) Bridge** (AGENT OS klasorunde): `python tools\office_bridge.py --serve`
**2) Viewer** (bu klasorde): `python serve.py`
**3) Tarayici:** `http://127.0.0.1:8899/`

`serve.py` neden gerekli: `office3d.js` ESM `import "three"` kullanir; tarayici `file://`
uzerinden modul importunu CORS ile bloklar. `index.html`'i cift tiklamak **calismaz**.

Surukle = dondur · Tekerlek = zoom · Karakter uzerine gel = bilgi karti · 2 sn otomatik poll.

## Parity checklist

- [x] 5 rol sabit masa yuvasi; renk: ARCHITECT mor, BUILDER mavi, VERIFIER yesil, COMMITTER turuncu, SYSTEM gri
- [x] Durum: SCHEDULED soluk, IN_PROGRESS renkli+bob, WAITING_DECISION sari+"?", ON_HOLD egik, DONE mavi
- [x] Durum `action` = `TRANSITION:<STATE>`'ten okunur (`status` OK/RED/BLOCKED DEGIL)
- [x] `/events` 2 sn poll; rol basina **son** olay kazanir
- [x] Hover raycast bilgi karti (role, task_id, decision_id, status, ts)
- [x] Alt kanban: `/board` 5 kolon sabit sira + sayac
- [x] Orbit kamera (drag+wheel), ek dosya yok
- [x] Kopma: HUD kirmizi `BRIDGE OFFLINE`, sahne korunur, crash yok
- [x] Read-only: yalniz GET; journal'a yazma yok
- [x] Prosedurel geometri; harici model/asset/CDN runtime yok

## Dosyalar

`index.html` 56 · `office3d.js` 296 · `serve.py` 58 · `vendor/three.module.min.js` (r169 MIT) · `NOTICE.md` 55 · `D-123.json` (QA).

## Gaps

`js_unit_tests_yok` (node --check + stub harness ile mantik dogrulandi) · `poll_not_push` (SSE/WS D-124) · `gpu_browser_bagimli` (headless render dogrulanmadi) · `tek_viewer` · `walk_animasyon_yok` (bob var)
