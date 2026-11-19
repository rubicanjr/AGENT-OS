#!/usr/bin/env python3
# memory_synth.py - D-101 esik-tabanli oturum-sonu sentez. Yalniz stdlib.
# cursor + sayac + iki-asamali commit (stage -> append -> cursor) + yeniden-ingest engeli.
# LLM distill YASAK: sablon deterministik. UNVERIFIED girdiler senteze girmez.
import hashlib, json, os, sys
STATE_NAME, STAGE_NAME = "memory_cursor.json", "memory_synth.stage"
DEFAULT_MEMORY = os.environ.get("MEMORY_PATH", "MEMORY.md")
CAP_GAP = "[CAPABILITY_GAP: synth_llm_distill]"
VERIFIED_TIERS = ("T1", "T2")
def eid(lesson, source_id):
    return hashlib.sha256((str(lesson) + str(source_id)).encode("utf-8")).hexdigest()[:12]

def _read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            got = json.load(f)
        return got if isinstance(got, dict) else default
    except (OSError, ValueError):
        return default

def _read_text(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""

def _atomic_write(path, body):
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        f.write(body)
        f.flush()
        os.fsync(f.fileno())
    os.replace(path + ".tmp", path)

def verified_entries(entries):
    # yalniz verified=True + T1/T2; UNVERIFIED/T3 asla sentezlenmez
    out = []
    for e in entries or []:
        e, p = e or {}, (e or {}).get("provenance") or {}
        if p.get("verified") is True and p.get("trust_tier") in VERIFIED_TIERS and e.get("lesson"):
            out.append({"id": eid(e["lesson"], p.get("source_id")), "lesson": str(e["lesson"]),
                        "source_type": str(p.get("source_type")), "source_id": p.get("source_id")})
    return out

def distill(items):
    # mock: deterministik sablon (rol/arac/sayi ozeti)
    roles = {}
    for e in items:
        roles[e["source_type"]] = roles.get(e["source_type"], 0) + 1
    return "\n".join(["- %d dogrulanmis girdi islendi (T1/T2)." % len(items),
                      "- Roller: " + ", ".join("%s=%d" % kv for kv in sorted(roles.items())) + ".",
                      "- Araclar: arac envanteri kayitli degil; sentez sablonla uretildi.",
                      "- " + CAP_GAP])

def synth(entries, threshold=3, memory_path=None, state_path=None):
    mem = memory_path or DEFAULT_MEMORY
    state_path = state_path or os.path.join(os.path.dirname(os.path.abspath(mem)), STATE_NAME)
    st = _read_json(state_path, {"cursor": 0, "ingested_ids": []})
    cursor, ingested = int(st.get("cursor") or 0), set(st.get("ingested_ids") or [])
    fresh = [e for e in verified_entries(entries) if e["id"] not in ingested]
    base = {"count": len(fresh), "threshold": int(threshold), "cursor": cursor, "written": 0}
    if len(fresh) < int(threshold):
        return dict(base, status="BELOW_THRESHOLD")
    block = "## Sentez\n\n" + distill(fresh) + "\n"
    stage = os.path.join(os.path.dirname(os.path.abspath(state_path)), STAGE_NAME)
    try:  # 1. asama: stage dosyasi (commit niyeti)
        _atomic_write(stage, json.dumps({"ids": [e["id"] for e in fresh],
                                         "cursor": cursor + len(fresh), "block": block}, ensure_ascii=False))
    except OSError:
        return dict(base, status="STAGE_FAILED")
    try:  # 2. asama: MEMORY.md append
        _atomic_write(mem, _read_text(mem).rstrip("\n") + "\n\n" + block)
    except OSError:
        return dict(base, status="APPEND_FAILED")
    state = {"cursor": cursor + len(fresh), "ingested_ids": sorted(ingested | {e["id"] for e in fresh})}
    _atomic_write(state_path, json.dumps(state, ensure_ascii=False))  # 3. asama: cursor ilerlet
    try:
        os.remove(stage)
    except OSError:
        pass
    return dict(base, status="WRITTEN", cursor=state["cursor"], written=len(fresh))

def _E(lesson, trust="T2", verified=True, src="s"):
    return {"lesson": lesson, "provenance": {"source_type": "USER", "source_id": src,
                                             "trust_tier": trust, "verified": verified}}

def self_test():
    import shutil, tempfile
    base = tempfile.mkdtemp(prefix="d101_synth_")
    mem, state = os.path.join(base, "MEMORY.md"), os.path.join(base, STATE_NAME)
    with open(mem, "w", encoding="utf-8") as f:
        f.write("# MEMORY - test\n\n## PERSISTENT\n- eski ders\n")
    ok, three = [], [_E("a", src="1"), _E("b", src="2"), _E("c", src="3")]
    s1 = synth(three[:2], 3, mem, state)
    ok.append(("S1 esik alti -> yazim yok", s1["status"] == "BELOW_THRESHOLD"
               and "## Sentez" not in _read_text(mem) and not os.path.exists(os.path.join(base, STAGE_NAME))))
    s2, disk = synth(three, 3, mem, state), _read_json(state, {})
    ok.append(("S2 esik -> stage -> append -> cursor ilerledi", s2["status"] == "WRITTEN"
               and "## Sentez" in _read_text(mem) and disk.get("cursor") == 3
               and len(disk.get("ingested_ids") or []) == 3
               and not os.path.exists(os.path.join(base, STAGE_NAME))))
    s3 = synth(three, 3, mem, state)
    ok.append(("S3 tekrar kosum -> cift yazim yok", s3["status"] == "BELOW_THRESHOLD"
               and _read_text(mem).count("## Sentez") == 1))
    s4 = synth([_E("u%d" % n, "T3", False, "u") for n in range(5)], 3, mem, state)
    ok.append(("S4 UNVERIFIED sentezlenmedi", s4["status"] == "BELOW_THRESHOLD"
               and "u0" not in _read_text(mem)))
    shutil.rmtree(base, ignore_errors=True)
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1

def main(argv):
    if "--self-test" in argv:
        return self_test()
    print("kullanim: python tools/memory_synth.py --self-test")
    return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv))
