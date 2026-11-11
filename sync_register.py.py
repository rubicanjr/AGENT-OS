import json, datetime, pathlib
from collections import Counter

root = pathlib.Path(r"C:\Users\rubic\OneDrive\Masaüstü\RUBI OS\QWENPROJELER\AGENT OS")
reg = root / "superagent" / "manifests" / "open_findings_register.json"

data = json.loads(reg.read_text(encoding="utf-8"))   # mevcut disk durumunu oku
findings = data["findings"]

c = Counter(f.get("status", "") for f in findings)     # findings'tan SAY
assert sum(c.values()) == len(findings), "sayaclar toplamla tutmuyor"
# findings bütünlügü: her kaydın id+status'u okunabildi mi (ConvertTo-Json düsürmedi mi)
ids = [f.get("id") for f in findings]
assert all(ids), "bir finding'in id'si kayip (format bozulmus olabilir)"

cs = data.setdefault("count_semantics", {})
cs["findings_by_status"] = {
    "CLOSED": c.get("CLOSED", 0), "OPEN": c.get("OPEN", 0),
    "OPEN_ACCESS": c.get("OPEN_ACCESS", 0), "PARTIALLY_CLOSED": c.get("PARTIALLY_CLOSED", 0),
}
cs["findings_total"] = len(findings)
# summary.kopuk_open_count'a BILEREK dokunma (K-08 ayri RG-17 karari)
data["updated_at"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

reg.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
               encoding="utf-8", newline="\n")          # BOM'suz + LF + okunur TR
json.loads(reg.read_text(encoding="utf-8"))             # parse teyidi
print("OK findings_by_status =", dict(c), "| total =", len(findings), "| ids_ok =", len(ids))