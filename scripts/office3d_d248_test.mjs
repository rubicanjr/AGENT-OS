/* D-248 test — GLB iskeleti: agirlik, dinlenme, oturma, klavye, yuruyus, kalkma, geri donus, diger roller.
   Gercek vendor three + office3d modulleri; SENTETIK insan mesh'i (gercek GLB'ler Git disinda). Tarayici YOK.
   Kosum: node scripts/office3d_d248_test.mjs */
import { register } from "node:module";
const vendor = new URL("../office3d/vendor/three.module.min.js", import.meta.url).href;
register("data:text/javascript," + encodeURIComponent(
  `export async function resolve(s, c, n) { return s === "three" ? { url: ${JSON.stringify(vendor)}, shortCircuit: true, format: "module" } : n(s, c); }`));
let pass = 0, fail = 0;
const chk = (name, ok, detail = "") => { ok ? pass++ : fail++; console.log((ok ? "[OK]  " : "[FAIL] ") + name + (detail ? "  " + detail : "")); };
const ctx = new Proxy({}, { get: () => () => {}, set: () => true });
globalThis.document = { createElement: () => ({ getContext: () => ctx }) };

const THREE = await import("three");
const A = await import("../office3d/office3d_anim.js");
const S = await import("../office3d/office3d_assets.js");
const L = await import("../office3d/office3d_layout.js");
/* Etiketli, tek parca duran sentetik insan. */
function syntheticHuman({ height = 1.75, spread = 0.18, broken = false, padding = 0, armless = false, unplaced = false } = {}) {
  const root = new THREE.Group(), h = height, skin = 0xd9a07a, shirt = 0x2f6db5, trousers = 0x27364a;
  root.userData.kind = "builder";
  const add = (name, geometry, color, x, y, z, tilt = 0) => {
    const mesh = new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({ color, roughness: 0.8 }));
    mesh.name = name; mesh.position.set(x * h, y * h, z * h); mesh.rotation.z = tilt; mesh.castShadow = true;
    root.add(mesh);
    return mesh;
  };
  const tube = (top, bottom, length) => new THREE.CylinderGeometry(top * h, bottom * h, length * h, 20, 24);
  add("head", new THREE.SphereGeometry(0.065 * h, 24, 18), skin, 0, 0.935, 0);
  add("neck", tube(0.03, 0.035, 0.06), skin, 0, 0.855, 0);
  const torso = add("torso", tube(0.1, 0.088, 0.34), shirt, 0, 0.67, 0); torso.scale.z = 0.65;
  for (const [i, side] of [-1, 1].entries()) {
    const tag = "LR"[i], sin = Math.sin(spread), cos = Math.cos(spread), sx = 0.118, sy = 0.81;
    const along = (d) => [side * (sx + sin * d), sy - cos * d];
    add("leg" + tag, tube(0.052, 0.032, 0.5), trousers, side * 0.053, 0.28, 0);
    add("foot" + tag, new THREE.BoxGeometry(0.055 * h, 0.03 * h, 0.14 * h), 0x111827, side * 0.053, 0.015, 0.03);
    add("arm" + tag, tube(0.03, 0.021, 0.34), shirt, ...along(0.17), 0, side * spread);
    add("hand" + tag, new THREE.SphereGeometry(0.028 * h, 14, 10), skin, ...along(0.36), 0);
  }
  if (armless) for (const mesh of [...root.children]) {
    if (/^arm/.test(mesh.name)) root.remove(mesh);
    if (/^hand/.test(mesh.name)) mesh.position.set(Math.sign(mesh.position.x) * 0.118 * h, 0.81 * h, 0);
  }
  if (unplaced) torso.geometry.deleteAttribute("position");
  if (broken) torso.geometry.attributes.position.setX(0, NaN);
  if (padding) torso.geometry.setAttribute("position", new THREE.BufferAttribute(new Float32Array(padding * 3 + 3), 3));
  return root;
}

const slot = [0, 3.4], IDX = 1;

function make(role = "BUILDER", options = {}) {
  const rig = S.makeCharacter(new THREE.Scene(), role, 0x3b82f6);
  Object.assign(rig, { idx: IDX, state: "SCHEDULED" });
  const actor = syntheticHuman(options);
  actor.position.set(slot[0] + 1.2, 0, slot[1] - 0.6);
  L.bindActor(actor, rig, slot);
  return rig;
}
const go = (rig, state) => { rig.state = state; A.setTarget(rig.mover, L.liveTarget(rig, state, slot)); };
const frame = (rig, dt = A.TICK_DT, clock = 0) => { A.step(rig.mover, dt); A.applyPose(rig, rig.mover, rig.state, clock, rig.idx); rig.sync?.(); };
/* Skinned points in character space, grouped by the synthetic model's own labels. */
function points(rig) {
  rig.group.updateMatrixWorld(true);
  const inverse = rig.group.matrixWorld.clone().invert(), v = new THREE.Vector3(), out = [];
  for (const mesh of rig.targets) {
    mesh.skeleton.update();
    for (let i = 0; i < mesh.geometry.attributes.position.count; i++) {
      mesh.getVertexPosition(i, v).applyMatrix4(mesh.matrixWorld).applyMatrix4(inverse);
      out.push({ label: mesh.name, x: v.x, y: v.y, z: v.z });
    }
  }
  return out;
}
const part = (list, name) => list.filter((p) => p.label === name);
const mean = (list, k) => list.reduce((s, p) => s + p[k], 0) / list.length;
const low = (list) => Math.min(...list.map((p) => p.y));

for (const options of [{ height: 1.75 }, { height: 1.62, spread: 0.3 }, { height: 1.85, spread: 0.08 }]) {
  const tag = ` [boy ${options.height}]`, rig = make("BUILDER", options);
  chk("iskelet kuruldu" + tag, !!rig.sync && rig.targets.every((m) => m.isSkinnedMesh && m.userData.role === "BUILDER"));
  if (!rig.sync) continue;
  let sum = 0;
  for (const m of rig.targets) { const w = m.geometry.attributes.skinWeight; for (let i = 0; i < w.count; i++) sum = Math.max(sum, Math.abs(w.getX(i) + w.getY(i) + w.getZ(i) + w.getW(i) - 1) || 0); }
  chk("R1 agirlik toplami 1" + tag, sum < 1e-5, "sapma=" + sum.toExponential(1));
  for (const b of rig.targets[0].skeleton.bones) b.quaternion.identity();
  const rest = points(rig); let drift = 0, i = 0;
  for (const m of rig.targets) { const p = m.geometry.attributes.position; for (let k = 0; k < p.count; k++, i++) drift = Math.max(drift, Math.hypot(rest[i].x - p.getX(k), rest[i].y - p.getY(k), rest[i].z - p.getZ(k))); }
  chk("R2 dinlenme sapmasi < 1 mm" + tag, drift < 0.001, drift.toExponential(1));

  const hipY = () => rig.targets[0].skeleton.bones[0].position.y, standHip = hipY();
  go(rig, "IN_PROGRESS");
  let walkedSeated = false, floor = 9, contact = [9, 9];
  while (A.walking(rig.mover)) {
    frame(rig);
    if (!A.walking(rig.mover)) break;
    if (hipY() < standHip - 0.04) walkedSeated = true;
    const y = low(points(rig)); floor = Math.min(floor, y);
    const half = Math.floor(rig.mover.walked * 9 / Math.PI) % 2; contact[half] = Math.min(contact[half], y);
  }
  chk("R6a yururken oturmus degil" + tag, !walkedSeated);
  chk("R5 ayak zemine girmez, temas var" + tag, floor > -0.03 && Math.max(...contact) < 0.06, `min=${floor.toFixed(3)} temas=${contact.map((c) => c.toFixed(3))}`);
  for (let k = 0; k < 12; k++) frame(rig);
  const at = [rig.mover.x, rig.mover.z], seat = A.seatOf(slot);
  chk("oturma yeri sandalye" + tag, Math.hypot(at[0] - seat.x, at[1] - seat.z) < 1e-6);
  let p = points(rig);
  const feet = Math.min(low(part(p, "footL")), low(part(p, "footR"))), hips = hipY();
  chk("R3 ayak zeminde, kalca sandalyede" + tag, Math.abs(feet) < 0.03 && hips - A.SEAT_Y > -0.02 && hips - A.SEAT_Y < 0.12, `ayak=${feet.toFixed(3)} kalca=${hips.toFixed(3)}`);
  let hand = 0;
  for (const clock of [0, 0.1, 0.2, 0.3]) {
    frame(rig, 0, clock); p = points(rig);
    for (const name of ["handL", "handR"]) hand = Math.max(hand, Math.abs(mean(part(p, name), "y") - 0.79), Math.abs(mean(part(p, name), "z") - 0.52));
  }
  chk("R4 el klavyede (< 6 cm)" + tag, hand < 0.06, "sapma=" + hand.toFixed(3));

  go(rig, "DONE");
  let slid = false;
  for (let k = 0; k < 60; k++) {
    frame(rig);
    if (hipY() < standHip - 0.04 && Math.hypot(rig.mover.x - seat.x, rig.mover.z - seat.z) > 1e-6) slid = true;
  }
  chk("R6b kalkmadan yer degismez" + tag, !slid && !A.walking(rig.mover) && Math.abs(hipY() - standHip) < 1e-6);
}

for (const [name, options] of [["cok kisa", { height: 0.9 }], ["bozuk kose", { broken: true }], ["cok kose", { padding: L.MAX_VERTICES }], ["el omuzda", { armless: true }], ["konumsuz mesh", { unplaced: true }], ["baglama hatasi", {}]]) {
  const bind = THREE.SkinnedMesh.prototype.bind, warn = console.warn;
  if (name === "baglama hatasi") { THREE.SkinnedMesh.prototype.bind = () => { throw new Error("test"); }; console.warn = () => {}; }
  const rig = make("BUILDER", options), t = L.liveTarget(rig, "IN_PROGRESS", slot);
  chk("R7 rijit davranis: " + name, !rig.sync && t.pose === "stand" && rig.group.children.includes(rig.avatar) && rig.targets.length > 0 && rig.targets.every((m) => !m.isSkinnedMesh));
  THREE.SkinnedMesh.prototype.bind = bind; console.warn = warn;
}
{
  const rig = make(), box = new THREE.Vector3(slot[0] + 1.2, 1.1, slot[1] - 0.6);
  rig.group.updateMatrixWorld(true);
  const ray = new THREE.Raycaster(box.clone().add(new THREE.Vector3(0, 0, 5)), new THREE.Vector3(0, 0, -1));
  const live = rig.targets.every((m) => { let n = m; while (n.parent) n = n.parent; return n.isScene; });
  chk("R7 tiklama hedefi sahnede ve isabet ediyor", live && ray.intersectObjects(rig.targets, false)[0]?.object.userData.role === "BUILDER");
}
{
  const rig = make(); rig.seatShift = 0.2;
  const sit = L.liveTarget(rig, "IN_PROGRESS", slot), done = L.liveTarget(rig, "DONE", slot);
  chk("GLB sandalye kaymasi yalniz oturma hedefinde", Math.abs(sit.z - (A.seatOf(slot).z - 0.2)) < 1e-9 && done.z === A.seatOf(slot).z);
}
for (const role of ["ARCHITECT", "VERIFIER", "COMMITTER", "SYSTEM"]) {
  const rig = make(role), t = L.liveTarget(rig, "IN_PROGRESS", slot);
  chk("R8 degismedi: " + role, !rig.sync && t.pose === "stand" && Math.abs(t.x - slot[0]) > 0.8);
}
console.log(`${pass} OK / ${fail} FAIL`);
process.exit(fail ? 1 : 0);
