# D-151 BRIEF — UI baglama denetimi + deterministik grid A*

## KARAR ID
D-151 · `scripts/office_binding_check.py` (UI kontrolu -> handler -> sunulan yol) + `office3d_anim.js` icinde saf grid A*.

## ROL
ARCHITECT + BUILDER: Devin. Onay: kullanici mesaji 2026-11-23 00:30 TR (gece emri eki, madde 2); numara D-151 ve bu dal: kullanici karari 2026-11-23 08:34 TR, madde 3 (onceki ad D-143a, PR #7, dal `d-143a-binding-check-astar`; kapi harf ekli numarayi tanimiyor). VERIFIER: CI. COMMITTER: kullanici (Devin merge ETMEZ). Bagimsiz review: YAPILMADI (PR `needs-independent-review`).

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
4. `superagent/03_briefs/D-151_BRIEF.md`, 5. `superagent/03_briefs/D-151_allowlist.json`.
6. `scripts/office_verifier_d151.ps1` — `office_verifier_d139.ps1`'in `D-139` -> `D-151` bayt-esit kopyasi (`master @ 29095fb`).
Rapor / QA / verify / review kaydi / `DECISION_LOG` satiri: YAZILMADI (kullanici talimati: review ve kapanis kaydi yazma; 08:34 madde 3: `DECISION_LOG` satiri yazma). Karar kapisi bagimsiz review kaydi (`office3d/**` ve `scripts/**` korunan yol) ve `DECISION_LOG` D-151 satiri olmadan YESIL OLMAZ.

## SELF-TEST LISTESI
- `node scripts/office3d_astar_test.mjs` -> `[SUMMARY] pass=20 fail=0`, exit 0.
- `python3 scripts/office_binding_check.py --self-test` -> `SELFTEST PASS (76/76)`, exit 0 (PR #7'de 53; +23: calistirilmayan script turu N45, iki opak secenek N46, yontem B10-B11 / N34-N38 / R13-R14, parametre sirasi N39 / B12 / R15, fonksiyon olmayan handler N40-N41 / B13 / R12, modul yukleme N42-N44 / B14 / R11).
- Yeni testlerin yakalama olcumu: ilgili denetim devre disi birakilinca yontem 7, modul 4, handler 3, parametre sirasi 1 test FAIL verdi (gecici kopyada; repo degismedi).
- PR #7'den FARK (Devin Review, `14b1531`, 4 bulgu): denetim artik (a) istegin HTTP yontemini sunucunun o yolu sundugu yontemle karsilastirir, (b) yolu sarmalayicinin yol parametresinin sirasindan okur, (c) `f()` gibi fonksiyon olmayan handler'i reddeder, (d) kontrolun modulunun `index.html`'den yuklendigini olcer.
- `python3 scripts/office_binding_check.py` -> 10 kontrol, `"allowed": true`, exit 0.
- `node --import ./scripts/_three_register.mjs scripts/office3d_harness.mjs` -> `pass=30 fail=0` (D-124 / D-134 testleri).
- `node --check` dosya dosya: `office3d.js`, `office3d_anim.js`, `office3d_assets.js`, `office3d_console.js`, iki `.mjs` -> exit 0.

## GAP'LER
- `[CAPABILITY_GAP: gridpath_mover_bagli_degil]` A* yolu hesaplar; karakter hareketi (`setTarget` / `step`) HALA duz cizgidir. Baglama, D-124'un 1.2 s yurume suresi sozlesmesini degistirir -> ayri karar.
- `[CAPABILITY_GAP: statik_ad_tabanli]` baglama denetimi kaynak metni okur; calisma ani davranisini (gercek tiklama, gercek HTTP) OLCMEZ.
- `[CAPABILITY_GAP: taban_url_denetlenmez]` yolun hangi porta gittigi denetlenmez.
- Verifier: EKLENDI (artefakt 6); Windows'ta yalniz CI `windows` job'u olcer (parse + `-DryRun`), gercek masaustunde dogrulanmadi. Guncel CI sonucu PR aciklamasinda.
- (kullanici karari 2026-11-23 09:44) Bu kararin testleri CI olcum adimina EKLENDI: `scripts/ci_verify.sh` -> `office_binding_check.py --self-test`, `office_binding_check.py` (repo), `office3d_astar_test.mjs`; `scripts/ci_verify.ps1` -> `office_binding_check.py --self-test`. `[CAPABILITY_GAP: harness_ve_windows_astar_ci_disinda]` D-124/D-134 harness (30 test) ve A* testinin windows kosumu CI'da YOK.
- `rectBlocked` yalniz eksene hizali dikdortgen; yuvarlak masa / bitki / tabure ve sandalye ayak izi testte modellenmedi.
