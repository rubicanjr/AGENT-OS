// node scripts/office3d_d257_test.mjs — D-257: gecici kopma secili karti unutturmaz. Ag ve paket yok.
import assert from "node:assert/strict";
let passed = 0, failed = 0;
const check = (label, value) => { console.log(value ? "[OK]" : "[FAIL]", label); value ? passed++ : failed++; };
class Element {
  children = []; dataset = {}; style = {}; value = ""; listeners = {}; hidden = false; disabled = false;
  set textContent(value) { this.text = value; this.children = []; }
  get textContent() { return this.text || ""; }
  append(...items) { this.children.push(...items); }
  replaceChildren(...items) { this.children = items; }
  setAttribute(key, value) { this[key] = value; }
  addEventListener(key, callback) { this.listeners[key] = callback; }
  dispatchEvent(event) { this.listeners[event.type]?.(event); }
  querySelector() { return null; }
  remove() {}
}
const made = [];
globalThis.document = Object.assign(new Element(), { body: new Element(), head: new Element(),
  createElement: () => { const node = new Element(); made.push(node); return node; }, getElementById: () => null });
globalThis.CustomEvent = class { constructor(type, { detail }) { this.type = type; this.detail = detail; } };
const timers = [];
globalThis.setInterval = (run, ms) => { timers.push([run, ms]); };
globalThis.window = { confirm: () => true, prompt: text => text.includes("vaka") ? "case-7" : "terminated" };
const { syncBoard, selectTask, ui, pair, checkIntents, badge } = await import("../office3d/office3d_console.js");
const button = label => made.find(node => node.textContent === label);
const accept = button("Kabul"), reject = button("Ret"), inspect = button("İncelet (en çok 1 ACU)"), close = ui.closePilot;
const hex = c => c.repeat(64), SID = "devin-" + "3".repeat(32);
const flush = async () => { for (let i = 0; i < 12; i++) await new Promise(resolve => setImmediate(resolve)); };
const reply = (body, status = 200) => ({ status, json: async () => body });
const cards = {}, intents = [], reads = [];
let health = 200, nonce = 0, holdDetail = null, holdIntent = null, intentStatus = 200;
// Bekletilen istekler tarayici gibi iptal sinyaline uyar: iptal edilen istek acik sayilmaz.
const pending = { detail: 0, review: 0, card: 0 }, peak = { detail: 0, review: 0, card: 0 };
let hang = [], intentSignal = null;
const wait = (kind, signal) => new Promise((_, reject) => {
  peak[kind] = Math.max(peak[kind], ++pending[kind]);
  signal.addEventListener("abort", () => { pending[kind]--; reject(signal.reason); }, { once: true });
});
function card(task_id, state = "WAITING_DECISION", verification = "operator_review") {
  cards[task_id] = { card: { task_id, state, verification, source_sha: "a".repeat(40), session_id: SID, files: [],
    server: "genel-serit-v1", files_changed: 0, summary_sha256: hex("d") }, journal_id: hex("b"), event_seq: 2, event_sha256: hex("c") };
  return [state, task_id, "D-209", "BUILDER", "OK"];
}
globalThis.fetch = async (url, init) => {
  if (url.endsWith("/pair")) return reply({ session: "fixture" });
  if (url.endsWith("/intents")) {
    if (health === 0) throw Error("timeout");
    return reply(health === 200 ? { kinds: [] } : { error: "x" }, health);
  }
  const body = JSON.parse(init.body);
  if (url.endsWith("/pilot")) {
    const kind = body.review ? "review" : body.detail ? "detail" : "card";
    if (hang.includes(kind)) return wait(kind, init.signal);
    if (body.review) return reply({ durum: "yok" });
    if (!body.detail) { reads.push(body.task_id); return reply(cards[body.task_id]); }
    const answer = reply({ summary: "x", detail_nonce: "n" + ++nonce, summary_sha256: hex("d") });
    return holdDetail ? new Promise(resolve => holdDetail.push(() => resolve(answer))) : answer;
  }
  intents.push(body);
  intentSignal = init.signal;
  if (intentStatus !== 200) return reply({ error: "x" }, intentStatus);
  const answer = reply(body.confirm ? { card: cards[body.task_id].card } : { needs_confirm: true, approval: "fixture" });
  return holdIntent ? new Promise(resolve => holdIntent.push(() => resolve(answer))) : answer;
};
const flap = async (times = 6) => { for (let i = 0; i < times; i++) { await poll(0); await poll(200); } };
const board = (...rows) => syncBoard({ valid: rows, waiting: [], conflicts: new Set() });
const poll = async status => { health = status; await checkIntents(); await flush(); };
const text = () => ui.pilot.textContent;
const shows = task => !ui.pilot.hidden && text().includes("GENEL ŞERİT · " + task);
const idle = () => [accept, reject, inspect, close].every(b => b.hidden);
async function open(...args) {
  const row = card(...args);
  board(row); selectTask(null); selectTask(row); await flush();
  intents.length = reads.length = 0;
  return row;
}
async function clickAll() { for (const b of [accept, reject, inspect, close]) b.listeners.click(); await flush(); }
await pair("fixture");

await open("GEN-02");
check("hazirlik: kart, Kabul, Ret ve Incelet acik", shows("GEN-02") && [accept, reject, inspect].every(b => !b.hidden));
await poll(0);
check("kopma: gorev adi ekranda, eski kart ve dugmeler yok", text().includes("GEN-02 · Bağlantı kesildi") && !text().includes("GENEL ŞERİT") && idle());
await clickAll();
check("kopma: dugme isleyicileri istek gondermez", intents.length === 0 && !badge.online);
await poll(0); await poll(0);
check("yinelenen kopma gorevi unutturmaz", text().includes("GEN-02"));
await poll(200);
check("baglanti donunce kart tiklamadan geri gelir", shows("GEN-02") && reads.length > 0 && [accept, reject].every(b => !b.hidden));
const renewed = nonce;
accept.listeners.click(); await flush();
check("Kabul yalniz yeni nonce ile gider", renewed >= 2 && intents.length === 2 && intents.every(b => b.detail_nonce === "n" + renewed));

holdDetail = []; await open("GEN-02");
const old = holdDetail; holdDetail = null;
await poll(0); await poll(200);
const fresh = "n" + nonce;
old.forEach(release => release()); await flush();
accept.listeners.click(); await flush();
check("kopmadan onceki ayrinti yaniti yeni nonce'u ezmez", intents.length > 0 && intents.every(b => b.detail_nonce === fresh));

for (const [ad, dugme, args] of [["Kabul", accept, ["GEN-02"]], ["Incelet", inspect, ["GEN-02"]], ["Kapat", close, ["GEN-02", "ON_HOLD", "builder_stopped"]]]) {
  await open(...args);
  holdIntent = []; dugme.listeners.click(); await flush();
  await poll(0); await poll(200);
  const [release] = holdIntent; holdIntent = null; release?.(); await flush();
  check(ad + ": kopma bekleyen onayi dusurur, kart geri gelir", intents.length === 1 && !intents[0].confirm && shows("GEN-02"));
}

const first = await open("GEN-02"), other = card("GEN-03");
board(first, other); await poll(0);
selectTask(other); await poll(0); await poll(200);
check("kopukken secilen kart gelir, eski kart donmez", shows("GEN-03") && !reads.includes("GEN-02"));
await open("GEN-02"); await poll(0); selectTask(null); await poll(200);
check("secim birakildiysa kart donmez", ui.pilot.hidden && reads.length === 0);
await open("GEN-02"); await poll(0); board(); await poll(200);
check("gorev panodan ciktiysa kart donmez", ui.pilot.hidden && reads.length === 0);
await open("GEN-02"); await poll(0); ui.eTask.value = "GEN-9"; ui.eTask.listeners.input(); await poll(200);
check("gorev alani degistiyse kart donmez", ui.pilot.hidden && reads.length === 0);
const before = await open("GEN-02"); await poll(0);
board(card("GEN-02", "ON_HOLD", "builder_stopped")); await poll(200);
check("kopukken degisen kart guncel haliyle gelir", shows("GEN-02") && text().includes("builder_stopped") && accept.hidden && !close.hidden && before);

for (const status of [401, 403]) {
  await open("GEN-02"); await poll(status);
  check(status + ": kart gizli, oturum silinir", ui.pilot.hidden && idle());
  await poll(200);
  check(status + ": oturumsuz kart donmez", !badge.online && ui.pilot.hidden && reads.length === 0);
  await pair("fixture"); await flush();
  check(status + ": yeni eslesmede eski kart kendiliginden donmez", badge.online && ui.pilot.hidden && reads.length === 0);
}
await open("GEN-02"); await poll(0); await poll(401); await poll(200);
check("kopma sonrasi 401 gorevi unutturur", ui.pilot.hidden && reads.length === 0);
await pair("fixture");
await open("GEN-02"); board(); ui.eTask.value = "GEN-04"; ui.gText.value = "x"; intentStatus = 403;
const { run } = await import("../office3d/office3d_console.js");
await run("pilot"); intentStatus = 200; await poll(200);
check("niyet 403 alirsa kart kendiliginden donmez", ui.pilot.hidden);

await pair("fixture");
for (const kind of ["detail", "review", "card"]) {
  await open("GEN-02"); peak[kind] = 0; hang = [kind];
  await flap();
  check("O-1 " + kind + ": 6 kopma-donuste acik istek en cok 1", peak[kind] === 1 && pending[kind] === 1);
  await poll(0);
  check("O-1 " + kind + ": kopunca acik istek kalmaz", pending[kind] === 0);
  hang = []; await poll(200);
  check("O-1 " + kind + ": iptalden sonra kart tam gelir", shows("GEN-02") && !accept.hidden && !inspect.hidden);
}
const refresh = timers.find(([run]) => run.name === "refreshPilot")[0];
hang = ["detail"]; await open("GEN-02"); peak.detail = 0;
for (const seq of ["1", "2", "3"]) { cards["GEN-02"].event_sha256 = hex(seq); await refresh(); await flush(); }
check("O-1 kart olayi degisince eski ayrinti istegi iptal olur", peak.detail === 1 && pending.detail === 1);
hang = []; await open("GEN-02");
holdIntent = []; accept.listeners.click(); await flush(); await flap(2);
check("O-1 niyet istegi iptal edilmez", intents.length === 1 && intentSignal && !intentSignal.aborted);
const [late] = holdIntent; holdIntent = null; late(); await flush();

const stale = () => syncBoard(null);
await open("GEN-02"); stale(); await poll(0); await poll(200);
check("D-2 pano eskiyken kart donmez, gorev adi kalir", reads.length === 0 && idle() && text().includes("GEN-02 · Görev verisi güncel değil"));
board(card("GEN-02")); await flush();
check("D-2 pano yenilenince kart gelir", shows("GEN-02") && !accept.hidden);
await open("GEN-02"); stale(); await poll(0); await poll(200); board(); await flush();
check("D-2 yenilenen panoda gorev yoksa kart donmez", ui.pilot.hidden && reads.length === 0);
await open("GEN-02"); stale(); await poll(0); await poll(200); await poll(0);
check("D-2 pano eskiyken yeniden kopma gorevi unutturmaz", text().includes("GEN-02 · Bağlantı kesildi"));
board(card("GEN-02")); await poll(200);
check("D-2 sonra ikisi de duzelince kart gelir", shows("GEN-02"));

async function submit(task) {   // secim yok: gonderilen gorev yalniz pilotTask'ta izlenir
  selectTask(null); board(); card(task, "IN_PROGRESS", "pending");
  ui.eTask.value = task; ui.gText.value = "x"; await run("pilot"); await flush(); reads.length = 0;
}
await submit("GEN-05"); await poll(0); await poll(200);
check("D-2 yeni gonderilen, panoya dusmemis gorev geri gelir", shows("GEN-05"));
board(card("GEN-05", "IN_PROGRESS", "pending")); await poll(0); board(); await poll(200);
check("D-2 secimsiz gorev panoda gorulup kaybolduysa donmez", ui.pilot.hidden);
await submit("GEN-06"); const shown = shows("GEN-06");
intentStatus = 403; await run("pilot"); intentStatus = 200; reads.length = 0; await poll(200);
check("D-1 ekrandaki kartin niyeti 403 alirsa gorev unutulur", shown && ui.pilot.hidden && reads.length === 0);
console.log("[SUMMARY] pass=" + passed + " fail=" + failed);
assert.equal(failed, 0);
