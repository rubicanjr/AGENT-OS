"""Offline Control-to-card contract. No provider credentials, no network, no real sessions."""
import io
import json
import multiprocessing as mp
import os
import re
import secrets
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from email.message import Message
from functools import partial
from pathlib import Path
from unittest.mock import patch

import d205_evidence as evidence
import office_bridge as bridge
import office_control as control
import office_pairing
import office_pilot as pilot
import office_stream as stream

A, B = "D205-A", "D205-B"
SID = "devin-" + "2" * 32
spawn = mp.get_context("spawn")

def paired():
    store = office_pairing.Pairing(secrets.token_urlsafe())
    return partial(control.run_intent, "pilot", pairing=store, session=store.redeem(office_pairing.issue(store.key)))

def intent(task, **extra):
    return dict(kind="pilot", decision_id="D-209", task_id=task, **extra)

def bitmis(method, sid, sure=None):
    """D-270: saglayici, yazilan kimligi bitmis oturum olarak dogrular."""
    return 200, dict(org_id=control.durdur.kurulus(), session_id=sid, created_at=time.time(), status="exit")

def confirm(call, body):
    return dict(body, confirm=True, approval=call(body)[1]["approval"])

def close_body(task, outcome, sid):
    card, target, _ = pilot.lookup(task)
    return intent(task, mode="close", outcome=outcome, provider_session_id=sid, source_sha=card["source_sha"],
                  provider_verified=True, evidence_ref="case-" + task, **target)

def worker(task, mode, counter, queue, barrier, release, delivery):
    def fetch(body=None, session=None):
        if session:
            return dict(status="running", status_detail="finished", session_id=session, structured_output=delivery)
        with counter.get_lock():
            counter.value += 1
        if mode == "missing_session":
            return {}
        if mode == "submission_uncertain":
            raise TimeoutError
        if mode == "race":
            if not release.wait(25):
                raise AssertionError("deadlock")
            raise TimeoutError
        return dict(session_id=SID)
    with patch("socket.socket", side_effect=AssertionError) as network, patch.object(
            pilot, "submit", partial(pilot.submit, fetch=fetch)), patch.object(pilot, "threading") as threads:
        call = paired()
        request = confirm(call, intent(task))
        if barrier:
            barrier.wait(25)
        if mode == "fast" and task == B:
            assert release.wait(25)
        if mode == "stop":
            pilot.evidence.reference = lambda sha: os._exit(0)
        code, result = call(request)
        if threads.Thread.called:
            pilot.collect(*threads.Thread.call_args.kwargs["args"])
        card = pilot.card_for(task)
        if not threads.Thread.called:
            assert result.get("card") == card
        queue.put((code, result.get("error"), card, os.getpid(), network.call_count))

def sample(sha, task, workspace):
    # Independently reproduce D-205_REPORT L49-52 from two files in an isolated snapshot.
    result = dict(task_id=task, source_sha=sha, files=[])
    for field, path in [("report_blob", evidence.REPORT), ("server_blob", evidence.SERVER)]:
        output = workspace / path
        output.parent.mkdir(parents=True, exist_ok=True)
        raw = subprocess.check_output(["git", "show", sha + ":" + path], cwd=evidence.ROOT)
        output.write_bytes(raw)
        result[field] = subprocess.check_output(["git", "hash-object", "--no-filters", str(output)],
                                                cwd=evidence.ROOT, text=True).strip()
    for index, line in enumerate((workspace / evidence.SERVER).read_text(encoding="utf8").splitlines(), 1):
        m = re.fullmatch(r'    "([^"]+\.(glb|js))": "([a-f0-9]{64})",', line)
        if m:
            folder = "superagent/09_visualization" if m[2] == "glb" else "AGENT_OS_3D_YERLESIM"
            result["files"].append(dict(path=folder + "/" + m[1], source_line=index, doc_lines=[49, 50, 51, 52]))
    return result

class PilotTests(unittest.TestCase):
    def setUp(self):
        if self._testMethodName.startswith("test_R"):
            blocked = patch("socket.socket", side_effect=AssertionError)
            blocked.start()
            self.addCleanup(blocked.stop)
        self.isolate()
    def isolate(self):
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
        saglayici = patch.object(control.durdur, "istek", bitmis)
        saglayici.start()
        self.addCleanup(saglayici.stop)
        self.task = "D205-OK"
        self.sha = evidence.source_sha()
        self.sid = "devin-" + "0" * 32
        self.payload = sample(self.sha, self.task, self.root / "snapshot")
        self.requests = []
        self.key = secrets.token_urlsafe()
        self.pairing = office_pairing.Pairing(self.key)
        self.session = self.pairing.redeem(office_pairing.issue(self.key))
    def intent(self, task, **kwargs):
        return control.run_intent("pilot", intent(task, **kwargs), pairing=self.pairing, session=self.session)
    def send(self, task):
        status, challenge = self.intent(task)
        self.assertEqual(status, 200)
        self.assertTrue(challenge["needs_confirm"])
        status, result = self.intent(task, approval=challenge["approval"], confirm=True)
        self.assertEqual(status, 200)
        return result["card"]
    def provider(self, body=None, session=None):
        if body:
            self.requests.append(body)
            return {"session_id": self.sid}
        return dict(session_id=session, status="running", status_detail="finished", structured_output=self.payload)
    def run_case_submit_only(self, task):
        self.payload["task_id"] = task
        card = pilot.submit(task, fetch=self.provider)
        self.assertEqual(card["state"], "IN_PROGRESS")
        return card

    def run_case(self, task):
        self.payload["task_id"] = task
        threads = []
        def track(*args, **kwargs):
            threads.append(threading.Thread(*args, **kwargs))
            return threads[-1]
        with patch.object(pilot, "submit", partial(pilot.submit, fetch=self.provider)), patch.object(pilot, "threading") as pool:
            pool.Thread.side_effect = track
            self.send(task)
            for worker in threads:
                worker.join(10)
                self.assertFalse(worker.is_alive())
            card = self.send(task)
        self.assertEqual(len(self.requests), 1)
        self.assertIn(self.sha, self.requests[0]["prompt"])
        self.assertEqual(card, pilot.card_for(task))
        self.assertEqual(stream.states(pilot.events())[task]["state"], card["state"])
        print("CONTRACT", task, self.sha, card["state"], card["verification"], len(card["files"]))
        return card
    def test_valid(self):
        card = self.run_case(self.task)
        self.assertEqual((card["state"], card["verification"]), ("WAITING_DECISION", "verified"))
        self.assertEqual(card["files"], self.payload["files"])
        self.assertEqual(len(card["files"]), 14)
    def test_bare_session_id(self):
        self.sid = "3" * 32
        card = self.run_case("D205-BARE")
        self.assertEqual((card["state"], card["verification"]), ("WAITING_DECISION", "verified"))
        self.assertEqual(card["session_id"], "3" * 32)
    def test_waiting_user_verified(self):
        def waiting(body=None, session=None):
            if body:
                self.requests.append(body)
                return {"session_id": self.sid}
            return dict(session_id=session, status="running", status_detail="waiting_for_user",
                        structured_output=self.payload)
        self.provider = waiting
        card = self.run_case("D205-WAIT")
        self.assertEqual((card["state"], card["verification"]), ("WAITING_DECISION", "verified"))
    def test_waiting_user_no_output(self):
        def waiting(body=None, session=None):
            if body:
                self.requests.append(body)
                return {"session_id": self.sid}
            return dict(session_id=session, status="running", status_detail="waiting_for_user")
        self.provider = waiting
        card = self.run_case("D205-WAITX")
        self.assertEqual((card["state"], card["verification"]), ("ON_HOLD", "builder_stopped"))
    def test_suspended_valid_output_verified(self):
        # D-230: bulut cadence'i bitis penceresini kacirir; suspended/inactivity + gecerli cikti -> verified
        def suspended(body=None, session=None):
            if body:
                self.requests.append(body)
                return {"session_id": self.sid}
            return dict(session_id=session, status="suspended", status_detail="inactivity",
                        structured_output=self.payload)
        self.provider = suspended
        card = self.run_case("D205-SUSP")
        self.assertEqual((card["state"], card["verification"]), ("WAITING_DECISION", "verified"))
        self.assertEqual(len(card["files"]), 14)
    def test_suspended_no_output_stopped(self):
        def suspended(body=None, session=None):
            if body:
                self.requests.append(body)
                return {"session_id": self.sid}
            return dict(session_id=session, status="suspended", status_detail="inactivity")
        self.provider = suspended
        card = self.run_case("D205-SUSPX")
        self.assertEqual((card["state"], card["verification"]), ("ON_HOLD", "builder_stopped"))
    def test_suspended_forged_output_not_verified(self):
        # uydurma cikti blobs_match'i gecemez: suspended + bozuk cikti verified OLAMAZ
        def forged(body=None, session=None):
            if body:
                self.requests.append(body)
                return {"session_id": self.sid}
            bad = dict(self.payload, report_blob="0" * 40)
            return dict(session_id=session, status="suspended", status_detail="inactivity",
                        structured_output=bad)
        self.provider = forged
        card = self.run_case("D205-SUSPF")
        self.assertNotEqual((card["state"], card["verification"]), ("WAITING_DECISION", "verified"))
    def test_suspended_forged_lines_not_verified(self):
        # O-3: gercek sahtecilik vektoru — dogru blob id'leri + uydurma files satiri (yanlis source_line)
        def forged(body=None, session=None):
            if body:
                self.requests.append(body)
                return {"session_id": self.sid}
            fake_files = [dict(f, source_line=f["source_line"] + 1) for f in self.payload["files"]]
            bad = dict(self.payload, files=fake_files)
            return dict(session_id=session, status="suspended", status_detail="inactivity",
                        structured_output=bad)
        self.provider = forged
        card = self.run_case("D205-SUSPFL")
        self.assertNotEqual((card["state"], card["verification"]), ("WAITING_DECISION", "verified"))
    def test_suspended_error_detail_not_verified(self):
        # O-1: inactivity disi suspend (hata/kota/kullanici) verify akisina GIREMEZ
        def suspended(body=None, session=None):
            if body:
                self.requests.append(body)
                return {"session_id": self.sid}
            return dict(session_id=session, status="suspended", status_detail="error",
                        structured_output=self.payload)
        self.provider = suspended
        card = self.run_case("D205-SUSPE")
        self.assertEqual((card["state"], card["verification"]), ("ON_HOLD", "builder_stopped"))
    def sync_repo(self):
        """Gecici bare remote + bos calisma kopyasi; sync env hazir."""
        base = tempfile.mkdtemp(dir=stream.ROOT, prefix=".d209-sync-")
        import shutil, stat
        def _force(func, target, _exc):
            os.chmod(target, stat.S_IWRITE)
            func(target)
        self.addCleanup(lambda: shutil.rmtree(base, ignore_errors=False, onerror=_force)
                        if os.path.exists(base) else None)
        remote = os.path.join(base, "remote.git")
        work = os.path.join(base, "work")
        for path, argv in ((remote, ["git", "init", "--bare", remote]),
                           (work, ["git", "init", work])):
            subprocess.run(argv, check=True, capture_output=True)
        subprocess.run(["git", "remote", "add", "origin", remote], check=True, capture_output=True, cwd=work)
        env = patch.dict(os.environ, {"AGENT_OS_PILOT_SYNC": "1", "AGENT_OS_PILOT_SYNC_REPO": work,
                                      "DEVIN_ORG_ID": "org-" + "0" * 32, "DEVIN_API_KEY": "test",
                                      "AGENT_OS_PILOT_QUOTA_ONLY": "confirmed"})
        env.start()
        self.addCleanup(env.stop)
        return remote, work

    def remote_journal(self, remote):
        result = subprocess.run(["git", "show", "refs/heads/pilot-state:pilot.jsonl"],
                                capture_output=True, cwd=remote)
        return result.stdout if result.returncode == 0 else b""

    def test_sync_roundtrip_cloud(self):
        import office_pilot_sync as sync
        import office_pilot_cloud as cloud
        remote, work = self.sync_repo()
        self.run_case_submit_only("D205-SYNC")
        data = self.path.read_bytes()
        pushed = self.remote_journal(remote)
        self.assertEqual(pushed, data)
        self.assertIn(b"SCHEDULED", pushed)
        # bulut tek-gecis: waiting_for_user + gecerli cikti -> verified, remote guncellendi
        def fake_api(body=None, session=None):
            return dict(session_id=session, status="running", status_detail="waiting_for_user",
                        structured_output=self.payload)
        with patch.object(pilot, "api", fake_api), patch.dict(os.environ, {
                "GITHUB_ACTIONS": "true", "PILOT_COLLECT_INTERVAL": "1"}):
            self.assertEqual(cloud.main(), 0)
        pushed2 = self.remote_journal(remote)
        self.assertIn(b"WAITING_DECISION", pushed2)
        self.assertIn(b"verified", pushed2)
        sync_enabled = sync.enabled()
        self.assertTrue(sync_enabled)

    def test_cloud_loop_waits_and_verifies(self):
        import office_pilot_cloud as cloud
        remote, work = self.sync_repo()
        self.run_case_submit_only("D205-LOOP")
        cevaplar = [
            dict(status="running", status_detail="working", structured_output=None),
            dict(status="running", status_detail="waiting_for_user", structured_output=self.payload),
        ]
        def fake_api(body=None, session=None):
            return dict(cevaplar.pop(0) if cevaplar else cevaplar_son, session_id=session)
        cevaplar_son = dict(status="running", status_detail="waiting_for_user", structured_output=self.payload)
        with patch.object(pilot, "api", fake_api), patch.dict(os.environ, {
                "GITHUB_ACTIONS": "true", "PILOT_COLLECT_INTERVAL": "1", "PILOT_COLLECT_BUDGET": "20"}):
            self.assertEqual(cloud.main(), 0)
        pushed = self.remote_journal(remote)
        self.assertIn(b"WAITING_DECISION", pushed)
        self.assertIn(b"verified", pushed)

    def test_cloud_loop_budget_no_terminal(self):
        import office_pilot_cloud as cloud
        remote, work = self.sync_repo()
        self.run_case_submit_only("D205-BUDGET")
        def fake_api(body=None, session=None):
            return dict(session_id=session, status="running", status_detail="working", structured_output=None)
        before = self.remote_journal(remote)
        with patch.object(pilot, "api", fake_api), patch.dict(os.environ, {
                "GITHUB_ACTIONS": "true", "PILOT_COLLECT_INTERVAL": "1", "PILOT_COLLECT_BUDGET": "2"}):
            self.assertEqual(cloud.main(), 0)
        after = self.remote_journal(remote)
        self.assertEqual(before, after)
        self.assertNotIn(b"verified", after or b"")

    def test_cloud_loop_persistent_error_exit3(self):
        import office_pilot_cloud as cloud
        remote, work = self.sync_repo()
        self.run_case_submit_only("D205-PERR")
        def bozuk(body=None, session=None):
            raise OSError("api down")
        with patch.object(pilot, "api", bozuk), patch.dict(os.environ, {
                "GITHUB_ACTIONS": "true", "PILOT_COLLECT_INTERVAL": "1", "PILOT_COLLECT_BUDGET": "2"}):
            self.assertEqual(cloud.main(), 3)

    def test_cloud_loop_transient_error_then_clean(self):
        import office_pilot_cloud as cloud
        remote, work = self.sync_repo()
        self.run_case_submit_only("D205-TERR")
        cevap = dict(status="running", status_detail="waiting_for_user", structured_output=self.payload)
        state = {"n": 0}
        def once_bozuk(body=None, session=None):
            state["n"] += 1
            if state["n"] == 1:
                raise OSError("transient")
            return dict(cevap, session_id=session)
        with patch.object(pilot, "api", once_bozuk), patch.dict(os.environ, {
                "GITHUB_ACTIONS": "true", "PILOT_COLLECT_INTERVAL": "1", "PILOT_COLLECT_BUDGET": "20"}):
            self.assertEqual(cloud.main(), 0)
        self.assertIn(b"verified", self.remote_journal(remote))

    def test_cloud_env_invalid_exit2(self):
        import office_pilot_cloud as cloud
        remote, work = self.sync_repo()
        with patch.dict(os.environ, {"GITHUB_ACTIONS": "true", "PILOT_COLLECT_INTERVAL": "abc"}):
            self.assertEqual(cloud.main(), 2)
        with patch.dict(os.environ, {"GITHUB_ACTIONS": "true", "PILOT_COLLECT_INTERVAL": "9999"}):
            self.assertEqual(cloud.main(), 2)

    def test_sync_dispatch_not_in_gha(self):
        # D-232: GHA icinde dispatch cagrilmaz (kendini besleyen kuyruk yok)
        import office_pilot_sync as sync_mod
        with patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}),              patch.object(sync_mod.subprocess, "Popen") as pop:
            sync_mod.dispatch()
        pop.assert_not_called()

    def test_cloud_chain_positive(self):
        # D-232 D-2 + tur-4 O-1: uretim yolu subprocess.run — basari/red/timeout/sinir/token ayri assert
        import subprocess as sp
        import office_pilot_cloud as cloud
        env = {"GITHUB_ACTIONS": "true", "GH_TOKEN": "x"}
        def kos(none=False, side=None, rc=0, depth=0):
            with patch.dict(os.environ, env), patch.object(cloud.subprocess, "run", side_effect=side) as run:
                if not side:
                    run.return_value.returncode = rc
                if none:
                    os.environ.pop("GH_TOKEN", None)
                cloud.chain(1, depth)
            return run
        run = kos()
        run.assert_called_once()
        argv = run.call_args[0][0]
        for parcali in ("--ref", "master", "depth=1"):
            self.assertIn(parcali, argv)
        self.assertEqual(run.call_args[1].get("timeout"), 30)
        kos(rc=1)  # red kodu -> stderr uyari, istisna firlamaz
        kos(side=sp.TimeoutExpired("gh", 30))  # timeout -> yutulur
        self.assertFalse(kos(depth=cloud.CHAIN_MAX).called)  # sinirda zincirleme YOK
        self.assertFalse(kos(none=True).called)  # token yoksa zincirleme YOK

    def alien_push(self, remote, work, content, name="alien"):
        alien = os.path.join(os.path.dirname(work), name)
        for cmd in (["git", "clone", remote, alien],
                    ["git", "config", "user.email", "a@a"],
                    ["git", "config", "user.name", "a"]):
            subprocess.run(cmd, check=True, capture_output=True, cwd=alien if os.path.isdir(alien) else None)
        with open(os.path.join(alien, "pilot.jsonl"), "wb") as f:
            f.write(content)
        for cmd in (["git", "add", "pilot.jsonl"], ["git", "commit", "-m", "x"],
                    ["git", "push", "origin", "HEAD:pilot-state"]):
            subprocess.run(cmd, check=True, capture_output=True, cwd=alien)

    def test_sync_conflict_failclosed(self):
        import office_pilot_sync as sync
        remote, work = self.sync_repo()
        # uzaktan yabanci bir satir: pilot-state dalini baska icerikle baslat
        self.alien_push(remote, work, b'{"alien":1}\n')
        # yerel journal remote devami degil -> push reddedilmeli (fail-closed)
        self.path.write_bytes(b'{"local":1}\n')
        self.assertFalse(sync.push(self.path))

    def test_sync_pull_diverged_failclosed(self):
        import office_pilot_sync as sync
        remote, work = self.sync_repo()
        self.alien_push(remote, work, b'{"remote":1}\n', "alien2")
        # yerel dosya remote'un uzantisi DEGIL (sapma) -> pull fail-closed
        self.path.write_bytes(b'{"local":9}\n')
        with self.assertRaises(ValueError):
            sync.pull(self.path)
        # uzanti durumunda pull uygulanir
        self.path.write_bytes(b'{"remote":1}\n{"local":2}\n'[:0])
        sync.pull(self.path)
        self.assertEqual(self.path.read_bytes(), b'{"remote":1}\n')

    def close_card(self):
        self.seed("missing_session")
        call = paired()
        body = close_body(A, "not_created", None)
        self.assertEqual(call(confirm(call, body))[0], 200)
        proofs = list(control.token_dir().rglob("*.json"))
        self.assertEqual(len(proofs), 1)
        return proofs[0]

    def lenient(self):
        env = patch.dict(os.environ, {"GITHUB_ACTIONS": "true"})
        env.start()
        self.addCleanup(env.stop)
        pilot.allow_lenient_close()
        self.addCleanup(setattr, pilot, "_LENIENT_CLOSE", False)

    def test_lenient_close_scan(self):
        # D-229 kabul 1/4: receipt yokken strict duser lenient gecer; bozuk receipt lenient'ta da reddedilir
        proof = self.close_card()
        pilot.lookup(A)
        proof.write_bytes(proof.read_bytes() + b" ")
        self.lenient()
        with self.assertRaises(ValueError):
            pilot.lookup(A)
        proof.unlink()
        self.assertEqual(pilot.lookup(A)[0]["verification"], "closed_not_created")
        pilot._LENIENT_CLOSE = False
        with self.assertRaises(ValueError):
            pilot.lookup(A)
        print("D229 lenient: bozuk-receipt=fail receipt-yok=pass strict=fail-closed")

    def test_lenient_forged_closure(self):
        # D-229 kabul 2: yapisal bozuk closure lenient'ta da reddedilir
        proof = self.close_card()
        proof.unlink()
        lines = [json.loads(raw) for raw in self.path.read_text().splitlines()]
        detail = json.loads(lines[-1]["detail"])
        detail["closure"]["operator"] = "NotRubi"
        lines[-1]["detail"] = json.dumps(detail, ensure_ascii=False)
        lines[-1]["evidence_sha256"] = stream.sha16(lines[-1]["detail"])
        self.path.write_bytes(b"".join(pilot.canonical(line) + b"\n" for line in lines))
        self.lenient()
        with self.assertRaises(ValueError):
            pilot.lookup(A)
        print("D229 lenient: forged-closure=fail")

    def test_lenient_guard(self):
        # D-229 kabul 3: GITHUB_ACTIONS=true olmadan aktivasyon reddedilir
        self.assertFalse(pilot._LENIENT_CLOSE)
        with patch.dict(os.environ, {"GITHUB_ACTIONS": ""}):
            with self.assertRaises(ValueError):
                pilot.allow_lenient_close()
        self.assertFalse(pilot._LENIENT_CLOSE)
        with patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}):
            pilot.allow_lenient_close()
        self.assertTrue(pilot._LENIENT_CLOSE)
        pilot._LENIENT_CLOSE = False
        print("D229 guard: envsiz=fail gha=pass")

    def test_sync_push_error_rollback(self):
        import office_pilot_sync as sync
        self.sync_repo()
        before = self.path.read_bytes() if self.path.exists() else b""
        with patch.object(sync, "remote_tip", side_effect=OSError("networkdown")):
            self.assertRaises((ValueError, OSError), pilot.submit, "D205-ROLL", fetch=self.provider)
        # rollback gercekten truncate etti: journal push oncesiyle bayt-esit
        self.assertEqual(self.path.read_bytes(), before)
        self.assertIsInstance(pilot.events(), list)

    def test_bad_citation(self):
        self.payload["files"][0]["doc_lines"][-1] += 1
        card = self.run_case("D205-BAD")
        self.assertEqual((card["state"], card["verification"]), ("ON_HOLD", "document_line_mismatch"))
    def test_public_bridge_hides_card(self):
        card = self.run_case(self.task)
        call, private_values = paired(), ["Rubi", SID, "case-D205-", "closed_"]
        for task, sid in ((A, SID), (B, None)):
            self.seed("missing_session", task)
            body = close_body(task, "terminated" if sid else "not_created", sid)
            private_values.extend([body["event_sha256"], body["journal_id"]])
            self.assertEqual(call(confirm(call, body))[0], 200)
        self.assertEqual(pilot.card_for(self.task), card)
        stream.emit("D-209", "D205-OLD", "SYSTEM", "TRANSITION:ON_HOLD",
                    detail=json.dumps({"session_id": "old-session", "verification": "old-result"}),
                    path=str(self.path))
        normal = stream.emit("D-208", "T1", "SYSTEM", "TRANSITION:IN_PROGRESS",
                             detail="public", path=str(self.path))["record"]
        original = self.path.read_bytes()
        _, _, replies = bridge._probe(str(self.path), [("GET", path) for path in bridge.ROUTES])
        for status, body, _ in replies:
            self.assertEqual(status, 200)
            for private in [*private_values, "old-session", "old-result", self.sid, card["verification"], self.sha]:
                self.assertNotIn(private, json.dumps(body))
        public = dict(zip(bridge.ROUTES, [body for _, body, _ in replies]))
        events, snapshot = public["/events"], public["/snapshot"]
        self.assertEqual(events, snapshot["events"])
        self.assertEqual(len(events), snapshot["seq"])
        self.assertEqual(events[-1], normal.to_dict())
        self.assertEqual(public["/board"]["rows"], snapshot["rows"])
        self.assertIn(["IN_PROGRESS", "T1", "D-208", "SYSTEM", "OK"], snapshot["rows"])
        self.assertEqual(snapshot["waiting"], [self.task])
        self.assertIn(["WAITING_DECISION", self.task, "D-209", "VERIFIER", "OK"], snapshot["rows"])
        self.assertEqual({e["task_id"] for e in events[:-1]}, {"D205-OLD", self.task, A, B})
        for event in events[:-1]:
            self.assertEqual(set(event), {"seq", "ts", "decision_id", "task_id", "role", "action", "status"})
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(call(intent("D205-C"))[0], 503)
        self.assertEqual(self.path.read_bytes(), original)
        print("R10 Bridge routes", len(replies), "closures=2 old=503")
    def test_local_verifier_ignores_only_pilot_runtime(self):
        self.send(self.task)
        claim = self.root / (self.task + ".claim")
        self.assertTrue(self.path.is_file() and claim.is_file())
        shortest = self.root / "D205-1.claim"
        longest = self.root / ("D205-" + "A0_-" * 4 + "AB.claim")
        shortest.touch()
        longest.touch()
        unrelated = ["other.claim", "D205-OK.bak.claim", "D205-" + "A" * 19 + ".claim", "other.py",
                     "nested/pilot.jsonl", "nested/D205-OK.claim", "nested/.d209-test/pilot.jsonl",
                     "D205-DIR.claim/source.py"]
        for name in unrelated:
            file = self.root / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.touch()
        output = subprocess.check_output(
            [sys.executable, "-B", "scripts/ci_gate.py", "--frozen-only", "--allowlist",
             "superagent/03_briefs/D-209_allowlist.json"], cwd=evidence.ROOT, text=True, encoding="utf8")
        for file in (self.path, claim, shortest, longest):
            self.assertNotIn(file.relative_to(evidence.ROOT).as_posix(), output)
        for name in unrelated + ["snapshot/" + evidence.SERVER]:
            self.assertIn((self.root / name).relative_to(evidence.ROOT).as_posix(), output)
    def test_invalid_pilot_folder_stays_visible(self):
        with tempfile.TemporaryDirectory(dir=stream.ROOT, prefix=".d209-invalid.") as folder:
            files = [Path(folder) / name for name in ("pilot.jsonl", "D205-OK.claim")]
            for file in files:
                file.touch()
            for case in ("true", "false"):
                paths = subprocess.check_output(
                    ["git", "-c", "core.ignorecase=" + case, "ls-files", "--others",
                     "--exclude-standard", "--", folder], cwd=evidence.ROOT, text=True)
                self.assertCountEqual(paths.splitlines(), [f.relative_to(evidence.ROOT).as_posix() for f in files])
    def test_absent_access(self):
        with patch.object(pilot.http.client, "HTTPSConnection", side_effect=AssertionError):
            card = self.send("D205-ACCESS")
        self.assertEqual(card["state"], "ON_HOLD")
        self.assertIsNone(card["session_id"])
        self.assertEqual(card["verification"], "api_unavailable")
    def test_no_quota(self):
        with patch.dict(os.environ, DEVIN_ORG_ID="org-" + "1"*32, DEVIN_API_KEY="test-only"):
            with patch.object(pilot.http.client, "HTTPSConnection", side_effect=AssertionError):
                self.assertEqual(self.send(self.task)["verification"], "quota_unconfirmed")
    def test_invalid_rows(self):
        for update in [dict(path="../other"), dict(source_line=28), dict(doc_lines=[49]),
                       dict(path=self.payload["files"][1]["path"])]:
            rows = self.payload["files"].copy()
            rows[0] = dict(rows[0], **update)
            output = dict(self.payload, files=rows)
            self.assertNotEqual(evidence.verify(self.task, self.sha, output)[0], "verified")
        for update in [dict(task_id="D205-X"), dict(source_sha="a"*40), dict(files=[])]:
            output = dict(self.payload, **update)
            self.assertNotEqual(evidence.verify(self.task, self.sha, output)[0], "verified")
    def test_wrong_blobs(self):
        self.payload["report_blob"] = "0"*40
        self.assertEqual(self.run_case("D205-BLOB")["verification"], "source_blob_mismatch")
    def test_wrong_session(self):
        provider = self.provider
        def wrong(body=None, session=None):
            return provider(body, "devin-" + "1"*32)
        self.provider = wrong
        self.assertEqual(self.run_case("D205-SESSION")["verification"], "session_mismatch")
    def test_duplicate_timeout(self):
        def lost(body):
            self.requests.append(body)
            with self.assertRaises(BlockingIOError):
                pilot.submit("D205-OTHER", self.provider)
            raise TimeoutError()
        with ThreadPoolExecutor(6) as pool:
            list(pool.map(lambda _: pilot.submit(self.task, lost), range(6)))
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(pilot.card_for(self.task)["state"], "ON_HOLD")
        self.path.write_bytes(b"")
        with self.assertRaises(FileExistsError):
            pilot.submit(self.task, lost)
        self.assertEqual(len(self.requests), 1)
    def test_confirmation(self):
        self.assertEqual(self.intent("BAD")[0], 400)
        self.assertEqual(self.intent(self.task, command="ignored")[0], 400)
        proof = self.intent(self.task)[1]["approval"]
        self.assertEqual(self.intent("D205-NEW", confirm=True, approval=proof)[0], 409)
        self.assertFalse(self.path.exists())
        self.assertTrue(control._bad_emit(dict(task_id=self.task, action="TRANSITION:DONE",
                                               status="OK", role="BUILDER")))
    def test_main_protected(self):
        os.environ.pop(stream.ENV)
        self.assertFalse(pilot.available())
        self.assertEqual(self.intent(self.task)[0], 403)
        self.assertFalse(self.path.exists())
    def test_office_http(self):
        server = control.make_server(port=0, token=self.key)
        self.addCleanup(server.server_close)
        thread = threading.Thread(target=server.serve_forever, args=(0.02,))
        thread.start()
        self.addCleanup(thread.join, 5)
        self.addCleanup(server.shutdown)
        headers = {"Origin": control.ORIGIN, "Content-Type": "application/json"}

        def post(path, payload, expected=200):
            conn = control.http.client.HTTPConnection(*server.server_address, timeout=5)
            try:
                conn.request("POST", path, json.dumps(payload), headers)
                response = conn.getresponse()
                self.assertEqual(response.status, expected)
                return json.loads(response.read())
            finally:
                conn.close()

        ticket = office_pairing.issue(self.key)
        headers["X-Office-Session"] = post("/pair", {"ticket": ticket})["session"]
        body = dict(kind="pilot", decision_id="D-209", task_id="D205-HTTP")
        challenge = post("/intent", body)
        self.assertFalse(self.path.exists())
        result = post("/intent", dict(body, confirm=True, approval=challenge["approval"]))
        card = post("/pilot", {"task_id": body["task_id"]})["card"]
        self.assertEqual(card, result["card"])
        self.assertEqual((card["state"], card["verification"]), ("ON_HOLD", "api_unavailable"))
        self.assertNotIn(headers["X-Office-Session"], self.path.read_text(encoding="utf8"))
        private = self.run_case(self.task)
        lookup = {"task_id": self.task}
        self.assertEqual(post("/pilot", lookup)["card"], private)
        del headers["X-Office-Session"]
        self.assertNotIn("card", post("/pilot", lookup, 401))
        headers["X-Office-Token"] = self.key
        self.assertNotIn("card", post("/pilot", lookup, 403))

    def test_R10(self):
        for prior in sorted(pilot.DELIVERY | {"api_unavailable", "quota_unconfirmed"}):
            self.isolate()
            if prior == "verified":
                os.environ[control.TDIR_ENV] = str(control.token_dir() / "agent_os")
                self.assertTrue(control._persist(self.key))
                self.run_case(A)
                self.requests.clear()
            elif prior in pilot.DELIVERY: self.seed(prior)
            else:
                with patch.dict(os.environ, DEVIN_ORG_ID="org-"+"1"*32, DEVIN_API_KEY="test" if prior.startswith("quota") else ""):
                    self.assertEqual(self.send(A)["verification"], prior)
            self.sid = SID
            self.assertEqual(self.run_case(B)["verification"], "verified")
            print("R10", prior, "B=verified +1")
    def snapshot(self):
        # D-233: pairing_sessions.store yeni kalici artefakt — redeem/sliding yazimlari journal-butunlugu
        # invariant'iyla ilgisiz; store sozlesmesi test_pairing_store.py'de ayrica olculur.
        store = control.token_dir() / "pairing_sessions.store"  # D-3: yol-bazli muafiyet (ad-bazli degil)
        return {p: (p.read_bytes(), p.stat().st_mtime_ns) for folder in (self.root, control.token_dir())
                for p in folder.rglob("*") if p.is_file() and p != store}
    def block(self, task=B):
        call = paired()
        self.assertEqual(call(confirm(call, intent(task))), (409, {"error": "pilot_busy"}))
        self.assertIsNone(pilot.card_for(task))
    def seed(self, reason, task=A):
        known = reason in pilot.WATCH or reason in pilot.DELIVERY or reason == "progress"
        card = dict(task_id=task, source_sha=self.sha, session_id=None, files=[], report=evidence.REPORT, server=evidence.SERVER)
        (self.root / (task + ".claim")).write_bytes((self.sha + "\n").encode())
        def add(state, verdict, role="SYSTEM"):
            card.update(state=state, verification=verdict)
            stream.emit("D-209", task, role, stream.TRANS + state, detail=json.dumps(card), path=str(self.path))
        add("SCHEDULED", "pending")
        if known:
            card["session_id"] = self.sid
            add("IN_PROGRESS", "pending", "BUILDER")
        if reason not in ("scheduled", "progress"):
            add("ON_HOLD", reason, "VERIFIER" if reason in pilot.DELIVERY else "SYSTEM")
        return card
    def test_R1_R2_R3(self):
        for verdict in sorted(pilot.UNCERTAIN | {"scheduled", "progress"}):
            self.isolate()
            if verdict in ("submission_uncertain", "missing_session"):
                self.processes(verdict, [A], 1)
                card = pilot.card_for(A)
                self.assertEqual((card["state"], card["verification"]), ("ON_HOLD", verdict))
                print("R1", verdict, "200 ON_HOLD creates=1")
            else:
                card = self.seed(verdict)
            self.processes("restart", [A], 0, card)
            self.processes("restart", [B], 0)
            self.assertEqual(len(list(self.root.glob("*.claim"))), 1)
            if verdict in ("scheduled", "progress"):
                self.assertEqual(paired()(close_body(A, "terminated", self.sid))[0], 409)
            print("R2/R3", verdict, "A=200 same B=409 no card creates=0")
    def test_R4_R5(self):
        self.seed("submission_uncertain")
        call, body = paired(), close_body(A, "not_created", None)
        before = self.snapshot()
        handler = control.Handler.__new__(control.Handler)
        handler.path, handler.token, handler.pairing = "/intent", self.key, self.pairing
        for headers, code in [({}, 401), ({"X-Office-Token": self.key}, 403),
                              ({"Origin": "null", "X-Office-Session": self.session}, 403)]:
            handler.headers = Message()
            raw = json.dumps(body).encode()
            handler.rfile = io.BytesIO(raw)
            for k, v in dict(headers, **{"Content-Length": str(len(raw))}).items():
                handler.headers[k] = v
            with patch.object(handler, "_send") as reply:
                handler.do_POST()
                self.assertEqual(reply.call_args.args[0], code)
        self.assertEqual(control.run_intent("emit", dict(task_id=A, decision_id="D-209"))[0], 400)
        self.assertEqual(call({k:v for k,v in body.items() if k != "provider_verified"})[0], 400)
        for key, value in dict(extra=1, provider_verified=False, evidence_ref="", event_seq=True, outcome="timeout").items():
            self.assertEqual(call(dict(body, **{key: value}))[0], 400)
        for key, value in dict(task_id=B, journal_id="1"*64, source_sha="2"*40, event_sha256="3"*64, event_seq=1,
                               provider_session_id=SID, outcome="terminated", evidence_ref="case-2").items():
            changed = dict(confirm(call, body), **{key: value})
            self.assertEqual(call(changed), (409, {"error": "approval_expired"}))
            if key != "evidence_ref":
                self.assertEqual(call(dict(body, **{key: value}))[0], 409)
        request = confirm(call, body)
        self.assertEqual(paired()(request)[0], 409)
        with patch.object(call.keywords["pairing"], "clock", return_value=pilot.time.monotonic()+60):
            self.assertEqual(call(request)[0], 409)
        start = confirm(call, intent(B))
        call.keywords["pairing"].pilot_windows.clear()
        self.assertEqual(call(start)[0], 409)
        self.assertEqual(before, self.snapshot())
        print("R4 ON_HOLD denials creates=0 writes=0")
        for known in (True, False):
            for outcome in ("terminated", "not_created"):
                self.isolate()
                self.seed("result_timeout" if known else "missing_session")
                body = close_body(A, outcome, self.sid if outcome == "terminated" else None)
                before = self.snapshot()
                self.assertEqual(call(dict(body, evidence_ref=""))[0], 400)
                self.block()
                code = call(body)[0]
                self.assertEqual(code, 409 if known and outcome == "not_created" else 200)
                self.block()
                self.assertEqual(before, self.snapshot())
                print("R5", known, outcome, "absent=400 present=", code, "B=409 creates=0")
    def test_R6(self):
        for fault in ("partial", "gap", "duplicate", "digest", "order", "session", "missing", "orphan",
                      "sha", "fake", "lost", "one-sided", "changed", "permissions", "interrupt"):
            self.isolate()
            self.seed("result_timeout")
            body = close_body(A, "terminated", self.sid)
            call, claim = paired(), self.root / (A + ".claim")
            original = self.path.read_bytes()
            lines = list(map(json.loads, original.splitlines()))
            last = lines[-1]
            if fault == "partial": self.path.write_bytes(original + b"{")
            elif fault == "missing": claim.unlink()
            elif fault == "orphan": (self.root / (B + ".claim")).write_bytes(claim.read_bytes())
            elif fault == "sha": claim.write_bytes(b"f"*40 + b"\n")
            elif fault == "interrupt":
                with patch.object(stream, "emit", side_effect=OSError):
                    self.assertEqual(call(confirm(call, body))[0], 503)
                self.assertEqual(original, self.path.read_bytes())
            elif fault in ("lost", "one-sided", "changed", "permissions"):
                self.assertEqual(call(confirm(call, body))[0], 200)
                proof = next(control.token_dir().rglob("*.json"))
                if fault == "lost": proof.unlink()
                if fault == "one-sided": self.path.write_bytes(original)
                if fault == "changed": proof.write_bytes(proof.read_bytes()+b" ")
                if fault == "permissions":
                    if os.name == "nt": os.link(proof, control.token_dir() / "extra")
                    else: proof.chmod(0o644)
            else:
                if fault == "gap": last["seq"] = 4
                if fault == "duplicate": last["seq"] = 2
                if fault == "digest": last["evidence_sha256"] = "0"*16
                if fault == "order": lines[0]["role"] = "BUILDER"
                if fault == "fake": last["action"] = "TRANSITION:DONE"
                if fault == "session":
                    last["detail"] = last["detail"].replace(self.sid, SID)
                    last["evidence_sha256"] = stream.sha16(last["detail"])
                self.path.write_bytes(b"".join(pilot.canonical(line)+b"\n" for line in lines))
            before = self.snapshot()
            with patch.object(pilot, "submit", side_effect=AssertionError) as submit, patch.object(stream, "emit") as emit:
                for query in (intent(A), intent(B), body):
                    self.assertEqual(call(query), (503, {"error": "pilot_unavailable"}))
                self.assertEqual((submit.call_count, emit.call_count, self.snapshot()), (0, 0, before))
                print("R6", fault, "A/B/close=503 creates=0 writes=0 bytes+mtime=same")
    def test_R7_R8(self):
        for reason, sid in [("result_timeout", self.sid), ("submission_uncertain", self.sid), ("missing_session", None)]:
            self.isolate()
            self.seed(reason)
            call, outcome = paired(), "terminated" if sid else "not_created"
            body = close_body(A, outcome, sid)
            prefix, claim = self.path.read_bytes(), self.root / (A + ".claim")
            reserved = claim.read_bytes()
            request = confirm(call, body)
            with patch.object(pilot, "submit", side_effect=AssertionError):
                code, out = call(request)
                self.assertEqual((code, out["card"]["verification"]), (200, "closed_"+outcome))
                self.assertEqual(call(request)[0], 409)
                self.assertEqual(call(body)[0], 409)
            self.assertEqual(len(list(control.token_dir().rglob("*.json"))), 1)
            self.assertEqual(len(self.path.read_bytes().splitlines()), len(prefix.splitlines())+1)
            self.processes("read", [A], 0, out["card"])
            self.processes("new", [B], 1)
            self.assertEqual(reserved, claim.read_bytes())
            self.assertTrue(self.path.read_bytes().startswith(prefix))
            print("R7/R8", reason, outcome, "close=200 +0 A=200 +0 B=verified +1 prefix+claim=same")
    def processes(self, mode, tasks, count, expected=None):
        queue, counter, release = spawn.Queue(), spawn.Value("i", 0), spawn.Event()
        barrier = spawn.Barrier(2) if len(tasks) == 2 else None
        jobs = [spawn.Process(target=worker, args=(t, mode, counter, queue, barrier, release,
                              dict(self.payload, task_id=t))) for t in tasks]
        for job in jobs:
            job.start()
        try:
            results = [] if mode == "stop" else [queue.get(timeout=60)]
            if barrier:
                self.assertEqual(results[0][0], 409 if mode == "race" else 200)
                release.set()
                results.append(queue.get(timeout=60))
        finally:
            release.set()
            for job in jobs:
                job.join(30)
                if job.is_alive(): job.terminate()
                self.assertEqual(job.exitcode, 0)
        self.assertEqual((len({job.pid for job in jobs}), counter.value), (len(jobs), count))
        for code, error, card, pid, sockets in results:
            self.assertEqual(sockets, 0)
            if code == 409:
                self.assertIn(mode, ("race", "fast", "restart"))
                self.assertIsNone(expected)
                self.assertEqual((error, card), ("pilot_busy", None))
            elif expected: self.assertEqual((code, card), (200, expected))
            else:
                verdict = {"race": "submission_uncertain", "fast": "verified", "new": "verified"}.get(mode, mode)
                self.assertEqual((code, card["verification"]), (200, verdict))
            print(mode, pid, code, error or card["verification"], "creates_total", counter.value, "sockets", sockets)
        if barrier:
            self.assertEqual(sorted(r[0] for r in results), [200, 409])
        if mode == "restart" and not expected: self.assertEqual(results[0][0], 409)
    def test_R9(self):
        for mode in ("race", "fast", "stop"):
            self.isolate()
            self.processes(mode, [A] if mode == "stop" else [A, B], int(mode != "stop"))
            self.assertEqual(len(list(self.root.glob("*.claim"))), 1)
            self.assertEqual(len({e.task_id for e in pilot.events()}), 1)
            if mode == "stop":
                self.assertEqual(pilot.card_for(A)["state"], "SCHEDULED")
                self.processes("restart", [B], 0)
            print("R9", mode, "claims=1 tasks=1")
        self.isolate()
        for task in (A, B): self.seed("missing_session", task)
        call = paired()
        self.assertEqual(call(confirm(call, close_body(A, "terminated", SID)))[0], 200)
        self.assertEqual(call(close_body(B, "terminated", SID))[0], 409)
        self.block("D205-C")

if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PilotTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    # D-235 r4 N-1: ci_regression [OK] satir sayar — skip varsa basilamaz (fail-closed)
    if result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses:
        for _ in range(result.testsRun):
            print("[OK] test_office_pilot")
    raise SystemExit(0 if result.wasSuccessful() else 1)
