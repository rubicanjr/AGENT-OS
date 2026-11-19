#!/usr/bin/env python3
# tracing.py - D-96 JSONL iz kaydi. Yalniz stdlib. Sir/PII yazilmaz (G5).
import json, os, re, sys, tempfile, time, uuid

EVENTS = ("run_start", "model_call", "tool_call", "run_end")
COMPACTION_EVENTS = ("compaction_start", "compaction_candidate", "compaction_adopted",
                     "compaction_failed", "compaction_hook_cancelled")  # D-103
DEFAULT_PATH = os.environ.get("TRACE_PATH", "trace.jsonl")
MAX_TEXT = 400
_SENSITIVE = re.compile(r"(sk-[A-Za-z0-9]{8,}|ghp_[A-Za-z0-9]{8,}|Bearer\s+[A-Za-z0-9._-]{8,}|AKIA[0-9A-Z]{12,})")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def scrub(value):
    # iz alanlari kirpilir, credential deseni maskelenir (G5)
    if isinstance(value, str):
        return _SENSITIVE.sub("[ENV:REDACTED]", value)[:MAX_TEXT]
    if isinstance(value, dict):
        return {str(k)[:64]: scrub(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [scrub(v) for v in value[:20]]
    if value is None or isinstance(value, (int, float, bool)):
        return value
    return scrub(str(value))


class NullTracer:
    """Iz kapali; ayni arayuz."""
    enabled = False

    def __init__(self, run_id=None): self.run_id = run_id or "RUN-" + uuid.uuid4().hex[:8]

    def log(self, event_type, **data):
        return None

    def start(self, **data):
        return None

    def model(self, **data):
        return None

    def tool(self, **data):
        return None

    def end(self, **data):
        return None


class Tracer:
    enabled = True

    def __init__(self, path=None, run_id=None):
        self.path = path or DEFAULT_PATH
        self.run_id = run_id or "RUN-" + uuid.uuid4().hex[:8]
        self.written = 0

    def log(self, event_type, **data):
        if event_type not in EVENTS + COMPACTION_EVENTS:
            raise ValueError("bilinmeyen event_type: " + str(event_type))
        row = {"run_id": self.run_id, "timestamp": now(), "event_type": event_type, "data": scrub(data)}
        try:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            self.written += 1
            return True
        except OSError:
            return False  # iz yazilamadi; cagiran measurement_status=PARTIAL yazar

    def start(self, **data):
        return self.log("run_start", **data)

    def model(self, **data):
        return self.log("model_call", **data)

    def tool(self, **data):
        return self.log("tool_call", **data)

    def end(self, **data):
        return self.log("run_end", **data)

    def compaction(self, event_type, **data):
        """D-103: compaction_start|candidate|adopted|failed|hook_cancelled."""
        return self.log(event_type, **data)


def read_trace(path=None):
    rows = []
    try:
        with open(path or DEFAULT_PATH, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
    except (OSError, ValueError):
        return rows
    return rows


def self_test():
    tmp = os.path.join(tempfile.gettempdir(), "d96_trace_selftest.jsonl")
    if os.path.exists(tmp):
        os.remove(tmp)
    ok = []
    tr = Tracer(tmp, "RUN-TEST")
    tr.start(skill="demo"); tr.model(step=1, text="ok"); tr.tool(tool="edit", args={"path": "a"})
    tr.end(status="DONE")
    rows = read_trace(tmp)
    ok.append(("4 event tipi yazildi", [r["event_type"] for r in rows] == list(EVENTS)))
    ok.append(("zorunlu alanlar", all(set(r) == {"run_id", "timestamp", "event_type", "data"} for r in rows)))
    ok.append(("run_id sabit", all(r["run_id"] == "RUN-TEST" for r in rows)))
    tr.log("model_call", text="token sk-ABCD1234EFGH")
    ok.append(("credential maskelendi", "sk-ABCD1234EFGH" not in read_trace(tmp)[-1]["data"]["text"]))
    try:
        tr.log("debug", x=1)
        ok.append(("bilinmeyen tip reddedildi", False))
    except ValueError:
        ok.append(("bilinmeyen tip reddedildi", True))
    ok.append(("NullTracer sessiz", NullTracer().log("run_start") is None))
    for ev in COMPACTION_EVENTS:
        tr.compaction(ev, **({"history_version": 1, "token_count": 2} if ev == "compaction_start" else
                             {"generation": 1, "size_reduction": 0.4} if ev == "compaction_candidate" else
                             {"new_version": 2, "final_tokens": 10} if ev == "compaction_adopted" else
                             {"reason": "x", "input_preserved": True} if ev == "compaction_failed" else
                             {"hook_type": "exec_policy"}))
    rows, tail = read_trace(tmp), [r["event_type"] for r in read_trace(tmp)[-5:]]
    ok.append(("T1 compaction_start", tail[0] == "compaction_start"
               and rows[-5]["data"] == {"history_version": 1, "token_count": 2}))
    ok.append(("T2 compaction_candidate", tail[1] == "compaction_candidate"))
    ok.append(("T3 compaction_adopted", tail[2] == "compaction_adopted"
               and rows[-3]["data"] == {"new_version": 2, "final_tokens": 10}))
    ok.append(("T4 compaction_failed", tail[3] == "compaction_failed" and rows[-2]["data"]["input_preserved"] is True))
    ok.append(("T5 compaction_hook_cancelled", tail[4] == "compaction_hook_cancelled"))
    os.remove(tmp)
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    print("kullanim: python tools/tracing.py --self-test")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
