"""D-264 sozlesme testleri: durdurma izi yeniden acilista kalir (I1-I6), gonderim hatasinin metni (G1-G5). Offline; saglayici sahte."""
import json, os, sys, unittest
from functools import partial
from unittest.mock import patch

import office_control as control
import office_pilot as pilot
import office_pilot_durdur as durdur
import office_pilot_durum as durum
import test_pilot_durdur as dd
import test_pilot_kurtarma as kur
from test_pilot_durdur import CALISIR, CIKTI, SHA, SID, cevap

D, UYUR, CIKTILI = dd.DurdurTests, ("suspended", "user_request", None), ("exit", None, CIKTI)
KESIN, BILINMIYOR = "Gönderilmedi", "Gönderildi mi bilinmiyor. Yeniden göndermeyin"


class IzTests(unittest.TestCase):
    for ad in [a for a in dir(D) if not a.startswith(("test_", "__")) and a not in dir(unittest.TestCase)] + ["setUp"]:
        locals()[ad] = getattr(D, ad)
    del ad
    def iz(self, task="GEN-01"):
        return control.token_dir() / "pilot-durdur" / pilot.journal_id() / task
    def yarim(self, sonra, task="GEN-01"):
        """DELETE saglayiciya ulasti; surec yanit gelmeden oldu. Doner: ayni gunlukle yeni surec."""
        self.yeni(task)
        self.s.sonra = sonra
        class Oldu(BaseException):
            ulasti = True
        def oldur(yontem):
            if yontem == "DELETE":
                self.iz_vardi = self.iz(task).exists()
                self.s.durum = sonra
                raise Oldu
        self.s.once = oldur
        govde = self.govde(task)
        onay = self.onay(govde)
        with self.assertRaises(Oldu):
            self.iste(govde, onay)
        self.s.once = lambda yontem: None
        self.unut()
        self.bellek_sil()
        self.assertEqual(self.s.sil(), 1)
    def stop(self, task="GEN-01"):
        return durdur.alanlar(pilot.card_for(task)).get("stop")
    def gonderim(self, onayli=True, **ek):
        govde = dict(kind="pilot", decision_id="D-209", task_id="GEN-01", task_text="soru", acu=1, **ek)
        def iste(**k):
            return control.run_intent("pilot", dict(govde, **k), pairing=self.pairing, session=self.session)
        kod, yanit = iste()
        if not onayli or kod != 200:
            return kod, yanit
        return lambda: iste(confirm=True, approval=yanit["approval"])
    def sahte(self, sonuc=None):
        def fetch(body=None, session=None):
            self.post += 1
            if self.sonuc:
                raise self.sonuc
            return dict(session_id=SID)
        self.sonuc = sonuc
        if isinstance(pilot.submit_general, partial):
            return
        for p in (patch.object(pilot, "submit_general", partial(pilot.submit_general, fetch=fetch)), patch.object(pilot, "_izle")):
            p.start()
            self.addCleanup(p.stop)

    def test_i1_yanitsiz_durdurma_yeniden_acilista_gorunur(self):
        for sonra in (CALISIR, UYUR, ("exit", None, None), CIKTILI):
            for acilis in ("0000", "9999"):  # gorev bu surecten sonra ya da once basladi
                with self.subTest(sonra=sonra[:2], acilis=acilis), patch.object(durdur, "ACILIS", acilis):
                    self.yarim(sonra)
                    self.assertTrue(self.iz_vardi)
                    self.assertTrue(self.stop()["gonderildi"])
                    self.bekle_(self.stop(), "belirsiz", "saglayici", bitti=False)
                    if sonra != CALISIR:
                        self.surdur(son=cevap(*sonra))
                        self.bekle_(self.stop(), *(("sonuc_geldi", "karar") if sonra is CIKTILI else ("belirsiz", "saglayici")), gonderildi=True)
                    if sonra is not CIKTILI:
                        self.unut()  # kapanis kapisi karti ekran okumadan da gorur
                        self.assertEqual((self.kapat(), self.s.sil()), (409, 1))
    def test_i2_durdurulmamis_kartta_yanlis_alarm_yok(self):
        self.acl_sahte()
        with patch.object(durdur, "ACILIS", "9999"):
            for son in (None, cevap()):
                self.yeni()
                if son:
                    self.surdur(son=son)
                self.unut()
                self.assertEqual(durdur.alanlar(pilot.card_for("GEN-01")), {})
            self.yeni()  # sonuc hazirdi: DELETE gitmedi
            self.iz().parent.mkdir(parents=True)
            self.s.durum = ("running", "finished", CIKTI)
            self.dur()
            self.assertEqual((self.s.sil(), self.iz().exists()), (0, False))
            self.yeni()  # ilk okuma dustu: DELETE gitmedi
            self.iz().parent.mkdir(parents=True)
            self.s.kesinti[("GET", 1)] = OSError("x")
            self.dur()
            self.unut()
            self.assertEqual((self.s.sil(), self.iz().exists(), self.stop()), (0, False, None))
    def test_i3_iz_yazilamazsa_durdurma_yine_gider(self):
        self.yeni()
        (control.token_dir() / "pilot-durdur").write_text("dizin degil")
        self.bekle_(self.dur(), "durduruldu", "kapat")
        self.assertEqual(self.s.sil(), 1)
        self.assertIn("iz_yazilamadi", self.stderr.getvalue())
    def test_i4_iz_gunluge_ve_sirra_dokunmaz(self):
        self.yarim(CALISIR)
        once, metin = self.path.read_bytes(), self.iz().read_text("ascii")
        self.assertRegex(metin, r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ\n$")
        self.stop()
        self.dur()  # ikinci deneme ayni izi kullanir
        self.assertEqual((self.path.read_bytes(), self.iz().read_text("ascii"), self.s.sil()), (once, metin, 2))
        self.iz().write_bytes(b"")  # yarim yazilmis iz de izdir
        self.unut()
        self.assertTrue(self.stop()["gonderildi"])
        self.iz().rename(self.iz().with_name("GEN-02"))  # baska gorevin izi bu karti etkilemez
        self.unut()
        self.assertIsNone(self.stop())
    def test_i5_yeniden_deneme_bitisi_okur_ve_kapatir(self):
        self.yarim(UYUR)
        self.surdur(son=cevap(*UYUR))
        self.s.durum = ("exit", None, None)
        self.bekle_(self.dur(), "durduruldu", "kapat", gonderildi=True)
        self.assertEqual((self.s.sil(), self.kapat()), (1, 200))
    def test_i6_durdurulan_inceleme_ve_calisma_durumu(self):
        self.yarim(UYUR, "GEN-R-01")
        self.assertTrue(durdur.alanlar(pilot.card_for("GEN-01")).get("stop_review"))
        self.yarim(CALISIR)
        card, hedef, _ = pilot.lookup("GEN-01")
        with patch.object(durum, "DURDU", -1):  # okuma durdu: ofisi kapatma onerilmez
            self.assertNotIn("OFIS_KAPAT", " ".join(durum.satirlar(card, hedef, self.stop())))

    def test_g1_claimden_onceki_hata_kesin(self):
        self.temiz()
        self.sahte()
        with patch.object(pilot, "remote_master_sha", side_effect=ValueError("remote_sha_unavailable")):
            kod, yanit = self.gonderim()()
        self.assertEqual((kod, yanit["error"], self.post), (503, "pilot_unavailable", 0))
        self.assertTrue(yanit["tail"].startswith(KESIN), yanit)
        self.assertEqual((pilot.card_for("GEN-01"), list(self.root.glob("*.claim"))), (None, []))
        self.assertEqual((self.gonderim()()[0], self.post), (200, 1))
    def test_g2_claimden_sonraki_hata_belirsiz(self):
        for ad, post in (("append_card", 0), ("record", 1)):
            with self.subTest(ad=ad):
                self.temiz()
                self.sahte()
                gonder = self.gonderim()
                with patch.object(pilot, ad, side_effect=OSError("disk")):
                    kod, yanit = gonder()
                self.assertEqual((kod, self.post), (503, post))
                self.assertTrue(yanit["tail"].startswith(BILINMIYOR), yanit)
                self.assertEqual(len(list(self.root.glob("*.claim"))), 1)
    def test_g3_sahipsiz_rezervasyon_belirsiz(self):
        self.temiz()
        self.sahte()
        gonder = self.gonderim()
        (self.root / "GEN-01.claim").write_text(SHA + "\n")
        kod, yanit = gonder()
        self.assertEqual((kod, self.post), (503, 0))
        self.assertTrue(yanit["tail"].startswith(BILINMIYOR), yanit)
        kod, yanit = self.gonderim(onayli=False)  # onaydan onceki istek: bu istek gitmedi, oncekisi bilinmiyor
        self.assertEqual(kod, 503)
        self.assertTrue(yanit["tail"].startswith("Bu istek gönderilmedi.") and "bilinmiyor" in yanit["tail"], yanit)
    def test_g4_saglayici_hatasi_kart_birakir(self):
        for hata, karar in ((OSError("ag"), "submission_uncertain"), (PermissionError("api_unavailable"), "api_unavailable")):
            self.temiz()
            self.sahte(hata)
            kod, yanit = self.gonderim()()
            self.assertEqual((kod, yanit["card"]["verification"], self.post), (200, karar, 1))
    def test_g5_kapanis_hatasina_gonderim_metni_eklenmez(self):
        self.yeni()
        govde = self.govde()
        with patch.object(pilot, "locked", side_effect=OSError("x")):
            self.assertEqual(self.iste(govde), (503, {"error": "pilot_unavailable"}))


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(IzTests))
    if result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses:
        for _ in range(result.testsRun):
            print("[OK] test_pilot_iz")
    raise SystemExit(0 if result.wasSuccessful() else 1)
