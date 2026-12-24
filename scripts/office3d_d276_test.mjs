// node scripts/office3d_d276_test.mjs — D-276: maskeli ozet bildirimi; reddedilen deger balonda ve alanlarda kalmaz. Ag ve paket yok.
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
const sorular = [];
globalThis.window = { confirm: m => { sorular.push(m); return false; }, prompt: () => null };
const { syncBoard, ui, pair, run, invalidate } = await import("../office3d/office3d_console.js");
const DEGER = "sk-" + "Uydurma0123456789", METIN = "İstek işlenmedi", NOT = "gizli değer maskelendi", MARK = "[ENV:REDACTED]";
const reply = (body, status = 200) => ({ status, json: async () => body });
const bekle = async () => { for (let i = 0; i < 20; i++) await new Promise(r => setImmediate(r)); };
let hata = "message_contains_secret", yanitta = () => {}, maskeli = true, giden = null;
const kart = { task_id: "GEN-01", state: "WAITING_DECISION", verification: "operator_review", server: "genel-serit-v1", source_sha: "a".repeat(40),
  session_id: "devin-" + "3".repeat(32), files_changed: 0, files: [], report: "", summary_sha256: "c".repeat(64) };
globalThis.fetch = async (url, init) => {
  if (url.endsWith("/pair")) return reply({ session: "fixture" });
  if (url.endsWith("/intents")) return reply({ kinds: [] });
  const g = JSON.parse(init.body);
  if (g.detail === true) return reply({ summary: "Bulunan " + (maskeli ? MARK : "42"), summary_sha256: "c".repeat(64), ci: null, detail_nonce: "n", ...(maskeli ? { maskeli } : {}) });
  if (g.review) return reply({ durum: "bitti", karar: "dogru", gerekce: maskeli ? MARK : "48", oturum: "x", ...(maskeli ? { maskeli } : {}) });
  if (url.endsWith("/pilot")) return reply({ card: kart, journal_id: "j", event_seq: 1, event_sha256: "b".repeat(64) });
  giden = g; yanitta();
  return reply({ error: hata, tail: METIN }, 400);
};
await pair("fixture");
const bos = { valid: [], waiting: [], conflicts: new Set() };
syncBoard(bos);
const dugme = ad => made.find(n => n.id === ad), input = dugme("chatText"), log = dugme("chatLog"), send = dugme("chatSend");
const yaz = () => { input.value = "commit mesaj " + DEGER; send.listeners.click(); };
yaz(); await bekle();
check("Y1 sohbet: reddedilen deger balonda ve alanda yok", giden.text.includes(DEGER) && !log.children.some(n => n.textContent.includes(DEGER)) && !input.value && log.children.at(-1).textContent === METIN);
yanitta = () => invalidate(); yaz(); await bekle();
check("Y2 sohbet: ekran arada degisse de balon silinir", !log.children.some(n => n.textContent.includes(DEGER)) && log.children.at(-1).textContent.startsWith("(mesaj silindi"));
yanitta = () => {}; hata = "bad_text"; yaz(); await bekle();
check("Y3 sohbet: baska hatada balon durur", log.children.some(n => n.textContent.includes(DEGER)));
hata = "message_contains_secret";
const gonder = async kind => { ui.did.value = "D-125"; await run(kind); await bekle(); };
ui.eTask.value = "GEN-01"; ui.gText.value = "  dene " + DEGER + " "; await gonder("pilot");
check("Y4 gorev metni silinir, gorev kimligi kalir, aciklama var", giden.task_text.includes(DEGER) && ui.gText.value === "" && ui.eTask.value === "GEN-01" && ui.warn.textContent.includes("silindi"));
ui.eTask.value = DEGER; ui.eRole.value = "BUILDER"; ui.eAct.value = DEGER; ui.eSt.value = DEGER; await gonder("emit");
check("Y5 emit alanlari silinir", [ui.eTask, ui.eRole, ui.eAct, ui.eSt].every(f => f.value === "") && ui.eSt.placeholder === "OK");
ui.eSt.value = "OK";
ui.eTask.value = "GEN-01"; ui.gText.value = DEGER; yanitta = () => { ui.gText.value = "yeni temiz metin"; }; await gonder("pilot");
check("Y6 yanittan once yazilan yeni metin silinmez", ui.gText.value === "yeni temiz metin");
yanitta = () => {}; hata = "invalid_pilot"; ui.gText.value = "temiz metin"; await gonder("pilot");
check("Y7 baska hatada gorev metni durur", ui.gText.value === "temiz metin");
const sec = async () => { syncBoard(bos); const row = ["WAITING_DECISION", "GEN-01", "D-209", "BUILDER"]; syncBoard({ valid: [row], waiting: [], conflicts: new Set() });
  ui.task.value = "GEN-01"; ui.task.listeners.change(); await bekle(); await bekle(); return ui.pilot.textContent; };
let m = await sec();
check("M1 kart: ozet ve inceleme satirinda bildirim", m.split("\n").filter(l => l.includes(NOT)).length === 2 && m.includes("sha256 doğrulandı") && m.includes(MARK));
made.find(n => n.text === "Kabul").listeners.click(); await bekle();
check("M2 Kabul penceresinde bildirim", sorular.at(-1).startsWith("Özet · " + NOT + ":\n"));
maskeli = false; m = await sec();
made.find(n => n.text === "Kabul").listeners.click(); await bekle();
check("M3 maskesiz ozette bildirim yok", m.includes("Bulunan 42") && !m.includes(NOT) && sorular.at(-1).startsWith("Özet:\nBulunan 42"));
hata = "message_contains_secret";
const seciliEmit = async kimlik => { ui.did.value = "D-209"; ui.eTask.value = kimlik; ui.eRole.value = "BUILDER"; ui.eAct.value = DEGER; ui.eSt.value = "OK"; await run("emit"); await bekle(); };
await sec(); await seciliEmit(DEGER);
check("Y8 kart seciliyken kimlik alanindaki gizli deger silinir", giden.kind === "emit" && giden.task_id === DEGER && ui.eTask.value === "" && ui.eAct.value === "");
await sec(); await seciliEmit("GEN-01");
check("Y9 secili kartin kendi kimligi ve rolu korunur", giden.task_id === "GEN-01" && ui.eTask.value === "GEN-01" && ui.eRole.value === "BUILDER" && ui.eAct.value === "");
console.log(`D-276 PASS ${passed} FAIL ${failed}`);
process.exit(failed ? 1 : 0);
