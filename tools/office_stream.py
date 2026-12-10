#!/usr/bin/env python3
# office_stream.py - D-117 OFFICE_EVENT_CONTRACT: tek append-only olay akisi + salt-okuyucu kanban.
# Yalniz stdlib; ag yok, LLM yok. Olay = semali jsonl kaydi; print/log olay DEGILDIR (v9 §11).
import hashlib, io, json, os, stat, subprocess, sys, tempfile, time
from contextlib import redirect_stdout
from dataclasses import asdict, dataclass
from pathlib import Path
from enum import Enum
HERE, ENV = os.path.dirname(os.path.abspath(__file__)), "AGENT_OS_OFFICE_STREAM"
ROOT = os.path.dirname(HERE)
ROLES, STATUSES = ("ARCHITECT", "BUILDER", "VERIFIER", "COMMITTER", "SYSTEM"), ("OK", "RED", "BLOCKED")
REQ, COLS = ("decision_id", "task_id", "role", "action", "status"), ("STATE", "TASK_ID", "DECISION", "ROLE", "STATUS")
TRANS, SENT = "TRANSITION:", "PARSE_ERROR"
class State(str, Enum):
    SCHEDULED = "SCHEDULED"; IN_PROGRESS = "IN_PROGRESS"; WAITING_DECISION = "WAITING_DECISION"
    ON_HOLD = "ON_HOLD"; DONE = "DONE"

@dataclass(frozen=True)
class Event:
    seq: int; ts: str; decision_id: str; task_id: str; role: str
    action: str; status: str; detail: str; evidence_sha256: str
    def to_dict(self): return asdict(self)
def stream_path():
    p, d = os.environ.get(ENV), os.path.join(ROOT, "office_events.jsonl")
    if not p: return d
    if Path(p).resolve().is_relative_to(Path(ROOT).resolve()): return p
    raise ValueError("stream_env_outside_root")
def _now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def sha16(t): return hashlib.sha256(str(t).encode("utf-8")).hexdigest()[:16]
def _read(p):
    try:
        with open(p, encoding="utf-8") as f: return f.read()
    except OSError: return ""
def _lines(p): return [l for l in _read(p).splitlines() if l.strip()]
def validate(d):
    # v9 §11: eksik/gecersiz alan sessizce yutulmaz; gerekce dondurulur.
    if not isinstance(d, dict): return False, "record_not_object"
    for k in REQ:
        if not str(d.get(k) or "").strip(): return False, "missing_field:" + k
    if d["role"] not in ROLES: return False, "bad_role:" + str(d["role"])
    if d["status"] not in STATUSES: return False, "bad_status:" + str(d["status"])
    a = str(d["action"])
    if a.startswith(TRANS) and a[len(TRANS):] not in State.__members__: return False, "bad_state:" + a[len(TRANS):]
    return True, "ok"
def last_seq(path=None):
    # tek yazar varsayimi: son gecerli kaydin seq'i; bozuk satirlar atlanir
    n = 0
    for l in _lines(path or stream_path()):
        try: r = json.loads(l)
        except ValueError: continue
        if isinstance(r, dict) and isinstance(r.get("seq"), int): n = r["seq"]
    return n
def append(rec, path=None):
    try: path = path or stream_path()
    except ValueError as e: return {"status": "BLOCKED", "reason": str(e), "record": None}
    d = rec.to_dict() if isinstance(rec, Event) else (dict(rec) if isinstance(rec, dict) else {})
    ok, why = validate(d)
    if not ok: return {"status": "BLOCKED", "reason": why, "record": None}
    ev = Event(last_seq(path) + 1, str(d.get("ts") or _now()), d["decision_id"], d["task_id"], d["role"],
               d["action"], d["status"], str(d.get("detail") or ""),
               str(d.get("evidence_sha256") or sha16(d.get("detail") or "")))
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(ev.to_dict(), ensure_ascii=False) + "\n")  # UTF-8 BOM-suz, \n ayirici
    return {"status": "WRITTEN", "reason": None, "record": ev}
def _sentinel(i, why): return Event(i, "", "?", "?", "SYSTEM", SENT, "BLOCKED", why, sha16(why))
def _events_from_lines(lns):
    # parse govdesi read_events ile read_events_safe arasinda TEK kaynak (kopya yok); davranis degismez
    out = []
    for i, l in enumerate(lns, 1):
        try: d = json.loads(l)
        except ValueError:
            out.append(_sentinel(i, "bad_json")); continue
        ok, why = validate(d)
        if not ok:
            out.append(_sentinel(i, why)); continue
        try:
            out.append(Event(int(d.get("seq", i)), str(d.get("ts", "")), d["decision_id"], d["task_id"],
                             d["role"], d["action"], d["status"], str(d.get("detail", "")),
                             str(d.get("evidence_sha256", ""))))
        except (KeyError, TypeError, ValueError): out.append(_sentinel(i, "field_type"))
    return out
def read_events(path=None):
    # salt-okuyucu: yazmaz; bozuk satir BLOCKED sentinel olur, okuma durmaz (fail-closed)
    return _events_from_lines(_lines(path or stream_path()))
def _bilesen_dosya(path):
    # hata-SONRASI teshis: ust bilesen dosya mi — sinirli derinlik (64) + sabit-nokta kontrolu: olmayan-surucu/kok/UNC/derin yolda SONSUZ DONGU YOK, sinirli surede fail-closed
    p = os.path.dirname(os.path.abspath(path))
    for _ in range(64):
        if not p or os.path.isdir(p): return False
        if os.path.isfile(p): return True
        u = os.path.dirname(p)
        if u == p: return False
        p = u
    return False
def _win_open(p):
    """windows (fd,hata): CreateFileW+GetLastError — Win32 kodundan kesin sinif (CRT belirsizligi yok); share R/W/D; BACKUP_SEMANTICS yok; handle 32/64-bit guvenli, her yolda sahiplik/temizlik."""
    import ctypes, msvcrt
    if "\0" in p: return -1, "io:ValueError"  # gomulu NUL: posix ValueError ile ayni sinif
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateFileW.argtypes = [ctypes.c_wchar_p] + [ctypes.c_uint32] * 2 + [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p]
    k32.CreateFileW.restype = ctypes.c_void_p  # HANDLE icin isaretci-genisligi guvenli (32/64 bit)
    k32.GetFileType.argtypes = [ctypes.c_void_p]; k32.CloseHandle.argtypes = [ctypes.c_void_p]
    h = k32.CreateFileW(p, 0x80000000, 7, None, 3, 0x80, None)
    if not h or h == ctypes.c_void_p(-1).value:
        e = ctypes.get_last_error()  # use_last_error: ctypes cagri aninda yakalar — sonraki cagrilar bozmaz
        if e == 2: return -1, "missing: journal dosya yok"  # ERROR_FILE_NOT_FOUND: ust dizin VAR, dosya yok — kesin eksik
        if e == 3: return -1, "io:NotADirectoryError" if _bilesen_dosya(p) else "missing: journal dosya yok"  # ERROR_PATH_NOT_FOUND: ya eksik ust-dizin (missing) ya dosya-bileseni cakismasi (io) — ayrim hata-sonrasi teshisle
        if e == 267: return -1, "io:NotADirectoryError"  # ERROR_DIRECTORY: ara bilesen dosya — kesin io
        if e in (5, 32): return -1, "io:PermissionError"  # ACCESS_DENIED (ACL/dizin) / SHARING_VIOLATION
        return -1, "io:ERROR_%d" % e
    if k32.GetFileType(h) != 1:  # FILE_TYPE_DISK degilse: pipe/char(NUL)/bilinmeyen — duz dosya degil
        k32.CloseHandle(h); return -1, "not_regular_file: journal normal dosya degil"
    try: return msvcrt.open_osfhandle(h, os.O_RDONLY | os.O_BINARY), None  # sahiplik fd'ye gecer; O_BINARY zorunlu — text-mode CRLF/0x1A cevirisi bayt butunlugunu bozardi
    except OSError:
        k32.CloseHandle(h); return -1, "io:ERROR_osfhandle"
def read_events_safe(path=None):
    """(events, hata): TEK binary okuma — eksik/okunamaz/ozel/utf8 AYRIMLI; bos dosya hata degil; bloklama/TOCTOU/ikinci-okuma yok; read_events miras davranisi degismez. windows: native CreateFileW, posix: os.open."""
    p = path or stream_path()
    if os.name == "nt": fd, err = _win_open(p)
    else:
        try: fd, err = os.open(p, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0)), None
        except FileNotFoundError: return [], "missing: journal dosya yok"
        except (OSError, ValueError) as e: return [], "io:" + type(e).__name__
    if err: return [], err
    try:
        if os.name != "nt" and not stat.S_ISREG(os.fstat(fd).st_mode): return [], "not_regular_file: journal normal dosya degil"  # windows'ta GetFileType zaten eledi
        data = b"".join(iter(lambda: os.read(fd, 1 << 20), b""))
    except OSError as e: return [], "io:" + type(e).__name__
    finally: os.close(fd)
    try: text = data.decode("utf-8")
    except UnicodeDecodeError: return [], "utf8_decode: journal gecersiz bayt iceriyor"
    return _events_from_lines([l for l in text.splitlines() if l.strip()]), None
def _evs(src=None): return read_events(src) if src is None or isinstance(src, str) else list(src)
def states(events):
    # task -> {state, role, decision_id, status}; gecis olayi yoksa SCHEDULED varsayilir
    cur = {}
    for e in _evs(events):
        if e.action == SENT: continue
        r = cur.setdefault(e.task_id, {"state": State.SCHEDULED.value})
        if e.action.startswith(TRANS) and e.status == "OK" and e.action[len(TRANS):] in State.__members__:
            r["state"] = e.action[len(TRANS):]
        r.update(role=e.role, decision_id=e.decision_id, status=e.status)
    return cur
def board(events=None, path=None):
    # G6: kolon sirasi sabit; satir sirasi (durum, task_id, decision_id) deterministik
    cur = states(path if events is None else events)
    order = {s.value: i for i, s in enumerate(State)}
    rows = sorted(((v["state"], k, v["decision_id"], v["role"], v["status"]) for k, v in cur.items()),
                  key=lambda r: (order.get(r[0], 99), r[1], r[2]))
    w = [max([len(COLS[i])] + [len(str(r[i])) for r in rows]) for i in range(len(COLS))]
    fmt = lambda r: " | ".join(str(x).ljust(w[i]) for i, x in enumerate(r))
    return "\n".join([fmt(COLS), "-+-".join("-" * x for x in w)] + [fmt(r) for r in rows])
def waiting(events=None, path=None):
    return sorted(k for k, v in states(path if events is None else events).items()
                  if v["state"] == State.WAITING_DECISION.value)
def emit(decision_id, task_id, role, action, status="OK", detail="", path=None):
    return append({"decision_id": decision_id, "task_id": task_id, "role": role, "action": action,
                   "status": status, "detail": detail}, path)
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
def _show(path=None):
    w = waiting(path)
    print(board(path=path) + "\n\nWAITING_DECISION: " + (", ".join(w) or "(yok)"))
def demo():
    base = tempfile.mkdtemp(prefix="d117d_"); p = os.path.join(base, "office_events.jsonl")
    steps = [("D-117", "T1", "ARCHITECT", TRANS + "SCHEDULED", "OK", "brief"),
             ("D-117", "T1", "BUILDER", TRANS + "IN_PROGRESS", "OK", "kod"),
             ("D-117", "T1", "VERIFIER", "verify", "OK", "self-test 14/14"),
             ("D-117", "T1", "COMMITTER", TRANS + "DONE", "OK", "commit"),
             ("D-117", "T2", "BUILDER", TRANS + "WAITING_DECISION", "OK", "insan onayi")]
    codes = [emit(*s, path=p)["status"] for s in steps]
    ev, b, w = read_events(p), board(path=p), waiting(p)
    print(b + "\n\nWAITING_DECISION: " + (", ".join(w) or "(yok)"))
    ok = (codes == ["WRITTEN"] * 5 and [e.seq for e in ev] == [1, 2, 3, 4, 5]
          and w == ["T2"] and states(ev)["T1"]["state"] == "DONE" and "DONE" in b)
    _rm(base)
    print("[OK]  demo: brief -> kod -> verify -> commit -> WAITING_DECISION" if ok else "[FAIL] demo")
    return 0 if ok else 1
def self_test():
    base, ok = tempfile.mkdtemp(prefix="d117_", dir=ROOT), []
    q, s3, w5, b7, e8, m9, cli = (os.path.join(base, n) for n in ("e.jsonl", "s.jsonl", "w.jsonl", "bad.jsonl", "empty.jsonl", "multi.jsonl", "cli.jsonl"))
    o1 = emit("D-117", "T1", "BUILDER", TRANS + "SCHEDULED", "OK", "basla", q)
    ok.append(("O1 append -> 1 satir, seq=1", o1["status"] == "WRITTEN" and len(_lines(q)) == 1 and read_events(q)[0].seq == 1))
    o2 = append({"decision_id": "D-117", "role": "BUILDER", "action": "x", "status": "OK"}, q)
    ok.append(("O2 task_id yok -> BLOCKED, yazilmaz", o2["status"] == "BLOCKED" and o2["reason"] == "missing_field:task_id" and len(_lines(q)) == 1))
    for i in range(3): emit("D-117", "T%d" % i, "BUILDER", "x", "OK", "", s3)
    ok.append(("O3 seq monotonik 1,2,3", [e.seq for e in read_events(s3)] == [1, 2, 3]))
    raw = open(q, "rb").read()
    ok.append(("O4 BOM yok (EF BB BF degil)", not raw.startswith(b"\xef\xbb\xbf") and raw[:1] == b"{"))
    emit("D-117", "T9", "BUILDER", TRANS + "WAITING_DECISION", "OK", "onay", w5)
    ok.append(("O5 WAITING_DECISION yazilir/okunur", read_events(w5)[0].action == TRANS + "WAITING_DECISION" and waiting(w5) == ["T9"]))
    o6 = emit("D-117", "T9", "BUILDER", TRANS + "PENDING", "OK", "", w5)
    ok.append(("O6 gecersiz durum -> BLOCKED (crash yok)", o6["status"] == "BLOCKED" and o6["reason"] == "bad_state:PENDING" and len(_lines(w5)) == 1))
    good = {"seq": 2, "ts": "", "decision_id": "D-117", "task_id": "T1", "role": "SYSTEM",
            "action": "noop", "status": "OK", "detail": "", "evidence_sha256": ""}
    open(b7, "w", encoding="utf-8").write("{bozuk json\n" + json.dumps(good) + "\n")
    ev7 = read_events(b7)
    ok.append(("O7 bozuk satir -> BLOCKED sentinel + devam", len(ev7) == 2 and ev7[0].status == "BLOCKED" and ev7[0].action == SENT and ev7[1].task_id == "T1"))
    b8 = board(path=e8)
    ok.append(("O8 board 5 kolon, bos dosyada crash yok", b8.splitlines()[0].count("|") == 4 and len(b8.splitlines()) == 2))
    emit("D-117", "T1", "COMMITTER", TRANS + "DONE", "OK", "", m9)
    emit("D-117", "T2", "BUILDER", TRANS + "WAITING_DECISION", "OK", "", m9)
    emit("D-117", "T3", "BUILDER", TRANS + "ON_HOLD", "OK", "", m9)
    ok.append(("O9 waiting() yalniz WAITING_DECISION", waiting(m9) == ["T2"]))
    r10 = board(path=m9).splitlines()
    ok.append(("O10 determinizm: ayni girdi -> ayni tablo", board(path=m9) == "\n".join(r10) and r10[2].startswith("WAITING_DECISION") and r10[4].startswith("DONE")))
    os.environ[ENV], buf = cli, io.StringIO()
    with redirect_stdout(buf): c11, c12 = main(["--emit", "D-117", "T7", "VERIFIER", "verify", "OK", "kanit"]), main(["--show"])
    ok.append(("O11 --emit tek olay + --show gorunur", c11 == 0 and c12 == 0 and len(_lines(cli)) == 1 and "T7" in buf.getvalue() and "VERIFIER" in buf.getvalue()))
    before = (len(_read(m9)), os.path.getsize(m9)); read_events(m9)
    ok.append(("O12 viewer salt-okuyucu: boyut degismez", before == (len(_read(m9)), os.path.getsize(m9))))
    ok.append(("O13 evidence_sha256 = sha256(detail)[:16]", emit("D-117", "T8", "BUILDER", "x", "OK", "govde", s3)["record"].evidence_sha256 == sha16("govde")))
    with redirect_stdout(io.StringIO()): d14 = demo()
    ok.append(("O14 --demo zinciri exit 0", d14 == 0))
    os.environ[ENV] = os.path.join(tempfile.gettempdir(), "d129_outside.jsonl")
    def denied():
        try: stream_path(); return False
        except ValueError: return True
    ok.append(("O15 repo disi ENV -> ValueError (fallback YOK)", denied()))
    ok.append(("O15c repo disi ENV -> emit BLOCKED", emit("D-117", "T1", "BUILDER", "x", "OK", "", None)["status"] == "BLOCKED"))
    os.environ[ENV] = os.path.join(base, "in.jsonl")
    ok.append(("O15b repo ici ENV -> kabul", stream_path() == os.environ[ENV]))
    pr = os.path.join(base, "izin.jsonl"); emit("D-117", "TP", "BUILDER", TRANS + "SCHEDULED", "OK", "", pr)
    if os.name == "posix":
        os.chmod(pr, 0)  # temp dosya: silme icin restore GEREKMEZ (silme dizin yetkisine bakar)
        if hasattr(os, "seteuid") and os.geteuid() == 0:  # root her seyi okur — nobody'ye dusurulmeden olcum YANLIS-PASS olur
            try: os.setegid(65534); os.seteuid(65534); r16 = read_events_safe(pr)
            except OSError: r16 = ([], "drop_failed")
            finally: os.seteuid(0); os.setegid(0)
        else: r16 = read_events_safe(pr)
    else:
        subprocess.run(["icacls", pr, "/inheritance:r", "/deny", "*S-1-1-0:(R)"], capture_output=True)  # deny once gelir: admin bile okuyamaz
        r16 = read_events_safe(pr)
    ok.append(("O16 izin-reddi: events bos + io:PermissionError (posix chmod+root-drop / windows icacls-deny; dogrulanamazsa FAIL, yanlis-pass YOK)",
               r16[0] == [] and str(r16[1]).startswith("io:PermissionError")))
    cl16 = subprocess.run(["icacls", pr, "/reset"], capture_output=True) if os.name != "posix" else None  # reset: deny-ACE kaldirilir, inheritance geri — yoksa dosya SILINEMEZ ve CI temiz-agac FAIL olur
    ok.append(("O16c ACL temizlik: /reset exit 0 (windows) — basarisizlik gizlenmez, posix'te gereksiz", cl16 is None or cl16.returncode == 0))
    r17 = read_events_safe(os.path.join(base, "olmayan_dizin", "icinde.jsonl"))
    r18 = read_events_safe(os.path.join(base, "x\0y.jsonl"))
    ok.append(("O17 eksik ust-dizin missing (io ile karismaz) + O18 gomulu-NUL io:ValueError — iki platformda ayni sozlesme", r17[0] == [] and str(r17[1]).startswith("missing") and str(r18[1]) == "io:ValueError"))
    deep = os.path.join(base, *["d%d" % i for i in range(80)], "x.jsonl")  # 80 bilesen — sinir(64) asimi
    t9 = time.time(); bd = (_bilesen_dosya(deep), _bilesen_dosya(os.path.join(base, "izin.jsonl", "icinde.jsonl"))); ms9 = int((time.time() - t9) * 1000)
    ok.append(("O19 _bilesen_dosya sonlanir: derin/gecersiz yolda sinirli surede biter, dosya-bilesen True, olmayan yol False (sonsuz dongu yok)",
               ms9 < 2000 and bd[0] is False and bd[1] is True))
    jb2 = os.path.join(base, "bayt.jsonl")
    open(jb2, "wb").write(b'{"a":1}\r\n' + b"\x1a" + b"\xff\xfe" + b"tail\r\n")
    raw_ok = len(open(jb2, "rb").read()) == os.path.getsize(jb2)
    e20, h20 = read_events_safe(jb2)  # ham bayt butunlugu: CRLF cevirisiz + 0x1A EOF-degil + binary -> utf8_decode sinifi ama TAM okuma
    ok.append(("O20 ham bayt butunlugu: CRLF donusmez, 0x1A okumayi kesmez — sinif utf8_decode (O_BINARY/windows + posix ayni)", raw_ok and str(h20).startswith("utf8_decode")))
    os.environ.pop(ENV, None); _rm(base)
    for name, passed in ok: print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(x for _, x in ok) else 1
def main(argv):
    if "--self-test" in argv: return self_test()
    if "--demo" in argv: return demo()
    if argv[:1] == ["--emit"] and len(argv) >= 6:
        r = emit(argv[1], argv[2], argv[3], argv[4], argv[5], argv[6] if len(argv) > 6 else "")
        print(json.dumps({"status": r["status"], "reason": r["reason"],
                          "record": r["record"].to_dict() if r["record"] else None}, ensure_ascii=False))
        return 0 if r["status"] == "WRITTEN" else 1
    if argv[:1] == ["--show"]: _show(); return 0
    print("kullanim: python tools/office_stream.py --self-test | --demo | --show | "
          "--emit <decision_id> <task_id> <role> <action> <status> [detail]")
    return 2
if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
# [CAPABILITY_GAP: multi_writer_lock] tek yazar varsayimi; paralel iki surec seq atlatabilir
# [CAPABILITY_GAP: rotation] office_events.jsonl sinirsiz buyur; TTL/kompaksiyon yok
# [CAPABILITY_GAP: no_pii_scan] detail ham metin; credential/PII scrub yok
# [CAPABILITY_GAP: viewer_cli_only] yalniz CLI tablo; 3D/tkinter yok
