// node scripts/office3d_d254_test.mjs — D-254: "Durdur" dugmesi, onay, sonuc ve kapanis yonlendirmesi. Ag ve paket yok.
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
const made = [], asked = [], prompted = [];
let answer = () => true, vakaNo = "";
globalThis.document = Object.assign(new Element(), { body: new Element(), head: new Element(),
  createElement: () => { const node = new Element(); made.push(node); return node; }, getElementById: () => null });
globalThis.CustomEvent = class { constructor(type, { detail }) { this.type = type; this.detail = detail; } };
globalThis.setInterval = () => {};
globalThis.window = { confirm: text => { asked.push(text); return answer(text); },
  prompt: (text, hint) => { prompted.push(hint); return text.includes("vaka") ? vakaNo || hint || "case-7" : "terminated"; } };
const { syncBoard, selectTask, ui, pair, checkIntents } = await import("../office3d/office3d_console.js");
const button = label => made.find(node => node.textContent === label) || { hidden: true, listeners: { click() {} } };
const stop = button("Durdur"), accept = button("Kabul"), reject = button("Ret"), close = ui.closePilot;
const KAPAT = "Sağlayıcı kaydıyla kapat", BEYAN = "Sağlayıcıda bittiğini gördüm, kapat";
const hex = c => c.repeat(64), SID = "devin-" + "3".repeat(32);
const flush = async () => { for (let i = 0; i < 12; i++) await new Promise(resolve => setImmediate(resolve)); };
const reply = (body, status = 200) => ({ status, json: async () => body });
const cards = {}, intents = [];
let health = 200, hold = null, lost = false, result = null;
const durum = (durum, adim, ek) => ({ durum, adim, gonderildi: true, bitti: false, cikti: false, ...ek });
function card(task_id, state = "IN_PROGRESS", verification = "pending", ek = {}) {
  cards[task_id] = { card: { task_id, state, verification, source_sha: "a".repeat(40), session_id: state === "SCHEDULED" ? null : SID,
    files: [], server: task_id.startsWith("GEN") ? "genel-serit-v1" : "serve.py", files_changed: 0, summary_sha256: hex("d") },
    journal_id: hex("b"), event_seq: 2, event_sha256: hex("c"), ...ek };
  return [state, task_id, "D-209", "BUILDER", "OK"];
}
globalThis.fetch = async (url, init) => {
  if (url.endsWith("/pair")) return reply({ session: "fixture" });
  if (url.endsWith("/intents")) {
    if (health === "asili") return new Promise((_, ret) => init.signal.addEventListener("abort", () => ret(init.signal.reason)));
    if (!health) throw Error("timeout");
    return reply({ kinds: [] });
  }
  const body = JSON.parse(init.body);
  if (url.endsWith("/pilot")) {
    if (body.review) return reply({ durum: "bitti", karar: "dogru", gerekce: "x" });
    return reply(body.detail ? { summary: "x", detail_nonce: "n", summary_sha256: hex("d") } : cards[body.task_id]);
  }
  intents.push(body);
  if (!body.confirm) return hold === "onay" ? new Promise(r => { hold = () => r(reply({ needs_confirm: true, approval: "k" })); })
    : reply({ needs_confirm: true, approval: "k" });
  const son = () => reply(result.body || { kind: "pilot", card: cards[body.task_id].card, stop: result }, result.status || 200);
  if (hold === "istek") await new Promise(r => { hold = r; });
  if (lost) throw Error("kayip");
  return son();
};
const board = (...rows) => syncBoard({ valid: rows, waiting: [], conflicts: new Set() });
const poll = async status => { health = status; await checkIntents(); await flush(); };
const text = () => ui.pilot.textContent, warn = () => ui.warn.textContent;
async function open(...args) {
  const row = card(...args);
  hold = null; lost = false; answer = () => true; result = durum("durduruldu", "kapat", { bitti: true });
  board(row); selectTask(null); selectTask(row); await flush();
  intents.length = asked.length = prompted.length = 0;
  return row;
}
const release = () => { if (typeof hold === "function") hold(); hold = null; };
const click = async node => { node.listeners.click(); await flush(); };
await pair("fixture");

// J1: [durum, dogrulama, stop, Durdur, kapat dugmesi, Kabul/Ret, metin]
for (const [ad, state, verification, st, durdur, kapat, karar, metin] of [
  ["calisan", "IN_PROGRESS", "pending", null, true, null, false, ""],
  ["oturumsuz", "SCHEDULED", "pending", null, false, null, false, "Oturum kimliği henüz bilinmiyor"],
  ["durdurulmamis belirsiz", "ON_HOLD", "result_timeout", null, true, KAPAT, false, ""],
  ["surerken", "IN_PROGRESS", "pending", durum("suruyor", "bekle"), false, null, false, "Durdurma  sürüyor"],
  ["belirsiz kart durdurulurken", "ON_HOLD", "result_timeout", durum("suruyor", "bekle"), false, null, false, "Durdurma  sürüyor"],
  ["durduruldu", "ON_HOLD", "builder_stopped", durum("durduruldu", "kapat", { bitti: true }), false, KAPAT, false, "Oturum sonlandı"],
  ["bitis gorulmedi", "ON_HOLD", "builder_stopped", durum("istek_kabul", "saglayici"), true, BEYAN, false, "doğrulanamadı"],
  ["bitis gorulmedi, calisiyor", "IN_PROGRESS", "pending", durum("belirsiz", "saglayici"), true, null, false, "görmeden kapatmayın"],
  ["sonuc geldi", "WAITING_DECISION", "operator_review", durum("sonuc_geldi", "karar", { bitti: true }), false, null, true, "yarım olabilir"],
  ["bulut bekleniyor", "IN_PROGRESS", "pending", durum("durduruldu", "bulut", { bitti: true }), false, null, false, "bulutta güncellenecek"],
  ["karta yazilamadi", "IN_PROGRESS", "pending", durum("durduruldu", "bekle", { bitti: true, yazilamadi: true }), false, null, false,
    "Oturum sonlandı. Sonuç karta yazılamadı"],
  ["onceki surecten kalan", "ON_HOLD", "builder_stopped", durum("acilis_oncesi", "saglayici", { gonderildi: false }), true, BEYAN, false, "geçmişi bilinmiyor"],
  ["yetki yok", "IN_PROGRESS", "pending", durum("yetki_yok", "saglayici", { gonderildi: false }), true, null, false, "Anahtarı ve yetkisini denetleyin"],
  ["hiz siniri, istek gitmedi", "IN_PROGRESS", "pending", durum("hiz_siniri", "saglayici", { gonderildi: false }), true, null, false,
    "Durdurulmadı: sağlayıcının istek sınırı aşıldı (429). Bir süre bekleyip yeniden deneyin"],
  ["hiz siniri, istek gitti", "IN_PROGRESS", "pending", durum("hiz_siniri", "saglayici"), true, null, false, "sonucu belirsiz: sağlayıcının istek sınırı"],
  ["gecersiz cikti", "ON_HOLD", "pin_mismatch", durum("sonuc_gecersiz", "yok"), false, null, false, "yeni görevi engellemez"]]) {
  await open("GEN-02", state, verification, st ? { stop: st } : {});
  check("J1 " + ad, stop.hidden === !durdur && close.hidden === !kapat && (!kapat || close.textContent === kapat)
    && accept.hidden === !karar && reject.hidden === !karar && text().includes(metin) && (st || !text().includes("Durdurma  ")));
}
await open("GEN-02", "WAITING_DECISION", "operator_review", { stop: durum("sonuc_geldi", "karar", { gonderildi: false, bitti: true }) });
check("J1 onceden hazir sonuc: istek gonderilmedi yazar", text().includes("durdurma isteği gönderilmedi") && !text().includes("yarım olabilir"));
await open("D205-02", "WAITING_DECISION", "verified", { stop: durum("sonuc_geldi", "incele", { bitti: true }) });
check("J1 D205 verified: kapat ve Kabul yok, sinir yazili", close.hidden && accept.hidden && stop.hidden && text().includes("tamamlanmış sayılmaz"));
await open("GEN-02"); syncBoard(null);
check("J1 pano eskiyken Durdur gizli", stop.hidden);
await click(stop);
check("J1 pano eskiyken istek yok", intents.length === 0);

await open("GEN-02"); hold = "onay";
stop.listeners.click();
check("J2 dugme ilk istekten once kapanir", stop.hidden);
stop.listeners.click(); await flush(); release(); await flush();
check("J2 cift tik tek istek", intents.length === 2 && intents[1].confirm && intents[1].approval === "k");
check("J2 istek yalniz hedef alanlarini tasir", Object.keys(intents[0] || {}).sort().join() ===
  "decision_id,event_seq,event_sha256,journal_id,kind,mode,source_sha,task_id" && intents[0]?.mode === "stop");
check("J2 onay metni", asked.length === 1 && ["GEN-02", SID, "geri alınamaz"].every(s => asked[0].includes(s)) && !asked[0].includes("yeniden istenemez"));
await open("GEN-R-02"); await click(stop);
check("J2 inceleme onayi uyarir", asked[0]?.includes("İnceleme yeniden istenemez"));
await open("GEN-02"); answer = () => false; await click(stop);
check("J2 onay verilmezse istek yok, dugme geri gelir", intents.length === 1 && warn().includes("gönderilmedi") && !stop.hidden);
await open("GEN-02"); answer = () => { syncBoard(null); return true; }; await click(stop);
check("J2 onay penceresi acikken pano kesilirse istek gitmez", intents.length === 1 && warn().includes("Durdurma gönderilmedi"));

await open("GEN-02"); answer = () => { health = 0; return true; }; await click(stop);
check("J2 onay penceresi acikken baglanti kesilirse istek gitmez", intents.length === 1 && asked.length === 1
  && warn().includes("Durdurma gönderilmedi; kart veya bağlantı değişti"));
await poll(200); await open("GEN-02"); health = "asili"; checkIntents();   // yanit beklerken pencere acilir; sayfa gercekten durur
answer = () => { const son = Date.now() + 1700; while (Date.now() < son); return true; };
await click(stop); await new Promise(r => setTimeout(r, 1700)); await flush();
check("J2 pencere sirasinda asili kalan /intents: istek gitmez", intents.length === 1 && asked.length === 1 && warn().includes("Durdurma gönderilmedi"));
await poll(200); await open("GEN-02"); await click(stop);
check("J2 baglanti donunce yeni onayla tek istek gider", intents.length === 2 && asked.length === 1 && warn().includes("Oturum sonlandı"));

const kesinti = {
  "satir degisir": () => board(card("GEN-02", "ON_HOLD", "builder_stopped")),
  "baska kart": () => { const b = card("GEN-03"); board(card("GEN-02"), b); selectTask(b); },
  "pano kesilir": () => syncBoard(null),
  "yoklama gelir": () => poll(200) };
for (const [ad, olay] of Object.entries(kesinti)) {
  await open("GEN-02"); hold = "istek"; await click(stop);
  check("J2 " + ad + ": surerken yazi", warn().includes("Durdurma sürüyor"));
  await olay(); await flush(); release(); await flush();
  check("J2 " + ad + ": sonuc gorunur, istek yinelenmez", warn().includes("GEN-02 · Durdurma  Oturum sonlandı") && intents.length === 2);
}
await open("GEN-02"); lost = true; await click(stop);
check("J2 kopan istek yinelenmez", intents.length === 2 && warn().includes("sonucu bilinmiyor"));
await open("GEN-02"); result = { status: 409, body: { error: "pilot_busy" } }; await click(stop);
check("J2 ret acik yazilir", warn().includes("Durdurma yapılmadı; HTTP 409 pilot_busy"));

await open("GEN-02", "WAITING_DECISION", "operator_review", { stop_review: true });
check("J3 durdurulan inceleme uyarisi, Kabul/Ret acik", text().includes("İnceleme durduruldu; karar yarım olabilir") && !accept.hidden && stop.hidden);
await open("GEN-02", "WAITING_DECISION", "operator_review");
check("J3 durdurulmadiysa uyari yok", !text().includes("İnceleme durduruldu"));

await open("GEN-02"); hold = "onay"; await click(stop); await poll(0); release(); await flush();
check("J4 onaydan once kopma: istek gitmez ve yazilir", intents.length === 1 && asked.length === 0 && warn().includes("Durdurma gönderilmedi"));
await poll(200); await open("GEN-02"); hold = "istek"; await click(stop); await poll(0);
card("GEN-02", "ON_HOLD", "builder_stopped", { stop: result }); release(); await flush();
check("J4 istek surerken kopma: sonuc uyari satirinda", warn().includes("Oturum sonlandı") && intents.length === 2);
await poll(200); selectTask(null); const row = ["ON_HOLD", "GEN-02", "D-209", "BUILDER", "OK"];
board(row); selectTask(row); await flush();
check("J4 kart yeniden secilince sonuc kartta", text().includes("Oturum sonlandı") && close.textContent === KAPAT && !close.hidden);

await open("GEN-02", "ON_HOLD", "builder_stopped", { stop: durum("istek_kabul", "saglayici") }); await click(close);
check("J5 beyan: alan, uyari ve vaka numarasi", intents.length === 2 && intents.every(b => b.bitis === "saglayicida_goruldu" && b.evidence_ref === "durdur-beyan-GEN-02")
  && asked.every(s => s.includes("Oturum çalışıyorsa yeni görev onunla birlikte çalışır")));
await open("GEN-02", "ON_HOLD", "builder_stopped", { stop: durum("durduruldu", "kapat", { bitti: true }) }); await click(close);
check("J5 bitis goruldu: beyan alani yok", intents.length === 2 && intents.every(b => !("bitis" in b) && b.evidence_ref === "durdur-GEN-02"));
for (const [st, vaka, uyari] of [[durum("istek_kabul", "saglayici"), "case-7", "ile başlamalı"],
  [durum("istek_kabul", "saglayici"), "durdur-beyan-GEN-03", "ile başlamalı"], [null, "durdur-beyan-GEN-02", "yalnız bitişi"]]) {
  await open("GEN-02", "ON_HOLD", "builder_stopped", st ? { stop: st } : {});
  vakaNo = vaka; await click(close); vakaNo = "";
  check("J5 vaka numarasi beyanla uyusmazsa istek yok: " + vaka, intents.length === 0 && warn().includes(uyari) && !close.hidden);
}
await open("GEN-02", "ON_HOLD", "builder_stopped"); await click(close);
check("J5 durdurulmamis kart: kapanis eskisi gibi", intents.length === 2 && intents.every(b => !("bitis" in b)) && !asked[0]?.includes("doğrulayamadı"));
console.log("[SUMMARY] pass=" + passed + " fail=" + failed);
assert.equal(failed, 0);
