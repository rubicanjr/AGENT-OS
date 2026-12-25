// node scripts/office3d_d277_test.mjs — D-277: pilot_busy ekranda aciklanir; masadan kalkan karakter vardigi yerde yeniden oturmaz. Ag ve paket yok.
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
globalThis.window = { confirm: m => { sorular.push(m); return true; }, prompt: () => null };
const { syncBoard, ui, pair, run } = await import("../office3d/office3d_console.js");
const reply = (body, status = 200) => ({ status, json: async () => body });
let ret = { error: "pilot_busy" }, giden = 0;
globalThis.fetch = async (url, init) => {
  if (url.endsWith("/pair")) return reply({ session: "fixture" });
  if (url.endsWith("/intents")) return reply({ kinds: [] });
  giden++;
  return JSON.parse(init.body).confirm ? reply(ret, 409) : reply({ needs_confirm: true, approval: "a" });
};
await pair("fixture");
syncBoard({ valid: [], waiting: [], conflicts: new Set() });
const gonder = async () => { ui.eTask.value = "GEN-02"; ui.gText.value = "say"; await run("pilot"); return ui.out.textContent; };
const m = await gonder();
check("B1 pilot_busy: gonderilmedigi ve sonraki adim yazilir", m.includes("error=pilot_busy") && m.endsWith("Gönderilmedi: açık kalmış bir kart var, başka bir istek işleniyor ya da kart onay sırasında değişti. Önce açık karta bakın; hâlâ çalışıyorsa bitmesini bekleyin. Oturumun bitmesi yetmeyebilir: kart sonuçlanmadan yeni görev gönderilemez.") && !m.includes("(bos)"));
check("B2 istek yinelenmez, gorev metni durur", giden === 2 && sorular.length === 1 && ui.gText.value === "say");
ret = { error: "pilot_busy", tail: "sunucu metni" };
check("B3 sunucu metni varsa o gosterilir", (await gonder()).endsWith("sunucu metni"));
ret = { error: "closure_conflict" };
check("B4 baska ret degismez", (await gonder()).endsWith("(bos)"));

const A = await import("../office3d/office3d_anim.js");
const { applyPose, hipWorldY, makeMover, setTarget, step, targetFor, HIP_STAND, HIP_BOB, SEAT_Y } = A;
const rot = () => ({ x: 0, y: 0, z: 0 }), parca = () => ({ position: rot(), rotation: rot() });
const rig = () => ({ group: parca(), hips: parca(), torso: parca(), torsoBaseY: 0, thighL: parca(), thighR: parca(), kneeL: parca(), kneeR: parca(), balloon: {} });
const masa = [0, 3.4], hedef = d => targetFor(d, 1, masa);
/* dt'lik karelerle oynatir; her karede kalca yuksekligi ve hareket */
const oynat = (mv, durum, dt, bitir = 6) => { const r = rig(), k = []; for (let t = 0; t < bitir; t += dt) { step(mv, dt); applyPose(r, mv, durum, 0, 1); k.push({ y: hipWorldY(r), yol: mv.t < 1 && !mv.waitStand, vardi: mv.t >= 1, bekle: !!mv.waitStand }); } return k; };
const ayakta = y => y >= HIP_STAND - HIP_BOB - 1e-9;
for (const dt of [1 / 60, 0.1]) for (const son of ["SCHEDULED", "ON_HOLD", "DONE", "WAITING_DECISION"]) {
  const mv = makeMover(hedef("IN_PROGRESS")); setTarget(mv, hedef(son));
  const k = oynat(mv, son, dt), kalk = k.filter(x => x.bekle);
  check(`A1 ${son} dt=${dt.toFixed(3)}: masada kalkar (${kalk.length} kare), sonra hic oturmaz`, kalk.length >= 3 && kalk[0].y < HIP_STAND - 0.05 && k.filter(x => !x.bekle).every(x => ayakta(x.y)));
}
{ const mv = makeMover(hedef("SCHEDULED")); setTarget(mv, hedef("IN_PROGRESS")); const k = oynat(mv, "IN_PROGRESS", 1 / 60), v = k.filter(x => x.vardi);
  check("A2 masaya varinca ayaktan oturusa yumusak gecer", v[0].y > HIP_STAND - 0.05 && v.some(x => x.y > SEAT_Y + 0.1 && x.y < HIP_STAND - 0.1) && Math.abs(v.at(-1).y - SEAT_Y) < 1e-9); }
{ const mv = makeMover(hedef("SCHEDULED")); setTarget(mv, hedef("IN_PROGRESS")); for (let i = 0; i < 30; i++) step(mv, 1 / 60); setTarget(mv, hedef("SCHEDULED"));
  check("A3 yolda geri donen karakter vardiginda oturmaz", oynat(mv, "SCHEDULED", 1 / 60).every(x => ayakta(x.y))); }
console.log(`D-277 PASS ${passed} FAIL ${failed}`);
process.exit(failed ? 1 : 0);
