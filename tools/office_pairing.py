"""One-use handoff from OFIS_AC to a viewer session; sessions survive service restart (D-233)."""
import hashlib
import hmac
import json
import os
import re
import secrets
import subprocess
import sys
import threading
import time

TICKET_SECONDS = 30
IDLE_SECONDS = 28800       # D-233 sliding idle: konsol 5 sn poll ile canli; kapaliyken oturum 8 saat yasar
CAP_SECONDS = 7 * 86400    # mutlak ust sinir — calinan id'nin hasar penceresi (FULL_SECURE O-3)
APPROVAL_SECONDS = 60
CAPACITY = 128
SAVE_THROTTLE = 60         # sliding yenileme diske en cok dakikada bir yazilir (redeem her zaman yazar)
STORE_KEY = re.compile(r"[A-Za-z0-9_-]{43}")
TICKET = re.compile(r"([0-9]{1,20})\.([a-f0-9]{32})\.([a-f0-9]{64})")
TDIR_ENV = "AGENT_OS_TOKEN_DIR"


def signature(key, payload):
    return hmac.digest(key.encode("ascii"), b"office/pair/v1:" + payload.encode("ascii"), "sha256").hex()


def issue(key, clock=time.monotonic):
    payload = f"{int(clock() * 1000)}.{secrets.token_hex(16)}"
    return payload + "." + signature(key, payload)


def store_index(key, session):
    """At-rest yalniz bu HMAC saklanir — ham session id diske hic yazilmaz (T1)."""
    return hmac.digest(key.encode("ascii"), b"office/pair/store/v1:" + session.encode("ascii"), "sha256").hex()


def default_store():
    base = os.environ.get(TDIR_ENV) or os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "agent_os")
    return os.path.join(base, "pairing_sessions.store")


def store_key_path():
    return os.path.join(os.path.dirname(default_store()), "pairing.key")


def revoke_path():
    return os.path.join(os.path.dirname(default_store()), "pairing.revoked")


def _stamp(path):
    try:
        st = os.lstat(path)
        return st.st_mtime_ns, st.st_ino, st.st_size
    except OSError:
        return None


def _read_store_key(path, private):
    """Yalniz ozel izinli, bicimi tam uyan normal dosya kabul edilir; aksi None."""
    try:
        if os.path.islink(path) or not os.path.isfile(path) or not private(path):
            return None
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        with os.fdopen(fd, encoding="ascii") as handle:
            value = handle.read(64)
        return value if STORE_KEY.fullmatch(value) else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def load_store_key(path, persist, private):
    """D-244: restart'ta yasayan index anahtari. Var olan dosya ASLA ezilmez; kullanilamiyorsa None (gecici kip)."""
    neden = "var olan dosya guvenilir degil"
    if not os.path.lexists(path) and not persist(secrets.token_urlsafe(32), path):
        neden = "dosya yazilamadi"  # yarisi kaybeden de buraya duser; asagida kazananin anahtarini okur
    value = _read_store_key(path, private)
    if value is None:
        print("[WARN] oturum anahtari kullanilamiyor (%s): oturumlar yeniden baslatmada duser" % neden, file=sys.stderr)
    return value


def _publish_revoke():
    """Damga her yayinda ileri gider: inode geri donse ve zaman cozunurlugu 2 sn (FAT) olsa da degisim gorulur."""
    path = revoke_path()
    onceki = _stamp(path)
    gecici = path + ".tmp." + secrets.token_hex(4)
    try:
        open(gecici, "x").close()
        an = max(time.time_ns(), onceki[0] + 2 * 10**9 if onceki else 0)
        os.utime(gecici, ns=(an, an))
        os.replace(gecici, path)
    finally:
        if os.path.lexists(gecici):
            os.unlink(gecici)


def revoke_all():
    _publish_revoke()  # basarisizsa hicbir sey silinmeden hata; acik servis burada duser
    for path in (store_key_path(), default_store()):
        try:
            os.unlink(path)
        except FileNotFoundError:
            pass
    _publish_revoke()  # arada acilip eski anahtari yukleyen servis icin
    print("tum oturumlar iptal edildi; OFIS_AC ile yeniden baglanin (servis yeniden baslayana kadar oturumlar kalici degildir)")
    return 0


class Pairing:
    def __init__(self, key, clock=time.monotonic, wall=time.time, store="auto", store_key=None, revoke_path="auto"):
        self.key = key
        self.store_key = store_key or key
        self.clock = clock
        self.wall = wall
        self.lock = threading.Lock()
        self.used = {}
        self.sessions = {}
        self.store = default_store() if store == "auto" else store
        if self.store and not revoke_path:
            raise ValueError("kalici store iptal denetimi olmadan acilamaz")
        if revoke_path == "auto":
            revoke_path = os.path.join(os.path.dirname(self.store), "pairing.revoked") if self.store else None
        self.revoke_path = revoke_path
        self.revoked = _stamp(self.revoke_path) if self.revoke_path else None
        self.last_save = self.clock()
        if self.store:
            self._load()

    def _load(self):
        """T4: bozuk/tahrif edilmis store fail-closed bos baslatir — servis asla cokmez, icerik loglanmaz."""
        try:
            with open(self.store, encoding="ascii") as handle:
                data = json.load(handle)
            sessions = data["sessions"]
            if data.get("v") != 1 or not isinstance(sessions, dict):
                raise ValueError("schema")
            now = self.wall()
            for index, pair in sessions.items():
                if (not re.fullmatch("[0-9a-f]{64}", str(index)) or not isinstance(pair, list) or len(pair) != 2
                        or not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in pair)):
                    raise ValueError("entry")
                created, end = pair
                if 0 < created <= now < end <= min(created + CAP_SECONDS, now + IDLE_SECONDS):  # O-3: tamper'li end atilir
                    self.sessions[index] = [created, end, None]
        except (OSError, ValueError, TypeError, KeyError, IndexError):
            self.sessions = {}

    def _save(self, force=False):
        """Asla exception firlatmaz (O-1); basarisizlikta persist_error artar. Throttle monotonic (D4)."""
        if not self.store:
            return True
        simdi = self.clock()
        if not force and simdi - self.last_save < SAVE_THROTTLE:
            return True
        body = {"v": 1, "sessions": {i: [c, e] for i, (c, e, _) in self.sessions.items()}}
        gecici = None
        try:
            os.makedirs(os.path.dirname(self.store), exist_ok=True)
            gecici = self.store + ".tmp." + secrets.token_hex(4)
            fd = os.open(gecici, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
            with os.fdopen(fd, "w", encoding="ascii") as handle:
                json.dump(body, handle, separators=(",", ":"))
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(gecici, self.store)
            self.last_save = simdi
            return True
        except OSError:
            self.persist_error = getattr(self, "persist_error", 0) + 1
            if gecici:
                try:
                    os.unlink(gecici)
                except OSError:
                    pass
            return False

    def redeem(self, ticket):
        match = isinstance(ticket, str) and TICKET.fullmatch(ticket)
        if not self.key or not match:
            return None
        stamp, nonce, mac = match.groups()
        if not hmac.compare_digest(mac, signature(self.key, stamp + "." + nonce)):
            return None
        issued = int(stamp) / 1000
        with self.lock:
            self._check_revoked()
            now = self.clock()
            if not issued <= now < issued + TICKET_SECONDS:
                return None
            self.used = {n: end for n, end in self.used.items() if now < end}
            w = self.wall()
            self.sessions = {s: data for s, data in self.sessions.items() if w < data[1]}
            if nonce in self.used or max(len(self.used), len(self.sessions)) >= CAPACITY:
                return None
            self.used[nonce] = issued + TICKET_SECONDS
            session = secrets.token_urlsafe(32)
            self.sessions[store_index(self.store_key, session)] = [w, w + IDLE_SECONDS, None]
            self._save(force=True)
            return session

    def _check_revoked(self):
        """--revoke-all acik serviste aninda gecerli. Cagiran self.lock'u tutar."""
        damga = _stamp(self.revoke_path) if self.revoke_path else None
        if damga != self.revoked:
            self.revoked = damga
            self.sessions, self.store_key = {}, secrets.token_urlsafe(32)

    def _live(self, index, now):
        data = self.sessions.get(index)
        return data if data and now < data[1] else None

    @staticmethod
    def _ascii(session):
        return isinstance(session, str) and session.isascii() and session

    def active(self, session):
        if not self._ascii(session) or not self.key:
            return False
        with self.lock:
            self._check_revoked()
            return self._live(store_index(self.store_key, session), self.wall()) is not None

    def _slide(self, data):
        """Sliding idle + mutlak ust sinir: kullanim expiry'yi uzatir, CAP'i asamaz."""
        w = self.wall()
        yeni = min(w + IDLE_SECONDS, data[0] + CAP_SECONDS)
        if yeni > data[1]:
            data[1] = yeni
            self._save()

    def authorize(self, session, body, write):
        """One pending confirmation per session, bound to the complete operation."""
        proof = body.pop("approval", None)
        confirmed = body.pop("confirm", False)
        if not self._ascii(session) or not self.key:
            return 401, {"error": "unauthorized"}
        with self.lock:
            self._check_revoked()
            data = self._live(store_index(self.store_key, session), self.wall())
            if data is None:
                return 401, {"error": "unauthorized"}
            end, pending = data[1], data[2]
            data[2] = None
            self._slide(data)
            if not write:
                if confirmed or proof is not None:
                    return 409, {"error": "approval_expired"}
                return None
            now = self.clock()
            digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).digest()
            if confirmed is True or proof is not None:
                if (confirmed is True and isinstance(proof, str) and proof.isascii() and pending
                        and now < pending[0] and digest == pending[1]
                        and hmac.compare_digest(proof, pending[2])):
                    body["confirm"] = True
                    return None
                return 409, {"error": "approval_expired"}
            challenge = secrets.token_urlsafe(24)
            data[2] = (now + APPROVAL_SECONDS, digest, challenge)
            return 200, {"needs_confirm": True, "approval": challenge}


def self_test():
    from concurrent.futures import ThreadPoolExecutor

    now = 100.0
    wall_now = [1000.0]
    clock = lambda: now
    wall = lambda: wall_now[0]
    key = secrets.token_urlsafe(24)
    store = Pairing(key, clock, wall, store=None)
    results = []

    def check(label, ok):
        results.append(bool(ok))
        print("[OK]" if ok else "[FAIL]", label)

    ticket = issue(key, clock)
    check("format", all(store.redeem(x) is None for x in [None, [], "", ticket + "."]))
    check("signature", not Pairing("other", clock, wall, store=None).redeem(ticket))
    with ThreadPoolExecutor(8) as pool:
        winners = list(filter(None, pool.map(store.redeem, [ticket] * 8)))
    check("single concurrent redemption", len(winners) == 1)
    session = winners[0]
    check("distinct session", store.active(session) and session != key and key not in ticket)
    check("replay", not store.redeem(ticket))
    old = issue(key, clock)
    now += TICKET_SECONDS
    check("expiry", not store.redeem(old))
    check("restart rotates key", not Pairing("new", clock, wall, store=None).active(session))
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
    wall_now[0] += IDLE_SECONDS + 1
    check("expired session", not store.active(session))
    for _ in range(CAPACITY):
        first = store.redeem(issue(key, clock))
    check("capacity", not store.redeem(issue(key, clock)) and store.active(first))
    print(f"pairing {sum(results)}/{len(results)}")
    return 0 if all(results) else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--revoke-all"]:
        sys.exit(revoke_all())
    sys.exit(self_test() if sys.argv[1:] == ["--self-test"] else 2)
