"""D-260 sozlesme testleri (R1-R19): ayni gorev kimligi, farkli metin. Offline; saglayici sahte, gercek oturum yok."""
import contextlib, http.client, io, json, os, re, secrets, subprocess, sys, tempfile, threading, time, unittest
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
from unittest.mock import patch
import office_control as control
import office_pairing
import office_pilot as pilot
import office_pilot_kilit as kilit
import office_pilot_kurtarma as kurtarma
import test_office_pilot as ortak
import test_pilot_kurtarma as kur
K, SORU, BASKA = kur.KurtarmaTests, kur.SORU, "baska soru metni"
MESAJ = "Bu görev numarası başka bir metinle kullanılmış; yeni numara verin."
def servis(sayac):
    """Alt surec: gercek HTTP kontrol servisi; sahte saglayiciya giden her POST dosyaya bir satir yazar."""
    def saglayici(body=None, session=None):
        if session:
            return kur.CALISIYOR(session)
        with open(sayac, "a", encoding="ascii") as f:
            f.write("POST\n")
        time.sleep(0.2)
        return dict(session_id="devin-" + secrets.token_hex(16))
    http.client.HTTPSConnection = None  # gercek saglayiciya yol yok
    pilot.remote_master_sha = lambda: kur.SHA
    pilot.submit_general = partial(pilot.submit_general, fetch=saglayici)
    sunucu = control.make_server(port=0, token=os.environ["D260_ANAHTAR"])
    kurtarma.baslat(saglayici)
    print("PORT", sunucu.server_address[1], flush=True)
    sunucu.serve_forever(0.05)
def govde(metin, task="GEN-01", **ek):
    return dict(kind="pilot", decision_id="D-209", task_id=task, task_text=metin, acu=1, **ek)
class Servis:
    def __init__(self, sayac):
        self.key = secrets.token_urlsafe()
        self.p = subprocess.Popen([sys.executable, "-u", "-B", os.path.abspath(__file__), "--servis", str(sayac)],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, text=True,
                                  env=dict(os.environ, D260_ANAHTAR=self.key))
        satir = self.p.stdout.readline().split()
        self.port = int(satir[1]) if satir else 0
    def iste(self, yol, veri, oturum=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=120)
        baslik = {"Origin": control.ORIGIN, "Content-Type": "application/json"}
        if oturum:
            baslik["X-Office-Session"] = oturum
        try:
            c.request("POST", yol, json.dumps(veri), baslik)
            r = c.getresponse()
            return r.status, json.loads(r.read())
        finally:
            c.close()
    def sekme(self):
        """Ayri eslesmis tarayici sekmesi."""
        return self.iste("/pair", {"ticket": office_pairing.issue(self.key)})[1]["session"]
    def onay(self, oturum, veri):
        return dict(veri, confirm=True, approval=self.iste("/intent", veri, oturum)[1]["approval"])
    def gonder(self, metin):
        oturum = self.sekme()
        return self.iste("/intent", self.onay(oturum, govde(metin)), oturum)
    def kapat(self):
        self.p.kill()  # OFIS_KAPAT gibi: temizlik kodu calismaz
        self.p.wait(30)
        self.p.stdout.close()
class TekrarTests(unittest.TestCase):
    for ad in ("bellek_sil", "gonder", "yeni", "ilerle", "surdur", "karar", "niyet", "kapat_ve_yeni_gorev", "inceleme_ana"):
        locals()[ad] = getattr(K, ad)
    del ad
    def setUp(self):
        K.setUp(self)
    def temiz(self):
        K.temiz(self)
        gecici = tempfile.TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        self.sayac = Path(gecici.name) / "istekler"
        self.sayac.touch()
    def servis_ac(self):
        s = Servis(self.sayac)
        self.addCleanup(lambda: s.p.stdout.closed or s.kapat())
        self.assertTrue(s.port, "servis acilmadi")
        return s
    def metin(self, task="GEN-01"):
        return pilot.metin_yolu(pilot.journal_id(), task)
    def okunan(self, task="GEN-01"):
        return pilot.metin_oku(pilot.journal_id(), pilot.card_for(task))
    def iz(self):
        """Gunluk, rezervasyonlar ve soru dosyalari; bayt bayt."""
        klasor = self.metin().parent
        return {p: p.read_bytes() for p in [self.path, *self.root.glob("*.claim"), *klasor.glob("*")]}
    def dene(self, metin, task="GEN-01", **ek):
        """Gercek niyet yolu: onay iste, onayla. Saglayiciya istek self.post'a sayilir."""
        def saglayici(body=None, session=None):
            self.post += 1
            return dict(session_id=kur.SID_2)
        with patch.object(pilot, "threading"), patch.object(pilot, "submit_general", partial(pilot.submit_general, fetch=saglayici)):
            call = partial(control.run_intent, "pilot", pairing=self.pairing, session=self.session)
            return call(ortak.confirm(call, dict(govde(metin, task), **ek)))
    def ret(self, metin=BASKA, **ek):
        """Farkli metin reddedilir; gunlukte, rezervasyonda ve soru dosyasinda tek bayt degismez."""
        once, post = self.iz(), self.post
        self.assertEqual(self.dene(metin, **ek), (409, {"error": "task_text_conflict", "tail": MESAJ}))
        self.assertEqual((self.iz() == once, self.post), (True, post))
    def test_r01_ayni_metin_ayni_kart(self):
        self.gonder()
        kart, once = pilot.card_for("GEN-01"), self.iz()
        for ek in ({}, {"acu": 1}):
            self.assertEqual(self.dene(SORU, **ek), (200, {"kind": "pilot", "exit": 0, "card": kart}))
        self.assertEqual((self.iz() == once, self.post, self.okunan()), (True, 1, SORU))
    def test_r02_farkli_metin_reddedilir(self):
        self.gonder()
        for metin in (BASKA, SORU + ".", SORU + " ", SORU.upper()):
            with self.subTest(metin=metin):
                self.ret(metin)
        self.assertEqual(self.okunan(), SORU)
        self.assertNotIn(BASKA, self.path.read_text("utf8"))
        rehber = control._guide({"error": "task_text_conflict"})
        self.assertEqual((rehber["next_step"], "yeni numara verin" in rehber["hint"]), ("new_task_id", True))
    def yarisma(self, servis_sayisi, metinler, tur):
        """Onaylar once alinir; iki sekmenin onayli istegi ayni anda gider."""
        for _ in range(tur):
            self.temiz()
            servisler = [self.servis_ac() for _ in range(servis_sayisi)]
            hazir = []
            for i, metin in enumerate(metinler):
                s = servisler[i % servis_sayisi]
                oturum = s.sekme()
                hazir.append((s, oturum, s.onay(oturum, govde(metin))))
            kapi, son = threading.Barrier(2), [None, None]
            def kos(i):
                s, oturum, veri = hazir[i]
                kapi.wait(60)
                son[i] = s.iste("/intent", veri, oturum)
            isler = [threading.Thread(target=kos, args=(i,)) for i in range(2)]
            for t in isler:
                t.start()
            for t in isler:
                t.join(180)
            for s in servisler:
                s.kapat()
            self.assertEqual(self.sayac.read_text().count("POST"), 1)
            kart = pilot.card_for("GEN-01")
            kazanan = [m for m in metinler if pilot.sha256(m.encode()).hexdigest() == kart["report"]][0]
            for metin, (kod, yanit) in zip(metinler, son):
                if metin == kazanan:
                    self.assertEqual((kod, yanit["card"]["report"]), (200, kart["report"]))
                else:
                    self.assertEqual((kod, yanit.get("error"), yanit.get("tail")), (409, "task_text_conflict", MESAJ))
            self.assertEqual(self.okunan(), kazanan)
    def test_r03_iki_sekme_yarisi(self):
        self.yarisma(1, (SORU, BASKA), 4)
        self.yarisma(1, (SORU, SORU), 1)
    def test_r04_iki_servis_sureci_yarisi(self):
        self.yarisma(2, (SORU, BASKA), 3)
        self.yarisma(2, (SORU, SORU), 1)
    def test_r05_biten_ve_kapanan_kart(self):
        self.inceleme_ana()  # sonuc hazir, karar bekliyor
        self.ret()
        self.assertEqual((self.dene(SORU)[0], self.post), (200, 1))
        self.yeni()
        self.assertEqual(self.surdur(son=kur.cevap("exit", None, None)), kur.DURDU)
        self.ret()
        self.kapat_ve_yeni_gorev("GEN-01", "terminated", kur.SID)
        self.ret()  # kapali kart, ustelik baska is suruyor: mesaj yine dogru nedeni soyler
    def test_r06_mesgulken_yeni_kimlik(self):
        self.gonder()
        once = self.iz()
        self.assertEqual(self.dene(BASKA, "GEN-02"), (409, {"error": "pilot_busy"}))
        self.assertEqual((self.iz() == once, self.metin("GEN-02").exists(), self.post), (True, False, 1))
    def test_r07_soru_kaydi_yazimi(self):
        def saglayici(body=None, session=None):
            self.post += 1
            self.gorulen["istek aninda"] = self.okunan()
            return dict(session_id=kur.SID)
        self.gonder(fetch=saglayici)
        self.assertEqual(self.gorulen, {"istek aninda": SORU})  # kayit istekten once yazilir
        self.temiz()
        with patch.object(Path, "mkdir", side_effect=OSError):
            self.gonder(fetch=saglayici)
        self.assertEqual((self.karar(), self.post, self.okunan()), (kur.SURUYOR, 1, None))  # en iyi caba: gorev gider
        self.temiz()
        with patch.object(pilot, "metin_yaz", side_effect=ValueError), self.assertRaises(ValueError):
            self.gonder()
        self.assertEqual((pilot.card_for("GEN-01"), list(self.root.glob("*.claim")), self.post), (None, [], 0))
        with patch.object(pilot, "append_card", side_effect=OSError), self.assertRaises(OSError):
            self.gonder()
        self.assertFalse(self.metin().exists())  # gonderilmeyen gorevin metni kalmaz
    def test_r08_inceleme_yinelenir(self):
        self.inceleme_ana()
        self.gonder("GEN-R-01", kur.SID_R)
        kart, once = pilot.card_for("GEN-R-01"), self.iz()
        self.assertEqual((self.gonder("GEN-R-01", kur.SID_2), self.iz() == once), (kart, True))
    def test_r09_yeniden_acilis(self):
        s = self.servis_ac()
        kod, ilk = s.gonder(SORU)
        s.kapat()
        s = self.servis_ac()
        kart = lambda y: {k: y["card"][k] for k in ("task_id", "report", "session_id", "source_sha")}
        ayni, farkli = s.gonder(SORU), s.gonder(BASKA)
        s.kapat()
        self.assertEqual((kod, ayni[0], kart(ayni[1])), (200, 200, kart(ilk)))
        self.assertEqual((farkli[0], farkli[1].get("error")), (409, "task_text_conflict"))
        self.assertEqual((self.sayac.read_text().count("POST"), self.okunan()), (1, SORU))
    def test_r10_metni_bilinmeyen_kurtarilmis_kart(self):
        """D-258 araci soru dosyasi olmadan kart kurtarir: karsilastirilacak ozet yoktur, her metin reddedilir."""
        for metin_var in (True, False):
            self.temiz()
            with patch.object(pilot, "append_card", side_effect=kur.Dur), patch.object(pilot, "metin_sil"), \
                    self.assertRaises(kur.Dur):
                self.gonder()
            if not metin_var:
                self.metin().unlink()
            with contextlib.redirect_stdout(io.StringIO()) as cikti:
                kilit.main([])
                kilit.main(["--kurtar", re.search("ONAY SHA: ([0-9a-f]{64})", cikti.getvalue())[1]])
            self.assertEqual((self.karar(), self.post), (kur.BELIRSIZ, 0))
            self.assertEqual(pilot.card_for("GEN-01")["report"] == kilit.SORU_YOK, not metin_var)
            self.ret()
            if metin_var:
                self.assertEqual((self.dene(SORU)[0], self.post), (200, 0))
            else:
                self.ret(SORU)
    def test_r11_karsilastirma_kaydi_yoksa_gonderilmez(self):
        self.gonder()
        self.metin().unlink()  # soru dosyasi yok: karsilastirma gunlukteki ozetten yapilir
        self.ret()
        self.assertEqual(self.dene(SORU)[0], 200)
        ozet = pilot.card_for("GEN-01")["report"]
        self.path.write_text(self.path.read_text("utf8").replace(ozet, ""), "utf8")
        for metin in (SORU, BASKA):
            self.assertEqual(control.run_intent("pilot", govde(metin), pairing=self.pairing, session=self.session)[0], 503)
        self.assertEqual(self.post, 1)
    def test_r12_soru_dizini_yarisi_ve_izin_hatasi(self):
        """Baska istek dizini once acarsa ya da izin ayarlanamazsa kalan dizinler yine acilir; soru kaybolmaz."""
        yol, asil, korunan = self.sayac.parent / "yaris" / "a" / "b" / "GEN-01.json", Path.mkdir, []
        with patch.object(control, "_is_nt", return_value=True), \
                patch.object(control, "protect_directory", side_effect=subprocess.TimeoutExpired("acl", 15)) as izin:
            pilot.metin_dizini(yol)
        self.assertEqual((yol.parent.is_dir(), izin.call_count), (True, 3))
        with patch.object(control, "_is_nt", return_value=True), \
                patch.object(control, "protect_directory", side_effect=korunan.append):
            pilot.metin_dizini(yol)
            pilot.metin_dizini(yol)
        self.assertEqual(korunan, [yol.parents[2], yol.parents[1], yol.parent])  # basarisiz izin (kok dahil) sonraki gorevde bir kez yeniden kurulur
        korunan.clear()
        yol = yol.parents[2].with_name("yaris2") / "a" / "b" / yol.name
        def once_baskasi(dizin, *a, **k):
            return asil(dizin, *a, **k) if dizin == yol.parents[1] else (dizin.is_dir() or asil(dizin), asil(dizin))
        with patch.object(control, "_is_nt", return_value=True), patch.object(Path, "exists", return_value=False), \
                patch.object(control, "protect_directory", side_effect=korunan.append), patch.object(Path, "mkdir", once_baskasi):
            pilot.metin_dizini(yol)
            pilot.metin_dizini(yol)
        self.assertEqual((yol.parent.is_dir(), korunan), (True, [yol.parents[1], yol.parent]))
    def test_r14_gercek_windows_dizin_izni(self):
        """Yalniz windows CI'da olcer: yarisi kaybeden surec, baskasinin izinsiz actigi soru dizinlerini korur."""
        if os.name != "nt":
            return print("[NOT] R14 yalniz Windows'ta olcer; burada olcum yapmadan gecti")
        yol = self.sayac.parent.resolve() / "kok" / "a" / "b" / "GEN-01.json"
        yol.parent.mkdir(parents=True)
        self.assertFalse(control._win_acl_verify(str(yol.parent), owner=True))
        with ThreadPoolExecutor(2) as havuz:
            list(havuz.map(pilot.metin_dizini, [yol, yol]))
        self.assertTrue(control.win_acl_verify_many([str(yol.parents[1]), str(yol.parent)], owner=True))
        self.assertTrue(control._win_acl_write(str(yol), json.dumps(SORU), owner=True))
        self.assertEqual(json.loads(yol.read_text("ascii")), SORU)
    def test_r13_gunluge_yazilan_gorevin_sorusu_silinmez(self):
        """Gonderimden sonraki gunluk hatasi soruyu silmez; yeni gorev baska gorevlerin taze sorusuna dokunmaz."""
        asil, cagri = pilot.append_card, []
        def ilk_yazim(*a):
            cagri.append(a)
            if len(cagri) > 1:
                raise ValueError("sync_push_failed")
            return asil(*a)
        with patch.object(pilot, "append_card", ilk_yazim), self.assertRaises(ValueError):
            self.gonder()
        self.assertEqual((pilot.card_for("GEN-01")["state"], self.post, self.okunan()), ("SCHEDULED", 1, SORU))
        eski = self.metin("GEN-02")
        for yas, kalir in ((29, True), (31, False)):
            eski.write_text("{}", "ascii")
            os.utime(eski, (time.time() - yas * 86400,) * 2)
            with patch.object(control, "_is_nt", return_value=True), patch.object(control, "_win_acl_write", return_value=True) as yaz:
                pilot.metin_yaz(pilot.journal_id(), "GEN-03", SORU)
            self.assertEqual((eski.exists(), yaz.call_args.kwargs), (kalir, {"owner": True}))
    def test_r15_kilit_icinde_acl_kosmaz(self):
        pilot.IZNI_DENENEN.clear(); kilitli, cagri, asil = [False], [], pilot.locked
        @contextlib.contextmanager
        def izle(create=False):
            with asil(create=create) as v:
                kilitli[0] = True
                try: yield v
                finally: kilitli[0] = False
        def acl(p):
            cagri.append((kilitli[0], p.name))
            if len(cagri) <= 2: raise subprocess.CalledProcessError(1, ["icacls"])
        yaz = lambda p, v, owner=True: (Path(p).write_text(v, "ascii"), True)[1]
        with patch.object(pilot, "locked", izle), patch.object(control, "_is_nt", return_value=True), patch.object(control, "protect_directory", acl), patch.object(control, "_win_acl_write", yaz):
            self.gonder(); self.assertEqual((any(k for k, _ in cagri), len(cagri), len(pilot.IZNI_DENENEN)), (False, 2, 0))
            self.temiz(); self.gonder(); self.assertEqual((any(k for k, _ in cagri), len(cagri), len(pilot.IZNI_DENENEN)), (False, 4, 2))
    def test_r16_append_sonrasi_kilit_cikisi_soruyu_silmez(self):
        asil = pilot.locked
        @contextlib.contextmanager
        def cikista_kes(create=False):
            with asil(create=create) as v: yield v; raise KeyboardInterrupt("kilit_cikis")
        with patch.object(pilot, "locked", cikista_kes), self.assertRaises(KeyboardInterrupt): self.gonder()
        self.assertEqual((pilot.card_for("GEN-01")["state"], self.okunan()), ("SCHEDULED", SORU))
        self.temiz()
        with patch.object(pilot, "append_card", side_effect=OSError("fsync_fail")), self.assertRaises(OSError): self.gonder()
        self.assertFalse(self.metin().exists())
    def test_r17_acl_hatasinda_metin_yazilmaz(self):
        pilot.IZNI_DENENEN.clear(); cagri = []
        yaz = lambda p, v, owner=True: (Path(p).write_text(v, "ascii"), True)[1]
        def acl(p):
            cagri.append(p.name)
            if len(cagri) <= 2: raise subprocess.CalledProcessError(1, ["icacls"])
        with patch.object(control, "_is_nt", return_value=True), patch.object(control, "protect_directory", acl), patch.object(control, "_win_acl_write", yaz):
            self.assertEqual((self.gonder()["state"], self.post, self.metin().exists()), ("IN_PROGRESS", 1, False))
            with self.assertRaises(pilot.Conflict): pilot.submit_general("GEN-01", "baska metin", 1)
            self.temiz(); self.assertEqual(self.gonder("GEN-02")["state"], "IN_PROGRESS")
            self.assertEqual((self.metin("GEN-02").exists(), self.okunan("GEN-02")), (True, SORU))
    def test_r18_kayit_yazilamazsa_gorev_gider_ve_uyari_cikar(self):
        for ad, sonuc in (("GEN-01", False), ("GEN-02", True)):
            pilot.IZNI_DENENEN.clear(); hata = io.StringIO()
            yaz = lambda p, v, owner=True: sonuc and (Path(p).write_text(v, "ascii"), True)[1]
            with patch.object(control, "_is_nt", return_value=True), patch.object(control, "protect_directory"), patch.object(control, "_win_acl_write", yaz), contextlib.redirect_stderr(hata):
                self.assertEqual(self.gonder(ad)["state"], "IN_PROGRESS")
            self.assertEqual(("soru kaydi yazilamadi" in hata.getvalue(), self.okunan(ad), SORU in hata.getvalue()), (not sonuc, SORU if sonuc else None, False))
            self.temiz()
    def test_r19_izinsiz_kok_sonraki_gorevde_yeniden_denenir(self):
        gecici = tempfile.TemporaryDirectory(); self.addCleanup(gecici.cleanup); cagri = []
        yol = Path(gecici.name) / "yeni" / "pilot-metin" / "j" / "GEN-01.json"
        def acl(p):
            cagri.append(p.name)
            if len(cagri) == 1: raise subprocess.CalledProcessError(1, ["icacls"])
        with patch.object(control, "_is_nt", return_value=True), patch.object(control, "protect_directory", acl):
            self.assertEqual((pilot.metin_dizini(yol), pilot.metin_dizini(yol), cagri), (False, True, ["yeni", "pilot-metin", "j", "yeni"]))

if __name__ == "__main__":
    if sys.argv[1:2] == ["--servis"]:
        raise SystemExit(servis(sys.argv[2]))
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TekrarTests))
    if result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses:
        for _ in range(result.testsRun):
            print("[OK] test_pilot_tekrar")
    raise SystemExit(0 if result.wasSuccessful() else 1)
