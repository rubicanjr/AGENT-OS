/* D-213 · Klasik ve İzometrik aynı Bridge anlık görüntüsünü ve çizim döngüsünü kullanır. */

import * as THREE from "three";
import * as A from "./office3d_anim.js";
import * as S from "./office3d_assets.js";
import { loadLayout, liveTarget, updateAppearance } from "./office3d_layout.js";

import { ROLES, startPolling, renderBoard, roleMenu, roleTask, viewSwitcher,
         setupControls, viewButtons } from "./office3d_tasks.js";

function emit(name, detail) {
  document.dispatchEvent(new CustomEvent(name, { detail }));
}
const ROLE_COLOR = { ARCHITECT: 0x8b5cf6, BUILDER: 0x3b82f6, VERIFIER: 0x22c55e, COMMITTER: 0xf97316, SYSTEM: 0x94a3b8 };
const STATUS_COLOR = { SCHEDULED: 0xcbd5e1, WAITING_DECISION: 0xf5c518, ON_HOLD: 0xfb923c, DONE: 0x3b82f6 };
export const SLOTS = [[-6.4, 3.4], [0, 3.4], [6.4, 3.4], [-3.2, -3.4], [3.2, -3.4]];

const canvas = document.getElementById("scene");
const elConn = document.getElementById("conn");
const elCard = document.getElementById("card");
const elBottom = document.getElementById("bottom");
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

function createRenderer() {
  try {
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.setSize(innerWidth, innerHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    return renderer;
  } catch {
    document.getElementById("notice").textContent = "3D için WebGL 2 gerekli";
    document.getElementById("iso").disabled = true;
  }
}
const renderer = createRenderer();

export const scene = new THREE.Scene();
scene.background = new THREE.Color(0xf4f6fb);
scene.fog = new THREE.Fog(0xf4f6fb, 36, 64);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 200);
const orbit = { theta: Math.PI * 0.22, phi: Math.PI * 0.33, radius: 22, target: new THREE.Vector3(0, 0.9, 0) };

scene.add(new THREE.HemisphereLight(0xffffff, 0xdbe3ef, 1.15));
const key = new THREE.DirectionalLight(0xffffff, 1.5);
key.position.set(9, 16, 8);
key.castShadow = true;
key.shadow.mapSize.set(1024, 1024);
Object.assign(key.shadow.camera, { left: -22, right: 22, top: 22, bottom: -22 });
key.shadow.camera.updateProjectionMatrix();
scene.add(key);
const fill = new THREE.DirectionalLight(0xffffff, 0.35);
fill.position.set(-8, 9, -10);
scene.add(fill);

/* ---------- zemin + grid + mavi cerceve ---------- */
const floor = new THREE.Mesh(new THREE.PlaneGeometry(46, 34),
  new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.95, metalness: 0 }));
floor.rotation.x = -Math.PI / 2;
floor.receiveShadow = true;
scene.add(floor);

const grid = new THREE.GridHelper(46, 23, 0xc9d5e6, 0xe4ebf5);
grid.position.y = 0.01;
scene.add(grid);

const frame = new THREE.LineSegments(
  new THREE.EdgesGeometry(new THREE.BoxGeometry(30, 0.02, 20)),
  new THREE.LineBasicMaterial({ color: 0x3b82f6 }));
frame.position.y = 0.02;
scene.add(frame);

/* ---------- mobilya: 5 masa + 5 sandalye, 3 bolme, props (2 bitki, tahta, yuvarlak masa, 2 tabure) ---------- */
export const furniture = { desks: [], chairs: [], partitions: [], props: [] };
SLOTS.forEach((slot) => {
  furniture.desks.push(S.makeDesk(scene, slot));
  furniture.chairs.push(S.makeChair(scene, slot));
});
furniture.partitions.push(
  S.makePartition(scene, -3.2, 3.4, 2.0, Math.PI / 2),      // arka sira masa arasi (sol)
  S.makePartition(scene, 3.2, 3.4, 2.0, Math.PI / 2),       // arka sira masa arasi (sag)
  S.makePartition(scene, 0, 4.6, 15.6, 0));                 // arka sira gerisi (monitor tarafi)
furniture.props.push(
  S.makePlant(scene, -13.6, 8.6), S.makePlant(scene, 13.6, 8.6),
  S.makeWhiteboard(scene, -12.8, -1.0, Math.PI / 2),
  S.makeRoundTable(scene, 11.0, -5.6),
  S.makeStool(scene, 10.1, -5.6), S.makeStool(scene, 11.9, -5.6));

/* ---------- karakterler: rig + mover (pose makinesi) ---------- */
export const chars = {};
ROLES.forEach((role, i) => {
  const rig = S.makeCharacter(scene, role, ROLE_COLOR[role]);
  rig.idx = i;
  rig.state = "SCHEDULED";
  rig.mover = A.makeMover(A.targetFor("SCHEDULED", i, SLOTS[i]));
  chars[role] = rig;
  paint(rig, "SCHEDULED");
  A.applyPose(rig, rig.mover, "SCHEDULED", 0, i);
});

/* durum -> renk/opaklik (gorunum) */
function paint(rig, state) {
  const faded = state === "SCHEDULED";
  rig.body.material.color.setHex(STATUS_COLOR[state] ?? ROLE_COLOR[rig.role]);
  rig.body.material.opacity = rig.head.material.opacity = rig.legMat.opacity = faded ? 0.45 : 1;
  updateAppearance(rig);
}

/* durum degisimi -> hedef degisir -> yurume baslar */
function applyStatus(rig, state) {
  if (rig.state === state) return;
  rig.state = state;
  paint(rig, state);
  A.setTarget(rig.mover, liveTarget(rig, state, SLOTS[rig.idx]), ((g) => ({ g, blocked: A.rectBlocked(A.deskRects(SLOTS).concat([{ x: -3.2, z: 3.4, w: 0.06, d: 2.0 }, { x: 3.2, z: 3.4, w: 0.06, d: 2.0 }, { x: 0, z: 4.6, w: 15.6, d: 0.06 }]), g, 0) }))({ cols: 115, rows: 85, cell: 0.4, x0: -23, z0: -17 }));   // D-173 nav: izgara + engel burada uretilir (mover saf)
}

/* tek tick: deterministik pozisyon (dt) + gorunum (clock). Harness bunu dogrudan cagirir. */
export function tick(dt, clock = 0) {
  for (const role of ROLES) {
    const rig = chars[role];
    A.step(rig.mover, dt);
    A.applyPose(rig, rig.mover, rig.state, clock, rig.idx);
    if (rig.sync) rig.sync();
    else if (rig.avatar) {
      rig.avatar.rotation.x = rig.torso.rotation.x;
      rig.avatar.rotation.z = rig.torso.rotation.z;
    }
  }
}

const STATES = A.STATES;
const TRANS = "TRANSITION:";
const choices = document.getElementById("choices");
let board = { rows: [], valid: [], transitions: new Map(), conflicts: new Set() };
let selected, menuRole, iso, drag;
let stale = true;

function choose(row) {
  menuRole = null;
  choices.replaceChildren();
  if (!stale && row && board.valid.includes(row)) emit("office-task", row);
}

function refresh() {
  for (const role of ROLES) {
    const { row } = roleTask(board, role, selected);
    const ev = row && board.transitions.get(row[1]);
    const bound = ev && ev.status === "OK" && STATES.includes(row[0]) && ev.action === TRANS + row[0];
    const rig = chars[role];
    applyStatus(rig, bound ? row[0] : "SCHEDULED");
    if (rig.statusRing) rig.statusRing.visible = !!bound;
  }
  iso?.update(board, selected);
  renderBoard(elBottom, board, selected, choose, stale);
  if (menuRole) {
    const options = board.valid.filter(row => row[3] === menuRole);
    if (!options.length) menuRole = null;
    roleMenu(choices, options, choose);
  }
  if (elCard.style.display === "block") renderCard(elCard.dataset.role);
}
document.addEventListener("office-selection", event => {
  selected = event.detail;
  menuRole = null;
  choices.replaceChildren();
  refresh();
});

let signature;
startPolling(next => {
  const status = next.malformed ? " · bozuk olay " + next.malformed : "";
  elConn.className = "on";
  elConn.textContent = "BRIDGE ONLINE" + status;
  const version = JSON.stringify([next.rows, [...next.conflicts]]);
  if (!stale && signature === version) return;
  signature = version;
  stale = false;
  const transfer = selected && next.valid.find(row => row[1] === selected[1] && row[3] !== selected[3]);
  board = next;
  emit("office-board", next);
  if (transfer) menuRole = transfer[3];
  refresh();
}, () => {
  elConn.className = "off";
  elConn.textContent = "BRIDGE OFFLINE · Güncel değil";
  stale = true;
  emit("office-board", null);
  choose(null);
  refresh();
});

export const layoutReady = loadLayout(scene, furniture, chars, SLOTS).then(layout => {
  refresh();
  return layout;
}).catch(error => {
  console.warn("Yerel yerleşim yüklenemedi, standart sahne etkin", error);
  return null;
});

const switcher = viewSwitcher({
  load: async () => (await import("./office3d_isometric.js")).createIsometric(),
  invalidate() {
    emit("office-view");
    choose(null);
    elCard.style.display = "none";
    drag = null;
  },
  notice(message) { document.getElementById("notice").textContent = message; },
  reset() {
    iso = null;
    viewButtons(false);
  },
  show(candidate) {
    candidate.update(board, selected);
    candidate.draw(renderer);
    iso = candidate;
    viewButtons(true);
  }
});
setupControls(switcher, () => iso);

const raycaster = new THREE.Raycaster();
function hit(e) {
  const pointer = new THREE.Vector2(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2);
  if (iso) return iso.hit(pointer);
  raycaster.setFromCamera(pointer, camera);
  const targets = ROLES.flatMap(r => chars[r].targets ?? [chars[r].body, chars[r].head]);
  const actor = raycaster.intersectObjects(targets, false)[0];
  if (!actor) return;
  const obstacles = scene.children.filter(item => item.visible && item.userData.kind !== "character");
  const blocked = raycaster.intersectObjects(obstacles, true).some(({ object, distance }) =>
    distance < actor.distance && object.isMesh && object.visible && object.material.depthWrite);
  if (!blocked) return actor.object.userData.role;
}

function renderCard(role) {
  const { row, choices } = roleTask(board, role, selected);
  const file = iso?.actors.find(actor => actor.role === role)?.file;
  const ambiguous = board.rows.some(item => item[3] === role && board.conflicts.has(item[1]));
  const details = row ? row.slice(0, 3).join(" · ") :
    !choices.length && ambiguous ? "Görev doğrulanamadı" : choices.length + " görev";
  elCard.textContent = [role, file, details, stale && "Güncel değil"].filter(Boolean).join("\n");
}

canvas.addEventListener("pointerdown", e => {
  drag = { x: e.clientX, y: e.clientY, startX: e.clientX, startY: e.clientY };
  canvas.setPointerCapture(e.pointerId);
});
canvas.addEventListener("lostpointercapture", () => { drag = null; });
canvas.addEventListener("pointerup", e => {
  const click = drag && Math.hypot(e.clientX - drag.startX, e.clientY - drag.startY) < 4;
  drag = null;
  if (!click || stale) return;
  const role = hit(e);
  const options = board.valid.filter(row => row[3] === role);
  if (options.length === 1) return choose(options[0]);
  menuRole = options.length ? role : null;
  roleMenu(choices, options, choose);
});
canvas.addEventListener("pointermove", e => {
  elCard.style.display = "none";
  if (drag) {
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (iso) iso.move(dx, dy);
    else {
      orbit.theta -= dx * .006;
      orbit.phi = clamp(orbit.phi - dy * .005, .18, 1.32);
    }
    drag.x = e.clientX;
    drag.y = e.clientY;
    return;
  }
  const role = hit(e);
  canvas.style.cursor = role ? "pointer" : "grab";
  if (!role) return;
  elCard.dataset.role = role;
  elCard.style.display = "block";
  elCard.style.left = Math.min(e.clientX + 16, innerWidth - 310) + "px";
  elCard.style.top = Math.min(e.clientY + 16, innerHeight - 185) + "px";
  renderCard(role);
});
canvas.addEventListener("pointerleave", () => { elCard.style.display = "none"; });
canvas.addEventListener("wheel", e => {
  e.preventDefault();
  if (iso) iso.move(0, 0, e.deltaY);
  else orbit.radius = clamp(orbit.radius + e.deltaY * .02, 8, 44);
}, { passive: false });

const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), .1);
  if (iso) {
    try {
      iso.draw(renderer);
      return;
    } catch {
      switcher.classic("Çizim hatası · Klasik görünüm etkin");
    }
  }
  tick(dt, clock.elapsedTime);
  camera.position.setFromSphericalCoords(orbit.radius, orbit.phi, orbit.theta).add(orbit.target);
  camera.lookAt(orbit.target);
  renderer.render(scene, camera);
}
if (renderer) animate();

addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer?.setSize(innerWidth, innerHeight);
  iso?.move(0, 0);
});
