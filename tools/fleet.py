#!/usr/bin/env python3
# fleet.py - D-109 filo katmani: coordinator + worker sozlesmesi + worktree izolasyonu + CDC lite. Yalniz stdlib.
# Kural: task durumu KAYDEDILMEZ, kalici olgulardan TURETILIR; stale dispatch done RED; group adres YASAK.
import contextlib, io, json, os, re, subprocess, sys, time

CAPABILITY_GAPS = ["real_worker_execution", "remote_federation", "git_worktree_real", "controller_handoff_real"]
TRANSITIONS = {"pending": {"ready"}, "ready": {"dispatched", "blocked"}, "dispatched": {"completed", "failed", "blocked"},
               "blocked": {"ready", "failed"}, "completed": set(), "failed": set()}
GROUP = re.compile(r"^@(all|idle|claude|codex|worktree:)")
CRED = re.compile(r"(sk-[A-Za-z0-9]{8,}|ghp_[A-Za-z0-9]{8,}|Bearer\s+[A-Za-z0-9._-]{8,}|AKIA[0-9A-Z]{12,})")
MAX_DEPTH, ACTIVITY_WINDOW = 4, 300

def check_transition(cur, new):
    if new not in TRANSITIONS.get(cur, set()):  # fail-closed: tanimsiz gecis reddi
        raise ValueError("gecersiz gecis: %s -> %s" % (cur, new))
    return new

def scrub(text):
    return CRED.sub("[ENV:REDACTED]", str(text if text is not None else ""))  # G5: credential duz yazilmaz

def worktree_path(project_id, session_id):
    return "worktrees/%s/%s" % (project_id, session_id)  # AO L391 sabit klasor (posix sozlesmesi)

def temp_branch(session_id):
    return "ao/%s/root" % session_id

def slugify_branch(prompt, session_id):
    words = [w for w in re.findall(r"[a-z0-9]+", str(prompt or "").lower()) if len(w) > 1][:3]
    return ("-".join(words)[:24].strip("-")) or str(session_id)  # ASCII yoksa session-id

def branch_name(session_id, prompt, pushed=False):
    return temp_branch(session_id) if pushed else "ao/%s/root" % slugify_branch(prompt, session_id)

def git_status(path, runner=None):
    run = runner or (lambda cmd: subprocess.run(cmd, capture_output=True, text=True, timeout=30))
    return (run(["git", "status", "--porcelain", "--", path]).stdout or "").strip()

def termination_guardrails(facts, now=None):
    # AO L964: uc kosul BIRLIKTE saglanmadan terminasyon yok
    now = time.time() if now is None else now
    dead = not facts.get("runtime_alive") and not facts.get("process_alive")
    idle = (now - float(facts.get("last_activity_ts") or 0)) >= ACTIVITY_WINDOW
    return bool(dead and idle and not facts.get("merged_pr_ownership"))

class Fleet:
    """Run->Task->Dispatch->worker_done->ack; durum turetilir, olgular saklanir."""

    def __init__(self, root=None, real_git=False):
        self.root, self.real_git = root, bool(real_git)
        self.run, self.tasks, self.dispatches, self.facts, self.inbox = None, {}, {}, {}, []
        self.events, self.seq = [], 0
        self.log_path = os.path.join(root, "change_log.jsonl") if root else None

    def emit(self, etype, payload):
        self.seq += 1
        ev = {"seq": self.seq, "type": etype, "payload": payload,
              "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        self.events.append(ev)
        if self.log_path:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        return ev

    def tail(self, cursor=0):
        return [e for e in self.events if e["seq"] > int(cursor or 0)]

    def create_run(self, objective):
        self.run = {"run_id": "RUN-%04d" % (self.seq + 1), "objective": str(objective), "inbox": []}
        self.emit("session.created", {"run_id": self.run["run_id"]})
        return self.run

    def create_task(self, spec, deps=None, parent=None):
        tid = "T-%04d" % (len(self.tasks) + 1)
        self.tasks[tid] = {"task_id": tid, "spec": str(spec), "deps": list(deps or []), "parent": parent, "gate": None}
        self.facts[tid] = [{"kind": "created"}]
        self.emit("task.created", {"task_id": tid, "deps": self.tasks[tid]["deps"]})
        return self.tasks[tid]

    def status(self, tid):
        # F11: status kaydedilmez; yalniz kalici olgulardan turetilir
        t, done = self.tasks[tid], [f for f in self.facts[tid] if f["kind"] == "done"]
        if t["gate"]:
            return "blocked"
        if not all(self.status(d) == "completed" for d in t["deps"] if d in self.tasks):
            return "pending"
        if [f["dispatch_id"] for f in self.facts[tid] if f["kind"] == "dispatched"][-1:] != [f["dispatch_id"] for f in done][-1:]:
            return "dispatched"
        return ("completed" if done[-1]["outcome"] == "succeeded" else "failed") if done else "ready"

    def _depth(self, did):
        n, seen = 0, set()
        while did and did in self.dispatches and did not in seen:
            seen.add(did)
            n, did = n + 1, self.dispatches[did]["parent"]
        return n

    def dispatch(self, tid, worker, parent_dispatch=None):
        cur = self.status(tid)
        if cur != "ready":
            raise ValueError("dispatch reddedildi: task durumu %s" % cur)
        depth = self._depth(parent_dispatch) + 1
        if depth > MAX_DEPTH:
            return {"ok": False, "reason": "nested_depth_exceeded", "depth": depth}
        did = "D-%04d" % (len(self.dispatches) + 1)
        self.dispatches[did] = {"dispatch_id": did, "task_id": tid, "worker": str(worker),
                                "parent": parent_dispatch, "depth": depth, "done": False}
        self.facts[tid].append({"kind": "dispatched", "dispatch_id": did})
        self.emit("task.dispatched", {"task_id": tid, "dispatch_id": did, "depth": depth})
        return {"ok": True, "dispatch_id": did, "depth": depth}

    def send(self, kind, to, task_id=None, dispatch_id=None, outcome=None, body=""):
        if GROUP.match(str(to or "")):
            return {"ok": False, "reason": "group_address_forbidden"}
        if kind not in ("worker_done", "heartbeat", "question"):
            return {"ok": False, "reason": "invalid_kind"}
        if not task_id or not dispatch_id:
            return {"ok": False, "reason": "task_and_dispatch_required"}
        d, facts = self.dispatches.get(dispatch_id), self.facts.get(task_id) or []
        if not d or d["task_id"] != task_id:
            return {"ok": False, "reason": "stale_dispatch"}
        if [f["dispatch_id"] for f in facts if f["kind"] == "dispatched"][-1:] != [dispatch_id]:
            return {"ok": False, "reason": "stale_dispatch"}  # stale retry yanlis dispatch'i tamamlayamaz
        if kind == "worker_done":
            if d["done"]:
                return {"ok": False, "reason": "duplicate_done"}
            if outcome not in ("succeeded", "failed"):
                return {"ok": False, "reason": "invalid_outcome"}
            d["done"] = True
            self.facts[task_id].append({"kind": "done", "dispatch_id": dispatch_id, "outcome": outcome})
            self.emit("task." + outcome, {"task_id": task_id, "dispatch_id": dispatch_id})
        msg = {"delivery_id": len(self.inbox) + 1, "kind": kind, "task_id": task_id, "dispatch_id": dispatch_id,
               "outcome": outcome, "body": scrub(body), "acked": False}
        self.inbox.append(msg)
        return {"ok": True, "delivery_id": msg["delivery_id"]}

    def check(self):
        return next((m for m in self.inbox if not m["acked"]), None)  # FIFO: en eski teslimat

    def ack(self, delivery_id):
        for m in self.inbox:
            if m["delivery_id"] == delivery_id:
                if m["acked"]:
                    return {"ok": False, "reason": "already_acked"}
                m["acked"] = True
                self.emit("message.acked", {"delivery_id": delivery_id})
                return {"ok": True}
        return {"ok": False, "reason": "unknown_delivery"}

    def gate_open(self, tid, question, options=None):
        self.tasks[tid]["gate"] = {"question": str(question), "options": list(options or [])}
        self.emit("gate.opened", {"task_id": tid})
        return self.tasks[tid]["gate"]

    def gate_resolve(self, tid, resolution):
        if not self.tasks[tid]["gate"]:
            return {"ok": False, "reason": "no_open_gate"}
        self.tasks[tid]["gate"] = None
        self.emit("gate.resolved", {"task_id": tid, "resolution": str(resolution)})
        return {"ok": True}

    def spawn_worktree(self, project_id, session_id, prompt, pushed=False):
        return {"worktree": worktree_path(project_id, session_id), "branch": branch_name(session_id, prompt, pushed),
                "real_git": self.real_git, "gap": None if self.real_git else "[CAPABILITY_GAP: git_worktree_real]"}

    def remove_worktree(self, path, runner=None):
        if git_status(path, runner) != "":  # AO L1359: kirli worktree asla force-delete edilmez
            return {"ok": False, "reason": "dirty_worktree"}
        if self.real_git:
            subprocess.run(["git", "worktree", "remove", path], capture_output=True, text=True)
        return {"ok": True, "removed": path}

def fleet_demo(root=None):
    # tek task'li mock coordinator: spawn -> dispatch -> worker_done -> ack
    f, run = Fleet(root=root), None
    run = f.create_run("tek task demo")
    task = f.create_task("mock is")
    d = f.dispatch(task["task_id"], "worker-1")
    done = f.send("worker_done", "coordinator", task_id=task["task_id"], dispatch_id=d["dispatch_id"],
                  outcome="succeeded", body="mock tamam")
    msg = f.check()
    return {"run": run["run_id"], "task": task["task_id"], "dispatch": d["dispatch_id"],
            "status": f.status(task["task_id"]), "done": done["ok"],
            "ack": bool(msg) and f.ack(msg["delivery_id"])["ok"], "cdc_seq": f.seq}

def _p(out): return type("P", (), {"stdout": out})
def _raises(fn):
    try:
        fn()
        return False
    except ValueError:
        return True
def _demo_exit():
    with contextlib.redirect_stdout(io.StringIO()):
        return main(["--fleet-demo"])

def self_test():
    ok, f = [], Fleet()
    f.create_run("t")
    ok.append(("F1 gecersiz gecis ValueError", _raises(lambda: check_transition("pending", "completed"))
               and check_transition("ready", "dispatched") == "dispatched"))
    t1 = f.create_task("a")
    d1 = f.dispatch(t1["task_id"], "w1")
    r1 = f.send("worker_done", "coord", task_id=t1["task_id"], dispatch_id=d1["dispatch_id"], outcome="succeeded")
    r2 = f.send("worker_done", "coord", task_id=t1["task_id"], dispatch_id=d1["dispatch_id"], outcome="succeeded")
    ok.append(("F2 exactly-once ikinci done RED", r1["ok"] and r2["reason"] == "duplicate_done"))
    t2 = f.create_task("b")
    ok.append(("F3 stale dispatchId RED", f.send("worker_done", "coord", task_id=t2["task_id"],
                                                dispatch_id=d1["dispatch_id"], outcome="succeeded")["reason"]
               == "stale_dispatch"))
    prev, depths = None, []
    for i in range(5):
        res = f.dispatch(f.create_task("n%d" % i)["task_id"], "w%d" % i, parent_dispatch=prev)
        depths.append(res["ok"])
        prev = res.get("dispatch_id") or prev
    ok.append(("F4 nested depth 5. seviye reddi", depths[:4] == [True] * 4 and depths[4] is False))
    g = Fleet()
    tg = g.create_task("gated")
    g.gate_open(tg["task_id"], "hangi yol?", ["A", "B"])
    blocked = g.status(tg["task_id"]) == "blocked"
    g.gate_resolve(tg["task_id"], "A")
    ok.append(("F5 gate blocked + resolve ile devam", blocked and g.status(tg["task_id"]) == "ready"))
    ok.append(("F6 group adresli done RED", f.send("worker_done", "@all", task_id=t1["task_id"],
                                                  dispatch_id=d1["dispatch_id"], outcome="succeeded")["reason"]
               == "group_address_forbidden"))
    ok.append(("F7 worktree yolu + temp branch", worktree_path("p1", "s1") == "worktrees/p1/s1"
               and temp_branch("s1") == "ao/s1/root" and branch_name("s1", "Fix the auth bug now") == "ao/fix-the-auth/root"
               and branch_name("s1", "Fix the auth bug now", pushed=True) == "ao/s1/root"))
    slug = slugify_branch("Deploy payments service to prod", "sess-9")
    ok.append(("F8 slugify 2-3 kelime <=24 + ASCII yok fallback", len(slug.split("-")) in (2, 3)
               and len(slug) <= 24 and slugify_branch("日本語テキスト", "sess-9") == "sess-9"))
    ok.append(("F9 kirli worktree remove RED", f.remove_worktree("worktrees/p/s", lambda cmd: _p(" M x.txt\n"))["reason"]
               == "dirty_worktree" and f.remove_worktree("worktrees/p/s", lambda cmd: _p(""))["ok"]))
    c = Fleet()
    c.create_run("cdc")
    c.create_task("x")
    c.gate_open("T-0001", "q")
    ok.append(("F10 CDC append + tail cursor", [e["seq"] for e in c.events] == [1, 2, 3]
               and [e["type"] for e in c.tail(1)] == ["task.created", "gate.opened"] and c.tail(3) == []))
    ok.append(("F11 durable facts -> derived status", "status" not in c.tasks["T-0001"] and c.status("T-0001") == "blocked"
               and all(x["kind"] in ("created", "dispatched", "done") for x in f.facts[t1["task_id"]])))
    now = 1000.0
    ok.append(("F12 termination 3 kosul birlikte", termination_guardrails(
        {"runtime_alive": False, "process_alive": False, "last_activity_ts": 0, "merged_pr_ownership": False}, now)
        and not termination_guardrails({"runtime_alive": True, "process_alive": False, "last_activity_ts": 0}, now)
        and not termination_guardrails({"runtime_alive": False, "process_alive": False,
                                        "last_activity_ts": 990, "merged_pr_ownership": True}, now)))
    s = Fleet()
    ts = s.create_task("secret")
    ds = s.dispatch(ts["task_id"], "w")
    sent = s.send("worker_done", "coord", task_id=ts["task_id"], dispatch_id=ds["dispatch_id"],
                  outcome="succeeded", body="key sk-ABCD1234EFGH yazildi")
    ok.append(("F13 done payload credential scrub", sent["ok"] and "sk-ABCD" not in s.check()["body"]
               and "[ENV:REDACTED]" in s.check()["body"]))
    ok.append(("F14 heartbeat taskId+dispatchId zorunlu", f.send("heartbeat", "coord", task_id=t1["task_id"])["reason"]
               == "task_and_dispatch_required" and f.send("heartbeat", "coord", task_id=t1["task_id"],
                                                          dispatch_id=d1["dispatch_id"])["ok"]))
    q = Fleet()
    tq = q.create_task("q")
    dq = q.dispatch(tq["task_id"], "w")
    q.send("heartbeat", "coord", task_id=tq["task_id"], dispatch_id=dq["dispatch_id"])
    q.send("question", "coord", task_id=tq["task_id"], dispatch_id=dq["dispatch_id"], body="soru")
    first = q.check()["delivery_id"]
    ok.append(("F15 check/ack FIFO en eski teslimat", first == 1 and q.ack(first)["ok"]
               and q.check()["delivery_id"] == 2 and q.ack(1)["reason"] == "already_acked"))
    ok.append(("F16 --fleet-demo exit 0", _demo_exit() == 0 and fleet_demo()["status"] == "completed"))
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1

def main(argv):
    if "--self-test" in argv:
        return self_test()
    if "--fleet-demo" in argv:
        print(json.dumps({"fleet_ozeti": fleet_demo()}, ensure_ascii=False))
        return 0
    print("kullanim: python tools/fleet.py --self-test | --fleet-demo")
    return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
