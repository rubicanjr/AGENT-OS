import { STATES } from "animation";

const roles = ["ARCHITECT", "BUILDER", "VERIFIER", "COMMITTER", "SYSTEM"];
export const tasks = roles.map((role, i) => ({
  role, id: "T-0" + (i+1), state: STATES[i]
}));
export const row = task => [task.state, task.id, "D-212", task.role, "OK"];

function summary(id) {
  const selected = id ? tasks.filter(t => t.id === id) : tasks;
  return selected.map(t => [t.id,t.role,t.state].join(" · ")).join("\n");
}

// The interactive example has only in-memory data. No forwarded requests.
export async function fixture(url, init = {}) {
  const reply = (data, status = 200) => ({status, json: async () => data});
  const route = new URL(url).pathname;
  if (route === "/board") return reply({rows: tasks.map(row)});
  if (route === "/waiting") {
    return reply(tasks.filter(t => t.state === "WAITING_DECISION").map(t => t.id));
  }
  const body = JSON.parse(init.body || "{}");
  if (route === "/pair" && body.ticket === "preview") return reply({session:"offline-sample"});
  if (route === "/intents") return reply({kinds: [{kind:"status"}, {kind:"health"}]});
  if (route !== "/intent") return reply({error:"Örnek kapsamı dışında"},404);
  const chat = body.kind === "chat";
  const query = chat ? body.text.trim().toLocaleLowerCase("tr") : body.kind;
  let tail;
  if (["health","sağlık","saglik"].includes(query)) {
    tail = "Yerel örnek · " + tasks.length + " görev · " + STATES.length + " durum";
  } else if (["status","durum"].includes(query)) {
    tail = summary(body.task_id);
  } else if (chat) {
    return reply({clarify:"Önizlemede ‘durum’ veya ‘sağlık’ yazın."});
  } else {
    return reply({error:"Salt okunur örnek"},403);
  }
  return reply({kind:body.kind, chat, exit:0, tail, summary:"Önizleme"});
}
