// node scripts/office3d_d213_test.mjs — no network or packages.
import assert from "node:assert/strict";
import { STATES } from "../office3d/office3d_anim.js";
import {
  reconcile, roleTask, roleMenu, renderBoard, viewSwitcher, startPolling, refreshIfDue
} from "../office3d/office3d_tasks.js";

let passed = 0;
function check(label, value) {
  assert.ok(value, label);
  console.log("[OK]", label);
  passed++;
}
const task = ["IN_PROGRESS", "WIN-B17", "D-213", "BUILDER", "OK"];
const second = ["ON_HOLD", "WIN-B29", "D-215", "BUILDER", "OK"];
const verifier = ["WAITING_DECISION", "WIN-V41", "D-214", "VERIFIER", "OK"];
const moved = [...task];
moved[3] = "VERIFIER";
function transition([state, task_id, decision_id, role, status]) {
  return { action: "TRANSITION:" + state, task_id, decision_id, role, status };
}
function snapshot(rows, events = rows.map(transition)) {
  const waiting = rows.filter(r => r[0] === "WAITING_DECISION").map(r => r[1]);
  return { rows, events, waiting, seq: events.length };
}
const multiple = reconcile(snapshot([task, second, verifier]));
const transfer = reconcile(snapshot([second, moved, verifier], [
  ...[task, second, verifier, moved].map(transition)
]));
for (const state of STATES) {
  const row = [state, ...task.slice(1)];
  const board = reconcile(snapshot([row]));
  check("transition " + state, roleTask(board, "BUILDER").row === row &&
    board.waiting.length === Number(state === "WAITING_DECISION"));
}
check("multiple requires choice", !roleTask(multiple, "BUILDER").row);
check("explicit choice", roleTask(multiple, "BUILDER", second).row === second);
check("transfer remaining", roleTask(transfer, "BUILDER").row === second);
check("transfer destination", roleTask(transfer, "VERIFIER").choices.includes(moved));
check("old role cannot select transferred task", !roleTask(transfer, "VERIFIER", task).row);
check("no guest task", !roleTask(transfer, "GUEST").row);
for (const status of ["RED", "BLOCKED"]) {
  const refused = { ...transition(task), status, action: "TRANSITION:DONE" };
  const board = reconcile(snapshot([task], [transition(task), refused]));
  check(status + " cannot change state", roleTask(board, "BUILDER").row === task);
}
const note = { ...transition(task), action: "CHAT" };
const parsed = reconcile(snapshot([task], [transition(task), note, { action: "PARSE_ERROR" }]));
check("parse error counted, chat ignored", parsed.malformed === 1 && parsed.valid[0] === task);
const mismatch = reconcile(snapshot([moved], [transition(task), { ...note, role: moved[3] }]));
check("audit reassignment", mismatch.valid.length === 0 && mismatch.conflicts.has(task[1]));
const changed = [task[0], task[1], "D-099", ...task.slice(3)];
check("decision collision", !reconcile(snapshot([changed], [transition(task), transition(changed)])).valid.length);
check("duplicate task", !reconcile(snapshot([task, task])).valid.length);
check("queue mismatch", !reconcile({ ...snapshot([verifier]), waiting: [] }).valid.length);
check("state mismatch", !reconcile(snapshot([task], [{ ...transition(task), action: "TRANSITION:DONE" }])).valid.length);
assert.throws(() => reconcile(snapshot([task.slice(0, 4)])));
check("missing board status rejected", true);
check("no transition", !reconcile(snapshot([task], [note])).valid.length);
for (const bad of [{ journal_error: "io" }, { events: null }, { seq: 12 }, { waiting: ["absent"] }]) {
  assert.throws(() => reconcile({ ...snapshot([]), ...bad }));
  check("reject " + Object.keys(bad)[0], true);
}

class Element {
  children = [];
  dataset = {};
  style = {};
  value = "";
  listeners = {};
  set textContent(value) { this.text = value; this.children = []; }
  get textContent() { return this.text || ""; }
  append(...items) { this.children.push(...items); }
  replaceChildren(...items) { this.children = items; }
  setAttribute(key, value) { this[key] = value; }
  addEventListener(key, callback) { this.listeners[key] = callback; }
  dispatchEvent(event) { this.listeners[event.type]?.(event); }
  querySelector() { return null; }
  remove() { this.removed = true; }
}
globalThis.document = Object.assign(new Element(), {
  body: new Element(), head: new Element(), createElement: () => new Element(),
  getElementById: () => null
});
globalThis.CustomEvent = class {
  constructor(type, { detail }) { this.type = type; this.detail = detail; }
};
const menu = new Element();
let choice;
roleMenu(menu, [task, second], row => { choice = row; });
menu.children[2].onclick();
check("menu second task", choice === second);
const special = ["SCHEDULED", "<b>&", ...task.slice(2)];
renderBoard(menu, reconcile(snapshot([special])), null, () => {}, false);
const button = menu.children[0].children[2].children[0];
check("plain text", button.textContent === special[1] && !button.children.length);
renderBoard(menu, mismatch, null, () => {}, false);
check("conflict disabled", menu.children[1].children[2].children[0].disabled);

globalThis.setInterval = () => {};
const consoleModule = await import("../office3d/office3d_console.js");
const { syncBoard, selectTask, ui, invalidate, current } = consoleModule;
const calls = [];
function response(data) { return { status: 200, json: async () => data }; }
globalThis.fetch = async (url, init) => {
  if (url.endsWith("/pair")) return response({ session: "fixture" });
  if (url.endsWith("/intents")) return response({ kinds: [] });
  calls.push(JSON.parse(init.body));
  return response({ needs_confirm: true, decision_id: task[2], approval: "fixture" });
};
await consoleModule.pair("fixture");
syncBoard(multiple);
selectTask(task);
const chat = document.body.children.find(child => child.id === "chatPanel");
const [input, send] = chat.children[2].children;
input.value = "D-214 verify";
send.listeners.click();
check("explicit different decision stops Chat", calls.length === 0);
async function prompt() {
  input.value = "D-213 verify";
  send.listeners.click();
  await new Promise(resolve => setImmediate(resolve));
  const card = chat.children[1].children.at(-1);
  assert.equal(card.className, "chat-msg chat-card");
  return card;
}
function expired(card) {
  const count = calls.length;
  card.children[1].children[0].listeners.click();
  return card.removed && calls.length === count;
}
let approval = await prompt();
syncBoard(reconcile(snapshot([second, verifier, task])));
check("reorder preserves task", ui.task.value === task[1]);
syncBoard(transfer);
check("transfer drops selection + approval", !ui.task.value && !ui.did.value && expired(approval));
selectTask(moved);
check("new role explicit", ui.eRole.value === moved[3]);
syncBoard(mismatch);
check("conflict clears selection", !ui.task.value);
ui.eTask.value = task[1];
ui.did.value = task[2];
const before = calls.length;
await consoleModule.run("emit");
check("conflict blocks manual action", calls.length === before);
syncBoard(multiple);
selectTask(task);
approval = await prompt();
selectTask(second);
check("selection drops approval", expired(approval));
selectTask(task);
approval = await prompt();
syncBoard(null);
await consoleModule.run("status");
check("stale cancels approval and blocks request", expired(approval) && calls.length === before + 2);
syncBoard(multiple);
check("healthy restores context", ui.task.value === task[1]);
approval = await prompt();
const healthyFetch = globalThis.fetch;
globalThis.fetch = async () => { throw Error("Control offline"); };
await consoleModule.checkIntents();
globalThis.fetch = healthyFetch;
const offlineCount = calls.length;
await consoleModule.run("status");
check("Control outage drops approval and blocks actions", expired(approval) && calls.length === offlineCount);
await consoleModule.checkIntents();
approval = await prompt();
document.listeners["office-view"]();
check("view drops approval, keeps selection", expired(approval) && ui.task.value === task[1]);
syncBoard(reconcile(snapshot([])));
check("healthy empty clears selection", !ui.task.value && !ui.did.value);

// A snapshot may arrive between an uncertain response and the operator retry.
globalThis.window = { confirm: () => true };
globalThis.crypto ??= (await import("node:crypto")).webcrypto;
const intents = [];
globalThis.fetch = async (url, init) => {
  const body = JSON.parse(init.body);
  intents.push(body);
  if (!body.confirm) return response({ needs_confirm: true, approval: "fixture" });
  return response({ card: { task_id: body.task_id, state: "ON_HOLD",
    verification: "submission_uncertain", files: [] } });
};
await consoleModule.run("pilot");
const pilotId = intents[1].task_id;
const pilotRow = ["ON_HOLD", pilotId, "D-209", "BUILDER", "OK"];
syncBoard(reconcile(snapshot([pilotRow])));
await consoleModule.run("pilot");
check("retry same ID after snapshot", intents.length === 4 && intents[3].task_id === pilotId);
syncBoard(reconcile(snapshot([pilotRow, pilotRow])));
await consoleModule.run("pilot");
check("conflicting pilot stays blocked", intents.length === 4);

const closeRequests = [];
const closureCard = { task_id: pilotId, state: "ON_HOLD", source_sha: "a".repeat(40),
  session_id: null, verification: "submission_uncertain", files: [] };
globalThis.fetch = async (url, init) => {
  if (url.endsWith("/pilot")) return response({ card: closureCard, event_seq: 2,
    journal_id: "b".repeat(64), event_sha256: "c".repeat(64) });
  closeRequests.push(JSON.parse(init.body));
  return response({ needs_confirm: true, approval: "fixture" });
};
window.prompt = label => label.includes("kesin") ? "not_created" : "case-7";
syncBoard(reconcile(snapshot([pilotRow])));
selectTask(pilotRow);
await new Promise(resolve => setImmediate(resolve));
check("fresh board enables pilot closure", !ui.closePilot.hidden);
syncBoard(null);
await ui.closePilot.listeners.click();
check("stale board blocks pilot closure", ui.closePilot.hidden && closeRequests.length === 0);
syncBoard(reconcile(snapshot([pilotRow])));
selectTask(pilotRow);
await new Promise(resolve => setImmediate(resolve));
check("fresh board restores pilot closure", !ui.closePilot.hidden);
syncBoard(reconcile(snapshot([pilotRow, pilotRow])));
await ui.closePilot.listeners.click();
check("conflicting board blocks pilot closure", ui.closePilot.hidden && closeRequests.length === 0);
globalThis.fetch = healthyFetch;

syncBoard(multiple);
selectTask(task);
ui.eRole.value = moved[3];
ui.eSt.value = "OK";
ui.eAct.value = "CHAT";
const prior = calls.length;
await consoleModule.run("emit");
check("audit cannot change role", calls.length === prior);
ui.eAct.value = "TRANSITION:IN_PROGRESS";
await consoleModule.run("emit");
check("confirmed transfer keeps identity", calls.length === prior + 2 && calls.at(-1).confirm &&
  calls.at(-1).task_id === task[1] && calls.at(-1).decision_id === task[2] && calls.at(-1).role === moved[3]);
syncBoard(transfer);
check("confirmed transfer requires reselection", !ui.task.value && !ui.did.value);

let resolveLoad, shown = 0, disposed = 0, message, active = false;
const scene = { dispose() { disposed++; } };
let loader = () => new Promise(resolve => { resolveLoad = resolve; });
const views = viewSwitcher({
  load: () => loader(), show() { active = true; shown++; }, reset() { active = false; },
  notice(text) { message = text; }, invalidate
});
const late = views.isometric();
views.classic();
resolveLoad(scene);
await late;
check("late scene disposed", !active && shown === 0 && disposed === 1);
loader = () => { throw Error("missing.glb"); };
await views.isometric();
check("failed model keeps Classic", !active && message.includes("missing.glb"));
loader = async () => scene;
for (let index = 0; index < 10; index++) {
  const revision = invalidate();
  await Promise.all([views.isometric(), views.isometric()]);
  assert.ok(active && !current(revision));
  views.classic();
}
check("ten switches, no duplicate scenes", shown === 10 && disposed === 11 && !active);

let release, reads = 0, errors = 0, updates = 0, time = 0;
globalThis.performance = { now: () => time };
const timers = new Set();
globalThis.setTimeout = fn => timers.add(fn);
globalThis.clearTimeout = () => timers.clear();
globalThis.fetch = url => {
  assert.ok(url.endsWith("/snapshot"));
  reads++;
  return new Promise(resolve => { release = resolve; });
};
startPolling(() => { updates++; }, () => { errors++; });
const request = refreshIfDue();
time = 2100;
check("in-flight request coalesced", request === refreshIfDue() && reads === 1);
release(response(snapshot([task])));
await request;
check("one timer", timers.size === 1 && updates === 1);
const badRead = refreshIfDue();
release(response({ ...snapshot([]), journal_error: "io" }));
await badRead;
check("read error, no empty publish", errors === 1 && updates === 1);
time += 2000;
const recovery = refreshIfDue();
release(response(snapshot([])));
await recovery;
check("recovery", updates === 2 && timers.size === 1);
const [early] = timers;
timers.delete(early);
time += 1999;
early();
check("early timer rearmed", reads === 3 && timers.size === 1);
// D-255 R12: "Calisma durumu" yalniz bilgi verir; dugmeler alan varken ve yokken ayni.
const sent = [];
let served;
globalThis.fetch = async (url, init) => {
  if (url.endsWith("/pair")) return response({ session: "fixture" });
  if (url.endsWith("/intents")) return response({ kinds: [] });
  const body = JSON.parse(init.body);
  if (url.endsWith("/pilot")) return response(body.detail ? { summary: "x", detail_nonce: "n", summary_sha256: "d".repeat(64) }
    : body.review ? { durum: "yok" } : served);
  sent.push(body);
  return response({ needs_confirm: true, approval: "fixture" });
};
globalThis.window = { confirm: () => true, prompt: label => label.includes("kesin") ? "terminated" : "case-7" };
await consoleModule.pair("fixture");
const lines = ["Süre  5 dk", "Durum  <img src=x onerror=alert(1)>"], shownCard = "\n\nÇalışma durumu\n" + lines.join("\n");
for (const [id, state, verification] of [["GEN-01", "IN_PROGRESS", "pending"], ["GEN-01", "ON_HOLD", "builder_stopped"],
  ["GEN-01", "WAITING_DECISION", "operator_review"], ["D205-A1", "IN_PROGRESS", "pending"], ["GEN-R-01", "IN_PROGRESS", "pending"]]) {
  const row = [state, id, "D-209", "BUILDER", "OK"], seen = [];
  for (const calisma of [undefined, "metin", null, lines]) {
    served = { card: { task_id: id, state, verification, source_sha: "a".repeat(40), session_id: "devin-" + "3".repeat(32), files: [],
      server: id.startsWith("GEN") ? "genel-serit-v1" : "serve.py" }, event_seq: 2, journal_id: "b".repeat(64), event_sha256: "c".repeat(64), calisma };
    syncBoard(reconcile(snapshot([row]))); selectTask(null); selectTask(row);
    for (let i = 0; i < 12; i++) await new Promise(resolve => setImmediate(resolve));
    seen.push([ui.pilot.textContent, ui.pilot.children.map(b => b.textContent + ":" + b.hidden).join()]);
  }
  check("R12 bolum ve duz metin " + id + " " + state, seen[3][0].includes(shownCard) && ui.pilot.children.every(b => b.text !== lines[1]));
  check("R12 alan yok veya bozuk: kart ayni " + id + " " + state, seen[0][0].includes(id) && !seen[0][0].includes("Çalışma durumu")
    && seen[0][0] === seen[1][0] && seen[0][0] === seen[2][0] && seen[3][0].replace(shownCard, "") === seen[0][0]);
  check("R12 dugmeler ayni " + id + " " + state, seen[0][1].includes("Durdur:") && seen.every(s => s[1] === seen[0][1]));
  if (state === "ON_HOLD") await ui.closePilot.listeners.click();
}
check("R12 calisma istege geri gonderilmez", sent.length > 0 && sent.every(b => !("calisma" in b)));
console.log("[SUMMARY] pass=" + passed);
