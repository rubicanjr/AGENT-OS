"""D-233/D-244 kalici pairing store sozlesme testleri. Offline — ag yok, gercek token dizini yok."""
import http.client
import json
import os
import secrets
import socket
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import office_control as control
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


class StoreKeyTests(unittest.TestCase):
    """D-244: oturum index anahtari token'dan bagimsiz."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name).resolve()
        env = patch.dict(os.environ, {pairing.TDIR_ENV: str(self.dir)})
        env.start()
        self.addCleanup(env.stop)
        self.path = self.dir / "pairing.key"

    def load(self):
        return pairing.load_store_key(pairing.store_key_path(), control._persist, control._private_file)

    def serve(self):
        log = open(self.dir / "serve.log", "ab")
        self.addCleanup(log.close)
        for _ in range(3):  # bos port ile baglanma arasinda port kapilabilir
            with socket.socket() as probe:
                probe.bind((control.HOST, 0))
                self.port = probe.getsockname()[1]
            proc = subprocess.Popen([sys.executable, control.__file__, "--serve", "--port", str(self.port)],
                                    stdout=log, stderr=log)
            self.addCleanup(self.stop, proc)
            end = time.monotonic() + 90
            while time.monotonic() < end and proc.poll() is None:
                try:
                    if self.request("GET", "/health")[0] == 200:
                        return proc
                except OSError:
                    time.sleep(0.1)
        self.fail("servis acilmadi")

    @staticmethod
    def stop(proc):
        if proc.poll() is None:
            proc.terminate()
        proc.wait(30)

    def request(self, method, path, body=None, session=None):
        conn = http.client.HTTPConnection(control.HOST, self.port, timeout=10)
        try:
            headers = {"Origin": control.ORIGIN, "Content-Type": "application/json"}
            if session:
                headers["X-Office-Session"] = session
            conn.request(method, path, None if body is None else json.dumps(body), headers)
            res = conn.getresponse()
            return res.status, res.read().decode("utf-8")
        finally:
            conn.close()

    def ticket(self):
        return pairing.issue((self.dir / "control.token").read_text(encoding="ascii"))

    def pair(self):
        code, body = self.request("POST", "/pair", {"ticket": self.ticket()})
        self.assertEqual(code, 200)
        return json.loads(body)["session"]

    # R1 + R3 + R6: gercek surec restart'i
    def test_gercek_servis_restart(self):
        proc = self.serve()
        token, eski_bilet = (self.dir / "control.token").read_text(encoding="ascii"), self.ticket()
        code, body = self.request("POST", "/pair", {"ticket": self.ticket()})
        self.assertEqual(code, 200)
        session = json.loads(body)["session"]
        self.assertEqual(self.request("GET", "/intents", session=session)[0], 200)
        self.stop(proc)
        proc = self.serve()
        self.assertNotEqual(token, (self.dir / "control.token").read_text(encoding="ascii"))
        code, intents = self.request("GET", "/intents", session=session)
        self.assertEqual(code, 200)
        self.assertEqual(self.request("POST", "/pair", {"ticket": eski_bilet})[0], 401)
        self.stop(proc)
        key = self.path.read_text(encoding="ascii")
        self.assertTrue(control._private_file(self.path))
        for metin in (body, intents, (self.dir / "serve.log").read_text(encoding="utf-8", errors="replace"),
                      (self.dir / "pairing_sessions.store").read_text(encoding="ascii")):
            self.assertNotIn(key, metin)

    # R7: iptal gecici kipte (guvenilmeyen ya da yazilamayan anahtar) ve art arda da gecerli
    def test_revoke_gecici_kip(self):
        for anahtar in (None, "bozuk"):
            if anahtar:
                self.path.write_text(anahtar, encoding="ascii")
            ofis = pairing.Pairing("a", store_key=None, revoke_path=pairing.revoke_path())
            for _ in range(2):
                session = ofis.redeem(pairing.issue("a"))
                self.assertTrue(ofis.active(session))
                pairing.revoke_all()
                self.assertFalse(ofis.active(session))
            pairing.revoke_all()
            self.assertTrue(ofis.active(ofis.redeem(pairing.issue("a"))))  # iptalden sonraki ilk istek /pair ise yeni oturum yasar
        with patch.object(pairing, "revoke_path", lambda: str(self.dir / "yok" / "x")), self.assertRaises(OSError):
            pairing.revoke_all()

    # D-245 R1: ilk yayin basarisizsa hicbir sey silinmez, gecici dosya kalmaz
    def test_iptal_yarim_kalmaz(self):
        ofis = pairing.Pairing("a", store_key=self.load())
        session = ofis.redeem(pairing.issue("a"))
        once = {p.name: p.read_bytes() for p in self.dir.iterdir()}
        for hedef in ("os.replace", "os.utime"):
            with patch(hedef, side_effect=OSError("simule")), self.assertRaises(OSError):
                pairing.revoke_all()
            self.assertEqual({p.name: p.read_bytes() for p in self.dir.iterdir()}, once)
            self.assertTrue(ofis.active(session))

    # D-245 R2: denetim varsayilan acik; kalici store ile kapatilamaz
    def test_iptal_varsayilan_acik(self):
        with self.assertRaises(ValueError):
            pairing.Pairing("a", revoke_path=None)
        server = control.make_server(port=0, token="a")
        self.addCleanup(server.server_close)
        ofis = server.RequestHandlerClass.pairing
        session = ofis.redeem(pairing.issue("a"))
        pairing.revoke_all()
        self.assertFalse(ofis.active(session))

    # D-245 R3: 2 sn cozunurlukte, inode'a bakmadan da her yayin farkli
    def test_iptal_kaba_zaman_damgasi(self):
        damgalar = set()
        for _ in range(4):
            pairing._publish_revoke()
            damgalar.add(pairing._stamp(pairing.revoke_path())[0] // (2 * 10**9))
        self.assertEqual(len(damgalar), 4)

    # D-245 R5: ilk yayin ile silme arasinda acilan servis
    def test_iptal_sirasinda_acilan_servis(self):
        key = self.load()
        session = pairing.Pairing("a", store_key=key).redeem(pairing.issue("a"))
        acilan, sil = [], os.unlink

        def araya_gir(path):
            if not acilan:
                acilan.append(pairing.Pairing("b", store_key=self.load()))
                self.assertTrue(acilan[0].active(session))
            sil(path)
        with patch.object(pairing.os, "unlink", araya_gir):
            pairing.revoke_all()
        self.assertFalse(acilan[0].active(session))

    # R7: --revoke-all acik serviste aninda, restart'tan sonra da gecerli; yeni eslestirme calisir
    def test_revoke_all(self):
        proc = self.serve()
        session = self.pair()
        self.assertEqual(pairing.revoke_all(), 0)
        self.assertEqual(self.request("GET", "/intents", session=session)[0], 401)
        yeni = self.pair()
        self.assertEqual(self.request("GET", "/intents", session=yeni)[0], 200)
        self.assertEqual(self.request("GET", "/intents", session=session)[0], 401)
        self.stop(proc)
        self.serve()
        self.assertEqual(self.request("GET", "/intents", session=yeni)[0], 401)
        self.assertEqual(self.request("GET", "/intents", session=session)[0], 401)

    # R2: index yalniz store_key'e, bilet yalniz key'e bagli
    def test_anahtarlar_ayri(self):
        ilk = pairing.Pairing("a", store_key="s")
        session = ilk.redeem(pairing.issue("a"))
        yeni = pairing.Pairing("b", store_key="s")
        self.assertTrue(yeni.active(session))
        self.assertIsNone(yeni.redeem(pairing.issue("a")))
        self.assertFalse(pairing.Pairing("a", store_key="t").active(session))

    # R4: guvenilmeyen anahtar kullanilmaz ve ezilmez
    def test_guvensiz_anahtar_reddedilir(self):
        iyi = self.load()
        self.assertEqual(self.load(), iyi)
        self.path.unlink()
        for bozuk in ("", "kisa", iyi + "x", iyi + "\n"):
            self.assertTrue(control._persist(bozuk, self.path))
            once = self.path.read_bytes()
            self.assertIsNone(self.load())
            self.assertEqual(self.path.read_bytes(), once)
            self.path.unlink()
        if os.name == "nt":
            self.path.write_text(iyi, encoding="ascii")  # miras ACL: korumali degil
            self.assertIsNone(self.load())
            return
        self.assertTrue(control._persist(iyi, self.path))
        self.path.chmod(0o644)
        self.assertIsNone(self.load())
        self.path.chmod(0o600)
        hedef = self.dir / "hedef"
        self.path.rename(hedef)
        self.path.symlink_to(hedef)
        self.assertIsNone(self.load())
        self.path.unlink()
        self.path.symlink_to(self.dir / "yok")
        self.assertIsNone(self.load())
        self.assertFalse((self.dir / "yok").exists())

    # R5: yazilamazsa None -> index o acilisin token'ina doner
    def test_yazilamazsa_gecici_kip(self):
        self.assertIsNone(pairing.load_store_key(str(self.path), lambda *a: False, control._private_file))
        self.assertEqual(pairing.Pairing("a", store=None, store_key=None).store_key, "a")

    # R8: ayri store_key ile acik onay penceresi silinmez
    def test_pilot_onay_penceresi(self):
        ofis = pairing.Pairing("a", store_key="s")
        birinci, ikinci = (ofis.redeem(pairing.issue("a")) for _ in range(2))
        body = {"kind": "pilot", "task_id": "D205-OK", "decision_id": control.pilot.DECISION}
        with patch.multiple(control.pilot, available=lambda: True, lookup=lambda t: (None, None, ("j",)),
                            journal_id=lambda: "j", submit=lambda t, approved: {"task_id": t, "state": "OK"}):
            _, onay = control.run_intent("pilot", body, pairing=ofis, session=birinci)
            control.run_intent("pilot", body, pairing=ofis, session=ikinci)
            self.assertEqual(set(ofis.pilot_windows), {birinci, ikinci})
            code, _ = control.run_intent("pilot", dict(body, confirm=True, approval=onay["approval"]),
                                         pairing=ofis, session=birinci)
        self.assertEqual(code, 200)

    # R10: es zamanli uretimde tek anahtar
    def test_es_zamanli_uretim(self):
        with ThreadPoolExecutor(6) as pool:
            sonuc = list(pool.map(lambda _: self.load(), range(6)))
        self.assertIsNotNone(sonuc[0])
        self.assertEqual(len(set(sonuc)), 1)
        self.assertEqual(sonuc[0], self.path.read_text(encoding="ascii"))
        self.assertFalse(list(self.dir.glob("*.tmp.*")))


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses:
        for _ in range(result.testsRun):
            print("[OK] test_pairing_store")
    raise SystemExit(0 if result.wasSuccessful() else 1)
