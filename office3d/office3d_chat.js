/* D-126 OFIS_CHAT — ofis sohbet paneli. Deterministik sunucu ayristiricisina POST eder;
   WRITE kademesi icin sunucu needs_confirm dondurur, ONAYLA olmadan hicbir sey kosulmaz.
   Token #ctlToken input'undan GONDERIM aninda okunur (konsol ile ayni kaynak; localStorage YOK).
   Kullanici metni yalniz textContent ile basilir (innerHTML YOK). Kalicilik yok: oturum bellegi. */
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
function push(cls, txt) {
  ui.log.append(mk("div", "chat-msg " + cls, txt));
  while (ui.log.children.length > MAXMSG) ui.log.firstChild.remove();
  ui.log.scrollTop = ui.log.scrollHeight;
}
const tail = (t) => String(t || "").split("\n").slice(-TAIL_MAX).join("\n");
const didOf = () => {
  const d = document.getElementById("ctlDid");
  const v = d ? d.value.trim() : "";
  return /^D-[0-9]{3}$/.test(v) ? v : "D-126";
};
const tokenOf = () => {
  const t = document.getElementById("ctlToken");
  return t ? t.value.trim() : "";
};
async function postChat(text, confirm, pinDid) {
  const tok = tokenOf();
  if (!tok) { push("chat-sys", "once KONSOL'a baglan (token gerekli)"); return; }
  const body = { kind: "chat", decision_id: pinDid || didOf(), text };
  if (confirm) body.confirm = true;
  let r;
  try {
    const res = await fetch(CTL + "/intent", {
      method: "POST", cache: "no-store", signal: AbortSignal.timeout(120000),
      headers: { "Content-Type": "application/json", "X-Office-Token": tok },
      body: JSON.stringify(body)
    });
    r = { code: res.status, body: await res.json().catch(() => null) };
  } catch { push("chat-sys", "KONSOL OFFLINE — sunucu erisilemez"); return; }
  if (r.code === 401) { push("chat-sys", "TOKEN GECERSIZ — PowerShell: python tools/office_control.py --show-token"); return; }
  if (r.code === 403) { push("chat-sys", "ORIGIN REDDEDILDI"); return; }
  const b = r.body || {};
  if (b.clarify) { push("chat-sys", "netlestirme: " + b.clarify); return; }
  if (b.needs_confirm) { card(text, b); return; }
  if (b.error) { push("chat-sys", "hata: " + b.error); return; }
  if (b.chat) {
    const head = (b.summary || "niyet") + "  exit=" + b.exit;
    push("chat-res", head + "\n" + tail(b.tail));
    return;
  }
  push("chat-sys", "beklenmeyen yanit (HTTP " + r.code + ")");
}
async function decline(c) {
  // vazgec audit degeri tasir: WRITE onayinin reddi journal'a emit ile duser (T7: yalniz server yazar).
  c.remove();
  push("chat-sys", "vazgecildi — niyet kosulmadi");
  const tok = tokenOf();
  if (!tok) return;
  try {
    await fetch(CTL + "/intent", {
      method: "POST", cache: "no-store", signal: AbortSignal.timeout(8000),
      headers: { "Content-Type": "application/json", "X-Office-Token": tok },
      body: JSON.stringify({ kind: "emit", decision_id: didOf(), task_id: "CHAT", role: "COMMITTER",
                             action: "chat_vazgec", status: "OK", detail: "write onayi reddedildi" })
    });
  } catch { /* audit emit opsiyonel; offline ise sessiz */ }
}
function card(text, b) {
  const c = mk("div", "chat-msg chat-card");
  c.append(mk("div", "sum", "ONAY GEREKIYOR (WRITE): " + (b.summary || b.parsed_kind || "")));
  const row = mk("div", "row"), ok = mk("button", "ok", "ONAYLA"), no = mk("button", "no", "VAZGEÇ");
  ok.type = "button"; no.type = "button";
  ok.addEventListener("click", () => { c.remove(); postChat(text, true, b.decision_id); });
  no.addEventListener("click", () => decline(c));
  row.append(ok, no); c.append(row);
  ui.log.append(c);
  while (ui.log.children.length > MAXMSG) ui.log.firstChild.remove();
  ui.log.scrollTop = ui.log.scrollHeight;
}
function sendCurrent() {
  const t = ui.input.value.trim();
  if (!t) return;
  ui.input.value = "";
  push("chat-user", t);
  postChat(t, false);
}
ui.send.addEventListener("click", sendCurrent);
ui.input.addEventListener("keydown", (e) => { if (e.key === "Enter") sendCurrent(); });
push("chat-sys", "ofis chat hazir. ornek: durum · saglik · D-126 verify · D-126 commit mesaj <metin>");
/* [CAPABILITY_GAP: js_unit_tests_yok] yalniz node --check; DOM/fetch davranisi headless olculmedi
   [CAPABILITY_GAP: nlu_yok] ayristirma sunucuda deterministik gramer; serbest dogal dil anlama yok */
