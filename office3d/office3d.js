/* D-124 OFFICE_3D_V2 — salt-okur tarayici sahnesi (D-123 v1 uzerine).
   Veri kaynagi YALNIZ D-122 bridge (http://127.0.0.1:8765). Yalniz GET; journal'a YAZMAZ.
   v2: ayak-orijinli rig + pose makinesi + walk (office3d_anim.js), mobilya/props (office3d_assets.js). */

import * as THREE from "three";
import * as A from "./office3d_anim.js";
import * as S from "./office3d_assets.js";
import { loadLayout, liveTarget, updateAppearance } from "./office3d_layout.js";

const BRIDGE = "http://127.0.0.1:8765";
const POLL_MS = 2000;
const ROLES = ["ARCHITECT", "BUILDER", "VERIFIER", "COMMITTER", "SYSTEM"];
const STATES = A.STATES;
const ROLE_COLOR = { ARCHITECT: 0x8b5cf6, BUILDER: 0x3b82f6, VERIFIER: 0x22c55e, COMMITTER: 0xf97316, SYSTEM: 0x94a3b8 };
const STATUS_COLOR = { SCHEDULED: 0xcbd5e1, WAITING_DECISION: 0xf5c518, ON_HOLD: 0xfb923c, DONE: 0x3b82f6 };
export const SLOTS = [[-6.4, 3.4], [0, 3.4], [6.4, 3.4], [-3.2, -3.4], [3.2, -3.4]];

const canvas = document.getElementById("scene");
const elConn = document.getElementById("conn");
const elCard = document.getElementById("card");
const elBottom = document.getElementById("bottom");
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

/* ---------- renderer / sahne ---------- */
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;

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
    if (rig.avatar) {
      rig.avatar.rotation.x = rig.torso.rotation.x;
      rig.avatar.rotation.z = rig.torso.rotation.z;
    }
  }
}

/* ---------- veri katmani (yalniz GET) ---------- */
export const lastByRole = {};
let boardData = { columns: [], rows: [] };

async function getJSON(path) {
  const res = await fetch(BRIDGE + path, { cache: "no-store", signal: AbortSignal.timeout(1800) });
  if (!res.ok) throw new Error("HTTP " + res.status);
  return res.json();
}

function setOnline(on) {
  elConn.className = on ? "on" : "off";
  elConn.textContent = on ? "BRIDGE ONLINE" : "BRIDGE OFFLINE";
}

/* D-117 semasi: `status` = OK/RED/BLOCKED (kayit durumu), `action` = "TRANSITION:<STATE>".
   Is akisi durumu YALNIZ action'dan okunur; status alani state DEGILDIR. */
const TRANS = "TRANSITION:";
function stateOf(ev) {
  if (!ev) return "SCHEDULED";
  const a = String(ev.action ?? "");
  if (a.startsWith(TRANS)) {
    const s = a.slice(TRANS.length);
    if (STATES.includes(s) && ev.status === "OK") return s;
  }
  return null;                                    // gecis degil -> onceki durum korunur
}

export function applyEvents(events) {
  if (!Array.isArray(events)) return;
  for (const e of events) {
    if (!e || e.action === "PARSE_ERROR" || !ROLES.includes(e.role)) continue;
    lastByRole[e.role] = e;                      // dizi sirali: son olay kazanir (v1 ile ayni)
  }
  for (const role of ROLES) {
    const next = stateOf(lastByRole[role]);
    if (next) applyStatus(chars[role], next);
  }
}

/* alt kanban seridi: /board STATE kolonu domaini, sabit sira + sayac */
function renderKanban() {
  const rows = Array.isArray(boardData.rows) ? boardData.rows : [];
  const byState = Object.fromEntries(STATES.map((s) => [s, []]));
  for (const r of rows) if (byState[r[0]]) byState[r[0]].push(r[1]);
  elBottom.innerHTML = STATES.map((s) =>
    `<div class="col"><h2>${s}</h2><div class="n">${byState[s].length}</div>` +
    `<div class="ids">${byState[s].length ? "" : "—"}</div></div>`).join("");
  elBottom.querySelectorAll(".ids").forEach((column, i) => {
    for (const id of byState[STATES[i]]) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = id;
      button.addEventListener("click", () => {
        const row = rows.find((item) => item[1] === id);
        document.dispatchEvent(new CustomEvent("office-task", { detail: row }));
        poll();
      });
      column.append(button);
    }
  });
}

export async function poll() {
  try {
    const [events, board] = await Promise.all([getJSON("/events"), getJSON("/board")]);
    applyEvents(events);
    boardData = board;
    renderKanban();
    if (elCard.style.display === "block") renderCard(elCard.dataset.role);
    setOnline(true);
  } catch {
    setOnline(false);                            // kopma: HUD kirmizi, sahne korunur, crash YOK
  }
}
poll();
setInterval(poll, POLL_MS);

// Loading local models must never block the live board or the render loop.
export const layoutReady = loadLayout(scene, furniture, chars, SLOTS).catch((error) => {
  console.warn("Yerel yerleşim yüklenemedi, standart sahne etkin", error);
  return null;
});

/* ---------- orbit kamera (drag + wheel) ---------- */
let dragging = false, lastX = 0, lastY = 0;
canvas.addEventListener("pointerdown", (e) => {
  dragging = true; lastX = e.clientX; lastY = e.clientY;
  canvas.setPointerCapture?.(e.pointerId);
});
canvas.addEventListener("pointerup", (e) => {
  dragging = false;
  canvas.releasePointerCapture?.(e.pointerId);
});
canvas.addEventListener("pointermove", (e) => {
  if (dragging) {
    orbit.theta -= (e.clientX - lastX) * 0.006;
    orbit.phi = clamp(orbit.phi - (e.clientY - lastY) * 0.005, 0.18, 1.32);
    lastX = e.clientX; lastY = e.clientY;
    elCard.style.display = "none";
  } else {
    hover(e);
  }
});
canvas.addEventListener("wheel", (e) => {
  e.preventDefault();
  orbit.radius = clamp(orbit.radius + e.deltaY * 0.02, 8, 44);
}, { passive: false });

function updateCamera() {
  const { theta, phi, radius, target } = orbit;
  camera.position.set(
    target.x + radius * Math.sin(phi) * Math.sin(theta),
    target.y + radius * Math.cos(phi),
    target.z + radius * Math.sin(phi) * Math.cos(theta));
  camera.lookAt(target);
}

/* ---------- hover raycast -> bilgi karti ---------- */
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();

function hover(e) {
  pointer.x = (e.clientX / innerWidth) * 2 - 1;
  pointer.y = -(e.clientY / innerHeight) * 2 + 1;
  raycaster.setFromCamera(pointer, camera);
  const targets = ROLES.flatMap((r) => chars[r].targets ?? [chars[r].body, chars[r].head]);
  const hit = raycaster.intersectObjects(targets, false)[0];
  if (!hit) { elCard.style.display = "none"; return; }
  const role = hit.object.userData.role;
  elCard.dataset.role = role;
  elCard.style.display = "block";
  elCard.style.left = Math.min(e.clientX + 16, innerWidth - 240) + "px";
  elCard.style.top = Math.min(e.clientY + 16, innerHeight - 185) + "px";
  renderCard(role);
}

function renderCard(role) {
  const ev = lastByRole[role];
  // An audit event can reference a different task than the role's last transition.
  const rows = Array.isArray(boardData.rows) ? boardData.rows : [];
  const task = ev && rows.find((row) => row[1] === ev.task_id);
  elCard.innerHTML = ev
    ? `<b>${esc(role)}</b><br>task: ${esc(ev.task_id)}<br>karar: ${esc(ev.decision_id)}` +
      `<br>durum: ${esc(task?.[0] ?? stateOf(ev) ?? "—")}<br>kayıt: ${esc(ev.status)}<br>olay: ${esc(ev.action)}<br>ts: ${esc(ev.ts)}`
    : `<b>${esc(role)}</b><br>olay yok · SCHEDULED`;
}

/* ---------- dongu ---------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.1);     // sekme arka plandan donunce sicrama yok
  tick(dt, clock.elapsedTime);
  updateCamera();
  renderer.render(scene, camera);
}
animate();

addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

/* [CAPABILITY_GAP: poll_not_push] 2sn polling; SSE/WebSocket yok
   [CAPABILITY_GAP: gpu_browser_bagimli] WebGL + tarayici gerekir; harness stub THREE ile mantik dogrular
   [CAPABILITY_GAP: tek_viewer] ayni anda tek sahne; coklu pencere yok
   [CAPABILITY_GAP: bacak_dongusu_yok] walk = glide + sway (office3d_anim.js); bacakli cycle v3 adayi */
