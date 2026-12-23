#!/usr/bin/env python3
"""D-145 OFIS servis yoneticisi (stdlib-only). scripts/ofis_ac.ps1 ve scripts/ofis_kapat.ps1 cagirir.

  --baslat  kapali portlarin servislerini GIZLI (penceresiz) baslatir; cikti repo DISI log dosyasina gider;
            PID + surec olusturma zamani PID dosyasina yazilir. Portu acik servis yeniden baslatilmaz.
  --kapat   YALNIZ PID dosyasindaki ve olusturma zamani eslesen surecleri sonlandirir (PID yeniden kullanimi korumasi).
  --durum   port + PID durumunu yazar.
  --log-pompa <dosya>  (ic kullanim) stdin'i boyut sinirli log'a yazar: dosya LOG_MAX'ta .1'e doner, toplam <= 2 x LOG_MAX.
--baslat / --kapat durum dizinindeki isletim sistemi kilidiyle SIRAYA girer (es zamanli iki OFIS_AC ayni servisi iki kez baslatamaz).
--baslat cikis: 0 tamam, 1 baslatilamayan servis var, 3 bozuk PID dosyasi .bozuk olarak saklandi, 4 kilit alinamadi (hicbir sey baslatilmadi).
Durum dizini: %LOCALAPPDATA%\\agent_os (token ile ayni yer); loglar: <durum>\\logs\\<servis>.log
"""
import argparse, json, os, re, shutil, signal, socket, stat, subprocess, sys, tempfile, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "127.0.0.1"
# (ad, port, argv (python'a verilir), calisma dizini (ROOT'a gore))
SERVISLER = [("bridge", 8765, ["tools/office_bridge.py", "--serve"], ""),
             ("viewer", 8899, ["serve.py"], "office3d"),
             ("kontrol", 8767, ["tools/office_control.py", "--serve"], "")]
LOG_MAX = 1024 * 1024
WIN = os.name == "nt"
ERISIM = "erisim-reddi"  # surec VAR ama sorgulanamiyor (Windows erisim reddi); "surec yok" (None) ile ayni DEGIL
_K32 = []


def _k32():
    if not _K32:
        import ctypes
        from ctypes import wintypes
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.OpenProcess.restype = wintypes.HANDLE
        k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        k.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
        k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
        k.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
        k.CloseHandle.argtypes = [wintypes.HANDLE]
        _K32.append(k)
    return _K32[0]


def _win_zaman(k, h):
    """Acik tanitici uzerinden: calisan surecin olusturma zamani ya da None (bitmis)."""
    import ctypes
    from ctypes import wintypes
    code = wintypes.DWORD()
    if not k.GetExitCodeProcess(h, ctypes.byref(code)) or code.value != 259: return None  # STILL_ACTIVE
    c, e, kt, u = (wintypes.FILETIME() for _ in range(4))
    if not k.GetProcessTimes(h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(kt), ctypes.byref(u)): return None
    return "ft:%d" % ((c.dwHighDateTime << 32) | c.dwLowDateTime)


def _boot_id():
    try:
        with open("/proc/sys/kernel/random/boot_id", "r") as f: return f.read().strip()
    except OSError:
        return ""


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
    """Calisan surecin olusturma zamani (opak deger); surec yoksa/bitmisse None; var ama sorgulanamiyorsa ERISIM."""
    if not isinstance(pid, int) or pid <= 0: return None
    if WIN:
        import ctypes
        k = _k32()
        h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h: return ERISIM if ctypes.get_last_error() == 5 else None  # 5 = ERROR_ACCESS_DENIED
        try: return _win_zaman(k, h)
        finally: k.CloseHandle(h)
    try:
        with open("/proc/%d/stat" % pid, "rb") as f: raw = f.read().decode("ascii", "replace")
        alan = raw[raw.rindex(")") + 2:].split()
        # starttime acilistan beri tick'tir; boot_id ile birlikte yeniden baslatmalar arasinda da benzersiz
        return None if alan[0] == "Z" else "st:%s:%s" % (alan[19], _boot_id())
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
    return z is not None and z != ERISIM and z == kayit.get("olusturma")


def pompa_canli(kayit):
    """Kayitta pompa bilgisi yoksa (eski kayit) True: bilinmeyen 'olu' diye raporlanmaz."""
    pm = kayit.get("pompa")
    return True if not isinstance(pm, dict) else canli(pm)


def sonlandir(kayit):
    """Kimlik denetimi ile sonlandirmayi AYNI surec taniticisi uzerinden yapar (PID yeniden kullanimi yarisi yok).
    'ok' | 'yok' | 'baska' | 'erisim' | 'hata: ...'"""
    pid, beklenen = kayit["pid"], kayit["olusturma"]
    if WIN:
        import ctypes
        k = _k32()
        h = k.OpenProcess(0x1000 | 0x0001, False, pid)  # QUERY_LIMITED_INFORMATION | TERMINATE
        if not h: return "erisim" if ctypes.get_last_error() == 5 else "yok"
        try:
            z = _win_zaman(k, h)
            if z is None: return "yok"
            if z != beklenen: return "baska"
            return "ok" if k.TerminateProcess(h, 1) else "hata: TerminateProcess %d" % ctypes.get_last_error()
        finally:
            k.CloseHandle(h)
    fd = None
    try:
        if hasattr(os, "pidfd_open"):
            try: fd = os.pidfd_open(pid)
            except ProcessLookupError: return "yok"
            except OSError: fd = None
        z = surec_zamani(pid)
        if z is None: return "yok"
        if z != beklenen: return "baska"
        if fd is not None: signal.pidfd_send_signal(fd, signal.SIGTERM)
        else: os.kill(pid, signal.SIGTERM)
        return "ok"
    except ProcessLookupError:
        return "yok"
    except OSError as e:
        return "hata: %s" % e
    finally:
        if fd is not None: os.close(fd)


class Kilit:
    """Durum dizininde isletim sistemi dosya kilidi; surec olurse kendiliginden birakilir (bayat kilit olmaz)."""

    def __init__(self, dizin, bekle=20.0):
        self.yol, self.bekle, self.f = os.path.join(dizin, "ofis_servis.lock"), bekle, None
        os.makedirs(dizin, exist_ok=True)

    def __enter__(self):
        son = time.time() + self.bekle
        while True:
            f = open(self.yol, "a+b")
            try:
                if WIN:
                    import msvcrt
                    f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                self.f = f; return True
            except OSError:
                f.close()
                if time.time() >= son: return False
                time.sleep(0.1)

    def __exit__(self, *_):
        if self.f is not None:
            try:
                if WIN:
                    import msvcrt
                    self.f.seek(0); msvcrt.locking(self.f.fileno(), msvcrt.LK_UNLCK, 1)
            except OSError:
                pass
            self.f.close(); self.f = None


def log_pompa(yol, limit=LOG_MAX, oku=None):
    """stdin'i `yol`a yazar; dosya `limit`i asmadan `.1`e doner -> toplam disk kullanimi <= 2 x limit.
    Acma/yazma hatasinda OLMEZ: veriyi atar, okumaya devam eder (servisin borusu kirilmaz, servis bloklanmaz)."""
    oku = oku or (lambda: os.read(0, 65536))

    def ac(mod="ab"):
        try: return open(yol, mod)
        except OSError: return None
    f = ac()
    try: boy = os.path.getsize(yol)
    except OSError: boy = 0
    while True:
        try: veri = oku()
        except OSError: break
        if not veri: break
        try:
            while veri:
                f = f or ac()
                if f is None: break  # log yazilamiyor: bu parca atilir
                if boy >= limit:
                    f.close(); f = None
                    try: os.replace(yol, yol + ".1"); f = ac()
                    except OSError: f = ac("wb")  # yedek alinamadiysa (dosya baska yerde acik) kes
                    boy = 0
                    if f is None: break
                parca = veri[:limit - boy]
                f.write(parca); f.flush(); boy += len(parca); veri = veri[len(parca):]
        except (OSError, ValueError):  # disk dolu vb.: parca atilir, dosya bir sonraki parcada yeniden acilir
            try: f.close()
            except (OSError, ValueError, AttributeError): pass
            f = None
    if f is not None:
        try: f.close()
        except OSError: pass
    return 0


def pilot_stream(env_none_check=None):
    """D-249 M2: git config --local agentos.pilot secilmis izole journal'i normal acilisa baglar.
    fail-closed ayrimi: gecersiz DEGER -> ValueError (hicbir servis baslamaz); git yok/hata/ayar yok -> None
    (pilot kapali, normal acilis). Ortamda AGENT_OS_OFFICE_STREAM varsa ayar okunmaz (mevcut davranis)."""
    if os.environ.get("AGENT_OS_OFFICE_STREAM"):
        return None
    try:
        out = subprocess.run(["git", "config", "--local", "--get", "agentos.pilot"],
                             capture_output=True, text=True, timeout=10, cwd=ROOT)
    except (OSError, subprocess.SubprocessError):
        return None  # git yoksa/calisamazsa pilot kapali — acilis engellenmez (r1 D-2)
    if out.returncode != 0:
        return None
    deger = out.stdout.strip()
    if not re.fullmatch(r"\.d209-[a-z0-9_-]+", deger):
        raise ValueError("agentos.pilot gecersiz: " + deger[:40])
    klasor = os.path.join(ROOT, deger)
    journal = os.path.join(klasor, "pilot.jsonl")
    if os.path.lexists(klasor):
        if os.path.islink(klasor) or not os.path.isdir(klasor):
            raise ValueError("agentos.pilot dizin degil ya da sembolik bag")
    else:
        os.makedirs(klasor)
    if os.path.lexists(journal):
        if os.path.islink(journal) or not os.path.isfile(journal):
            raise ValueError("pilot.jsonl dosya degil ya da sembolik bag")
    else:
        open(journal, "xb").close()  # bos journal; var olana asla dokunulmaz
    return journal


def baslat(dizin, servisler=None, out=print, py=None, rapor=None, log_max=LOG_MAX, kilit_bekle=20.0, env=None):
    """Yeni baslatilan servis adlarini dondurur. rapor (dict) verilirse: kod (cikis kodu), kayitsiz (portu acik ama kaydi olmayanlar)."""
    rapor = {} if rapor is None else rapor
    rapor.update(kod=0, kayitsiz=[])
    with Kilit(dizin, kilit_bekle) as tamam:
        if not tamam:
            out("UYARI: baska bir OFIS_AC / OFIS_KAPAT calisiyor (kilit %.0f sn icinde alinamadi); hicbir servis BASLATILMADI." % kilit_bekle)
            rapor["kod"] = 4; return []
        return _baslat(dizin, SERVISLER if servisler is None else servisler, out, py, rapor, log_max, env)


def _baslat(dizin, servisler, out, py, rapor, log_max, env=None):
    kayitlar, hata = pid_oku(dizin)
    if hata:  # bozuk dosya SILINMEZ: canli servislerin sahiplik kaniti olabilir
        yol = os.path.join(dizin, "ofis_pids.json")
        os.replace(yol, yol + ".bozuk")
        out("UYARI: %s; dosya ofis_pids.json.bozuk olarak saklandi. Onceden baslatilmis servis varsa OFIS_KAPAT onu KAPATAMAZ." % hata)
        rapor["kod"] = 3
    logdir = os.path.join(dizin, "logs"); os.makedirs(logdir, exist_ok=True)
    yeni, surecler, eski = [], {}, {}  # eski: bayat sayilan kayitlar — basarisizlikta geri yazilir (sahiplik kaybolmaz)
    # Boruya giden cikti her yerelde ayni kodlanir (ASCII disi karakter servisi cokertmez); log'lar UTF-8.
    cevre = dict(os.environ if env is None else env, PYTHONIOENCODING="utf-8")
    try:
        pilot_j = pilot_stream() if servisler is SERVISLER else None
    except ValueError as e:
        out("HATA: %s — hicbir servis BASLATILMADI (fail-closed). Duzeltin: git config --local --unset agentos.pilot" % e)
        rapor["kod"] = 1; return []
    if pilot_j:
        cevre["AGENT_OS_OFFICE_STREAM"] = pilot_j
        out("pilot journal: %s" % pilot_j)
    for ad, port, argv, cwd in servisler:
        if ad in kayitlar and surec_zamani(kayitlar[ad]["pid"]) == ERISIM:  # sorgulanamayan surec "olu" SAYILMAZ (kapat ile ayni kural)
            if port_acik(port):  # bir sey servis veriyor: temkin — cift-baslatma riski alinmaz
                out("%s: kayitli pid %d sorgulanamadi (erisim reddi); calisiyor OLABILIR, kayit KORUNDU, yeniden BASLATILMADI." % (ad, kayitlar[ad]["pid"]))
                rapor["kod"] = rapor["kod"] or 1; continue
            # D-203: port KAPALI yalniz o anda servis verilmedigini gosterir; ERISIM'de surecin canli/olu durumu BELIRSIZDIR.
            # Kayit bayat SAYILIR ama kesinlik iddiasi yoktur; cakisma/binda erken-olum kontrolu sahte basariyi engeller. KAPATMA temkini korunur (S24).
            # delta-6 sozlesmesi: kanit ONCE dayanikli yazilir (arsiv-first). Yazilamazsa FAIL-CLOSED — kayit korunur, baslatma yapilmaz;
            # boylece Popen-hatasi/erken-olum/port-yarisi/baslatici-cokmesi senaryolarinin HICBIRINDE kanit kaybolmaz (adversarial R4).
            stale = kayitlar[ad]
            try:
                with open(os.path.join(dizin, "ofis_pids_stale.jsonl"), "a", encoding="utf-8") as f:
                    f.write(json.dumps({"servis": ad, "kayit": stale, "neden": "erisim_reddi+port_kapali"}) + chr(10)); f.flush(); os.fsync(f.fileno())  # dayanikli iddiasi fsync ister (OS cokmesi)
            except OSError as e:
                out("%s: bayat kayit arsivlenemedi (%s) — kanit kaybini onlemek icin FAIL-CLOSED: kayit KORUNDU, servis BASLATILMADI." % (ad, e.__class__.__name__))
                rapor["kod"] = rapor["kod"] or 1; continue
            eski[ad] = kayitlar[ad]  # pop YOK: basarisizlikta sahiplik kaybolmaz; basarili baslatmada yeni kayit uzerine yazar (D-203 delta-7)
            out("%s: kayitli pid %d sorgulanamadi ama port %d KAPALI — kayit bayat sayildi (sorgulanamadigi icin durumu belirsizdi), arsivlendi, servis baslatiliyor." % (ad, stale["pid"], port))
        if port_acik(port):
            if ad in kayitlar and canli(kayitlar[ad]):
                out("%s zaten acik (%d, pid %d)" % (ad, port, kayitlar[ad]["pid"]))
                if not pompa_canli(kayitlar[ad]):
                    out("UYARI: %s log pompasi CALISMIYOR; servis ciktisi yazilamaz ve servis yanit vermeyebilir. OFIS_KAPAT, sonra OFIS_AC." % ad)
                    rapor["kod"] = rapor["kod"] or 1
            elif ad in eski:  # port baslatma sirasinda acti: sorgulanamayan eski surec de sahip olabilir — kayitsiz SAYMA
                out("%s: port %d baslatma sirasinda ACTI; kayitli pid %d sorgulanamadigi icin sahiplik BELIRSIZ — kayit KORUNDU, yeni servis BASLATILMADI." % (ad, port, eski[ad]["pid"]))
                rapor["kod"] = rapor["kod"] or 1
            else:
                kayitlar.pop(ad, None); rapor["kayitsiz"].append(ad)
                out("%s zaten acik (%d) ama PID kaydi yok: OFIS_AC'in baslatmadigi bir surec; OFIS_KAPAT onu kapatmaz." % (ad, port))
            continue
        if ad in kayitlar and canli(kayitlar[ad]):  # ust uste tiklama: onceki surec yasiyor, portu henuz acmadi
            out("%s baslatiliyor (pid %d canli, port %d henuz acilmadi); yeniden BASLATILMADI." % (ad, kayitlar[ad]["pid"], port)); continue
        log = os.path.join(logdir, ad + ".log")
        try:
            kw = {"creationflags": 0x08000000 | 0x00000200} if WIN else {"start_new_session": True}  # CREATE_NO_WINDOW | NEW_PROCESS_GROUP
            # Cikti dogrudan dosyaya DEGIL boyut sinirli log pompasina gider (servis calisirken de log <= 2 x log_max).
            pompa = subprocess.Popen([sys.executable, os.path.abspath(__file__), "--log-pompa", log, "--log-max", str(log_max)],
                                     stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True, **kw)
            pompa.stdin.write(("\n=== %s baslatiliyor: %s ===\n" % (ad, time.strftime("%Y-%m-%d %H:%M:%S"))).encode("utf-8")); pompa.stdin.flush()
            # -u: tamponsuz cikti; servis az yazsa ya da sonlandirilsa bile satirlar log'a ulasir.
            p = subprocess.Popen([py or sys.executable, "-u"] + list(argv), cwd=os.path.join(ROOT, cwd) if cwd else ROOT,
                                 stdin=subprocess.DEVNULL, stdout=pompa.stdin, stderr=subprocess.STDOUT, close_fds=True, env=cevre, **kw)
            pompa.stdin.close()  # pompa, servis kapaninca (boru EOF) kendiliginden cikar
        except OSError as e:
            try: pompa.stdin.close()  # servis hic baslamadiysa pompa EOF bekler: boru kapanmazsa yetim pompa log dosyasini acik tutar (windows silme engeli — olculdu)
            except (OSError, ValueError, UnboundLocalError): pass
            out("%s BASLATILAMADI: %s" % (ad, e)); rapor["kod"] = rapor["kod"] or 1; continue
        z = surec_zamani(p.pid)
        if z is None or z == ERISIM:
            out("%s BASLAMADI (hemen kapandi); log: %s" % (ad, log)); rapor["kod"] = rapor["kod"] or 1; continue
        kayitlar[ad] = {"pid": p.pid, "olusturma": z, "port": port, "baslangic": time.strftime("%Y-%m-%dT%H:%M:%S"),
                        "pompa": {"pid": pompa.pid, "olusturma": surec_zamani(pompa.pid)}}
        yeni.append(ad); surecler[ad] = (p, log)
    if yeni: time.sleep(0.4)
    for ad in list(yeni):  # kaydi yazmadan once: surec HALA canli mi (portu baskasi kaptiysa hemen olur)
        p, log = surecler[ad]
        if p.poll() is not None or not canli(kayitlar[ad]):
            out("%s BASLAMADI (hemen kapandi; port baska surecte olabilir); log: %s" % (ad, log))
            yeni.remove(ad); kayitlar.pop(ad, None)
            if ad in eski: kayitlar[ad] = eski[ad]  # basarisizlikta belirsiz sahiplik geri yazilir — OFIS_KAPAT kaybi yok
            rapor["kod"] = rapor["kod"] or 1
        else:
            out("%s baslatildi (%d, pid %d, gizli; log: %s)" % (ad, kayitlar[ad]["port"], p.pid, log))
    pid_yaz(dizin, kayitlar)
    return yeni


def kapat(dizin, out=print, bekle=5.0, kilit_bekle=20.0):
    """0 = kayitli surecler kapandi/zaten kapaliydi, 1 = hata (bozuk kayit, kapanmayan ya da sorgulanamayan surec), 4 = kilit alinamadi."""
    with Kilit(dizin, kilit_bekle) as tamam:
        if not tamam:
            out("UYARI: baska bir OFIS_AC / OFIS_KAPAT calisiyor (kilit alinamadi); hicbir surece DOKUNULMADI."); return 4
        return _kapat(dizin, out, bekle)


def _kapat(dizin, out, bekle):
    kayitlar, hata = pid_oku(dizin)
    if hata:
        out("HATA: %s; hicbir surece DOKUNULMADI." % hata); return 1
    if not kayitlar:
        out("kapatilacak kayitli servis yok."); return 0
    kalan, kod = {}, 0
    for ad, k in kayitlar.items():
        r = ERISIM if surec_zamani(k["pid"]) == ERISIM else sonlandir(k)
        if r == "yok":
            out("%s zaten kapali (pid %d)" % (ad, k["pid"])); continue
        if r == "baska":
            out("%s: pid %d baska bir surece ait (olusturma zamani farkli); DOKUNULMADI." % (ad, k["pid"])); continue
        if r in ("erisim", ERISIM):
            out("%s: pid %d sorgulanamadi (erisim reddi); calisiyor OLABILIR, kayit KORUNDU." % (ad, k["pid"])); kalan[ad] = k; kod = 1; continue
        if r != "ok":
            out("%s kapatilamadi (pid %d): %s" % (ad, k["pid"], r)); kalan[ad] = k; kod = 1; continue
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
                                          ("pid %d %s; log pompasi %s" % (k["pid"], "canli" if canli(k) else "olu",
                                                                           "canli" if pompa_canli(k) else "OLU")) if k else "yok"))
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


def _oku(dizin, ad):
    try:
        with open(os.path.join(dizin, "logs", ad + ".log"), "rb") as f: return f.read()
    except OSError:
        return b""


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
        rp = {}
        t("S05 baslat: portu acik ama PID kaydi olmayan surec 'kayit yok' diye bildirilir, kayda girmez, rapor.kayitsiz'da",
          baslat(d, srv + [_sahte("c", p3)], out=log.append, rapor=rp) == [] and "c" not in pid_oku(d)[0] and any("PID kaydi yok" in l for l in log)
          and rp == {"kod": 0, "kayitsiz": ["c"]})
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
        rp, log = {}, []
        t("S18 bozuk PID dosyasi: baslat dosyayi .bozuk olarak SAKLAR (silmez), kod 3, uyari basar",
          baslat(d3, [], out=log.append, rapor=rp) == [] and rp["kod"] == 3 and open(os.path.join(d3, "ofis_pids.json.bozuk")).read() == "{bozuk"
          and any(".bozuk" in l for l in log))
        d4 = yeni_dizin("d4"); olu = subprocess.Popen([sys.executable, "-c", "pass"]); olu.wait()
        pid_yaz(d4, {"y": {"pid": olu.pid, "olusturma": "st:1", "port": 1, "baslangic": "-"}})
        t("S10 kayittaki surec zaten bitmis: kapat exit 0, kayit temizlenir", kapat(d4, out=sus) == 0 and pid_oku(d4) == ({}, None))
        d5 = yeni_dizin("d5"); p5 = _bos_port()
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--baslat", "--state-dir", d5, "--test-port", str(p5)],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        cikti = r.stdout.decode("utf-8", "replace")
        t("S11 baslatan surec CIKTIKTAN sonra servis yasiyor (ayrik, gizli surec); YENI= satiri var",
          r.returncode == 0 and "YENI=test" in cikti and "KAYITSIZ=\n" in cikti.replace("\r", "") and _bekle(p5, True)
          and canli(pid_oku(d5)[0].get("test", {})))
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
        # --- R1 (bagimsiz review 78ffb40): O-1 kilit, O-2 log pompasi, D-2..D-5
        d7 = yeni_dizin("d7"); p7 = _bos_port()
        cmd = [sys.executable, os.path.abspath(__file__), "--baslat", "--state-dir", d7, "--test-port", str(p7)]
        ps = [subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for _ in range(6)]
        outs = [x.communicate(timeout=120)[0].decode("utf-8", "replace") for x in ps]
        k7 = pid_oku(d7)[0]
        t("S19 6 ES ZAMANLI --baslat: tam 1 cagri servisi baslatti, kayit CANLI sureci gosteriyor, port acik",
          sum("YENI=test" in o for o in outs) == 1 and _bekle(p7, True) and list(k7) == ["test"] and canli(k7["test"]))
        t("S20 es zamanli baslatmadan sonra kapat: exit 0, port KAPALI (kayitsiz canli servis kalmadi)", kapat(d7, out=sus) == 0 and _bekle(p7, False))
        d8 = yeni_dizin("d8"); os.makedirs(d8); log = []
        with Kilit(d8, 1.0) as a1:
            r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); import ofis_servis as o; rp = {}; "
                                "print(o.baslat(%r, [], out=print, rapor=rp, kilit_bekle=0.5), rp['kod'], o.kapat(%r, out=print, kilit_bekle=0.5))"
                                % (os.path.dirname(os.path.abspath(__file__)), d8, d8)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        t("S21 kilit baska surecteyken: baslat hicbir sey baslatmaz (kod 4), kapat dokunmaz (4)", a1 and b"[] 4 4" in r.stdout)
        d9 = yeni_dizin("d9"); p9 = _bos_port(); lim = 65536
        cok = ("import http.server,sys\nfor i in range(5000): print('x'*1023)\n"
               "http.server.ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1])),http.server.BaseHTTPRequestHandler).serve_forever()")
        baslat(d9, [("cok", p9, ["-c", cok, str(p9)], "")], out=sus, log_max=lim)
        l9 = os.path.join(d9, "logs", "cok.log"); acildi = _bekle(p9, True, 60.0); time.sleep(0.5)
        t("S22 ~5 MB cikti ureten servis CALISIRKEN: log <= limit, .1 yedegi <= limit (toplam <= 2 x limit)", acildi and os.path.exists(l9 + ".1")
          and os.path.getsize(l9) <= lim and os.path.getsize(l9 + ".1") <= lim)
        kapat(d9, out=sus)
        veri = [b"a" * 100, b"b" * 250, b""]; lp = os.path.join(d9, "pompa.log")
        log_pompa(lp, 128, oku=lambda: veri.pop(0))
        t("S23 log_pompa: sinirda doner, son veriler korunur", os.path.getsize(lp) <= 128 and os.path.getsize(lp + ".1") <= 128
          and open(lp, "rb").read().endswith(b"b") and (open(lp + ".1", "rb").read() + open(lp, "rb").read()).endswith(b"b" * 94))
        d10 = yeni_dizin("d10"); log = []
        pid_yaz(d10, {"e": {"pid": yabanci.pid, "olusturma": surec_zamani(yabanci.pid), "port": p3, "baslangic": "-"}})
        gercek = globals()["surec_zamani"]
        try:
            globals()["surec_zamani"] = lambda pid: ERISIM
            kod = kapat(d10, out=log.append)
        finally:
            globals()["surec_zamani"] = gercek
        t("S24 surec sorgulanamiyor (erisim reddi): 'kapali' SAYILMAZ, kayit korunur, exit 1, surece dokunulmaz",
          kod == 1 and "e" in pid_oku(d10)[0] and yabanci.poll() is None and any("KORUNDU" in l for l in log))
        pid_yaz(d10, {})
        # --- D-203: bayat-kayit kilidi (S27 revize + S33 yeni)
        d22 = yeni_dizin("d22"); p22 = _bos_port(); log = []
        baslat(d22, [_sahte("t", p22)], out=sus)  # gercek servis portu acik tutuyor
        _bekle(p22, True, 30.0)
        kayit12 = pid_oku(d22)[0]["t"]
        pid_yaz(d22, {"t": {"pid": yabanci.pid, "olusturma": "x", "port": p22, "baslangic": "-"}})  # bozuk/bayat kayit
        try:
            globals()["surec_zamani"] = lambda pid: ERISIM if pid == yabanci.pid else gercek(pid)
            r12 = baslat(d22, [_sahte("t", p22)], out=log.append)
        finally:
            globals()["surec_zamani"] = gercek
        t("S33 ERISIM+port ACIK: temkin korunur — servis BASLATILMAZ, kayit korunur (cift-baslatma yok)",
          r12 == [] and pid_oku(d22)[0]["t"]["pid"] == yabanci.pid and any("KORUNDU" in l or "BASLATILMADI" in l for l in log))
        pid_yaz(d22, {"t": kayit12}); kapat(d22, out=sus)
        t("S25 sonlandir: olusturma zamani farkliysa 'baska' (oldurmez); bitmis surec 'yok'",
          sonlandir({"pid": yabanci.pid, "olusturma": "sahte"}) == "baska" and yabanci.poll() is None
          and sonlandir({"pid": olu.pid, "olusturma": "sahte"}) == "yok")
        t("S26 olusturma zamani yeniden baslatmaya dayanikli (Linux: boot_id eki; Windows: mutlak FILETIME)",
          WIN or surec_zamani(os.getpid()).count(":") == 2 and (not _boot_id() or surec_zamani(os.getpid()).endswith(_boot_id())))
        pid_yaz(d10, {"e": {"pid": yabanci.pid, "olusturma": surec_zamani(yabanci.pid), "port": p3, "baslangic": "-"}}); log, rp = [], {}
        try:
            gz = gercek  # secici patch: YALNIZ yabanci pid sorgulanamaz (global patch yeni servisin canlilik kontrolunu zehirler — olculdu)
            globals()["surec_zamani"] = lambda pid: ERISIM if pid == yabanci.pid else gz(pid)
            y27 = baslat(d10, [_sahte("e", p3)], out=log.append, rapor=rp)
        finally:
            globals()["surec_zamani"] = gercek
        t("S27 baslat: ERISIM+port ACIK (yabanci p3'u tutuyor) -> temkin: kayit SILINMEZ, yeniden baslatilmaz, kod 1",
          y27 == [] and rp.get("kod") == 1 and "e" in pid_oku(d10)[0] and any("KORUNDU" in l for l in log))
        pid_yaz(d10, {})
        p34 = _bos_port(); log = []
        pid_yaz(d10, {"e": {"pid": yabanci.pid, "olusturma": "x", "port": p34, "baslangic": "-"}})
        try:
            gz2 = gercek
            globals()["surec_zamani"] = lambda pid: ERISIM if pid == yabanci.pid else gz2(pid)
            y34 = baslat(d10, [_sahte("e", p34)], out=log.append)
        finally:
            globals()["surec_zamani"] = gercek
        t("S34 (D-203) ERISIM+port KAPALI: bayat kayit arsivlenir, servis BASLATILIR, stale jsonl yazilir (WUDFHost senaryosu)",
          y34 == ["e"] and "e" in pid_oku(d10)[0] and any("bayat sayildi" in l for l in log)
          and os.path.exists(os.path.join(d10, "ofis_pids_stale.jsonl")))
        kapat(d10, out=sus)
        pid_yaz(d10, {})
        # --- S35 (adversarial R2): arsiv yazimi OSError ile basarisizsa mesaj "arsivlendi" DEMEMELI
        p35 = _bos_port(); log = []
        sp = os.path.join(d10, "ofis_pids_stale.jsonl")
        if os.path.exists(sp): os.remove(sp)  # S34'un yazdigi arsiv
        os.mkdir(sp)  # arsiv yolu DIZIN: open() OSError verir
        pid_yaz(d10, {"e": {"pid": yabanci.pid, "olusturma": "x", "port": p35, "baslangic": "-"}})
        try:
            globals()["surec_zamani"] = lambda pid: ERISIM if pid == yabanci.pid else gercek(pid)
            y35 = baslat(d10, [_sahte("e", p35)], out=log.append)
        finally:
            globals()["surec_zamani"] = gercek
        os.rmdir(sp); log35 = list(log)
        t("S35 arsiv OSError: FAIL-CLOSED — servis BASLATILMAZ, kayit KORUNUR (kanit ofis_pids.json'da dayanikli), mesaj durust",
          y35 == [] and any("FAIL-CLOSED" in l for l in log) and "e" in pid_oku(d10)[0])
        # --- S36 (adversarial R3/delta-6): FAIL-CLOSED sonrasi iyilesme — arsiv yolu duzelince baslatma basarili, kanit jsonl'de
        log = []  # S35'te kayit korunmustu ("e" hala ofis_pids.json'da) ve arsiv-dizini rmdir ile temizlendi
        try:
            globals()["surec_zamani"] = lambda pid: ERISIM if pid == yabanci.pid else gercek(pid)
            y36 = baslat(d10, [_sahte("e", p35)], out=log.append)
        finally:
            globals()["surec_zamani"] = gercek
        arsiv_ok = os.path.exists(sp) and (chr(10) + open(sp, encoding="utf-8").read() + chr(10)).count(str(yabanci.pid)) > 0
        t("S36 FAIL-CLOSED sonrasi iyilesme: servis baslar, bayat kayit arsiv jsonl'de DAYANIKLI (pid eslesmesi), kanit zinciri tamam",
          y36 == ["e"] and arsiv_ok and yabanci.poll() is None)
        t("S36b sahte-basari yok: FAIL-CLOSED mesajinda basari iddiasi bulunmaz (S35 logu), belirsizlik durustlugunda kesinlik iddiasi yok (S34 logu)",
          not any("baslatildi" in l or "arsivlendi," in l for l in log35) and any("KORUNDU" in l for l in log35))
        # --- S38 (DSH O-1): servis-Popen reddinde bayat kayit sahipligi kaybolmaz + yetim pompa kalmaz
        def _boom38(*a, **k):  # yalniz SERVIS Popen'i reddeder; pompa normal baslar — yetim-pompa yolu da gercekten olculur
            if any("--log-pompa" in str(x) for x in (a[0] if a else [])): return _gpop38(*a, **k)
            raise OSError("simule servis popen reddi")
        p38 = _bos_port(); log = []
        onceki38 = pid_oku(d10)[0]; kay38 = dict(onceki38)  # canli S36 kaydi KORUNUR (ezme = yetim servis — olculdu)
        kay38["e38"] = {"pid": yabanci.pid, "olusturma": "x", "port": p38, "baslangic": "-"}; pid_yaz(d10, kay38)
        _gpop38 = subprocess.Popen
        try:
            globals()["surec_zamani"] = lambda pid: ERISIM if pid == yabanci.pid else gercek(pid)
            subprocess.Popen = _boom38
            y38 = baslat(d10, [_sahte("e38", p38)], out=log.append)
        finally:
            globals()["surec_zamani"] = gercek; subprocess.Popen = _gpop38
        t("S38 servis-Popen reddi: bayat kayit sahipligi KORUNUR (pop yok) + pompa yetim kalmaz (S16 windows kaniti)",
          y38 == [] and pid_oku(d10)[0].get("e38", {}).get("pid") == yabanci.pid)
        pid_yaz(d10, onceki38)
        kapat(d10, out=sus); pid_yaz(d10, {})
        # --- S39: ikinci kapali olcumden sonra port degisir; cocuk gercek bind hatasiyla erken cikar
        d13 = yeni_dizin("d13"); p39 = _bos_port(); log, rp39 = [], {}
        kay39 = {"pid": yabanci.pid, "olusturma": "x", "port": p39, "baslangic": "-"}; pid_yaz(d13, {"e39": kay39})
        pa_gercek = globals()["port_acik"]; cagri39, tut39 = {"n": 0}, {}
        def pa_yaris(port, timeout=0.5):
            acik = pa_gercek(port, timeout)
            if port == p39:
                cagri39["n"] += 1
                if cagri39["n"] == 2 and not acik:
                    s = socket.socket(); s.bind((HOST, port)); s.listen(1); tut39["s"] = s
            return acik
        bind39 = "import socket,sys\ns=socket.socket()\ntry: s.bind(('127.0.0.1',int(sys.argv[1])))\nexcept OSError: print('BIND_HATASI'); sys.exit(1)\nprint('BIND_BEKLENMEDIK_BASARI'); sys.exit(2)"
        try:
            globals()["surec_zamani"] = lambda pid: ERISIM if pid == yabanci.pid else gercek(pid)
            globals()["port_acik"] = pa_yaris
            y39 = baslat(d13, [("e39", p39, ["-c", bind39, str(p39)], "")], out=log.append, rapor=rp39)
        finally:
            globals()["surec_zamani"] = gercek; globals()["port_acik"] = pa_gercek
            if "s" in tut39: tut39["s"].close()
        son39 = time.time() + 5
        while time.time() < son39 and b"BIND_HATASI" not in _oku(d13, "e39"): time.sleep(0.05)
        t("S39 port yarisi+gercek bind erken-olum: sahte basari yok, kod 1, bayat kayit geri yazilir (olu pid kayda girmez)",
          y39 == [] and rp39.get("kod") == 1 and pid_oku(d13)[0].get("e39") == kay39 and b"BIND_HATASI" in _oku(d13, "e39")
          and any("BASLAMADI" in l for l in log) and not any(l.startswith("e39 baslatildi") for l in log))
        # --- S40: port ikinci kontrolden once dolarsa sahiplik belirsiz kalir; kayit 'kayitsiz' sayilamaz
        d14 = yeni_dizin("d14"); p40 = _bos_port(); log, rp40 = [], {}
        kay40 = {"pid": yabanci.pid, "olusturma": "x", "port": p40, "baslangic": "-"}; pid_yaz(d14, {"e40": kay40})
        cagri40, tut40 = {"n": 0}, {}
        def pa_erken(port, timeout=0.5):
            acik = pa_gercek(port, timeout)
            if port == p40:
                cagri40["n"] += 1
                if cagri40["n"] == 1 and not acik:
                    s = socket.socket(); s.bind((HOST, port)); s.listen(1); tut40["s"] = s
            return acik
        try:
            globals()["surec_zamani"] = lambda pid: ERISIM if pid == yabanci.pid else gercek(pid)
            globals()["port_acik"] = pa_erken
            y40 = baslat(d14, [_sahte("e40", p40)], out=log.append, rapor=rp40)
        finally:
            globals()["surec_zamani"] = gercek; globals()["port_acik"] = pa_gercek
            if "s" in tut40: tut40["s"].close()
        t("S40 erken port yarisi: kayit KORUNUR, kod 1, kayitsiz/yanlis basari YOK (fail-closed sahiplik belirsizligi)",
          y40 == [] and rp40.get("kod") == 1 and rp40.get("kayitsiz") == [] and pid_oku(d14)[0].get("e40") == kay40
          and any("KORUNDU" in l and "BASLATILMADI" in l for l in log) and not any("PID kaydi yok" in l or l.startswith("e40 baslatildi") for l in log))
        d11 = yeni_dizin("d11"); p11 = _bos_port(); os.makedirs(os.path.join(d11, "logs", "x.log"))  # log yolu DIZIN: pompa dosyayi acamaz
        baslat(d11, [_sahte("x", p11)], out=sus); a11 = _bekle(p11, True)
        yanit = 0
        for _ in range(30):  # her istek stderr'e bir log satiri yazar; pompa okumaya devam etmeli
            try: urllib.request.urlopen("http://%s:%d/" % (HOST, p11), timeout=5)
            except urllib.error.HTTPError: yanit += 1
            except OSError: pass
        k11 = pid_oku(d11)[0].get("x", {})
        t("S28 log yazilamiyor (yol dizin): pompa OLMEZ, servis 30/30 istege yanit verir", a11 and yanit == 30 and canli(k11) and pompa_canli(k11))
        pm = k11.get("pompa", {}); sonlandir(pm) if pm else None
        son = time.time() + 10
        while time.time() < son and pompa_canli(k11):
            if not WIN:
                try: os.waitpid(pm["pid"], os.WNOHANG)
                except OSError: pass
            time.sleep(0.1)
        log, lg2, rp = [], [], {}
        durum(d11, [_sahte("x", p11)], out=log.append); baslat(d11, [_sahte("x", p11)], out=lg2.append, rapor=rp)
        t("S29 pompa olduruldu: --durum 'log pompasi OLU' der, --baslat UYARI verir ve kod 1 doner",
          any("log pompasi OLU" in l for l in log) and any("log pompasi CALISMIYOR" in l for l in lg2) and rp.get("kod") == 1)
        kapat(d11, out=sus)
        lp2 = os.path.join(d9, "dizin.log"); os.makedirs(lp2); veri = [b"a" * 10, b"b" * 10, b""]
        t("S30 log_pompa: acilamayan yol -> istisna yok, tum veri tuketilir, exit 0", log_pompa(lp2, 128, oku=lambda: veri.pop(0)) == 0 and veri == [])
        d12 = yeni_dizin("d12"); tdir = os.path.join(d12, "token"); jr = os.path.join(d12, "j.jsonl"); os.makedirs(d12); open(jr, "w").close()
        pv, pb, pk = _bos_port(), _bos_port(), _bos_port()
        gs = [(ad, port, list(argv) + ["--port", str(port)] + (["--journal", jr] if ad == "bridge" else []), cwd)
              for (ad, _p, argv, cwd), port in zip(SERVISLER, (pb, pv, pk))]
        y31 = baslat(d12, gs, out=sus, env=dict(os.environ, AGENT_OS_TOKEN_DIR=tdir, AGENT_OS_OFFICE_STREAM=jr))
        ac31 = all(_bekle(p_, True, 30.0) for p_ in (pb, pv, pk)); tf = os.path.join(tdir, "control.token")
        son = time.time() + 15
        while time.time() < son and not (os.path.exists(tf) and os.path.getsize(tf) and b"control: http://" in _oku(d12, "kontrol")): time.sleep(0.2)
        tok = open(tf, "rb").read().strip() if os.path.exists(tf) else b""
        t("S31 GERCEK uc servis gizli baslar; kontrol logunda anahtar veya maskeli deger yok",
          y31 == ["bridge", "viewer", "kontrol"] and ac31 and len(tok) >= 16 and tok not in _oku(d12, "kontrol")
          and b"control: http://" in _oku(d12, "kontrol") and b"X-Office-Token" not in _oku(d12, "kontrol")
          and tok[:4] + "…".encode() not in _oku(d12, "kontrol")
          and b"bridge:" in _oku(d12, "bridge") and b"viewer:" in _oku(d12, "viewer"))
        t("S32 gercek servisler kapatilir, portlar kapanir", kapat(d12, out=sus) == 0 and all(_bekle(p_, False) for p_ in (pb, pv, pk)))
        t("S15 surec_zamani: kendi surecimiz canli, gecersiz pid None", surec_zamani(os.getpid()) is not None and surec_zamani(-1) is None)
    except Exception as e:
        t("self-test istisnasi: %r" % (e,), False)
    finally:
        for d in dizinler:
            try: kapat(d, out=sus)
            except Exception: pass
        if yabanci is not None:
            yabanci.kill(); yabanci.wait()
        for _ in range(40):  # log pompalari boru EOF'unda cikar; Windows'ta acik dosya silinemez -> kisa sure yeniden dene
            try:
                _rmtree(tmp); break
            except OSError:
                time.sleep(0.25)
    t("S16 gecici dizin silindi", not os.path.exists(tmp))
    ok = all(res)
    eksik = len(res) < 40  # DSH O-2: test sayisi sessizce dusurulemesin — asgari taban 40 (azalma FAIL olur)
    print("SELFTEST %s (%d/%d, taban=40)" % ("PASS" if ok and not eksik else "FAIL", sum(res), len(res)))
    return 0 if ok and not eksik else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="OFIS servis yoneticisi")
    g = ap.add_mutually_exclusive_group(required=True)
    for a in ("--baslat", "--kapat", "--durum", "--self-test"): g.add_argument(a, action="store_true")
    g.add_argument("--log-pompa", default="")
    ap.add_argument("--state-dir", default=""); ap.add_argument("--test-port", type=int, default=0)
    ap.add_argument("--log-max", type=int, default=LOG_MAX)
    a = ap.parse_args(argv)
    if a.self_test: return self_test()
    if a.log_pompa: return log_pompa(a.log_pompa, max(1024, a.log_max))
    dizin, servisler = durum_dizini(), None
    if a.state_dir or a.test_port:  # yalniz test: durum dizini repo ICINDE olmali
        dizin = os.path.realpath(a.state_dir or "")
        icerde = os.path.normcase(dizin).startswith(os.path.normcase(os.path.realpath(ROOT)) + os.sep)
        if not a.state_dir or not icerde or (a.baslat and not a.test_port):
            print("RED: --state-dir/--test-port yalniz test icindir; dizin repo icinde olmali"); return 2
        servisler = [_sahte("test", a.test_port)] if a.test_port else []
    try:
        if a.baslat:
            rapor = {}
            yeni = baslat(dizin, servisler, rapor=rapor)
            print("KAYITSIZ=" + ",".join(rapor.get("kayitsiz", [])))  # makine-okur: portu acik ama OFIS_AC'in baslatmadigi servisler
            print("YENI=" + ",".join(yeni)); return rapor.get("kod", 0)
        if a.kapat: return kapat(dizin)
        return durum(dizin, servisler)
    except Exception as e:  # servis yoneticisi hatasi ofis betigini cokertmez
        if a.baslat: print("KAYITSIZ="); print("YENI=")
        print("HATA: servis yoneticisi: %s" % e); return 1


if __name__ == "__main__":
    sys.exit(main())
