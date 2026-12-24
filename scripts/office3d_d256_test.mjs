/* D-256 test — yazma pozunda gomlek kolu: kumas uzamasi, kesit ezilmesi, govdeye yapisma, el ve on kol yuksekligi, sureklilik.
   Tek parca (govde + kollar bitisik) SENTETIK insan; gercek GLB Git disinda. Tarayici YOK.
   Kosum: node scripts/office3d_d256_test.mjs */
import { register } from "node:module";
const vendor = new URL("../office3d/vendor/three.module.min.js", import.meta.url).href;
register("data:text/javascript," + encodeURIComponent(
  `export async function resolve(s, c, n) { return s === "three" ? { url: ${JSON.stringify(vendor)}, shortCircuit: true, format: "module" } : n(s, c); }`));
let pass = 0, fail = 0;
const chk = (name, ok, detail = "") => { ok ? pass++ : fail++; console.log((ok ? "[OK]  " : "[FAIL] ") + name + (detail ? "  " + detail : "")); };
const ctx = new Proxy({}, { get: () => () => {}, set: () => true });
globalThis.document ??= { createElement: () => ({ getContext: () => ctx }) };

const THREE = await import("three");
const A = await import("../office3d/office3d_anim.js");
const S = await import("../office3d/office3d_assets.js");
const L = await import("../office3d/office3d_layout.js");
const slot = [0, 3.4], V = (...v) => new THREE.Vector3(...v);

/* Distance to a tapering capsule; z is flattened by `flat`. */
function capsule(p, a, b, ra, rb, flat = 1) {
  const t = THREE.MathUtils.clamp(((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), 0, 1);
  return Math.hypot(p[0] - a[0] - t * (b[0] - a[0]), p[1] - a[1] - t * (b[1] - a[1]), p[2] / flat) - ra - t * (rb - ra);
}
const blend = (a, b, k) => { const m = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - m * m * k / 4; };

/* One closed surface around the field (naive surface nets). */
function surface(field, min, max, cell) {
  const n = [0, 1, 2].map((k) => Math.ceil((max[k] - min[k]) / cell) + 1), id = (x, y, z) => x + n[0] * (y + n[1] * z);
  const value = new Float32Array(n[0] * n[1] * n[2]), at = new Map(), pos = [], index = [];
  const world = (x, y, z) => [min[0] + x * cell, min[1] + y * cell, min[2] + z * cell];
  for (let z = 0; z < n[2]; z++) for (let y = 0; y < n[1]; y++) for (let x = 0; x < n[0]; x++) value[id(x, y, z)] = field(world(x, y, z));
  for (let z = 0; z < n[2] - 1; z++) for (let y = 0; y < n[1] - 1; y++) for (let x = 0; x < n[0] - 1; x++) {
    const sum = [0, 0, 0]; let hits = 0;
    for (let a = 0; a < 8; a++) for (let k = 0; k < 3; k++) {
      if (a >> k & 1) continue;
      const p = [x + (a & 1), y + (a >> 1 & 1), z + (a >> 2)], q = p.slice(); q[k]++;
      const u = value[id(...p)], v = value[id(...q)];
      if (u < 0 === v < 0) continue;
      p[k] += u / (u - v); p.forEach((c, j) => { sum[j] += c; }); hits++;
    }
    if (hits) { at.set(id(x, y, z), pos.length / 3); pos.push(...world(...sum.map((c) => c / hits))); }
  }
  for (let z = 1; z < n[2] - 1; z++) for (let y = 1; y < n[1] - 1; y++) for (let x = 1; x < n[0] - 1; x++) for (let k = 0; k < 3; k++) {
    const p = [x, y, z], q = p.slice(); q[k]++;
    const inside = value[id(...p)] < 0;
    if (inside === value[id(...q)] < 0) continue;
    const [i, j] = [(k + 1) % 3, (k + 2) % 3], corner = (a, b) => { const c = p.slice(); c[i] -= a; c[j] -= b; return at.get(id(...c)); };
    const quad = [corner(1, 1), corner(0, 1), corner(0, 0), corner(1, 0)];
    if (!inside) quad.reverse();
    index.push(quad[0], quad[1], quad[2], quad[0], quad[2], quad[3]);
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geometry.setIndex(index); geometry.computeVertexNormals();
  return geometry;
}

export const BODIES = [
  { name: "gercege yakin", h: 1.78, spread: 0.36, sleeve: 0.036, reach: 0.4 },
  { name: "bol kol", h: 1.78, spread: 0.36, sleeve: 0.045, reach: 0.4 },
  { name: "dar aci", h: 1.7, spread: 0.24, sleeve: 0.036, reach: 0.38 },
];
export function human({ h, spread, sleeve, reach }) {
  const root = new THREE.Group(), sin = Math.sin(spread), cos = Math.cos(spread);
  root.userData.kind = "builder";
  const add = (name, geometry, color, x = 0, y = 0, z = 0) => {
    const mesh = new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({ color, roughness: 0.85 }));
    mesh.name = name; mesh.position.set(x * h, y * h, z * h); mesh.castShadow = true; root.add(mesh);
  };
  const along = (side, d) => [side * (0.115 + sin * d) * h, (0.81 - cos * d) * h, 0];
  const shirt = (p) => {
    const body = blend(capsule(p, [0, 0.53 * h], [0, 0.74 * h], 0.082 * h, 0.095 * h, 0.7), capsule(p, [-0.085 * h, 0.8 * h], [0.085 * h, 0.8 * h], 0.036 * h, 0.036 * h), 0.05 * h);
    const side = p[0] < 0 ? -1 : 1;
    return blend(body, capsule(p, along(side, 0), along(side, reach - 0.05), sleeve * 1.1 * h, sleeve * 0.75 * h), 0.02 * h);
  };
  add("shirt", surface(shirt, [-0.34 * h, 0.4 * h, -0.13 * h], [0.34 * h, 0.9 * h, 0.13 * h], 0.0065 * h), 0x6f8fd0);
  add("head", new THREE.SphereGeometry(0.06 * h, 24, 18), 0xc98f6b, 0, 0.94, 0);
  add("neck", new THREE.CylinderGeometry(0.03 * h, 0.035 * h, 0.08 * h, 20), 0xc98f6b, 0, 0.86, 0);
  for (const [i, side] of [-1, 1].entries()) {
    add("leg" + "LR"[i], new THREE.CylinderGeometry(0.05 * h, 0.032 * h, 0.54 * h, 20, 24), 0x1b1f2a, side * 0.05, 0.29, 0);
    add("foot" + "LR"[i], new THREE.BoxGeometry(0.055 * h, 0.03 * h, 0.14 * h), 0x101010, side * 0.05, 0.015, 0.03);
    const [x, y] = along(side, reach);
    add("hand" + "LR"[i], new THREE.BoxGeometry(0.03 * h, 0.09 * h, 0.018 * h, 3, 8, 2), 0xc98f6b, x / h, y / h, 0);
  }
  return root;
}
export function seat(body, state = "IN_PROGRESS") {
  const rig = S.makeCharacter(new THREE.Scene(), "BUILDER", 0x3b82f6), actor = human(body);
  Object.assign(rig, { idx: 1, state });
  actor.position.set(slot[0] + 1.2, 0, slot[1] - 0.6);
  L.bindActor(actor, rig, slot, 0.2);
  frame(rig, 0);
  return rig;
}
export const frame = (rig, clock, dt = A.TICK_DT) => { A.step(rig.mover, dt); A.applyPose(rig, rig.mover, rig.state, clock, rig.idx); rig.sync?.(); };
function posed(rig, name) {
  rig.group.updateMatrixWorld(true);
  const mesh = rig.targets.find((m) => m.name === name), inverse = rig.group.matrixWorld.clone().invert(), out = [];
  mesh.skeleton.update();
  for (let i = 0; i < mesh.geometry.attributes.position.count; i++) out.push(mesh.getVertexPosition(i, V()).applyMatrix4(mesh.matrixWorld).applyMatrix4(inverse));
  return out;
}
const centre = (list) => list.reduce((s, p) => s.add(p), V()).divideScalar(list.length);

/* Everything is read from the posed vertices, so the test does not depend on the bone layout. */
export function measure(rig, { h, spread, reach, sleeve }) {
  const mesh = rig.targets.find((m) => m.name === "shirt"), source = mesh.geometry.attributes.position, index = mesh.geometry.index;
  const now = posed(rig, "shirt"), rest = now.map((_, i) => V().fromBufferAttribute(source, i)), result = [];
  for (const side of [-1, 1]) {
    const shoulder = V(side * 0.115 * h, 0.81 * h, 0), axis = V(side * Math.sin(spread), -Math.cos(spread), 0);
    const d = rest.map((p) => p.clone().sub(shoulder).dot(axis) / h), off = rest.map((p, i) => p.clone().sub(shoulder).addScaledVector(axis, -d[i] * h).length());
    const arm = rest.map((p, i) => p.x * side > 0 && d[i] > 0.12 && off[i] < sleeve * 1.4 * h);
    const stretch = [], whole = [];
    for (let i = 0; i < index.count; i += 3) for (const [a, b] of [[0, 1], [1, 2], [2, 0]]) {
      const p = index.getX(i + a), q = index.getX(i + b), length = rest[p].distanceTo(rest[q]);
      if (length < 1e-4 || rest[p].x * side <= 0) continue;
      const ratio = now[p].distanceTo(now[q]) / length;
      whole.push(ratio);
      if (arm[p] && arm[q]) stretch.push(ratio);
    }
    let thin = 9;
    const rings = [];
    for (let at = 0.13; at < reach - 0.06; at += 0.01) {
      const ring = now.filter((_, i) => arm[i] && Math.abs(d[i] - at) < 0.006), was = rest.filter((_, i) => arm[i] && Math.abs(d[i] - at) < 0.006);
      const c = centre(ring), k = centre(was), size = (list, m) => Math.sqrt(list.reduce((s, p) => s + p.distanceToSquared(m), 0) / list.length);
      thin = Math.min(thin, size(ring, c) / size(was, k));
      rings.push({ c, low: Math.min(...ring.map((p) => p.y)) });
    }
    const max = (list) => list.reduce((m, v) => Math.max(m, v), 0), hand = centre(posed(rig, "hand" + (side < 0 ? "L" : "R")));
    const over = rings.filter((r) => r.c.z > 0.4);   // desk front edge in character space with the GLB chair shift
    result.push({ stretch: max(stretch), whole: whole.sort((a, b) => a - b)[Math.floor(whole.length * 0.995)], wholeMax: max(whole), thin, hand, clear: over.length ? Math.min(...over.map((r) => r.low)) - A.DESK_H : NaN,
      flare: Math.max(...rings.map((r) => r.c.x * side)) / h, now });
  }
  return result;
}

if (process.argv[1]?.endsWith("office3d_d256_test.mjs")) {
  for (const body of BODIES) {
    const tag = ` [${body.name}]`, rig = seat(body), arms = measure(rig, body), worst = (k, f = Math.max) => f(...arms.map((a) => a[k]));
    chk("iskelet kuruldu" + tag, !!rig.sync);
    chk("K1 kol kumasi en cok 2 kat uzar" + tag, worst("stretch") < 2, "azami=" + worst("stretch").toFixed(2));
    chk("K2 kol kesiti ezilmez (>= 0,85)" + tag, worst("thin", Math.min) >= 0.85, "asgari=" + worst("thin", Math.min).toFixed(2));
    chk("K3 gomlegin tumunde uzama (%99,5 < 2,5)" + tag, worst("whole") < 2.5, `%99,5=${worst("whole").toFixed(2)} azami=${worst("wholeMax").toFixed(2)}`);
    chk("K4 on kol masaya girmez (> -1 cm)" + tag, worst("clear", Math.min) > -0.01, "bosluk=" + worst("clear", Math.min).toFixed(3));
    chk("K5 el klavyede (< 6 cm)" + tag, arms.every((a) => Math.abs(a.hand.y - 0.79) < 0.06 && Math.abs(a.hand.z - 0.52) < 0.06), arms.map((a) => `y=${a.hand.y.toFixed(3)} z=${a.hand.z.toFixed(3)}`).join(" "));
    chk("K6 iki kol simetrik" + tag, Math.abs(arms[0].flare - arms[1].flare) < 0.015, "aciklik=" + arms.map((a) => a.flare.toFixed(3)));
    let jump = 0, before = arms[0].now;
    for (let i = 1; i <= 40; i++) {
      frame(rig, i * 0.02);
      const next = posed(rig, "shirt");
      jump = next.reduce((m, p, k) => Math.max(m, p.distanceTo(before[k])), jump); before = next;
    }
    chk("K7 tus vurusunda kumas atlamaz (< 2 cm/kare)" + tag, jump < 0.02, "azami=" + jump.toFixed(4));
  }
  /* Whole path: walk in, sit down, type, stand up, walk away. The hands already snap off the keyboard in one frame when the
     state changes (same size before D-256, see the report), so the jump is measured only until then. */
  for (const body of BODIES) {
    const tag = ` [${body.name}]`, rig = seat(body, "SCHEDULED");
    A.setTarget(rig.mover, L.liveTarget(rig, "SCHEDULED", slot));
    for (let i = 0; i < 400; i++) frame(rig, i * A.TICK_DT);
    let before = null, jump = 0, stretch = 0, clock = 20, typed = false;
    const walk = (count) => { for (let i = 0; i < count; i++) {
      frame(rig, clock += A.TICK_DT);
      const arms = measure(rig, body), next = posed(rig, "handR").concat(posed(rig, "handL"));
      if (before) jump = next.reduce((m, p, k) => Math.max(m, p.distanceTo(before[k])), jump);
      stretch = Math.max(stretch, ...arms.map((a) => a.stretch)); before = next;
      typed ||= rig.mover.pose === "sit" && Math.abs(arms[0].hand.y - 0.8) < 0.06;
    } };
    rig.state = "IN_PROGRESS"; A.setTarget(rig.mover, L.liveTarget(rig, rig.state, slot)); walk(220);
    const sitting = jump;
    rig.state = "SCHEDULED"; A.setTarget(rig.mover, L.liveTarget(rig, rig.state, slot)); walk(160);
    chk("K8 yuru-otur-yaz-kalk: kol 2 kattan fazla uzamaz" + tag, typed && stretch < 2, `yazdi=${typed} azami=${stretch.toFixed(2)}`);
    chk("K9 yuru-otur-yaz: el karede 30 cm'den fazla atlamaz" + tag, sitting < 0.3, `azami=${sitting.toFixed(3)} (kalkis dahil ${jump.toFixed(3)})`);
  }
  console.log(`${pass} OK / ${fail} FAIL`);
  process.exit(fail ? 1 : 0);
}
