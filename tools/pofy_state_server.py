#!/usr/bin/env python3
# pofy_state_server.py - bağımlılıksız state sunucusu (yalnız stdlib)
import json, os, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HOST, PORT = "127.0.0.1", 8787
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")
EMPTY = {"tasks": {}, "circuit_state": "CLOSED", "updated_at": None}
LOCK = threading.Lock()

def read_state():
    # state.json yoksa veya bozuksa boş şema döner
    try:
        with open(STATE, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else dict(EMPTY)
    except (OSError, ValueError):
        return dict(EMPTY)

def write_state(new):
    # atomik yazma: .tmp dosyası + os.replace (Windows kilidi için tekrar denenir)
    tmp = STATE + ".tmp"
    with LOCK:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(new, f, ensure_ascii=False); f.flush(); os.fsync(f.fileno())
        for i in range(10):
            try: os.replace(tmp, STATE); return
            except PermissionError:
                if i == 9: raise
                time.sleep(0.2)

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def out(self, code, obj):
        # JSON yanıtı yaz
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        # /health, /state.json, /events yönlendirmesi
        p = self.path.split("?")[0]
        if p == "/events": return self.sse()
        if p == "/health": return self.out(200, {"status": "ok"})
        if p == "/state.json": return self.out(200, read_state())
        self.out(404, {"error": "yok"})
    def do_POST(self):
        # gövde JSON nesnesi olmalı; state atomik yazılır
        if self.path.split("?")[0] != "/state.json": return self.out(404, {"error": "yok"})
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            if not isinstance(body, dict): raise ValueError
        except (ValueError, OSError):
            return self.out(400, {"error": "geçersiz JSON"})
        st = dict(EMPTY); st.update(read_state()); st.update(body)
        st["updated_at"] = body.get("updated_at") or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        try: write_state(st)
        except OSError as e: return self.out(500, {"error": str(e)})
        self.out(200, st)
    def sse(self):
        # SSE akışı; aynı state değişmediyse ping, yedek olarak 1 sn polling
        self.send_response(200); self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache"); self.end_headers()
        last = None
        try:
            while True:
                cur = json.dumps(read_state(), ensure_ascii=False, sort_keys=True)
                self.wfile.write((("data: %s\n\n" % cur) if cur != last else ": ping\n\n").encode())
                self.wfile.flush(); last = cur; time.sleep(1)
        except OSError:
            pass
    def log_message(self, *a): pass

if __name__ == "__main__":
    srv = ThreadingHTTPServer((HOST, PORT), H); srv.daemon_threads = True
    print("pofy_state_server http://%s:%d" % (HOST, PORT))
    try: srv.serve_forever()
    except KeyboardInterrupt: srv.server_close()
