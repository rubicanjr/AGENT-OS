import sys, time, json, os, secrets, tempfile
sys.path.insert(0, 'tools')
import office_pairing as pairing

print("monotonic:", time.monotonic(), "uptime:", open('/proc/uptime').read().split()[0] if os.path.exists('/proc/uptime') else '?')
key = secrets.token_urlsafe(24)
tmp = tempfile.TemporaryDirectory()
path = os.path.join(tmp.name, 's.store')
wall = [1000.0]
store = pairing.Pairing(key, wall=lambda: wall[0], store=path)
ticket = pairing.issue(key)
session = store.redeem(ticket)
print("redeem ok:", bool(session))
wall[0] += 100
store.last_save = 0
r = store.authorize(session, {"kind": "health"}, False)
print("authorize sonucu:", r)
idx = pairing.store_index(key, session)
print("mem expiry:", store.sessions[idx][1], "persist_error:", getattr(store, 'persist_error', 0), "last_save:", store.last_save)
disk = json.loads(open(path).read())
print("disk expiry:", disk["sessions"][idx][1])
yeni = pairing.Pairing(key, wall=lambda: wall[0], store=path)
print("reload expiry:", yeni.sessions.get(idx, [None,None])[1])
