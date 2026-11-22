/* D-124 office3d_anim.js — POSE MAKINESI + WALK (saf mantik; THREE/DOM bagimsiz, test edilebilir).
   Pozisyon YALNIZ olay + tick'ten turetilir (deterministik). Zaman-sway yalniz gorunum (rotasyon). */

export const DESK_H = 0.75, SEAT_Y = 0.45, THIGH = 0.42, SHIN = 0.45, HIP_STAND = THIGH + SHIN;
export const DESK_W = 1.6, DESK_D = 0.8, SEAT_BACK = 0.6, SIDE_DX = 1.1;
export const WALK_S = 1.2, TICK_DT = 0.05, ENTRY_Z = -8.6, CENTER_R = 1.0;
export const STATES = ["SCHEDULED", "IN_PROGRESS", "WAITING_DECISION", "ON_HOLD", "DONE"];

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
           pose: tgt.pose, face: tgt.face, walked: 0 };
}

/* hedef degisti -> mevcut konumdan yeni hedefe ~1.2s yurume baslar; ayni hedef -> no-op */
export function setTarget(m, tgt) {
  const samePos = Math.abs(m.tx - tgt.x) < 1e-6 && Math.abs(m.tz - tgt.z) < 1e-6;
  m.pose = tgt.pose; m.face = tgt.face;
  if (samePos) return false;
  m.fx = m.x; m.fz = m.z; m.tx = tgt.x; m.tz = tgt.z; m.t = 0;
  m.heading = Math.atan2(m.tx - m.fx, m.tz - m.fz);
  return true;
}

export const walking = (m) => m.t < 1;

/* tek tick: dt saniye. deterministik (yalniz m + dt). */
export function step(m, dt) {
  if (m.t >= 1) return false;
  m.t = Math.min(1, m.t + Math.max(0, dt) / WALK_S);
  if (m.t > 1 - 1e-9) m.t = 1;                            // float birikimi: 24 x 0.05 tam 1.2s'de bitsin
  const e = ease(m.t);
  m.x = lerp(m.fx, m.tx, e); m.z = lerp(m.fz, m.tz, e);
  m.walked += Math.max(0, dt);
  if (m.t >= 1) { m.x = m.tx; m.z = m.tz; }
  return m.t < 1;
}

/* rig'e poz uygula. rig = {group, hips, torso, thighL, thighR, kneeL, kneeR, balloon}
   clock = wall-clock (yalniz gorunum: idle sway / bob rotasyon+torso ofseti), seed = rol indeksi */
export function applyPose(rig, m, state, clock, seed = 0) {
  const g = rig.group, moving = walking(m);
  g.position.x = m.x; g.position.z = m.z;
  g.position.y = 0;                                       // origin AYAKLARDA; her pozda y=0
  g.rotation.y = moving ? m.heading : m.face;
  const sit = !moving && m.pose === "sit";
  rig.hips.position.y = sit ? SEAT_Y : HIP_STAND;
  for (const th of [rig.thighL, rig.thighR]) th.rotation.x = sit ? -Math.PI / 2 : 0;
  for (const kn of [rig.kneeL, rig.kneeR]) kn.rotation.x = sit ? Math.PI / 2 : 0;
  const tor = rig.torso;
  tor.position.y = rig.torsoBaseY;
  tor.rotation.x = 0; tor.rotation.z = 0;
  if (moving) {
    tor.rotation.z = Math.sin(m.walked * 9) * 0.07;       // yurume sway (tick-tabanli)
  } else if (m.pose === "lean") {
    tor.rotation.z = 0.2; tor.rotation.x = 0.08;          // ON_HOLD egik
  } else {
    tor.rotation.z = Math.sin(clock * 1.3 + seed * 1.7) * 0.025;   // idle sway (display-only)
  }
  if (sit && state === "IN_PROGRESS") tor.position.y += Math.abs(Math.sin(clock * 2.4)) * 0.04;   // bob
  rig.balloon.visible = state === "WAITING_DECISION" && !moving;
  return sit;
}

/* rig'in dunya-uzayi kalca yuksekligi (test/hud icin; grup y + hips y) */
export const hipWorldY = (rig) => rig.group.position.y + rig.hips.position.y;

/* [CAPABILITY_GAP: bacak_dongusu_yok] yurume = glide + govde sway; bacak salinimi YOK (v3 adayi)
   [CAPABILITY_GAP: carpisma_kacinma_yok] duz cizgi lerp; masa/bolme icinden gecebilir (yol planlama yok)
   [CAPABILITY_GAP: idle_sway_wall_clock] idle sway/bob gercek saate bagli; pozisyonu ETKILEMEZ */
