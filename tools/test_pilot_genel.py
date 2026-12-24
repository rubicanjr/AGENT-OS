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
        pilot.NONCES.clear(); pilot.CI_CACHE.clear()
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

    # --- D-249: operator kabul/ret + detail + belirsiz GEN toreni ---
    def review_kart(self):
        """operator_review durumunda GEN karti hazirlar; (card, target) doner."""
        card = self.submit()
        data = dict(status="running", status_detail="finished", session_id=card["session_id"],
                    structured_output={"summary": "42 kontrol", "files_changed": 0, "head_sha": TEST_SHA})
        pilot.evaluate(dict(card), data)
        return pilot.lookup("GEN-01")[:2]

    def review_govde(self, target, card, outcome="accepted", nonce="n" * 32, approval="a" * 32, **degis):
        govde = dict(task_id="GEN-01", journal_id=target["journal_id"], event_seq=target["event_seq"],
                     event_sha256=target["event_sha256"], source_sha=card["source_sha"],
                     summary_sha256=target["summary_sha256"], outcome=outcome, detail_nonce=nonce,
                     _approval=approval)
        govde.update(degis)
        return govde

    # R1: kabul ve ret mutlu yol — dogru durum, tek makbuz, ikinci kapanis red
    def test_r1_kabul_ret_mutlu_yol(self):
        card, target = self.review_kart()
        det = pilot.detail("GEN-01", fetch=lambda session: dict(structured_output={"summary": "42 kontrol"}),
                           ci=lambda sha: {"ubuntu": "success", "windows": "success"})
        self.assertEqual(set(det), {"summary", "summary_sha256", "ci", "detail_nonce"})
        govde = self.review_govde(target, card, nonce=det["detail_nonce"])
        self.assertTrue(pilot.close_task_review(govde, False))  # prova: yazma yok
        self.assertNotIn(b"COMMITTER", self.journal_bytes())
        sonuc = pilot.close_task_review(govde, True)
        self.assertEqual(sonuc["state"], "DONE")
        self.assertEqual(sonuc["verification"], "closed_accepted")
        self.assertFalse(pilot.close_task_review(govde, True))  # ikinci kapanis red
        onceki = self.journal_bytes()
        self.assertFalse(pilot.close_task_review(govde, True))  # tekrar: approval artik journal'da
        self.assertEqual(self.journal_bytes(), onceki)

    # R1b: ret -> ON_HOLD/closed_rejected
    def test_r1b_ret_onhold(self):
        card, target = self.review_kart()
        det = pilot.detail("GEN-01", fetch=lambda session: dict(structured_output={"summary": "42 kontrol"}),
                           ci=lambda sha: {})
        govde = self.review_govde(target, card, outcome="rejected", nonce=det["detail_nonce"], approval="b" * 32)
        sonuc = pilot.close_task_review(govde, True)
        self.assertEqual((sonuc["state"], sonuc["verification"]), ("ON_HOLD", "closed_rejected"))

    # R2: yanlis alan/ekstra alan — yazma yok, journal bayt bayt ayni
    def test_r2_yanlis_alanlar_red(self):
        card, target = self.review_kart()
        det = pilot.detail("GEN-01", fetch=lambda session: dict(structured_output={"summary": "42 kontrol"}), ci=lambda sha: {})
        onceki = self.journal_bytes()
        for degis in (dict(event_sha256="0" * 64), dict(summary_sha256="0" * 64), dict(source_sha="b" * 40),
                      dict(journal_id="0" * 64), dict(outcome="belki"), dict(detail_nonce="kisa"),
                      dict(event_seq=target["event_seq"] + 1)):
            self.assertFalse(pilot.close_task_review(self.review_govde(target, card, nonce=det["detail_nonce"], **degis), True))
            self.assertEqual(self.journal_bytes(), onceki)

    # R5/H5: nonce uretilmeden kapanis YOK (sonuc okunmadan kapanamaz)
    def test_r5_nonce_uretilmeden_kapanis_red(self):
        card, target = self.review_kart()
        govde = self.review_govde(target, card)  # detail hic cagrilmadi — nonce hic uretilmedi
        onceki = self.journal_bytes()
        self.assertFalse(pilot.close_task_review(govde, True))
        self.assertEqual(self.journal_bytes(), onceki)

    # R3: scan sahte (makbuzsuz) review kapanis satirini reddeder — yerel fail-closed
    def test_r3_sahte_kapanis_fail_closed(self):
        card, target = self.review_kart()
        sahte = dict(card, closure=dict(self.review_govde(target, card, approval="c" * 32),
                                        v=1, operator="Rubi", confirmed_at="2026-01-01T00:00:00Z",
                                        decision_id="D-209", task_id="GEN-01"),
                     verification="closed_accepted", state="DONE")
        sahte["closure"]["approval"] = "c" * 32
        ham = self.journal_bytes().decode()
        seq = len(ham.strip().splitlines()) + 1
        e = dict(decision_id="D-209", task_id="GEN-01", role="COMMITTER", action=stream.TRANS + "DONE",
                 status="OK", detail=json.dumps({k: v for k, v in sahte.items()}, ensure_ascii=False),
                 ts="2026-01-01T00:00:00Z", seq=seq)
        e["evidence_sha256"] = stream.sha16(e["detail"])
        with open(self.path, "a", encoding="utf8") as f:
            f.write(json.dumps(e) + "\n")
        with self.assertRaises((ValueError, KeyError)):
            pilot.lookup("GEN-01")

    # R6: belirsiz GEN D-209 toreniyle kapanir; operator_review GEN bu yoldan KAPANAMAZ
    def test_r6_belirsiz_gen_toren(self):
        card = self.submit()
        pilot.evaluate(dict(card), dict(status="suspended", status_detail="operator_pause",
                                        session_id=card["session_id"], structured_output=None))
        kart = pilot.card_for("GEN-01")
        self.assertEqual(kart["verification"], "builder_stopped")  # UNCERTAIN uyesi
        _, target, _ = pilot.lookup("GEN-01")
        govde = dict(task_id="GEN-01", provider_session_id=card["session_id"], outcome="terminated",
                     journal_id=target["journal_id"], source_sha=card["source_sha"], event_seq=target["event_seq"],
                     event_sha256=target["event_sha256"], evidence_ref="vaka-1", provider_verified=True)
        sonuc = pilot.close_task(govde, True)
        self.assertEqual(sonuc["verification"], "closed_terminated")
        sid2 = "devin-" + "4" * 32
        f2 = lambda body=None, session=None: dict(session_id=sid2) if not session else genel_fetch(body, session)
        self.assertEqual(self.submit(task="GEN-02", fetch=f2)["state"], "IN_PROGRESS")  # busy kalkti

    def test_r6b_operator_review_torenle_kapanamaz(self):
        card, target = self.review_kart()
        govde = dict(task_id="GEN-01", provider_session_id=card["session_id"], outcome="terminated",
                     journal_id=target["journal_id"], source_sha=card["source_sha"], event_seq=target["event_seq"],
                     event_sha256=target["event_sha256"], evidence_ref="vaka-1", provider_verified=True)
        onceki = self.journal_bytes()
        self.assertFalse(pilot.close_task(govde, True))
        self.assertEqual(self.journal_bytes(), onceki)

    # R6c: ozet sha eslesmezse metin donmez, nonce uretilmez
    def test_r6c_summary_mismatch(self):
        card, target = self.review_kart()
        det = pilot.detail("GEN-01", fetch=lambda session: dict(structured_output={"summary": "baska metin"}),
                           ci=lambda sha: {})
        self.assertEqual(det, {"error": "summary_mismatch"})
        self.assertFalse(pilot.NONCES)  # nonce uretilmedi

    # R7: CI etiketleri + cache (ikinci cagri ag uretmez)
    def test_r7_ci_etiket_ve_cache(self):
        cagri = {"n": 0}
        govde = json.dumps({"check_runs": [{"name": "ubuntu", "status": "completed", "conclusion": "success"},
                                           {"name": "windows", "status": "in_progress", "conclusion": None}]}).encode()
        class FakeConn:
            def request(self, *a, **k): cagri["n"] += 1
            def getresponse(self): return type("R", (), {"status": 200, "read": lambda self, n=-1: govde})()
        sha = "d" * 40
        pilot.CI_CACHE.pop(sha, None)
        bir = pilot.ci_check_runs(sha, openconn=lambda: FakeConn())
        self.assertEqual(bir, {"ubuntu": "success", "windows": "pending"})
        iki = pilot.ci_check_runs(sha, openconn=lambda: FakeConn())
        self.assertEqual(cagri["n"], 1)  # cache: ikinci cagri ag uretmedi
        self.assertEqual(pilot.ci_check_runs("zzz"), {"ubuntu": "unavailable", "windows": "unavailable"})

    # R8: agentos.pilot davranislari
    def test_r8_pilot_stream(self):
        sys.path.insert(0, str(Path(stream.ROOT) / "scripts"))
        import ofis_servis
        gitroot = tempfile.TemporaryDirectory()
        self.addCleanup(gitroot.cleanup)
        subprocess.run(["git", "init", "-q", gitroot.name], check=True)
        eski_root, ofis_servis.ROOT = ofis_servis.ROOT, gitroot.name
        self.addCleanup(setattr, ofis_servis, "ROOT", eski_root)
        os.environ.pop("AGENT_OS_OFFICE_STREAM", None)
        self.assertIsNone(ofis_servis.pilot_stream())  # ayar yok -> pilot kapali
        subprocess.run(["git", "-C", gitroot.name, "config", "--local", "agentos.pilot", ".d209-secili"], check=True)
        yol = ofis_servis.pilot_stream()
        self.assertTrue(yol.endswith("pilot.jsonl") and os.path.isfile(yol))  # dizin+bos journal olustu
        self.assertEqual(ofis_servis.pilot_stream(), yol)  # ikinci cagri var olana dokunmaz
        subprocess.run(["git", "-C", gitroot.name, "config", "--local", "agentos.pilot", "kacis/../x"], check=True)
        with self.assertRaises(ValueError):
            ofis_servis.pilot_stream()  # gecersiz deger fail-closed
        os.environ["AGENT_OS_OFFICE_STREAM"] = "/tmp/baska"
        self.assertIsNone(ofis_servis.pilot_stream())  # env onceligi: ayar okunmaz
        os.environ.pop("AGENT_OS_OFFICE_STREAM", None)

    # R4b: lenient kipte approval tekilligi korunur (guard disi — r2 O-5)
    def test_r4b_lenient_approval_tekilligi(self):
        card, target = self.review_kart()
        det = pilot.detail("GEN-01", fetch=lambda session: dict(structured_output={"summary": "42 kontrol"}), ci=lambda sha: {})
        pilot.close_task_review(self.review_govde(target, card, nonce=det["detail_nonce"]), True)
        satirlar = self.journal_bytes().decode().strip().splitlines()
        e = json.loads(satirlar[-1])  # COMMITTER kapanis satiri — ayni approval ile ikinci sahte kapanis
        e["seq"] = len(satirlar) + 1
        detay2 = dict(json.loads(e["detail"]))
        detay2["closure"] = dict(detay2["closure"], event_seq=e["seq"] - 1)
        e["detail"] = json.dumps(detay2, ensure_ascii=False)
        e["evidence_sha256"] = stream.sha16(e["detail"])
        with open(self.path, "a", encoding="utf8") as f:
            f.write(json.dumps(e) + "\n")
        with patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}):
            pilot.allow_lenient_close()
            try:
                with self.assertRaises((ValueError, KeyError)):
                    pilot.lookup("GEN-01")
            finally:
                pilot._LENIENT_CLOSE = False

    # R1c: uctan uca kontrol akisi — needs_confirm -> confirm+approval -> DONE (operatorun yapacagi yol)
    def test_r1c_control_uctan_uca_kabul(self):
        card, target = self.review_kart()
        det = pilot.detail("GEN-01", fetch=lambda session: dict(structured_output={"summary": "42 kontrol"}), ci=lambda sha: {})
        govde = dict(kind="pilot", mode="review", decision_id="D-209", task_id="GEN-01",
                     journal_id=target["journal_id"], event_seq=target["event_seq"], event_sha256=target["event_sha256"],
                     source_sha=card["source_sha"], summary_sha256=target["summary_sha256"],
                     outcome="accepted", detail_nonce=det["detail_nonce"])
        code, ilk = control.run_intent("pilot", dict(govde), pairing=self.pairing, session=self.session)
        self.assertEqual((code, ilk.get("needs_confirm")), (200, True))
        self.assertNotIn(b"COMMITTER", self.journal_bytes())  # ilk adim yazma yapmaz
        ikinci = dict(govde, confirm=True, approval=ilk["approval"])
        code, son = control.run_intent("pilot", ikinci, pairing=self.pairing, session=self.session)
        self.assertEqual(code, 200)
        self.assertEqual((son["card"]["state"], son["card"]["verification"]), ("DONE", "closed_accepted"))
        self.assertEqual(son["card"]["closure"]["approval"], ilk["approval"])  # approval journal'a bagli
        baska = dict(ikinci)  # ayni approval ile tekrar — pairing tek-kullanimlik reddetmeli
        code, _ = control.run_intent("pilot", baska, pairing=self.pairing, session=self.session)
        self.assertIn(code, (409,))

    # R3b: kontrol duzlemi mode=review alan disiplini
    def test_r3b_control_review_alan(self):
        body = dict(kind="pilot", mode="review", decision_id="D-209", task_id="GEN-99",
                    journal_id="0" * 64, source_sha="a" * 40, event_seq=1, event_sha256="0" * 64,
                    summary_sha256="0" * 64, outcome="accepted", detail_nonce="n" * 32)
        code, _ = control.run_intent("pilot", body, pairing=self.pairing, session=self.session)
        self.assertIn(code, (200, 409))  # alan semasi kabul — 409 kart yoklugundan, 200 needs_confirm
        for bozuk in (dict(body, outcome="belki"), dict(body, fazla="x"), dict(body, task_id="D205-A")):
            code, result = control.run_intent("pilot", bozuk, pairing=self.pairing, session=self.session)
            self.assertEqual((code, result.get("error")), (400, "bad_pilot"))


    # 17) D-250 R11: win_acl_verify_many — bos liste surecssiz; yollar stdin JSON'da, scriptte gomulu degil; hata -> False
    def test_r11_verify_many_birim(self):
        cagrilar = []
        def sahte(argv, **kw):
            cagrilar.append((argv, kw))
            return type("R", (), {"returncode": 0})()
        self.assertTrue(control.win_acl_verify_many([], runner=sahte))
        self.assertEqual(cagrilar, [])  # bos liste surec baslatmaz
        yollar = ["C:\\x\\a", "C:\\x\\b"]
        self.assertTrue(control.win_acl_verify_many(yollar, owner=True, runner=sahte))
        self.assertEqual(len(cagrilar), 1)  # N yol tek surec
        argv, kw = cagrilar[0]
        self.assertEqual(json.loads(kw["input"]), yollar)  # yollar stdin JSON'da
        script = control.base64.b64decode(argv[argv.index("-EncodedCommand") + 1]).decode("utf-16le")
        for y in yollar:
            self.assertNotIn(y, script)  # yol script metnine gomulmez
        self.assertIn("GetOwner", script)  # owner=True sahiplik sinamasini ekler
        self.assertFalse(control.win_acl_verify_many(yollar, runner=lambda *a, **k: type("R", (), {"returncode": 1})()))
        def hata(*a, **k):
            raise subprocess.TimeoutExpired(a[0], 15)
        self.assertFalse(control.win_acl_verify_many(yollar, runner=hata))  # zaman asimi fail-closed

    # 18) D-250 R12: receipts() Windows dalinda scan basina tek toplu cagri, kume ayni, owner=True; red -> fail-closed
    def test_r12_receipts_toplu(self):
        cagrilar = []
        def sahte_many(yollar, owner=False, runner=None):
            cagrilar.append((list(yollar), owner))
            return True
        jid = "0" * 64
        klasor = Path(self.tokens.name) / "pilot-closures" / jid
        klasor.mkdir(parents=True)
        (klasor / "makbuz.x").write_bytes(b"x")
        def nt(many):
            return (patch.object(control, "_is_nt", return_value=True),
                    patch.object(control, "win_acl_verify_many", side_effect=many),
                    patch.object(control, "protect_directory", return_value=None))
        p1, p2, p3 = nt(sahte_many)
        with p1, p2, p3:
            pilot.receipts(jid, proof=None)
        self.assertEqual(len(cagrilar), 1)  # scan basina en cok 1 dogrulama sorgusu
        yollar, owner = cagrilar[0]
        self.assertTrue(owner)  # sahiplik sinamasi dusmez (O-1b)
        beklenen = {str(klasor.parent), str(klasor), str(klasor / "makbuz.x")}  # O-1a: kume = eski per-path kumesi
        rp = os.path.realpath  # windows CI'da temp kok 8.3 kisa adli gelir (RUNNER~1); realpath uzun ada cozer (olculdu)
        self.assertEqual({rp(y) for y in yollar}, {rp(b) for b in beklenen})
        p1, p2, p3 = nt(lambda *a, **k: False)
        with p1, p2, p3, self.assertRaises(ValueError):
            pilot.receipts(jid, proof=None)  # ACL reddi fail-closed

    # 19) D-250 R13 (windows CI): gercek ACL uzerinde tekli/toplu esdegerlilik
    def test_r13_gercek_esdegerlik(self):
        if os.name != "nt":
            return  # gercek ACL olcumu yalniz windows CI job'unda (posix'te runner yok)
        with tempfile.TemporaryDirectory() as d:
            control.protect_directory(d)
            self.assertEqual(control._win_acl_verify(d, owner=True), control.win_acl_verify_many([d], owner=True))
            self.assertTrue(control.win_acl_verify_many([d], owner=True))
            self.assertEqual(control._win_acl_verify(d, owner=False), control.win_acl_verify_many([d], owner=False))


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
