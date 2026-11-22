#!/usr/bin/env python3
"""D-145 OFIS servis yoneticisi (stdlib-only). scripts/ofis_ac.ps1 ve scripts/ofis_kapat.ps1 cagirir.

  --baslat  kapali portlarin servislerini GIZLI (penceresiz) baslatir; cikti repo DISI log dosyasina gider;
            PID + surec olusturma zamani PID dosyasina yazilir. Portu acik servis yeniden baslatilmaz.
  --kapat   YALNIZ PID dosyasindaki ve olusturma zamani eslesen surecleri sonlandirir (PID yeniden kullanimi korumasi).
  --durum   port + PID durumunu yazar.
Durum dizini: %LOCALAPPDATA%\\agent_os (token ile ayni yer); loglar: <durum>\\logs\\<servis>.log
"""
import argparse, json, os, shutil, signal, socket, stat, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "127.0.0.1"
# (ad, port, argv (python'a verilir), calisma dizini (ROOT'a gore))
SERVISLER = [("bridge", 8765, ["tools/office_bridge.py", "--serve"], ""),
             ("viewer", 8899, ["serve.py"], "office3d"),
             ("kontrol", 8767, ["tools/office_control.py", "--serve"], "")]
LOG_MAX = 1024 * 1024
WIN = os.name == "nt"


def durum_dizini():
    return os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "agent_os")


def port_acik(port, timeout=0.5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM); s.settimeout(timeout)
    try:
        s.connect((HOST, port)); return True
    except OSError:
        return False
    finally:
        s.close()


def surec_zamani(pid):
    """Calisan surecin olusturma zamani (karsilastirma icin opak deger); surec yoksa/bitmisse None."""
    if not isinstance(pid, int) or pid <= 0: return None
    if WIN:
        import ctypes
        from ctypes import wintypes
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.OpenProcess.restype = wintypes.HANDLE
        k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        k.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
        k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
        k.CloseHandle.argtypes = [wintypes.HANDLE]
        h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h: return None
        try:
            code = wintypes.DWORD()
            if not k.GetExitCodeProcess(h, ctypes.byref(code)) or code.value != 259: return None  # STILL_ACTIVE
            c, e, kt, u = (wintypes.FILETIME() for _ in range(4))
            if not k.GetProcessTimes(h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(kt), ctypes.byref(u)): return None
            return "ft:%d" % ((c.dwHighDateTime << 32) | c.dwLowDateTime)
        finally:
            k.CloseHandle(h)
    try:
        with open("/proc/%d/stat" % pid, "rb") as f: raw = f.read().decode("ascii", "replace")
        alan = raw[raw.rindex(")") + 2:].split()
        return None if alan[0] == "Z" else "st:" + alan[19]
    except (OSError, ValueError, IndexError):
        pass
    try:  # /proc yoksa (macOS)
        p = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10)
        v = p.stdout.decode("ascii", "replace").strip()
        return ("ps:" + v) if p.returncode == 0 and v else None
    except (OSError, subprocess.SubprocessError):
        return None


def pid_oku(dizin):
    """(kayitlar, hata). Dosya yoksa ({}, None); bozuksa ({}, mesaj)."""
    yol = os.path.join(dizin, "ofis_pids.json")
    if not os.path.exists(yol): return {}, None
    try:
        with open(yol, "r", encoding="utf-8") as f: d = json.load(f)
        k = d["servisler"]
        if not isinstance(k, dict): raise ValueError("servisler nesne degil")
        for ad, v in k.items():
            if not (isinstance(v, dict) and isinstance(v.get("pid"), int) and isinstance(v.get("olusturma"), str)):
                raise ValueError("gecersiz kayit: %s" % ad)
        return k, None
    except (OSError, ValueError, KeyError, TypeError) as e:
        return {}, "PID dosyasi okunamadi (%s)" % e


def pid_yaz(dizin, kayitlar):
    os.makedirs(dizin, exist_ok=True)
    yol = os.path.join(dizin, "ofis_pids.json"); gecici = yol + ".tmp"
    with open(gecici, "w", encoding="utf-8") as f: json.dump({"servisler": kayitlar}, f, indent=1)
    os.replace(gecici, yol)


def canli(kayit):
    z = surec_zamani(kayit.get("pid"))
    return z is not None and z == kayit.get("olusturma")


def baslat(dizin, servisler=None, out=print, py=None):
    """Yeni baslatilan servis adlarini dondurur."""
    servisler = SERVISLER if servisler is None else servisler
    kayitlar, hata = pid_oku(dizin)
    if hata: out("UYARI: %s; kayit sifirdan yazilacak." % hata)
    logdir = os.path.join(dizin, "logs"); os.makedirs(logdir, exist_ok=True)
    yeni = []
    for ad, port, argv, cwd in servisler:
        if port_acik(port):
            if ad in kayitlar and canli(kayitlar[ad]): out("%s zaten acik (%d, pid %d)" % (ad, port, kayitlar[ad]["pid"]))
            else:
                kayitlar.pop(ad, None)
                out("%s zaten acik (%d) ama PID kaydi yok: OFIS_AC'in baslatmadigi bir surec; OFIS_KAPAT onu kapatmaz." % (ad, port))
            continue
        if ad in kayitlar and canli(kayitlar[ad]):  # ust uste tiklama: onceki surec yasiyor, portu henuz acmadi
            out("%s baslatiliyor (pid %d canli, port %d henuz acilmadi); yeniden BASLATILMADI." % (ad, kayitlar[ad]["pid"], port)); continue
        log = os.path.join(logdir, ad + ".log")
        try:
            if os.path.exists(log) and os.path.getsize(log) > LOG_MAX: os.replace(log, log + ".1")
            lf = open(log, "ab")
            lf.write(("\n=== %s baslatiliyor: %s ===\n" % (ad, time.strftime("%Y-%m-%d %H:%M:%S"))).encode("utf-8")); lf.flush()
            kw = {"creationflags": 0x08000000 | 0x00000200} if WIN else {"start_new_session": True}  # CREATE_NO_WINDOW | NEW_PROCESS_GROUP
            # -u: tamponsuz cikti; servis az yazsa ya da sonlandirilsa bile satirlar log'a ulasir.
            p = subprocess.Popen([py or sys.executable, "-u"] + list(argv), cwd=os.path.join(ROOT, cwd) if cwd else ROOT,
                                 stdin=subprocess.DEVNULL, stdout=lf, stderr=subprocess.STDOUT, close_fds=True, **kw)
            lf.close()
        except OSError as e:
            out("%s BASLATILAMADI: %s" % (ad, e)); continue
        z = surec_zamani(p.pid)
        if z is None:
            out("%s BASLAMADI (hemen kapandi); log: %s" % (ad, log)); continue
        kayitlar[ad] = {"pid": p.pid, "olusturma": z, "port": port, "baslangic": time.strftime("%Y-%m-%dT%H:%M:%S")}
        yeni.append(ad)
        out("%s baslatildi (%d, pid %d, gizli; log: %s)" % (ad, port, p.pid, log))
    pid_yaz(dizin, kayitlar)
    return yeni


def kapat(dizin, out=print, bekle=5.0):
    """0 = kayitli surecler kapandi/zaten kapaliydi, 1 = hata (bozuk kayit ya da kapanmayan surec)."""
    kayitlar, hata = pid_oku(dizin)
    if hata:
        out("HATA: %s; hicbir surece DOKUNULMADI." % hata); return 1
    if not kayitlar:
        out("kapatilacak kayitli servis yok."); return 0
    kalan, kod = {}, 0
    for ad, k in kayitlar.items():
        z = surec_zamani(k["pid"])
        if z is None:
            out("%s zaten kapali (pid %d)" % (ad, k["pid"])); continue
        if z != k["olusturma"]:
            out("%s: pid %d baska bir surece ait (olusturma zamani farkli); DOKUNULMADI." % (ad, k["pid"])); continue
        try:
            os.kill(k["pid"], signal.SIGTERM)
        except OSError as e:
            out("%s kapatilamadi (pid %d): %s" % (ad, k["pid"], e)); kalan[ad] = k; kod = 1; continue
        son = time.time() + bekle
        while time.time() < son and surec_zamani(k["pid"]) == k["olusturma"]:
            if not WIN:
                try: os.waitpid(k["pid"], os.WNOHANG)
                except OSError: pass
            time.sleep(0.1)
        if surec_zamani(k["pid"]) == k["olusturma"]:
            out("%s %.0f sn icinde kapanmadi (pid %d)" % (ad, bekle, k["pid"])); kalan[ad] = k; kod = 1
        else: out("%s kapatildi (pid %d)" % (ad, k["pid"]))
    pid_yaz(dizin, kalan)
    return kod


def durum(dizin, servisler=None, out=print):
    kayitlar, hata = pid_oku(dizin)
    if hata: out("UYARI: " + hata)
    for ad, port, _a, _c in (SERVISLER if servisler is None else servisler):
        k = kayitlar.get(ad)
        out("%s port %d: %s; kayit: %s" % (ad, port, "ACIK" if port_acik(port) else "kapali",
                                          ("pid %d %s" % (k["pid"], "canli" if canli(k) else "olu")) if k else "yok"))
    return 0


# ---------------------------------------------------------------- self-test
SAHTE = ("import http.server,sys;print('hazir');"  # flush YOK: log'a ulasmasi -u bayragini olcer
         "http.server.ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1])),http.server.BaseHTTPRequestHandler).serve_forever()")


def _sahte(ad, port): return (ad, port, ["-c", SAHTE, str(port)], "")


def _bos_port():
    s = socket.socket(); s.bind((HOST, 0)); p = s.getsockname()[1]; s.close(); return p


def _bekle(port, acik, sure=20.0):
    son = time.time() + sure
    while time.time() < son:
        if port_acik(port, 0.2) == acik: return True
        time.sleep(0.1)
    return False


def _rm_ro(func, path, _exc):
    os.chmod(path, stat.S_IWRITE); func(path)


def _rmtree(path):
    if sys.version_info >= (3, 12): shutil.rmtree(path, onexc=_rm_ro)
    else: shutil.rmtree(path, onerror=_rm_ro)


def self_test():
    tmp = tempfile.mkdtemp(prefix="_servis_tmp_", dir=ROOT)
    res, dizinler, yabanci = [], [], None

    def t(name, ok):
        res.append(bool(ok)); print(("[OK]   " if ok else "[FAIL] ") + name, flush=True)

    def yeni_dizin(ad):
        d = os.path.join(tmp, ad); dizinler.append(d); return d
    sus = lambda *_: None
    try:
        d = yeni_dizin("d1"); p1, p2 = _bos_port(), _bos_port()
        srv = [_sahte("a", p1), _sahte("b", p2)]
        yeni = baslat(d, srv, out=sus)
        t("S01 iki servis baslatildi, portlar acildi", yeni == ["a", "b"] and _bekle(p1, True) and _bekle(p2, True))
        k, hata = pid_oku(d)
        t("S02 PID dosyasi: 2 kayit, surecler canli, olusturma zamani kayitli", hata is None and sorted(k) == ["a", "b"] and all(canli(v) for v in k.values()))
        la = os.path.join(d, "logs", "a.log")
        t("S03 servis ciktisi (flush'siz print) surec CALISIRKEN log'a ulasti (tamponsuz)", os.path.exists(la) and b"hazir" in open(la, "rb").read())
        log = []
        t("S04 ikinci baslat: acik port yeniden baslatilmaz, PID'ler ayni", baslat(d, srv, out=log.append) == [] and pid_oku(d)[0] == k
          and sum("zaten acik" in l for l in log) == 2)
        p3 = _bos_port()
        yabanci = subprocess.Popen([sys.executable, "-c", SAHTE, str(p3)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        _bekle(p3, True)
        log = []
        t("S05 baslat: portu acik ama PID kaydi olmayan surec 'kayit yok' diye bildirilir, kayda girmez",
          baslat(d, srv + [_sahte("c", p3)], out=log.append) == [] and "c" not in pid_oku(d)[0] and any("PID kaydi yok" in l for l in log))
        t("S06 kapat: kayitli iki servis kapandi (exit 0), portlar kapali, kayit bos", kapat(d, out=sus) == 0 and _bekle(p1, False) and _bekle(p2, False)
          and pid_oku(d) == ({}, None))
        t("S07 kapat: kayitta olmayan yabanci surece DOKUNULMADI", yabanci.poll() is None and port_acik(p3))
        d2 = yeni_dizin("d2"); log = []
        pid_yaz(d2, {"x": {"pid": yabanci.pid, "olusturma": "sahte-zaman", "port": p3, "baslangic": "-"}})
        t("S08 PID yeniden kullanimi (olusturma zamani farkli): surec OLDURULMEZ", kapat(d2, out=log.append) == 0 and yabanci.poll() is None
          and any("DOKUNULMADI" in l for l in log))
        d3 = yeni_dizin("d3"); os.makedirs(d3)
        with open(os.path.join(d3, "ofis_pids.json"), "w") as f: f.write("{bozuk")
        log = []
        t("S09 bozuk PID dosyasi: kapat exit 1, hicbir surece dokunulmaz", kapat(d3, out=log.append) == 1 and yabanci.poll() is None
          and any("DOKUNULMADI" in l for l in log))
        d4 = yeni_dizin("d4"); olu = subprocess.Popen([sys.executable, "-c", "pass"]); olu.wait()
        pid_yaz(d4, {"y": {"pid": olu.pid, "olusturma": "st:1", "port": 1, "baslangic": "-"}})
        t("S10 kayittaki surec zaten bitmis: kapat exit 0, kayit temizlenir", kapat(d4, out=sus) == 0 and pid_oku(d4) == ({}, None))
        d5 = yeni_dizin("d5"); p5 = _bos_port()
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--baslat", "--state-dir", d5, "--test-port", str(p5)],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        cikti = r.stdout.decode("utf-8", "replace")
        t("S11 baslatan surec CIKTIKTAN sonra servis yasiyor (ayrik, gizli surec); YENI= satiri var",
          r.returncode == 0 and "YENI=test" in cikti and _bekle(p5, True) and canli(pid_oku(d5)[0].get("test", {})))
        t("S12 ayri surecten baslatilan servis kapat ile kapanir", kapat(d5, out=sus) == 0 and _bekle(p5, False))
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--durum", "--state-dir", tempfile.gettempdir()],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        t("S13 repo disi --state-dir reddedilir (exit 2)", r.returncode == 2)
        t("S14 gercek servis tablosu: 3 servis, portlar 8765/8899/8767, betikler mevcut",
          [s[1] for s in SERVISLER] == [8765, 8899, 8767] and all(os.path.isfile(os.path.join(ROOT, s[3], s[2][0])) for s in SERVISLER))
        d6 = yeni_dizin("d6"); p6 = _bos_port(); log = []
        kayit = {"pid": yabanci.pid, "olusturma": surec_zamani(yabanci.pid), "port": p6, "baslangic": "-"}
        pid_yaz(d6, {"z": dict(kayit)})
        t("S17 ust uste tiklama: kayitli surec canli ama portu henuz kapali -> ikinci surec BASLATILMAZ, kayit degismez",
          baslat(d6, [_sahte("z", p6)], out=log.append) == [] and pid_oku(d6)[0] == {"z": kayit} and not port_acik(p6)
          and any("yeniden BASLATILMADI" in l for l in log))
        pid_yaz(d6, {})
        t("S15 surec_zamani: kendi surecimiz canli, gecersiz pid None", surec_zamani(os.getpid()) is not None and surec_zamani(-1) is None)
    except Exception as e:
        t("self-test istisnasi: %r" % (e,), False)
    finally:
        for d in dizinler:
            try: kapat(d, out=sus)
            except Exception: pass
        if yabanci is not None:
            yabanci.kill(); yabanci.wait()
        time.sleep(0.3)
        _rmtree(tmp)
    t("S16 gecici dizin silindi", not os.path.exists(tmp))
    ok = all(res)
    print("SELFTEST %s (%d/%d)" % ("PASS" if ok else "FAIL", sum(res), len(res)))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="OFIS servis yoneticisi")
    g = ap.add_mutually_exclusive_group(required=True)
    for a in ("--baslat", "--kapat", "--durum", "--self-test"): g.add_argument(a, action="store_true")
    ap.add_argument("--state-dir", default=""); ap.add_argument("--test-port", type=int, default=0)
    a = ap.parse_args(argv)
    if a.self_test: return self_test()
    dizin, servisler = durum_dizini(), None
    if a.state_dir or a.test_port:  # yalniz test: durum dizini repo ICINDE olmali
        dizin = os.path.realpath(a.state_dir or "")
        icerde = os.path.normcase(dizin).startswith(os.path.normcase(os.path.realpath(ROOT)) + os.sep)
        if not a.state_dir or not icerde or (a.baslat and not a.test_port):
            print("RED: --state-dir/--test-port yalniz test icindir; dizin repo icinde olmali"); return 2
        servisler = [_sahte("test", a.test_port)] if a.test_port else []
    try:
        if a.baslat:
            yeni = baslat(dizin, servisler)
            print("YENI=" + ",".join(yeni)); return 0
        if a.kapat: return kapat(dizin)
        return durum(dizin, servisler)
    except Exception as e:  # servis yoneticisi hatasi ofis betigini cokertmez
        print("HATA: servis yoneticisi: %s" % e); return 1


if __name__ == "__main__":
    sys.exit(main())
