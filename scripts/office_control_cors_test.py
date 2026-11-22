#!/usr/bin/env python3
# office_control_cors_test.py - D-135 tarayici katmani (CORS/preflight) olcumu. Yalniz stdlib.
# Gercek HTTP istekleri: ephemeral port, make_server(port=0). Sunucu-sunucu degil, baslik duzeyi olcum.
import http.client, json, os, shutil, sys, tempfile, threading
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
import office_control as oc
import office_stream as stream

ORIGIN = oc.ORIGIN
TOK = "d135-test-token"


def mock_run(argv, timeout=None, cwd=None):
    return {"code": 0, "out": "STATE  TASK_ID\nWAITING_DECISION  T1", "timeout": False}


def req(port, method, path, token=None, body=None, origin=None, extra=None):
    c = http.client.HTTPConnection(oc.HOST, port, timeout=10)
    h = {}
    if token is not None:
        h["X-Office-Token"] = token
    if origin is not None:
        h["Origin"] = origin
    for k, v in (extra or {}).items():
        h[k] = v
    raw = json.dumps(body).encode("utf-8") if body is not None else None
    if raw:
        h["Content-Type"] = "application/json"
    c.request(method, path, body=raw, headers=h)
    r = c.getresponse()
    data = r.read()
    hs = r.getheaders()
    c.close()
    return r.status, hs, data


def hdr(hs, name):
    return [v for k, v in hs if k.lower() == name.lower()]


def main():
    ok = []
    chk = lambda n, c: ok.append((n, bool(c)))
    base = Path(tempfile.mkdtemp(prefix="d135_", dir=str(oc.ROOT)))
    old = os.environ.get(stream.ENV)
    os.environ[stream.ENV] = str(base / "ev.jsonl")   # repo ici gecici; gercek journal'a YAZILMAZ
    srv = oc.make_server(0, TOK, {"run": mock_run})
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    port = srv.server_address[1]
    try:
        s, hs, body = req(port, "OPTIONS", "/intents", origin=ORIGIN,
                          extra={"Access-Control-Request-Method": "POST",
                                 "Access-Control-Request-Headers": "x-office-token"})
        acam, acah = " ".join(hdr(hs, "Access-Control-Allow-Methods")), " ".join(hdr(hs, "Access-Control-Allow-Headers"))
        chk("H18 preflight -> 204 + ACAO==ORIGIN + ACAM OPTIONS + ACAH x-office-token",
            s == 204 and hdr(hs, "Access-Control-Allow-Origin") == [ORIGIN]
            and "OPTIONS" in acam and "x-office-token" in acah.lower())

        s, hs, body = req(port, "POST", "/intent", TOK, {"kind": "status", "decision_id": "D-135"}, ORIGIN)
        chk("H19 POST /intent (status, mock) dogru token -> 200 + ACAO",
            s == 200 and hdr(hs, "Access-Control-Allow-Origin") == [ORIGIN])

        s, hs, body = req(port, "GET", "/intents", TOK, None, ORIGIN)
        chk("H19b GET /intents dogru token -> 200 + ACAO (tarayicinin gercek yolu)",
            s == 200 and hdr(hs, "Access-Control-Allow-Origin") == [ORIGIN])

        s, hs, body = req(port, "POST", "/intent", "yanlis", {"kind": "status", "decision_id": "D-135"}, ORIGIN)
        chk("H20 yanlis token -> 401 + ACAO",
            s == 401 and hdr(hs, "Access-Control-Allow-Origin") == [ORIGIN])

        s, hs, body = req(port, "POST", "/intent", TOK, {"kind": "status", "decision_id": "D-135"}, "http://evil.invalid")
        chk("H21 izinsiz Origin -> 403", s == 403)

        bad = []
        for label, s2, hs2 in (
                ("204", *req(port, "OPTIONS", "/intents", origin=ORIGIN)[:2]),
                ("200", *req(port, "GET", "/intents", TOK, None, ORIGIN)[:2]),
                ("401", *req(port, "GET", "/intents", "yanlis", None, ORIGIN)[:2]),
                ("403", *req(port, "GET", "/health", None, None, "http://evil.invalid")[:2])):
            n = len(hdr(hs2, "Access-Control-Allow-Origin"))
            if n != 1:
                bad.append("%s=%d" % (label, n))
        chk("H22 her yanitta ACAO baslik SAYISI == 1 (cift baslik kilidi)", not bad)

        s, hs, body = req(port, "OPTIONS", "/intents", origin=ORIGIN)
        chk("H23 204 govdesiz + Content-Type YOK",
            s == 204 and body == b"" and not hdr(hs, "Content-Type"))
    finally:
        srv.shutdown()
        srv.server_close()
        th.join(5)
        if old is None:
            os.environ.pop(stream.ENV, None)
        else:
            os.environ[stream.ENV] = old
        shutil.rmtree(base, ignore_errors=True)
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1


if __name__ == "__main__":
    sys.exit(main())
