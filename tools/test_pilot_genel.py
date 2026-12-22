"""D-231 genel serit sozlesme testleri. Offline — saglayici yok, ag yok, gercek oturum yok."""
import json
import os
import secrets
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import d205_evidence as evidence
import office_control as control
import office_pairing
import office_pilot as pilot
import office_stream as stream

SID = "devin-" + "3" * 32
TEST_SHA = "a" * 40
METIN = "Repo read-only inceleme: ci_gate.py kac kontrol kosuyor, listele."


def genel_fetch(body=None, session=None):
    if session:
        return dict(status="running", status_detail="finished", session_id=session,
                    structured_output={"summary": "42 kontrol", "files_changed": 0, "head_sha": TEST_SHA})
    return dict(session_id=SID)


class GenelSeritTests(unittest.TestCase):
    def setUp(self):
        blocked = patch("socket.socket", side_effect=AssertionError)
        blocked.start()
        self.addCleanup(blocked.stop)
        self.temp = tempfile.TemporaryDirectory(dir=stream.ROOT, prefix=".d209-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "pilot.jsonl"
        self.tokens = tempfile.TemporaryDirectory()
        self.addCleanup(self.tokens.cleanup)
        env = patch.dict(os.environ, {stream.ENV: str(self.path), "DEVIN_API_KEY": "",
                                      "DEVIN_ORG_ID": "", "AGENT_OS_PILOT_QUOTA_ONLY": ""})
        env.start()
        os.environ[control.TDIR_ENV] = str(Path(self.tokens.name).resolve())
        self.addCleanup(env.stop)
        self.key = secrets.token_urlsafe()
        self.pairing = office_pairing.Pairing(self.key)
        self.session = self.pairing.redeem(office_pairing.issue(self.key))

    def journal_bytes(self):
        return self.path.read_bytes() if self.path.exists() else b""

    def submit(self, task="GEN-01", text=METIN, acu=1, fetch=genel_fetch):
        # arka plan collect thread'ini yakala ama KOSMA — evaluate cagrilari testte acik yapilir
        with patch.object(pilot, "threading"), patch.object(pilot, "remote_master_sha", return_value=TEST_SHA):
            return pilot.submit_general(task, text, acu, fetch=fetch)  # thread+ag yutulur

    # 1) mutlu yol: submit -> IN_PROGRESS, metin journal'da YOK, hash report'ta
    def test_submit_metin_journalda_yok(self):
        card = self.submit()
        self.assertEqual(card["state"], "IN_PROGRESS")
        self.assertEqual(card["verification"], "pending")
        self.assertEqual(card["server"], pilot.GENEL_SERIT)
        self.assertNotIn(METIN.encode(), self.journal_bytes())
        import hashlib
        self.assertEqual(card["report"], hashlib.sha256(METIN.encode("utf8")).hexdigest())

    # 2) evaluate finished+summary -> WAITING_DECISION/operator_review (terminal, verified YOK)
    def test_evaluate_operator_review_terminal(self):
        card = self.submit()
        self.assertTrue(pilot.evaluate(dict(card), genel_fetch(session=card["session_id"])))
        son = pilot.card_for("GEN-01")
        self.assertEqual(son["state"], "WAITING_DECISION")
        self.assertEqual(son["verification"], "operator_review")
        self.assertNotIn(b"verified", self.journal_bytes())

    # 3) ciktisiz finished -> ON_HOLD result_unavailable
    def test_evaluate_ciktisiz_finished(self):
        card = self.submit()
        data = dict(status="running", status_detail="finished", session_id=card["session_id"],
                    structured_output=None)
        self.assertTrue(pilot.evaluate(dict(card), data))
        self.assertEqual(pilot.card_for("GEN-01")["verification"], "result_unavailable")

    # 4) ciktisiz waiting_for_user -> builder_stopped fail-closed
    def test_evaluate_builder_stopped(self):
        card = self.submit()
        data = dict(status="running", status_detail="waiting_for_user", session_id=card["session_id"],
                    structured_output=None)
        self.assertTrue(pilot.evaluate(dict(card), data))
        self.assertEqual(pilot.card_for("GEN-01")["verification"], "builder_stopped")

    # 5) suspended/inactivity + summary -> operator_review (D-230 dali genel seritte de kosar)
    def test_evaluate_suspended_inactivity(self):
        card = self.submit()
        data = dict(status="suspended", status_detail="inactivity", session_id=card["session_id"],
                    structured_output={"summary": "x", "files_changed": 0, "head_sha": TEST_SHA})
        self.assertTrue(pilot.evaluate(dict(card), data))
        self.assertEqual(pilot.card_for("GEN-01")["verification"], "operator_review")

    # 6) girdi sinirlari: uzun metin, acu asimi, hatali task, bool acu
    def test_submit_validation(self):
        for task, text, acu in [
            ("GEN-01", "x" * (pilot.TEXT_LIMIT + 1), 1),
            ("GEN-01", METIN, 4),
            ("GEN-01", METIN, 0),
            ("GEN-01", METIN, True),
            ("GEN-01", "", 1),
            ("D205-XX", METIN, 1),
        ]:
            try:
                self.submit(task, text, acu)
                self.fail(f"kabul edildi: {task} {acu}")
            except ValueError:
                pass
        self.assertEqual(self.journal_bytes(), b"")

    # 7) serit disiplini: scan GEN kartinda files reddeder (kanit zinciri D205'e ozel)
    def test_scan_genel_files_reddeder(self):
        card = self.submit()
        ham = self.journal_bytes().decode()
        son_satir = ham.strip().splitlines()[-1]
        e = json.loads(son_satir)
        detay = json.loads(e["detail"])
        detay["files"] = [{"path": "x", "source_line": 1, "doc_lines": [1]}]
        e["detail"] = json.dumps(detay)
        e["evidence_sha256"] = stream.sha16(e["detail"])
        e["seq"] = len(ham.strip().splitlines()) + 1  # O-4: aksi halde seq guard'i erken firlatir, files guard'i olculmez
        with open(self.path, "a", encoding="utf8") as f:
            f.write(json.dumps(e) + "\n")
        with self.assertRaises((ValueError, KeyError)):
            pilot.lookup("GEN-01")

    # 12) O-1: emit ile GEN- karti rezerve (savunma derinligi)
    def test_emit_gen_rezerve(self):
        body = dict(kind="emit", decision_id="D-209", task_id="GEN-50", role="SYSTEM",
                    action="TRANS_SCHEDULED", status="OK", detail="")
        code, result = control.run_intent("emit", body, pairing=self.pairing, session=self.session)
        self.assertEqual((code, result.get("error")), (400, "reserved_pilot_task"))

    # 13) O-1/O-2: kartta metin YOK sha256 var; journal'da builder metni hic gorunmez
    def test_summary_hash_metin_degil(self):
        card = self.submit()
        metin = "uc dosya incelendi, gizli operator metni yankisi"
        data = dict(status="running", status_detail="finished", session_id=card["session_id"],
                    structured_output={"summary": metin, "files_changed": 0, "head_sha": TEST_SHA})
        self.assertTrue(pilot.evaluate(dict(card), data))
        kart = pilot.card_for("GEN-01")
        import hashlib
        self.assertEqual(kart["summary_sha256"], hashlib.sha256(metin.encode("utf8")).hexdigest())
        self.assertNotIn("summary", kart)
        self.assertNotIn(metin.encode(), self.journal_bytes())
        self.assertEqual(kart["files_changed"], 0)

    # 14) O-2b: files_changed int degilse -1 normalize
    def test_files_changed_normalize(self):
        card = self.submit()
        data = dict(status="running", status_detail="finished", session_id=card["session_id"],
                    structured_output={"summary": "x", "files_changed": "cok", "head_sha": TEST_SHA})
        self.assertTrue(pilot.evaluate(dict(card), data))
        self.assertEqual(pilot.card_for("GEN-01")["files_changed"], -1)

    # 15) O-4: GEN karti close_task ile kapatilamaz (fail-closed)
    def test_gen_kapanis_reddedilir(self):
        card = self.submit()
        data = dict(status="running", status_detail="finished", session_id=card["session_id"],
                    structured_output={"summary": "x", "files_changed": 0, "head_sha": TEST_SHA})
        pilot.evaluate(dict(card), data)
        govde = dict(task_id="GEN-01", provider_session_id=card["session_id"], outcome="terminated",
                     journal_id="0" * 64, source_sha=card["source_sha"], event_seq=1,
                     event_sha256="0" * 64, evidence_ref="x", provider_verified=True)
        self.assertFalse(pilot.close_task(govde, True))
        self.assertNotIn(b"COMMITTER", self.journal_bytes())

    # 16) D-2: tanimlanmamis status/detail kombinasyonu fail-closed ON_HOLD (son guard)
    def test_bilinmeyen_durum_fail_closed(self):
        card = self.submit()
        data = dict(status="suspended", status_detail="operator_pause", session_id=card["session_id"],
                    structured_output={"summary": "x", "files_changed": 0, "head_sha": TEST_SHA})
        self.assertTrue(pilot.evaluate(dict(card), data))
        self.assertEqual(pilot.card_for("GEN-01")["verification"], "builder_stopped")
        self.assertNotIn(b"operator_review", self.journal_bytes())

    # 8) kontrol duzlemi: metin olmadan GEN submission -> 400 bad_pilot
    def test_control_metin_sart(self):
        body = dict(kind="pilot", decision_id="D-209", task_id="GEN-99", acu=1)
        code, result = control.run_intent("pilot", body, pairing=self.pairing, session=self.session)
        self.assertEqual(code, 400)
        self.assertEqual(result["error"], "bad_pilot")

    # 9) kontrol duzlemi: acu tavan -> 400
    def test_control_acu_tavan(self):
        body = dict(kind="pilot", decision_id="D-209", task_id="GEN-99", task_text=METIN, acu=99)
        code, result = control.run_intent("pilot", body, pairing=self.pairing, session=self.session)
        self.assertEqual(code, 400)
        self.assertEqual(result["error"], "bad_pilot")

    # 10) kontrol duzlemi: ek alan reddedilir (fail-closed alan disiplini)
    def test_control_ek_alan_red(self):
        body = dict(kind="pilot", decision_id="D-209", task_id="GEN-99", task_text=METIN, acu=1, sizma="x")
        code, result = control.run_intent("pilot", body, pairing=self.pairing, session=self.session)
        self.assertEqual(code, 400)

    # 11) serit disiplini: D205 karti operator_review alamaz (transition reddi)
    def test_serit_disiplini_transition(self):
        self.assertFalse(pilot.transition(
            dict(task_id="D205-X", state="WAITING_DECISION", verification="operator_review", session_id=SID),
            dict(task_id="D205-X", state="IN_PROGRESS", verification="pending", session_id=SID), "VERIFIER"))
        self.assertFalse(pilot.transition(
            dict(task_id="GEN-X", state="WAITING_DECISION", verification="verified", session_id=SID),
            dict(task_id="GEN-X", state="IN_PROGRESS", verification="pending", session_id=SID), "VERIFIER"))
        self.assertTrue(pilot.transition(
            dict(task_id="GEN-X", state="WAITING_DECISION", verification="operator_review", session_id=SID),
            dict(task_id="GEN-X", state="IN_PROGRESS", verification="pending", session_id=SID), "VERIFIER"))

    # 12) D-235 R1: GEN request body repos anahtari tasimaz (mekanik read-only)
    def test_genel_body_repossuz(self):
        body = pilot.request_body_genel("GEN-1", METIN, 1, sha="a" * 40)
        self.assertNotIn("repos", body)
        self.assertEqual(body["max_acu_limit"], 1)
        self.assertFalse(body["memory_enabled"])

    # 13) D-235 R2: prompt anonim clone talimati icerir
    def test_genel_prompt_anonim_clone(self):
        body = pilot.request_body_genel("GEN-1", METIN, 1, sha="a" * 40)
        self.assertIn("git clone --depth 1 https://github.com/rubicanjr/AGENT-OS", body["prompt"])
        self.assertIn("NOT preloaded", body["prompt"])

    # 14) D-235 R3: D205 seridi regression — request body repos'lu kalir
    def test_d205_body_regresyon(self):
        body = pilot.request_body("D205-A1", "deadbeef" * 8)
        self.assertEqual(body.get("repos"), ["rubicanjr/AGENT-OS"])

    # 15) D-235 r2 O-1: sha prompt'a pinlenir (fetch+checkout talimati)
    def test_genel_sha_pinlenir(self):
        body = pilot.request_body_genel("GEN-1", METIN, 1, sha="b" * 40)
        self.assertIn("git fetch --depth 1 origin " + "b" * 40, body["prompt"])
        self.assertIn("git checkout " + "b" * 40, body["prompt"])

    # 16) D-235 r2 O-1: sha'siz/bozuk sha submission fail-closed
    def test_genel_sha_sart(self):
        for bad in (None, "", "xyz", "a" * 39, "A" * 40):
            with self.assertRaises(ValueError):
                pilot.request_body_genel("GEN-1", METIN, 1, sha=bad)

    # 17) D-235 r3 O-2: builder pin'e uymazsa operator_review yazilmaz — ON_HOLD pin_mismatch
    def test_pin_mismatch_on_hold(self):
        card = self.submit()
        out = dict(status="running", status_detail="finished", session_id=card["session_id"],
                   structured_output={"summary": "x", "files_changed": 0, "head_sha": "b" * 40})
        self.assertTrue(pilot.evaluate(dict(card), out))
        self.assertNotEqual(card["state"], "WAITING_DECISION")
        kart = pilot.card_for("GEN-01")
        self.assertEqual(kart["state"], "ON_HOLD")
        self.assertEqual(kart["verification"], "pin_mismatch")

    # 18) D-235 r3 O-1/O-4: remote sha olcumu fail-closed (parse + returncode)
    def test_remote_sha_fail_closed(self):
        with patch.object(pilot.subprocess, "run") as mock:
            mock.return_value = type("R", (), {"returncode": 1, "stdout": ""})()
            with self.assertRaises(ValueError):
                pilot.remote_master_sha()
            mock.return_value = type("R", (), {"returncode": 0, "stdout": "xyz\trefs/heads/master\n"})()
            with self.assertRaises(ValueError):
                pilot.remote_master_sha()
            mock.return_value = type("R", (), {"returncode": 0, "stdout": "c" * 40 + "\trefs/heads/master\n"})()
            self.assertEqual(pilot.remote_master_sha(), "c" * 40)


    # 19) D-234 O-1: drift olcumu geri alindi — terminal operator_review kalir (beyanli gap)
    def test_drift_olcumu_yok_operator_review(self):
        card = self.submit()
        data = dict(status="running", status_detail="finished", session_id=card["session_id"],
                    structured_output={"summary": "x", "files_changed": 0, "head_sha": TEST_SHA})
        self.assertTrue(pilot.evaluate(dict(card), data))
        self.assertEqual(pilot.card_for("GEN-01")["verification"], "operator_review")

    # 20) D-234 D-2: normalize ayirac — bosluk/zero-width ile bolunmus varyantlar da reddedilir
    def test_ayirac_normalize_red(self):
        for metin in ("- - - 8 < - - -", "--\u200b-8<--", "x---8<y"):
            try:
                self.submit(text=metin)
                self.fail("normalize ayirac kabul edildi: " + repr(metin[:16]))
            except ValueError:
                pass

    # 21) D-234 O-3: ayirac injection submit'te reddedilir
    def test_ayirac_injection_red(self):
        for metin in ("normal ---8<--- sizinti", "--->8--- baslangic", "x" + "---8<---"):
            try:
                self.submit(text=metin)
                self.fail("ayirac kabul edildi: " + metin[:20])
            except ValueError:
                pass



if __name__ == "__main__":
    import sys
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(GenelSeritTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    # O-2: testsRun skip'leri de sayar — skip varsa hic [OK] basilamaz (fail-closed), yoksa sayac sisirilir
    if result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses:
        for _ in range(result.testsRun):
            print("[OK] test_pilot_genel")  # ci_regression olcumu [OK] satir sayar (modul asgari_OK)
    raise SystemExit(0 if result.wasSuccessful() else 1)
