/* D-151 — office3d_anim.js gridPath (grid A*) testi. Saf modul: THREE / DOM / ag YOK.
   Kosum: node scripts/office3d_astar_test.mjs   (exit 0 = hepsi gecti, 1 = FAIL var) */
import { readFileSync } from "node:fs";
import * as A from "../office3d/office3d_anim.js";

let pass = 0, fail = 0;
const chk = (name, ok, detail = "") => { ok ? pass++ : fail++; console.log((ok ? "[OK]  " : "[FAIL] ") + name + (detail ? "  " + detail : "")); };
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const fromRows = (rows) => (c, r) => rows[r][c] === "#";   // '#' = mobilya, '.' = bos

/* yol dogrulayici (testin kendi olcutu): uc noktalar, sinir, 4-komsu birim adim, mobilya hucresi yok, tekrar yok */
function pathOk(p, cols, rows, blocked, s, g) {
  if (!Array.isArray(p) || !p.length || !same(p[0], s) || !same(p[p.length - 1], g)) return false;
  const seen = new Set();
  for (let i = 0; i < p.length; i++) {
    const [c, r] = p[i];
    if (!Number.isInteger(c) || !Number.isInteger(r) || c < 0 || r < 0 || c >= cols || r >= rows || blocked(c, r)) return false;
    if (seen.has(r * cols + c)) return false;
    seen.add(r * cols + c);
    if (i && Math.abs(c - p[i - 1][0]) + Math.abs(r - p[i - 1][1]) !== 1) return false;
  }
  return true;
}
/* bagimsiz referans: BFS en kisa adim sayisi (A* kodunu KULLANMAZ) */
function bfsLen(cols, rows, blocked, s, g) {
  if (blocked(s[0], s[1]) || blocked(g[0], g[1])) return null;
  const dist = new Map([[s[1] * cols + s[0], 0]]), q = [s];
  for (let k = 0; k < q.length; k++) {
    const [c, r] = q[k], d = dist.get(r * cols + c);
    if (c === g[0] && r === g[1]) return d;
    for (const [dc, dr] of [[0, -1], [-1, 0], [0, 1], [1, 0]]) {
      const nc = c + dc, nr = r + dr;
      if (nc < 0 || nr < 0 || nc >= cols || nr >= rows || blocked(nc, nr) || dist.has(nr * cols + nc)) continue;
      dist.set(nr * cols + nc, d + 1); q.push([nc, nr]);
    }
  }
  return null;
}

/* ---------- P1..P4: temel ---------- */
const open5 = () => false;
let p = A.gridPath(5, 5, open5, [0, 0], [4, 3]);
chk("P1 bos izgara: yol gecerli ve uzunluk = Manhattan + 1", pathOk(p, 5, 5, open5, [0, 0], [4, 3]) && p.length === 8, "len=" + (p && p.length));
chk("P2 start == goal -> tek hucre", same(A.gridPath(5, 5, open5, [2, 2], [2, 2]), [[2, 2]]));
const WALL = ["....#....", "....#....", "....#....", ".........", "....#....", "....#...."];
const bw = fromRows(WALL);
p = A.gridPath(9, 6, bw, [0, 0], [8, 0]);
chk("P3 duvar + tek bosluk: yol bosluktan gecer, mobilya hucresine basmaz", pathOk(p, 9, 6, bw, [0, 0], [8, 0]) && p.some(([c, r]) => c === 4 && r === 3), "len=" + (p && p.length));
chk("P4 duvar: uzunluk BFS ile ayni (en kisa)", p && p.length - 1 === bfsLen(9, 6, bw, [0, 0], [8, 0]), "astar=" + (p && p.length - 1) + " bfs=" + bfsLen(9, 6, bw, [0, 0], [8, 0]));

/* ---------- P5..P6: determinizm ---------- */
/* kural: kucuk f, sonra kucuk h, sonra kucuk indeks. (5,3)'ten sonra (5,2) [indeks 23] ve (6,3) [indeks 33] ayni f ve h -> (5,2) */
const GOLD = [[0, 0], [1, 0], [2, 0], [3, 0], [3, 1], [3, 2], [3, 3], [4, 3], [5, 3], [5, 2], [5, 1], [5, 0], [6, 0], [7, 0], [8, 0]];
chk("P5 sabit beklenen yol (esitlik bozma kurali kilitli)", same(p, GOLD), JSON.stringify(p));
const runs = [];
for (let i = 0; i < 5; i++) runs.push(JSON.stringify(A.gridPath(9, 6, bw, [0, 0], [8, 0])));
chk("P6 ayni girdi 5 kosuda bayt-esit yol", runs.every((x) => x === runs[0]));
const src = readFileSync(new URL("../office3d/office3d_anim.js", import.meta.url), "utf8");
const fn = src.slice(src.indexOf("export function gridPath"), src.indexOf("/* [CAPABILITY_GAP: bacak_dongusu_yok]"));
chk("P7 gridPath govdesinde Math.random / Date / performance / globalThis YOK (saf)", fn.length > 200 && !/Math\.random|Date|performance|globalThis|document|window|fetch|import\(/.test(fn), "govde=" + fn.length + " bayt");

/* ---------- N1..N6: negatif ---------- */
const BOXED = [".....", ".###.", ".#.#.", ".###.", "....."];
chk("N1 hedef mobilyayla cevrili -> null", A.gridPath(5, 5, fromRows(BOXED), [0, 0], [2, 2]) === null);
chk("N2 start mobilya hucresinde -> null", A.gridPath(5, 5, fromRows(BOXED), [1, 1], [0, 0]) === null);
chk("N3 goal mobilya hucresinde -> null", A.gridPath(5, 5, fromRows(BOXED), [0, 0], [3, 3]) === null);
const BAD = [
  [5, 5, open5, [-1, 0], [1, 1]], [5, 5, open5, [0, 0], [5, 0]], [5, 5, open5, [0, 0], [0, 5]], [5, 5, open5, [0.5, 0], [1, 1]],
  [5, 5, open5, [0, 0], [NaN, 1]], [0, 5, open5, [0, 0], [0, 0]], [5, -1, open5, [0, 0], [0, 0]], [2.5, 5, open5, [0, 0], [1, 1]],
  [5, 5, null, [0, 0], [1, 1]], [5, 5, open5, null, [1, 1]], [5, 5, open5, [0, 0], "1,1"], [5, 5, open5, [], [1, 1]],
  [300, 300, open5, [0, 0], [1, 1]], ["5", 5, open5, [0, 0], [1, 1]]];
let bad = 0, threw = 0;
for (const a of BAD) { try { if (A.gridPath(...a) !== null) bad++; } catch { threw++; } }
chk("N4 gecersiz girdi (" + BAD.length + " durum) -> null, istisna yok", bad === 0 && threw === 0, "null-olmayan=" + bad + " istisna=" + threw);
chk("N5 GRID_MAX asimi (300x300 > " + A.GRID_MAX + ") -> null", A.gridPath(300, 300, open5, [0, 0], [1, 1]) === null && A.gridPath(256, 256, open5, [0, 0], [1, 0]) !== null);
const crossing = [[0, 0], [1, 0], [2, 0], [3, 0], [4, 0], [5, 0], [6, 0], [7, 0], [8, 0]];   // (4,0) mobilya
chk("N6 dogrulayici mobilyadan gecen / kopuk / sinir disi yolu REDDEDER (testin testi)",
  !pathOk(crossing, 9, 6, bw, [0, 0], [8, 0]) && !pathOk([[0, 0], [2, 0]], 9, 6, bw, [0, 0], [2, 0]) && !pathOk([[0, 0], [0, -1]], 9, 6, bw, [0, 0], [0, -1]) && !pathOk(null, 9, 6, bw, [0, 0], [8, 0]));

/* ---------- P8: girdi degismez ---------- */
const fs0 = Object.freeze([0, 0]), fg0 = Object.freeze([8, 5]);
let froze = true;
try { A.gridPath(9, 6, bw, fs0, fg0); } catch { froze = false; }
chk("P8 start / goal dizileri degistirilmez (dondurulmus girdi ile istisna yok)", froze && same(fs0, [0, 0]) && same(fg0, [8, 5]));

/* ---------- P9: 300 rastgele izgara, bagimsiz BFS ile karsilastirma (LCG: tohum sabit, Math.random YOK) ---------- */
let seed = 143;
const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
let cases = 0, wrongLen = 0, wrongNull = 0, invalid = 0, found = 0, nondet = 0;
for (let k = 0; k < 300; k++) {
  const cols = 3 + Math.floor(rnd() * 14), rows = 3 + Math.floor(rnd() * 14), dens = 0.1 + rnd() * 0.35;
  const cells = Array.from({ length: cols * rows }, () => rnd() < dens);
  const b = (c, r) => cells[r * cols + c];
  const s = [Math.floor(rnd() * cols), Math.floor(rnd() * rows)], g = [Math.floor(rnd() * cols), Math.floor(rnd() * rows)];
  const want = bfsLen(cols, rows, b, s, g), got = A.gridPath(cols, rows, b, s, g);
  cases++;
  if ((want === null) !== (got === null)) { wrongNull++; continue; }
  if (got === null) continue;
  found++;
  if (!pathOk(got, cols, rows, b, s, g)) invalid++;
  if (got.length - 1 !== want) wrongLen++;
  if (!same(got, A.gridPath(cols, rows, b, s, g))) nondet++;
}
chk("P9 300 rastgele izgara: null <=> BFS null; yol gecerli; uzunluk = BFS; tekrar kosuda ayni",
  wrongNull === 0 && invalid === 0 && wrongLen === 0 && nondet === 0 && found > 50 && found < cases,
  `izgara=${cases} yol=${found} yolsuz=${cases - found} null-uyumsuz=${wrongNull} gecersiz=${invalid} uzunluk-farki=${wrongLen} nondet=${nondet}`);

/* ---------- P10..P13: gercek ofis yerlesimi (office3d.js SLOTS + bolmeler; zemin 46 x 34) ---------- */
const SLOTS = [[-6.4, 3.4], [0, 3.4], [6.4, 3.4], [-3.2, -3.4], [3.2, -3.4]];
const G = { cols: 115, rows: 85, cell: 0.4, x0: -23, z0: -17 };
const PARTS = [{ x: -3.2, z: 3.4, w: 0.06, d: 2.0 }, { x: 3.2, z: 3.4, w: 0.06, d: 2.0 }, { x: 0, z: 4.6, w: 15.6, d: 0.06 }];
const rects = A.deskRects(SLOTS).concat(PARTS), blk = A.rectBlocked(rects, G, 0);
let nb = 0;
for (let r = 0; r < G.rows; r++) for (let c = 0; c < G.cols; c++) if (blk(c, r)) nb++;
const cc = A.cellOf(0, 3.4, G), ctr = A.cellCenter(7, 9, G);
chk("P10 cellOf / cellCenter tutarli; masa merkezi hucresi mobilya; mobilya hucresi sayisi > 0",
  same(A.cellOf(ctr.x, ctr.z, G), [7, 9]) && blk(cc[0], cc[1]) && nb > 0 && G.cols * G.rows <= A.GRID_MAX, "mobilya-hucre=" + nb + " / " + G.cols * G.rows);
/* ince bolme (0.06) hucre merkezine denk gelmese de hucre kapatir: arka bolme z=4.6 boyunca kesintisiz engel */
let wallGap = 0;
for (let x = -7.6; x <= 7.6; x += 0.4) { const [c, r] = A.cellOf(x, 4.61, G); if (!blk(c, r)) wallGap++; }
const deskOnly = A.rectBlocked(A.deskRects([[0, 3.4]]), G, 0);
let deskCells = 0;
for (let r = 0; r < G.rows; r++) for (let c = 0; c < G.cols; c++) if (deskOnly(c, r)) deskCells++;
/* masa (0, 3.4): x -0.8..0.8 izgaraya hizali DEGIL -> 5 sutun (-1.0..1.0); z 3.0..3.8 hizali -> tam 2 satir (50, 51) */
const dc = A.cellOf(0, 3.4, G)[0];
chk("P10b ince bolme kesintisiz engel; masa 5 x 2 hucre; z kenarina yalniz TEMAS eden satirlar (49, 52) mobilya degil",
  wallGap === 0 && deskCells === 10 && !deskOnly(dc, 49) && deskOnly(dc, 50) && deskOnly(dc, 51) && !deskOnly(dc, 52),
  "bolme-boslugu=" + wallGap + " masa-hucresi=" + deskCells);
chk("P11 margin mobilya alanini buyutur", (() => { const m = A.rectBlocked(rects, G, 0.4); let n = 0; for (let r = 0; r < G.rows; r++) for (let c = 0; c < G.cols; c++) if (m(c, r)) n++; return n > nb; })());

let total = 0, nul = 0, inval = 0, tgtBlocked = 0;
for (let i = 0; i < 5; i++) for (const sa of A.STATES) for (const sb of A.STATES) {
  if (sa === sb) continue;
  const a = A.targetFor(sa, i, SLOTS[i]), b = A.targetFor(sb, i, SLOTS[i]);
  const s = A.cellOf(a.x, a.z, G), g = A.cellOf(b.x, b.z, G);
  if (blk(s[0], s[1]) || blk(g[0], g[1])) { tgtBlocked++; continue; }
  total++;
  const path = A.gridPath(G.cols, G.rows, blk, s, g);
  if (path === null) nul++; else if (!pathOk(path, G.cols, G.rows, blk, s, g)) inval++;
}
chk("P12 5 rol x 20 durum gecisi: hedef hucreleri bos, yol var, hicbir yol mobilya hucresine basmaz",
  tgtBlocked === 0 && total === 100 && nul === 0 && inval === 0, `gecis=${total} hedef-mobilyada=${tgtBlocked} yolsuz=${nul} gecersiz=${inval}`);

/* masanin arkasindan (masa ile arka bolme arasi) onune: duz cizgi masadan gecer; A* dolanir */
const s13 = A.cellOf(0, 4.0, G), g13 = A.cellOf(0, 2.0, G);
let straightHits = 0;
for (let r = Math.min(s13[1], g13[1]); r <= Math.max(s13[1], g13[1]); r++) if (blk(s13[0], r)) straightHits++;
const p13 = A.gridPath(G.cols, G.rows, blk, s13, g13), man = Math.abs(s13[0] - g13[0]) + Math.abs(s13[1] - g13[1]);
chk("P13 masa arkasi -> masa onu: duz hat mobilyadan gecer, A* yolu gecmez ve dolanir (adim > Manhattan)",
  straightHits > 0 && pathOk(p13, G.cols, G.rows, blk, s13, g13) && p13.length - 1 > man && p13.length - 1 === bfsLen(G.cols, G.rows, blk, s13, g13),
  `duz-hat-mobilya-hucresi=${straightHits} manhattan=${man} astar=${p13 && p13.length - 1}`);

/* ---------- M1..M13: D-173 mover yol takibi (setTarget nav + step) ---------- */
const navG = { g: G, blocked: blk };
/* bagimsiz kesin bacak denetci: segment vs hucre karesi slab testi (ornekleme YOK; losClear'i kullanmaz) */
const segBox = (x0, z0, x1, z1, xa, za, xb, zb) => { const dx = x1 - x0, dz = z1 - z0; let t0 = 0, t1 = 1;
  for (const [pp, d, lo, hi] of [[x0, dx, xa, xb], [z0, dz, za, zb]]) { if (!d) { if (pp < lo || pp > hi) return false; continue; }
    let u = (lo - pp) / d, v = (hi - pp) / d; if (u > v) [u, v] = [v, u]; t0 = Math.max(t0, u); t1 = Math.min(t1, v); if (t0 > t1) return false; }
  return true; };
const legHitsExact = (a2, b2) => { let hit = 0;
  for (let r = 0; r < G.rows; r++) for (let c = 0; c < G.cols; c++) if (blk(c, r)) { const q = A.cellCenter(c, r, G), h = G.cell / 2;
    if (segBox(a2.x, a2.z, b2.x, b2.z, q.x - h, q.z - h, q.x + h, q.z + h)) hit++; }
  return hit; };
const runOut = (m, dt = 0.05, cap = 400) => { let n = 0; while (A.walking(m) && n < cap) { A.step(m, dt); n++; } return n; };

const m1 = A.makeMover({ x: 0, z: 4.0, pose: "stand", face: 0 });
A.setTarget(m1, { x: 0, z: 2.0, pose: "stand", face: 0 });
chk("M1 nav yok: path null, dur WALK_S, 24 tick'te bitis tam hedef", m1.path === null && m1.dur === A.WALK_S && runOut(m1) === 24 && m1.x === 0 && m1.z === 2.0, "dur=" + m1.dur);

const m2 = A.makeMover({ x: -5, z: -5, pose: "stand", face: 0 });
A.setTarget(m2, { x: -2, z: -6.5, pose: "stand", face: 0 }, navG);
chk("M2 engelsiz: path null (duz hat), dur == WALK_S (oran 1), bitis hedef", m2.path === null && m2.dur === A.WALK_S && runOut(m2) === 24 && m2.x === -2 && m2.z === -6.5, "dur=" + m2.dur);

const m3 = A.makeMover({ x: 0.1, z: 4.05, pose: "stand", face: 0 });
A.setTarget(m3, { x: 0.07, z: 2.0, pose: "stand", face: 0 }, navG);
let legHit = 0;
if (m3.path) for (let i = 0; i + 1 < m3.path.length; i++) legHit += legHitsExact(m3.path[i], m3.path[i + 1]);
chk("M3 dolanma: path.length > 2 ve hicbir bacak mobilya hucresinden gecmiyor", !!m3.path && m3.path.length > 2 && legHit === 0 && m3.fallback === 0, "nokta=" + (m3.path && m3.path.length) + " bacak-ihlal=" + legHit);
const duz3 = Math.hypot(0.07 - 0.1, 2.0 - 4.05);
chk("M4 dolanma suresi WALK_S'ten buyuk ve oran ile uyumlu", m3.dur > A.WALK_S && Math.abs(m3.dur - A.WALK_S * (m3.plen / duz3)) < 1e-9, "dur=" + m3.dur.toFixed(3));

chk("M5 ilk bacak gercek konumdan basliyor (hucre merkezi DEGIL)", !!m3.path && m3.path[0].x === 0.1 && m3.path[0].z === 4.05 && !same(m3.path[0], A.cellCenter(...A.cellOf(0.1, 4.05, G), G)), JSON.stringify(m3.path && m3.path[0]));
chk("M6 son bacak tam hedef (hucre merkezi DEGIL)", !!m3.path && m3.path[m3.path.length - 1].x === 0.07 && m3.path[m3.path.length - 1].z === 2.0 && !same(m3.path[m3.path.length - 1], A.cellCenter(...A.cellOf(0.07, 2.0, G), G)), JSON.stringify(m3.path && m3.path[m3.path.length - 1]));

const m7 = A.makeMover({ x: 0, z: 2.0, pose: "stand", face: 0 });
A.setTarget(m7, { x: 0, z: 3.4, pose: "stand", face: 0 }, navG);
chk("M7 hedef mobilya icinde: gridPath null -> duz hat + fallback === 1", m7.path === null && m7.fallback === 1 && m7.dur === A.WALK_S, "fallback=" + m7.fallback);
A.setTarget(m7, { x: -6.4, z: 3.4, pose: "stand", face: 0 }, navG);
chk("M8 ikinci null hareket: fallback === 2 (sifirlanmiyor)", m7.fallback === 2, "fallback=" + m7.fallback);

const det = [];
for (let k = 0; k < 5; k++) { const mm = A.makeMover({ x: 0, z: 4.0, pose: "stand", face: 0 }); A.setTarget(mm, { x: 0, z: 2.0, pose: "stand", face: 0 }, navG); det.push(JSON.stringify(mm.path)); }
chk("M9 ayni girdi 5 kosuda bayt-esit m.path", det.every((x) => x === det[0]) && det[0] !== "null");

/* M10 step govdesinde gridPath YOK (TRAP-B) */
const stSrc = src.slice(src.indexOf("export function step"), src.indexOf("/* rig'e poz uygula"));
chk("M10 step govdesinde gridPath gecmiyor", stSrc.length > 100 && !/gridPath/.test(stSrc), "govde=" + stSrc.length);

/* M11 setTarget + step saflik (H5) */
const stgSrc = src.slice(src.indexOf("export function setTarget"), src.indexOf("export const walking"));
chk("M11 setTarget/step govdelerinde Math.random/Date/performance/globalThis/document/window/fetch/import( YOK",
  !/Math\.random|Date|performance|globalThis|document|window|fetch|import\(/.test(stgSrc + stSrc));

/* M12 standart yerlesim: TUM SLOTS x STATES gecislerinde toplam fallback === 0 (H4 kabul kriteri) */
let fb12 = 0, moves12 = 0, paths12 = 0;
for (let i = 0; i < 5; i++) for (const sa of A.STATES) for (const sb of A.STATES) {
  if (sa === sb) continue;
  const ta = A.targetFor(sa, i, SLOTS[i]), tb = A.targetFor(sb, i, SLOTS[i]);
  const mm = A.makeMover({ x: ta.x, z: ta.z, pose: ta.pose, face: ta.face });
  mm.x = ta.x; mm.z = ta.z;
  const tw = A.targetFor(A.STATES[(A.STATES.indexOf(sb) + 1) % A.STATES.length], i, SLOTS[i]);
  A.setTarget(mm, tw, navG); for (let k = 0; k < 5; k++) A.step(mm, 0.05);   // once baska hedefe YARIM yurume
  A.setTarget(mm, tb, navG);                                                 // mid-walk retarget
  moves12++; fb12 += mm.fallback; if (mm.path) paths12++;
  if (A.walking(mm)) runOut(mm);
  if (mm.x !== tb.x || mm.z !== tb.z) fb12 += 1000;   // varis bozulduysa kosul zaten saglanamiyor
}
chk("M12 5 rol x 20 gecis (mid-walk retarget dahil): toplam fallback === 0, tumu tam hedefe variyor", fb12 === 0 && moves12 === 100, `gecis=${moves12} fallback=${fb12} yollu=${paths12}`);

/* M13 walked / walking() yol takibinde dogru */
const m13 = A.makeMover({ x: 0, z: 4.0, pose: "stand", face: 0 });
A.setTarget(m13, { x: 0, z: 2.0, pose: "stand", face: 0 }, navG);
A.step(m13, 0.05); A.step(m13, 0.05);
const midWalk = A.walking(m13) && Math.abs(m13.walked - 0.1) < 1e-9 && m13.leg >= 0;
const n13 = runOut(m13);
chk("M13 walked birikiyor, walking() yol boyunca true / varista false, leg ilerliyor", midWalk && !A.walking(m13) && m13.leg === m13.path.length - 2, "walked=" + m13.walked.toFixed(2) + " leg=" + m13.leg);

console.log(`\n[SUMMARY] pass=${pass} fail=${fail} total=${pass + fail}`);
process.exit(fail ? 1 : 0);
