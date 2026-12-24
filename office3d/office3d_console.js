/* D-208: one-time pairing. The session stays in module memory. */
import { bindChat, showTask } from "./office3d_chat.js";
const CTL = "http://127.0.0.1:8767", BRIDGE = "http://127.0.0.1:8765";
const DID_RE = /^D-[0-9]{3}$/, TAIL_MAX = 40;
const ERR = { 0: "KONSOL OFFLINE — sunucu erisilemez", 401: "Oturum geçersiz. OFIS_AC ile yeniden açın.", 403: "ORIGIN REDDEDILDI" };
const BELIRSIZ = "Gönderildi mi bilinmiyor. Yeniden göndermeyin; karta ve sağlayıcı ekranına bakın.";   // D-264: sunucudaki metinle ayni
let session = "", gateAllowed = false, revision = 0;
let rows = [], selected = null;
const invalidators = new Set();
export function onInvalidate(callback) { invalidators.add(callback); }
export function invalidate() {
  revision++;
  gateAllowed = false;
  syncCommit();
  for (const clear of invalidators) clear();
  return revision;
}
export const current = (version) => revision === version;
export const badge = { online: false, lastCode: null };
const mk = (tag, cls, txt) => {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (txt != null) n.textContent = txt;
  return n;
};
const CSS = [
  "#ctlPanel{position:fixed;top:52px;right:12px;width:330px;max-height:calc(100vh - 175px);overflow:auto;z-index:15;padding:12px;border:1px solid #dbe3ef;border-radius:12px;background:rgba(255,255,255,.95);font:12px/1.5 system-ui,sans-serif;color:#0f172a;box-shadow:0 10px 30px rgba(15,23,42,.16)}",
  "#ctlPanel h2{font-size:11px;letter-spacing:.1em;margin:0;text-transform:uppercase}",
  ".ctl-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px}",
  ".ctl-dot{font-size:10px;font-weight:700;padding:2px 8px;border-radius:999px;background:#fef2f2;color:#ef4444}",
  ".ctl-dot.on{background:#ecfdf3;color:#15803d}",
  ".ctl-row{display:flex;align-items:center;gap:5px;margin-bottom:5px}",
  ".ctl-row input,.ctl-row select{flex:1;min-width:0;padding:5px 7px;border:1px solid #dbe3ef;border-radius:7px;font:inherit}",
  ".ctl-row button,.ctl-btns button,.ctl-q button{padding:5px 9px;border:1px solid #dbe3ef;border-radius:7px;background:#f8fafc;font:inherit;cursor:pointer}",
  ".ctl-btns{display:flex;flex-wrap:wrap;gap:5px;margin:6px 0}",
  ".ctl-btns button.run{background:#eff6ff;border-color:#bfdbfe;color:#1d4ed8}",
  ".ctl-btns button:disabled{opacity:.45;cursor:not-allowed}",
  ".ctl-sec{font-size:10px;letter-spacing:.08em;text-transform:uppercase;color:#64748b;margin:8px 0 4px}",
  "#ctlOut{max-height:150px;overflow:auto;margin:0;padding:7px;border-radius:8px;background:#0f172a;color:#e2e8f0;font:11px/1.45 ui-monospace,monospace;white-space:pre-wrap;word-break:break-all}",
  "#ctlOut.deny{background:#450a0a;color:#fecaca}",
  ".ctl-q{display:flex;align-items:center;gap:6px;padding:4px 0;border-bottom:1px dashed #e2e8f0}",
  ".ctl-q span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}",
  ".ctl-warn{color:#b91c1c;font-size:11px}",
  ".ctl-empty{color:#94a3b8;font-size:11px;padding:3px 0}"
].join("");
function install() {
  const st = mk("style"); st.textContent = CSS; document.head.append(st);
  const p = mk("section"); p.id = "ctlPanel";
  const head = mk("div", "ctl-head"), dot = mk("span", "ctl-dot", "KONSOL OFFLINE");
  dot.id = "ctlState"; head.append(mk("h2", null, "KONSOL"), dot);
  const row = mk("div", "ctl-row"), task = mk("select"), btnC = mk("button", null, "Bağlantıyı denetle");
  task.id = "ctlTask"; task.title = "Görev seç";
  btnC.type = "button";
  row.append(task, btnC);
  const fDid = mk("div", "ctl-row"), did = mk("input"), warn = mk("span", "ctl-warn");
  did.id = "ctlDid"; did.placeholder = "D-125"; fDid.append(did, warn);
  const fMsg = mk("div", "ctl-row"), msg = mk("input");
  msg.value = "office console commit"; msg.placeholder = "commit mesaji"; fMsg.append(msg);
  const fEmit = mk("div", "ctl-row"), eTask = mk("input"), eRole = mk("input"), eAct = mk("input"), eSt = mk("input");
  eTask.placeholder = "T1"; eTask.size = 3; eRole.placeholder = "BUILDER"; eRole.size = 5;
  eAct.placeholder = "TRANSITION:IN_PROGRESS"; eAct.size = 8; eSt.value = "OK"; eSt.size = 3;
  fEmit.append(mk("span", "ctl-sec", "emit"), eTask, eRole, eAct, eSt);
  const fGen = mk("div", "ctl-row"), gText = mk("input"), gAcu = mk("input");
  gText.placeholder = "genel görev metni (GEN-… için)"; gText.size = 24; gText.maxLength = 2000;
  gAcu.placeholder = "acu"; gAcu.size = 2; gAcu.value = "1"; gAcu.title = "ACU limiti 1-3";
  fGen.append(mk("span", "ctl-sec", "genel"), gText, gAcu);
  const btns = mk("div", "ctl-btns"), out = mk("pre"), queue = mk("div");
  btns.id = "ctlBtns"; out.id = "ctlOut"; out.textContent = "(cikti yok)"; queue.id = "ctlQueue";
  const pilot = mk("pre");
  pilot.style.whiteSpace = "pre-wrap";
  pilot.style.overflowWrap = "anywhere";
  pilot.hidden = true;
  p.append(head, row, fDid, pilot, fMsg, fEmit, fGen, mk("div", "ctl-sec", "NİYET"), btns,
           mk("div", "ctl-sec", "ÇIKTI (tail ≤40)"), out,
           mk("div", "ctl-sec", "ONAY KUYRUĞU"), queue);
  document.body.append(p);
  return { dot, task, btnC, did, warn, msg, eTask, eRole, eAct, eSt, btns, out, queue, pilot, gText, gAcu };
}
const ui = install();
const closeButton = mk("button", "run", "Sağlayıcı kaydıyla kapat");
const stopButton = mk("button", "run", "Durdur");   // D-254: kartin saglayici oturumunu sonlandir
for (const b of [closeButton, stopButton]) { b.type = "button"; b.hidden = true; }
const stopping = new Set();   // istegi suren gorevler
let stopTarget = null;
ui.closePilot = closeButton;
const acceptButton = mk("button", "run", "Kabul"), rejectButton = mk("button", "run", "Ret");
for (const rb of [acceptButton, rejectButton]) { rb.type = "button"; rb.hidden = true; }
const inspectButton = mk("button", "run", "İncelet (en çok 1 ACU)");
inspectButton.type = "button"; inspectButton.hidden = true;
let inspectState = null, inspectKey = "", inspectAt = 0;   // D-251: ayri oturumun inceleme sonucu
let closureTarget, reviewState = null, detailKey = "", detailFailed = false;
function hideReview() { reviewState = null; acceptButton.hidden = rejectButton.hidden = true; }
function hideClose() {
  closureTarget = stopTarget = null;
  closeButton.hidden = stopButton.hidden = true;
}
async function closePilot() {
  const target = closureTarget;
  if (!target || !session || !badge.online || badge.stale || conflicts.has(target.card.task_id)) return;
  const version = invalidate();
  const card = target.card, beyan = target.stop?.adim === "saglayici";
  // D-270: kimliksiz kartta oturum hala calisiyor olabilir; terminated'i sunucu saglayicidan denetler
  const denetli = !card.session_id || card.verification === "session_mismatch";
  const risk = !denetli ? "" : "DİKKAT: " + (card.session_id ? "Sağlayıcı bu kart için başka bir oturum kimliği bildirdi. " :
    "Bu kartta oturum kimliği yok. ") + "Sağlayıcıda oturum açılmış ve hâlâ çalışıyor olabilir. " +
    "Çalışırken kapatırsanız yeni görev onunla birlikte çalışır ve ikisi de ücretlidir.";
  const outcome = window.prompt((risk ? risk + "\nÖnce sağlayıcı ekranında " + card.task_id + " görevini arayın.\n" +
    "terminated: oturumu buldunuz ve bitti; " + (card.session_id ? "ofis karttaki kimliği" : "kimliğini yazarsınız, ofis") + " sağlayıcıdan denetler.\n" +
    (card.session_id ? "not_created: bu kartta kullanılamaz; kimlik yazılı.\n\n"
      : "not_created: sağlayıcı oturumun açılmadığını doğruladı. Listede bulamamak bunu kanıtlamaz.\n\n") : "") +
    "Sağlayıcı kaydındaki kesin sonuç: terminated veya not_created");
  if (!["terminated", "not_created"].includes(outcome)) {
    if (outcome) ui.warn.textContent = "Yanıt tanınmadı; terminated veya not_created yazın. Kart kapatılmadı.";
    return;
  }
  const sid = outcome === "terminated" ? card.session_id || window.prompt("Kanıttaki oturum kimliği") : null;
  if (outcome === "terminated" ? !sid : card.session_id) {
    ui.warn.textContent = "Oturum ve sonuç uyuşmuyor";
    return;
  }
  const reference = window.prompt("Sağlayıcı kanıtının vaka numarası (sır veya URL girmeyin)",
    target.stop ? (beyan ? "durdur-beyan-" : "durdur-") + card.task_id : "");
  if (!reference || !current(version)) return;
  if (reference.startsWith("durdur-beyan-" + (beyan ? card.task_id : "")) !== beyan) {
    ui.warn.textContent = beyan ? "Vaka numarası durdur-beyan-" + card.task_id + " ile başlamalı; kart kapatılmadı."
      : "durdur-beyan- yalnız bitişi ofisin görmediği kapanışta kullanılır; kart kapatılmadı.";
    return;
  }
  const { journal_id, event_seq, event_sha256 } = target;
  const body = { kind: "pilot", mode: "close", decision_id: "D-209", task_id: card.task_id,
    source_sha: card.source_sha, journal_id, event_seq, event_sha256, outcome,
    provider_session_id: sid, evidence_ref: reference, provider_verified: true,
    ...(beyan ? { bitis: "saglayicida_goruldu" } : {}) };
  const summary = [card.task_id, card.source_sha, "Olay " + event_seq, event_sha256, outcome,
    sid || "Oturum oluşmadı", reference, ...(beyan ? ["Ofis bu oturumun bittiğini doğrulayamadı. " +
      "Oturum çalışıyorsa yeni görev onunla birlikte çalışır."] : []), ...(risk ? [risk] : [])].join("\n");
  if (!window.confirm(summary + "\nBu denemeye ait kesin sağlayıcı kaydını doğruladınız mı?")) return;
  const valid = () => current(version) && closureTarget?.event_sha256 === event_sha256 && pilotTask === card.task_id;
  if (!valid()) return;
  try {
    let r = await call("/intent", { method: "POST", headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify(body) });
    if (!valid()) return;
    if (r.body?.needs_confirm) {
      if (!window.confirm(summary + "\nKapanış kaydedilsin mi?") || !valid()) return;
      r = await confirmed(body, r.body.approval);
    }
    if (!current(version)) return;
    if (r.code === 409 && denetli && outcome === "terminated") ui.warn.textContent = card.task_id + " · " + (r.body?.tail || "Kart kapatılmadı: " +
      "bu oturumun bittiği sağlayıcıdan doğrulanamadı. Oturum sürüyor, kimlik bu göreve ait değil ya da sağlayıcıya ulaşılamıyor " +
      "olabilir. Sağlayıcı ekranında bitirin, sonra yeniden deneyin.");
    hideClose();
    readVersion++;
    if (r.code === 200) showPilot(r.body.card);
    render(r.code, r.body);
  } catch {
    if (current(version)) { hideClose(); offline(); }
  }
}
closeButton.addEventListener("click", closePilot);
function stopText(stop) {
  const kuyruk = stop.gonderildi && !stop.bitti ? " Oturumun bittiği doğrulanamadı; sağlayıcı ekranına bakın." : "";
  const metin = {
    suruyor: "sürüyor…",
    sonuc_geldi: stop.gonderildi ? "Durdurma istendi ve karta geçerli çıktı işlendi. Çıktı yarım olabilir; dikkatle inceleyin."
      : "Sonuç durdurmadan önce hazırdı; durdurma isteği gönderilmedi.",
    sonuc_gecersiz: "Çıktı doğrulanamadı; kart kabul edilmedi.",
    durduruldu: "Oturum sonlandı.", zaten_bitmis: "Oturum zaten bitmişti; durdurma isteği gönderilmedi.",
    sonuc_hazir: "Geçerli sonuç var ama karta yazılamadı." + (stop.gonderildi ? "" : " Durdurma isteği gönderilmedi."),
    istek_kabul: "Sağlayıcı isteği aldı.", belirsiz: "Durdurma isteğinin sonucu belirsiz.",
    ulasilamadi: "Durdurulmadı: sağlayıcıya ulaşılamadı.", bulunamadi: "Durdurulmadı: oturum sağlayıcıda bulunamadı.",
    ayar_eksik: "Durdurulmadı: anahtar veya kuruluş ayarı eksik.", yetki_yok: "Durdurulmadı: sağlayıcı izin vermedi (401/403). Anahtarı ve yetkisini denetleyin.",
    hiz_siniri: (stop.gonderildi ? "Durdurma isteğinin sonucu belirsiz" : "Durdurulmadı") +
      ": sağlayıcının istek sınırı aşıldı (429). Bir süre bekleyip yeniden deneyin.",
    acilis_oncesi: "geçmişi bilinmiyor: görev, ofis son kez açılmadan önce başladı. Durdur'a basarsanız bitiş sağlayıcıdan okunur.",
    kimlik_uyusmuyor: "Durdurulmadı: sağlayıcı kaydı kartla uyuşmuyor." }[stop.durum] || "Sonuç okunamadı.";
  const yazim = stop.yazilamadi && stop.durum !== "sonuc_hazir" ? " Sonuç karta yazılamadı; servis günlüğüne bakın." : "";
  const adim = {
    kapat: "Sonraki adım: Sağlayıcı kaydıyla kapat.", karar: "Sonraki adım: Kabul veya Ret.",
    incele: "Yalnız teslim edilen satırlar doğrulandı; görev tamamlanmış sayılmaz.",
    bekle: stop.durum === "suruyor" ? "" : "Kart henüz güncellenmedi; güncellenince gösterdiği adımı izleyin.",
    bulut: "Kart bulutta güncellenecek; o zamana kadar kapatmayın.",
    saglayici: "Sağlayıcı ekranında bittiğini görmeden kapatmayın.", yok: "Bu kart yeni görevi engellemez." }[stop.adim] || "";
  return ("Durdurma  " + metin + (stop.durum === "suruyor" ? "" : yazim + kuyruk) + " " + adim).trim();
}
async function stopPilot() {
  const target = stopTarget, task = target?.card.task_id;
  if (!target || !session || !badge.online || badge.stale || stopping.has(task) || conflicts.has(task)) return;
  const { card, journal_id, event_seq, event_sha256 } = target, version = invalidate();
  const body = { kind: "pilot", mode: "stop", decision_id: "D-209", task_id: task,
    source_sha: card.source_sha, journal_id, event_seq, event_sha256 };
  const valid = () => current(version) && pilotTask === task;
  const soru = task + " durdurulsun mu?\nOturum " + card.session_id + "\nBu işlem geri alınamaz. Yarım kalan sonuç kaybolabilir." +
    (task.startsWith("GEN-R-") ? "\nİnceleme yeniden istenemez." : "");
  let sent = false, note = "Durdurma gönderilmedi; kart veya bağlantı değişti. Kartı yeniden seçin.";
  const kayip = "Durdurma sonucu bilinmiyor; yanıt gelmedi. İstek yinelenmedi.";
  stopping.add(task); stopButton.hidden = true;
  try {
    let r = await call("/intent", { method: "POST", headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify(body) });
    if (r.code === 200 && r.body?.needs_confirm && valid()) {
      if (!window.confirm(soru)) note = "Durdurma gönderilmedi; onay verilmedi.";
      else if (await checkIntents() && valid()) {   // onay penceresi sayfayi durdurur; o sirada kopan baglanti simdi gorulur
        sent = true;
        ui.warn.textContent = task + " · Durdurma sürüyor…";
        r = await confirmed(body, r.body.approval);
      }
    }
    if (r.code === 401 || r.code === 403) fail(r.code);
    if (sent && r.body?.stop) note = stopText(r.body.stop);
    else if (sent && r.code >= 500) note = kayip;
    else if (r.code !== 200) note = "Durdurma yapılmadı; HTTP " + r.code + " " + (r.body?.error || "") + ". Kartı yeniden okuyun.";
  } catch { if (sent) note = kayip; }
  stopping.delete(task);
  // Surum degisse de yazilir: sonuc kaybolmaz. Kalici gosterim sunucudaki stop alanindan gelir.
  ui.warn.textContent = task + " · " + note + (sent && pilotTask !== task ? " Ayrıntı için kartı yeniden seçin." : "");
  if (pilotTask === task) refreshPilot();
}
stopButton.addEventListener("click", stopPilot);
const selection = mk("div", "ctl-sec");
ui.task.parentElement?.after(selection);
let conflicts = new Set();
const preview = import.meta.url.startsWith("data:");
badge.stale = !preview;
document.addEventListener("office-board", event => syncBoard(event.detail));
document.addEventListener("office-view", invalidate);
function setOnline(on, forget = false) {   // forget: yetki reddi; gorev de unutulur, kart kendiliginden donmez
  if (!on && badge.online) invalidate();
  const back = on && !badge.online;
  if (!on) forget ? clearPilot() : suspendPilot();
  badge.online = on;
  if (back) pilotTask ? refreshPilot() : resumePilot();
  const warning = document.getElementById("controlWarning");
  if (warning) warning.textContent = on ? "" : "Konsol çevrimdışı · Güncel değil";
  ui.dot.className = "ctl-dot" + (on ? " on" : "");
  ui.dot.textContent = on ? "KONSOL ONLINE" : "KONSOL OFFLINE · Güncel değil";
}
const tail = (t) => String(t || "").split("\n").slice(-TAIL_MAX).join("\n") || "(bos)";
function render(code, body) {
  const lines = ["HTTP " + code];
  if (body && body.kind) lines.push("kind=" + body.kind + "  exit=" + body.exit);
  if (body && body.denied) lines.push("denied=true  (gate DENY — commit calistirilmadi)");
  if (body && body.error) lines.push("error=" + body.error);
  lines.push("", tail(body && body.tail));
  ui.out.textContent = lines.join("\n");
  ui.out.className = body && body.denied ? "deny" : "";
}
function fail(code) {
  ui.out.className = "deny"; ui.out.textContent = ERR[code] || ("KONSOL HATASI — HTTP " + code);
  if (code === 401 || code === 403) setOnline(false, true);
}
function offline() { checkIntents(); fail(0); }   // rozet yalniz /intents sonucundan; POST hatasi rozeti dogrudan DEGISTIRMEZ
async function call(path, init) {
  const res = await fetch(CTL + path, Object.assign({ cache: "no-store", redirect: "error", credentials: "omit", signal: AbortSignal.timeout(120000) }, init));
  let body = null;
  try { body = await res.json(); } catch { body = null; }
  return { code: res.status, body };
}
const authHeaders = () => (session ? { "X-Office-Session": session } : {});
function gateVerdict(body) {
  // gate ciktisinin SON json satiri otorite; satir yoksa fail-closed DENY (server ile ayni kural)
  for (const l of String((body && body.tail) || "").split("\n").reverse()) {
    const s = l.trim();
    if (s.startsWith("{")) { try { return JSON.parse(s).allowed === true; } catch { return false; } }
  }
  return false;
}
function syncCommit() {
  const b = ui.btns.querySelector('[data-kind="commit"]');
  if (!b) return;
  b.disabled = !gateAllowed;
  b.title = gateAllowed ? "gate ALLOW — commit edilebilir" : "once gate intent'i ALLOW dondurmeli";
}
function buildButtons(list) {
  ui.btns.textContent = "";
  for (const k of list) {
    const b = mk("button", "run", k.kind === "pilot" ? k.label : k.kind);
    b.type = "button"; b.dataset.kind = k.kind; b.title = k.argv || "";
    b.addEventListener("click", () => run(k.kind));
    ui.btns.append(b);
  }
  syncCommit();
}
function intentBody(kind, did) {
  const b = { kind, decision_id: did, task_id: ui.task.value || ui.eTask.value.trim() };
  if (kind === "commit") b.message = ui.msg.value.trim();
  if (kind === "pilot" && /^GEN-/.test(b.task_id)) {
    b.task_text = ui.gText.value.trim();
    b.acu = parseInt(ui.gAcu.value, 10) || 1;
  }
  if (kind === "emit") {
    b.task_id = ui.eTask.value.trim(); b.role = ui.eRole.value.trim();
    b.action = ui.eAct.value.trim(); b.status = ui.eSt.value.trim();
    b.detail = "konsol emit (D-125)";
  }
  return b;
}
let pilotTask = "", autoPilotId = "", readVersion = 0;
// D-257: kopmada yalniz gorev kimligi saklanir; epoch eski yanitlari dusurur. resumeSeen: gorev panoda goruldu.
let resumeTask = "", resumeSeen = false, pilotEpoch = 0, reads = new AbortController();
// Yalniz /pilot okumalari iptal edilir; /intent istekleri edilmez, sonucu belirsiz kalmasin.
function abortReads() { reads.abort(); reads = new AbortController(); }
const readSignal = ms => AbortSignal.any ? AbortSignal.any([reads.signal, AbortSignal.timeout(ms)]) : AbortSignal.timeout(ms);
const onBoard = task => rows.some(row => row[1] === task && row[2] === "D-209");
function clearPilot() {
  resumeTask = "";
  pilotEpoch++;
  abortReads();
  hideClose();
  hideReview();
  detailKey = "";
  inspectState = null; inspectKey = ""; inspectAt = 0; inspectButton.hidden = true;
  readVersion++;
  pilotTask = "";
  ui.pilot.hidden = true;
  ui.pilot.textContent = "";
}
function suspendPilot() {
  const task = session ? pilotTask || resumeTask : "";
  const seen = onBoard(task) || (task === resumeTask && resumeSeen);
  clearPilot();
  if (!task) return;
  resumeTask = task;
  resumeSeen = seen;
  ui.pilot.textContent = task + " · Bağlantı kesildi; kart bağlantı dönünce yeniden okunur";
  ui.pilot.hidden = false;
}
function resumePilot() {
  if (!resumeTask || !badge.online) return;
  const task = resumeTask;
  if (badge.stale) {
    ui.pilot.textContent = task + " · Görev verisi güncel değil; kart pano yenilenince yeniden okunur";
    return;
  }
  const gone = resumeSeen && !onBoard(task);   // hic gorulmediyse yeni gonderilmistir, pano henuz yetismemistir
  clearPilot();
  if (gone) return;
  pilotTask = task;
  refreshPilot();
}
function showPilot(card, target) {
  if (!card || card.task_id !== pilotTask) return;
  // Keep the retry ID through an uncertain response. Only retire an automatic ID
  // once the matching card has a result, including results received by polling.
  const uncertain = ["submission_uncertain", "missing_session", "result_timeout",
    "result_unavailable", "session_mismatch", "builder_stopped", "access_denied"].includes(card.verification);
  hideClose();
  const live = !badge.stale && !conflicts.has(card.task_id) && target?.event_sha256, stop = target?.stop;
  const held = uncertain && card.state === "ON_HOLD";
  if (live && held && (!stop || ["kapat", "saglayici"].includes(stop.adim))) {
    closureTarget = target;
    closeButton.textContent = stop?.adim === "saglayici" ? "Sağlayıcıda bittiğini gördüm, kapat" : "Sağlayıcı kaydıyla kapat";
    closeButton.hidden = false;
  }
  if (live && card.session_id && (held || card.state === "IN_PROGRESS") && !stop?.bitti && stop?.durum !== "suruyor"
      && !stopping.has(card.task_id)) {
    stopTarget = target;
    stopButton.hidden = false;
  }
  const finished = card.state === "WAITING_DECISION" || card.state === "DONE" ||
    (card.state === "ON_HOLD" && !uncertain);
  if (autoPilotId === card.task_id && finished) {
    if (ui.eTask.value === autoPilotId) ui.eTask.value = "";
    autoPilotId = "";
  }
  const genel = card.server === "genel-serit-v1";
  const fc = typeof card.files_changed === "number" ? card.files_changed : -1;
  const fcUyari = fc > 0 ? "  READ-ONLY IHLALI — " + fc + " dosya değişmiş" : "  (builder beyanı — doğrulanmadı)";
  const revLen = genel && card.verification === "operator_review" && card.state === "WAITING_DECISION" && target?.event_sha256;
  const okunur = genel && target?.event_sha256 && (revLen || /^closed_(accepted|rejected)$/.test(card.verification));
  if (okunur) fetchDetail(card, target); else hideReview();
  if (!revLen) acceptButton.hidden = rejectButton.hidden = true;
  const det = reviewState && reviewState.task === card.task_id ? reviewState : null;
  const inceleme = card.task_id.startsWith("GEN-R-");
  if (det && !inceleme) fetchInspect(card, target);
  const ins = det && !inceleme && inspectKey.startsWith(card.task_id + ":") ? inspectState || { durum: "getiriliyor" } : null;
  inspectButton.hidden = !(revLen && ins?.durum === "yok");
  const lines = genel ? [
    "GENEL ŞERİT · " + card.task_id + " · " + card.state + " · " + card.verification,
    "Kaynak SHA  " + card.source_sha,
    "Kaynak commit CI  " + (det && det.ci ? "ubuntu " + det.ci.ubuntu + " · windows " + det.ci.windows : !okunur ? "sonuç bekleniyor" : detailFailed ? "okunamadı" : "getiriliyor…"),
    "Builder  " + (card.session_id || "Oturum doğrulanmadı"),
    "Değişen dosya  " + (fc >= 0 ? String(fc) : "?") + fcUyari,
    "Builder özeti (" + (det && det.summary ? "sha256 doğrulandı" : "henüz yok") + ")",
    det && det.summary ? det.summary : "(sonuç burada görünecek — metin journal'a yazılmaz)",
    ...(ins ? ["", "İnceleme (ayrı Devin oturumu, bağımsız değil)  " + inspectText(ins)] : []),
    ...(ins?.durum === "bitti" ? [ins.gerekce || "(gerekçe yazılmadı)"] : [])
  ] : [
    "D-205 · " + card.task_id + " · " + card.state,
    "Kaynak SHA  " + card.source_sha,
    "Builder  " + (card.session_id || "Oturum doğrulanmadı"),
    "Doğrulama  " + card.verification,
    "Doğrulanan dosyalar  " + card.files.length + " / 14",
    card.report, card.server
  ];
  if (Array.isArray(target?.calisma)) lines.push("", "Çalışma durumu", ...target.calisma);
  if (stop) lines.push("", stopText(stop));
  if (target?.stop_review) lines.push("", "İnceleme durduruldu; karar yarım olabilir, dayanak almayın.");
  if (card.state === "SCHEDULED") lines.push("", "Oturum kimliği henüz bilinmiyor; Durdur kullanılamaz, sağlayıcı ekranına bakın.");
  for (const file of card.files) {
    lines.push("", file.path, "Belge L" + file.doc_lines.join(", ") + " · Kaynak L" + file.source_line);
  }
  ui.pilot.textContent = lines.join("\n") + "\n";   // D-264: dugmeler kendi satirinda; metin uzunlugu yatay yerlerini degistirmez
  if (det?.summary && !card.closure && revLen) { acceptButton.hidden = rejectButton.hidden = false; }
  ui.pilot.append(acceptButton, rejectButton, inspectButton, stopButton, closeButton);   // gec gelen dugme sona eklenir
  ui.pilot.hidden = false;
}
async function fetchDetail(card, target) {
  const key = card.task_id + ":" + target.event_sha256;
  if (detailKey === key) return;
  detailKey = key;
  detailFailed = false;
  abortReads();   // ayni kartin onceki olayina ait okuma da birikmez
  const epoch = pilotEpoch, mine = () => detailKey === key && pilotEpoch === epoch;
  // Okunamazsa 30 sn sonra yeniden denenir; 5 sn'lik kart yoklamasi bu istegi gecersiz kilmaz.
  const failed = () => {
    if (!mine()) return;
    detailFailed = true;
    setTimeout(() => { if (mine() && detailFailed) detailKey = ""; }, 30000);
  };
  try {
    const r = await call("/pilot", { method: "POST", headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify({ task_id: card.task_id, detail: true }), signal: readSignal(40000) });
    if (!mine()) return;
    if (r.code === 200 && r.body?.summary && r.body.detail_nonce) {
      reviewState = { task: card.task_id, summary: r.body.summary, ci: r.body.ci || null,
        nonce: r.body.detail_nonce, journal_id: target.journal_id, event_seq: target.event_seq,
        event_sha256: target.event_sha256, source_sha: card.source_sha, summary_sha256: r.body.summary_sha256 };
    } else failed();
    refreshPilot();
  } catch { failed(); }
}
function inspectText(ins) {
  return { yok: "yapılmadı", istenemez: "bu görev için istenemez", suruyor: "sürüyor…", alinamadi: "sonuç alınamadı",
    getiriliyor: "getiriliyor…", okunamadi: "okunamadı",
    bitti: { dogru: "DOĞRU", yanlis: "YANLIŞ", belirsiz: "BELİRSİZ" }[ins.karar] || "BELİRSİZ" }[ins.durum] || "okunamadı";
}
async function fetchInspect(card, target) {
  // Kesin sonuctan sonra yoklama durur; surerken ve hata halinde en sik 10 sn'de bir.
  const key = card.task_id + ":" + target.event_sha256;
  if (inspectKey !== key) { inspectKey = key; inspectState = null; inspectAt = 0; }
  if (["yok", "istenemez", "alinamadi", "bitti"].includes(inspectState?.durum) || Date.now() - inspectAt < 10000) return;
  inspectAt = Date.now();
  const epoch = pilotEpoch;
  let next = { durum: "okunamadi" };
  try {
    const r = await call("/pilot", { method: "POST", headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify({ task_id: card.task_id, review: true }), signal: readSignal(40000) });
    if (r.code === 200 && r.body?.durum) next = r.body;
  } catch { /* okunamadi olarak kalir, yeniden denenir */ }
  if (inspectKey !== key || pilotEpoch !== epoch) return;
  inspectState = next;
  refreshPilot();
}
async function inspectPilot() {
  const task = pilotTask;
  if (!reviewState || reviewState.task !== task || !session || !badge.online || badge.stale) return;
  const version = invalidate();
  const body = { kind: "pilot", mode: "inspect", decision_id: "D-209", task_id: task };
  const valid = () => current(version) && pilotTask === task;
  try {
    let r = await call("/intent", { method: "POST", headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify(body) });
    if (!valid()) return;
    if (r.body?.needs_confirm) {
      if (!window.confirm(task + " sonucu ayrı bir Devin oturumunda incelensin mi? En çok 1 ACU harcar.") || !valid()) return;
      r = await confirmed(body, r.body.approval);
    }
    if (!current(version)) return;
    inspectState = null; inspectAt = 0;
    render(r.code, r.body);
    refreshPilot();
  } catch { if (current(version)) offline(); }
}
inspectButton.addEventListener("click", inspectPilot);
async function reviewPilot(outcome) {
  const st = reviewState;
  if (!st || st.task !== pilotTask || !session || !badge.online || badge.stale) return;
  const version = invalidate();
  const body = { kind: "pilot", mode: "review", decision_id: "D-209", task_id: st.task,
    source_sha: st.source_sha, journal_id: st.journal_id, event_seq: st.event_seq, event_sha256: st.event_sha256,
    summary_sha256: st.summary_sha256, outcome, detail_nonce: st.nonce };
  const ozet = st.summary.length > 900 ? st.summary.slice(0, 900) + "…" : st.summary;
  const ins = inspectState ? "\n\nİnceleme: " + inspectText(inspectState) : "";
  if (!window.confirm("Özet:\n" + ozet + ins + "\n\nKarar: " + outcome.toUpperCase() + " — devam?")) return;
  const valid = () => current(version) && reviewState === st && pilotTask === st.task;
  try {
    let r = await call("/intent", { method: "POST", headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify(body) });
    if (!valid()) return;
    if (r.body?.needs_confirm) {
      if (!window.confirm("Kapanış kaydedilsin mi? (" + outcome + ")") || !valid()) return;
      r = await confirmed(body, r.body.approval);
    }
    if (!current(version)) return;
    hideReview(); detailKey = ""; readVersion++;
    if (r.code === 200) { clearPilot(); pilotTask = st.task; refreshPilot(); }
    render(r.code, r.body);
  } catch { if (current(version)) offline(); }
}
acceptButton.addEventListener("click", () => reviewPilot("accepted"));
rejectButton.addEventListener("click", () => reviewPilot("rejected"));
async function refreshPilot() {
  if (!pilotTask || !session || !badge.online) return;
  const version = ++readVersion;
  try {
    const r = await call("/pilot", {
      method: "POST", headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify({ task_id: pilotTask }), signal: readSignal(10000)  // D-250: Windows ACL dogrulama maliyeti + kilit payi
    });
    if (version !== readVersion) return;
    if (r.code !== 200 || r.body?.card?.task_id !== pilotTask) throw new Error();
    showPilot(r.body.card, r.body);
  } catch {
    if (version !== readVersion) return;
    hideClose();
    ui.pilot.textContent = pilotTask + " · Güncel kayıt okunamadı";
    ui.pilot.hidden = false;
  }
}
async function post(kind, did, version) {
  let r = await call("/intent", {
    method: "POST",
    headers: Object.assign({ "Content-Type": "application/json" }, authHeaders()),
    body: JSON.stringify(intentBody(kind, did))
  });
  if (!current(version)) return;
  if (r.body?.needs_confirm) {
    const body = intentBody(kind, did);
    // Polling may have completed the task while its retry awaited confirmation.
    if (kind === "pilot" && !body.task_id) return;
    const detail = kind === "emit" ? [body.role, body.action, body.status].join(" ") : body.message;
    const label = kind !== "pilot" ? kind : /^GEN-/.test(body.task_id)
      ? "Genel görevi Builder'a gönder: " + body.task_text : "D-205 temiz Windows dosyalarını Builder ile çıkar";
    const prompt = [label, did, body.task_id, detail].filter(Boolean).join(" · ");
    if (!window.confirm(prompt + " — Onaylıyor musunuz?")) return;
    if (!current(version)) return;
    // Yanit gelmezse ya da ekran bu arada degisirse de yazilir: sonuc sessizce kaybolmaz.
    const not = metin => { if (kind === "pilot") ui.warn.textContent = body.task_id + " · " + metin; };
    try { r = await confirmed(body, r.body.approval); } catch (hata) { not(BELIRSIZ); throw hata; }
    if (r.code >= 500) not(r.body?.tail || BELIRSIZ);
    if (!current(version)) return;
  }
  if (kind === "pilot" && r.code === 503) hideClose();
  if (kind === "pilot" && r.body?.card) {
    clearPilot();
    pilotTask = r.body.card.task_id;
    showPilot(r.body.card);
  }
  render(r.code, r.body);
  if (r.code === 401 || r.code === 403) { fail(r.code); ui.warn.textContent = ERR[r.code]; }
  if (kind === "gate") { gateAllowed = r.code === 200 && r.body?.exit === 0 && gateVerdict(r.body); syncCommit(); }
  return r;
}
export async function confirmed(body, approval) {
  return call("/intent", {
    method: "POST", headers: { "Content-Type": "application/json", ...authHeaders() },
    body: JSON.stringify({ ...body, confirm: true, approval })
  });
}
function warnStale() { ui.warn.textContent = "Görev verisi doğrulanamadı"; }
export async function run(kind) {
  const task = ui.eTask.value.trim();
  const existing = !selected && rows.find(row => row[1] === task);
  const retry = kind === "pilot" && existing?.[2] === "D-209" && (task === autoPilotId || task === pilotTask);
  if (badge.stale || conflicts.has(task) || (existing && !retry)) return warnStale();
  if (!badge.online || (kind === "commit" && !gateAllowed)) return;
  const version = invalidate();
  if (kind === "pilot") {
    if (selected && (selected[2] !== "D-209" || !/^(D205|GEN)-/.test(selected[1]))) {
      ui.warn.textContent = "Yeni pilot için görev seçimini temizleyin";
      return;
    }
    ui.did.value = "D-209";
    if (!ui.eTask.value.trim()) {
      autoPilotId = "D205-" + crypto.randomUUID().slice(0, 12).toUpperCase();
      ui.eTask.value = autoPilotId;
    }
    const tid = ui.eTask.value.trim();
    if (/^GEN-/.test(tid)) {
      if (!/^GEN-[A-Z0-9][A-Z0-9_-]{0,17}$/.test(tid)) {
        ui.warn.textContent = "Genel görev kimliği örneği GEN-01";
        return;
      }
      if (!ui.gText.value.trim()) {
        ui.warn.textContent = "Genel görev için metin gerekli";
        return;
      }
    } else if (!/^D205-[A-Z0-9][A-Z0-9_-]{0,17}$/.test(tid)) {
      ui.warn.textContent = "Görev kimliği örneği D205-01 veya GEN-01";
      return;
    }
  }
  const did = ui.did.value.trim();
  if (!DID_RE.test(did) && (did || !["status", "health"].includes(kind))) {
    ui.warn.textContent = "gecersiz karar kimligi (D-000)";
    return;
  }
  const transfer = ui.eAct.value.trim().startsWith("TRANSITION:") && ui.eSt.value.trim() === "OK";
  const roleChanged = kind === "emit" && ui.eRole.value.trim() !== selected?.[3];
  if (selected && ((did && did !== selected[2]) || (roleChanged && !transfer))) {
    ui.warn.textContent = "Görev ve karar eşleşmiyor";
    return;
  }
  ui.warn.textContent = "";
  try { await post(kind, did, version); } catch { if (current(version)) offline(); }
}
export async function checkIntents() {
  if (!session) { badge.lastCode = null; setOnline(false); return null; }
  try {
    const r = await call("/intents", { headers: authHeaders(), signal: AbortSignal.timeout(1500) });
    const ok = (badge.lastCode = r.code) === 200 && !!r.body && Array.isArray(r.body.kinds);
    if (r.code === 401 || r.code === 403) {
      session = "";
      ui.warn.textContent = ERR[r.code];
    }
    setOnline(ok, !session);
    if (ok && !ui.btns.children.length) buildButtons(r.body.kinds);  // ilk baglanti zaman asimina ugradiysa
    return ok ? r.body : null;
  } catch { badge.lastCode = 0; setOnline(false); return null; }
}
export async function pair(ticket) {
  session = "";
  invalidate();
  setOnline(false);
  try {
    const result = await call("/pair", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ticket }), signal: AbortSignal.timeout(5000)
    });
    if (result.code !== 200 || !result.body?.session) {
      fail(result.code);
      return;
    }
    session = result.body.session;
    await connect();
  } catch { fail(0); }
}
export async function connect() {
  if (!session) { setOnline(false); ui.warn.textContent = "OFIS_AC ile açın"; return; }
  const body = await checkIntents();
  if (!body) return badge.lastCode === 401 || badge.lastCode === 403 ? fail(badge.lastCode) : offline();
  ui.warn.textContent = "";
  const kinds = body.kinds; buildButtons(kinds);
  ui.out.textContent = kinds.length + " niyet yuklendi: " + kinds.map((k) => k.kind).join(", ");
}
export function selectTask(row) {
  invalidate();
  autoPilotId = "";
  selected = row || null;
  selection.textContent = row ? row.slice(0, 4).join(" · ") : "";
  showTask(selection.textContent);
  document.dispatchEvent?.(new CustomEvent("office-selection", { detail: selected }));
  clearPilot();
  if (row?.[2] === "D-209" && /^(D205|GEN)-/.test(row[1])) {
    pilotTask = row[1];
    refreshPilot();
  }
  ui.eTask.value = ui.task.value = row?.[1] || "";
  ui.did.value = DID_RE.test(row?.[2]) ? row[2] : "";
  ui.eRole.value = row?.[3] || "";
  ui.warn.textContent = row && !ui.did.value ? "Geçersiz görev kararı" : "";
}
function updateTasks(board) {
  const same = JSON.stringify(rows) === JSON.stringify(board);
  if (same && ui.task.children.length && (!selected || rows.includes(selected))) return;
  rows = board;
  ui.task.textContent = "";
  const empty = mk("option", null, "Görev seç");
  empty.value = "";
  ui.task.append(empty);
  for (const row of rows) {
    const option = mk("option", null, row[1]);
    option.value = row[1]; option.dataset.decision = row[2];
    ui.task.append(option);
  }
  if (selected) {
    const latest = rows.find(row => row[1] === selected[1] &&
      row[2] === selected[2] && (row[3] === selected[3] || row[2] === "D-209"));  // pilot karti rol degistirerek ilerler
    if (JSON.stringify(latest) !== JSON.stringify(selected)) selectTask(latest);
    else {
      selected = latest;
      ui.task.value = latest[1];
    }
  }
}
function renderQueue(tasks, rows) {
  updateTasks(rows);
  ui.queue.textContent = "";
  if (!tasks.length) { ui.queue.append(mk("div", "ctl-empty", "onay bekleyen yok")); return; }
  for (const task of tasks) {
    if (task.startsWith("D205-") && rows.some(r => r[1] === task && r[2] === "D-209")) {
      ui.queue.append(mk("div", "ctl-q", task + " · Kanıtları görev kartından inceleyin"));
      continue;
    }
    const row = rows.find((r) => r[1] === task && r[0] === "WAITING_DECISION");
    if (!row) { ui.queue.append(mk("div", "ctl-empty", task + " — board satiri yok")); continue; }
    const line = mk("div", "ctl-q"), b = mk("button", null, "ONAYLA");
    b.type = "button"; b.addEventListener("click", () => approve(task, row[3], row[2]));
    line.append(mk("span", null, task + " · " + row[3] + " · " + row[2]), b);
    ui.queue.append(line);
  }
}
async function approve(task, role, did) {
  if (!DID_RE.test(did)) { ui.warn.textContent = "kuyruk karari gecersiz: " + did; return; }
  const row = rows.find((item) => item[1] === task && item[0] === "WAITING_DECISION");
  if (badge.stale || !badge.online || !row || row[2] !== did || row[3] !== role) return;
  selectTask(row);
  const version = revision;
  const body = { kind: "emit", decision_id: did, task_id: task, role,
                 action: "TRANSITION:IN_PROGRESS", status: "OK", detail: "insan onayi (D-125 konsol)" };
  try {
    const r = await call("/intent", { method: "POST",
      headers: Object.assign({ "Content-Type": "application/json" }, authHeaders()),
      body: JSON.stringify(body) });
    if (!current(version)) return;
    const result = r.body?.needs_confirm ? await confirmed(body, r.body.approval) : r;
    if (current(version)) render(result.code, result.body);
  } catch { if (current(version)) offline(); }
}
export function syncBoard(board) {
  if (!board && !badge.stale) invalidate();
  badge.stale = !board;
  ui.task.disabled = badge.stale;
  if (!board) { hideClose(); ui.queue.textContent = "Güncel değil"; return; }
  if (!selected && board.conflicts.has(ui.eTask.value.trim())) invalidate();
  conflicts = board.conflicts;
  if (closureTarget && conflicts.has(closureTarget.card.task_id)) hideClose();
  renderQueue(board.waiting, board.valid);
  resumePilot();
}
async function previewQueue() {
  const result = await fetch(BRIDGE + "/board");
  const board = await result.json();
  renderQueue(board.rows.filter(r => r[0] === "WAITING_DECISION").map(r => r[1]), board.rows);
}
ui.btnC.addEventListener("click", connect);
ui.task.addEventListener("change", () => selectTask(rows.find(row => row[1] === ui.task.value)));
document.addEventListener("office-task", event => {
  if (!badge.stale) selectTask(rows.find(row => row[1] === event.detail?.[1]));
});
ui.eTask.addEventListener("input", () => {
  autoPilotId = "";
  clearPilot();
  const task = ui.eTask.value;
  const row = rows.find((row) => row[1] === task);
  if (row || selected) {
    selectTask(row);
    ui.eTask.value = task;
  } else invalidate();
});
ui.did.addEventListener("input", () => {
  invalidate();
  clearPilot();
  const did = ui.did.value.trim();
  ui.warn.textContent = !did || DID_RE.test(did) ? "" : "beklenen bicim: D-000";
});
for (const field of [ui.msg, ui.eRole, ui.eAct, ui.eSt]) field.addEventListener("input", invalidate);
setInterval(() => {  // GEN kimligi yaziliyken dugme D-205 demez
  const b = ui.btns.querySelector('[data-kind="pilot"]');
  if (b) b.textContent = /^GEN-/.test(ui.eTask.value.trim()) ? "Genel görevi gönder" : "D-205 dosyalarını çıkar";
}, 500);
bindChat({ authHeaders, badge, confirmed, current, invalidate, onInvalidate, consoleUI: ui });
function launch() {
  const fragment = globalThis.location?.hash || "";
  if (!fragment.startsWith("#pair=")) return connect();
  history.replaceState(null, "", location.pathname);
  return pair(fragment.slice(6));
}
launch();
if (preview) { previewQueue(); setInterval(previewQueue, 2000); }
setInterval(refreshPilot, 5000);
setInterval(checkIntents, 5000);
export { ui };
