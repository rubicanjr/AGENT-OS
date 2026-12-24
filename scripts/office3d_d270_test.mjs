// node scripts/office3d_d270_test.mjs — D-270: kimliksiz kartta kapanis sorusu riski anlatir, ret nedeni yazilir. Ag ve paket yok.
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
globalThis.document = Object.assign(new Element(), { body: new Element(), head: new Element(), createElement: () => new Element(), getElementById: () => null });
globalThis.CustomEvent = class { constructor(type, { detail }) { this.type = type; this.detail = detail; } };
globalThis.setInterval = () => {};
let sorular = [], yanitlar = [], onaylar = [];
globalThis.window = { confirm: m => { onaylar.push(m); return true; }, prompt: m => { sorular.push(m); return yanitlar.shift() ?? null; } };
const { syncBoard, selectTask, ui, pair } = await import("../office3d/office3d_console.js");
const hex = c => c.repeat(64), flush = async () => { for (let i = 0; i < 12; i++) await new Promise(r => setImmediate(r)); };
const reply = (body, status = 200) => ({ status, json: async () => body });
const SID = "devin-" + "3".repeat(32);
let kart = null, sonuc = null, istekler = [];
globalThis.fetch = async (url, init) => {
  if (url.endsWith("/pair")) return reply({ session: "fixture" });
  if (url.endsWith("/intents")) return reply({ kinds: [] });
  const body = JSON.parse(init.body);
  if (url.endsWith("/pilot")) return reply(kart);
  istekler.push(body);
  return sonuc(body);
};
const RED = () => reply({ error: "closure_conflict" }, 409);
const kapat = async (sid, verification, cevaplar, f = RED) => {
  kart = { card: { task_id: "GEN-01", state: "ON_HOLD", verification, source_sha: "a".repeat(40), session_id: sid, files: [],
    server: "genel-serit-v1", files_changed: 0 }, journal_id: hex("b"), event_seq: 2, event_sha256: hex("c") };
  const row = ["ON_HOLD", "GEN-01", "D-209", "BUILDER", "OK"];
  syncBoard({ valid: [row], waiting: [], conflicts: new Set() }); selectTask(null); selectTask(row); await flush();
  sorular = []; onaylar = []; istekler = []; yanitlar = [...cevaplar]; sonuc = f; ui.warn.textContent = "";
  ui.pilot.children.find(b => !b.hidden && b.textContent === "Sağlayıcı kaydıyla kapat").listeners.click(); await flush();
  return ui.warn.textContent;
};
const TEMEL = "Sağlayıcı kaydındaki kesin sonuç: terminated veya not_created";
const RISK = "Sağlayıcıda oturum açılmış ve hâlâ çalışıyor olabilir", NEDEN = "GEN-01 · Kart kapatılmadı: bu oturumun bittiği sağlayıcıdan doğrulanamadı";
await pair("fixture");

let w = await kapat(null, "submission_uncertain", ["terminated", SID, "K-1"]);
check("K1 ilk soru riski ve iki yaniti anlatir", sorular[0].includes(RISK) && sorular[0].includes("GEN-01 görevini arayın") &&
  sorular[0].includes("ofis sağlayıcıdan denetler") && sorular[0].includes("Listede bulamamak bunu kanıtlamaz") && sorular[0].endsWith(TEMEL));
check("K2 onayda da risk var", onaylar.length === 1 && onaylar[0].includes(RISK));
check("K3 ret nedeni yazilir, istek degismedi", w.startsWith(NEDEN) && istekler.length === 1 && istekler[0].provider_session_id === SID && !("bitis" in istekler[0]));
w = await kapat(null, "submission_uncertain", ["terminated", SID, "K-1"], b => b.confirm ? RED() : reply({ needs_confirm: true, approval: "k" }));
check("K4 ikinci adimdaki ret de yazilir", w.startsWith(NEDEN) && istekler.length === 2 && onaylar.length === 2 && onaylar[1].includes(RISK));
w = await kapat(null, "missing_session", ["bitti"]);
check("K5 taninmayan yanit sessizce kaybolmaz", w.includes("Yanıt tanınmadı") && istekler.length === 0);
w = await kapat(null, "missing_session", [null]);
check("K6 vazgecince uyari yok", w === "" && istekler.length === 0);
w = await kapat(null, "submission_uncertain", ["not_created", "K-1"]);
check("K7 not_created: risk var, denetim metni yok", onaylar[0].includes(RISK) && !w.includes(NEDEN) && istekler[0].provider_session_id === null);
w = await kapat(SID, "session_mismatch", ["terminated", "K-1"]);
check("K8 kimligi uyusmayan kart: risk soruda ve onayda, ret nedeni yazilir", sorular[0].includes("başka bir oturum kimliği bildirdi") &&
  sorular[0].includes(RISK) && sorular[0].endsWith(TEMEL) && !sorular[0].includes("kimliği yok") && onaylar[0].includes(RISK) && w.startsWith(NEDEN));
w = await kapat(SID, "result_timeout", ["terminated", "K-1"]);
check("K9 kimlikli kart degismedi", sorular[0] === TEMEL && !onaylar[0].includes(RISK) && !w.includes(NEDEN));
const TAIL = "Kart kapatılmadı: bu görevin günlük kaydı bulunamadı";
w = await kapat(null, "submission_uncertain", ["terminated", SID, "K-1"], () => reply({ error: "closure_conflict", tail: TAIL }, 409));
check("K10 sunucunun ayri ret nedeni genel metnin yerine yazilir", w === "GEN-01 · " + TAIL);
console.log(`D-270 PASS ${passed} FAIL ${failed}`);
process.exit(failed ? 1 : 0);
