/* D-134 harness — A1..A12 (rig/pose/asset/konsol) + H13..H16 (hata ayrimi).
   Gercek office3d_anim.js / office3d_assets.js / office3d_console.js; THREE stub + DOM stub. Tarayici YOK.
   Kosum: node --import ./scripts/_three_register.mjs scripts/office3d_harness.mjs */
let pass = 0, fail = 0;
const chk = (name, ok, detail = "") => { ok ? pass++ : fail++; console.log((ok ? "[OK]  " : "[FAIL] ") + name + (detail ? "  " + detail : "")); };

/* ---------- DOM stub ---------- */
const el = (tag) => ({
  tag, style: {}, dataset: {}, className: "", textContent: "", innerHTML: "", id: "", type: "", value: "", size: 0, placeholder: "",
  children: [], disabled: false, title: "",
  listeners: {}, append(...n) { this.children.push(...n); },
  addEventListener(name, handler) { this.listeners[name] = handler; },
  remove() { this.removed = true; },
  querySelector() { return this.children.findLast((b) => b.dataset.kind === "commit"); },
  classList: { add() {}, remove() {} },
  getContext() { return { fillRect() {}, strokeRect() {}, beginPath() {}, moveTo() {}, lineTo() {}, stroke() {}, fill() {}, arc() {}, closePath() {}, fillText() {} }; },
  set width(v) {}, get width() { return 0; }, set height(v) {}, get height() { return 0; }
});
globalThis.document = { ...el("doc"), createElement: el, head: el("head"), body: el("body"), getElementById: () => el("div") };
globalThis.AbortSignal = { timeout: () => ({}) };
const intervals = new Map();
globalThis.setInterval = fn => intervals.set(fn.name, fn);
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
const res = (status, body) => ({ status, json: async () => body });
const KINDS = ["status", "health", "emit", "verify", "dispatch", "gate", "commit", "audit", "chat"].map((k) => ({ kind: k, label: k, needs: [], argv: k }));

const board = [["IN_PROGRESS", "A", "D-208", "BUILDER"], ["ON_HOLD", "B", "D-205", "SYSTEM"]];
globalThis.location = { hash: "#pair=fixture", pathname: "/" };
globalThis.history = { replaceState(_state, _title, path) { if (path === "/") location.hash = ""; } };
let exchanged = false, authenticated = false;
globalThis.fetch = async (url, init) => {
  if (url.endsWith("/pair")) {
    exchanged = !location.hash && JSON.parse(init.body).ticket === "fixture" && init.cache === "no-store";
    return res(200, { session: "mock" });
  }
  if (url.endsWith("/intents")) {
    authenticated = init.headers["X-Office-Session"] === "mock" && !init.headers["X-Office-Token"];
    return res(200, { kinds: KINDS });
  }
  return res(200, { rows: board, events: [], waiting: [] });
};
const tick = () => new Promise((resolve) => setImmediate(resolve));
const C = await import("../office3d/office3d_console.js");
C.syncBoard({ valid: board, conflicts: new Set(), waiting: [] }); await tick();
chk("P1 cleaned before exchange, automatic session", exchanged && authenticated && C.badge.online && !C.ui.tk);
const online = globalThis.fetch;
globalThis.fetch = async () => res(401, { error: "unauthorized" });
await C.connect();
chk("A11 /intents 401 -> KONSOL OFFLINE", C.badge.online === false && (await C.checkIntents()) === null, "online=" + C.badge.online);

globalThis.fetch = online;
await C.pair("fixture");
const got = await C.checkIntents();
chk("A12 /intents 200 -> ONLINE + 9 kind", !!got && C.badge.online === true && got.kinds.length === 9, "n=" + (got ? got.kinds.length : 0));

globalThis.fetch = async () => res(401, { error: "unauthorized" });
await C.connect();
chk("H13 401 -> yeniden aç", /OFIS_AC/.test(C.ui.out.textContent));
chk("H13b 401 -> rozet OFFLINE", C.badge.online === false);

globalThis.fetch = async () => { throw new Error("net"); };
await C.pair("fixture");
chk("H14 network fail -> KONSOL OFFLINE", /KONSOL OFFLINE/.test(C.ui.out.textContent) && C.badge.online === false, C.ui.out.textContent.slice(0, 60));

globalThis.fetch = online;
await C.pair("fixture");
chk("H15 200 -> rozet ONLINE", C.badge.online === true && /9 niyet/.test(C.ui.out.textContent), C.ui.out.textContent.slice(0, 40));

globalThis.fetch = async () => res(403, { error: "origin_denied" });
await C.connect();
chk("H16 403 -> ORIGIN REDDEDILDI", /ORIGIN REDDEDILDI/.test(C.ui.out.textContent) && C.badge.online === false, C.ui.out.textContent.slice(0, 40));

await C.connect();
chk("H17 oturumsuz OFFLINE", !C.badge.online && /OFIS_AC/.test(C.ui.warn.textContent));

globalThis.fetch = online;
await C.pair("fixture");
C.ui.task.value = "A";
C.ui.task.listeners.change();
await tick();
chk("P2 task fills decision", C.ui.did.value === "D-208" && C.ui.eTask.value === "A");
document.listeners["office-task"]({ detail: board[1] });
chk("P3 board selection", C.ui.did.value === "D-205" && C.ui.eRole.value === "SYSTEM");
const requests = [];
globalThis.fetch = async (url, init) => {
  if (!url.endsWith("/intent")) return online(url, init);
  const body = JSON.parse(init.body);
  requests.push(body);
  if (["emit", "chat", "gate"].includes(body.kind) && !body.confirm) {
    return res(200, { needs_confirm: true, approval: "fixture", decision_id: body.decision_id });
  }
  return res(200, { kind: body.kind, exit: 0, tail: '{"allowed":true}' });
};
C.ui.did.value = "";
await C.run("health");
await C.run("status");
await C.run("emit");
chk("P4 two empty reads only", requests.map((r) => r.kind).join() === "health,status" && requests.every((r) => !r.decision_id));
C.ui.did.value = "invalid";
await C.run("status");
await C.run("emit");
chk("P5 invalid rejected", requests.length === 2);
globalThis.window = { confirm: () => false };
C.selectTask(board[0]);
await C.run("emit");
chk("P6 declined", requests.length === 3 && !requests.at(-1).confirm);
window.confirm = () => true;
await C.run("emit");
chk("P7 explicit confirmation", requests.at(-1).confirm && requests.at(-1).approval === "fixture");
const panel = document.body.children.find((node) => node.id === "chatPanel");
const [input, send] = panel.children[2].children;
for (const change of ["task", "decision", "operation"]) {
  C.selectTask(board[0]);
  await C.run("gate");
  const commit = C.ui.btns.querySelector();
  chk("P8 gate allows " + change, !commit.disabled);
  input.value = "D-208 gate";
  send.listeners.click();
  await tick();
  const card = panel.children[1].children.at(-1);
  if (change === "task") C.selectTask(board[1]);
  if (change === "decision") {
    C.ui.did.value = "D-209";
    C.ui.did.listeners.input();
  }
  if (change === "operation") input.listeners.input();
  const before = requests.length;
  card.children[1].children[0].listeners.click();
  await C.run("commit");
  chk("P9 stale approval " + change, card.removed && commit.disabled && requests.length === before);
}

const fetchIntent = globalThis.fetch;
let releaseGate;
globalThis.fetch = async (url, init) => {
  if (url.endsWith("/intent") && JSON.parse(init.body).confirm) {
    await new Promise((resolve) => { releaseGate = resolve; });
  }
  return fetchIntent(url, init);
};
C.selectTask(board[0]);
const lateGate = C.run("gate");
await tick();
C.selectTask(board[1]);
releaseGate();
await lateGate;
chk("P10 late gate cannot unlock new task", C.ui.btns.querySelector().disabled && C.ui.did.value === "D-205");

C.selectTask();
const pilotCard = {
  task_id: "D205-01", source_sha: "a".repeat(40), session_id: null,
  state: "ON_HOLD", verification: "api_unavailable", files: []
};
const sent = [];
globalThis.fetch = async (url, init) => {
  if (url.endsWith("/intent")) {
    const body = JSON.parse(init.body);
    sent.push(body);
    if (!body.confirm) return res(200, { needs_confirm: true, approval: "fixture" });
  }
  return res(200, { card: pilotCard });
};
C.ui.eTask.value = pilotCard.task_id;
await C.run("pilot");
chk("D209 one approved request", sent.length === 2 && sent[1].approval === "fixture"
    && sent[1].task_id === pilotCard.task_id && sent[1].decision_id === "D-209");
chk("D209 missing session visible", C.ui.pilot.textContent.includes("ON_HOLD")
    && C.ui.pilot.textContent.includes("api_unavailable") && !C.ui.pilot.textContent.includes("DONE"));
const pilotRow = ["WAITING_DECISION", pilotCard.task_id, "D-209", "VERIFIER"];
Object.assign(pilotCard, { state: pilotRow[0], session_id: "test-ui", verification: "verified",
  files: [{ path: "test.js", source_line: 27, doc_lines: [49, 50, 51, 52] }] });
C.selectTask(pilotRow);
await tick();
chk("D209 task evidence", ["test-ui", "test.js", "verified", "49, 50", "L27", pilotCard.source_sha]
    .every(x => C.ui.pilot.textContent.includes(x)));
C.selectTask(pilotRow);
C.selectTask(board[1]);
await tick();
chk("D209 stale response rejected", C.ui.pilot.hidden && !C.ui.pilot.textContent);

globalThis.crypto ??= (await import("node:crypto")).webcrypto;
C.selectTask();
const confirmedIds = [];
let pilotState = "IN_PROGRESS";
globalThis.fetch = async (url, init) => {
  const body = JSON.parse(init.body);
  if (url.endsWith("/intent") && !body.confirm) return res(200, { needs_confirm: true, approval: body.task_id });
  if (body.confirm) confirmedIds.push(body.task_id);
  return res(200, { card: { ...pilotCard, task_id: body.task_id, state: pilotState } });
};
await C.run("pilot");
await C.run("pilot");
chk("D209 active retry keeps ID", confirmedIds[0]?.startsWith("D205-") && confirmedIds[1] === confirmedIds[0]);
pilotState = "WAITING_DECISION";
await intervals.get("refreshPilot")();
chk("D209 poll retires automatic ID", !C.ui.eTask.value && C.ui.pilot.textContent.includes(confirmedIds[0]));
pilotState = "ON_HOLD";
Object.assign(pilotCard, { session_id: null, verification: "api_unavailable", files: [] });
await C.run("pilot");
chk("D209 new after verified", confirmedIds[2] !== confirmedIds[1] && C.ui.pilot.textContent.includes(confirmedIds[2]));
await C.run("pilot");
chk("D209 new after hold", confirmedIds[3] !== confirmedIds[2] && C.ui.pilot.textContent.includes(confirmedIds[3]));
C.ui.eTask.value = confirmedIds[0];
await C.run("pilot");
await C.run("pilot");
chk("D209 explicit retry keeps ID", confirmedIds[4] === confirmedIds[0] && confirmedIds[5] === confirmedIds[0]);
for (const reason of ["submission_uncertain", "missing_session", "result_timeout", "result_unavailable",
                      "session_mismatch", "access_denied", "builder_stopped"]) {
  C.selectTask();
  pilotCard.verification = reason;
  await C.run("pilot");
  await C.run("pilot");
  chk("D209 retry " + reason, confirmedIds.at(-1) === confirmedIds.at(-2) && C.ui.eTask.value === confirmedIds.at(-1));
}
const target = { event_seq: 2, journal_id: "d".repeat(64), event_sha256: "e".repeat(64) };
for (const outcome of ["terminated", "not_created"]) {
  const posts = [], entry = C.ui.eTask.value;
  const sid = outcome === "terminated" ? "devin-" + "3".repeat(32) : null;
  const card = { ...pilotCard, state: "ON_HOLD", task_id: entry, session_id: sid,
    verification: sid ? "result_timeout" : "submission_uncertain" };
  let cancel = false, bad = false;
  globalThis.fetch = async (url, init) => {
    if (url.endsWith("/pilot")) return bad ? res(503, {}) : res(200, { card, ...target });
    const body = JSON.parse(init.body);
    if (body.mode !== "close") {
      if (!body.confirm) return res(200, { needs_confirm: true, approval: "fixture" });
      return res(200, { card: { ...card, task_id: body.task_id } });
    }
    posts.push(body);
    if (cancel) C.selectTask(board[1]);
    return body.confirm ? res(200, { card: { ...card, verification: "closed_" + outcome } })
      : res(200, { needs_confirm: true, approval: "fixture" });
  };
  const prompts = [];
  window.prompt = label => label.includes("kesin") ? outcome : "case-7";
  window.confirm = summary => { prompts.push(summary); return true; };
  await intervals.get("refreshPilot")();
  chk("D210 open " + outcome, !C.ui.closePilot.hidden);
  bad = true;
  await intervals.get("refreshPilot")();
  chk("D210 503 " + outcome, C.ui.closePilot.hidden && C.ui.eTask.value === entry);
  bad = false;
  await intervals.get("refreshPilot")();
  await C.ui.closePilot.listeners.click();
  const [first, second] = posts;
  chk("D210 bound proof " + outcome, posts.length === 2 && first.task_id === entry && first.decision_id === "D-209"
    && first.source_sha === card.source_sha && first.outcome === outcome && first.provider_session_id === sid
    && first.provider_verified && first.evidence_ref === "case-7" && first.kind === "pilot"
    && Object.entries(target).every(([k, v]) => first[k] === v)
    && JSON.stringify(second) === JSON.stringify({ ...first, confirm: true, approval: "fixture" })
    && prompts.every(p => [entry, card.source_sha, target.event_sha256, outcome, "case-7"].every(x => p.includes(x))));
  chk("D210 released " + outcome, !C.ui.eTask.value && C.ui.closePilot.hidden);
  await C.run("pilot");
  card.task_id = C.ui.eTask.value;
  await intervals.get("refreshPilot")();
  cancel = true;
  await C.ui.closePilot.listeners.click();
  chk("D210 selection changed " + outcome, posts.length === 3 && C.ui.closePilot.hidden);
  C.selectTask();
  await C.run("pilot");
}
console.log(`\n[SUMMARY] pass=${pass} fail=${fail} total=${pass + fail}`);
process.exit(fail === 0 && pass >= 58 ? 0 : 1);
