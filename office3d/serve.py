#!/usr/bin/env python3
# serve.py - D-123 viewer icin yerel statik sunucu (YALNIZ viewer klasoru).
# Neden var: office3d.js ESM `import "three"` kullanir; tarayici file:// uzerinden
# modul importunu CORS ile bloklar -> HTTP gerekir.
# Windows RST onarimi D-122'de olculen yontemle ayni: drain -> shutdown(SHUT_WR).
import http.server, os, socket, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOST, PORT = "127.0.0.1", 8899


class Handler(http.server.SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=HERE, **kw)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def finish(self):
        try:
            self.wfile.flush()
        except Exception:
            pass
        try:
            self.connection.settimeout(0.25)
            while self.connection.recv(4096):
                pass
        except OSError:
            pass
        try:
            self.connection.shutdown(socket.SHUT_WR)
        except OSError:
            pass
        try:
            super().finish()
        except Exception:
            pass


def main(argv):
    port = int(argv[argv.index("--port") + 1]) if "--port" in argv else PORT
    srv = http.server.ThreadingHTTPServer((HOST, port), Handler)
    srv.daemon_threads = True
    print("viewer: http://%s:%d/  (kok: %s)" % (HOST, srv.server_address[1], HERE))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

import threading as _th
_th.Event().wait()  # E5: main bloklansin; daemon server olmesin
