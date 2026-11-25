# D-173 BRIEF — ASTAR_MOVER (gridPath'i mover'a bagla, carpisma kacinmayi ac)

## KARAR ID

**D-173**. Olculdu (`origin/master` `630467a`): `DECISION_LOG.md`'de `D-173` gecmiyor (0), `superagent/03_briefs/` altinda `D-173*` yok (0).

## ROL

| Rol | Kim |
|---|---|
| ARCHITECT | claude |
| BUILDER | devin |
| VERIFIER | GitHub Actions |
| Bagimsiz reviewer | claude |
| COMMITTER | kullanici |

**BEYAN — brief yazari = reviewer.** D-167 O-2 / D-168 / D-170 / D-171 / D-172 ile **altinci** tekrar. BUILDER ayri taraf (devin) oldugu icin spesifikasyon uygulama sirasinda ikinci gozden gecer; D-170'te uc, D-172'de dort brief kusuru bu sayede bulunmustu. Reviewer bu beyani review'da tekrarlar.

Bu is **guvenlik/kontrol duzlemi DEGILDIR** (gorsellestirme). FULL_SECURE gerekmez; tam brief yeterlidir.

## HEDEF

`office3d/office3d_anim.js` icinde A* (`gridPath`, satir 114) **yazili ve testli** (20/20) ama `mover` onu kullanmiyor. Dosyanin kendi beyani (satir 146):

```
[CAPABILITY_GAP: carpisma_kacinma_yok] mover HALA duz cizgi lerp
(masa/bolme icinden gecebilir); D-151 gridPath
```

Mevcut test bunu zaten kanitliyor (`office3d_astar_test.mjs` P13): duz hat **2 mobilya hucresinden** geciyor, A* dolaniyor (11 adim vs manhattan 5).

**Tek hedef:** `mover`'i `gridPath` ile yol takibine gecir ve bu gap'i kapat.

## KANIT (mevcut durum, olculdu)

| Olcum | Sonuc |
|---|---|
| `office3d/office3d_anim.js` | 148 satir |
| `gridPath` imzasi | `gridPath(cols, rows, blocked, start, goal)` -> `[[c,r], ...]` (basta start, sonda goal) ya da `null` |
| Yardimcilar (hazir) | `cellOf(x,z,g)` · `cellCenter(c,r,g)` · `deskRects(desks)` · `rectBlocked(rects,g,margin)` · `GRID_MAX=65536` |
| Mover alanlari | `{x, z, fx, fz, tx, tz, t, heading, pose, face, walked}` |
| `setTarget(m, tgt)` | from=mevcut, to=hedef, `t=0`; ayni hedef -> `false` (no-op) |
| `step(m, dt)` | `t += dt/WALK_S`; `ease(t)` ile `fx->tx`, `fz->tz` lerp. **Deterministik: yalniz m + dt** |
| `WALK_S` | 1.2 — su an **toplam sure** (mesafeden bagimsiz) |
| Cagri noktalari | `office3d/office3d.js:106` `setTarget(...)`, `:113` `step(rig.mover, dt)` |
| Test | `scripts/office3d_astar_test.mjs` 154 satir, **20/20 pass**, `ci_verify.sh:46`'da `sub` ile kosuyor |
| Harness | `scripts/office3d_harness.mjs` 124 satir; satir 75 ve 79 `setTarget`'i **2 argumanla** cagirip duz hat davranisi bekliyor |

## H1 SOZLESMESI — `setTarget` geriye donuk uyumlu genisletme

```
setTarget(m, tgt, nav)      // nav OPSIYONEL
```

**`nav` verilmezse** davranis **bugunku ile bire bir ayni** kalir (duz hat lerp, toplam `WALK_S`). Gerekce olculdu: `office3d_harness.mjs:75` ve `:79` iki argumanla cagiriyor ve duz hat bekliyor; ucuncu argumani zorunlu yapmak mevcut testleri kirar.

**`nav` verilirse:** `nav = { g, blocked }`
- `g = { x0, z0, cell, cols, rows }` — izgara yapilandirmasi **disaridan** gelir. `mover` izgarayi KENDI URETMEZ. Gerekce: `step`'in "yalniz m + dt" determinizmi (AGENTS.md ve dosyanin kendi yorumu) korunmali; masa listesi modul ici durum olursa bu bozulur.
- `blocked = (c, r) => bool` — `rectBlocked(deskRects(desks), g, margin)` ile cagiran tarafta uretilir.

**Yol hesabi `setTarget` icinde yapilir, `step` icinde DEGIL.** `step` saf kalir: yalniz `m` uzerindeki hazir yolu ilerletir.

## H2 SOZLESMESI — yol takibi

Mover'a eklenen alanlar:

| Alan | Anlam |
|---|---|
| `m.path` | Dunya koordinatinda bacak dizisi `[{x,z}, ...]`, **hedef dahil**. `nav` yoksa ya da yol tek bacaksa `null` |
| `m.leg` | Su an yurunen bacagin indeksi (0 tabanli) |
| `m.fallback` | Bu mover'da `gridPath` `null` donup duz hatta duselen hareket sayisi (sayac, sifirlanmaz) |

**Hucre -> dunya donusumu:** `cellCenter(c, r, g)`. Baslangic bacagi mover'in **gercek konumu** (`m.x, m.z`), hucre merkezi degil — aksi halde karakter ilk tick'te zipler. Son bacak **hedefin kendisi** (`tgt.x, tgt.z`), hucre merkezi degil.

**Ara hucreler** `cellCenter` ile dunyaya cevrilir.

## H3 SOZLESMESI — sure olcegi (kritik, gerekcesi onemli)

Toplam sure: `WALK_S * (yol_uzunlugu / duz_mesafe)`.

- Engel yoksa yol = duz hat -> oran **1** -> sure **1.2s**, yani **bugunku davranis birebir korunur** (sifir regresyon).
- Dolanma duz mesafenin 2.2 kati ise sure 2.2 kat olur -> hiz duz hat ile dolanma arasinda **tutarli** kalir.

**Reddedilen iki alternatif ve nedenleri:**
1. *Toplam sure sabit 1.2s kalsin* — dolanan karakter gorunur sekilde hizlanir; ayni mesafeyi engel yuzunden 2 kat yol kat ederek ayni surede bitirmek fiziksel olarak yanlis gorunur.
2. *Sabit hiz (sure = uzunluk / hiz)* — engelsiz hareketlerin suresini de degistirir; `WALK_S`'in anlamini (toplam sure) degistirir ve bu kararin kapsami disinda bir regresyon uretir.

`duz_mesafe` sifira cok yakinsa (`< 1e-6`) oran **1** alinir (sifira bolme yok).

**`WALK_S`'in disari acilan degeri ve anlami DEGISMEZ.**

## H4 SOZLESMESI — `gridPath` `null` donerse (fail-closed + olculebilir)

`gridPath` su durumlarda `null` doner (mevcut testler N1/N2/N3/N5 ile kanitli): start ya da goal mobilya hucresinde, yol yok, `GRID_MAX` asimi, gecersiz girdi.

**Davranis:** duz hat lerp'e dus (bugunku davranis) **ve** `m.fallback++`.

Gerekce: hic hareket etmemek karakteri kalici olarak kilitler ve gorsel olarak hata gibi gorunur; duz hat bugunku davranistir, yani yedek "bugunkunden kotu degil"dir. Ancak **sessiz olmamalidir** — sayac bunun icindir.

**Zorunlu test (bu kararin en onemli kabul kriteri):** standart ofis yerlesiminde (`office3d.js` `SLOTS` + `STATES`'in uretebildigi TUM hedefler icin) toplam `fallback` **sifir** olmalidir. Yedek guvenlik icin vardir, pratikte kullanilmadigi **kanitlanir**.

## H5 — saflik

Yeni kodun tamami `gridPath` ile ayni saflik kurallarina tabidir. Mevcut test P7 bunu `gridPath` govdesi icin olcuyor:

```
Math.random / Date / performance / globalThis / document / window / fetch / import( YOK
```

**Ayni kontrol `setTarget` ve `step` govdeleri icin de eklenecektir.** `applyPose`'un wall-clock kullanimi bilinclidir (yalniz gorunum, pozisyonu etkilemez) ve **kapsam disidir**.

## KAPSAM DISI (bilincli)

- **`scripts/ci_regression.txt` DEGISMEZ.** Olculdu (`ci_verify.sh:30`): regresyon dongusu `"$PY" "tools/$m.py" --self-test` kosar — yalniz `tools/*.py`. `office3d_astar_test` bir `.mjs` ve `scripts/` altindadir; listeye eklemek `tools/office3d_astar_test.py` aranmasina ve CI'in kirilmasina yol acar. `[CAPABILITY_GAP: office3d_regresyon_tabani_yok]` olarak beyan edilir.
- **`[CAPABILITY_GAP: bacak_dongusu_yok]`** (yurume = glide, bacak salinimi yok) — ayri is, v3 adayi.
- **`[CAPABILITY_GAP: idle_sway_wall_clock]`** — pozisyonu etkilemiyor, dokunulmaz.
- **`office3d/office3d.js`'in cagri noktalarini degistirmek** — `nav` opsiyonel oldugu icin `:106` ve `:113` **degistirilmeden** calismaya devam eder. Viewer'in gercekten A* kullanmasi icin `:106`'ya `nav` eklenmesi gerekir; bu **bu kararin kapsamindadir** (bkz. ARTEFAKT 2) ama `office3d.js`'in baska hicbir yerine dokunulmaz.

## DONDURULMUS

`unfrozen` disindaki her dosya. Ozellikle: `scripts/ci_verify.sh`, `scripts/ci_verify.ps1`, `scripts/ci_gate.py`, `scripts/ci_regression.txt`, `tools/**`, `office3d/office3d_assets.js`, `office3d/office3d_console.js`, `office3d/index.html`, `office3d/vendor/**`, `scripts/_three_*.mjs`, `office_events.jsonl`, `AGENTS.md`.

## TRAP LISTESI

- **TRAP-D173-A — geriye donuk uyum.** `setTarget` 2 argumanla cagrildiginda davranis **bayt bayt ayni** kalmali. Kontrol: `office3d_harness.mjs` **degistirilmeden** gecmeli (A8b dahil). Harness degistirilmesi gerekiyorsa DUR ve sor.
- **TRAP-D173-B — `step` saf kalir.** Yol hesabi `setTarget`'ta yapilir. `step` icinde `gridPath` cagrilmaz. Kontrol: `step` govdesinde `gridPath` gecmemeli (kaynak taramasi ile olculecek).
- **TRAP-D173-C — ilk ve son bacak.** Ilk bacak `m.x,m.z`'den (hucre merkezinden DEGIL), son bacak `tgt.x,tgt.z`'ye (hucre merkezine DEGIL). Aksi halde karakter baslangicta ve varista zipler. Negatif test zorunlu.
- **TRAP-D173-D — determinizm.** Ayni girdiyle ayni yol. Mevcut P6 testi `gridPath` icin bunu olcuyor; **ayni olcum yol takibi icin de eklenecek** (5 kosu, ayni `m.path`).
- **TRAP-D173-E — `fallback` sayaci sifirlanmaz.** `setTarget` her cagrildiginda sifirlanirsa olcum anlamsiz olur.

## LIMIT + HEDEF

| Yol | Limit | Simdiki |
|---|---|---|
| `office3d/office3d_anim.js` | 200 satir | 148 |
| `office3d/office3d.js` | 270 satir | 258 (yalniz `:106` satirina `nav` eklenir) |
| `scripts/office3d_astar_test.mjs` | 230 satir | 154 |
| `scripts/office_verifier_d173.ps1` | 115 satir | 113 (ARCHITECT, bayt-esit) |

## ARTEFAKT LISTESI

1. `office3d/office3d_anim.js` — BUILDER: `setTarget(m,tgt,nav)`, `step` yol takibi, `m.path`/`m.leg`/`m.fallback`, satir 146'daki `carpisma_kacinma_yok` gap satiri **kaldirilir**
2. `office3d/office3d.js` — BUILDER: **yalniz `:106`** cagrisina `nav` eklenir (izgara + `blocked` burada uretilir). Baska satira dokunulmaz
3. `scripts/office3d_astar_test.mjs` — BUILDER: yeni testler (asagidaki liste), mevcut 20 iddia **korunur**
4. `scripts/office_verifier_d173.ps1` — ARCHITECT uretti, bayt-esit (`esit_kopya=13`), **BUILDER DEGISTIRMEZ**
5. `superagent/03_briefs/D-173_BRIEF.md` — ARCHITECT, **DEGISTIRMEZ**
6. `superagent/03_briefs/D-173_allowlist.json` — ARCHITECT, **DEGISTIRMEZ**
7. `superagent/03_briefs/D-173_REPORT.md` — BUILDER
8. `superagent/04_docs_memory_context/qa_reports/D-173.json` — BUILDER
9. `superagent/03_briefs/D-173_INDEPENDENT_REVIEW.md` — reviewer
10. `superagent/04_docs_memory_context/qa_reports/D-173-review.json` — reviewer, kullanici commit eder
11. `superagent/00_charter/DECISION_LOG.md` — **FAZ C'de**, Faz B'de DEGIL (karar satiri review sonucunu icerir; Faz B'de yazilirsa Faz C'de yeniden yazim gerekir ve kapi bunu DELTA REVIEW diye FAIL eder — `ci_gate.py` G18)

## SELF-TEST LISTESI (yeni iddialar; sayiyi BUILDER olcer ve rapora yazar)

Mevcut 20 iddia korunur. Eklenecekler:

| # | Vaka | Beklenen |
|---|---|---|
| M1 | `nav` yok -> `m.path === null`, bitis `tgt`'de, sure `WALK_S` | bugunku davranis |
| M2 | `nav` var, engel yok -> yol duz hatla ayni, sure `WALK_S` (oran 1) | regresyon yok |
| M3 | `nav` var, arada masa -> `m.path.length > 2`, hicbir bacak mobilya hucresinden gecmiyor | gap kapandi |
| M4 | M3'un suresi `WALK_S`'ten **buyuk** ve oran ile uyumlu | H3 |
| M5 | Ilk bacak `m.x,m.z`'den basliyor (hucre merkezinden degil) | TRAP-C |
| M6 | Son bacak tam `tgt.x,tgt.z`'de bitiyor | TRAP-C |
| M7 | `gridPath` null (hedef mobilya icinde) -> duz hat + `m.fallback === 1` | H4 |
| M8 | `m.fallback` ikinci bir null hareketten sonra `2` (sifirlanmiyor) | TRAP-E |
| M9 | Ayni girdi 5 kez -> ayni `m.path` (JSON esit) | TRAP-D |
| M10 | `step` govdesinde `gridPath` gecmiyor | TRAP-B |
| M11 | `setTarget` ve `step` govdelerinde `Math.random/Date/performance/globalThis/document/window/fetch/import(` yok | H5 |
| M12 | **Standart ofis yerlesimi: tum `SLOTS` x `STATES` hedefleri icin toplam `fallback === 0`** | H4 kabul kriteri |
| M13 | `walked` ve `walking()` yol takibinde de dogru calisiyor | mevcut sozlesme |

## CAPABILITY GAPS (rapora + DECISION_LOG'a)

- `[CAPABILITY_GAP: office3d_regresyon_tabani_yok]` — `office3d_astar_test` iddia sayisinin tabani yok; `ci_verify.sh` regresyon dongusu yalniz `tools/*.py` okuyor. Bu kararda kapatilmadi (`ci_verify.sh` donmus).
- `[CAPABILITY_GAP: bacak_dongusu_yok]` — acik, v3 adayi.
- `[CAPABILITY_GAP: idle_sway_wall_clock]` — acik, pozisyonu etkilemiyor.
- `[CAPABILITY_GAP: branch_protection_yok]` — acik.
- `[CAPABILITY_GAP: kilo_izin_politikasi_yok]` — `kilo.jsonc` `permission` blogu `"*": {"*": "allow"}`; olculdu 2026-11-25. Bu kararin kapsami disi.
- **context-mode denetimi (AGENTS.md §1 yeni kural geregi beyan):** `context-mode` v1.0.111 (npm, yazar mksglu) Kilo plugin'iydi; `experimental.chat.system.transform` ile sistem prompt'una yonlendirme blogu enjekte ediyordu ve AGENTS.md ile dort noktada celisiyordu. **2026-11-25'te `kilo.jsonc` `plugin` dizisinden kaldirildi;** kaldirma sonrasi olcum: Kilo'nun otomatik yuklenen talimat dosyasi listesi **yalniz `AGENTS.md`**, enjekte blok **yok**. `mcp.context-mode` kaydi (yalniz araclar) birakildi.

## REDDEDILENLER

1. **`step` icinde yol hesaplamak** — REDDEDILDI. `step`'in "yalniz m + dt" determinizmi bozulur ve her tick'te A* kosmak gereksiz maliyettir.
2. **`setTarget`'in ucuncu argumanini zorunlu yapmak** — REDDEDILDI. `office3d_harness.mjs:75,79` iki argumanla cagiriyor; mevcut testler kirilir.
3. **Izgarayi modul icinde uretmek** — REDDEDILDI. Masa listesi modul ici duruma donusur, determinizm ve test edilebilirlik kaybolur.
4. **`ci_regression.txt`'e `office3d_astar_test` eklemek** — REDDEDILDI, CI'i kirar (yukarida olculdu).
5. **Sabit 1.2s toplam sure** ve **sabit hiz** — REDDEDILDI, gerekceleri H3'te.

## CIKTI

- Dal: `d-173-astar-mover`
- PR: `master`'a; merge **kullanicinin**
- Korunan yol: `office3d/**` korunan listede **degil**; ancak `scripts/**` de degismiyor. Review kaydinin zorunlu olup olmadigini CI'in `korunan yol` satiri belirler. Zorunlu olmasa da **bagimsiz review yapilacaktir** (reviewer `claude`).
- Rapor: yollar + satir + SHA256, yeni iddia sayisi, TRAP-D173-A..E raporu, gaps, *"commit/verify/denetim yapilmadi"* beyani
- **Durma kosullari:** `office3d_harness.mjs` degistirilmesi gerekiyorsa DUR (TRAP-A ihlali) · mevcut 20 iddiadan biri kirilirsa DUR · M12 (`fallback === 0`) saglanamazsa DUR ve olcumu getir · limit asilirsa DUR · `step` saf kalamiyorsa DUR
