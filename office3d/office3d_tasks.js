/* D-213: a single Bridge read supplies the viewer, console and waiting queue. */
import { STATES } from "./office3d_anim.js";

export const ROLES = ["ARCHITECT", "BUILDER", "VERIFIER", "COMMITTER", "SYSTEM"];
const nonempty = value => typeof value === "string" && value.length > 0 && value === value.trim();

export function reconcile(snapshot) {
  const { events, rows, waiting, seq, journal_error } = snapshot;
  if (journal_error || !Array.isArray(events) || seq !== events.length ||
      !Array.isArray(rows) || !Array.isArray(waiting)) throw Error("Geçersiz anlık görüntü");

  const transitions = new Map();
  const conflicts = new Set();
  let malformed = 0;
  for (const event of events) {
    if (event?.action === "PARSE_ERROR") {
      malformed++;
      continue;
    }
    const { task_id, action, status, role, decision_id } = event;
    if (![task_id, decision_id, action].every(nonempty) || !ROLES.includes(role) ||
        !["OK", "RED", "BLOCKED"].includes(status)) throw Error("Geçersiz olay");
    if (!action.startsWith("TRANSITION:") || status !== "OK") continue;
    const state = action.slice("TRANSITION:".length);
    if (!STATES.includes(state)) throw Error("Geçersiz durum");
    const previous = transitions.get(task_id);
    if (previous && previous.decision_id !== decision_id) conflicts.add(task_id);
    transitions.set(task_id, { status, action, decision_id, role });
  }

  const ids = new Set();
  const queue = new Set(waiting);
  if (queue.size !== waiting.length) throw Error("Yinelenen kuyruk kaydı");
  for (const row of rows) {
    if (!Array.isArray(row) || row.length !== 5 || !STATES.includes(row[0]) || !nonempty(row[1]) ||
        !nonempty(row[2]) || !ROLES.includes(row[3]) ||
        !["OK", "RED", "BLOCKED"].includes(row[4])) throw Error("Geçersiz pano");
    const [state, task, decision, role] = row;
    const event = transitions.get(task);
    if (ids.has(task) || queue.has(task) !== (state === "WAITING_DECISION") ||
        event?.action !== "TRANSITION:" + state || event.role !== role ||
        event.decision_id !== decision || !/^D-[0-9]{3}$/.test(decision)) conflicts.add(task);
    ids.add(task);
  }
  if (waiting.some(task => !ids.has(task)) || [...transitions.keys()].some(task => !ids.has(task))) {
    throw Error("Eksik pano satırı");
  }
  const valid = rows.filter(row => !conflicts.has(row[1]));
  return { rows, valid, conflicts, malformed, transitions,
    waiting: waiting.filter(task => !conflicts.has(task)) };
}

export function roleTask(board, role, selected) {
  const choices = board.valid.filter(row => row[3] === role);
  const row = choices.length === 1 ? choices[0] : choices.find(item =>
    item[1] === selected?.[1] && item[2] === selected[2] && item[3] === selected[3]);
  return { choices, row };
}

const BRIDGE = "http://127.0.0.1:8765";
let publish, offline, pending, timer;
export function startPolling(onBoard, onError) {
  publish = onBoard;
  offline = onError;
  refreshIfDue();
}

// Use one deadline for controls and the timer. A delayed timer can be serviced
// by the next interaction, without blocking the local action or polling twice.
let due = 0;
export function refreshIfDue() {
  if (pending || !publish || performance.now() < due) return pending;
  due = performance.now() + 2000;
  clearTimeout(timer);
  pending = readSnapshot().finally(schedule);
  return pending;
}

function schedule() {
  pending = null;
  const remaining = due - performance.now();
  // A timer may fire just before the deadline. Keep the next poll scheduled.
  timer = setTimeout(() => {
    if (performance.now() < due) schedule();
    else refreshIfDue();
  }, Math.max(1, Math.ceil(remaining)));
}

async function readSnapshot() {
  let board;
  try {
    const response = await fetch(BRIDGE + "/snapshot", {
      cache: "no-store", credentials: "omit", redirect: "error", signal: AbortSignal.timeout(1800)
    });
    if (response.status !== 200) throw Error("Bridge " + response.status);
    board = reconcile(await response.json());
  } catch (error) {
    offline(error);
    return;
  }
  publish(board);
}

export function renderBoard(container, board, selected, choose, stale) {
  const columns = STATES.map(state => {
    const column = document.createElement("div");
    column.className = "col";
    const rows = board.rows.filter(row => row[0] === state);
    const header = document.createElement("h2");
    header.textContent = state;
    const count = document.createElement("div");
    count.className = "n";
    count.textContent = rows.length;
    const ids = document.createElement("div");
    ids.className = "ids";
    if (!rows.length) ids.textContent = "—";
    for (const row of rows) {
      const button = document.createElement("button");
      const conflict = board.conflicts.has(row[1]);
      button.type = "button";
      button.disabled = stale || conflict;
      button.textContent = row[1] + (conflict ? " · doğrulanamadı" : "");
      button.title = row.slice(0, 4).join(" · ");
      button.setAttribute("aria-pressed", String(selected?.[1] === row[1]));
      button.onclick = () => { choose(row); refreshIfDue(); };
      ids.append(button);
    }
    column.append(header, count, ids);
    return column;
  });
  container.replaceChildren(...columns);
}

// Only publish a fully drawn scene. Cancellation must not depend on network completion.
export function viewSwitcher({ load, show, reset, notice, invalidate }) {
  let revision = 0;
  let current, loading;
  function classic(reason = "") {
    revision++;
    invalidate();
    current?.dispose();
    current = loading = null;
    reset();
    notice(reason);
  }
  async function isometric() {
    if (current || loading) return;
    loading = true;
    const version = ++revision;
    invalidate();
    notice("Modeller yükleniyor…");
    let candidate;
    try {
      candidate = await load();
      if (version !== revision) {
        candidate.dispose();
        return;
      }
      loading = false;
      current = candidate;
      invalidate();
      show(candidate);
      notice("");
    } catch (error) {
      if (version === revision) classic("Klasik · " + error.message + " · Yeniden denemek için İzometrik");
    }
  }
  return { classic, isometric };
}

export function roleMenu(container, choices, choose) {
  container.replaceChildren();
  if (!choices.length) return;
  const close = document.createElement("button");
  close.textContent = choices[0][3] + " · " + choices.length + " görev · Kapat";
  close.onclick = () => { choose(null); refreshIfDue(); };
  container.append(close);
  for (const row of choices) {
    const button = document.createElement("button");
    button.textContent = [row[1], row[2], row[0]].join(" · ");
    button.onclick = () => { choose(row); refreshIfDue(); };
    container.append(button);
  }
}

export function setupControls(switcher, getView) {
  const panels = document.getElementById("panels");
  const classic = document.getElementById("classic");
  const iso = document.getElementById("iso");
  const reset = document.getElementById("resetView");
  panels.onclick = () => {
    refreshIfDue();
    const hidden = document.body.classList.toggle("focus");
    panels.textContent = hidden ? "Panelleri göster" : "Panelleri gizle";
  };
  classic.onclick = () => { switcher.classic(); refreshIfDue(); };
  iso.onclick = () => { switcher.isometric(); refreshIfDue(); };
  reset.onclick = () => { getView()?.reset(); refreshIfDue(); };
}

export function viewButtons(active) {
  document.getElementById("classic").setAttribute("aria-pressed", String(!active));
  document.getElementById("iso").setAttribute("aria-pressed", String(active));
  document.getElementById("resetView").hidden = !active;
}
