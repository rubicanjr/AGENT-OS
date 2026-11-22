# D-143a BRIEF — UI baglama denetimi + deterministik grid A*

## KARAR ID
D-143a · `scripts/office_binding_check.py` (UI kontrolu -> handler -> sunulan yol) + `office3d_anim.js` icinde saf grid A*.

## ROL
ARCHITECT + BUILDER: Devin. Onay: kullanici mesaji 2026-11-23 00:30 TR (gece emri eki, madde 2). VERIFIER / COMMITTER: kullanici. Bagimsiz review: YAPILMADI (PR `needs-independent-review`).

## HEDEF
(1) Ofis UI'sindaki her kontrolun bir handler'a ve o handler uzerinden sunucunun gercekten sundugu bir yola (`/intents`, `/intent` ya da bridge olay yollari) bagli oldugunu STATIK olarak olcen, negatif testli bir denetim. (2) `office3d_anim.js`'e mobilya hucrelerinden kacinan saf, deterministik grid A* + Node testi. Kanit: self-test sayimlari + exit kodlari.

## KANIT
`office3d/office3d_anim.js` gap notu `carpisma_kacinma_yok` (D-124). Sunucu yollari: `tools/office_bridge.py:12` (`ROUTES`), `tools/office_control.py:152-158`. Dis referans / kod kopyasi YOK.

## DONDURULMUS
`office3d/office3d_console.js` (0 satir), `office3d/office3d.js`, `office3d/office3d_assets.js`, `office3d/index.html`, `scripts/office3d_harness.mjs`, `tools/**`, `office_events.jsonl`.

## TRAP LISTESI
T1 donmus=0 satir · T5 limit payi (`office3d_anim.js` 148 / 160) · T6 BUILDER verify/commit/denetim YAPMAZ · T9 test gevsetilmez · T13 yeni bagimlilik yok · T15 keyfi exec yok.

## LIMIT + HEDEF
`office3d/office3d_anim.js`: limit <=160 (D-124), olculen 148. Yeni dosyalar icin limit YOK.

## ARTEFAKT LISTESI (tek tek sayili)
1. `office3d/office3d_anim.js` — ekleme: `GRID_MAX`, `cellOf`, `cellCenter`, `deskRects`, `rectBlocked`, `gridPath`.
2. `scripts/office_binding_check.py` — yeni; stdlib.
3. `scripts/office3d_astar_test.mjs` — yeni; Node testi.
4. `superagent/03_briefs/D-143a_BRIEF.md`, 5. `superagent/03_briefs/D-143a_allowlist.json`.
Rapor / QA / verify / `DECISION_LOG` satiri: YAZILMADI (kullanici talimati: review ve kapanis kaydi yazma).

## SELF-TEST LISTESI
- `node scripts/office3d_astar_test.mjs` -> `[SUMMARY] pass=20 fail=0`, exit 0.
- `python3 scripts/office_binding_check.py --self-test` -> `SELFTEST PASS (53/53)`, exit 0.
- `python3 scripts/office_binding_check.py` -> 10 kontrol, `"allowed": true`, exit 0.
- `node --import ./scripts/_three_register.mjs scripts/office3d_harness.mjs` -> `pass=30 fail=0` (D-124 / D-134 testleri).
- `node --check` dosya dosya: `office3d.js`, `office3d_anim.js`, `office3d_assets.js`, `office3d_console.js`, iki `.mjs` -> exit 0.

## GAP'LER
- `[CAPABILITY_GAP: gridpath_mover_bagli_degil]` A* yolu hesaplar; karakter hareketi (`setTarget` / `step`) HALA duz cizgidir. Baglama, D-124'un 1.2 s yurume suresi sozlesmesini degistirir -> ayri karar.
- `[CAPABILITY_GAP: statik_ad_tabanli]` baglama denetimi kaynak metni okur; calisma ani davranisini (gercek tiklama, gercek HTTP) OLCMEZ.
- `[CAPABILITY_GAP: taban_url_denetlenmez]` yolun hangi porta gittigi denetlenmez.
- Verifier `.ps1` YAZILMADI; Windows'ta dogrulanmadi. CI (`verify.yml`) `master`'da yok (PR #2); bu dalda hicbir otomatik kosu yok.
- `rectBlocked` yalniz eksene hizali dikdortgen; yuvarlak masa / bitki / tabure ve sandalye ayak izi testte modellenmedi.
