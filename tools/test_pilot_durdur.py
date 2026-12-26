"""D-254 durdurma sozlesme testleri (R1-R21). Offline: HTTPS katmani durum tutan sahte saglayicidir; gercek oturum yok."""
import http.client, json, os, sys, threading, time, unittest
from contextlib import suppress
from types import SimpleNamespace
from unittest.mock import patch

import office_control as control
import office_pairing
import office_pilot as pilot
import office_pilot_durdur as durdur
import office_pilot_kurtarma as kurtarma
import test_office_pilot as ortak
import test_pilot_kurtarma as kur  # yalniz yardimcilar
from test_pilot_kurtarma import BITTI, CIKTI, DOGRU, DURDU, SHA, SID, SID_2, SID_R, SURUYOR, cevap

K, ORG, ANAHTAR = kur.KurtarmaTests, "org-" + "a" * 32, "gizli-anahtar"
CALISIR = ("running", "working", None)
GORMEDI = [("suspended", d, None) for d in ("user_request", "inactivity", "out_of_credits")] + [
    CALISIR, ("yeni_deger", None, None), (None, None, None)]


class Saglayici:
    """GET oturumu verir, DELETE `sonra` durumuna gecirir. `kesinti[(yontem, sira)]`: istisna, HTTP kodu ya da ham govde."""
    def __init__(self):
        self.durum, self.sonra, self.del_kod, self.org = CALISIR, ("exit", None, None), 200, ORG
        self.acilis, self.kimlik, self.kesinti, self.istekler, self.okunan, self.yollar = time.time(), None, {}, [], [], []
        self.once = lambda yontem: None
    def nesne(self, sid):
        status, detail, cikti = self.durum
        return dict(org_id=self.org, session_id=self.kimlik or sid, created_at=self.acilis, status=status,
                    status_detail=detail, structured_output=cikti)
    def ac(self, host, timeout):
        assert host == "api.devin.ai" and 1 <= timeout <= 15
        return SimpleNamespace(request=self.request, getresponse=lambda: self.yanit, close=lambda: None)
    def request(self, yontem, yol, govde, basliklar):
        assert yontem in ("GET", "DELETE") and govde is None and basliklar == {"Authorization": "Bearer " + ANAHTAR}
        kok, sid = yol.rsplit("/", 1)
        assert kok == f"/v3/organizations/{ORG}/sessions" and (yontem == "GET" or sid.startswith("devin-"))
        self.yollar.append((yontem, sid))
        self.istekler.append(yontem)
        self.once(yontem)
        olay = self.kesinti.get((yontem, self.istekler.count(yontem)))
        if yontem == "DELETE" and (olay is None or getattr(olay, "ulasti", False)) and self.del_kod == 200:
            self.durum = self.sonra
        if isinstance(olay, Exception):
            raise olay
        kod = olay if isinstance(olay, int) else self.del_kod if yontem == "DELETE" else 200
        ham = olay if isinstance(olay, bytes) else json.dumps(self.nesne(sid)).encode()
        def read(n):
            assert yontem == "GET"  # B-5: DELETE govdesi okunmaz
            self.okunan.append(n)
            return ham[:n]
        self.yanit = SimpleNamespace(status=kod, read=read)
    def sil(self):
        return self.istekler.count("DELETE")


def ulasti(exc):
    exc.ulasti = True
    return exc


class DurdurTests(unittest.TestCase):
    for ad in ("bellek_sil", "ilerle", "surdur", "tara", "acilis", "karar", "satir", "uyari", "niyet", "yarim", "gonder",
               "kapat_ve_yeni_gorev", "inceleme_ana", "d205", "acl_sahte"):
        locals()[ad] = getattr(K, ad)
    del ad
    def setUp(self):
        K.setUp(self)
        for p in (patch.object(http.client, "HTTPSConnection", side_effect=lambda *a, **k: self.s.ac(*a, **k)),
                  patch.object(durdur, "ARA", 0)):
            p.start()
            self.addCleanup(p.stop)
        os.environ.update(DEVIN_ORG_ID=ORG, DEVIN_API_KEY=ANAHTAR)
    def temiz(self):
        K.temiz(self)
        self.unut()
        self.s = Saglayici()
    def unut(self):
        """Servis yeniden acildi: durdurma bellegi bos."""
        for bellek in (durdur.SURUYOR, durdur.DENEME, durdur.SONUC, durdur.ILK):
            bellek.clear()
    def izsiz(self, task="GEN-01"):
        """D-264 izi yok: durdurma onceki surumde yapildi ya da iz yazilamadi. Yalniz ilgili gorevin izi silinir;
        TDIR_ENV disina (gercek token_dir) tasima yok: hedef testlerin gecici dizinindeki tekil iz dosyasidir."""
        self.unut()
        with suppress(FileNotFoundError):
            durdur.iz_yolu(task).unlink()
    def yeni(self, task="GEN-01", sid=SID):
        self.temiz()
        if task.startswith("GEN-R-"):
            self.gonder()
            self.surdur()
        return self.gonder(task, SID_R if task.startswith("GEN-R-") else sid)
    def govde(self, task="GEN-01", **ek):
        card, kayit, _ = pilot.lookup(task)
        return dict(ortak.intent(task, mode="stop", source_sha=card["source_sha"],
                                 **{k: kayit[k] for k in ("journal_id", "event_seq", "event_sha256")}), **ek)
    def iste(self, govde, onay=None, oturum=None):
        ek = dict(confirm=True, approval=onay) if onay else {}
        return control.run_intent("pilot", dict(govde, **ek), pairing=self.pairing, session=oturum or self.session)
    def onay(self, govde, oturum=None):
        kod, yanit = self.iste(govde, oturum=oturum)
        self.assertEqual((kod, yanit.get("needs_confirm")), (200, True))
        return yanit["approval"]
    def dur(self, task="GEN-01"):
        govde = self.govde(task)
        kod, yanit = self.iste(govde, self.onay(govde))
        self.assertEqual((kod, yanit["kind"], yanit["card"]["task_id"]), (200, "pilot", task))
        return yanit["stop"]
    def bekle_(self, stop, durum, adim, **ek):
        self.assertEqual((stop["durum"], stop["adim"], {k: stop[k] for k in ek}), (durum, adim, ek))
    def kapat(self, task="GEN-01", oturum=None, sid=None, **ek):
        """Iki asamali kapanis; ilk ret kodu ya da son kod."""
        vaka = dict(evidence_ref="durdur-beyan-" + task) if "bitis" in ek else {}
        govde = dict(ortak.close_body(task, "terminated", sid or pilot.card_for(task)["session_id"]), **{**vaka, **ek})
        govde.pop("summary_sha256", None)  # konsol da gondermez; kalirsa 400 olur ve 409 olculmez
        kod, yanit = self.iste(govde, oturum=oturum)
        return self.iste(govde, yanit["approval"], oturum)[0] if kod == 200 else kod
    def karar_ver(self, sonuc="accepted"):
        detay = pilot.detail("GEN-01", cevap(), lambda sha: dict(state="unknown"))
        return self.niyet(ortak.intent("GEN-01", mode="review", source_sha=SHA, outcome=sonuc,
                                       detail_nonce=detay["detail_nonce"], **pilot.lookup("GEN-01")[1]))
    def oturum_ac(self):
        return self.pairing.redeem(office_pairing.issue(self.key()))
    def key(self):
        return self.pairing.key
    def iyi(self, task):
        return self.d205(task) if task.startswith("D205") else CIKTI

    def test_r01_ciktisiz_oturum_durdurulur(self):
        for task in ("D205-DUR", "GEN-01", "GEN-R-01"):
            with self.subTest(task=task):
                self.yeni(task)
                self.assertNotIn("stop", durdur.alanlar(pilot.card_for(task)))
                self.bekle_(self.dur(task), "durduruldu", "kapat", gonderildi=True, bitti=True, cikti=False)
                self.assertEqual((self.s.istekler, self.karar(task)), (["GET", "DELETE", "GET"], DURDU))
                if task == "GEN-R-01":
                    self.assertEqual((self.kapat(task), self.karar_ver(), self.karar()), (200, 200, "DONE/closed_accepted"))
                else:
                    self.kapat_ve_yeni_gorev(task, "terminated", SID)
                self.assertEqual(durdur.alanlar(pilot.card_for(task)), {})
    def test_r02_yaniti_kaybolan_delete(self):
        for hata in (OSError("x"), http.client.BadStatusLine("x")):
            self.yeni()
            self.s.kesinti[("DELETE", 1)] = ulasti(hata)
            self.bekle_(self.dur(), "durduruldu", "kapat")
            self.assertEqual((self.s.sil(), self.karar()), (1, DURDU))
    def test_r03_ulasmayan_delete_yinelenmez(self):
        self.yeni()
        self.s.kesinti[("DELETE", 1)] = OSError("x")
        self.bekle_(self.dur(), "belirsiz", "saglayici", gonderildi=True, bitti=False)
        self.assertEqual((self.s.istekler, self.karar()), (["GET", "DELETE"] + ["GET"] * 3, SURUYOR))
        self.bekle_(self.dur(), "durduruldu", "kapat")
        self.assertEqual((self.s.sil(), self.karar()), (2, DURDU))
        self.yeni()  # servis DELETE'ten hemen sonra kapanir: D-252 taramasi karti bitirir
        self.s.kesinti.update({("GET", n): OSError("x") for n in (2, 3, 4)})
        self.bekle_(self.dur(), "istek_kabul", "saglayici")
        self.unut()
        self.assertEqual((self.karar(), self.acilis(cevap("exit", None, None))), (SURUYOR, DURDU))
    def test_r04_bitis_gorulmeden_durduruldu_denmez(self):
        self.acl_sahte()
        for sonra in GORMEDI:
            with self.subTest(sonra=sonra):
                self.yeni()
                self.s.sonra = sonra
                self.bekle_(self.dur(), "istek_kabul", "saglayici", bitti=False)
                self.assertEqual((self.s.sil(), len(self.s.istekler), self.karar()), (1, 5, SURUYOR))
        for once in GORMEDI[:3]:
            self.yeni()
            self.s.durum = once
            self.bekle_(self.dur(), "durduruldu", "kapat")
            self.assertEqual(self.s.sil(), 1)
        for kod in (401, 403, 404, 409, 410, 422, 429, 500):
            with self.subTest(delete=kod):
                self.yeni()
                self.s.del_kod = kod
                self.bekle_(self.dur(), "yetki_yok" if kod < 404 else "hiz_siniri" if kod == 429 else "belirsiz", "saglayici", gonderildi=True)
                self.assertEqual((self.s.sil(), self.s.istekler.count("GET")), (1, 1 if kod < 404 else 4))
                self.yeni()  # ayni kod, ama oturum gercekte bitti
                self.s.kesinti[("DELETE", 1)] = kod
                self.s.once = lambda y: y == "DELETE" and setattr(self.s, "durum", ("exit", None, None))
                self.assertEqual(self.dur()["durum"], "yetki_yok" if kod < 404 else "durduruldu")
        for kod, durum in ((401, "yetki_yok"), (403, "yetki_yok"), (404, "bulunamadi"), (429, "hiz_siniri"), (500, "ulasilamadi")):
            self.yeni()
            self.s.kesinti[("GET", 1)] = kod
            self.bekle_(self.dur(), durum, "saglayici", gonderildi=False)
            self.assertEqual((self.s.istekler, self.karar()), (["GET"], SURUYOR))
    def test_r05_hazir_sonuc_varken_delete_yok(self):
        self.acl_sahte()
        for task, son, adim in (("GEN-01", BITTI, "karar"), ("GEN-R-01", BITTI, "karar"), ("D205-HAZ", DOGRU, "incele")):
            for status, detail in (("exit", None), ("running", "finished"), ("suspended", "inactivity")):
                with self.subTest(task=task, status=status):
                    self.yeni(task)
                    self.s.durum = (status, detail, self.iyi(task))
                    self.bekle_(self.dur(task), "sonuc_geldi", adim, gonderildi=False, cikti=True, bitti=status == "exit")
                    self.assertEqual((self.s.istekler, self.karar(task)), (["GET"], son))
            bozuk = {"task_id": task} if task.startswith("D205") else dict(CIKTI, head_sha="b" * 40)
            self.yeni(task)
            self.s.durum, self.s.sonra = ("running", "working", bozuk), ("exit", None, bozuk)
            self.bekle_(self.dur(task), "durduruldu", "kapat", cikti=False)
            self.assertEqual((self.s.sil(), self.karar(task)), (1, DURDU))
        self.yeni()
        self.s.durum = ("exit", None, None)
        self.bekle_(self.dur(), "zaten_bitmis", "kapat", gonderildi=False)
        self.yeni()  # gecerli sonuc var, gunluge yazilamiyor
        self.s.durum = ("running", "finished", CIKTI)
        with patch.object(pilot, "append_card", side_effect=OSError):
            self.bekle_(self.dur(), "sonuc_hazir", "saglayici", gonderildi=False)
        self.assertEqual((self.s.sil(), self.karar()), (0, SURUYOR))
    def test_r06_durdurma_sonrasi_cikti(self):
        self.acl_sahte()
        for task, son, adim in (("GEN-01", BITTI, "karar"), ("GEN-R-01", BITTI, "karar"), ("D205-CIK", DOGRU, "incele")):
            for status, detail in (("exit", None), ("running", "finished")):
                with self.subTest(task=task, status=status):
                    self.yeni(task)
                    self.s.sonra = (status, detail, self.iyi(task))
                    self.bekle_(self.dur(task), "sonuc_geldi", adim, gonderildi=True, bitti=status == "exit")
                    self.assertEqual((self.s.sil(), self.karar(task), self.kapat(task)), (1, son, 409))
        self.yeni()  # durdurma karti yazamadi, izleyici sonradan yazdi: adim guncel karttan turer
        with patch.object(pilot, "append_card", side_effect=OSError):
            self.bekle_(self.dur(), "durduruldu", "bekle", bitti=True)
        for son, durum, adim in ((cevap("exit", None, None), "durduruldu", "kapat"), (cevap("exit"), "sonuc_geldi", "karar"),
                                 (cevap("running", "finished", dict(CIKTI, head_sha="b" * 40)), "sonuc_gecersiz", "yok")):
            self.yeni()
            with patch.object(pilot, "append_card", side_effect=OSError):
                self.dur()
            self.surdur(son=son)
            self.bekle_(durdur.gorunum(pilot.card_for("GEN-01")), durum, adim)
    def test_r06_izleyiciyle_yaris(self):
        self.acl_sahte()
        for tur in range(40):
            cikti = CIKTI if tur % 2 else None
            self.yeni()
            self.s.sonra = ("exit", None, cikti)
            kart, kapi = pilot.card_for("GEN-01"), threading.Barrier(2)
            def izle():
                kapi.wait(30)
                kurtarma.surdur(kart, lambda session: self.s.nesne(session), lambda sn: time.sleep(0.0005))
            t = threading.Thread(target=izle)
            t.start()
            kapi.wait(30)
            stop = self.dur()
            t.join(30)
            self.assertFalse(t.is_alive())
            self.assertEqual((self.satir(), self.karar()), (["SCHEDULED", "IN_PROGRESS", "WAITING_DECISION" if cikti else "ON_HOLD"],
                                                            BITTI if cikti else DURDU))
            self.assertEqual(durdur.gorunum(pilot.card_for("GEN-01"))["adim"], "karar" if cikti else "kapat")
            self.assertIn(stop["adim"], ("karar", "kapat", "bekle"))
            self.assertLessEqual(self.s.sil(), 1)
    def test_r07_hedef_uyusmazligi(self):
        self.yeni()
        iyi, (card, kayit, _) = self.govde(), pilot.lookup("GEN-01")
        for alan in ("journal_id", "event_seq", "event_sha256"):
            self.assertEqual((alan in card, alan in kayit), (False, True))
        self.assertEqual(("source_sha" in card, "source_sha" in kayit), (True, False))
        for ek in (dict(provider_session_id=SID), dict(session_id=SID), dict(outcome="terminated"), dict(deneme=0), dict(archive=True)):
            self.assertEqual(self.iste(dict(iyi, **ek))[0], 400)
        for alan in durdur.ALANLAR - {"mode"}:
            self.assertEqual(self.iste({k: v for k, v in iyi.items() if k != alan})[0], 400)
        onay = self.onay(iyi)
        for alan, deger in (("journal_id", "0" * 64), ("event_seq", 1), ("event_seq", True), ("event_seq", 2.0), ("event_seq", "2"),
                            ("event_sha256", "0" * 64), ("source_sha", "b" * 40), ("event_sha256", None), ("journal_id", [1])):
            self.assertEqual(self.iste(dict(iyi, **{alan: deger})), (409, {"error": "closure_conflict"}), (alan, deger))
        self.assertEqual(self.iste(iyi, onay)[0], 409)  # ret, bekleyen onayi da dusurur
        with patch.object(pilot, "scan", return_value=({"GEN-01": card}, {}, None)):
            self.assertEqual(self.iste(iyi)[0], 409)  # hedef kaydi yoksa denetim atlanmaz
        self.assertEqual((self.s.istekler, self.karar()), ([], SURUYOR))
    def test_r08_yanlis_oturum(self):
        self.acl_sahte()
        simdi = time.time()
        for ad, deger in (("org", "org-" + "b" * 32), ("org", None), ("kimlik", SID_2), ("kimlik", 5), ("acilis", simdi - 1000),
                          ("acilis", simdi + 1000), ("acilis", None), ("acilis", "2026"), ("acilis", True), ("acilis", 10 ** 400),
                          ("acilis", float("nan")), ("acilis", (simdi - 1000) * 1000)):
            with self.subTest(ad=ad, deger=str(deger)[:20]):
                self.yeni()
                setattr(self.s, ad, deger)
                self.bekle_(self.dur(), "kimlik_uyusmuyor", "saglayici", gonderildi=False)
                self.assertEqual((self.s.istekler, self.karar()), (["GET"], SURUYOR))
        for ad, deger in (("acilis", simdi * 1000), ("acilis", simdi - 800), ("kimlik", SID[6:])):
            self.yeni()
            setattr(self.s, ad, deger)
            self.bekle_(self.dur(), "durduruldu", "kapat")
            self.assertEqual(self.karar(), DURDU)  # onek farki durdurma yolunda session_mismatch yazmaz
        self.yeni()
        self.assertEqual(self.surdur(son=lambda sid: cevap()(sid[6:])), "ON_HOLD/session_mismatch")  # izleyici yazar
        self.yeni()  # DELETE sonrasi baska oturum donerse sonuc sayilmaz
        self.s.once = lambda y: y == "DELETE" and setattr(self.s, "kimlik", SID_2)
        self.bekle_(self.dur(), "istek_kabul", "saglayici", bitti=False)
    def test_r09_onay_ve_tek_delete(self):
        self.yeni()
        govde, ikinci, ucuncu = self.govde(), self.oturum_ac(), self.oturum_ac()
        self.assertEqual(self.iste(govde, "x" * 32)[1]["error"], "approval_expired")
        onay = self.onay(govde)
        self.assertEqual(self.s.istekler, [])
        self.pairing.clock = lambda: time.monotonic() + 61
        self.assertEqual(self.iste(govde, onay)[0], 409)
        self.pairing.clock = time.monotonic
        onaylar = [self.onay(govde, o) for o in (self.session, ikinci, ucuncu)]
        girdi, birak, sonuc = threading.Event(), threading.Event(), []
        def once(yontem):
            girdi.set()
            birak.wait(30)
        self.s.once, self.s.del_kod = once, 500
        t = threading.Thread(target=lambda: sonuc.append(self.iste(govde, onaylar[0])))
        t.start()
        self.assertTrue(girdi.wait(30))
        self.assertEqual(self.iste(govde, onaylar[1], ikinci), (409, {"error": "pilot_busy"}))
        self.assertEqual(durdur.gorunum(pilot.card_for("GEN-01"))["durum"], "suruyor")
        birak.set()
        t.join(30)
        self.assertEqual((sonuc[0][0], sonuc[0][1]["stop"]["durum"], self.s.sil()), (200, "belirsiz", 1))
        for onay, oturum in ((onaylar[0], self.session), (onaylar[1], ikinci), (onaylar[2], ucuncu)):
            self.assertEqual(self.iste(govde, onay, oturum), (409, {"error": "approval_expired"}))
        self.assertEqual(self.s.sil(), 1)
        self.s.del_kod = 200
        self.bekle_(self.dur(), "durduruldu", "kapat")
        self.assertEqual((self.s.sil(), durdur.SURUYOR), (2, set()))
        self.yeni("GEN-R-01")  # baska gorevin onayi gecmez
        self.assertEqual(self.iste(dict(self.govde("GEN-R-01"), event_seq=3), self.onay(self.govde("GEN-R-01")))[0], 409)
        self.assertEqual(self.s.istekler, [])
    def test_r09_servis_yeniden_acilir(self):
        self.acl_sahte()
        for kod, bitti, silme in ((200, False, 1), (404, True, 1), (409, True, 1), (410, True, 1), (200, True, 0)):
            with self.subTest(kod=kod, silme=silme):
                self.yeni()
                govde = self.govde()
                onay = self.onay(govde)
                self.unut()
                self.pairing = office_pairing.Pairing(self.key())
                self.assertTrue(self.pairing.active(self.session))
                self.assertEqual(self.iste(govde, onay), (409, {"error": "approval_expired"}))
                self.assertEqual(self.s.istekler, [])
                if not silme:
                    self.s.durum = ("exit", None, None)
                elif bitti:
                    self.s.kesinti[("DELETE", 1)] = kod
                    self.s.once = lambda y: y == "DELETE" and setattr(self.s, "durum", ("exit", None, None))
                self.bekle_(self.dur(), "durduruldu" if silme else "zaten_bitmis", "kapat")
                self.assertEqual(self.s.sil(), silme)
    def test_r10_durdurulamayan_kart_ve_acik_servis(self):
        self.temiz()
        self.yarim("GEN-01", "SCHEDULED")
        self.assertEqual(self.iste(self.govde())[0], 409)
        self.yeni()
        self.surdur()
        self.assertEqual((self.karar(), self.iste(self.govde())[0], self.karar_ver(), self.iste(self.govde())[0]), (BITTI, 409, 200, 409))
        self.yeni()
        self.dur()
        self.assertEqual((self.kapat(), self.iste(self.govde())[0]), (200, 409))
        self.yeni()
        servis = control.make_server(port=0, token=self.key())
        threading.Thread(target=servis.serve_forever, daemon=True).start()
        self.addCleanup(servis.server_close)
        self.addCleanup(servis.shutdown)
        def cagir(yol, govde=None):
            c = http.client.HTTPConnection(*servis.server_address, timeout=30)
            c.request("POST" if govde else "GET", yol, json.dumps(govde) if govde else None,
                      {"Origin": control.ORIGIN, "Content-Type": "application/json", "X-Office-Session": self.session})
            y = c.getresponse()
            return y.status, json.loads(y.read())
        girdi, birak, sonuc, govde = threading.Event(), threading.Event(), [], self.govde()
        self.addCleanup(birak.set)
        self.s.once = lambda y: (girdi.set(), birak.wait(60))
        onay = cagir("/intent", govde)[1]["approval"]
        t = threading.Thread(target=lambda: sonuc.append(cagir("/intent", dict(govde, confirm=True, approval=onay))))
        t.start()
        self.assertTrue(girdi.wait(30))
        self.assertEqual(cagir("/health")[0], 200)
        kod, kart = cagir("/pilot", dict(task_id="GEN-01"))
        self.assertEqual((kod, kart["stop"]["durum"], kart["card"]["state"]), (200, "suruyor", "IN_PROGRESS"))
        birak.set()
        t.join(60)
        self.assertEqual((sonuc[0][0], sonuc[0][1]["stop"]["durum"]), (200, "durduruldu"))
        self.assertEqual(cagir("/pilot", dict(task_id="GEN-01"))[1]["stop"]["adim"], "kapat")
    def test_r11_hatalar_ve_sinirlar(self):
        self.acl_sahte()
        self.yeni()
        asil, sayac = pilot.locked, []
        def bozulur(create=False):  # DELETE'ten sonra gunluk okunamaz
            if self.s.sil():
                raise OSError("gunluk")
            return asil(create)
        with patch.object(pilot, "locked", bozulur):
            self.bekle_(self.dur(), "durduruldu", "bekle", bitti=True, yazilamadi=True)
        self.assertEqual((self.karar(), self.s.istekler), (SURUYOR, ["GET", "DELETE", "GET"]))
        self.assertEqual(durdur.SURUYOR, set())
        yarim = (http.client.IncompleteRead(b"x"), http.client.BadStatusLine("x"), b'{"bozuk', b"[1]", b"\xff", b"[" * 9999)
        for olay in yarim:
            self.yeni()
            self.s.kesinti[("GET", 1)] = olay
            self.bekle_(self.dur(), "ulasilamadi", "saglayici", gonderildi=False)
            self.assertEqual((self.s.sil(), self.karar()), (0, SURUYOR))
            self.yeni()
            self.s.kesinti[("GET", 2)] = olay
            self.bekle_(self.dur(), "durduruldu", "kapat")
        for olay in yarim[:2]:
            self.yeni()
            self.s.kesinti[("DELETE", 1)] = ulasti(olay)
            self.assertEqual((self.dur()["durum"], self.s.sil()), ("durduruldu", 1))
        for boy, beklenen in ((262144, {"a": 1}), (262145, None)):
            self.s = Saglayici()
            self.s.kesinti[("GET", 1)] = b'{"a": 1' + b" " * (boy - 8) + b"}"
            self.assertEqual((durdur.istek("GET", SID)[1], self.s.okunan), (beklenen, [262145]))
        for sure, istekler in ((80, ["GET"]), (40, ["GET", "DELETE", "GET"])):
            self.yeni()
            self.saat, self.s.sonra = 0.0, CALISIR
            self.s.once = lambda y, sure=sure: setattr(self, "saat", self.saat + sure)
            durdur.uygula(pilot.card_for("GEN-01"), lambda: self.saat, sayac.append)
            self.assertEqual(self.s.istekler, istekler)
    def test_r12_yontem_ayar_ve_gizlilik(self):
        self.yeni()
        for yontem in ("POST", "PUT", "get", None):
            self.assertRaises(ValueError, durdur.istek, yontem, SID)
        self.assertRaises(ValueError, durdur.istek, "DELETE", SID + "/x")
        self.assertEqual((self.s.istekler, os.environ["AGENT_OS_PILOT_QUOTA_ONLY"]), ([], ""))  # kota onayi yok, durdurma calisir
        for ad in ("DEVIN_API_KEY", "DEVIN_ORG_ID"):
            with patch.dict(os.environ, {ad: ""}):
                self.bekle_(self.dur(), "ayar_eksik", "saglayici", gonderildi=False)
        self.assertEqual(self.s.istekler, [])
        self.s.sonra = ("gizli-durum", ["gizli"], None)
        self.dur()
        self.assertEqual(self.uyari("pilot durdur olcum: del=200 get=200 durum=taninmadi ayrinti=taninmadi zaman=sn\n"), 1)
        self.s.durum = ("exit", None, None)
        self.dur()
        self.assertEqual((self.uyari("olcum: del=yok get=200 durum=exit ayrinti=yok zaman=sn"), self.uyari("GEN-01 durduruldu")), (1, 1))
        for sir in (ANAHTAR, SID[6:], ORG, "gizli", str(self.root), kur.SORU):
            self.assertNotIn(sir, self.stderr.getvalue())
        with patch.object(durdur, "print", side_effect=OSError, create=True):
            self.yeni()
            self.bekle_(self.dur(), "durduruldu", "kapat")
    def test_r13_esitleme_acikken_yerel_yazim_yok(self):
        for cikti in (None, CIKTI):
            self.yeni()
            self.s.sonra, once = ("exit", None, cikti), self.path.read_bytes()
            with patch.object(pilot.sync, "enabled", return_value=True), patch.object(pilot.sync, "pull"), \
                    patch.object(pilot.sync, "push") as push, patch.object(pilot.sync, "dispatch") as tetik:
                self.bekle_(self.dur(), "durduruldu", "bulut", bitti=True, cikti=bool(cikti))
                self.assertEqual((push.call_count, tetik.call_count, self.path.read_bytes()), (0, 1, once))
                self.assertEqual(self.kapat(), 409)
            self.surdur(son=cevap("exit", None, cikti))  # bulut yazdi
            self.assertEqual(durdur.gorunum(pilot.card_for("GEN-01"))["adim"], "karar" if cikti else "kapat")
    def test_r14_belirsiz_kartin_oturumu(self):
        self.yeni()
        self.assertEqual(self.surdur((60, kur.red(404))), kur.ALINAMADI)
        self.bekle_(self.dur(), "durduruldu", "kapat")
        self.assertEqual((self.s.sil(), self.karar()), (1, kur.ALINAMADI))
        self.kapat_ve_yeni_gorev("GEN-01", "terminated", SID)
    def test_r15_kapanis_kapisi(self):
        uyur = ("suspended", "user_request", None)
        def kapili():
            self.yeni()
            self.s.sonra = uyur
            self.dur()
        kapili()
        self.assertEqual((self.karar(), self.kapat(bitis=durdur.BEYAN)), (SURUYOR, 409))
        self.assertEqual(self.surdur(son=cevap(*uyur)), DURDU)
        self.assertEqual((self.kapat(), self.kapat(oturum=self.oturum_ac())), (409, 409))
        self.s.kesinti[("GET", self.s.istekler.count("GET") + 1)] = OSError("x")
        self.bekle_(self.dur(), "belirsiz", "saglayici", gonderildi=True)  # okunamayan yeniden deneme kapiyi acmaz
        self.assertEqual((self.kapat(), self.s.sil()), (409, 1))
        self.s.durum = ("exit", None, None)
        self.bekle_(self.dur(), "durduruldu", "kapat", gonderildi=True)
        self.assertEqual((self.s.sil(), self.kapat()), (1, 200))
        kapili()
        self.surdur(son=cevap(*uyur))
        for deger in (True, None, "", "evet", durdur.BEYAN + " "):
            self.assertEqual(self.kapat(bitis=deger), 400)
        beyanli = dict(ortak.close_body("GEN-01", "terminated", SID), bitis=durdur.BEYAN, evidence_ref="durdur-beyan-GEN-01-a")
        onay = self.onay(beyanli)
        self.assertEqual(self.iste({k: v for k, v in dict(beyanli, evidence_ref="case-1").items() if k != "bitis"}, onay)[0], 409)  # onay beyana baglidir
        with patch.object(durdur, "SURUYOR", {SID}):
            self.assertEqual(self.kapat(bitis=durdur.BEYAN), 409)
        self.assertEqual(self.kapat(bitis=durdur.BEYAN), 200)
        self.assertEqual(set(pilot.card_for("GEN-01")["closure"]) - {"v", "operator", "confirmed_at", "decision_id", "task_id"}, pilot.CLOSE_FIELDS)
        self.assertEqual(self.gonder("GEN-YENI", "devin-" + "9" * 32)["state"], "IN_PROGRESS")
        kapili()
        self.surdur(son=cevap(*uyur))
        self.izsiz()  # bellek sifir ama surec ayni: gorev bu surecte acildi (yeniden acilis R21'de)
        self.assertEqual(self.kapat(), 200)
        self.yeni()
        self.surdur(son=cevap(*uyur))
        self.assertEqual(self.kapat(), 200)  # hic durdurulmamis kart etkilenmez
    def test_r16_durdurulan_incelemenin_uyarisi(self):
        for sonuc, son in (("accepted", "DONE/closed_accepted"), ("rejected", "ON_HOLD/closed_rejected")):
            self.yeni("GEN-R-01")
            self.assertEqual(durdur.alanlar(pilot.card_for("GEN-01")), {})
            self.s.kesinti[("DELETE", 1)] = OSError("x")
            self.bekle_(self.dur("GEN-R-01"), "belirsiz", "saglayici")
            self.s.durum = ("exit", None, dict(CIKTI, summary="SONUC: DOGRU\nx"))
            self.bekle_(self.dur("GEN-R-01"), "sonuc_geldi", "karar", gonderildi=True)
            self.assertEqual((durdur.alanlar(pilot.card_for("GEN-01")), self.s.sil()), ({"stop_review": True}, 1))
            self.assertEqual((self.karar_ver(sonuc), self.karar()), (200, son))
        self.yeni("GEN-R-01")
        self.s.durum = ("exit", None, CIKTI)
        self.dur("GEN-R-01")
        self.assertEqual(durdur.alanlar(pilot.card_for("GEN-01")), {})  # DELETE gitmediyse sonuc yarim degildir
    def test_r17_gunluk_okunamazsa_istek_yok(self):
        self.yeni()
        govde, asil = self.govde(), pilot.events
        for olaylar in (OSError("x"), ValueError("x"), IndexError("x"), RecursionError("x"), AssertionError("x"),
                        lambda: [], lambda: [SimpleNamespace(task_id="GEN-01", ts="dun")], lambda: [SimpleNamespace(task_id="GEN-01", ts=None)]):
            with self.subTest(olaylar=str(olaylar)[:20]), patch.object(pilot, "events", side_effect=olaylar):
                self.assertEqual(self.iste(govde, self.onay(govde)), (503, {"error": "pilot_unavailable"}))
                self.assertEqual((self.s.istekler, durdur.SURUYOR, durdur.SONUC), ([], set(), {}))
        self.assertIs(pilot.events, asil)
        self.bekle_(self.dur(), "durduruldu", "kapat")
    def test_r18_karta_yazilamayan_sonuc_soylenir(self):
        self.acl_sahte()
        for hata in (AssertionError("beklenmedik"), OSError("x"), None):
            with self.subTest(hata=repr(hata)):
                self.yeni()
                with patch.object(pilot, "evaluate", side_effect=hata, return_value=False):
                    self.bekle_(self.dur(), "durduruldu", "bekle", yazilamadi=True)
                self.assertEqual((self.karar(), self.uyari("GEN-01 durduruldu karta_yazilamadi")), (SURUYOR, 1))
                self.surdur(son=cevap("exit", None, None))  # izleyici sonra yazinca uyari kalkar
                self.bekle_(durdur.gorunum(pilot.card_for("GEN-01")), "durduruldu", "kapat", yazilamadi=False)
        self.yeni()  # beklenen yaris: izleyici once yazdi, durdurmanin yazimi reddedildi
        asil = pilot.evaluate
        def once_izleyici(card, data):
            asil(dict(card), data)
            return asil(card, data)
        with patch.object(pilot, "evaluate", once_izleyici):
            self.bekle_(self.dur(), "durduruldu", "kapat", yazilamadi=False)
        self.assertEqual((self.satir(), self.uyari("karta_yazilamadi")), (["SCHEDULED", "IN_PROGRESS", "ON_HOLD"], 0))
        self.yeni()  # yeniden deneme yazabilirse uyari kalkar
        with patch.object(pilot, "evaluate", side_effect=AssertionError):
            self.dur()
        self.s.kesinti[("GET", self.s.istekler.count("GET") + 1)] = OSError("x")
        self.assertTrue(self.dur()["yazilamadi"])  # okunamayan deneme uyariyi silmez
        self.bekle_(self.dur(), "durduruldu", "kapat", yazilamadi=False)
        self.assertEqual(self.s.sil(), 1)
    def test_r19_get_karttaki_delete_onekli_kimlik(self):
        for sid in (SID, SID[6:]):
            self.yeni(sid=sid)
            self.bekle_(self.dur(), "durduruldu", "kapat")
            self.assertEqual((self.s.yollar, self.karar()), ([("GET", sid), ("DELETE", SID), ("GET", sid)], DURDU))
            self.yeni(sid=sid)  # saglayici obur bicimde donerse de ayni oturumdur
            self.s.kimlik = SID[6:] if sid == SID else SID
            self.bekle_(self.dur(), "durduruldu", "kapat")
    def test_r20_sure_ve_kilit(self):
        self.yeni()
        for sure in (0, -1, -0.001):
            self.assertEqual((durdur.istek("GET", SID, sure), durdur.istek("DELETE", SID, sure)), ((None, None),) * 2)
        self.assertEqual(self.s.istekler, [])
        ihlal = []
        class Tur(type):
            def __instancecheck__(cls, nesne):
                return isinstance(nesne, dict)
        class Izle(dict, metaclass=Tur):  # modulun `dict`i yerine: sonuc kaydina her yazim kilit altinda olmali
            fromkeys = staticmethod(dict.fromkeys)
            def __setitem__(self, k, v):
                ihlal.extend([k] if "gonderildi" in self else [])
                dict.__setitem__(self, k, v)
            def update(self, *a, **k):
                if "gonderildi" in self and not durdur.KILIT.locked():
                    ihlal.append(k)
                dict.update(self, *a, **k)
        with patch.object(durdur, "dict", Izle, create=True):
            self.bekle_(self.dur(), "durduruldu", "kapat")
        self.assertIs(type(durdur.SONUC["GEN-01"]), Izle)
        self.assertEqual(ihlal, [])
    def test_r21_beyanin_izi_ve_yeniden_acilis(self):
        uyur = ("suspended", "user_request", None)
        self.yeni()
        self.surdur(son=cevap(*uyur))
        for ek in (dict(bitis=durdur.BEYAN, evidence_ref="case-1"), dict(bitis=durdur.BEYAN, evidence_ref="durdur-GEN-01"),
                   dict(bitis=durdur.BEYAN, evidence_ref="durdur-beyan-GEN-02"), dict(evidence_ref="durdur-beyan-GEN-01")):
            self.assertEqual(self.kapat(**ek), 400, ek)
        self.assertEqual(self.kapat(bitis=durdur.BEYAN), 200)
        self.assertEqual(pilot.card_for("GEN-01")["closure"]["evidence_ref"], "durdur-beyan-GEN-01")
        for once in (True, False):  # izleyici karti yeniden acilistan once ya da sonra bitirir
            def yeniden():
                self.yeni()
                self.s.sonra = uyur
                self.dur()
                if once:
                    self.surdur(son=cevap(*uyur))
                self.izsiz()
                if not once:
                    self.surdur(son=cevap(*uyur))
            with patch.object(durdur, "ACILIS", "9999"):
                yeniden()
                self.bekle_(durdur.alanlar(pilot.card_for("GEN-01"))["stop"], "acilis_oncesi", "saglayici", gonderildi=False)
                self.assertEqual(self.kapat(), 409)
                self.s.kesinti[("GET", self.s.istekler.count("GET") + 1)] = OSError("x")
                self.bekle_(self.dur(), "ulasilamadi", "saglayici")
                self.assertEqual(self.kapat(), 409)  # okunamayan deneme kapiyi acmaz
                self.s.durum = ("exit", None, None)
                self.bekle_(self.dur(), "zaten_bitmis", "kapat")
                self.assertEqual((self.kapat(), self.s.sil()), (200, 1))
                yeniden()
                self.assertEqual(self.kapat(bitis=durdur.BEYAN), 200)
        with patch.object(durdur, "ACILIS", "9999"):
            self.yeni()
            self.assertEqual(durdur.alanlar(pilot.card_for("GEN-01")), {})  # calisan kart degismez
            self.surdur()
            self.assertEqual((durdur.alanlar(pilot.card_for("GEN-01")), self.karar_ver()), ({}, 200))  # Kabul/Ret degismez
            self.temiz()
            self.yarim("GEN-01", "SCHEDULED")
            self.assertEqual((self.acilis(), durdur.alanlar(pilot.card_for("GEN-01"))), (kur.BELIRSIZ, {}))
            self.kapat_ve_yeni_gorev("GEN-01", "terminated", SID)  # kimliksiz kart dugmeyle durdurulmus olamaz


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(DurdurTests))
    if result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses:
        for _ in range(result.testsRun):
            print("[OK] test_pilot_durdur")
    raise SystemExit(0 if result.wasSuccessful() else 1)
