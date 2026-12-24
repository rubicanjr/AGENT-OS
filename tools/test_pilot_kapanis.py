"""D-270 sozlesme testleri (E1-E15): kimligi yazilmamis kartta kapanis. Offline; saglayici sahte, butun degerler uydurma."""
import os, sys, threading, unittest
from unittest.mock import patch

import office_pilot as pilot
import office_pilot_durdur as durdur
import test_office_pilot as ortak
import test_pilot_durdur as taban
import test_pilot_kurtarma as kur
from test_pilot_kurtarma import SID, SID_2, cevap

T, BITTI = taban.DurdurTests, ("exit", None, None)


class KapanisTests(unittest.TestCase):
    for ad in [a for a in dir(T) if not a.startswith(("test_", "__")) and a not in dir(unittest.TestCase)] + ["setUp"]:
        locals()[ad] = getattr(T, ad)
    del ad
    def kimliksiz(self, sonuc="submission_uncertain", task="GEN-01"):
        """Oturum saglayicida acildi, kimligi karta yazilamadi."""
        self.temiz()
        if task.startswith("GEN-R-"):
            self.gonder()
            self.surdur()
        def fetch(body=None, session=None):
            if session:  # inceleme gonderimi once ana gorevin cevabini okur
                return cevap()(session)
            if sonuc == "missing_session":
                return {}
            raise TimeoutError if sonuc == "submission_uncertain" else PermissionError
        self.gonder(task, fetch=fetch)
        card = pilot.card_for(task)
        self.assertEqual((card["state"], card["verification"], card["session_id"]), ("ON_HOLD", sonuc, None))
    def yanit(self, sonuc="terminated", sid=SID, task="GEN-01", **ek):
        """(kapanis kodu, kart, yeni gorev kabul edildi mi). Konsoldaki iki adim."""
        kod = self.kapat(task, sid=sid) if sonuc == "terminated" and not ek else self.gonder_kapanis(task, sonuc, sid, ek)
        try:
            yeni = self.gonder("GEN-YENI", "devin-" + "9" * 32)["state"] == "IN_PROGRESS"
        except pilot.Busy:
            yeni = False
        return kod, pilot.card_for(task)["verification"], yeni
    def gonder_kapanis(self, task, sonuc, sid, ek):
        govde = dict(ortak.close_body(task, sonuc, sid if sonuc == "terminated" else None), **ek)
        govde.pop("summary_sha256", None)
        kod, y = self.iste(govde)
        return self.iste(govde, y["approval"])[0] if kod == 200 else kod

    def test_e1_suren_oturum_kapanmaz(self):
        for sonuc in ("submission_uncertain", "missing_session", "access_denied"):
            for durum in (("running", "working", None), ("running", "finished", None), ("suspended", "user_request", None),
                          ("suspended", "inactivity", None), ("yeni_deger", None, None), (None, None, None)):
                with self.subTest(sonuc=sonuc, durum=durum):
                    self.kimliksiz(sonuc)
                    self.s.durum = durum
                    self.assertEqual(self.yanit(), (409, sonuc, False))
                    self.assertEqual(self.s.istekler, ["GET"])
    def test_e2_yanlis_kimlik_kapanmaz(self):
        an = self.s.acilis
        for ad, alan in (("bulunamadi", dict(kesinti={("GET", 1): 404})), ("baska oturum", dict(kimlik=SID_2)),
                         ("baska kurulus", dict(org="org-" + "b" * 32)), ("eski oturum", dict(acilis=an - 3600)),
                         ("sonraki oturum", dict(acilis=an + 3600)), ("zaman yok", dict(acilis=None)), ("zaman metin", dict(acilis="x"))):
            with self.subTest(ad=ad):
                self.kimliksiz()
                self.s.durum = BITTI
                for k, v in alan.items():
                    setattr(self.s, k, v)
                self.assertEqual(self.yanit(), (409, "submission_uncertain", False))
    def test_e3_bitmis_oturum_kapanir(self):
        for task, onek, durum in (("GEN-01", SID, "exit"), ("GEN-01", SID.replace("devin-", ""), "error"), ("GEN-R-01", kur.SID_R, "exit"), ("D205-KAP", SID, "exit")):
            for birim in (1, 1000):
                with self.subTest(task=task, sid=onek, birim=birim):
                    self.kimliksiz(task=task)
                    self.s.durum, self.s.acilis = (durum, None, None), self.s.acilis * birim
                    self.assertEqual(self.yanit(sid=onek, task=task), (200, "closed_terminated", True))
                    self.assertEqual(set(self.s.yollar), {("GET", durdur.onekli(onek))})  # DELETE ya da yeni oturum yok
                    self.assertEqual(pilot.card_for(task)["closure"]["provider_session_id"], onek)
    def test_e4_saglayiciya_ulasilamazsa_kapanmaz(self):
        for hata in (OSError("x"), TimeoutError("x"), 401, 403, 429, 500, b"{", b"[]"):
            with self.subTest(hata=repr(hata)):
                self.kimliksiz()
                self.s.durum = BITTI
                self.s.kesinti[("GET", 1)] = hata
                once = self.path.read_bytes()
                self.assertEqual(self.yanit(), (409, "submission_uncertain", False))
                self.assertEqual(self.path.read_bytes(), once)
                self.assertEqual(self.yanit()[:2], (200, "closed_terminated"))  # baglanti donunce ayni kart kapanir
        self.kimliksiz()
        with patch.dict(os.environ, DEVIN_API_KEY=""):
            self.assertEqual(self.yanit(), (409, "submission_uncertain", False))
        self.assertEqual(self.s.istekler, [])
    def test_e5_onay_arasinda_yeniden_okunur(self):
        self.kimliksiz()
        self.s.durum = BITTI
        govde = ortak.close_body("GEN-01", "terminated", SID)
        kod, y = self.iste(govde)
        self.assertEqual((kod, y.get("needs_confirm")), (200, True))
        self.s.durum = ("running", "working", None)
        self.assertEqual(self.iste(govde, y["approval"])[0], 409)
        self.assertEqual(pilot.card_for("GEN-01")["verification"], "submission_uncertain")
    def test_e6_beyan_denetimin_yerine_gecmez(self):
        self.kimliksiz()
        ek = dict(bitis=durdur.BEYAN, evidence_ref="durdur-beyan-GEN-01")
        self.assertEqual(self.yanit(**ek), (409, "submission_uncertain", False))
        self.s.durum = BITTI
        self.assertEqual(self.yanit(**ek), (200, "closed_terminated", True))
    def test_e7_kimlik_uyusmayan_kart(self):
        for durum, kod in ((("running", "working", None), 409), (BITTI, 200)):
            self.yeni()
            self.surdur(son=lambda session: dict(cevap("exit", None, None)(session), session_id=SID_2))
            self.assertEqual(pilot.card_for("GEN-01")["verification"], "session_mismatch")
            self.s.durum = durum
            self.assertEqual(self.yanit()[0], kod)
            self.assertEqual(self.yanit(sid=SID_2)[0], 409)  # karttakinden baska kimlik okunmaz, eskisi gibi ret
            self.assertNotIn(("GET", durdur.onekli(SID_2)), self.s.yollar)
    def test_e8_degismeyen_yollar(self):
        self.kimliksiz()  # D-252'de kabul edilen risk: not_created denetlenmez
        self.assertEqual(self.yanit("not_created"), (200, "closed_not_created", True))
        self.assertEqual(self.s.istekler, [])
        self.yeni()  # kimlikli kart: saglayici okunmaz
        self.surdur(son=cevap("suspended", "user_request", None))
        self.assertEqual((self.yanit(), self.s.istekler), ((200, "closed_terminated", True), []))
    def test_e9_servis_gunlugu(self):
        self.kimliksiz()  # denetim izi yazilir; anahtar ve kimlik yazilmaz
        self.yanit()
        satir = self.stderr.getvalue()
        self.assertIn("GEN-01 kapanis denetimi: get=200 durum=running", satir)
        self.assertFalse(SID in satir or taban.ANAHTAR in satir)

    def test_e10_ag_cagrisi_kilit_disinda(self):
        """Saglayici yanit vermeden once baska is parcacigi kilidi alir ve karti okur; iki adimda da."""
        self.kimliksiz()
        self.s.durum, oldu = BITTI, []
        def baska():
            if pilot.LOCK.acquire(timeout=3):
                try:
                    oldu.append(pilot.card_for("GEN-01")["task_id"])
                finally:
                    pilot.LOCK.release()
        def yavas(yontem):
            t = threading.Thread(target=baska, daemon=True)
            t.start()
            t.join(5)
        self.s.once = yavas
        self.assertEqual(self.kapat(sid=SID), 200)
        self.assertEqual((oldu, self.s.istekler), (["GEN-01"] * 2, ["GET"] * 2))
    def test_e11_okuma_surerken_degisen_kart(self):
        self.addCleanup(durdur.SURUYOR.clear)
        for adim in (1, 2):
            with self.subTest(durum="durdurma basladi", adim=adim):
                self.kimliksiz()
                self.s.durum = BITTI
                self.s.once = lambda y: self.s.istekler.count(y) == adim and durdur.SURUYOR.add(SID)
                govde = ortak.close_body("GEN-01", "terminated", SID)
                kod, y = self.iste(govde)
                if adim == 2:
                    kod, y = self.iste(govde, y["approval"])
                self.assertEqual((kod, y), (409, dict(error="closure_conflict", tail=durdur.RET["durdurma_suruyor"])))
                self.assertEqual(pilot.card_for("GEN-01")["verification"], "submission_uncertain")
            with self.subTest(durum="kart kapandi", adim=adim):
                self.kimliksiz()
                self.s.durum = BITTI
                diger = ortak.close_body("GEN-01", "not_created", None)
                self.s.once = lambda y: self.s.istekler.count(y) == adim and pilot.close_task(diger, True)
                govde = ortak.close_body("GEN-01", "terminated", SID)
                kod, y = self.iste(govde)
                if adim == 2:
                    kod, y = self.iste(govde, y["approval"])
                self.assertEqual((kod, y), (409, dict(error="closure_conflict", tail=durdur.RET["kart_degisti"])))
                self.assertEqual(pilot.card_for("GEN-01")["verification"], "closed_not_created")
        self.kimliksiz()  # ilk fazda denetlenmemis kart, kilit altinda denetim isterse kapanmaz
        self.assertEqual(durdur.engel(ortak.close_body("GEN-01", "terminated", SID), None), "denetim_yok")
    def test_e12_gunluk_kaydi_yok(self):
        self.kimliksiz()
        self.s.durum = BITTI
        govde, once, oku = ortak.close_body("GEN-01", "terminated", SID), self.path.read_bytes(), pilot.events
        ret = (409, dict(error="closure_conflict", tail=durdur.RET["kayit_yok"]))
        with patch.object(pilot, "events", lambda: [e for e in oku() if e.task_id != "GEN-01"]):
            self.assertEqual(self.iste(govde), ret)
        self.assertIn("GEN-01 kapanis denetimi: get=yok durum=yok zaman=yok kayit_yok", self.stderr.getvalue())
        self.assertEqual(self.iste(dict(govde, task_id="GEN-YOK")), ret)  # kart da yok
        self.assertEqual((self.s.istekler, self.path.read_bytes()), ([], once))
        self.s.durum = ("running", "working", None)  # diger retler bu metni almaz
        self.assertEqual(self.iste(govde), (409, dict(error="closure_conflict")))
        self.s.durum = BITTI  # kayit yeniden okununca ayni kart kapanir
        self.assertEqual(self.yanit()[:2], (200, "closed_terminated"))

    def izli(self, durum=BITTI):
        """Durdurma gonderildi, bitisi gorulmedi, izleyici session_mismatch yazdi, servis yeniden acildi."""
        self.yeni()
        self.s.kesinti.update({("GET", n): OSError("x") for n in (2, 3, 4)})
        self.assertTrue(self.dur()["gonderildi"])
        self.surdur(son=lambda session: dict(cevap("exit", None, None)(session), session_id=SID_2))
        self.unut()
        self.s.durum = durum
        self.s.kesinti.clear()
        self.s.istekler.clear()
        with durdur.KILIT:
            self.assertTrue(durdur.kayit("GEN-01")["gonderildi"])
    def test_e13_durdurma_izi_dogrulanmis_bitisi_engellemez(self):
        self.izli()
        self.assertEqual((self.yanit(), self.s.istekler), ((200, "closed_terminated", True), ["GET"] * 2))
        self.izli(("running", "working", None))
        self.assertEqual(self.yanit(), (409, "session_mismatch", False))
        self.izli()  # dogrulanan bitis, o arada degisen kartin yerine gecmez
        govde = ortak.close_body("GEN-01", "terminated", SID)
        denetim = durdur.denetle(govde)
        self.assertEqual((denetim[1], durdur.engel(govde, denetim)), ("", False))
        self.assertEqual(durdur.engel(govde, ((dict(denetim[0][0], state="DONE"), denetim[0][1]), "")), "kart_degisti")
        self.yeni()  # onceki surecten kalan kart: ayni kural
        self.surdur(son=lambda session: dict(cevap("exit", None, None)(session), session_id=SID_2))
        self.s.durum = BITTI
        with patch.object(durdur, "ACILIS", "2999-01-01T00:00:00Z"):
            self.assertTrue(durdur.onceki_surec(pilot.card_for("GEN-01")))
            self.assertEqual(self.yanit(), (200, "closed_terminated", True))
    def test_e14_bitisi_gorulmeyen_kimlikli_kart(self):
        """Denetim kapsami disi: D-254 kurali ayni, yalniz ret nedeni yazilir."""
        self.yeni()
        self.s.kesinti.update({("GET", n): OSError("x") for n in (2, 3, 4)})
        self.dur()
        self.surdur(son=cevap("suspended", "user_request", None))
        self.s.istekler.clear()
        self.assertEqual(self.iste(ortak.close_body("GEN-01", "terminated", SID)),
                         (409, dict(error="closure_conflict", tail=durdur.RET["bitis_gorulmedi"])))
        self.assertEqual(self.s.istekler, [])
        self.assertEqual(self.kapat(bitis=durdur.BEYAN), 200)
    def test_e15_istisna_tipi_gunlukte(self):
        def satir():
            return [x for x in self.stderr.getvalue().splitlines() if "kapanis denetimi" in x][-1]
        for hata, ad in ((TimeoutError(SID + taban.ANAHTAR), "TimeoutError"), (ConnectionResetError("x"), "ConnectionResetError"),
                         (b"{", "JSONDecodeError")):
            with self.subTest(ad=ad):
                self.kimliksiz()
                self.s.kesinti[("GET", 1)] = hata
                self.assertEqual(self.kapat(sid=SID), 409)
                self.assertTrue(satir().endswith("dogrulanamadi istisna=" + ad), satir())
        self.kimliksiz()
        with patch.dict(os.environ, DEVIN_API_KEY=""):
            self.assertEqual(self.kapat(sid=SID), 409)
        self.assertTrue(satir().endswith("istisna=PermissionError"))
        self.assertEqual(self.kapat(sid=SID), 409)  # istisna yoksa alan yazilmaz
        self.assertTrue(satir().endswith("dogrulanamadi"))
        self.assertFalse(SID in self.stderr.getvalue() or taban.ANAHTAR in self.stderr.getvalue())


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(KapanisTests))
    if result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses:
        for _ in range(result.testsRun):
            print("[OK] test_pilot_kapanis")
    raise SystemExit(0 if result.wasSuccessful() else 1)
