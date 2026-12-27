// node scripts/office3d_d264_test.mjs — D-264: dugme sirasi ve gonderimi belirsiz istegin metni. Ag ve paket yok.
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
globalThis.window = { confirm: () => true, prompt: () => null };
const { syncBoard, selectTask, ui, pair, run, invalidate } = await import("../office3d/office3d_console.js");
const hex = c => c.repeat(64), flush = async () => { for (let i = 0; i < 12; i++) await new Promise(r => setImmediate(r)); };
const reply = (body, status = 200) => ({ status, json: async () => body });
let kart = null, inceleme = null, gonder = null, onaysiz = null, istek = 0;
globalThis.fetch = async (url, init) => {
  if (url.endsWith("/pair")) return reply({ session: "fixture" });
  if (url.endsWith("/intents")) return reply({ kinds: [] });
  const body = JSON.parse(init.body);
  if (url.endsWith("/pilot")) {
    if (body.review) return new Promise(r => { inceleme = d => r(reply({ durum: d })); });
    return reply(body.detail ? { summary: "x", detail_nonce: "n", summary_sha256: hex("d") } : kart);
  }
  istek++;
  return body.confirm ? gonder() : onaysiz || reply({ needs_confirm: true, approval: "k" });
};
const gorunen = () => ui.pilot.children.filter(b => !b.hidden).map(b => b.textContent);
await pair("fixture");

// Q: gorunen dugme sonradan gelenle yer degistirmez; son metin satiri dugmelerden ayridir
const sec = async (state, verification, ek = {}) => {
  kart = { card: { task_id: "GEN-01", state, verification, source_sha: "a".repeat(40), session_id: "devin-" + "3".repeat(32), files: [],
    server: "genel-serit-v1", files_changed: 0, summary_sha256: hex("d") }, journal_id: hex("b"), event_seq: 2, event_sha256: hex("c"), ...ek };
  const row = [state, "GEN-01", "D-209", "BUILDER", "OK"];
  syncBoard({ valid: [row], waiting: [], conflicts: new Set() }); selectTask(null); selectTask(row); await flush();
};
await sec("WAITING_DECISION", "operator_review");
check("Q1 inceleme durumu gelmeden Kabul, Ret", gorunen().join() === "Kabul,Ret");
check("Q2 dugmeler kendi satirinda", ui.pilot.textContent.endsWith("\n"));
inceleme?.("yok"); await flush();
check("Q3 gec gelen Incelet sona eklenir", gorunen().join() === "Kabul,Ret,İncelet (en çok 1 ACU)");
await sec("IN_PROGRESS", "pending");
check("Q4 calisan kartta yalniz Durdur", gorunen().join() === "Durdur");
await sec("ON_HOLD", "result_timeout");
check("Q5 gec gelen kapat dugmesi Durdur'dan sonra", gorunen().join() === "Durdur,Sağlayıcı kaydıyla kapat");

// B: onaydan sonra yanit yoksa ya da 5xx ise metin
const BILINMIYOR = "Gönderildi mi bilinmiyor. Yeniden göndermeyin", KESIN = "Gönderilmedi: sağlayıcıya istek gitmedi.";
const yolla = async (f, id = "GEN-02") => {
  selectTask(null); await flush(); ui.eTask.value = id; ui.gText.value = "soru"; istek = 0; gonder = f; await run("pilot"); await flush();
  return ui.warn.textContent;
};
let w = await yolla(() => { throw Error("koptu"); });
check("B1 yanit gelmedi: bilinmiyor, bir kez istendi", w.startsWith("GEN-02 · " + BILINMIYOR) && istek === 2);
w = await yolla(() => reply({ error: "pilot_unavailable", tail: KESIN }, 503));
check("B2 sunucu kesin diyorsa aynen yazilir", w === "GEN-02 · " + KESIN && ui.out.textContent.includes(KESIN));
w = await yolla(() => reply({ error: "intent_failed" }, 500));
check("B3 metinsiz 500: bilinmiyor", w.includes(BILINMIYOR));
w = await yolla(() => reply(null, 503));
check("B4 govdesiz 503: bilinmiyor", w.includes(BILINMIYOR));
w = await yolla(() => { invalidate(); return reply({ error: "pilot_unavailable" }, 503); });
check("B5 ekran bu arada degisse de yazilir", w.includes(BILINMIYOR));
w = await yolla(() => reply({ error: "pilot_busy" }, 409));
check("B6 409 metni degismez", w === "");
onaysiz = reply({ error: "pilot_unavailable", tail: "Bu istek gönderilmedi." }, 503);
w = await yolla(() => { throw Error("cagrilmamali"); });
check("B7 onaydan onceki hata cikti alaninda", istek === 1 && ui.out.textContent.includes("Bu istek gönderilmedi."));
onaysiz = null;
w = await yolla(() => reply(null));
check("B8 govdesi okunamayan 200: bilinmiyor", w.startsWith("GEN-02 · " + BILINMIYOR) && istek === 2);
// C: inceletme onayindan sonra kopma ya da okunamayan yanit sessiz kalmaz (DUSUK-3)
await sec("WAITING_DECISION", "operator_review");
inceleme?.("yok"); await flush();
const insBtn = () => ui.pilot.children.find(b => (b.textContent || "").startsWith("İncelet"));
istek = 0; gonder = () => { throw Error("koptu"); }; ui.warn.textContent = "";
insBtn().dispatchEvent({ type: "click" }); await flush();
check("C1 inceletme kopmasi: bilinmiyor yazilir", (ui.warn.textContent || "").includes(BILINMIYOR));
istek = 0; gonder = () => reply({ error: "pilot_unavailable" }, 500); ui.warn.textContent = "";
insBtn().dispatchEvent({ type: "click" }); await flush();
check("C2 inceletme 500: bilinmiyor yazilir", (ui.warn.textContent || "").includes(BILINMIYOR));
// S: kaydi yazilamayan durdurma ekranda uyarir
const stop = { durum: "istek_kabul", adim: "saglayici", gonderildi: true, bitti: false, cikti: false, yazilamadi: false };
await sec("IN_PROGRESS", "pending", { stop: { ...stop, iz_yok: true } });
check("S1 iz yazilamadi uyarisi", ui.pilot.textContent.includes("diske kaydedilemedi"));
await sec("IN_PROGRESS", "pending", { stop });
check("S2 iz varken uyari yok", ui.pilot.textContent.includes("Sağlayıcı isteği aldı.") && !ui.pilot.textContent.includes("diske kaydedilemedi"));
await sec("IN_PROGRESS", "pending", { stop: { ...stop, durum: "suruyor", adim: "bekle", iz_yok: true } });
check("S3 durdurma surerken de iz uyarisi", ui.pilot.textContent.includes("sürüyor…") && ui.pilot.textContent.includes("diske kaydedilemedi"));
console.log(`D-264 PASS ${passed} FAIL ${failed}`);
process.exit(failed ? 1 : 0);
