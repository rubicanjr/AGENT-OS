// node scripts/office3d_d267_test.mjs — D-267: gizli deger reddi konsolda ve sohbette ne yapilacagini yazar. Ag ve paket yok.
let passed = 0, failed = 0;
const check = (label, value) => { console.log(value ? "[OK]" : "[FAIL]", label); value ? passed++ : failed++; };
const made = [];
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
globalThis.document = Object.assign(new Element(), { body: new Element(), head: new Element(), getElementById: () => null,
  createElement: () => { const node = new Element(); made.push(node); return node; } });
globalThis.CustomEvent = class { constructor(type, { detail }) { this.type = type; this.detail = detail; } };
globalThis.setInterval = () => {};
globalThis.window = { confirm: () => true, prompt: () => null };
const { syncBoard, ui, pair, run } = await import("../office3d/office3d_console.js");
const DEGER = "sk-" + "Uydurma0123456789", METIN = "İstek işlenmedi: girilen metinde anahtar veya parola biçimli bir değer var.";
const reply = (body, status = 200) => ({ status, json: async () => body });
let hata = { error: "message_contains_secret", tail: METIN }, istek = 0;
globalThis.fetch = async url => {
  if (url.endsWith("/pair")) return reply({ session: "fixture" });
  if (url.endsWith("/intents")) return reply({ kinds: [] });
  istek++;
  return reply(hata, 400);
};
await pair("fixture");
syncBoard({ valid: [], waiting: [], conflicts: new Set() });
ui.did.value = "D-125"; ui.eTask.value = "T1"; ui.eRole.value = "BUILDER"; ui.eAct.value = DEGER;
await run("emit");
check("K1 konsol: metin ciktida, deger yok, tek istek", ui.out.textContent.includes(METIN) && !ui.out.textContent.includes(DEGER) && istek === 1);
const input = made.find(n => n.id === "chatText"), log = made.find(n => n.id === "chatLog"), send = made.find(n => n.id === "chatSend");
const yolla = async () => { input.value = "durum " + DEGER; send.listeners.click(); for (let i = 0; i < 12; i++) await new Promise(r => setImmediate(r)); return log.children.at(-1).textContent; };
check("K2 sohbet: ne yapilacagi yazilir", await yolla() === METIN);
hata = { error: "bad_text", tail: "x" };
check("K3 sohbet: diger hatalar eskisi gibi", await yolla() === "hata: bad_text");
console.log(`D-267 PASS ${passed} FAIL ${failed}`);
process.exit(failed ? 1 : 0);
