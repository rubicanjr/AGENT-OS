"""Offline Control-to-card contract. No provider credentials, no network, no real sessions."""
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import d205_evidence as evidence
import office_bridge as bridge
import office_control as control
import office_pairing
import office_pilot as pilot
import office_stream as stream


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
        self.temp = tempfile.TemporaryDirectory(dir=stream.ROOT, prefix=".d209-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "pilot.jsonl"
        env = patch.dict(os.environ, {stream.ENV: str(self.path), "DEVIN_API_KEY": "",
                                      "DEVIN_ORG_ID": "", "AGENT_OS_PILOT_QUOTA_ONLY": ""})
        env.start()
        self.addCleanup(env.stop)
        self.task = "D205-OK"
        self.sha = evidence.source_sha()
        self.sid = "devin-" + "0" * 32
        self.payload = sample(self.sha, self.task, self.root / "snapshot")
        self.requests = []
        self.key = secrets.token_urlsafe()
        self.pairing = office_pairing.Pairing(self.key)
        self.session = self.pairing.redeem(office_pairing.issue(self.key))

    def intent(self, task, **kwargs):
        body = dict(kind="pilot", task_id=task, decision_id="D-209", **kwargs)
        return control.run_intent("pilot", body, pairing=self.pairing, session=self.session)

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

    def run_case(self, task):
        self.payload["task_id"] = task
        submit = pilot.submit
        threads = []
        thread = threading.Thread

        def track(*args, **kwargs):
            worker = thread(*args, **kwargs)
            threads.append(worker)
            return worker

        with patch.object(pilot, "submit", lambda t: submit(t, self.provider)), patch.object(threading, "Thread", track):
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

    def test_bad_citation(self):
        self.payload["files"][0]["doc_lines"][-1] += 1
        card = self.run_case("D205-BAD")
        self.assertEqual((card["state"], card["verification"]), ("ON_HOLD", "document_line_mismatch"))

    def test_public_bridge_hides_card(self):
        stream.emit("D-209", "D205-OLD", "SYSTEM", "TRANSITION:ON_HOLD",
                    detail=json.dumps({"session_id": "old-session", "verification": "old-result"}),
                    path=str(self.path))
        card = self.run_case(self.task)
        normal = stream.emit("D-208", "T1", "SYSTEM", "TRANSITION:IN_PROGRESS",
                             detail="public", path=str(self.path))["record"]
        original = self.path.read_bytes()
        _, _, replies = bridge._probe(str(self.path), [("GET", path) for path in bridge.ROUTES])
        for status, body, _ in replies:
            self.assertEqual(status, 200)
            for private in ("old-session", "old-result", self.sid, card["verification"], self.sha):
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
        self.assertEqual({e["task_id"] for e in events[:-1]}, {"D205-OLD", self.task})
        for event in events[:-1]:
            self.assertEqual(set(event), {"seq", "ts", "decision_id", "task_id", "role", "action", "status"})
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(pilot.card_for(self.task), card)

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


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PilotTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)
