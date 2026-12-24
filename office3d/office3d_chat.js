/* D-208: console and chat share a transient viewer session and selection revision. */
let authHeaders, badge, confirmed, current, invalidate, consoleUI;
const CTL = "http://127.0.0.1:8767";
const MAXMSG = 40, TAIL_MAX = 12;
const mk = (tag, cls, txt) => {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (txt != null) n.textContent = txt;
  return n;
};
const CSS = [
  "#chatPanel{position:fixed;top:52px;left:12px;width:340px;max-height:calc(100vh - 175px);display:flex;flex-direction:column;z-index:15;padding:12px;border:1px solid #dbe3ef;border-radius:12px;background:rgba(255,255,255,.95);font:12px/1.5 system-ui,sans-serif;color:#0f172a;box-shadow:0 10px 30px rgba(15,23,42,.16)}",
  "#chatPanel h2{font-size:11px;letter-spacing:.1em;margin:0 0 8px;text-transform:uppercase}",
  "#chatLog{flex:1;min-height:120px;max-height:320px;overflow:auto;display:flex;flex-direction:column;gap:6px;margin-bottom:8px}",
  ".chat-msg{padding:6px 9px;border-radius:9px;white-space:pre-wrap;word-break:break-word;font-size:12px}",
  ".chat-user{align-self:flex-end;background:#eff6ff;border:1px solid #bfdbfe;color:#1d4ed8;max-width:88%}",
  ".chat-sys{align-self:flex-start;background:#f1f5f9;border:1px solid #e2e8f0;color:#475569;max-width:92%}",
  ".chat-res{align-self:flex-start;background:#0f172a;color:#e2e8f0;max-width:92%;font:11px/1.45 ui-monospace,monospace}",
  ".chat-card{align-self:stretch;background:#fffbeb;border:1px solid #fde68a;padding:8px;border-radius:9px}",
  ".chat-card .sum{font-weight:700;color:#92400e;margin-bottom:6px}",
  ".chat-card .row{display:flex;gap:6px}",
  ".chat-card button{padding:4px 10px;border:1px solid #dbe3ef;border-radius:7px;background:#f8fafc;font:inherit;cursor:pointer}",
  ".chat-card button.ok{background:#ecfdf3;border-color:#bbf7d0;color:#15803d}",
  ".chat-card button.no{background:#fef2f2;border-color:#fecaca;color:#b91c1c}",
  "#chatForm{display:flex;gap:6px}",
  "#chatText{flex:1;min-width:0;padding:6px 8px;border:1px solid #dbe3ef;border-radius:8px;font:inherit}",
  "#chatSend{padding:6px 12px;border:1px solid #bfdbfe;border-radius:8px;background:#eff6ff;color:#1d4ed8;font:inherit;cursor:pointer}",
  ".chat-hint{color:#94a3b8;font-size:10px;margin-top:6px}"
].join("");
function install() {
  const st = mk("style"); st.textContent = CSS; document.head.append(st);
  const p = mk("section"); p.id = "chatPanel";
  const log = mk("div"); log.id = "chatLog";
  const form = mk("div"); form.id = "chatForm";
  const input = mk("input"); input.id = "chatText"; input.placeholder = "ornek: durum · D-126 verify · D-126 commit mesaj ...";
  const send = mk("button", null, "GÖNDER"); send.id = "chatSend"; send.type = "button";
  form.append(input, send);
  p.append(mk("h2", null, "OFİS CHAT"), log, form,
           mk("div", "chat-hint", "WRITE niyetleri onay karti ister · belirsiz komut kosulmaz"));
  document.body.append(p);
  return { log, form, input, send };
}
const ui = install();
const context = mk("div", "chat-hint");
ui.log.parentElement?.insertBefore(context, ui.log);
export function showTask(text) { context.textContent = text; }
function push(cls, txt) {
  const node = mk("div", "chat-msg " + cls, txt);
  ui.log.append(node);
  while (ui.log.children.length > MAXMSG) ui.log.firstChild.remove();
  ui.log.scrollTop = ui.log.scrollHeight;
  return node;
}
const tail = (t) => String(t || "").split("\n").slice(-TAIL_MAX).join("\n");
let pendingCard = null;
export function bindChat(controller) {
  ({ authHeaders, badge, confirmed, current, invalidate, consoleUI } = controller);
  controller.onInvalidate(() => {
    pendingCard?.remove();
    pendingCard = null;
  });
  ui.input.addEventListener("input", () => invalidate());
}
async function postChat(body, version, balloon) {
  if (badge.stale) { push("chat-sys", "Güncel değil · görev verisi bekleniyor"); return; }
  // Control lets an explicit decision in the text override the form default.
  const option = consoleUI.task.selectedOptions?.[0];
  const mentions = [...body.text.matchAll(/\bd-?(\d{3})\b/gi)];
  if (body.task_id && ((option && body.decision_id !== option.dataset.decision) ||
      mentions.some(match => "D-" + match[1] !== body.decision_id))) {
    push("chat-sys", "Görev ve karar eşleşmiyor");
    return;
  }
  if (!badge.online) { push("chat-sys", "Önce OFIS_AC ile bağlanın"); return; }
  let r;
  try {
    const res = await fetch(CTL + "/intent", {
      method: "POST", cache: "no-store", redirect: "error", credentials: "omit",
      signal: AbortSignal.timeout(120000),
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify(body)
    });
    r = { code: res.status, body: await res.json() };
  } catch { if (current(version)) push("chat-sys", "KONSOL OFFLINE"); return; }
  // D-276: reddedilen deger balonda kalmaz; ekran bu arada degisse de silinir
  if (balloon && r.body?.error === "message_contains_secret") balloon.textContent = "(mesaj silindi: anahtar veya parola biçimli değer vardı)";
  if (!current(version)) return;
  const b = r.body || {};
  if (b.clarify) { push("chat-sys", "netleştirme: " + b.clarify); return; }
  if (b.error) { push("chat-sys", b.error === "message_contains_secret" && b.tail ? b.tail : "hata: " + b.error); return; }
  if (body.task_id && b.needs_confirm && b.decision_id !== body.decision_id) {
    push("chat-sys", "Görev ve onay kararı eşleşmiyor");
    return;
  }
  if (b.needs_confirm) { card(body, b, version); return; }
  if (b.chat) {
    push("chat-res", (b.summary || "niyet") + "  exit=" + b.exit + "\n" + tail(b.tail));
  }
}
async function decline(did) {
  const version = invalidate();
  push("chat-sys", "vazgeçildi — niyet çalıştırılmadı");
  const body = { kind: "emit", decision_id: did, task_id: "CHAT", role: "COMMITTER",
                 action: "chat_vazgec", status: "OK", detail: "write onayi reddedildi" };
  try {
    const res = await fetch(CTL + "/intent", {
      method: "POST", cache: "no-store", redirect: "error", credentials: "omit",
      signal: AbortSignal.timeout(8000),
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify(body)
    });
    const prompt = await res.json();
    if (current(version) && prompt.needs_confirm) await confirmed(body, prompt.approval);
  } catch { push("chat-sys", "İptal kaydı gönderilemedi"); }
}
function card(body, b, version) {
  const c = mk("div", "chat-msg chat-card");
  pendingCard = c;
  c.append(mk("div", "sum", ["ONAY GEREKİYOR", body.task_id, b.decision_id, b.summary].filter(Boolean).join(" · ")));
  const row = mk("div", "row"), ok = mk("button", "ok", "ONAYLA"), no = mk("button", "no", "VAZGEÇ");
  ok.type = "button"; no.type = "button";
  ok.addEventListener("click", () => {
    if (!current(version)) return;
    postChat({ ...body, confirm: true, approval: b.approval }, invalidate());
  });
  no.addEventListener("click", () => {
    if (current(version)) decline(b.decision_id);
  });
  row.append(ok, no); c.append(row);
  ui.log.append(c);
  while (ui.log.children.length > MAXMSG) ui.log.firstChild.remove();
  ui.log.scrollTop = ui.log.scrollHeight;
}
function sendCurrent() {
  const text = ui.input.value.trim();
  if (!text) return;
  ui.input.value = "";
  const balloon = push("chat-user", text);
  postChat({ kind: "chat", text, task_id: consoleUI.task.value,
             decision_id: consoleUI.did.value.trim() }, invalidate(), balloon);
}
ui.send.addEventListener("click", sendCurrent);
ui.input.addEventListener("keydown", (e) => { if (e.key === "Enter") sendCurrent(); });
push("chat-sys", "ofis chat hazir. ornek: durum · saglik · D-126 verify · D-126 commit mesaj <metin>");
