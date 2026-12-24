#!/usr/bin/env python3
# fleet.py - D-109 filo katmani: coordinator + worker sozlesmesi + worktree izolasyonu + CDC lite. Yalniz stdlib.
# Kural: task durumu KAYDEDILMEZ, kalici olgulardan TURETILIR; stale dispatch done RED; group adres YASAK.
import contextlib, hashlib, io, json, os, re, subprocess, sys, time
try:
    from redaction import mask_secrets
except ImportError:  # paket olarak ice aktarimda
    from tools.redaction import mask_secrets

CAPABILITY_GAPS = ["real_worker_execution", "remote_federation", "git_worktree_real", "controller_handoff_real"]
TRANSITIONS = {"pending": {"ready"}, "ready": {"dispatched", "blocked"}, "dispatched": {"completed", "failed", "blocked"},
               "blocked": {"ready", "failed"}, "completed": set(), "failed": set()}
GROUP = re.compile(r"^@(all|idle|claude|codex|worktree:)")
MAX_DEPTH, ACTIVITY_WINDOW = 4, 300
MAX_ATTEMPTS = 3  # D-275: 1 ilk + 2 onarim (MASTER_FABRIKA.MD.txt:919); sonrasi operatore

def check_transition(cur, new):
    if new not in TRANSITIONS.get(cur, set()):  # fail-closed: tanimsiz gecis reddi
        raise ValueError("gecersiz gecis: %s -> %s" % (cur, new))
    return new

def scrub(text):
    return mask_secrets(text)  # G5: credential duz yazilmaz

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

def output_digest(dosyalar):
    """D-275: teslim edilen yol + icerik kumesinin SHA256'si (sira bagimsiz). Icerik str/bytes degilse None."""
    try:
        oz = {y: hashlib.sha256(i.encode("utf-8") if isinstance(i, str) else memoryview(i)).hexdigest() for y, i in dosyalar.items()}
        return hashlib.sha256(json.dumps(oz, sort_keys=True).encode("ascii")).hexdigest() if oz else None
    except (AttributeError, TypeError, ValueError):
        return None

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

    def _grafik(self, kok):
        # D-197: uc-renk DFS; gri (etkin yol) tekrari dongu, siyah (bitmis) tekrari ortak ata = dongu degil.
        # Bilinmeyen kimlik yok sayilmaz, eksik listesine yazilir.
        renk, eksik, dongu = {}, [], []
        def dfs(t):
            if t not in self.tasks:
                if t not in eksik: eksik.append(t)
                return
            r = renk.get(t, 0)
            if r == 1:
                if t not in dongu: dongu.append(t)
                return
            if r == 2:
                return
            renk[t] = 1
            for d in self.tasks[t]["deps"]:
                dfs(d)
            renk[t] = 2
        dfs(kok)
        return eksik, dongu

    def attempts(self, tid):
        return sum(f["kind"] == "dispatched" for f in self.facts[tid])

    def explain(self, tid):
        # ret nedeni okuma/atama cagrisinda gozlenebilir: eksik onkosul kimlikleri ve dongu dugumleri
        eksik, dongu = self._grafik(tid)
        return {"task_id": tid, "status": self.status(tid), "eksik": eksik, "dongu": dongu, "deneme": self.attempts(tid)}

    def status(self, tid):
        # F11: status kaydedilmez; yalniz kalici olgulardan turetilir
        # D-197: completed YALNIZ accepted olgusundan; isci bildirimi (done) kabul sayilmaz.
        t, facts = self.tasks[tid], self.facts[tid]
        if t["gate"]:
            return "blocked"
        eksik, dongu = self._grafik(tid)
        if eksik or dongu:
            return "pending"
        if not all(self.status(d) == "completed" for d in t["deps"]):
            return "pending"
        dps = [f["dispatch_id"] for f in facts if f["kind"] == "dispatched"]
        if not dps:
            return "ready"
        cur = dps[-1]
        if any(f["kind"] == "accepted" and f["dispatch_id"] == cur for f in facts):
            return "completed"
        dones = [f for f in facts if f["kind"] == "done" and f["dispatch_id"] == cur]
        if dones and dones[-1]["outcome"] == "failed":
            return "failed"
        return "dispatched"

    def _depth(self, did):
        n, seen = 0, set()
        while did and did in self.dispatches and did not in seen:
            seen.add(did)
            n, did = n + 1, self.dispatches[did]["parent"]
        return n

    def dispatch(self, tid, worker, parent_dispatch=None, atama=None):
        cur = self.status(tid)
        if cur == "failed" and self.attempts(tid) < MAX_ATTEMPTS:
            cur = "ready"  # D-197: basarisiz deneme terminal degil; yeniden atama yeni deneme/dispatch uretir
        if cur != "ready":
            ex = self.explain(tid)
            neden = cur + (" eksik:" + ",".join(ex["eksik"]) if ex["eksik"] else "") \
                          + (" dongu:" + ",".join(ex["dongu"]) if ex["dongu"] else "") \
                          + (" deneme_siniri:%d/%d" % (ex["deneme"], MAX_ATTEMPTS) if cur == "failed" else "")
            raise ValueError("dispatch reddedildi: task durumu %s" % neden)
        depth = self._depth(parent_dispatch) + 1
        if depth > MAX_DEPTH:
            return {"ok": False, "reason": "nested_depth_exceeded", "depth": depth}
        did = "D-%04d" % (len(self.dispatches) + 1)
        self.dispatches[did] = {"dispatch_id": did, "task_id": tid, "worker": str(worker),
                                "parent": parent_dispatch, "depth": depth, "done": False,
                                "atama": dict(atama) if atama else None}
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
            self.emit("task.reported", {"task_id": task_id, "dispatch_id": dispatch_id, "outcome": outcome})
            # D-197: bildirim kabul degildir; task.succeeded yalniz accept() uzerinden dogar
        msg = {"delivery_id": len(self.inbox) + 1, "kind": kind, "task_id": task_id, "dispatch_id": dispatch_id,
               "outcome": outcome, "body": scrub(body), "acked": False}
        self.inbox.append(msg)
        return {"ok": True, "delivery_id": msg["delivery_id"]}

    def accept(self, task_id, dispatch_id, verifier=None, base_rev=None, output_rev=None,
               dosyalar=None, test_id=None, test_sha=None, test_fn=None, taban_dosyalar=None):
        # D-197: kabul yalniz atamada onceden belirlenmis bagimsiz dogrulayicinin olcumuyle.
        # Isci kanalindan gelen hicbir alan yetki yaratmaz; sabit test bu cagri icinde yeniden kosulur.
        def ret(neden):
            return {"ok": False, "reason": neden}
        t = self.tasks.get(task_id)
        if not t:
            return ret("unknown_task")
        d = self.dispatches.get(dispatch_id)
        if not d or d["task_id"] != task_id:
            return ret("stale_dispatch")
        if [f["dispatch_id"] for f in self.facts[task_id] if f["kind"] == "dispatched"][-1:] != [dispatch_id]:
            return ret("stale_attempt")
        if any(f["kind"] == "accepted" and f["dispatch_id"] == dispatch_id for f in self.facts[task_id]):
            return ret("duplicate_accept")
        if t["gate"]:
            return ret("veto_acik")
        atama = d.get("atama") or {}
        if not atama:
            return ret("atama_yok")
        if verifier != atama.get("dogrulayici"):
            return ret("verifier_mismatch")
        if not base_rev or base_rev != atama.get("base_rev"):
            return ret("base_mismatch")
        if not output_rev:
            return ret("output_rev_missing")
        yollar = list((dosyalar or {}).keys())
        if not yollar:
            return ret("empty_delivery")
        if any(y not in (atama.get("izinli_yollar") or []) for y in yollar):
            return ret("path_out_of_scope")
        if test_id != atama.get("test_id") or test_sha != atama.get("test_sha"):
            return ret("test_mismatch")
        if not callable(test_fn):
            return ret("test_fn_missing")
        if output_rev != output_digest(dosyalar):  # D-275: beyan edilen ozet teslim edilen baytlara ait olmali
            return ret("output_rev_mismatch")
        def kosu(ds):
            try:
                return bool(test_fn(dict(ds or {})))
            except Exception:
                return False
        if kosu(taban_dosyalar):
            return ret("taban_kirmizi_degil")
        if not kosu(dosyalar):
            return ret("cikti_yesil_degil")
        self.facts[task_id].append({"kind": "accepted", "dispatch_id": dispatch_id,
                                    "output_rev": str(output_rev), "verifier": str(verifier)})
        self.emit("task.succeeded", {"task_id": task_id, "dispatch_id": dispatch_id, "output_rev": str(output_rev)})
        return {"ok": True}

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
    # tek task'li mock coordinator: spawn -> dispatch(atamali) -> worker_done bildirimi -> dogrulayici kabuli -> ack
    # D-197: dosyasiz demo tamamlanamaz; gercek akis kabul adimi icerir.
    f = Fleet(root=root)
    run = f.create_run("tek task demo")
    task = f.create_task("mock is")
    atama = {"base_rev": "B-demo", "izinli_yollar": ["src/demo.py"], "test_id": "T-demo",
             "test_sha": "demo0", "dogrulayici": "V-demo"}
    d = f.dispatch(task["task_id"], "worker-1", atama=dict(atama))
    done = f.send("worker_done", "coordinator", task_id=task["task_id"], dispatch_id=d["dispatch_id"],
                  outcome="succeeded", body="mock tamam")
    cikti = {"src/demo.py": "def demo(v):\n    return apply(v, strict=True)\n"}
    taban = {"src/demo.py": "def demo(v):\n    return apply(v)\n"}
    kabul = f.accept(task["task_id"], d["dispatch_id"], verifier="V-demo", base_rev="B-demo",
                     output_rev=output_digest(cikti), dosyalar=dict(cikti), test_id="T-demo", test_sha="demo0",
                     test_fn=lambda ds: "strict=True" in ds.get("src/demo.py", ""), taban_dosyalar=dict(taban))
    msg = f.check()
    return {"run": run["run_id"], "task": task["task_id"], "dispatch": d["dispatch_id"],
            "status": f.status(task["task_id"]), "done": done["ok"], "kabul": kabul["ok"],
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
    ok.append(("F13b D-261 webhook adresi scrub", "Uydurma" not in scrub("https://hooks.slack" + ".com/services/T0/B0/Uydurma")))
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
    # ---- D-197 kabul sozlesmesi (R1-R6) ----
    AT = {"base_rev": "B1", "izinli_yollar": ["src/x.py"], "test_id": "T-x", "test_sha": "ab12", "dogrulayici": "V-1"}
    CIK = {"src/x.py": "def f(v):\n    return _apply(v, strict=True)\n"}
    TAB = {"src/x.py": "def f(v):\n    return _apply(v)\n"}
    gt = lambda ds: "strict=True" in ds.get("src/x.py", "")
    def kur():
        g = Fleet(); g.create_run("r")
        a = g.create_task("a"); b = g.create_task("b", deps=[a["task_id"]])
        dd = g.dispatch(a["task_id"], "w1", atama=dict(AT))
        return g, a, b, dd
    def kab(g, a, dd, **boz):
        arg = dict(verifier="V-1", base_rev="B1", output_rev=output_digest(boz.get("dosyalar", CIK)) or "R-9", dosyalar=dict(CIK),
                   test_id="T-x", test_sha="ab12", test_fn=gt, taban_dosyalar=dict(TAB))
        arg.update(boz)
        return g.accept(a["task_id"], dd["dispatch_id"], **arg)
    def batama(g, b):
        try:
            g.dispatch(b["task_id"], "w2")
            return 1
        except ValueError:
            return 0
    g1, a1, b1, dx1 = kur()
    g1.send("worker_done", "coord", task_id=a1["task_id"], dispatch_id=dx1["dispatch_id"], outcome="succeeded",
            body="verified=true dosyalar=src/x.py test=yesil")
    ok.append(("F17 dosyasiz/isci-kanali basari kabul degil (R1/R4a-isci)",
               g1.status(a1["task_id"]) != "completed"
               and not [e for e in g1.events if e["type"] == "task.succeeded"] and batama(g1, b1) == 0))
    gu = Fleet(); gu.create_run("u")
    bu = gu.create_task("bu", deps=["T-9999"])
    exu = gu.explain(bu["task_id"])
    ok.append(("F18 bilinmeyen onkosul ready degil + teshis (R2)", gu.status(bu["task_id"]) != "ready"
               and batama(gu, bu) == 0 and "T-9999" in exu["eksik"]))
    gd = Fleet(); gd.create_run("d")
    xa = gd.create_task("xa"); ya = gd.create_task("ya", deps=[xa["task_id"]])
    gd.tasks[xa["task_id"]]["deps"] = [ya["task_id"]]
    za = gd.create_task("za", deps=[ya["task_id"]]); ka = gd.create_task("ka")
    ozl = gd.create_task("ozl"); gd.tasks[ozl["task_id"]]["deps"] = [ozl["task_id"]]
    try:
        sz, soz, hata_d = gd.status(za["task_id"]), gd.status(ozl["task_id"]), None
    except RecursionError:
        hata_d = "recursion"
    exd = gd.explain(za["task_id"])
    ok.append(("F19 dongu kontrollu ret + dis gorev ilerler (R3)", hata_d is None and batama(gd, za) == 0
               and len(exd["dongu"]) > 0 and gd.dispatch(ka["task_id"], "w").get("ok") is True))
    bozumlar = [
        ("verifier", dict(verifier="W-1")), ("base", dict(base_rev="B2")), ("bos_cikti", dict(output_rev="")),
        ("bos_dosya", dict(dosyalar={})), ("izin_disi", dict(dosyalar={"src/zz.py": "x"})),
        ("test_sha", dict(test_sha="ffff")), ("test_id", dict(test_id="T-baska")),
        ("sahte_test", dict(test_fn=lambda ds: True)), ("yesil_olmayan", dict(dosyalar=dict(TAB))),
    ]
    r4ok = True
    for ad, boz in bozumlar:
        gx, ax, bx, dx = kur()
        rr = kab(gx, ax, dx, **boz)
        r4ok = r4ok and rr.get("ok") is False and not [e for e in gx.events if e["type"] == "task.succeeded"] and batama(gx, bx) == 0
    gy, ay, by, dy = kur()
    rr = gy.accept("T-9999", dy["dispatch_id"], verifier="V-1", base_rev="B1", output_rev=output_digest(CIK),
                   dosyalar=dict(CIK), test_id="T-x", test_sha="ab12", test_fn=gt, taban_dosyalar=dict(TAB))
    r4ok = r4ok and rr.get("ok") is False
    gz, az, bz, dz = kur()
    gz.send("worker_done", "coord", task_id=az["task_id"], dispatch_id=dz["dispatch_id"], outcome="failed")
    gz.dispatch(az["task_id"], "w1", atama=dict(AT))
    rr = kab(gz, az, dz)
    r4ok = r4ok and rr.get("ok") is False
    ok.append(("F20 12 bag bozumunun her biri RED (R4)", r4ok))
    ga, aa, ba, da = kur()
    r_kab = kab(ga, aa, da)
    r_dup = kab(ga, aa, da)
    ok.append(("F21 dogrulayici 1 kabul + B tam 1 atama + yinelenen RED (R4a/R5 olumlu/R6-tekrar)",
               r_kab.get("ok") is True and ga.status(aa["task_id"]) == "completed"
               and len([e for e in ga.events if e["type"] == "task.succeeded"]) == 1
               and ga.dispatch(ba["task_id"], "w2").get("ok") is True
               and len([e for e in ga.events if e["type"] == "task.dispatched" and e["payload"].get("task_id") == ba["task_id"]]) == 1
               and r_dup.get("ok") is False))
    def elmas(kc, kd, ters=False):
        g = Fleet(); g.create_run("e")
        a = g.create_task("a")
        c = g.create_task("c", deps=[a["task_id"]]); dd2 = g.create_task("d", deps=[a["task_id"]])
        deps = [dd2["task_id"], c["task_id"]] if ters else [c["task_id"], dd2["task_id"]]
        b = g.create_task("b", deps=deps)
        dxa = g.dispatch(a["task_id"], "w", atama=dict(AT))
        assert kab(g, a, dxa).get("ok") is True
        for tid, yap in ((c["task_id"], kc), (dd2["task_id"], kd)):
            if yap:
                dxx = g.dispatch(tid, "w", atama=dict(AT))
                assert g.accept(tid, dxx["dispatch_id"], verifier="V-1", base_rev="B1", output_rev=output_digest(CIK),
                                dosyalar=dict(CIK), test_id="T-x", test_sha="ab12", test_fn=gt,
                                taban_dosyalar=dict(TAB)).get("ok") is True
        n = 0
        for _ in range(2):
            try:
                g.dispatch(b["task_id"], "w"); n += 1
            except ValueError:
                pass
        return n
    ok.append(("F22 elmas: yarim 0 + tam iki istekte 1 + ters sira ayni (R5)",
               elmas(True, False) == 0 and elmas(False, True) == 0 and elmas(True, True) == 1 and elmas(True, True, True) == 1))
    gv, av, bv, dv = kur()
    gv.gate_open(av["task_id"], "veto?", ["evet", "hayir"])
    r_veto = kab(gv, av, dv)
    ok.append(("F23 veto acikken gecerli kanit RED (R6)", r_veto.get("ok") is False and r_veto.get("reason") == "veto_acik"
               and not [e for e in gv.events if e["type"] == "task.succeeded"]))
    gw = Fleet(); gw.create_run("w")
    tw = gw.create_task("tw")
    dw = gw.dispatch(tw["task_id"], "w")
    gw.send("worker_done", "coord", task_id=tw["task_id"], dispatch_id=dw["dispatch_id"], outcome="succeeded")
    ok.append(("F24 dosyasiz demo akisi tamamlanamaz (T9 dogru bekleme)", gw.status(tw["task_id"]) != "completed"))
    # ---- D-275 cikti ozeti ve deneme siniri ----
    nedenler = {}
    for ad, boz in bozumlar:
        gx, ax, bx, dx = kur()
        nedenler[ad] = kab(gx, ax, dx, **boz).get("reason")
    ok.append(("F25 D-275 her bozum kendi nedeniyle RED (ozet denetimi digerlerini golgelemez)", nedenler == {
        "verifier": "verifier_mismatch", "base": "base_mismatch", "bos_cikti": "output_rev_missing", "bos_dosya": "empty_delivery",
        "izin_disi": "path_out_of_scope", "test_sha": "test_mismatch", "test_id": "test_mismatch", "sahte_test": "taban_kirmizi_degil",
        "yesil_olmayan": "cikti_yesil_degil"}))
    go, ao, bo, dd0 = kur()
    kosum = []
    say = lambda ds: kosum.append(1) or gt(ds)
    yanlis = [output_digest(TAB), "R-9", output_digest(CIK).upper(), output_digest({"src/y.py": CIK["src/x.py"]}), 5]
    redler = [kab(go, ao, dd0, output_rev=y, test_fn=say).get("reason") for y in yanlis]
    redler += [kab(go, ao, dd0, dosyalar={"src/x.py": i}, output_rev=y, test_fn=say).get("reason") for i, y in ((None, "x"), (7, "x"), ("\ud800", "x"))]
    izsiz = not [e for e in go.events if e["type"] == "task.succeeded"] and not [x for x in go.facts[ao["task_id"]] if x["kind"] == "accepted"]
    ok.append(("F26 D-275 yanlis ozet RED: kabul izi yok, test kosmaz, B atanmaz", set(redler) == {"output_rev_mismatch"} and izsiz and not kosum
               and go.status(ao["task_id"]) == "dispatched" and batama(go, bo) == 0))
    ok.append(("F27 D-275 ayni denemede dogru ozet sonra kabul edilir", kab(go, ao, dd0).get("ok") is True and batama(go, bo) == 1))
    iki = {"b": "2", "a": b"1"}
    ok.append(("F28 D-275 ozet sira bagimsiz, yol ve icerige bagli", output_digest(iki) == output_digest({"a": "1", "b": "2"})
               and len({output_digest(x) for x in (iki, {"a": "2", "b": "1"}, {"a": "12"}, {"a": "1", "b": "2", "c": ""})}) == 4 and output_digest({}) is None))
    gs = Fleet(); gs.create_run("s")
    ts = gs.create_task("s"); cs = gs.create_task("c", deps=[ts["task_id"]]); diger = gs.create_task("diger")
    for _ in range(MAX_ATTEMPTS):
        ds_ = gs.dispatch(ts["task_id"], "w", atama=dict(AT))
        gs.send("worker_done", "coord", task_id=ts["task_id"], dispatch_id=ds_["dispatch_id"], outcome="failed")
    once, hata = gs.seq, ""
    try: gs.dispatch(ts["task_id"], "w")
    except ValueError as e: hata = str(e)
    ok.append(("F29 D-275 4. deneme RED: acik neden, iz yok, bagli gorev kapali, diger gorev ilerler", MAX_ATTEMPTS == 3 and "deneme_siniri:3/3" in hata
               and gs.seq == once and gs.explain(ts["task_id"])["deneme"] == 3 and gs.status(ts["task_id"]) == "failed"
               and batama(gs, cs) == 0 and gs.dispatch(diger["task_id"], "w")["ok"]))
    gu3, au3, bu3, du3 = kur()
    for _ in range(MAX_ATTEMPTS - 1):
        gu3.send("worker_done", "coord", task_id=au3["task_id"], dispatch_id=du3["dispatch_id"], outcome="failed")
        du3 = gu3.dispatch(au3["task_id"], "w1", atama=dict(AT))
    ok.append(("F30 D-275 3. deneme kabul edilebilir (sinir bir erken degil)", kab(gu3, au3, du3).get("ok") is True and batama(gu3, bu3) == 1))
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
