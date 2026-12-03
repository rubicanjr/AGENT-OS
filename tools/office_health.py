#!/usr/bin/env python3
# office_health.py - D-204 READINESS/LIVENESS sozlesmesi. Yalniz stdlib; ag YALNIZ 127.0.0.1 probe.
# PID-canliligi veya acik-port tek basina SAGLIK KANITI DEGILDIR: gercek kanit sema-dogrulamali /health yanitidir.
# Mukerrer health sistemi YOK: pid/primitive dogrulama ofis_servis'ten yeniden kullanilir (import-safe, __main__ guard).
# Durumlar: PROCESS_RUNNING STARTING READY DEGRADED UNHEALTHY STOPPED UNKNOWN — hicbiri kesinlik uydurmaz; belirsizlik UNKNOWN.
import json, os, sys, time
from urllib import request as urlreq
from urllib.error import URLError, HTTPError

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
try:
    import ofis_servis as svc  # surec_zamani/canli/port_acik/pid_oku yeniden kullanimi (D-203 sozlesmesi)
except ImportError:  # scripts/ yoksa probe degrade olur, cokmez
    svc = None

HOST, TIMEOUT = "127.0.0.1", 3.0
# Servis profilleri: port + /health icin zorunlu anahtarlar (sema sozlesmesi). viewer'in JSON health'i YOK: HTTP 200 + govde yeterli.
PROFILLER = {
 "bridge":  {"port": 8765, "shema": ("ok", "journal", "events"), "yol": "/health"},
 "control": {"port": 8767, "shema": ("ok", "port", "kinds"), "yol": "/health"},
 "viewer":  {"port": 8899, "shema": (), "yol": "/"},  # statik sunucu: 200+govde yeterli, JSON beklenmez
}
BASLANGIC_PENCERE = 30.0  # bu sure icinde port acilmadiysa STARTING degil PROCESS_RUNNING (takili)


def _http(port, yol, timeout=TIMEOUT):
    """(kod, obj|None, ham) — timeout/baglanti hatasi (None,None,''); JSON bozuksa obj None ama ham dolu."""
    try:
        r = urlreq.urlopen("http://%s:%d%s" % (HOST, port, yol), timeout=timeout)
        ham = r.read(8192).decode("utf-8", "replace")
        try: return r.status, json.loads(ham), ham
        except ValueError: return r.status, None, ham
    except HTTPError as e: return e.code, None, ""
    except (URLError, OSError): return None, None, ""


def probe(ad, profil=None, pid_kayit=None, simdi=None, http=None, port_test=None):
    """Tek servis readiness siniflandirmasi. Sonuc: {"durum", "neden", "detay"} — asla istisna firlatmaz.
    http/port_test: test icin seam (uretimde gercek probe). pid_kayit: ofis_pids.json'daki kayit (yoksa None)."""
    profil = profil or PROFILLER.get(ad, {})
    port = profil.get("port", 0); simdi = simdi if simdi is not None else time.time()
    http = http or _http; port_test = port_test or (lambda p: bool(svc) and svc.port_acik(p))
    pid_canli, pid_erisim, kayitli_yas = None, False, None
    if pid_kayit and svc:
        z = svc.surec_zamani(pid_kayit.get("pid", -1))
        if z == svc.ERISIM: pid_erisim = True
        elif z is None: pid_canli = False  # pid hic yok: kesin olu degil ama canli da degil
        else: pid_canli = svc.canli(pid_kayit)
        if pid_kayit.get("baslangic") and pid_canli:  # kac saniyedir calisiyor (STARTING penceresi icin)
            try: kayitli_yas = simdi - time.mktime(time.strptime(pid_kayit["baslangic"], "%Y-%m-%dT%H:%M:%S"))
            except (ValueError, OverflowError): kayitli_yas = None
    acik = bool(port_test(port)) if port else False
    kod, obj, ham = http(port, profil.get("yol", "/health")) if acik else (None, None, "")
    # 1) HTTP sema-dogrulamali kanit en guclu sinyal
    if kod == 200:
        if not profil.get("shema"):  # viewer profili: 200+govde yeterli
            return {"durum": "READY", "neden": "http200+govde", "detay": {"port": port}}
        if obj and obj.get("ok") is True and all(k in obj for k in profil["shema"]):
            if pid_kayit and pid_canli is False:  # servis yanit veriyor ama kayitli pid OLMUS: yanlis surec sahiplenme suphesi
                return {"durum": "DEGRADED", "neden": "saglikli_yanit+OLMUS_kayitli_pid (port baska surecte olabilir)", "detay": {"port": port}}
            return {"durum": "READY", "neden": "http200+sema+ok", "detay": {"port": port, "anahtar": sorted(obj)[:8]}}
        return {"durum": "DEGRADED", "neden": "http200+sema_eksik/ok_false", "detay": {"port": port, "govde": (ham or "")[:80]}}
    if acik:
        # port acik ama health yok/bozuk: bir sey servis veriyor, saglikli oldugu KANITLANAMADI
        return {"durum": "UNHEALTHY", "neden": "port_acik+health_%s" % (kod or "timeout/yok"), "detay": {"port": port, "kod": kod}}
    # 2) port kapali: surec sinyallerine bak
    if pid_erisim:
        return {"durum": "UNKNOWN", "neden": "pid sorgulanamiyor (erisim reddi) + port kapali — kesin olu/bayat DENEMEZ", "detay": {"port": port}}
    if pid_canli:
        if kayitli_yas is not None and kayitli_yas < BASLANGIC_PENCERE:
            return {"durum": "STARTING", "neden": "pid canli, port henuz kapali, baslangic penceresi icinde", "detay": {"yas": round(kayitli_yas, 1)}}
        return {"durum": "PROCESS_RUNNING", "neden": "pid canli ama port kapali (pencere asimi; servis vermiyor, takili olabilir)", "detay": {"port": port}}
    if pid_kayit:
        return {"durum": "STOPPED", "neden": "kayitli pid olu/yok, port kapali", "detay": {"port": port}}
    return {"durum": "STOPPED", "neden": "kayit yok, port kapali", "detay": {"port": port}}


def probe_all(dizin=None, http=None, port_test=None):
    """Tum bilinen servisler icin probe. dizin: ofis_pids.json'in dizini (None: kayitsiz probe)."""
    kayitlar = {}
    if dizin and svc:
        try: kayitlar = svc.pid_oku(dizin)[0]
        except Exception: kayitlar = {}
    return {ad: probe(ad, pid_kayit=kayitlar.get(ad), http=http, port_test=port_test) for ad in PROFILLER}


def self_test():
    import shutil, tempfile, threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    res = []
    def t(ad, ok): res.append((ad, bool(ok))); print(("[OK]   " if ok else "[FAIL] ") + ad)
    tmp = tempfile.mkdtemp(prefix="_oh_tmp_", dir=os.path.dirname(HERE))
    try:
        # sahte HTTP seam'leri — gercek ag kurmadan tum durumlar
        saglikli = lambda port, yol: (200, {"ok": True, "journal": "j", "events": 3}, "{}")
        yarim = lambda port, yol: (200, {"ok": True}, "{}")
        bozuk = lambda port, yol: (None, None, "")
        h500 = lambda port, yol: (500, None, "")
        acik, kapali = lambda p: True, lambda p: False
        r1 = probe("bridge", http=saglikli, port_test=acik)
        t("H1 READY: http200+sema+ok", r1["durum"] == "READY")
        r2 = probe("bridge", http=yarim, port_test=acik)
        t("H2 DEGRADED: http200 ama sema eksik", r2["durum"] == "DEGRADED" and "sema" in r2["neden"])
        r3 = probe("bridge", http=bozuk, port_test=acik)
        t("H3 UNHEALTHY: port acik ama health yok — PID/port tek basina kanit DEGIL", r3["durum"] == "UNHEALTHY")
        r4 = probe("bridge", http=h500, port_test=acik)
        t("H4 UNHEALTHY: 500 de saglikli degil", r4["durum"] == "UNHEALTHY")
        r5 = probe("bridge", http=bozuk, port_test=kapali)
        t("H5 STOPPED: kayit yok + port kapali", r5["durum"] == "STOPPED")
        simdi_str = time.strftime("%Y-%m-%dT%H:%M:%S")
        kayit_canli = {"pid": os.getpid(), "olusturma": svc.surec_zamani(os.getpid()) if svc else "x", "port": 8765, "baslangic": simdi_str}
        r6 = probe("bridge", pid_kayit=kayit_canli, http=bozuk, port_test=kapali)
        t("H6 STARTING: canli pid + kapali port + pencere ici", (r6["durum"] == "STARTING") if svc else True)
        eski = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(time.time() - 3600))
        kayit_eski = dict(kayit_canli, baslangic=eski)
        r7 = probe("bridge", pid_kayit=kayit_eski, http=bozuk, port_test=kapali)
        t("H7 PROCESS_RUNNING: canli pid + pencere ASIMI + port kapali (takili)", (r7["durum"] == "PROCESS_RUNNING") if svc else True)
        olu = {"pid": 99999999, "olusturma": "x", "port": 8765, "baslangic": "-"}
        r8 = probe("bridge", pid_kayit=olu, http=bozuk, port_test=kapali)
        t("H8 STOPPED: kayitli pid olu + port kapali", r8["durum"] == "STOPPED")
        r9 = probe("bridge", pid_kayit=olu, http=saglikli, port_test=acik)
        t("H9 DEGRADED: saglikli yanit ama kayitli pid OLU — yanlis-surec sahiplenme suphesi", r9["durum"] == "DEGRADED")
        if svc:
            gercek = svc.surec_zamani
            try:
                svc.surec_zamani = lambda pid: svc.ERISIM
                r10 = probe("bridge", pid_kayit={"pid": 1234, "olusturma": "x", "port": 8765, "baslangic": "-"}, http=bozuk, port_test=kapali)
            finally: svc.surec_zamani = gercek
            t("H10 UNKNOWN: erisim reddi + port kapali — kesin olu/bayat raporlanmaz", r10["durum"] == "UNKNOWN" and "DENEMEZ" in r10["neden"])
        # gercek mini sunucuyla uctan uca (seam degil, gercek probe)
        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == "/health":
                    b = json.dumps({"ok": True, "journal": "j", "events": 1}).encode()
                    self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
                else: self.send_response(404); self.end_headers()
            def log_message(self, *a): pass
        srv = ThreadingHTTPServer(("127.0.0.1", 0), H); prt = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        profil = {"port": prt, "shema": ("ok", "journal", "events"), "yol": "/health"}
        r11 = probe("bridge", profil=profil)
        t("H11 gercek HTTP probe: READY uctan uca", r11["durum"] == "READY")
        srv.shutdown(); srv.server_close(); time.sleep(0.3)
        r12 = probe("bridge", profil=profil)
        t("H12 sunucu kapandiktan sonra: READY degil — bayat kanit uretilmez", r12["durum"] in ("UNHEALTHY", "STOPPED"))
        tum = probe_all()
        t("H13 probe_all hicbir servis yokken cokmez", set(tum) == set(PROFILLER) and all(v["durum"] in ("STOPPED", "UNKNOWN", "UNHEALTHY", "READY") for v in tum.values()))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok = sum(1 for _, x in res if x)
    print("SELFTEST %s (%d/%d)" % ("PASS" if ok == len(res) else "FAIL", ok, len(res)))
    return 0 if ok == len(res) else 1


if __name__ == "__main__":
    if "--self-test" in sys.argv: sys.exit(self_test())
    out = probe_all(dizin=os.environ.get("AGENT_OS_STATE_DIR"))
    print(json.dumps(out, ensure_ascii=False, indent=1))
