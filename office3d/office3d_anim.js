/* D-124 office3d_anim.js — POSE MAKINESI + WALK (saf mantik; THREE/DOM bagimsiz, test edilebilir).
   Pozisyon YALNIZ olay + tick'ten turetilir (deterministik). Zaman-sway yalniz gorunum (rotasyon). */

export const DESK_H = 0.75, SEAT_Y = 0.45, THIGH = 0.42, SHIN = 0.45, HIP_STAND = THIGH + SHIN;
export const DESK_W = 1.6, DESK_D = 0.8, SEAT_BACK = 0.6, SIDE_DX = 1.1;
export const WALK_S = 1.2, TICK_DT = 0.05, ENTRY_Z = -8.6, CENTER_R = 1.0;
export const STATES = ["SCHEDULED", "IN_PROGRESS", "WAITING_DECISION", "ON_HOLD", "DONE"];
/* D-223 yuruyus/poz sabitleri — FK ile ayak temasi + klavye hizasi icin sayisal olarak ayarlandi:
   SWING_A=0.5, KNEE_A=0.7, HIP_BOB=0.03 -> ayak y ∈ [0, 0.17], her yarim dongude temas <0.06.
   TYPE_SH=-0.96 (55°), TYPE_EL=-0.44 (25°): otururken el z=0.52, y=0.78 -> klavye ustu (0.77) */
export const UARM = 0.3, FARM = 0.28, SWING_A = 0.5, KNEE_A = 0.7, HIP_BOB = 0.03, ARM_A = 0.35;
export const TYPE_SH = -0.96, TYPE_EL = -0.44, SIT_T = 0.4;

const lerp = (a, b, t) => a + (b - a) * t;
export const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);   // easeInOutQuad

/* koltuk noktasi: karakter masanin ARKASINDA (desk.z - 0.6), yuzu +z (masaya) */
export const seatOf = ([dx, dz]) => ({ x: dx, z: dz - SEAT_BACK });

/* durum -> hedef {x,z,pose,face}. pose: stand | sit | lean */
export function targetFor(state, slotIdx, desk) {
  const seat = seatOf(desk);
  switch (state) {
    case "IN_PROGRESS": return { x: seat.x, z: seat.z, pose: "sit", face: 0 };
    case "WAITING_DECISION": {
      const a = (slotIdx / 5) * Math.PI * 2;
      return { x: +(Math.cos(a) * CENTER_R).toFixed(4), z: +(Math.sin(a) * CENTER_R).toFixed(4), pose: "stand", face: 0 };
    }
    case "ON_HOLD": return { x: seat.x + SIDE_DX, z: seat.z, pose: "lean", face: 0 };
    case "DONE": return { x: seat.x + SIDE_DX, z: seat.z, pose: "stand", face: 0 };
    default: return { x: desk[0], z: ENTRY_Z, pose: "stand", face: 0 };   // SCHEDULED: giris, sandalye bos
  }
}

/* desk footprint (xz dikdortgen) icinde mi? margin = govde yaricapi */
export function inDesk(x, z, desk, margin = 0) {
  return Math.abs(x - desk[0]) < DESK_W / 2 + margin && Math.abs(z - desk[1]) < DESK_D / 2 + margin;
}

/* mover: pozisyon durumu. t=1 -> varildi */
export function makeMover(tgt) {
  return { x: tgt.x, z: tgt.z, fx: tgt.x, fz: tgt.z, tx: tgt.x, tz: tgt.z, t: 1, heading: tgt.face,
           pose: tgt.pose, posePrev: tgt.pose, posing: 1, face: tgt.face, walked: 0, path: null, leg: 0, fallback: 0, dur: WALK_S };
}

/* segment hic mobilya hucresine giriyor mu? (cell/4 ornekleme; deterministik, saf) */
export function losClear(g, blk, x0, z0, x1, z1) {
  const n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, z1 - z0) / (g.cell / 4)));
  for (let i = 0; i <= n; i++) {
    const [c, r] = cellOf(x0 + (x1 - x0) * (i / n), z0 + (z1 - z0) * (i / n), g);
    if (c >= 0 && r >= 0 && c < g.cols && r < g.rows && blk(c, r)) return false;
  }
  return true;
}

/* hedef degisti -> mevcut konumdan yeni hedefe yurume baslar; ayni hedef -> no-op.
   nav OPSIYONEL {g, blocked}: yoksa duz hat lerp, toplam WALK_S (D-173 oncesi davranis birebir).
   nav varsa: duz hat serbestse yine duz hat (oran 1); degilse A* yolu hucre merkezlerinden bacak dizisi.
   Yol hesabi BURADA yapilir; step yalniz hazir yolu ilerletir (saf kalir).
   gridPath null -> duz hatta dus + m.fallback++ (sayac HIC sifirlanmaz). */
export function setTarget(m, tgt, nav) {
  const samePos = Math.abs(m.tx - tgt.x) < 1e-6 && Math.abs(m.tz - tgt.z) < 1e-6;
  const poseChanged = m.pose !== tgt.pose, wasSit = m.pose === "sit" && m.t >= 1;
  if (poseChanged) m.posePrev = m.pose;
  m.pose = tgt.pose; m.face = tgt.face;
  if (poseChanged && samePos) m.posing = 0;               // yerinde poz gecisi hemen baslar
  if (poseChanged && !samePos && wasSit) { m.posing = 0; m.waitStand = true; }   // kalk, sonra yuru
  if (samePos) return false;
  m.fx = m.x; m.fz = m.z; m.tx = tgt.x; m.tz = tgt.z; m.t = 0;
  m.path = null; m.leg = 0; m.dur = WALK_S;
  if (nav && nav.g && typeof nav.blocked === "function" && !losClear(nav.g, nav.blocked, m.x, m.z, tgt.x, tgt.z)) {
    const g = nav.g, cells = gridPath(g.cols, g.rows, nav.blocked, cellOf(m.x, m.z, g), cellOf(tgt.x, tgt.z, g));
    if (cells === null) m.fallback++;
    else if (cells.length > 2) {
      const wp = [{ x: m.x, z: m.z }];                      // ilk bacak: GERCEK konum (hucre merkezi degil)
      for (let i = 1; i < cells.length - 1; i++) wp.push(cellCenter(cells[i][0], cells[i][1], g));
      wp.push({ x: tgt.x, z: tgt.z });                      // son bacak: hedefin kendisi (hucre merkezi degil)
      const duz = Math.hypot(tgt.x - m.x, tgt.z - m.z);
      let L = 0;
      for (let i = 0; i + 1 < wp.length; i++) L += Math.hypot(wp[i + 1].x - wp[i].x, wp[i + 1].z - wp[i].z);
      m.path = wp; m.plen = L;
      m.dur = WALK_S * (duz < 1e-6 ? 1 : L / duz);          // engel yoksa oran 1 -> WALK_S (regresyon yok)
    }
  }
  m.heading = Math.atan2(m.tx - m.fx, m.tz - m.fz);
  return true;
}

export const walking = (m) => m.t < 1;

/* tek tick: dt saniye. deterministik (yalniz m + dt). Yol varsa bacak dizisini izler; hesap setTarget'ta yapildi. */
export function step(m, dt) {
  if (m.posing < 1) m.posing = Math.min(1, m.posing + Math.max(0, dt) / SIT_T);   // poz gecisi (idle'da da ilerler)
  if (m.t >= 1) return false;
  if (m.waitStand) {
    if (m.posing < 1) return true;                        // once ayaga kalk
    m.waitStand = false;
  }
  m.t = Math.min(1, m.t + Math.max(0, dt) / (m.dur || WALK_S));
  if (m.t > 1 - 1e-9) m.t = 1;                            // float birikimi: 24 x 0.05 tam 1.2s'de bitsin
  const e = ease(m.t);
  if (m.path) {
    let d = e * m.plen;
    for (let i = 0; i + 1 < m.path.length; i++) {
      const pa = m.path[i], pb = m.path[i + 1], seg = Math.hypot(pb.x - pa.x, pb.z - pa.z);
      if (d <= seg || i + 2 === m.path.length) {
        m.leg = i;
        m.heading = Math.atan2(pb.x - pa.x, pb.z - pa.z);
        const u = seg < 1e-9 ? 1 : Math.min(1, Math.max(0, d) / seg);
        m.x = lerp(pa.x, pb.x, u); m.z = lerp(pa.z, pb.z, u);
        break;
      }
      d -= seg;
    }
  } else {
    m.x = lerp(m.fx, m.tx, e); m.z = lerp(m.fz, m.tz, e);
  }
  m.walked += Math.max(0, dt);
  if (m.t >= 1) { m.x = m.tx; m.z = m.tz; m.posing = 0; m.posePrev = "stand"; }   // varis: poz gecisi simdi, ayaktan baslar (D-277)
  return m.t < 1;
}

/* rig'e poz uygula. rig = {group, hips, torso, thighL, thighR, kneeL, kneeR, balloon}
   clock = wall-clock (yalniz gorunum: idle sway / bob rotasyon+torso ofseti), seed = rol indeksi */
export function applyPose(rig, m, state, clock, seed = 0) {
  const g = rig.group, moving = walking(m) && !m.waitStand;
  g.position.x = m.x; g.position.z = m.z;
  g.position.y = 0;                                       // origin AYAKLARDA; her pozda y=0
  g.rotation.y = moving ? m.heading : m.face;
  /* D-223: poz gecisi blend'i. sitFr: 0=ayakta 1=oturuyor; yururken bacak dongusu override eder. */
  const pb = ease(m.posing == null ? 1 : m.posing);
  const sitness = (p) => (p === "sit" ? 1 : 0);
  const sitFr = moving ? 0 : lerp(sitness(m.posePrev == null ? m.pose : m.posePrev), sitness(m.pose), pb);
  const sit = !moving && sitFr > 0.5;
  const tor = rig.torso;
  tor.position.y = rig.torsoBaseY;
  tor.rotation.x = 0; tor.rotation.z = 0;
  if (moving) {
    /* bacak dongusu: uyluklar anti-faz salinim, diz savunma fazinda kvrilir, kalca yarim dongude iner */
    const ph = m.walked * 9, sw = Math.sin(ph);
    rig.thighL.rotation.x = -SWING_A * sw;
    rig.thighR.rotation.x = SWING_A * sw;
    rig.kneeL.rotation.x = KNEE_A * Math.max(0, Math.cos(ph));
    rig.kneeR.rotation.x = KNEE_A * Math.max(0, -Math.cos(ph));
    rig.hips.position.y = HIP_STAND - HIP_BOB * (1 - Math.cos(2 * ph)) / 2;
    if (rig.shoulderL) {                                  // kollar bacaklarin ters fazinda sallanir
      rig.shoulderL.rotation.x = ARM_A * sw;
      rig.shoulderR.rotation.x = -ARM_A * sw;
      rig.elbowL.rotation.x = -0.3; rig.elbowR.rotation.x = -0.3;
    }
    if (rig.avatar) rig.avatar.position.y = -HIP_BOB * (1 - Math.cos(2 * ph)) / 2;   // GLB: butun-govde inis
    tor.rotation.z = Math.sin(ph) * 0.07;                 // yurume sway (tick-tabanli)
  } else {
    const bend = Math.PI / 2 * sitFr;
    rig.thighL.rotation.x = rig.thighR.rotation.x = -bend;
    rig.kneeL.rotation.x = rig.kneeR.rotation.x = bend;
    rig.hips.position.y = lerp(HIP_STAND, SEAT_Y, sitFr);
    const typing = sit && state === "IN_PROGRESS";
    if (rig.shoulderL) {
      if (typing) {
        /* klavye: omuz 55° one, dirsek +25° -> el z=0.52 y=0.78 (klavye ustu); vurus salinimi display-only */
        rig.shoulderL.rotation.x = rig.shoulderR.rotation.x = TYPE_SH * sitFr;
        rig.elbowL.rotation.x = TYPE_EL * sitFr + Math.sin(clock * 13) * 0.06 * sitFr;
        rig.elbowR.rotation.x = TYPE_EL * sitFr + Math.sin(clock * 13 + 1.1) * 0.06 * sitFr;
      } else {
        rig.shoulderL.rotation.x = rig.shoulderR.rotation.x = 0;
        rig.elbowL.rotation.x = rig.elbowR.rotation.x = -0.15;      // dinlenme: hafif kirik
      }
    }
    if (rig.avatar) rig.avatar.position.y = 0;
    if (m.pose === "lean") {
      tor.rotation.z = 0.2; tor.rotation.x = 0.08;        // ON_HOLD egik
    } else {
      tor.rotation.z = Math.sin(clock * 1.3 + seed * 1.7) * 0.025;  // idle sway (display-only)
    }
  }
  if (sit && state === "IN_PROGRESS") tor.position.y += Math.abs(Math.sin(clock * 2.4)) * 0.04;   // bob
  rig.balloon.visible = state === "WAITING_DECISION" && !moving;
  return sit;
}

/* rig'in dunya-uzayi kalca yuksekligi (test/hud icin; grup y + hips y) */
export const hipWorldY = (rig) => rig.group.position.y + rig.hips.position.y;

/* ---------- D-151: grid A* (saf, deterministik; THREE/DOM/saat/rastgelelik YOK) ----------
   grid = {cols, rows, cell, x0, z0}; hucre (c, r) merkezi = (x0 + (c + 0.5) * cell, z0 + (r + 0.5) * cell).
   rects = [{x, z, w, d}] mobilya ayak izleri (merkez + en/boy); margin = govde yaricapi. */
export const GRID_MAX = 65536;
export const cellOf = (x, z, g) => [Math.floor((x - g.x0) / g.cell), Math.floor((z - g.z0) / g.cell)];
export const cellCenter = (c, r, g) => ({ x: g.x0 + (c + 0.5) * g.cell, z: g.z0 + (r + 0.5) * g.cell });
export const deskRects = (desks) => desks.map(([x, z]) => ({ x, z, w: DESK_W, d: DESK_D }));
/* hucre KARESI, margin kadar genisletilmis mobilya dikdortgeniyle ortusuyorsa mobilya (ince bolme de hucre kapatir);
   yalniz kenar temasi ortusme DEGIL (EPS: izgara mobilya kenarina hizaliyken float kararsizligi olmasin) */
export function rectBlocked(rects, g, margin = 0, EPS = 1e-9) {
  return (c, r) => {
    const p = cellCenter(c, r, g), half = g.cell / 2 + margin - EPS;
    return rects.some((q) => Math.abs(p.x - q.x) < q.w / 2 + half && Math.abs(p.z - q.z) < q.d / 2 + half);
  };
}

/* 4-komsu A*, adim maliyeti 1, sezgisel = Manhattan (tutarli -> en kisa yol). blocked(c, r) true ise hucre MOBILYA.
   Donus: [[c, r], ...] (start ve goal dahil) ya da null (yol yok / gecersiz girdi / start-goal mobilyada).
   Determinizm: acik kumeden secim (kucuk f, sonra kucuk h, sonra kucuk hucre indeksi); komsu sirasi sabit. */
const NEIGH = [[1, 0], [0, 1], [-1, 0], [0, -1]];
export function gridPath(cols, rows, blocked, start, goal) {
  if (!Number.isInteger(cols) || !Number.isInteger(rows) || cols < 1 || rows < 1 || cols * rows > GRID_MAX) return null;
  if (typeof blocked !== "function" || !Array.isArray(start) || !Array.isArray(goal)) return null;
  const free = (c, r) => Number.isInteger(c) && Number.isInteger(r) && c >= 0 && r >= 0 && c < cols && r < rows && !blocked(c, r);
  const [sc, sr] = start, [gc, gr] = goal;
  if (!free(sc, sr) || !free(gc, gr)) return null;
  const cellAt = (i) => [i % cols, (i - (i % cols)) / cols], h = (i) => Math.abs((i % cols) - gc) + Math.abs((i - (i % cols)) / cols - gr);
  const s0 = sr * cols + sc, cost = new Map([[s0, 0]]), from = new Map(), open = new Set([s0]), closed = new Set();
  while (open.size) {
    let cur = -1, bf = Infinity, bh = Infinity;
    for (const i of open) {
      const hi = h(i), f = cost.get(i) + hi;
      if (f < bf || (f === bf && (hi < bh || (hi === bh && i < cur)))) { cur = i; bf = f; bh = hi; }
    }
    const [c, r] = cellAt(cur);
    if (c === gc && r === gr) {
      const out = [[c, r]];
      for (let k = cur; from.has(k);) { k = from.get(k); out.push(cellAt(k)); }
      return out.reverse();
    }
    open.delete(cur); closed.add(cur);
    for (const [dc, dr] of NEIGH) {
      const nc = c + dc, nr = r + dr, n = nr * cols + nc;
      if (!free(nc, nr) || closed.has(n)) continue;
      const ng = cost.get(cur) + 1;
      if (!cost.has(n) || ng < cost.get(n)) { cost.set(n, ng); from.set(n, cur); open.add(n); }
    }
  }
  return null;
}

/* D-223: bacak dongusu + kol rigi + klavye kullanimi eklendi. Kalan gap'ler:
   [CAPABILITY_GAP: glb_iskelet_animasyonu_yok] GLB avatarlar skinsiz statik mesh; butun-govde ofseti uygulanir
   [CAPABILITY_GAP: idle_sway_wall_clock] idle sway/bob gercek saate bagli; pozisyonu ETKILEMEZ
   [CAPABILITY_GAP: sandalye_kismi_engel_degil] sandalyeler engel haritasinda YOK: IN_PROGRESS hedefi sandalyenin
     kendisi oldugu icin engel yapilamaz; rota WAITING_DECISION <-> ON_HOLD/DONE arasinda sandalyeden gecebilir.
     Bilincli (kullanici karari 2026-11-25); kismi engel/hedef ofseti sonraki karara birakildi */
