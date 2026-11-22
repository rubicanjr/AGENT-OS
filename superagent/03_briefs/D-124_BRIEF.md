# D-124 BRIEF — OFFICE_3D_V2 (ayak-orijinli rig + locomotion + mobilya + rozet onarimi)
ROL: BUILDER (Claude Code). Rapor diske yazilir; COMMIT/VERIFY/DENETIM YASAK.
CALISMA ALANI: yalniz "AGENT OS" ve "AGENT OS OFFICE 3D" klasorleri.

DURUM: D-123 v1 sahne calisiyor; 3 gap + 1 bug:
(1) karakter orijini masa yuzeyinde (masaya yapisik)
(2) sandalye/bolme/props TANIMLI DEGIL
(3) locomotion yok (yalniz bob)
(4) KONSOL rozeti token varligina bakiyor; gercek /intents fetch'ine bagli degil (YANILTICI)

HEDEF v2: karakterler AYAKLARI ZEMINDE; calisirken sandalyede OTURUR; durum
degisiminde YURUR; 3 BOLME; props (2 bitki, 1 beyaz tahta, 1 yuvarlak masa +
2 tabure); poll/HUD/kanban/hover/EMIT/onay ayni; rozet gercek baglantiya bagli.

KANIT: yalniz iceriden (D-117 semasi, D-122 bridge, D-123 viewer, D-125 konsol).
Dis stil referansi fikir duzeyinde; referansin .glb/texture dosyalari CC BY-NC →
KOPYALAMAK/INDIRMEK YASAK (T12).

KURALLAR:
- Prosedurel geometri + CanvasTexture ONLY; resim YOK, CDN YOK, yeni bagimlilik YOK.
- DOSYA BOLUNMESU + LIMITLER: office3d.js ≤300 · office3d_assets.js ≤220 ·
  office3d_anim.js ≤160 · office3d_console.js ≤210 · index.html ≤90
- KARAKTER RIG: Group orijini AYAKLARDA (y=0). insan ~1.75, masa 0.75,
  sandalye oturma 0.45. Karakter masanin ARKASINDA (desk.z - 0.6).
- POSE MAKINESI: SCHEDULED→giriste ayakta (sandalye bos) · IN_PROGRESS→
  sandalyede oturur+bob · WAITING_DECISION→merkeze yurur+ayakta+"?" ·
  ON_HOLD→masa yaninda egik · DONE→masa yaninda mavi
- WALK: durum degisiminde ~1.2s easeInOut lerp + sway; bacak dongusu YOK
  (beyanli gap, v3 adayi). Idle: zaman-sway (display-only).
- BOLMELER: 3 ince duvar (0.06 kalinlik, 1.2 yukseklik), prosedurel grid.
- ROZET ONARIMI: rozet = son /intents (8767) fetch sonucu; basari→ONLINE,
  hata→OFFLINE. Token varligi tek basina ONLINE YAPMAZ. Bridge rozeti ayri.
- DONMUS (0 satir degisiklik): tools/office_view.py, office_bridge.py,
  office_stream.py, role_gate.py, office_dispatch.py, office_control.py,
  superagent/** (bu brief dosyasi haric).
- .env / anahtar dosyalarina DOKUNMA. Paket kurma YOK. Keyfi shell YOK.
- localStorage/sessionStorage YOK (token yalniz oturum bellegi).

SELF-CHECK (kos ve rapora yaz):
- node --check: 4 js ayri ayri exit 0
- Harness (stub THREE+DOM+bridge) ≥20 check; ZORUNLU:
  A1 ayakta y==0 · A2 oturma y==0.45±eps · A3 karakter desk footprint disinda
  A4 sandalye==5 · A5 bolme>=3 · A6 props>=4 · A7 walk 30 tick'te yakinsar
  A8 ayni olay+tick → ayni pozisyon · A9 bridge offline→HUD OFFLINE, throw yok
  A10 kanban sirasi sabit · A11 /intents mock fail→rozet OFFLINE (token girili)
  A12 /intents mock OK→rozet ONLINE
- E2E gercek bridge(8765)+control(8767): 8/8
- python tools/office_bridge.py --self-test 12/12 exit 0
- python tools/office_control.py --self-test 14/14 exit 0

CIKTI (RAPOR): superagent/03_briefs/D-124_REPORT.md dosyasina yaz:
(a) 4 js + index.html yol/satir/SHA256 · (b) node --check x4 · (c) harness
A1-A12 tek tek sonuc · (d) E2E 8/8 · (e) QA: viewer klasorune D-124.json
(8 kriter, 5/3/0, total=sum) · (f) TRAP T1-T14 · (g) MANUAL SMOKE 12 madde ·
(h) gaps beyani · (i) "commit/verify/denetim yapilmadi" beyani.
RAPORDAN SONRA DUR. Baska dosyaya dokunma.

GAPS (beyan): bacakli walk-cycle yok (glide+sway); tek viewer; poll not push;
gpu/browser bagimli; idle sway wall-clock.
REJECTED: referans asset kopyasi; resim; CDN; cekirdek degisikligi; leg-rig v2;
localStorage; chat simulasyonu; paket kurulumu.