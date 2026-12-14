"""One-use handoff from OFIS_AC to a single in-memory viewer session."""
import hashlib
import hmac
import json
import re
import secrets
import sys
import threading
import time

TICKET_SECONDS = 30
SESSION_SECONDS = 1800
APPROVAL_SECONDS = 60
CAPACITY = 128
TICKET = re.compile(r"([0-9]{1,20})\.([a-f0-9]{32})\.([a-f0-9]{64})")


def signature(key, payload):
    return hmac.digest(key.encode("ascii"), b"office/pair/v1:" + payload.encode("ascii"), "sha256").hex()


def issue(key, clock=time.monotonic):
    payload = f"{int(clock() * 1000)}.{secrets.token_hex(16)}"
    return payload + "." + signature(key, payload)


class Pairing:
    def __init__(self, key, clock=time.monotonic):
        self.key = key
        self.clock = clock
        self.lock = threading.Lock()
        self.used = {}
        self.sessions = {}

    def redeem(self, ticket):
        match = isinstance(ticket, str) and TICKET.fullmatch(ticket)
        if not self.key or not match:
            return None
        stamp, nonce, mac = match.groups()
        if not hmac.compare_digest(mac, signature(self.key, stamp + "." + nonce)):
            return None
        issued = int(stamp) / 1000
        with self.lock:
            now = self.clock()
            if not issued <= now < issued + TICKET_SECONDS:
                return None
            self.used = {n: end for n, end in self.used.items() if now < end}
            self.sessions = {s: data for s, data in self.sessions.items() if now < data[0]}
            if nonce in self.used or max(len(self.used), len(self.sessions)) >= CAPACITY:
                return None
            self.used[nonce] = issued + TICKET_SECONDS
            session = secrets.token_urlsafe(32)
            self.sessions[session] = (now + SESSION_SECONDS, None)
            return session

    def active(self, session):
        with self.lock:
            return session in self.sessions and self.clock() < self.sessions[session][0]

    def authorize(self, session, body, write):
        """One pending confirmation per session, bound to the complete operation."""
        proof = body.pop("approval", None)
        confirmed = body.pop("confirm", False)
        with self.lock:
            now = self.clock()
            end, pending = self.sessions.get(session, (0, None))
            if now >= end:
                return 401, {"error": "unauthorized"}
            self.sessions[session] = (end, None)
            if not write:
                if confirmed or proof is not None:
                    return 409, {"error": "approval_expired"}
                return None
            digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).digest()
            if confirmed is True or proof is not None:
                if (confirmed is True and isinstance(proof, str) and proof.isascii() and pending
                        and now < pending[0] and digest == pending[1]
                        and hmac.compare_digest(proof, pending[2])):
                    body["confirm"] = True
                    return None
                return 409, {"error": "approval_expired"}
            challenge = secrets.token_urlsafe(24)
            self.sessions[session] = (end, (now + APPROVAL_SECONDS, digest, challenge))
            return 200, {"needs_confirm": True, "approval": challenge}


def self_test():
    from concurrent.futures import ThreadPoolExecutor

    now = 100.0
    clock = lambda: now
    key = secrets.token_urlsafe(24)
    store = Pairing(key, clock)
    results = []

    def check(label, ok):
        results.append(bool(ok))
        print("[OK]" if ok else "[FAIL]", label)

    ticket = issue(key, clock)
    check("format", all(store.redeem(x) is None for x in [None, [], "", ticket + "."]))
    check("signature", not Pairing("other", clock).redeem(ticket))
    with ThreadPoolExecutor(8) as pool:
        winners = list(filter(None, pool.map(store.redeem, [ticket] * 8)))
    check("single concurrent redemption", len(winners) == 1)
    session = winners[0]
    check("distinct session", store.active(session) and session != key and key not in ticket)
    check("replay", not store.redeem(ticket))
    old = issue(key, clock)
    now += TICKET_SECONDS
    check("expiry", not store.redeem(old))
    check("restart rotates key", not Pairing("new", clock).active(session))
    original = dict(task_id="A", decision_id="D-208", kind="emit", action="test")

    def request():
        code, out = store.authorize(session, original.copy(), True)
        check("prompt", code == 200 and out["needs_confirm"])
        return dict(original, confirm=True, approval=out["approval"])

    for field in original:
        changed = request()
        changed[field] = "changed"
        check("change " + field, store.authorize(session, changed, True)[0] == 409)
    valid = request()
    check("approved once", store.authorize(session, valid.copy(), True) is None)
    check("no reuse", store.authorize(session, valid, True)[0] == 409)
    stale = request()
    store.authorize(session, {"kind": "health"}, False)
    check("intervening read", store.authorize(session, stale, True)[0] == 409)
    stale = request()
    now += APPROVAL_SECONDS
    check("expired approval", store.authorize(session, stale, True)[0] == 409)
    now = 100.0 + SESSION_SECONDS
    check("expired session", not store.active(session))
    for _ in range(CAPACITY):
        first = store.redeem(issue(key, clock))
    check("capacity", not store.redeem(issue(key, clock)) and store.active(first))
    print(f"pairing {sum(results)}/{len(results)}")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(self_test() if sys.argv[1:] == ["--self-test"] else 2)
