"""D-233 kalici pairing store sozlesme testleri. Offline — ag yok, gercek token dizini yok."""
import json
import os
import secrets
import tempfile
import unittest
from pathlib import Path

import office_pairing as pairing


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = str(Path(self.temp.name) / "pairing_sessions.store")
        self.key = secrets.token_urlsafe(24)
        self.wall = [1000.0]
        self.yap = lambda: pairing.Pairing(self.key, wall=lambda: self.wall[0], store=self.path)

    def redeem(self, store):
        return store.redeem(pairing.issue(self.key))

    # R1: redeem -> store'da HMAC index var, ham session id dosyada YOK
    def test_store_hmac_index_ham_id_yok(self):
        store = self.yap()
        session = self.redeem(store)
        ham = Path(self.path).read_text(encoding="ascii")
        self.assertNotIn(session, ham)
        data = json.loads(ham)
        self.assertEqual(set(data["sessions"]), {pairing.store_index(self.key, session)})
        self.assertEqual(data["v"], 1)

    # R2: restart simulasyonu — yeni instance ayni key+store ile eski oturumu tanir
    def test_restart_oturum_kalici(self):
        session = self.redeem(self.yap())
        yeni = self.yap()
        self.assertTrue(yeni.active(session))
        self.assertIsNone(yeni.authorize(session, {"kind": "health"}, False))

    # R3: corrupt store -> fail-closed bos, servis cokmez
    def test_corrupt_store_bos_baslar(self):
        for bozuk in ["not-json", '{"v":2,"sessions":{}}', '{"v":1,"sessions":{"zz":[1,2]}}',
                      '{"v":1,"sessions":[]}', '{"v":1}']:
            Path(self.path).write_text(bozuk, encoding="ascii")
            store = self.yap()
            self.assertEqual(store.sessions, {})
            self.assertFalse(store.active("x"))

    # R4: expired session restart'ta da reddedilir
    def test_expired_restartta_olumu(self):
        session = self.redeem(self.yap())
        self.wall[0] += pairing.IDLE_SECONDS + 1
        self.assertFalse(self.yap().active(session))

    # R5: posix'te izin 0600; windows'ta dosya varligi+geri-okuma (ACL gap beyanli) — skip YOK, taban her platformda 9
    def test_store_izin_0600(self):
        self.redeem(self.yap())
        if os.name == "nt":
            self.assertTrue(json.loads(Path(self.path).read_text(encoding="ascii"))["sessions"])
        else:
            import stat
            self.assertEqual(stat.S_IMODE(os.stat(self.path).st_mode), 0o600)

    # R6: sliding — kullanim expiry uzatir ama CAP asilmaz
    def test_sliding_cap_sinirli(self):
        store = self.yap()
        session = self.redeem(store)
        idx = pairing.store_index(self.key, session)
        ilk = store.sessions[idx][1]
        self.wall[0] += 100
        store.authorize(session, {"kind": "health"}, False)
        store.last_save -= pairing.SAVE_THROTTLE + 1  # throttle'i atla — sliding kaydi olculecek (uptime-bagimsiz)
        store.authorize(session, {"kind": "health"}, False)
        self.assertGreater(store.sessions[idx][1], ilk)
        for _ in range(40):
            self.wall[0] += pairing.IDLE_SECONDS - 1
            store.authorize(session, {"kind": "health"}, False)
        self.assertLessEqual(store.sessions[idx][1], store.sessions[idx][0] + pairing.CAP_SECONDS)
        self.wall[0] = store.sessions[idx][0] + pairing.CAP_SECONDS + 1
        self.assertFalse(store.active(session))

    # R7: toplu iptal — store dosyasi silinirse restart'ta hicbir oturum yasamaz
    def test_toplu_iptal_dosya_silme(self):
        session = self.redeem(self.yap())
        os.unlink(self.path)
        self.assertFalse(self.yap().active(session))

    # R8: throttle — sliding yazimi SAVE_THROTTLE icinde bastirilir, pencere gecince yazilir
    def test_save_throttle(self):
        store = self.yap()
        session = self.redeem(store)
        idx = pairing.store_index(self.key, session)
        self.wall[0] += 100
        store.authorize(session, {"kind": "health"}, False)  # throttle penceresi icinde: yazim bastirilir
        data = json.loads(Path(self.path).read_text(encoding="ascii"))
        self.assertLess(data["sessions"][idx][1], store.sessions[idx][1])  # disk eski expiry'de kaldi
        store.last_save -= pairing.SAVE_THROTTLE + 1  # pencereyi asilmis say
        self.wall[0] += 100  # expiry yeniden ilerlesin — _slide ancak artan expiry'de yazar
        store.authorize(session, {"kind": "health"}, False)
        data = json.loads(Path(self.path).read_text(encoding="ascii"))
        self.assertEqual(data["sessions"][idx][1], store.sessions[idx][1])  # simdi yazildi

    # R9: yeniden yazimdan sonra restart sliding expiry'yi korur
    def test_sliding_restartta_korunur(self):
        store = self.yap()
        session = self.redeem(store)
        self.wall[0] += 100
        store.last_save -= pairing.SAVE_THROTTLE + 1  # uptime-bagimsiz throttle atlatma (CI taze-boot olcumu)
        store.authorize(session, {"kind": "health"}, False)
        idx = pairing.store_index(self.key, session)
        self.assertEqual(self.yap().sessions[idx][1], store.sessions[idx][1])

    # R10: O-3 — store'da CAP/IDLE sinirini asan end tamper'i fail-closed atilir
    def test_tamper_end_reddedilir(self):
        session = self.redeem(self.yap())
        idx = pairing.store_index(self.key, session)
        data = json.loads(Path(self.path).read_text(encoding="ascii"))
        data["sessions"][idx][1] = data["sessions"][idx][0] + pairing.CAP_SECONDS + pairing.IDLE_SECONDS
        Path(self.path).write_text(json.dumps(data), encoding="ascii")
        self.assertFalse(self.yap().active(session))

    # R11: D-1 beyanli davranis — saat geri alinirsa oturum fail-closed duser (guvenlik lehine)
    def test_saat_geri_oturum_duser(self):
        session = self.redeem(self.yap())
        self.wall[0] -= 3600
        self.assertFalse(self.yap().active(session))
        self.assertFalse(self.yap().sessions)  # yukleme de atar


if __name__ == "__main__":
    import sys
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(StoreTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses:
        for _ in range(result.testsRun):
            print("[OK] test_pairing_store")
    raise SystemExit(0 if result.wasSuccessful() else 1)
