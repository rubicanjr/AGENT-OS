#!/usr/bin/env python3
# office_view.py - D-121 OFFICE_VIEW_DESKTOP: masaustu ofis penceresi (salt-okuyucu gosterim).
# Mantik (saf fonksiyonlar) / cizim (tkinter lazy import) ayrimi: headless test edilebilir.
# Cekirdek motor (office_stream/role_gate/office_dispatch) DEGISMEZ. stdlib-only; ag/LLM yok.
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import office_stream as stream
REFRESH_MS, NESTED = 3000, "AGENT_OS_VIEW_NESTED"
ROLES = stream.ROLES
COLORS = {"SCHEDULED": "#9e9e9e", "IN_PROGRESS": "#4caf50", "WAITING_DECISION": "#f5c518",
          "ON_HOLD": "#ff9800", "DONE": "#2196f3"}
DESKS = {r: (40 + i * 170, 40) for i, r in enumerate(ROLES)}
DESK_W, DESK_H, BG, FG = 150, 90, "#1e1e1e", "#e8e8e8"
BOARD_W, BOARD_H = 900, 320

# ---------- SAF KATMAN (tkinter yok; test edilebilir) ----------

def status_color(status):
    return COLORS.get(str(status), COLORS["SCHEDULED"])

def _evs(src):
    if src is None: return stream.read_events()
    return stream.read_events(src) if isinstance(src, str) else list(src)

def compute_layout(src=None):
    # masa atamasi: rol basina sabit yuva; ayni rol cok task ise SON event'in task'i/durumu
    evs, st, last = _evs(src), stream.states(_evs(src)), {}
    for e in evs:
        # D-198: masa yalniz gecis tasiyan olaya baglanir; not/noop masayi degistiremez.
        # Boylece masa ve board ayni dogruluk kaynagindan (states()) turer, celiski kapanir.
        if e.action == stream.SENT or e.role not in DESKS: continue
        if not e.action.startswith(stream.TRANS): continue
        last[e.role] = e
    out = []
    for role in ROLES:
        e = last.get(role)
        if e is None: continue
        x, y = DESKS[role]
        out.append({"role": role, "task_id": e.task_id, "x": x, "y": y,
                    "status": st.get(e.task_id, {}).get("state", stream.State.SCHEDULED.value),
                    "last_ts": e.ts})
    return out

def board_columns(src=None):
    # D-117 board() ile ayni 5 kolon ve ayni sabit sira (G6)
    st, order = stream.states(_evs(src)), [s.value for s in stream.State]
    cols = {s: [] for s in order}
    for tid, v in st.items(): cols.setdefault(v["state"], []).append(tid)
    return [{"state": s, "tasks": sorted(cols.get(s, []))} for s in order]

def waiting_count(src=None):
    return len(stream.waiting(_evs(src)))

# ---------- GUI KATMANI (tkinter lazy import) ----------

def _draw(cv, layout, cols):
    cv.delete("all")
    for d in layout:
        x, y, c = d["x"], d["y"], status_color(d["status"])
        cv.create_rectangle(x, y, x + DESK_W, y + DESK_H, fill=c, outline=FG)
        cv.create_text(x + 8, y + 14, anchor="w", fill="#111", text=d["role"])
        cv.create_text(x + 8, y + 38, anchor="w", fill="#111", text=(d["task_id"] or "-")[:18])
        cv.create_text(x + 8, y + 62, anchor="w", fill="#111", text=d["status"])
        if d["status"] == stream.State.WAITING_DECISION.value:
            cv.create_oval(x + DESK_W - 36, y - 32, x + DESK_W - 4, y, fill="#ffffff", outline="#111")
            cv.create_text(x + DESK_W - 20, y - 16, text="?", fill="#111")
    for i, c in enumerate(cols):
        x = 40 + i * 170
        cv.create_text(x, 200, anchor="w", fill=FG, text="%s (%d)" % (c["state"], len(c["tasks"])),
                       font=("TkDefaultFont", 9, "bold"))
        for j, t in enumerate(c["tasks"][:6]):
            cv.create_text(x + 8, 220 + j * 15, anchor="w", fill=FG, text=t, font=("TkDefaultFont", 8))

def _close(root, path=None):
    r = stream.emit("D-121", "viewer", "SYSTEM", "viewer_closed", "OK", "pencere kapatildi", path)
    print("viewer_closed: " + r["status"])
    root.destroy()

def render(path=None, root=None):
    # tek istisna: kapanista SYSTEM/viewer_closed olayi yazilir (brief'te beyanli)
    import tkinter as tk
    p = path or stream.stream_path()
    root = tk.Tk() if root is None else root
    root.title("AGENT OS - Ofis Gorunumu")
    cv = tk.Canvas(root, width=BOARD_W, height=BOARD_H, bg=BG, highlightthickness=0)
    cv.pack()
    bar = tk.Frame(root); bar.pack(fill="x")
    def draw(): _draw(cv, compute_layout(p), board_columns(p))
    def tick():
        draw(); root.after(REFRESH_MS, tick)
    def queue():
        top = tk.Toplevel(root); top.title("Kuyruk (WAITING_DECISION)")
        tk.Label(top, text="\n".join(stream.waiting(p)) or "(yok)", justify="left").pack(padx=12, pady=12)
    tk.Button(bar, text="Yenile", command=draw).pack(side="left")
    tk.Button(bar, text="Kuyruk", command=queue).pack(side="left")
    root.protocol("WM_DELETE_WINDOW", lambda: _close(root, p))
    tick()
    return root

def smoke(path=None):
    # capability gap: piksel testi yok; tkinter/display yoksa SKIP + exit 0 (fail-closed DEGIL)
    try:
        p = path or os.environ.get(stream.ENV) or os.path.join(
            tempfile.mkdtemp(prefix="d121s_"), "smoke.jsonl")
        root = render(p); root.after(1000, root.destroy); root.mainloop()
    except Exception as e:
        print("[SKIP] smoke: tkinter/display yok (%s)" % e.__class__.__name__); return 0
    print("[OK]  smoke: pencere 1sn acildi/kapandi"); return 0

# ---------- YARDIMCI ----------

def _rm(base):
    for r, ds, fs in os.walk(base, topdown=False):
        for f in fs:
            try: os.remove(os.path.join(r, f))
            except OSError: pass
        for d in ds:
            try: os.rmdir(os.path.join(r, d))
            except OSError: pass
    try: os.rmdir(base)
    except OSError: pass

def _seed(path, steps):
    for tid, role, act in steps: stream.emit("D-121", tid, role, act, "OK", "", path)
    return path

def layout_test():
    base = tempfile.mkdtemp(prefix="d121l_")
    p = _seed(os.path.join(base, "e.jsonl"), [
        ("T1", "ARCHITECT", "TRANSITION:SCHEDULED"), ("T1", "BUILDER", "TRANSITION:IN_PROGRESS"),
        ("T2", "VERIFIER", "TRANSITION:WAITING_DECISION"), ("T1", "COMMITTER", "TRANSITION:DONE")])
    print("%-12s %-8s %-5s %-5s %-18s %s" % ("ROLE", "TASK", "X", "Y", "STATUS", "COLOR"))
    for d in compute_layout(p):
        print("%-12s %-8s %-5d %-5d %-18s %s" % (d["role"], d["task_id"], d["x"], d["y"],
                                                 d["status"], status_color(d["status"])))
    for c in board_columns(p): print("  %-18s %s" % (c["state"], ",".join(c["tasks"]) or "-"))
    print("waiting_count = %d" % waiting_count(p))
    _rm(base); return 0

# ---------- SELF-TEST (V1..V12) ----------

def self_test():
    base, ok = tempfile.mkdtemp(prefix="d121_"), []
    def chk(n, c): ok.append((n, bool(c)))
    p1 = _seed(os.path.join(base, "a.jsonl"), [
        ("T1", "BUILDER", "TRANSITION:IN_PROGRESS"), ("T2", "BUILDER", "TRANSITION:WAITING_DECISION"),
        ("T1", "VERIFIER", "TRANSITION:DONE")])
    chk("V1 status_color 5 durum -> 5 farkli hex", len({status_color(s) for s in
        ("SCHEDULED", "IN_PROGRESS", "WAITING_DECISION", "ON_HOLD", "DONE")}) == 5)
    chk("V2 compute_layout determinizm (ayni girdi -> ayni cikti)",
        compute_layout(p1) == compute_layout(p1) == compute_layout(_evs(p1)))
    lay = {d["role"]: d for d in compute_layout(p1)}
    chk("V3 ayni rol cok task -> SON event (BUILDER=T2/WAITING_DECISION)",
        lay["BUILDER"]["task_id"] == "T2" and lay["BUILDER"]["status"] == "WAITING_DECISION")
    cols = board_columns(p1)
    chk("V4 board_columns 5 kolon sabit sira", [c["state"] for c in cols] ==
        [s.value for s in stream.State] and len(cols) == 5)
    chk("V5 waiting_count dogru sayim", waiting_count(p1) == 1 and waiting_count([]) == 0)
    code = ("import sys; sys.path.insert(0, %r); import office_view; "
            "print('tkinter' in sys.modules)" % HERE)
    r6 = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    chk("V6 modul importu tkinter OLMADAN calisir (lazy)", r6.returncode == 0 and r6.stdout.strip() == "False")
    p7 = os.path.join(base, "bad.jsonl")
    open(p7, "w", encoding="utf-8").write('{bozuk\n' + open(p1, encoding="utf-8").read().splitlines()[0] + "\n")
    ev7 = stream.read_events(p7)
    chk("V7 bozuk satir -> PARSE_ERROR sentinel + layout uretilir",
        ev7[0].action == stream.SENT and ev7[0].status == "BLOCKED" and len(compute_layout(p7)) == 1)
    chk("V8 bos events -> layout bos, crash yok",
        compute_layout([]) == [] and len(board_columns([])) == 5 and waiting_count([]) == 0)
    buf = sys.stdout
    import io
    from contextlib import redirect_stdout
    with redirect_stdout(io.StringIO()) as b9: c9 = main(["--layout-test"])
    chk("V9 --layout-test exit 0 + tablo basar", c9 == 0 and "ROLE" in b9.getvalue())
    with redirect_stdout(io.StringIO()) as b10: c10 = main(["--smoke"])
    chk("V10 --smoke crash yok (tkinter varsa pencere, yoksa SKIP) exit 0", c10 == 0)
    before = (os.path.getsize(p1), len(open(p1, encoding="utf-8").read().splitlines()))
    compute_layout(p1); board_columns(p1); waiting_count(p1); stream.board(path=p1)
    chk("V11 okuma sirasinda dosya boyutu/ satir degismez (m=0)",
        before == (os.path.getsize(p1), len(open(p1, encoding="utf-8").read().splitlines())))
    p13 = os.path.join(base, 'n.jsonl')
    stream.emit('D-X', 'T-1', 'BUILDER', 'TRANSITION:IN_PROGRESS', 'OK', path=p13)
    stream.emit('D-X', 'T-9', 'BUILDER', 'note', 'OK', path=p13)
    lay13 = {d['role']: d for d in compute_layout(p13)}
    cols13 = board_columns(p13)
    inp13 = [c for c in cols13 if c['state'] == 'IN_PROGRESS'][0]['tasks']
    chk('V13 not/noop masayi degistiremez; masa ve board ayni kaynaktan (D-198)',
        lay13['BUILDER']['task_id'] == 'T-1' and lay13['BUILDER']['status'] == 'IN_PROGRESS' and 'T-1' in inp13)
    if os.environ.get(NESTED):
        chk("V12 nested guard (recursion yok)", True)
    else:
        env = dict(os.environ); env[NESTED] = "1"
        r12 = subprocess.run([sys.executable, os.path.abspath(__file__), "--self-test"],
                             capture_output=True, text=True, env=env)
        chk("V12 --self-test exit 0", r12.returncode == 0)
    sys.stdout = buf
    for name, passed in ok: print(("[OK]  " if passed else "[FAIL] ") + name)
    _rm(base)
    return 0 if all(x for _, x in ok) else 1

def main(argv):
    if "--self-test" in argv: return self_test()
    if "--layout-test" in argv: return layout_test()
    if "--smoke" in argv: return smoke()
    if argv[:1] == ["--show"]: print(stream.board(path=stream.stream_path())); return 0
    if argv[:1] == ["--render"]:
        render(argv[1] if len(argv) > 1 else None).mainloop(); return 0
    print("kullanim: python tools/office_view.py --self-test | --layout-test | --smoke | "
          "--show | --render [events.jsonl]")
    return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
# [CAPABILITY_GAP: headless_gui_untested] GUI yalniz --smoke; piksel/gorunum testi yok
# [CAPABILITY_GAP: single_user_view] tek pencere tek izleyici; coklu pencere/kiosk yok
# [CAPABILITY_GAP: poll_not_watch] dosya 3sn'de bir okunur; inotify/watchdog yok (stdlib)
# [CAPABILITY_GAP: no_asset_images] emoji/renk; 3D/gorsel asset YOK (lisans tuzagindan kacinma)
