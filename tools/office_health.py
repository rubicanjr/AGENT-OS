#!/usr/bin/env python3
# office_health.py - D-204 READINESS/LIVENESS sozlesmesi. Yalniz stdlib; ag YALNIZ 127.0.0.1 probe.
# PID-canliligi veya acik-port tek basina SAGLIK KANITI DEGILDIR: gercek kanit sema-dogrulamali /health yanitidir.
# Mukerrer health sistemi YOK: pid/primitive dogrulama ofis_servis'ten yeniden kullanilir (import-safe, __main__ guard).
# Durumlar: PROCESS_RUNNING STARTING READY DEGRADED UNHEALTHY STOPPED UNKNOWN — hicbiri kesinlik uydurmaz; belirsizlik UNKNOWN.
import http.client
import json, os, socket, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
try:
    import ofis_servis as svc  # surec_zamani/canli/port_acik/pid_oku yeniden kullanimi (D-203 sozlesmesi)
except ImportError:  # scripts/ yoksa probe degrade olur, cokmez
    svc = None

HOST, TIMEOUT = "127.0.0.1", 3.0
# Servis profilleri: port + /health icin zorunlu anahtarlar (sema sozlesmesi). viewer'in JSON health'i YOK: HTTP 200 + govde yeterli.
PROFILLER = {
 "bridge":  {"port": 8765, "shema": {"ok": bool, "journal": str, "events": int}, "yol": "/health"},
 "control": {"port": 8767, "shema": {"ok": bool, "port": int, "kinds": int}, "yol": "/health", "pid_adi": "kontrol"},
 "viewer":  {"port": 8899, "shema": {}, "yol": "/"},  # statik sunucu: 200+govde yeterli, JSON beklenmez
}
BASLANGIC_PENCERE = 30.0  # bu sure icinde port acilmadiysa STARTING degil PROCESS_RUNNING (takili)


GOVDE_LIMITI = 8192


class _ButceliSoket(socket.socket):
    def __init__(self, son):
        super().__init__(socket.AF_INET, socket.SOCK_STREAM)
        self.son = son

    def sureyi_ayarla(self):
        sure = self.son - time.monotonic()
        if sure <= 0:
            raise TimeoutError("HTTP sure asimi")
        self.settimeout(sure)

    def recv_into(self, *args, **kwargs):
        # socket.makefile: readline/read tek cagrida birden cok recv yapabilir.
        self.sureyi_ayarla()
        return super().recv_into(*args, **kwargs)


def _govde(r):
    uzunluk = r.getheader("Content-Length")
    aktarim = r.getheader("Transfer-Encoding")
    if r.headers.defects:
        raise http.client.HTTPException("bozuk baslik")
    if aktarim is None:
        if uzunluk is not None:
            if not uzunluk.strip().isdigit() or r.length is None or r.length > GOVDE_LIMITI:
                raise http.client.HTTPException("gecersiz Content-Length")
            return r.read()  # sinirli uzunluk; erken EOF -> IncompleteRead
        veri = r.read(GOVDE_LIMITI)
        if len(veri) == GOVDE_LIMITI and r.read(1):
            raise http.client.HTTPException("govde limiti")
        return veri
    if uzunluk is not None or aktarim.lower() != "chunked":
        raise http.client.HTTPException("belirsiz aktarim")

    return _chunk_govde(r.fp)


def _chunk_govde(fp):
    # http.client standart okuyucusu veri sonundaki iki baytin CRLF oldugunu denetlemez.
    veri = bytearray()
    while True:
        satir = fp.readline(8193)
        boyut = satir[:-2].partition(b";")[0]
        if not satir.endswith(b"\r\n") or not boyut or boyut.strip(b"0123456789abcdefABCDEF"):
            raise http.client.HTTPException("bozuk chunk boyutu")
        n = int(boyut, 16)
        if n == 0:
            while True:
                satir = fp.readline(8193)
                if satir == b"\r\n":
                    return bytes(veri)
                if not satir.endswith(b"\r\n") or b":" not in satir:
                    raise http.client.HTTPException("bozuk chunk sonu")
        if n > GOVDE_LIMITI - len(veri):
            raise http.client.HTTPException("govde limiti")
        parca = fp.read(n)
        if len(parca) != n or fp.read(2) != b"\r\n":
            raise http.client.IncompleteRead(parca)
        veri.extend(parca)


def _http(port, yol, timeout=TIMEOUT):
    """Tek IPv4 loopback baglantisi; proxy/redirect yok. Eksik HTTP kanit degildir."""
    son = time.monotonic() + timeout
    hata = (None, None, "")
    if not yol.startswith("/") or any(not 33 <= ord(c) <= 126 for c in yol):
        return hata
    istek = "GET %s HTTP/1.1\r\nHost: %s:%d\r\nConnection: close\r\n\r\n" % (yol, HOST, port)
    try:
        with _ButceliSoket(son) as s:
            s.sureyi_ayarla()
            s.connect((HOST, port))
            s.sureyi_ayarla()
            s.sendall(istek.encode("ascii"))
            with http.client.HTTPResponse(s) as r:
                r.begin()
                if r.status != 200:
                    return (r.status, None, "") if time.monotonic() < son else hata
                metin = _govde(r).decode("utf-8", "replace")
    except (http.client.HTTPException, OSError):
        return hata
    try:
        obj = json.loads(metin)
    except (ValueError, RecursionError):
        obj = None
    return (200, obj, metin) if time.monotonic() < son else hata


def probe(ad, profil=None, pid_kayit=None, simdi=None, http=None, port_test=None):
    """Tek servis readiness siniflandirmasi. Sonuc: {"durum", "neden", "detay"} — asla istisna firlatmaz.
    http/port_test: test icin seam (uretimde gercek probe). pid_kayit: ofis_pids.json'daki kayit (yoksa None)."""
    profil = profil or PROFILLER.get(ad, {})
    port = profil.get("port", 0); simdi = simdi if simdi is not None else time.time()
    http = http or _http; port_test = port_test or (lambda p: bool(svc) and svc.port_acik(p))
    pid_canli, pid_erisim, kayitli_yas = None, False, None
    if pid_kayit and svc:
        try:
            z = svc.surec_zamani(pid_kayit.get("pid", -1))
            if z == svc.ERISIM: pid_erisim = True
            elif z is None: pid_canli = False  # normal None: surec bulunamadi
            else: pid_canli = svc.canli(pid_kayit)
        except Exception:
            pid_canli = None  # iki olcumde de istisna, surecin yokluguna kanit degil
        if pid_kayit.get("baslangic") and pid_canli:  # kac saniyedir calisiyor (STARTING penceresi icin)
            try: kayitli_yas = simdi - time.mktime(time.strptime(pid_kayit["baslangic"], "%Y-%m-%dT%H:%M:%S"))
            except (TypeError, ValueError, OverflowError, OSError): kayitli_yas = None
    port_hata = False
    try: acik = bool(port_test(port)) if port else False
    except Exception: acik, port_hata = False, True  # olcum hatasi kapali KANITI degildir
    kod, obj, ham = http(port, profil.get("yol", "/health")) if acik else (None, None, "")
    # 1) HTTP sema-dogrulamali kanit en guclu sinyal
    sahiplik = ("erisim_reddi" if pid_erisim else "canli" if pid_canli is True else "olu/yok" if pid_kayit and pid_canli is False else "dogrulanamadi" if pid_kayit else "kayitsiz") if svc else "dogrulanamadi"
    if kod == 200:
        if not profil.get("shema"):  # viewer profili: 200 + BOS OLMAYAN govde (B2)
            if ham.strip() and pid_kayit and pid_canli is not True:
                return {"durum": "DEGRADED", "neden": "http200+govde ama sahiplik dogrulanamadi", "sahiplik": sahiplik, "detay": {"port": port}}
            if ham.strip(): return {"durum": "READY", "neden": "http200+govde", "sahiplik": sahiplik, "detay": {"port": port}}
            return {"durum": "DEGRADED", "neden": "http200 ama govde BOS — kanit zayif", "sahiplik": sahiplik, "detay": {"port": port}}
        if obj is not None and not isinstance(obj, dict):  # B1: JSON objesi olmayan gecerli yanit — cokme yok
            return {"durum": "DEGRADED", "neden": "http200 ama JSON obje degil (%s)" % type(obj).__name__, "sahiplik": sahiplik, "detay": {"port": port}}
        sema = {**profil["shema"], **PROFILLER.get(ad, {}).get("shema", {})}
        if obj and obj.get("ok") is True and all(type(obj.get(k)) is tip for k, tip in sema.items()):  # tip-dogrulama: anahtar VARLIGI yetmez, null/yanlis-tip READY olamaz
            if "port" in sema and obj["port"] != port:
                return {"durum": "DEGRADED", "neden": "health portu profille uyusmuyor", "sahiplik": sahiplik, "detay": {"port": port}}
            if ad == "bridge" and (not obj["journal"].strip() or obj["events"] < 0):
                return {"durum": "DEGRADED", "neden": "gecersiz journal/events", "sahiplik": sahiplik, "detay": {"port": port}}
            if ad == "control" and (not 1 <= obj["port"] <= 65535 or obj["kinds"] <= 0):
                return {"durum": "DEGRADED", "neden": "gecersiz port/kinds", "sahiplik": sahiplik, "detay": {"port": port}}
            if pid_kayit and pid_canli is False:  # servis yanit veriyor ama kayitli pid OLMUS: yanlis surec sahiplenme suphesi
                return {"durum": "DEGRADED", "neden": "saglikli_yanit+OLMUS_kayitli_pid (port baska surecte olabilir)", "sahiplik": sahiplik, "detay": {"port": port}}
            if pid_kayit and (pid_erisim or pid_canli is not True):  # sahiplik dogrulanamadi/erisim reddi: readiness sahiplikle KARISTIRILMAZ
                return {"durum": "DEGRADED", "neden": "saglikli_yanit+sahiplik_dogrulanamadi (%s)" % sahiplik, "sahiplik": sahiplik, "detay": {"port": port}}
            return {"durum": "READY", "neden": "http200+sema+ok", "sahiplik": sahiplik, "detay": {"port": port, "anahtar": sorted(obj)[:8]}}
        return {"durum": "DEGRADED", "neden": "http200+sema_eksik/ok_false", "sahiplik": sahiplik, "detay": {"port": port}}
    if acik:
        # port acik ama health yok/bozuk: bir sey servis veriyor, saglikli oldugu KANITLANAMADI
        return {"durum": "UNHEALTHY", "neden": "port_acik+health_%s" % (kod or "timeout/yok"), "sahiplik": sahiplik, "detay": {"port": port, "kod": kod}}
    # 2) port kapali gorunuyor: once olcum belirsizlikleri; kesinlik uydurma yok
    if port_hata:
        return {"durum": "UNKNOWN", "neden": "port olculemedi — kapali/STOPPED sayilmaz", "sahiplik": sahiplik, "detay": {"port": port}}
    if pid_erisim:
        return {"durum": "UNKNOWN", "neden": "pid sorgulanamiyor (erisim reddi) + port kapali — kesin olu/bayat DENEMEZ", "sahiplik": sahiplik, "detay": {"port": port}}
    if pid_kayit and svc and pid_canli is None:
        return {"durum": "UNKNOWN", "neden": "pid olculemedi — kesin olu/STOPPED sayilmaz", "sahiplik": sahiplik, "detay": {"port": port}}
    if pid_canli:
        if kayitli_yas is not None and kayitli_yas < BASLANGIC_PENCERE:
            return {"durum": "STARTING", "neden": "pid canli, port henuz kapali, baslangic penceresi icinde", "sahiplik": sahiplik, "detay": {"yas": round(kayitli_yas, 1)}}
        neden = "baslangic bilinmiyor" if kayitli_yas is None else "pencere asimi; servis vermiyor, takili olabilir"
        return {"durum": "PROCESS_RUNNING", "neden": "pid canli ama port kapali (%s)" % neden, "sahiplik": sahiplik, "detay": {"port": port}}
    if pid_kayit and not svc:
        return {"durum": "UNKNOWN", "neden": "svc import yok — kayitli pid HIC olculmedi, kesin STOPPED uydurulmaz", "sahiplik": sahiplik, "detay": {"port": port}}
    if pid_kayit:
        return {"durum": "STOPPED", "neden": "kayitli pid olu/yok, port kapali", "sahiplik": sahiplik, "detay": {"port": port}}
    return {"durum": "STOPPED", "neden": "kayit yok, port kapali", "sahiplik": sahiplik, "detay": {"port": port}}


def _pid_kaydi(ad, profil, kayitlar):
    """D-203 anahtari ve eski API adi ayni servisi belirtir; celiskide kayit secme."""
    anahtar = profil.get("pid_adi", ad)
    kayit = kayitlar.get(anahtar, kayitlar.get(ad))
    if ad in kayitlar and kayitlar[ad] != kayit:
        return None, "celiskili pid kayitlari: %s/%s" % (anahtar, ad)
    if kayit and kayit.get("port", profil["port"]) != profil["port"]:
        return None, "pid kaydi portu profille uyusmuyor"
    return kayit, None


def probe_all(dizin=None, http=None, port_test=None):
    """Tum bilinen servisler icin probe. dizin: ofis_pids.json'in dizini (None: kayitsiz probe)."""
    kayitlar, kayit_hata = {}, None
    if dizin and svc:
        try:
            kayitlar, kayit_hata = svc.pid_oku(dizin)  # B5: bozuk kayit sessizce 'yok' SAYILMAZ
        except Exception: kayitlar, kayit_hata = {}, "okunamadi"
    out = {}
    for ad, profil in PROFILLER.items():
        kayit, celiski = _pid_kaydi(ad, profil, kayitlar)
        v = probe(ad, pid_kayit=kayit, http=http, port_test=port_test)
        if kayit_hata or celiski:
            v["sahiplik"] = "kayit_bozuk: %s" % str(kayit_hata)[:60] if kayit_hata else "dogrulanamadi"
            neden = celiski or "pid kaydi okunamadi"
            if v["durum"] == "STOPPED": v.update(durum="UNKNOWN", neden=neden + ", port kapali")
            elif v["durum"] == "READY": v.update(durum="DEGRADED", neden="saglikli yanit ama " + neden)
        out[ad] = v
    return out


def _servis_testleri(tmp, t):
    import subprocess
    from unittest.mock import patch

    def http(port, yol):
        if (port, yol) == (8767, "/health"): return 200, {"ok": True, "port": 8767, "kinds": 9}, "{}"
        if (port, yol) == (8765, "/health"): return 200, {"ok": True, "journal": "j", "events": 0}, "{}"
        if (port, yol) == (8899, "/"): return 200, None, "<html>viewer</html>"
        return 404, None, ""

    def sonuc(ad="control", acik=True, dizin=tmp, yanit=http):
        r = probe_all(dizin, yanit, lambda p: acik)[ad]
        return r["durum"], r["sahiplik"].split(":")[0]

    def bekle(ad, gercek, beklenen):
        t("%s -> %s / %s" % (ad, *gercek), gercek == beklenen)

    canli = {"pid": os.getpid(), "olusturma": svc.surec_zamani(os.getpid()), "port": 8767,
             "baslangic": time.strftime("%Y-%m-%dT%H:%M:%S")}
    olu = dict(canli, pid=99999999, olusturma="x")
    svc.pid_yaz(tmp, {"kontrol": olu})
    bekle("H30 D-203 kontrol olu + 200", sonuc(), ("DEGRADED", "olu/yok"))
    svc.pid_yaz(tmp, {"kontrol": canli})
    bekle("H31 kontrol canli + 200", sonuc(), ("READY", "canli"))
    with patch.object(svc, "surec_zamani", return_value=svc.ERISIM):
        bekle("H32 kontrol erisim reddi + 200", sonuc(), ("DEGRADED", "erisim_reddi"))
    with patch.object(svc, "surec_zamani", side_effect=RuntimeError("olcum")):
        bekle("H33 kontrol olcum hatasi + 200", sonuc(), ("DEGRADED", "dogrulanamadi"))
        bekle("H34 kontrol olcum hatasi + kapali", sonuc(acik=False), ("UNKNOWN", "dogrulanamadi"))
    bekle("H35 PID dosyasi yok", sonuc(dizin=os.path.join(tmp, "yok")), ("READY", "kayitsiz"))
    with open(os.path.join(tmp, "ofis_pids.json"), "w", encoding="utf-8") as f: f.write("{bozuk")
    bekle("H36 bozuk PID dosyasi", sonuc(), ("DEGRADED", "kayit_bozuk"))
    svc.pid_yaz(tmp, {"kontrol": olu, "control": canli, "bridge": dict(canli, port=8765)})
    bekle("H37 celiskili anahtarlar + 200", sonuc(), ("DEGRADED", "dogrulanamadi"))
    bekle("H38 celiskili anahtarlar + kapali", sonuc(acik=False), ("UNKNOWN", "dogrulanamadi"))
    bekle("H39 celiski bridge'i etkilemez", sonuc("bridge"), ("READY", "canli"))
    svc.pid_yaz(tmp, {"viewer": dict(olu, port=8899), "control": olu})
    bekle("H40 viewer olu + 200", sonuc("viewer"), ("DEGRADED", "olu/yok"))
    bekle("H41 eski control anahtari", sonuc(), ("DEGRADED", "olu/yok"))
    svc.pid_yaz(tmp, {"kontrol": canli, "control": canli})
    bekle("H42 ayni kayit iki isimle", sonuc(), ("READY", "canli"))
    bekle("H43 probe_all(None) bilerek kayitsiz", sonuc(dizin=None), ("READY", "kayitsiz"))
    svc.pid_yaz(tmp, {"kontrol": dict(canli, port=8765)})
    bekle("H44 kayit portu uyusmuyor", sonuc(), ("DEGRADED", "dogrulanamadi"))
    svc.pid_yaz(tmp, {"kontrol": canli})
    yanlis = lambda p, y: (200, {"ok": True, "port": 8765, "kinds": 9}, "{}")
    bekle("H45 kontrol health portu uyusmuyor", sonuc(yanit=yanlis), ("DEGRADED", "canli"))
    t("H46 D-203 servis portlari ve dis API", {ad: port for ad, port, *_ in svc.SERVISLER} ==
      {"bridge": 8765, "viewer": 8899, "kontrol": 8767} and set(probe_all(tmp, http, lambda p: True)) == {"bridge", "viewer", "control"})

    env = dict(os.environ, LOCALAPPDATA=tmp, PYTHONIOENCODING="utf-8")
    env.pop("AGENT_OS_STATE_DIR", None)
    with patch.dict(os.environ, env, clear=True):
        svc.pid_yaz(svc.durum_dizini(), {"kontrol": olu, "bridge": dict(olu, port=8765)})

    def cli():
        return json.loads(subprocess.check_output([sys.executable, __file__], env=env, timeout=45))

    varsayilan = cli()
    t("H47 CLI varsayilan D-203 dizini", all(varsayilan[k]["sahiplik"] == "olu/yok" for k in ("control", "bridge")))
    env["AGENT_OS_STATE_DIR"] = tmp
    t("H48 CLI acik dizin onceligi", cli()["control"]["sahiplik"] == "canli")
    svc.pid_yaz(tmp, {"kontrol": dict(canli, baslangic=123)})
    bekle("H49 gecersiz baslangic yas kaniti degil", sonuc(acik=False), ("PROCESS_RUNNING", "canli"))
    eski = {"pid": canli["pid"], "olusturma": canli["olusturma"]}
    svc.pid_yaz(tmp, {"kontrol": eski})
    bekle("H50 D-203 portsuz eski kayit", sonuc(), ("READY", "canli"))
    svc.pid_yaz(tmp, {"kontrol": dict(eski, olusturma="farkli")})
    bekle("H51 PID canli ama olusturma zamani farkli", sonuc(), ("DEGRADED", "olu/yok"))
    bekle("H52 dolu dosyada viewer kaydi yok", sonuc("viewer"), ("READY", "kayitsiz"))


def _http_testleri(t):
    import http.client, socketserver, threading
    from unittest.mock import patch

    bas = b"HTTP/1.1 200 OK\r\nContent-Length: "
    chunk = b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n"
    saglik = b'{"ok":true,"events":1,"journal":"j"}'
    def tam(b):
        return bas + str(len(b)).encode() + b"\r\n\r\n" + b

    yanit = {
        "/bozuk": b"not http\r\n\r\n",
        "/yarim": bas + b"99\r\n\r\n" + saglik,
        "/chunk": chunk + b"1\r\nx\r\nzzz\r\n",
        "/kesik": b"",
        "/saglik": tam(saglik),
        "/viewer": chunk + b"2\r\nok\r\n0\r\n\r\n",
        "/ayrac": chunk + b"2\r\nokXX0\r\n\r\n",
        "/buyuk": tam(b"x" * 8193),
        "/sinir": tam(b"x" * 8192),
    }
    kapandi = threading.Event()
    istekler = []
    class Sunucu(socketserver.StreamRequestHandler):
        def handle(self):
            self.connection.settimeout(2)
            satir = self.rfile.readline()
            if not satir: return  # port_acik
            yol = satir.split()[1].decode()
            while self.rfile.readline() not in (b"\r\n", b""): pass
            istekler.append(yol)
            try:
                if yol in ("/govde", "/baslik"):
                    self.wfile.write(bas + (b"16\r\n\r\n" if yol == "/govde" else b"16\r\nX-Test: "))
                    for _ in range(16):
                        self.wfile.write(b"x")
                        time.sleep(0.05)
                    if yol == "/baslik": self.wfile.write(b"\r\n\r\n" + b"x" * 16)
                elif yol == "/kapat":
                    self.wfile.write(bas + b"4096\r\n\r\n" + b"x" * 2048)
                    if not self.rfile.read(1): kapandi.set()
                elif yol == "/ortak":
                    time.sleep(0.13)
                    self.wfile.write(bas + b"2\r\n\r\n")
                    time.sleep(0.13)
                    self.wfile.write(b"ok")
                else:
                    self.wfile.write(yanit[yol])
            except ConnectionError:
                if yol == "/kapat": kapandi.set()

    with socketserver.TCPServer((HOST, 0), Sunucu) as srv:
        port = srv.server_address[1]
        yanit["/control"] = tam(json.dumps({"ok": True, "port": port, "kinds": 1}).encode())
        def profil(ad, yol):
            return dict(PROFILLER[ad], port=port, yol=yol)

        def dene(ad, yol, beklenen, servis="viewer"):
            try:
                durum = probe(servis, profil=profil(servis, yol))["durum"]
            except http.client.HTTPException as e:
                durum = type(e).__name__
            t(ad + " -> " + durum, yol in istekler and durum == beklenen)

        def sure_testi(ad, yol):
            ilk = time.monotonic()
            sonuc = _http(port, yol, timeout=0.2)
            sure = time.monotonic() - ilk
            t("%s %s 200ms -> %.1fms kod=%s" % (ad, yol, sure * 1000, sonuc[0]),
              yol in istekler and sonuc == (None, None, "") and 0.14 <= sure < 0.45)

        sunucu = threading.Thread(target=srv.serve_forever, args=(0.01,))
        sunucu.start()
        try:
            dene("H53 gecersiz HTTP status", "/bozuk", "UNHEALTHY")
            dene("H54 eksik Content-Length, gecerli JSON", "/yarim", "UNHEALTHY", "bridge")
            dene("H55 bozuk chunk boyutu", "/chunk", "UNHEALTHY")
            sure_testi("H56", "/govde")
            sure_testi("H57", "/baslik")
            yollar = {"bridge": "/bozuk", "control": "/control", "viewer": "/viewer"}
            with patch.dict(PROFILLER, {k: profil(k, v) for k, v in yollar.items()}):
                try:
                    durumlar = {k: v["durum"] for k, v in probe_all().items()}
                except http.client.HTTPException as e:
                    durumlar = type(e).__name__
            t("H58 probe_all hata izolasyonu " + str(durumlar),
              durumlar == {"bridge": "UNHEALTHY", "control": "READY", "viewer": "READY"})
            once = set(threading.enumerate())
            sonuc = _http(port, "/kapat", timeout=0.2)
            t("H59 timeout: kismi govde yok, sunucu EOF/reset, yeni thread yok",
              kapandi.wait(1) and sonuc == (None, None, "") and set(threading.enumerate()) <= once)
            dene("H60 gecerli HTTP 200", "/saglik", "READY", "bridge")
            dene("H61 yanitsiz baglanti kesildi", "/kesik", "UNHEALTHY")
            dene("H62 chunk veri sonu CRLF degil", "/ayrac", "UNHEALTHY")
            dene("H63 8192 bayt ustu eksik kanit", "/buyuk", "UNHEALTHY")
            sure_testi("H64 ortak baslik+govde butcesi", "/ortak")
            t("H65 tam 8192 bayt kabul", _http(port, "/sinir") == (200, None, "x" * 8192))
        finally:
            srv.shutdown()
            sunucu.join()


def _alan_testleri(t):
    def yanit(ad, obj, profil=None):
        return probe(ad, profil=profil, http=lambda p, y: (200, obj, "HAM_TEST_VERISI"),
                     port_test=lambda p: True)

    bridge = {"ok": True, "journal": "j", "events": 0}
    control = {"ok": True, "port": 8767, "kinds": 1}
    t("H66 bos gunluk gecerli", yanit("bridge", bridge)["durum"] == "READY")
    t("H67 bos journal adi", yanit("bridge", dict(bridge, journal="  "))["durum"] == "DEGRADED")
    t("H68 negatif events", yanit("bridge", dict(bridge, events=-1))["durum"] == "DEGRADED")
    t("H69 tek komut turu gecerli", yanit("control", control)["durum"] == "READY")
    for no, kinds in enumerate((0, -1, True), 70):
        t("H%d gecersiz kinds %r" % (no, kinds),
          yanit("control", dict(control, kinds=kinds))["durum"] == "DEGRADED")
    profil = dict(PROFILLER["control"], port=65536)
    t("H73 profil ile eslesen gecersiz port",
      yanit("control", dict(control, port=65536), profil)["durum"] == "DEGRADED")
    bozuk = yanit("bridge", {})
    t("H74 teshiste ham govde yok", bozuk["durum"] == "DEGRADED" and
      "HAM_TEST_VERISI" not in json.dumps(bozuk) and "govde" not in bozuk["detay"])


def self_test():
    import shutil, tempfile, threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from unittest.mock import patch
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
        t("H6 STARTING: canli pid + kapali port + pencere ici", bool(svc) and r6["durum"] == "STARTING")
        eski = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(time.time() - 3600))
        kayit_eski = dict(kayit_canli, baslangic=eski)
        r7 = probe("bridge", pid_kayit=kayit_eski, http=bozuk, port_test=kapali)
        t("H7 PROCESS_RUNNING: canli pid + pencere ASIMI + port kapali (takili)", bool(svc) and r7["durum"] == "PROCESS_RUNNING")
        olu = {"pid": 99999999, "olusturma": "x", "port": 8765, "baslangic": "-"}
        r8 = probe("bridge", pid_kayit=olu, http=bozuk, port_test=kapali)
        t("H8 STOPPED: kayitli pid olu + port kapali", r8["durum"] == "STOPPED" and r8["sahiplik"] == "olu/yok")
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
        profil = {"port": prt, "shema": {"ok": bool, "journal": str, "events": int}, "yol": "/health"}
        r11 = probe("bridge", profil=profil)
        t("H11 gercek HTTP probe: READY uctan uca", r11["durum"] == "READY")
        srv.shutdown(); srv.server_close(); time.sleep(0.3)
        r12 = probe("bridge", profil=profil)
        t("H12 sunucu kapandiktan sonra: READY degil — bayat kanit uretilmez", r12["durum"] in ("UNHEALTHY", "STOPPED"))
        # --- delta-2 adversarial negatif testler (B1/B2/B6/B8 + sahiplik ayrimi)
        r14 = probe("bridge", http=lambda pp, yy: (200, [1, 2], "[]"), port_test=acik)
        t("H14 B1: JSON-obje-olmayan 200 -> DEGRADED, probe COKMEZ", r14["durum"] == "DEGRADED" and "obje degil" in r14["neden"])
        r15 = probe("viewer", http=lambda pp, yy: (200, None, ""), port_test=acik)
        t("H15 B2: viewer bos-govde 200 -> READY DEGIL", r15["durum"] == "DEGRADED")
        r16 = probe("bridge", http=saglikli, port_test=acik)
        t("H16 sahiplik ayri kanit: READY yaninda sahiplik alani var (readiness != sahiplik)", r16["durum"] == "READY" and "sahiplik" in r16)
        class HRedir(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(302); self.send_header("Location", "http://169.254.169.254/meta"); self.end_headers()
            def log_message(self, *a): pass
        srv2 = ThreadingHTTPServer(("127.0.0.1", 0), HRedir); threading.Thread(target=srv2.serve_forever, daemon=True).start()
        kod_r, _, _2 = _http(srv2.server_address[1], "/health")
        srv2.shutdown(); srv2.server_close()
        t("H17 B6: redirect TAKIP EDILMEZ (dis adrese sizma yok; kod 302 ya da hata, asla hedef)", kod_r in (302, None))
        import socketserver
        class HTrickle(BaseHTTPRequestHandler):
            def do_GET(self):  # her parca arasi bekleme — toplam deadline olmazsa probe uzun sure takilir
                self.send_response(200); self.send_header("Content-Length", "8000"); self.end_headers()
                for _ in range(4):
                    try: self.wfile.write(b"x" * 100); self.wfile.flush(); time.sleep(1.2)
                    except OSError: break
            def log_message(self, *a): pass
        srv3 = ThreadingHTTPServer(("127.0.0.1", 0), HTrickle); threading.Thread(target=srv3.serve_forever, daemon=True).start()
        t0 = time.time(); _http(srv3.server_address[1], "/", timeout=2.0); gecen = time.time() - t0
        srv3.shutdown(); srv3.server_close()
        t("H18 B8: trickle sunucusunda toplam sure sinirli (<%gs, olculen %.1f)" % (6.0, gecen), gecen < 6.0)
        r19 = probe("bridge", http=lambda pp, yy: (200, {"ok": True, "journal": None, "events": 3}, "{}"), port_test=acik)
        t("H19 tip-dogrulama: journal null -> READY DEGIL (anahtar varligi yetmez)", r19["durum"] == "DEGRADED")
        r20 = probe("bridge", http=lambda pp, yy: (200, {"ok": True, "journal": "j", "events": "3"}, "{}"), port_test=acik)
        t("H20 tip-dogrulama: events string -> DEGRADED; dogru tipler READY kalir (H1/H11)", r20["durum"] == "DEGRADED" and r1["durum"] == "READY" and r11["durum"] == "READY")
        olu2 = {"pid": 99999998, "olusturma": "x", "port": 8765, "baslangic": "-"}
        r21a = probe("bridge", pid_kayit=olu2, http=bozuk, port_test=kapali)
        tum_durumlar = [r1, r3, r5, r6, r8, r21a] if svc else [r1, r3, r5, r8]
        t("H21 sozlesme tutarliligi: tum durum dallarinda sahiplik+durum+neden+detay anahtarlari var", all(all(k in r for k in ("durum", "neden", "sahiplik", "detay")) for r in tum_durumlar))
        g2 = globals(); svc0 = g2["svc"]; g2["svc"] = None
        try: r22 = probe("bridge", pid_kayit=olu2, http=bozuk, port_test=kapali)
        finally: g2["svc"] = svc0
        t("H22 svc=None + kayit + kapali port: hic olculmemis pid STOPPED degil UNKNOWN", r22["durum"] == "UNKNOWN" and "olculmedi" in r22["neden"])
        if svc:
            gz = svc.surec_zamani
            try:
                svc.surec_zamani = lambda pid: svc.ERISIM
                r23 = probe("bridge", pid_kayit={"pid": 1234, "olusturma": "x", "port": 8765, "baslangic": "-"}, http=saglikli, port_test=acik)
            finally: svc.surec_zamani = gz
            t("H23 erisim_reddi + saglikli yanit: sahiplik dogrulanamadi -> READY DEGIL DEGRADED", r23["durum"] == "DEGRADED" and "sahiplik" in r23["neden"])
        r24 = probe("bridge", pid_kayit={"bozuk": True}, http=bozuk, port_test=kapali)
        t("H24 bozuk pid kaydi probe'u cokertmez", r24["durum"] in ("STOPPED", "UNKNOWN", "PROCESS_RUNNING"))
        r25 = probe("bridge", http=bozuk, port_test=lambda p: 1 / 0)
        t("H25 port_test istisnasi probe'u cokertmez", r25["durum"] in ("STOPPED", "UNKNOWN"))
        r26 = probe("bridge", pid_kayit=olu2, http=bozuk, port_test=lambda p: 1 / 0)
        t("H26 port olcum hatasi kapali KANITI degil: UNKNOWN, STOPPED/READY uydurulmaz", r26["durum"] == "UNKNOWN" and "port olculemedi" in r26["neden"])
        if svc:
            with patch.object(svc, "canli", side_effect=RuntimeError("simule pid olcum hatasi")):
                r27 = probe("bridge", pid_kayit=kayit_canli, http=bozuk, port_test=kapali)
            t("H27 pid olcum hatasi STOPPED degil UNKNOWN; sahiplik dogrulanamadi", r27["durum"] == "UNKNOWN" and r27["sahiplik"] == "dogrulanamadi")
            with patch.object(svc, "surec_zamani", side_effect=RuntimeError("simule surec zamani hatasi")):
                r28 = probe("bridge", pid_kayit=kayit_canli, http=bozuk, port_test=kapali)
                v28 = probe("viewer", pid_kayit=dict(kayit_canli, port=8899), http=saglikli, port_test=acik)
            t("H28 surec_zamani istisnasi: kapali port UNKNOWN, viewer 200 DEGRADED",
              r28["durum"] == "UNKNOWN" and v28["durum"] == "DEGRADED"
              and r28["sahiplik"] == v28["sahiplik"] == "dogrulanamadi")
            with patch.object(svc, "pid_oku", side_effect=RuntimeError("simule kayit okuma hatasi")):
                kapali29 = probe_all(tmp, saglikli, kapali)["bridge"]
                acik29 = probe_all(tmp, saglikli, acik)["bridge"]
            t("H29 pid_oku istisnasi: kayit yok sayilmaz", kapali29["durum"] == "UNKNOWN"
              and acik29["durum"] == "DEGRADED" and all(r["sahiplik"].startswith("kayit_bozuk:") for r in (kapali29, acik29)))
        if svc: _servis_testleri(tmp, t)
        _http_testleri(t)
        _alan_testleri(t)
        tum = probe_all()
        t("H13 probe_all hicbir servis yokken cokmez", set(tum) == set(PROFILLER) and all(v["durum"] in ("STOPPED", "UNKNOWN", "UNHEALTHY", "READY") for v in tum.values()))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok = sum(1 for _, x in res if x)
    print("SELFTEST %s (%d/%d)" % ("PASS" if ok == len(res) else "FAIL", ok, len(res)))
    return 0 if ok == len(res) else 1


if __name__ == "__main__":
    if "--self-test" in sys.argv: sys.exit(self_test())
    dizin = os.environ.get("AGENT_OS_STATE_DIR") or (svc.durum_dizini() if svc else None)
    out = probe_all(dizin=dizin)
    print(json.dumps(out, ensure_ascii=False, indent=1))
