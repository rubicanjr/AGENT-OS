#!/usr/bin/env python3
# serve.py - D-123 viewer icin yerel statik sunucu (viewer ve D-205 sabit yerel kaynaklari).
# Neden var: office3d.js ESM `import "three"` kullanir; tarayici file:// uzerinden
# modul importunu CORS ile bloklar -> HTTP gerekir.
# Windows RST onarimi D-122'de olculen yontemle ayni: drain -> shutdown(SHUT_WR).
import hashlib
import http.server
import io
import os
from pathlib import Path
import socket
import sys
from urllib.parse import unquote

HERE = os.path.dirname(os.path.abspath(__file__))
HOST, PORT = "127.0.0.1", 8899


# D-205: URL yalnızca tablo anahtarıdır. Disk yolları istekten türetilmez.
ROOT = Path(HERE).resolve().parent
VIEWER = (
    "office3d_interior.js", "office3d_isometric.js", "office3d_tasks.js",
    "index.html", "office3d.js", "office3d_layout.js", "office3d_anim.js",
    "office3d_assets.js", "office3d_console.js", "office3d_chat.js", "vendor/three.module.min.js",
)
# Yerel önizleme Git dışında. Yalnız incelenen sürümün baytlarını sun.
MODULES = {
    "layout.js": "66fe3eb1ff01ad72484c8e3b6fc4f398822802c91fafa48c688508470746d212",
    "vendor/loaders/GLTFLoader.js": "6f1719dcc6a179d30273dfb0de07a8c898a7981f7b08e600b446387f5967371f",
    "vendor/utils/BufferGeometryUtils.js": "c25b7930e570e9ec56173cd3b866ec8d2e10016630db3937efb439daf1cedbf6",
}
MODELS = {
    "0.glb": "8ecc8e62390ebf81ea7401c87bc10dd67d46eda20c2fc76bea80b74ef109590b",
    "0 (1).glb": "eaae43fda7f55a2b44f05d5d77cd30fbbbc82cd4a67c312ff8ec71911c209ca2",
    "0 (2).glb": "3d91976f4064c0dab7906dce9c86b21364c460449911a308da9c3d4ad1bb14be",
    "0 (3).glb": "70b085c1f0fe7f8d1f9f5b696428746749abd7f4388a35a75f1a97b9c87fc59b",
    "05.glb": "ed1ff0beaa5999af694b7389a8e853aa4f4a776cc1ed98cda9ada228a1639a25",
    "AGENTOS_YONETICI.glb": "ce1480fa2abb63964982561074ff14a156c276125ff3fd8a0dba2242fd411b30",
    "AGENT_OS_ERKEK_ANALIST.glb": "f8c62c3f2399e9147b883703370297babd1637a5bc368a4ce2ff212d0c1521f2",
    "AGENT_OS_KADIN_TEKNIK_UZMAN.glb": "a0819d86a01689bee5b723d85eb5fd25505f73ee15fcfe502c60db587e7e1bf8",
    "AGENT_OS_KADIN_YONETICI.glb": "607bb2a604e8ab27d7813306b3e78aab9f54cfca194f61292058624ff105d1ab",
    "AGENT_OS_CHARACTER_FEMALE_01.glb": "cf47c75fae3bdea705b2fbd77b74aebbd0b8bee4c991fc2714d3360cde46c504",
    "AGENT_OS_CHARACTER_MALE_01.glb": "bda37b2543200a7635a12268baa6704d918652f98a6c8c1a1e7c9ae5a9b6b952",
}
RESOURCES = {"/" + name: (ROOT / "office3d" / name, None) for name in VIEWER}
RESOURCES["/"] = RESOURCES["/index.html"]
for name, digest in MODULES.items():
    RESOURCES["/layout/" + name] = (ROOT / "AGENT_OS_3D_YERLESIM" / name, digest)
for name, digest in MODELS.items():
    RESOURCES["/models/" + name] = (ROOT / "superagent/09_visualization" / name, digest)


class Handler(http.server.SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=HERE, **kw)

    def send_head(self):
        route = unquote(self.path.partition("?")[0])
        resource = RESOURCES.get(route)
        if resource is None:
            self.send_error(404)
            return None
        path, digest = resource
        try:
            if path.resolve(strict=True) != path or not path.is_file():
                raise ValueError("Invalid asset")
            data = path.read_bytes()
            if digest and hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Unexpected asset version")
        except (OSError, RuntimeError, ValueError):
            self.send_error(404)
            return None
        mime = {".js": "text/javascript", ".glb": "model/gltf-binary", ".html": "text/html"}
        self.send_response(200)
        self.send_header("Content-Type", mime[path.suffix])
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        return io.BytesIO(data)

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
