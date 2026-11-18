import json, os, sys, time, urllib.request, urllib.error

BASE = os.environ.get("RESPAN_BASE", "https://gateway.respan.ai/v1") + "/chat/completions"
KEY = os.environ.get("RESPAN_API_KEY", "")
MODEL = os.environ.get("RESPAN_MODEL", "gpt-6.2-sol:free")

if not KEY:
    sys.exit("RESPAN_API_KEY bos. Once terminalde ayarla.")

def call(system, user):
    body = json.dumps({"model": MODEL, "messages": [
        {"role": "system", "content": system},
        {"role": "user", "content": user}]}).encode("utf-8")
    req = urllib.request.Request(BASE, data=body, headers={
        "Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            j = json.loads(r.read().decode("utf-8"))
        return {"ok": True, "lat": round(time.time() - t0, 2),
                "output": j["choices"][0]["message"]["content"]}
    except urllib.error.HTTPError as e:
        return {"ok": False, "lat": round(time.time() - t0, 2),
                "err": f"HTTP {e.code}: {e.read()[:200]!r}"}
    except Exception as e:
        return {"ok": False, "lat": round(time.time() - t0, 2), "err": repr(e)[:200]}

def main(spec_path, reps):
    spec = json.loads(open(spec_path, encoding="utf-8").read())
    arms = spec["variants"] + [{"name": "CONTROL", "system": spec["control_system"]}]
    out = []
    for arm in arms:
        for rep in range(1, reps + 1):
            r = call(arm["system"], spec["user_message"])
            r.update({"variant": arm["name"], "rep": rep})
            out.append(r)
            print(f"{arm['name']} rep{rep}: {'OK' if r['ok'] else 'ERR ' + r.get('err','')}")
    dst = spec_path.replace(".json", "_results.json")
    json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    okc = sum(1 for r in out if r["ok"])
    print(f"{okc}/{len(out)} OK -> {dst}")

if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 5)