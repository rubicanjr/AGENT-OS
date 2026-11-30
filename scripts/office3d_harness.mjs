/* D-134 harness — A1..A12 (rig/pose/asset/konsol) + H13..H16 (hata ayrimi).
   Gercek office3d_anim.js / office3d_assets.js / office3d_console.js; THREE stub + DOM stub. Tarayici YOK.
   Kosum: node --import ./scripts/_three_register.mjs scripts/office3d_harness.mjs */
let pass = 0, fail = 0;
const chk = (name, ok, detail = "") => { ok ? pass++ : fail++; console.log((ok ? "[OK]  " : "[FAIL] ") + name + (detail ? "  " + detail : "")); };

/* ---------- DOM stub ---------- */
const el = (tag) => ({
  tag, style: {}, dataset: {}, className: "", textContent: "", innerHTML: "", id: "", type: "", value: "", size: 0, placeholder: "",
  children: [], disabled: false, title: "",
  append(...n) { this.children.push(...n); }, addEventListener() {},
  querySelector() { return { disabled: false, title: "" }; }, classList: { add() {}, remove() {} },
  getContext() { return { fillRect() {}, strokeRect() {}, beginPath() {}, moveTo() {}, lineTo() {}, stroke() {}, fill() {}, arc() {}, closePath() {}, fillText() {} }; },
  set width(v) {}, get width() { return 0; }, set height(v) {}, get height() { return 0; }
});
globalThis.document = { createElement: el, head: el("head"), body: el("body"), getElementById: () => el("div") };
globalThis.AbortSignal = { timeout: () => ({}) };
globalThis.setInterval = () => 0;
globalThis.fetch = async () => { throw new Error("offline"); };

const THREE = await import("three");
const A = await import("../office3d/office3d_anim.js");
const S = await import("../office3d/office3d_assets.js");
const scene = new THREE.Scene();

/* ---------- A1..A3: pose makinesi (saf) ---------- */
const mkRig = () => {
  const rot = () => ({ x: 0, y: 0, z: 0 });
  return { group: { position: new THREE.V3(), rotation: new THREE.V3() }, hips: { position: new THREE.V3() },
           torso: { position: new THREE.V3(), rotation: rot() }, torsoBaseY: 0,
           thighL: { rotation: rot() }, thighR: { rotation: rot() }, kneeL: { rotation: rot() }, kneeR: { rotation: rot() },
           balloon: { visible: false } };
};
const SLOTS = [[-6.4, 3.4], [0, 3.4], [6.4, 3.4], [-3.2, -3.4], [3.2, -3.4]];
const ROLES = ["ARCHITECT", "BUILDER", "VERIFIER", "COMMITTER", "SYSTEM"];
const states = A.STATES;

for (let i = 0; i < 5; i++) {
  const rig = mkRig();
  A.applyPose(rig, A.makeMover(A.targetFor("SCHEDULED", i, SLOTS[i])), "SCHEDULED", 0, i);
  chk(`A1 stand rol=${ROLES[i]} group.y==0`, rig.group.position.y === 0, "y=" + rig.group.position.y);
}
for (let i = 0; i < 5; i++) {
  const rig = mkRig();
  A.applyPose(rig, A.makeMover(A.targetFor("IN_PROGRESS", i, SLOTS[i])), "IN_PROGRESS", 0, i);
  const y = A.hipWorldY(rig);
  chk(`A2 sit rol=${ROLES[i]} kalca y==0.45`, Math.abs(y - 0.45) < 1e-9, "y=" + y);
}
let bad = 0;
for (const st of states) for (let i = 0; i < 5; i++) {
  const t = A.targetFor(st, i, SLOTS[i]);
  if (!Number.isFinite(t.x) || !Number.isFinite(t.z) || !["stand", "sit", "lean"].includes(t.pose)) bad++;
  const rig = mkRig();
  A.applyPose(rig, A.makeMover(t), st, 0, i);
  if (rig.group.position.y !== 0) bad++;
}
chk("A3 5 durum x 5 slot hedef/poz gecerli", bad === 0, "ihlal=" + bad);

/* ---------- A4..A6: mobilya sayilari ---------- */
for (const slot of SLOTS) { S.makeDesk(scene, slot); S.makeChair(scene, slot); }
const count = (p) => scene.children.filter((c) => String(c.userData.kind || "").startsWith(p)).length;
chk("A4 masa==5", count("desk") === 5, "n=" + count("desk"));
chk("A4b sandalye==5", count("chair") === 5, "n=" + count("chair"));
S.makePartition(scene, -3.2, 3.4, 2.0, Math.PI / 2);
S.makePartition(scene, 3.2, 3.4, 2.0, Math.PI / 2);
S.makePartition(scene, 0, 4.6, 15.6, 0);
chk("A5 bolme==3", count("partition") === 3, "n=" + count("partition"));
S.makePlant(scene, -13.6, 8.6); S.makePlant(scene, 13.6, 8.6);
S.makeWhiteboard(scene, -12.8, -1.0, Math.PI / 2); S.makeRoundTable(scene, 11.0, -5.6);
S.makeStool(scene, 10.1, -5.6); S.makeStool(scene, 11.9, -5.6);
chk("A6 prop==6", count("prop:") === 6, "n=" + count("prop:"));

/* ---------- A7..A10: walk yakinsama + determinizm ---------- */
const w = A.makeMover({ x: 0, z: 0, pose: "stand", face: 0 });
A.setTarget(w, { x: 5, z: 3, pose: "stand", face: 0 });
let ticks = 0;
while (A.walking(w) && ticks < 60) { A.step(w, 0.05); ticks++; }
chk("A7 24. tick'te yakinsar (<=30)", ticks <= 30 && w.x === 5 && w.z === 3, "ticks=" + ticks);
const mk = () => { const m = A.makeMover({ x: 0, z: 0, pose: "stand", face: 0 }); A.setTarget(m, { x: 3, z: -2, pose: "stand", face: 0 }); for (let i = 0; i < 9; i++) A.step(m, 0.05); return m; };
const a1 = mk(), a2 = mk();
chk("A8 ayni girdi -> ayni pozisyon", a1.x === a2.x && a1.z === a2.z, a1.x + "," + a1.z);
chk("A8b ayni hedef -> setTarget no-op", A.setTarget(a1, { x: 3, z: -2, pose: "stand", face: 0 }) === false);
chk("A9 SCHEDULED hedef giris hatti", A.targetFor("SCHEDULED", 0, SLOTS[0]).z === A.ENTRY_Z);
chk("A9b ON_HOLD lean pozu", A.targetFor("ON_HOLD", 0, SLOTS[0]).pose === "lean");
chk("A10 WAITING_DECISION merkez yaricapi", (() => { const t = A.targetFor("WAITING_DECISION", 0, SLOTS[0]); return Math.abs(Math.hypot(t.x, t.z) - A.CENTER_R) < 1e-3; })());
chk("A10b seatOf masanin arkasi", A.seatOf([0, 0]).z === -A.SEAT_BACK);

/* ---------- A11..A12 + H13..H16: konsol ---------- */
const C = await import("../office3d/office3d_console.js");
const res = (status, body) => ({ status, json: async () => body });
const KINDS = ["status", "health", "emit", "verify", "dispatch", "gate", "commit", "audit", "chat"].map((k) => ({ kind: k, label: k, needs: [], argv: k }));

C.ui.tk.value = "tok";
globalThis.fetch = async () => res(401, { error: "unauthorized" });
await C.connect();                                  // token oturum bellegine girer; 401 -> OFFLINE
chk("A11 /intents 401 -> KONSOL OFFLINE", C.badge.online === false && (await C.checkIntents()) === null, "online=" + C.badge.online);

globalThis.fetch = async () => res(200, { kinds: KINDS });
const got = await C.checkIntents();
chk("A12 /intents 200 -> ONLINE + 9 kind", !!got && C.badge.online === true && got.kinds.length === 9, "n=" + (got ? got.kinds.length : 0));

globalThis.fetch = async () => res(401, { error: "unauthorized" });
await C.connect();
chk("H13 401 -> TOKEN GECERSIZ mesaji", /TOKEN GECERSIZ/.test(C.ui.out.textContent) && /--show-token/.test(C.ui.out.textContent), C.ui.out.textContent.slice(0, 60));
chk("H13b 401 -> rozet OFFLINE", C.badge.online === false);

globalThis.fetch = async () => { throw new Error("net"); };
await C.connect();
chk("H14 network fail -> KONSOL OFFLINE", /KONSOL OFFLINE/.test(C.ui.out.textContent) && C.badge.online === false, C.ui.out.textContent.slice(0, 60));

globalThis.fetch = async () => res(200, { kinds: KINDS });
await C.connect();
chk("H15 200 -> rozet ONLINE", C.badge.online === true && /9 niyet/.test(C.ui.out.textContent), C.ui.out.textContent.slice(0, 40));

globalThis.fetch = async () => res(403, { error: "origin_denied" });
await C.connect();
chk("H16 403 -> ORIGIN REDDEDILDI", /ORIGIN REDDEDILDI/.test(C.ui.out.textContent) && C.badge.online === false, C.ui.out.textContent.slice(0, 40));

C.ui.tk.value = "";
await C.connect();
chk("H17 token bos -> rozet OFFLINE", C.badge.online === false && /token gerekli/.test(C.ui.warn.textContent), C.ui.warn.textContent);

console.log(`\n[SUMMARY] pass=${pass} fail=${fail} total=${pass + fail}`);
process.exit(fail === 0 && pass >= 23 ? 0 : 1);
