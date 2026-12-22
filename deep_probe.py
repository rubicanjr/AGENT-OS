import sys, time, json, os, secrets, tempfile
sys.path.insert(0, 'tools')
import office_pairing as pairing

# unittest'in sirasini replike et: once sliding_cap_sinirli senaryosu, sonra r9 — ayni proses icinde
def cap_senaryo():
    key = secrets.token_urlsafe(24)
    tmp = tempfile.TemporaryDirectory()
    path = os.path.join(tmp.name, 's.store')
    wall = [1000.0]
    yap = lambda: pairing.Pairing(key, wall=lambda: wall[0], store=path)
    store = yap()
    session = store.redeem(pairing.issue(key))
    idx = pairing.store_index(key, session)
    ilk = store.sessions[idx][1]
    wall[0] += 100
    store.authorize(session, {"kind": "health"}, False)
    store.last_save = 0
    store.authorize(session, {"kind": "health"}, False)
    for _ in range(40):
        wall[0] += pairing.IDLE_SECONDS - 1
        store.authorize(session, {"kind": "health"}, False)
    wall[0] = store.sessions[idx][0] + pairing.CAP_SECONDS + 1
    print("cap bitti")

cap_senaryo()

# simdi r9 senaryosu — probe'un kalbi
key = secrets.token_urlsafe(24)
tmp = tempfile.TemporaryDirectory()
path = os.path.join(tmp.name, 's.store')
wall = [1000.0]
yap = lambda: pairing.Pairing(key, wall=lambda: wall[0], store=path)
store = yap()
session = store.redeem(pairing.issue(key))
wall[0] += 100
store.last_save = 0
store.authorize(session, {"kind": "health"}, False)
idx = pairing.store_index(key, session)
mem = store.sessions[idx][1]
disk = json.loads(open(path).read())["sessions"][idx][1]
yeni = yap()
rel = yeni.sessions.get(idx, [None, None])[1]
print("monotonic:", time.monotonic(), "mem:", mem, "disk:", disk, "reload:", rel,
      "persist_error:", getattr(store, 'persist_error', 0), "last_save:", store.last_save)
