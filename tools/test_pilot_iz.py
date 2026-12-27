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
        govde = dict(kind="pilot", decision_id="D-209", task_id="GEN-01", task_text="soru", acu=1)
        govde.update(ek)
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
        for son in (("suspended", "user_request", None), ("exit", None, None), ("error", None, None)):  # izsiz yeniden acilis
            with self.subTest(son=son), patch.object(durdur, "ACILIS", "9999"):
                self.yarim(son), self.izsiz(), self.surdur(son=cevap(*son)), self.unut()
                self.assertEqual((self.kapat(), self.s.sil()), (409, 1))  # beyansiz kapanis yine reddedilir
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
    def test_g7_sahipsiz_claim_sha_al_yolunu_erisilmez_kilar(self):
        self.temiz()  # O-1 kaniti: sahipsiz claim scan'de 503 verir, sha_al hic cagrilmaz; cift ariza erisilmez
        self.sahte()
        (self.root / "GEN-01.claim").write_text(SHA + "\n")
        with patch.object(pilot, "remote_master_sha", side_effect=ValueError("x")) as sha_al:
            kod, yanit = self.gonderim()
        self.assertEqual((kod, yanit["error"], sha_al.call_count), (503, "pilot_unavailable", 0))
        self.assertIn("bilinmiyor", yanit["tail"])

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
    def test_g6_gecersiz_girdi_400_gonderilmedi(self):
        self.temiz()
        self.sahte()
        sonuc = self.gonderim(task_text="soru --8< enjeksiyon")
        kod, yanit = sonuc if isinstance(sonuc, tuple) else sonuc()
        self.assertEqual((kod, yanit["tail"]), (400, "Gönderilmedi: görev metni ya da ACU değeri kabul edilmedi, sağlayıcıya istek gitmedi. "
                                               "Metni değiştirin; içinde --8< ya da >8-- ayracı olamaz."))
        self.assertTrue("Metni değiştirin" in yanit["tail"] and "yeniden gönder" not in yanit["tail"], yanit)
        self.assertEqual((self.post, list(self.root.glob("*.claim"))), (0, []))
        with patch.object(pilot, "submit_general", side_effect=ValueError("bad_general_submission")):  # isaretsiz: kesinlik yok
            kod, yanit = self.gonderim()()
        self.assertEqual(kod, 503)
        self.assertTrue(yanit["tail"].startswith(BILINMIYOR), yanit)
    def test_i8_gecici_iz_hatasi_sonuca_yazilmaz(self):
        from pathlib import Path as P
        self.yeni()
        durdur.SONUC.pop("GEN-01", None)
        gercek, durum = P.lstat, {"bozuk": True}
        def sahte(kendi, *a, **k):
            if durum["bozuk"] and "pilot-durdur" in str(kendi):
                raise OSError("gecici")
            return gercek(kendi, *a, **k)
        with patch.object(P, "lstat", sahte):
            ilk = durdur.kayit("GEN-01")
        self.assertEqual((ilk.get("durum"), ilk.get("gonderildi")), ("belirsiz", True))  # fail-closed doner
        self.assertNotIn("GEN-01", durdur.SONUC)  # ama kalici yazilmaz
        self.assertEqual(durdur.kayit("GEN-01"), {})  # hata gecince kart temiz: engel kalmaz
    def test_i9_gecici_hata_denemeyi_kalici_belirsiz_yapmaz(self):
        self._gecici_deneme(iz_var=False)
        ent = durdur.SONUC.get("GEN-01") or {}
        self.assertFalse(ent.get("gonderildi"), ent)  # DELETE hic gitmedi: kalici gonderildi yazilamaz

    def _gecici_deneme(self, iz_var):
        """Gecici lstat hatasi altinda erken biten durdurma denemesi kosar; patch'i ve sonucu dondurur."""
        from pathlib import Path as P
        self.yeni()
        durdur.SONUC.pop("GEN-01", None)
        if iz_var:  # onceki surec DELETE gonderdi: iz diskte VAR
            (iz := self.iz()).parent.mkdir(parents=True, exist_ok=True) or iz.write_text("2026-01-01T00:00:00Z\n")
        gercek = P.lstat
        def sahte(kendi, *a, **k):
            if "pilot-durdur" in str(kendi):
                raise OSError("gecici")
            return gercek(kendi, *a, **k)
        self.s.once = lambda yontem: (_ for _ in ()).throw(OSError("ag")) if yontem == "GET" else None
        with patch.object(P, "lstat", sahte):
            self.assertEqual(self.dur()["durum"], "belirsiz")  # iz okunamadikca ekran fail-closed
        self.s.once = lambda yontem: None
        self.assertEqual(self.s.istekler, ["GET"])  # deneme gercekten kostu; DELETE hic gitmedi

    def test_i10_iz_varsa_erken_biten_gecici_deneme_unutturmaz(self):
        self._gecici_deneme(iz_var=True)
        son = durdur.kayit("GEN-01")  # hata gecti: disk yeniden okunur
        self.assertEqual((son.get("durum"), son.get("gonderildi")), ("belirsiz", True))  # gonderilmis DELETE unutulmaz

    def test_i11_iz_yoksa_erken_biten_gecici_deneme_karti_kilitlemez(self):
        self._gecici_deneme(iz_var=False)
        self.assertEqual(durdur.kayit("GEN-01"), {})  # hic gonderilmemis ve izsiz kart temiz: engel kalmaz

    def test_i12_delete_gercekten_gittiyse_kalici(self):
        from pathlib import Path as P
        for iz_var in (False, True):
            with self.subTest(iz_var=iz_var):
                self.yeni()
                durdur.SONUC.pop("GEN-01", None)
                if iz_var:
                    iz = self.iz()
                    iz.parent.mkdir(parents=True, exist_ok=True) or iz.write_text("2026-01-01T00:00:00Z\n")
                self.dur()  # tam akis: DELETE gercekten gider
                son = durdur.SONUC.get("GEN-01") or {}
                self.assertTrue(son.get("gonderildi"), son)  # kalici girdi korunur

    def test_i7_journal_bozuksa_kayit_iz_yok_doner(self):
        self.yeni()
        with patch.object(pilot, "journal", side_effect=ValueError("isolated_journal_required")):
            self.assertEqual(durdur.kayit("GEN-01"), {})

    def test_g5_kapanis_hatasina_gonderim_metni_eklenmez(self):
        self.yeni()
        govde = self.govde()
        with patch.object(pilot, "locked", side_effect=OSError("x")):
            self.assertEqual(self.iste(govde), (503, {"error": "pilot_unavailable"}))

    def test_i13_gecici_hata_erken_bitis_200_ve_iz_korunur(self):
        from pathlib import Path as P
        orig = P.lstat
        for hata, beklenen in ((404, "bulunamadi"), (401, "yetki_yok"), (429, "hiz_siniri"), (TimeoutError("x"), "ulasilamadi")):
            with self.subTest(iz_var=False, beklenen=beklenen):
                self.yeni()
                durdur.SONUC.pop("GEN-01", None)
                say = {"n": 0}
                def gecici(yol, *a, **kw):
                    if "pilot-durdur" in str(yol):
                        say["n"] += 1
                        if say["n"] == 1: raise PermissionError("gecici")
                    return orig(yol, *a, **kw)
                self.s.kesinti[("GET", 1)] = hata
                govde = self.govde()
                onay = self.onay(govde)
                with patch.object(P, "lstat", gecici):
                    kod, yanit = self.iste(govde, onay)
                self.assertEqual((kod, yanit["stop"]["durum"], yanit["stop"]["gonderildi"]), (200, beklenen, False))
                self.assertNotIn("GEN-01", durdur.SONUC)
        self.yeni()  # oturum zaten bitmis + gecici iz hatasi: yanit bitisi yutmaz
        durdur.SONUC.pop("GEN-01", None)
        self.s.durum, say["n"] = self.s.sonra, 0
        govde = self.govde()
        onay = self.onay(govde)
        with patch.object(P, "lstat", gecici):
            stop = self.iste(govde, onay)[1]["stop"]
        self.assertEqual((stop["durum"], stop["bitti"], stop["gonderildi"], self.s.sil()), ("zaten_bitmis", True, False, 0))
        self.yeni()
        durdur.SONUC.pop("GEN-01", None)
        iz = self.iz()
        iz.parent.mkdir(parents=True, exist_ok=True)
        iz.write_text("2026-01-01T00:00:00Z\n")
        say = {"n": 0}
        def gecici2(yol, *a, **kw):
            if "pilot-durdur" in str(yol):
                say["n"] += 1
                if say["n"] == 1: raise PermissionError("gecici")
            return orig(yol, *a, **kw)
        self.s.kesinti[("GET", 1)] = 404
        govde = self.govde()
        onay = self.onay(govde)
        with patch.object(P, "lstat", gecici2):
            kod, yanit = self.iste(govde, onay)
        self.assertEqual((kod, yanit["stop"]["durum"], yanit["stop"]["gonderildi"]), (200, "belirsiz", True))

    def test_i14_stop_review_deneme_sururken_dusmez(self):
        self.yeni()
        rk = durdur.review.kimlik("GEN-01")
        rsid = "devin-" + "9" * 32
        durdur.SONUC[rk] = dict(durum="ulasilamadi", gonderildi=False, bitti=False, cikti=False)
        durdur.SURUYOR.add(rsid)
        try:
            with patch.object(pilot, "card_for", side_effect=lambda t: {"task_id": rk, "session_id": rsid} if t == rk else pilot.lookup(t)[0]):
                self.assertTrue(durdur.alanlar(pilot.lookup("GEN-01")[0]).get("stop_review"))
        finally:
            durdur.SURUYOR.discard(rsid)
            durdur.SONUC.pop(rk, None)

    def test_i15_kesin_red_yeniden_acilista_kalir(self):
        for kod, ad in ((401, "yetki_yok"), (403, "yetki_yok"), (429, "hiz_siniri")):
            with self.subTest(kod=kod):
                self.yeni()
                self.s.del_kod, self.s.sonra = kod, CALISIR
                for tur in (1, 2):  # iki deneme de reddedildi
                    self.assertEqual(self.dur()["durum"], ad)
                    self.unut()
                    self.bekle_(self.stop(), ad, "saglayici", gonderildi=True, bitti=False)
                    self.surdur(son=cevap(*UYUR)) if tur == 2 else None
                self.assertEqual((self.kapat(), self.s.sil()), (409, 2))  # red bilgisi kapanis kapisini acmaz
        self.yeni()  # red, sonra yaniti gelmeyen deneme: eski red gosterilmez
        self.s.del_kod, self.s.sonra = 403, CALISIR
        self.dur()
        self.s.kesinti[("DELETE", 2)] = OSError("x")
        self.dur()
        self.unut()
        self.bekle_(self.stop(), "belirsiz", "saglayici", gonderildi=True)
        self.dur()  # belirsiz denemeden sonraki red, oncekini kesinlestirmez
        self.unut()
        self.bekle_(self.stop(), "belirsiz", "saglayici", gonderildi=True)
    def test_i16_bozuk_iz_belirsizdir(self):
        self.yarim(CALISIR)
        for ham in (b"red=yetki_yok\n", b"\xff", b"2026-01-01T00:00:00Z\nred=baska\n",
                    b"2026-01-01T00:00:00Z\nred=baska\ntekrar\nred=yetki_yok\n", b"2026-01-01T00:00:00Z\nred=yetki_yok\n" * 2, b"x" * 9999):
            self.iz().write_bytes(ham)
            self.unut()
            self.bekle_(self.stop(), "belirsiz", "saglayici", gonderildi=True)
    def test_i17_yazilamayan_iz_uyarir_ve_sonradan_yazilir(self):
        self.yeni()
        self.s.sonra = CALISIR
        engel = control.token_dir() / "pilot-durdur"
        engel.write_text("dizin degil")
        self.assertTrue(self.dur()["iz_yok"])
        self.assertTrue(self.stop()["iz_yok"])  # ariza surdukce her okumada uyarir
        self.assertEqual(self.s.sil(), 1)
        engel.unlink()
        self.assertNotIn("iz_yok", self.stop())  # ariza gecti: iz yazildi
        self.unut()
        self.bekle_(self.stop(), "belirsiz", "saglayici", gonderildi=True)
        self.yeni()  # redden sonra "tekrar" yazilamadi: eski red kalici kalmaz
        self.s.del_kod, self.s.sonra = 403, CALISIR
        self.dur()
        gercek = durdur.iz_ekle
        def bozuk(path, kip, metin):
            if metin == "tekrar\n":
                raise OSError("disk")
            return gercek(path, kip, metin)
        self.s.kesinti[("DELETE", 2)] = OSError("x")
        with patch.object(durdur, "iz_ekle", bozuk):
            self.assertTrue(self.dur()["iz_yok"])
        self.assertNotIn("iz_yok", self.stop())
        self.unut()
        self.bekle_(self.stop(), "belirsiz", "saglayici")
    def test_i20_belirsiz_denemeyi_sonraki_red_gizlemez(self):
        for ariza in ("yazilamadi", "okunamadi"):
            with self.subTest(ariza=ariza):
                self.yeni()
                self.s.sonra = CALISIR
                if ariza == "yazilamadi":  # ilk denemenin izi yok, yaniti da gelmedi
                    self.s.kesinti[("DELETE", 1)] = OSError("x")
                    with patch.object(durdur, "iz_ekle", side_effect=OSError("disk")):
                        durdur.uygula(pilot.card_for("GEN-01"))
                    self.s.del_kod = 403
                    durdur.uygula(pilot.card_for("GEN-01"))
                else:  # ilk deneme reddedildi; ikinci denemede iz okunamadi ve yanit gelmedi
                    self.s.del_kod = 403
                    self.dur()
                    self.s.kesinti[("DELETE", 2)] = OSError("x")
                    with patch.object(durdur, "iz_oku", return_value=None):
                        self.dur()
                self.assertEqual(self.s.sil(), 2)
                self.unut()
                self.bekle_(self.stop(), "belirsiz", "saglayici", gonderildi=True)
    def test_i18_izin_durdurmadan_sonra_yeniden_denenir(self):
        self.yeni()
        self.s.sonra = CALISIR
        kok, sira, ariza = control.token_dir() / "pilot-durdur", [], [True]
        def koru(d):
            sira.append((d, self.s.sil()))
            if ariza[0]:
                raise OSError("acl")
        with patch.object(control, "_is_nt", lambda: True), patch.object(control, "protect_directory", koru), \
                patch.object(control, "win_acl_verify_many", lambda yollar, owner: not yollar), patch.object(durdur, "IZIN", set()):
            self.dur()
            self.assertEqual(sira, [(kok, 1), (self.iz().parent, 1)])  # yeni dizinde de once DELETE
            self.assertIn("iz_izni_kurulamadi", self.stderr.getvalue())
            ariza[0], sira[:] = False, []
            self.dur()
            self.assertEqual(sira, [(kok, 2), (self.iz().parent, 2)])
            sira.clear()
            self.dur()
            self.assertEqual((sira, self.s.sil()), ([], 3))  # kurulduysa yeniden PowerShell acilmaz
    def test_i19_gercek_dizin_izni_onarilir(self):
        self.yeni()
        self.s.del_kod, self.s.sonra = 403, CALISIR
        self.iz().parent.mkdir(parents=True)  # izni hic kurulmamis dizinler
        with patch.object(durdur, "IZIN", set()):
            self.dur()
            yollar = [self.iz().parents[1], self.iz().parent]
            self.assertEqual(durdur.IZIN, set(yollar) if os.name == "nt" else set())
            self.assertTrue(os.name != "nt" or control.win_acl_verify_many(yollar, owner=True))
        self.unut()
        self.bekle_(self.stop(), "yetki_yok", "saglayici", gonderildi=True)  # onarim izi okunmaz yapmaz
    def test_i21_iz_hic_yazilamadan_yeniden_acilis_kapanisi_acmaz(self):
        for son in (CALISIR, UYUR, ("suspended", "user_request", None), ("exit", None, None), ("error", None, None)):
            with self.subTest(son=son[:2]):
                self.yeni()
                engel = control.token_dir() / "pilot-durdur"
                engel.write_text("dizin degil")
                self.s.sonra, self.s.kesinti[("DELETE", 1)] = CALISIR, OSError("x")
                self.assertTrue(self.dur()["iz_yok"])
                if son != CALISIR:
                    self.surdur(son=cevap(*son))
                self.unut()
                with patch.object(durdur, "ACILIS", "9999"):
                    self.assertEqual(self.kapat(), 409)  # ariza suruyor
                    engel.unlink(), self.unut()  # ariza gecti: iz hic yok, bellek bos
                    self.assertEqual((durdur.kayit("GEN-01"), self.kapat(), self.s.sil()), ({}, 409, 1))


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(IzTests))
    if result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses:
        for _ in range(result.testsRun):
            print("[OK] test_pilot_iz")
    raise SystemExit(0 if result.wasSuccessful() else 1)
