"""D-276 sozlesme testleri (E1-E7): saglayici metninin yalniz ekran kopyasi maskelenir. Offline; butun degerler uydurma, calisirken birlestirilir."""
import base64
import json
import os
import unittest
from hashlib import sha256
from unittest.mock import patch

import office_control as control
import office_pilot as pilot
import office_pilot_review as review
import redaction
import test_pilot_inceleme as inc

UYDURMA = "Uydurma" + "0123456789"
_B = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b"=").decode()
SK, JWT = "sk-" + UYDURMA, _B({"alg": "HS256"}) + "." + _B({"sub": "uydurma"}) + "." + "Uyd0rma_imza-" * 3
MARK = "[ENV:REDACTED]"
GIZLI = {"sk": SK, "jwt": JWT, "password=": "password=" + UYDURMA, "api_key:": "api_key: " + UYDURMA, "json": '{"client_secret": "%s"}' % UYDURMA,
         "parola": "Parola: " + UYDURMA, "şifre": "şifre=" + UYDURMA + ",kuyruk9", "tırnaklı": 'şifre: "iki kelime %s"' % UYDURMA,
         "API anahtarı": "API anahtarı: " + UYDURMA, "url": "postgres://ali:" + UYDURMA + "@localhost/db", "ghp": "ghp_" + UYDURMA}
DUZ = ("42 kontrol", "Sonuç 48.\r\n\ttools/office_pilot.py:519 · " + "a" * 40 + "\n\n  sha256 " + "0f" * 32 + "  \n", "token sayısı: 1200; şifre: gerekli değil",
       "GEN-20261224-0001 · devin-" + "0f" * 16 + " · https://github.com/o/r/pull/113?tab=files", "Kırk sekiz dosya. 😀 ğüşıöç", "ali@example.com 0532 000 11 22")


class EkranTests(unittest.TestCase):
    setUp, bitir, ana = inc.IncelemeTests.setUp, inc.IncelemeTests.bitir, inc.IncelemeTests.ana

    def kart(self, ozet):
        self.sag.ozet[inc.ANA_SID] = ozet
        return self.ana()

    def oku(self):
        return pilot.detail("GEN-01", fetch=lambda session: self.sag(session=session), ci=lambda sha: {})

    def test_e1_ozet_ekranda_maskeli_sha_ham(self):
        ham = "Sonuç 42.\n" + "\n".join(GIZLI.values()) + "\nson satır"
        card, once = self.kart(ham), self.path.read_bytes()
        det = self.oku()
        self.assertTrue(det.get("maskeli"))
        for ad, deger in GIZLI.items():
            self.assertNotIn(deger, det["summary"], ad)
        self.assertNotIn("Uydurma0", json.dumps(det, ensure_ascii=False))
        self.assertNotIn(JWT.split(".")[2], det["summary"])
        self.assertNotIn("kuyruk9", det["summary"])
        self.assertTrue(det["summary"].startswith("Sonuç 42.\n") and det["summary"].endswith("\nson satır"))
        self.assertEqual(det["summary_sha256"], sha256(ham.encode("utf8")).hexdigest())
        self.assertEqual(det["summary_sha256"], card["summary_sha256"])
        self.assertEqual(self.path.read_bytes(), once)

    def test_e2_maskeli_ozetle_kabul_ham_sha_ile_kapanir(self):
        ham = "Anahtar " + SK
        self.kart(ham)
        det, (card, target, _) = self.oku(), pilot.lookup("GEN-01")
        self.assertTrue(det.get("maskeli"))
        govde = dict(task_id="GEN-01", journal_id=target["journal_id"], event_seq=target["event_seq"], event_sha256=target["event_sha256"],
                     source_sha=card["source_sha"], summary_sha256=det["summary_sha256"], outcome="accepted", detail_nonce=det["detail_nonce"], _approval="a" * 32)
        sahte = dict(govde, summary_sha256=sha256(det["summary"].encode("utf8")).hexdigest())
        self.assertFalse(pilot.close_task_review(sahte, False))  # maskeli kopyanin ozeti kapanis kaniti degildir
        self.assertEqual(pilot.close_task_review(govde, True)["verification"], "closed_accepted")
        self.assertNotIn(SK.encode(), self.path.read_bytes())
        kapali = self.oku()
        self.assertTrue(kapali.get("maskeli") and SK not in kapali["summary"])

    def test_e3_gizli_deger_yoksa_bayt_ayni(self):
        ham = "\n".join(DUZ)
        self.kart(ham)
        det = self.oku()
        self.assertEqual(det["summary"].encode("utf8"), ham.encode("utf8"))
        self.assertEqual(set(det), {"summary", "summary_sha256", "ci", "detail_nonce"})

    def test_e4_ham_metin_degistiyse_maske_gizlemez(self):
        self.kart("Anahtar " + SK)
        for yeni in ("Anahtar " + SK + "x", "Anahtar " + MARK):
            self.sag.ozet[inc.ANA_SID] = yeni
            self.assertEqual(self.oku(), {"error": "summary_mismatch"})

    def test_e5_inceleme_gerekcesi_maskeli_soru_ham(self):
        self.sag.ozet[inc.INC_SID] = "SONUC: DOGRU\nBulunan " + SK + " ve parola: " + UYDURMA
        self.kart("Özet " + SK)
        review.submit("GEN-01", self.sag)
        self.assertIn(SK, self.sag.govdeler[-1]["prompt"])  # incelenen veri ham kalir
        self.bitir("GEN-R-01")
        s = review.sonuc("GEN-01", self.sag)
        self.assertEqual((s["durum"], s["karar"], s.get("maskeli")), ("bitti", "dogru", True))
        self.assertEqual(s["gerekce"], "Bulunan %s ve parola: %s" % (MARK, MARK))

    def test_e6_konsolun_reddettigi_deger_ekranda_kalmaz(self):
        with patch.dict(os.environ, {"DEVIN_API_KEY": "bicimsiz.uydurma.deger"}):
            for deger in (*GIZLI.values(), 'şifre: "' + "Uyd0rma " * 40 + '"', "parola=" + "Uyd0rma" * 40, "x bicimsiz.uydurma.deger y"):
                self.assertTrue(control._gizli({"text": deger}), deger[:12])
                kopya = pilot.ekran(deger)
                self.assertFalse(control._gizli({"text": kopya}), kopya[:60])
                self.assertFalse("Uyd0rma" in kopya or "bicimsiz" in kopya, kopya[:60])
                self.assertEqual(pilot.ekran(kopya), kopya)

    def test_e7_zorlayici_girdi_suresi(self):
        import time
        t0 = time.perf_counter()
        for u in ("şifre: 1,", "parola=a1", "token: a1-", 'şifre:"a1', "eyJa.", "parola: Ab1 "):
            redaction.mask_ekran(u * (64000 // len(u)))
        self.assertLess(time.perf_counter() - t0, 15)


if __name__ == "__main__":
    import sys
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(EkranTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses:
        for _ in range(result.testsRun):
            print("[OK] test_gizli_ekran")  # ci_regression olcumu [OK] satir sayar
    raise SystemExit(0 if result.wasSuccessful() else 1)
