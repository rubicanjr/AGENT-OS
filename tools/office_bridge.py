#!/usr/bin/env python3
# office_bridge.py - D-122 OFFICE_BRIDGE: journal'i salt-okur JSON servis eden localhost koprusu.
# Tarayici local dosyayi fetch edemez (CORS/file:// kisiti genel bilgi; bu turde OLCULMEDI -> gap).
# YAZMA YOK, uzak bind YOK, static dosya YOK. stdlib-only; ag disi istek yok; LLM yok.
import http.client, json, os, shutil, socket, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import office_stream as stream
HOST, DEFAULT_PORT, COLS = "127.0.0.1", 8765, list(stream.COLS)
ORIGIN = "http://127.0.0.1:8899"
ROUTES = {"/health": "health", "/events": "events", "/board": "board", "/waiting": "waiting",
          "/snapshot": "snapshot"}
SEED = [("T1", "ARCHITECT", "TRANSITION:SCHEDULED"), ("T1", "BUILDER", "TRANSITION:IN_PROGRESS"),
        ("T2", "BUILDER", "TRANSITION:WAITING_DECISION")]

def _lines(p):
    try:
        with open(p, encoding="utf-8") as f: return [l for l in f.read().splitlines() if l.strip()]
    except OSError: return []

def _public_event(event):
    # D-209 stores the full card in detail, including in existing journals.
    # Only paired Control serves that card. Keep the board metadata public.
    data = event.to_dict()
    if event.decision_id == "D-209" and str(event.task_id).startswith("D205-"):
        return {key: data[key] for key in ("seq", "ts", *stream.REQ)}
    return data

def payload(kind, journal):
    # journal yoksa bos liste/0 doner: crash YOK. Yazma yolu hic yok (salt-okur).
    if kind == "health":
        return {"ok": True, "journal": os.path.abspath(journal), "events": len(_lines(journal))}
    if kind == "events":
        return [_public_event(e) for e in stream.read_events(journal)]
    if kind == "waiting":
        return stream.waiting(journal)
    if kind == "snapshot":
        # D-199: events+board+waiting TEK journal okumasindan — istemci yirtik anlik goruntu alamaz.
        # read_events_safe: gercek open/read sonucu tek binary okumada siniflanir — eksik/okunamaz/ozel/utf8 ayrimi, TOCTOU/ikinci-okuma/bloklama yok.
        evs, err = stream.read_events_safe(journal)
        if err: return {"columns": COLS, "rows": [], "events": [], "waiting": [], "seq": 0, "journal_error": err}
        sts, ords = stream.states(evs), {x.value: i for i, x in enumerate(stream.State)}
        srows = sorted(([v["state"], k, v["decision_id"], v["role"], v["status"]] for k, v in sts.items()),
                       key=lambda r: (ords.get(r[0], 99), r[1], r[2]))
        return {"columns": COLS, "rows": srows, "events": [_public_event(e) for e in evs],
                "waiting": stream.waiting(evs), "seq": len(evs)}
    st, order = stream.states(journal), {s.value: i for i, s in enumerate(stream.State)}
    rows = sorted(([v["state"], k, v["decision_id"], v["role"], v["status"]] for k, v in st.items()),
                  key=lambda r: (order.get(r[0], 99), r[1], r[2]))
    return {"columns": COLS, "rows": rows}

class Handler(BaseHTTPRequestHandler):
    # KOK NEDEN (olculdu, D-122): Windows'ta close() abortive RST uretiyor; HTTP/1.1 veya
    # SO_LINGER yetmiyor (0/8->4-7/8 reset). Cozum: EOF'a kadar drain, SONRA shutdown(SHUT_WR).
    # drain->shutdown = 0/50 fail, en kotu 25ms; shutdown->drain = 9/50 fail, 5s stall (RED).
    protocol_version = "HTTP/1.1"
    journal = None
    def log_message(self, fmt, *args): pass  # varsayilan log kapali: journal icerigi loga YAZILMAZ
    def finish(self):
        try: self.wfile.flush()
        except Exception: pass
        try:
            self.connection.settimeout(0.25)
            while self.connection.recv(4096): pass
        except OSError: pass
        try: self.connection.shutdown(socket.SHUT_WR)
        except OSError: pass
        try: super().finish()
        except Exception: pass
    def _send(self, code, body, t0):
        raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        o = self.headers.get("Origin")
        if o is not None: self.send_header("Vary", "Origin")
        if o == ORIGIN: self.send_header("Access-Control-Allow-Origin", ORIGIN)
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(raw)
        self.wfile.flush()
        self.close_connection = True
        print("%s %s %d %.1fms" % (self.command, self.path, code, (time.perf_counter() - t0) * 1000))
    def do_GET(self):
        t0, path = time.perf_counter(), self.path.split("?")[0]
        kind = ROUTES.get(path)
        if kind is None: return self._send(404, {"error": "not_found", "path": path}, t0)
        try: body = payload(kind, self.journal)
        except Exception as e: return self._send(500, {"error": "internal", "type": e.__class__.__name__}, t0)
        self._send(200, body, t0)
    def _deny(self):
        self._send(405, {"error": "method_not_allowed", "method": self.command}, time.perf_counter())
    do_POST = do_PUT = do_DELETE = do_PATCH = _deny

def make_server(journal, port=DEFAULT_PORT):
    srv = ThreadingHTTPServer((HOST, port), type("Bridge", (Handler,), {"journal": os.path.abspath(journal)}))
    srv.daemon_threads = True
    return srv

def _probe(journal, reqs):
    # gecici ephemeral port + daemon thread; donuste shutdown+join -> kalici server BIRAKMAZ
    srv, out = make_server(journal, 0), []
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        for req in reqs:
            method, path = req[0], req[1]
            c = http.client.HTTPConnection(HOST, srv.server_address[1], timeout=5)
            c.request(method, path, headers={"Origin": req[2]} if len(req) > 2 else {}); r = c.getresponse(); raw = r.read()
            hdrs = {k.lower(): v for k, v in r.getheaders()}; c.close()
            try: body = json.loads(raw.decode("utf-8"))
            except ValueError: body = None
            out.append((r.status, body, hdrs))
    finally:
        srv.shutdown(); srv.server_close(); th.join(5)
    return srv, th, out

def self_test():
    base, ok = tempfile.mkdtemp(prefix="d122_"), []
    chk = lambda n, c: ok.append((n, bool(c)))
    j = os.path.join(base, "office_events.jsonl")
    for tid, role, act in SEED: stream.emit("D-122", tid, role, act, "OK", "", j)
    size0 = os.path.getsize(j)
    srv, th, r = _probe(j, [("GET", "/health"), ("GET", "/events"), ("GET", "/board"),
                            ("GET", "/waiting"), ("POST", "/events"), ("GET", "/unknown"), ("GET", "/snapshot")])
    health, events, board, waiting, post, unknown, snap = r
    chk("B1 /health 200 + mutlak journal yolu + events=3", health[0] == 200 and health[1]["ok"] is True
        and health[1]["journal"] == os.path.abspath(j) and health[1]["events"] == 3)
    chk("B2 /events journal ile birebir (3 olay)", events[0] == 200 and len(events[1]) == len(_lines(j)) == 3
        and events[1] == [e.to_dict() for e in stream.read_events(j)])
    j2 = os.path.join(base, "bad.jsonl")
    with open(j2, "w", encoding="utf-8") as f:
        f.write("{bozuk json\n" + json.dumps(stream.read_events(j)[0].to_dict()) + "\n")
    _, _, r3 = _probe(j2, [("GET", "/events")])
    chk("B3 bozuk satir -> PARSE_ERROR sentinel + 200", r3[0][0] == 200 and len(r3[0][1]) == 2
        and r3[0][1][0]["action"] == stream.SENT and r3[0][1][0]["status"] == "BLOCKED")
    chk("B4 /board 5 kolon sabit sira", board[0] == 200 and board[1]["columns"] == COLS
        and len(board[1]["rows"]) == 2 and all(x[0] in {s.value for s in stream.State} for x in board[1]["rows"]))
    chk("B5 /waiting yalniz WAITING_DECISION", waiting[0] == 200 and waiting[1] == ["T2"])
    chk("B6 POST /events -> 405", post[0] == 405)
    chk("B7 GET /unknown -> 404", unknown[0] == 404)
    _, _, r8 = _probe(os.path.join(base, "yok.jsonl"), [("GET", "/events")])
    chk("B8 journal yok -> [] + 200", r8[0][0] == 200 and r8[0][1] == [])
    chk("B9 bind adresi 127.0.0.1", srv.server_address[0] == HOST)
    _, _, rc = _probe(j, [("GET", "/board", ORIGIN), ("GET", "/waiting", ORIGIN), ("GET", "/health", "http://evil.example")])
    chk("B10 CORS ACAO=ORIGIN + Vary; yanlis Origin'de ACAO YOK",
        rc[0][2].get("access-control-allow-origin") == ORIGIN and rc[0][2].get("vary") == "Origin"
        and "access-control-allow-origin" not in rc[2][2] and rc[1][0] == 200 and rc[1][2].get("access-control-allow-origin") == ORIGIN)
    chk("B11 journal boyutu degismedi (m=0, salt-okur)", os.path.getsize(j) == size0 and len(_lines(j)) == 3)
    chk("B12 self-test sonrasi kalici thread yok", th.is_alive() is False)
    chk("B13 /snapshot tek okuma: events+rows+waiting+seq tutarli (D-199)",
        snap[0] == 200 and snap[1]["seq"] == len(snap[1]["events"]) == 3
        and snap[1]["columns"] == COLS and snap[1]["waiting"] == ["T2"]
        and any(row[1] == "T1" and row[0] == "IN_PROGRESS" for row in snap[1]["rows"])
        and snap[1]["events"] == events[1])
    # D-199 delta: eksik senaryolar — bos/bozuk/kismi journal, eszamanli append, bayt-salt-okur, performans.
    je = os.path.join(base, "bos.jsonl"); open(je, "w").close()
    _, _, re_ = _probe(je, [("GET", "/snapshot")])
    s_e = re_[0][1] or {}
    chk("B14 bos journal: snapshot 200, seq=0, tum gorunumler bos",
        re_[0][0] == 200 and s_e.get("seq") == 0 and s_e.get("events") == [] and s_e.get("rows") == [] and s_e.get("waiting") == [])
    jp = os.path.join(base, "kismi.jsonl")
    with open(jp, "w", encoding="utf-8") as f: f.write('{"task_id": "T9", "act')  # yarim satir, newline YOK
    _, _, rp = _probe(jp, [("GET", "/snapshot")])
    s_p = rp[0][1] or {}
    chk("B15 kismi son satir: cokezmez, 200, seq==len(events) invarianti korunur",
        rp[0][0] == 200 and s_p.get("seq") == len(s_p.get("events", [])))
    _, _, rb = _probe(j2, [("GET", "/snapshot")])  # j2: bozuk satir + 1 gecerli (B3'teki)
    s_b = rb[0][1] or {}
    chk("B16 bozuk satirli journal: snapshot 200, seq==len(events), gecerli olay gorunumde",
        rb[0][0] == 200 and s_b.get("seq") == len(s_b.get("events", [])) == 2)
    def consistent(s):
        return s.get("seq") == len(s.get("events", [])) and all(len(r) == 5 for r in s.get("rows", [])) \
            and all(isinstance(w, str) for w in s.get("waiting", []))
    jc = os.path.join(base, "eszamanli.jsonl")
    stream.emit("D-122", "TC", "BUILDER", "TRANSITION:SCHEDULED", "OK", "", jc)
    stop_w, errs, seen = {"x": False}, [], [0]
    def writer():
        try:
            for i in range(25):
                stream.emit("D-122", "TC", "BUILDER", "TRANSITION:IN_PROGRESS", "OK", "", jc)
        except Exception as e: errs.append("writer-exc: %r" % e)  # thread exception test sonucuna TASINIR
    def reader():
        try:
            while not stop_w["x"]:
                ss = payload("snapshot", jc); seen[0] += 1
                if not consistent(ss): errs.append(ss)
        except Exception as e: errs.append("reader-exc: %r" % e)
    wt = threading.Thread(target=writer); rt = threading.Thread(target=reader)
    rt.start(); wt.start(); wt.join(10); stop_w["x"] = True; rt.join(5)
    chk("B17 eszamanli append: ic-tutarlilik + thread exception yok + ara gozlem yapildi + thread'ler sonlandi",
        errs == [] and seen[0] > 0 and not wt.is_alive() and not rt.is_alive()
        and consistent(payload("snapshot", jc)))
    import hashlib as _hl
    h0 = _hl.sha256(open(j, "rb").read()).hexdigest()
    _probe(j, [("GET", "/snapshot"), ("GET", "/events"), ("GET", "/board"), ("GET", "/waiting")])
    chk("B18 bayt-seviyesi salt-okur: sha256(journal) tum GET'lerden sonra degismedi (B11'in guclu bicimi)",
        _hl.sha256(open(j, "rb").read()).hexdigest() == h0)
    orig_safe, orig_re, cnt = stream.read_events_safe, stream.read_events, {"s": 0, "e": 0}
    def cnt_safe(p=None): cnt["s"] += 1; return orig_safe(p)
    def cnt_re(p=None): cnt["e"] += 1; return orig_re(p)
    stream.read_events_safe, stream.read_events = cnt_safe, cnt_re
    s20 = payload("snapshot", j); one = cnt["s"]
    cnt["e"] = 0
    evs1, evs2 = payload("events", j), payload("events", j)  # kusurlu coklu-okuma simulasyonu
    multi = cnt["e"]
    stream.read_events_safe, stream.read_events = orig_safe, orig_re
    # bagimsiz beklenti: snapshot rows/waiting AYNI events listesinden yeniden hesaplanir
    evs_obj = orig_re(j)
    sts_x, ords_x = stream.states(evs_obj), {x.value: i for i, x in enumerate(stream.State)}
    exp_rows = sorted(([v["state"], k, v["decision_id"], v["role"], v["status"]] for k, v in sts_x.items()),
                      key=lambda r: (ords_x.get(r[0], 99), r[1], r[2]))
    chk("B20 tek-okuma deterministik: snapshot tam 1 safe-read; coklu-okuma yakalanir; rows/waiting ayni listeden",
        one == 1 and multi == 2 and s20["rows"] == exp_rows and s20["waiting"] == stream.waiting(evs_obj)
        and s20["seq"] == len(evs_obj) == len(s20["events"]))
    s_b2 = payload("snapshot", j2)  # j2: bozuk satir + gecerli olaylar
    chk("B21 PARSE_ERROR sentinel yayilimi: sentinel events'te BLOCKED, gecerli olay rows/waiting'e yansir",
        any(e.get("action") == stream.SENT and e.get("status") == "BLOCKED" for e in s_b2["events"])
        and any(row[1] == "T1" for row in s_b2["rows"]) and isinstance(s_b2["waiting"], list))
    jx = os.path.join(base, "encoding.jsonl")
    with open(jx, "wb") as f:
        f.write(bytes((123, 34, 116, 97, 115, 107, 95, 105, 100, 34, 58, 32, 34, 84, 69, 34, 125, 10)))
        f.write(bytes((255, 254, 32, 98, 105, 110, 32, 99, 111, 112, 10)))
        f.write(bytes((123, 34, 120, 34, 58, 32, 195)))
    s_x = payload("snapshot", jx)
    chk("B22 gecersiz/kismi UTF-8: cokezmez, fail-closed hata alani beyanli, invariant korunur",
        s_x["seq"] == len(s_x["events"]) and "journal_error" in s_x)
    j_missing = os.path.join(base, "hic_yok.jsonl")  # var olmayan dosya: artik bos ile AYNI DEGIL — ayrim zorunlu
    s_m, s_e2 = payload("snapshot", j_missing), payload("snapshot", je)
    chk("B23 eksik journal ayrimi: journal_error=missing, bos journal'da alan YOK; ikisi de crash'siz bos gorunum (kontrol duzlemi karistirmaz)",
        s_m.get("journal_error") == "missing: journal dosya yok" and "journal_error" not in s_e2 and s_m["seq"] == 0 == s_e2["seq"])
    jd24 = os.path.join(base, "degil_dizin"); open(jd24, "w").close()
    s24 = payload("snapshot", os.path.join(jd24, "icinde.jsonl"))  # yol bileseni dosya: NotADirectoryError — izin/ACL ortamina bagimli OLMAYAN deterministik io: probe (root/ACL yanlis-pass riski sifir)
    chk("B24 okunamaz journal (ENOTDIR probe): io: sinifli, bos-ayrimli, crash yok; dizin probe'u not_regular_file sinifina duser (B25 ile ayni dal)",
        s24.get("journal_error", "").startswith("io:") and s24["seq"] == 0 and "journal_error" not in payload("snapshot", je))
    if os.name == "posix" and hasattr(os, "mkfifo"):
        os.mkfifo(os.path.join(base, "fifo.jsonl")); r25 = payload("snapshot", os.path.join(base, "fifo.jsonl")).get("journal_error", "")
    else: r25 = payload("snapshot", "NUL").get("journal_error", "")  # windows NUL ozel aygiti (her zaman var): S_ISREG ayrimi gercekten olculur — posix fifo bloklama testi korunur, sahte-pass yok
    chk("B25 ozel dosya not_regular_file: posix fifo (sonsuz bloklama YOK) / windows NUL — iki platformda da gercek olcum, platform-kacisli PASS yok", r25.startswith("not_regular_file"))
    chk("B26 hata yokken journal_error alani uretilmez (kontrol yuzu sozlesmesi bozulmaz)",
        "journal_error" not in s20 and "journal_error" not in snap[1])
    chk("B27 hata siniflari karismaz: eksik=missing, okunamaz=io:, bozuk-bayt=utf8_decode; invariant seq==len(events) her durumda",
        s_m["journal_error"].startswith("missing") and s24["journal_error"].startswith("io:") and s_x["journal_error"].startswith("utf8_decode")
        and all(x["seq"] == len(x["events"]) for x in (s_m, s24, s_x)))
    jb = os.path.join(base, "buyuk.jsonl")
    for i in range(2000): stream.emit("D-122", "TB%d" % (i % 50), "BUILDER", "TRANSITION:IN_PROGRESS", "OK", "", jb)
    t0 = time.time(); sb = payload("snapshot", jb); ms = int((time.time() - t0) * 1000)
    print("  [perf] 2000-olay journal snapshot: %d ms (esik YOK, olcum bilgi)" % ms)
    chk("B19 buyuk journal: snapshot tamamlanir ve tutarli (performans olculdu, keyfi esik konmadi)",
        consistent(sb) and sb["seq"] == 2000)
    for name, passed in ok: print(("[OK]  " if passed else "[FAIL] ") + name)
    shutil.rmtree(base, ignore_errors=True)
    return 0 if all(x for _, x in ok) else 1

def main(argv):
    if "--self-test" in argv: return self_test()
    journal, port = stream.stream_path(), DEFAULT_PORT
    if "--port" in argv and len(argv) > argv.index("--port") + 1: port = int(argv[argv.index("--port") + 1])
    if "--journal" in argv and len(argv) > argv.index("--journal") + 1: journal = argv[argv.index("--journal") + 1]
    if "--serve" not in argv:
        print("kullanim: python tools/office_bridge.py --serve [--port 8765] [--journal YOL] | --self-test")
        return 2
    srv = make_server(journal, port)
    print("bridge: http://%s:%d  journal=%s (salt-okur)" % (HOST, srv.server_address[1], os.path.abspath(journal)))
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
    finally: srv.server_close()
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
# [CAPABILITY_GAP: no_auth_no_tls] localhost guveni; auth/TLS yok, uzaga acilirsa REJECT
# [CAPABILITY_GAP: poll_not_push] SSE/WebSocket yok; istemci polling yapar (D-124 adayi)
# [CAPABILITY_GAP: cors_wildcard] Access-Control-Allow-Origin:* — yerel read-only veri icin kabul, beyanli
# [CAPABILITY_GAP: single_journal] tek journal dosyasi servis edilir; coklu journal yok
# [UNMEASURED] CORS/file:// kisiti genel bilgi; bu turde tarayici ile olculmedi
