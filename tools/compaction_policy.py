#!/usr/bin/env python3
import hashlib, json, os, re, sys, tempfile
try:
    from redaction import has_secret
except ImportError:  # paket olarak ice aktarimda
    from tools.redaction import has_secret
GAP = "[CAPABILITY_GAP]"
SAFETY = {"S0": (1, 0, 1), "S1": (1, 0, 1), "S2": (0, 1, 1), "S3": (0, 1, 1), "S4": (0, 1, 1)}
LOSSY = ("S3", "S4")
CLS = {"json": "S2", "jsonl": "S2", "csv": "S2", "log": "S2", "md": "S4", "prose": "S4", "code": "S0", "unknown": "S0"}
DENY = (".py", ".js", ".ts", ".json", ".yaml", ".yml", ".toml", ".env", ".lock", ".css", ".html", ".xml", ".sql", ".sh")
ALLOW = (".md", ".txt", ".typ", ".typst", ".tex", "")
KEEP = re.compile(r"(`[^`]*`|https?://\S+|--?[A-Za-z][\w-]*|\b\d[\d.,]*\b|[\w.~-]*[/\\][\w./\\~-]+|\$\{?\w+\}?|%[A-Z_]+%)")
_ST = {"calls": 0, "passthrough": 0, "compressed": 0, "bytes_saved": 0, "by_kind": {}}
def safety_info(cls):
    c = str(cls or "").upper()
    if c not in SAFETY:
        return {"class": c or "UNKNOWN", "byte_safe": False, "requires_ccr": True, "reversible": False, "known": False, "fail_closed": True}
    b, r, v = SAFETY[c]
    return {"class": c, "byte_safe": bool(b), "requires_ccr": bool(r), "reversible": bool(v), "known": True, "fail_closed": False}
def _jline(s):
    try: json.loads(s); return True
    except Exception: return False
def detect(data):
    if not isinstance(data, str) or not data.strip(): return "unknown"
    t, lines = data.strip(), [x for x in data.splitlines() if x.strip()]
    if t[0] in "{[" and _jline(t): return "json"
    if len(lines) >= 2 and all(_jline(x) for x in lines): return "jsonl"
    if len(lines) >= 2 and len({x.count(",") for x in lines}) == 1 and lines[0].count(",") >= 2: return "csv"
    if all(re.match(r"^\[?\d{2,4}[-/:]\d{2}", x.strip()) for x in lines): return "log"
    if re.search(r"^(\s*)(#{1,6}\s|```|---\s*$|\|)", data, re.M) or re.match(r"^\s*[-*]\s+\S", data): return "md"
    if any(re.match(r"^\s*(def|class|import|from|function|const|let|var|package|#include|public|private)\b", x) for x in lines): return "code"
    return "prose"
def ccr_dir():
    return os.environ.get("COMPACT_CCR_DIR") or os.path.join(tempfile.gettempdir(), "agent_os_ccr")
def ccr_write(data):
    try:
        raw = data.encode("utf-8", "surrogatepass")
        d = ccr_dir(); os.makedirs(d, exist_ok=True)
        p = os.path.join(d, hashlib.sha256(raw).hexdigest() + ".original")
        with open(p, "wb") as f: f.write(raw)
        return os.path.basename(p) if os.path.getsize(p) == len(raw) else None
    except Exception:
        return None
def retrieve(handle):
    try:
        if not handle: return None
        p = os.path.join(ccr_dir(), os.path.basename(str(handle)))
        if not os.path.isfile(p): return None
        with open(p, "rb") as f: return f.read()
    except Exception:
        return None
def _res(out, ok, cls, reason, k, n0, n1=0, dropped=None, handle=None):
    ad = reason == "adopted"
    _ST["calls"] += 1; _ST["compressed"] += 1 if ad else 0; _ST["passthrough"] += 0 if ad else 1
    _ST["bytes_saved"] += max(0, n0 - n1) if ad else 0
    _ST["by_kind"][k or "unknown"] = _ST["by_kind"].get(k or "unknown", 0) + 1
    return {"out": out, "ok": bool(ok), "cls": cls, "dropped": list(dropped or []), "handle": handle, "bytes_before": n0, "bytes_after": n1, "reason": reason, "kind": k}
def compress(data, mode="auto", allow_lossy=False, source="agent", kind=None):
    n0 = len(data) if isinstance(data, str) else 0
    k = kind or (detect(data) if isinstance(data, str) else "unknown")
    if not isinstance(data, str): return _res(data, False, "S0", "not_text", k, n0, n0)
    if source == "user_prompt": return _res(data, True, "S0", "user_prompt_immutable", k, n0, n0)
    if mode == "record": return _res(data, True, "S0", "record_passthrough", k, n0, n0)
    if mode not in ("auto", "simulate"): return _res(data, False, "S0", "unknown_mode", k, n0, n0)
    if k not in CLS or k == "unknown": return _res(data, False, "S0", "unknown_kind", k, n0, n0)
    cls = CLS[k]
    if k == "code": return _res(data, False, "S0", "code_read_only", k, n0, n0)
    if cls == "S3": return _res(data, False, "S3", "eval_gated_s3_no_gate", k, n0, n0)
    if cls in LOSSY and not allow_lossy: return _res(data, False, cls, "lossy_not_allowed", k, n0, n0)
    if has_secret(data): return _res(data, False, cls, "credential_present", k, n0, n0)
    try:
        out, dropped = _transform(data, k)
    except Exception:
        return _res(data, False, cls, "parse_error", k, n0, n0)
    if out is None or out == data or len(out) >= n0: return _res(data, False, cls, "no_reduction", k, n0, n0)
    if mode == "simulate":
        r = _res(data, False, cls, "simulate_no_ccr", k, n0, n0, dropped); r["projected_after"] = len(out); return r
    h = ccr_write(data)
    if not h: return _res(data, False, cls, "ccr_write_failed", k, n0, n0)
    return _res(out, True, cls, "adopted", k, n0, len(out), dropped, h)
def _prose(data):
    out, dropped, blank = [], [], False
    for x in data.splitlines():
        y = " ".join(x.split())
        if not y:
            (dropped if (blank or not out) else out).append("" if (blank or not out) else y)
            blank = True; continue
        if not blank and out and out[-1] == y:
            dropped.append(y); continue
        blank = False; out.append(y)
    return "\n".join(out), dropped
def md_compact(text):
    out, dropped, fence, fm, blank = [], [], False, 0, False
    for i, raw in enumerate(text.splitlines()):
        s = raw.strip()
        if (i == 0 and s == "---") or fm == 1:
            out.append(raw); fm = 2 if (s == "---" and (fm or i)) else 1; continue
        if s.startswith("```"):
            fence = not fence; out.append(raw); continue
        if fence or raw.startswith(("\t", "    ")) or s.startswith(("#", "|")) or KEEP.search(raw):
            out.append(raw); blank = False; continue
        y = " ".join(raw.split())
        if not y:
            (dropped if (blank or not out) else out).append(raw if (blank or not out) else y)
            blank = True; continue
        if not blank and out and out[-1] == y:
            dropped.append(y); continue
        blank = False; out.append(y)
    while out and not out[-1].strip(): dropped.append(out.pop())
    return "\n".join(out), dropped
def _transform(data, kind):
    if kind == "json":
        return json.dumps(json.loads(data), separators=(",", ":"), ensure_ascii=False, sort_keys=True), []
    if kind not in ("jsonl", "csv", "log", "md", "prose"): raise ValueError("kind")
    out, dropped = [], []
    for x in data.splitlines():
        if not x.strip(): dropped.append(x)
        elif kind == "jsonl": out.append(json.dumps(json.loads(x), separators=(",", ":"), ensure_ascii=False, sort_keys=True))
        else: out.append(x.rstrip() if kind in ("csv", "log") else x)
    if kind == "md": return md_compact(data)
    if kind == "prose": return _prose(data)
    return "\n".join(out), dropped
def is_compressible_path(path):
    p = str(path or "")
    if not p or p.lower().endswith(".original.md"): return False
    e = os.path.splitext(os.path.basename(p.lower()))[1]
    return e not in DENY and e in ALLOW
def fit_budget(items, limit, render=None, sacrifice_order=None):
    render = render or (lambda xs: "\n".join(xs))
    xs = [str(x) for x in (items or [])]
    kept, red = list(range(len(xs))), []
    order = [i for i in (sacrifice_order or kept) if i in kept]
    text = render([xs[i] for i in kept])
    while len(text) > int(limit) and len(kept) > 2:
        inner = kept[1:-1]; cand = [i for i in order if i in inner] or inner
        v = max(cand, key=lambda i: len(xs[i]))
        kept.remove(v); red.append(v); text = render([xs[i] for i in kept])
    return {"text": text, "kept": kept, "reductions": red, "over_budget": len(text) > int(limit)}
def stats():
    d = dict(_ST); d["by_kind"] = dict(_ST["by_kind"]); d["inferred"] = True
    return d
def demo():
    src = "# Baslik\n\n\n\nBu bir deneme metnidir.  https://x.dev/a `code` 42 satir.\n\n"
    print("detect:", detect(src))
    r1 = compress(src, mode="record")
    print("record:", r1["ok"], r1["cls"], r1["reason"], "byte-ayni:", r1["out"] == src)
    r2 = compress(src, allow_lossy=True)
    print("md auto:", r2["ok"], r2["cls"], r2["bytes_before"], "->", r2["bytes_after"])
    back = retrieve(r2["handle"]) if r2["ok"] else None
    print("retrieve:", None if back is None else back.decode("utf-8") == src)
    b = fit_budget(["HEADER", "orta-1-uzun-metin" * 8, "orta-2" * 4, "FOOTER"], 40)
    print("fit_budget: kept=%s reductions=%s over=%s" % (b["kept"], b["reductions"], b["over_budget"]))
    print("stats:", json.dumps(stats(), sort_keys=True))
    return 0
def self_test():
    md, ok = "# T\n\npara bir\n\n\n\npara iki\n", []
    def t(n, c): ok.append((n, bool(c)))
    def ls(): return set(os.listdir(ccr_dir())) if os.path.isdir(ccr_dir()) else set()
    r = compress(md, kind="nope"); t("C2 unknown kind passthrough", r["ok"] is False and r["out"] == md)
    r = compress('{"a": ,}', kind="json"); t("C3 bozuk json fail-closed", r["ok"] is False and r["out"] == '{"a": ,}')
    r = compress(md, mode="record"); t("C4 record passthrough", r["ok"] is True and r["cls"] == "S0" and r["out"] == md)
    b4 = ls(); r = compress(md, mode="simulate", allow_lossy=True)
    t("C5 simulate CCR yazmaz", r["handle"] is None and b4 == ls() and r["out"] == md and r["reason"] == "simulate_no_ccr")
    r = compress(md, allow_lossy=False); t("C6 allow_lossy=False S4 passthrough", r["ok"] is False and r["out"] == md and r["reason"] == "lossy_not_allowed")
    r = compress(md, allow_lossy=True); t("C7 allow_lossy=True handle+dropped", r["ok"] is True and bool(r["handle"]) and bool(r["dropped"]) and r["cls"] == "S4")
    t("C8 retrieve byte-ayni", retrieve(r["handle"]) == md.encode("utf-8"))
    t("C9 olmayan handle None", retrieve("deadbeef.original") is None and retrieve("") is None)
    r = compress('{"a":1}', kind="json"); t("C10 sonuc buyuk passthrough", r["ok"] is False and r["out"] == '{"a":1}')
    c = "# H\n```\nx = 1\n```\ninline `y` https://a.b/c /tmp/p --flag 42\n"; o, _ = md_compact(c)
    t("C11 kod/inline/URL/path/komut/sayi exact", "```" in o.splitlines() and "x = 1" in o and "inline `y` https://a.b/c /tmp/p --flag 42" in o)
    f = "---\nk: v\n---\n# Baslik metni\n| a | b |\n|---|---|\n| 1 | 2 |\n\n\ngovde\n"; o, _ = md_compact(f)
    t("C12 frontmatter/baslik/tablo korunur", o.startswith("---\nk: v\n---\n# Baslik metni") and "| 1 | 2 |" in o and "|---|" in o)
    t("C13 path izinleri", is_compressible_path("a.py") is False and is_compressible_path("a.json") is False and is_compressible_path("a.yaml") is False and is_compressible_path("a.md") is True and is_compressible_path("x.original.md") is False and is_compressible_path("README") is True)
    r = compress(md, source="user_prompt"); t("C14 user_prompt passthrough", r["ok"] is True and r["out"] == md and r["reason"] == "user_prompt_immutable")
    leak = "# T\nanahtar sk-ABCD1234EFGH\n\n\n\ngovde\n"; r = compress(leak, allow_lossy=True)
    t("C15 credential CCR reddi", r["ok"] is False and r["out"] == leak and r["reason"] == "credential_present" and r["handle"] is None)
    leak = "# T\ndb redis://u:Uydurma%s@h/0\n\n\n\ngovde\n" % "P4r"; r = compress(leak, allow_lossy=True)
    t("C15b D-261 baglanti cumlesi CCR reddi", r["reason"] == "credential_present" and r["handle"] is None)
    r = compress("# T\nbkz https://h.example/x?token=abc12345\n\n\n\ngovde\n", allow_lossy=True); t("C15c D-261 ad=deger sikistirmayi engellemez", r["reason"] == "adopted")
    it = ["HEAD", "A" * 40, "B" * 10, "C" * 5, "FOOT"]; b, b2 = fit_budget(it, 20), fit_budget(it, 5)
    t("C16 fit_budget oge dusurur", b["kept"] == [0, 3, 4] and b["reductions"] == [1, 2] and b["over_budget"] is False and b["text"] == "HEAD\n" + "C" * 5 + "\nFOOT" and b2["kept"] == [0, 4] and b2["over_budget"] is True and "A" * 40 not in b["text"])
    si = safety_info("S9"); t("C17 bilinmeyen sinif fail-closed", si["fail_closed"] is True and si["reversible"] is False and si["requires_ccr"] is True)
    s = stats(); t("C18 stats sayaclari", s["calls"] > 0 and s["by_kind"].get("md", 0) > 0 and s["inferred"] is True and s["passthrough"] + s["compressed"] == s["calls"] and s["bytes_saved"] >= 0)
    got = [detect(md), detect('{"a":1}'), detect('{"a":1}\n{"b":2}'), detect("2026-01-01 err\n2026-01-02 ok"), detect("a,b,c\n1,2,3"), detect("def f():\n  return 1"), detect("sade metin")]
    ok.insert(0, ("C1 detect tur + deterministik", got == ["md", "json", "jsonl", "log", "csv", "code", "prose"] and detect(md) == detect(md)))
    for name, passed in ok: print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1
def main(argv):
    if "--self-test" in argv: return self_test()
    if "--demo" in argv: return demo()
    print("kullanim: python tools/compaction_policy.py [--self-test|--demo]")
    return 2
if __name__ == "__main__":
    sys.exit(main(sys.argv))
