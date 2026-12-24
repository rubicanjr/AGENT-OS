#!/usr/bin/env python3
# memory_recall.py - D-115 zaman-gecerli durable memory recall + enjeksiyon butcesi.
# stdlib-only (sqlite3, re, hashlib, math, tempfile, os, sys); ag/LLM cagrisi YOK.
# Sozlesme: superagent/00_charter/MEMORY_RECALL.md | CLI: [--self-test|--demo]
# Append-only: satir silinmez, text degismez; gecersizlestirme supersede().
import contextlib, hashlib, math, os, re, sqlite3, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compaction_policy; from compaction_policy import fit_budget  # D-114; yerel kopya YOK (TRAP-T6)
from redaction import mask_email, mask_phone, mask_secrets
K1, B = 1.5, 0.75  # caveman mem/bm25.go KAYNAK degerleri
MIN_SCORE = 1.0  # BIZIM secimimiz [ESTIMATED]; kaynak parametresi DEGIL (TRAP-T4)
RECALL_MAX = 12  # sayisal tavan (v7b state.py L631/L636); limit <= RECALL_MAX
SACRIFICE = ("full_body", "low_score", "old_entry")  # sabit fedakarlik sirasi (veri)
TOK = re.compile(r"[a-z0-9çğıöşü]+")
CRED2 = re.compile(r"(?i)\b(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*\S+")
HEADER, Q = "## MEMORY RECALL (bm25, used_vector=False)", "deploy rollback"
ROW = "id,text,created_at,valid_from,valid_until,verified,status"
SCHEMA = ("CREATE TABLE IF NOT EXISTS memories(id TEXT PRIMARY KEY, text TEXT NOT NULL, created_at TEXT NOT NULL,"
          " valid_from TEXT NOT NULL, valid_until TEXT, supersedes TEXT, superseded_by TEXT,"
          " verified INTEGER NOT NULL DEFAULT 0, source TEXT, host_session TEXT, memory_session TEXT UNIQUE,"
          " status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','superseded','expired')))")
INS = ("INSERT INTO memories(id,text,created_at,valid_from,valid_until,supersedes,superseded_by,verified,source,"
       "host_session,memory_session,status) VALUES(?,?,?,?,NULL,NULL,NULL,?,?,?,?,'active')")
def now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def redact(text):
    # G5: credential -> [ENV:VAR]; YAZIMDAN ONCE (id temiz metinden uretilir)
    return mask_phone(mask_email(CRED2.sub(lambda m: m.group(1) + "=[ENV:VAR]", mask_secrets(text or "", "[ENV:VAR]"))))
def _toks(text): return TOK.findall(str(text or "").lower())
def _rec(h, full=True):
    return "### %s score=%.3f\n%s" % (h["id"], h["score"], h["text"] if full else
                                      (h["text"].strip().splitlines() or [""])[0] + "\n[body omitted]")
def _foot(n): return "[recall: %d hit | used_vector=False | sacrifice_order=%s]" % (n, ",".join(SACRIFICE))
class MemoryRecall:
    """Durable SQLite store + deterministik BM25 recall + olcerek-fit enjeksiyon."""
    def __init__(self, path=None):
        self.path = path or os.environ.get("MEMORY_RECALL_DB") or os.path.join(
            tempfile.gettempdir(), "agent_os_memory_recall.sqlite3")
        self._q(SCHEMA)
    def _open(self):
        con = sqlite3.connect(self.path, isolation_level=None, timeout=10)
        con.row_factory = sqlite3.Row
        return con
    def _q(self, sql, args=(), one=False):
        with contextlib.closing(self._open()) as con: rows = [dict(r) for r in con.execute(sql, args).fetchall()]
        return (rows[0] if rows else None) if one else rows
    def _tx(self, fn):
        # write-lock ARAMADAN ONCE alinir (replay dedupe; crash'te mukerrer yazim yok)
        with contextlib.closing(self._open()) as con:
            try:
                con.execute("BEGIN IMMEDIATE"); r = fn(con); con.execute("COMMIT"); return r
            except Exception:
                con.execute("ROLLBACK"); raise
    def add(self, text, verified=False, source="", host_session=None):
        # ham metin ONCE durable; sikistirma YOK. G5 redaction yazimdan once.
        clean = redact(text)
        mid = hashlib.sha256(clean.encode("utf-8")).hexdigest()[:16]
        ts = now()
        def ins(con):
            if con.execute("SELECT 1 FROM memories WHERE id=?", (mid,)).fetchone():
                return mid  # idempotent: yeni satir YOK
            con.execute(INS, (mid, clean, ts, ts, 1 if verified else 0, redact(source), host_session,
                              "%s@%s" % (mid, host_session or "local")))
            return mid
        return self._tx(ins)
    def supersede(self, old_id, new_id, as_of):  # gecersizlestirme: text DEGISMEZ, satir SILINMEZ
        def upd(con):
            if len(con.execute("SELECT id FROM memories WHERE id IN (?,?)", (old_id, new_id)).fetchall()) != 2:
                return False
            con.execute("UPDATE memories SET valid_until=?, superseded_by=?, status='superseded' WHERE id=?",
                        (as_of or now(), new_id, old_id))
            con.execute("UPDATE memories SET supersedes=? WHERE id=?", (old_id, new_id))
            return True
        return self._tx(upd)
    def get(self, mid): return self._q("SELECT * FROM memories WHERE id=?", (mid,), True)
    def count(self): return int(self._q("SELECT COUNT(*) AS c FROM memories")[0]["c"])
    def _rows(self, as_of, verified_only):
        return sorted([r for r in self._q("SELECT " + ROW + " FROM memories WHERE status='active'")
                       if not (verified_only and not r["verified"]) and not r["valid_from"] > as_of
                       and not (r["valid_until"] and r["valid_until"] <= as_of)], key=lambda r: r["id"])
    def _bm25(self, rows, query):
        docs, n = [_toks(r["text"]) for r in rows], len(rows)
        avg = (sum(map(len, docs)) / float(n)) or 1.0
        df = {}
        for d in docs:
            for tk in set(d):
                df[tk] = df.get(tk, 0) + 1
        q, scored = _toks(query), []
        for r, d in zip(rows, docs):
            tf = {tk: d.count(tk) for tk in set(d)}
            s = sum(math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5)) * f * (K1 + 1)
                    / (f + K1 * (1 - B + B * len(d) / avg)) for t in q for f in (tf.get(t, 0),) if f)
            if s > 0:
                scored.append({"id": r["id"], "score": round(s, 6), "text": r["text"]})
        return sorted(scored, key=lambda x: (-x["score"], x["id"]))  # deterministik (G6)
    def recall(self, query, limit=5, as_of=None, verified_only=True):
        as_of, limit = as_of or now(), max(0, min(int(limit), RECALL_MAX))
        rows = self._rows(as_of, verified_only)
        if not rows or not limit: return []
        scored = self._bm25(rows, query)
        return scored[:limit] if scored and scored[0]["score"] >= MIN_SCORE else []  # fails toward no recall
    def inject(self, query, budget_chars, as_of=None):
        hits = self.recall(query, as_of=as_of)
        born = {r["id"]: r["created_at"] for r in (self._q(
            "SELECT id,created_at FROM memories WHERE id IN (%s)" % ",".join("?" * len(hits)),
            tuple(h["id"] for h in hits)) if hits else [])}
        recs, red, limit = [[h, _rec(h)] for h in hits], 0, int(budget_chars)
        def build():
            return "\n".join([HEADER] + [r[1] for r in recs] + [_foot(len(hits))])
        for step in SACRIFICE:  # SABIT fedakarlik sirasi (veri)
            if step == "full_body":  # yalniz govde kisalir, kayit sayisi korunur; yarim kesme yok
                for i in sorted(range(len(recs)), key=lambda i: -len(recs[i][1])):
                    if len(build()) <= limit:
                        break
                    c = _rec(recs[i][0], False)
                    if len(c) < len(recs[i][1]):
                        recs[i][1], red = c, red + 1
                continue
            key = (lambda i: (recs[i][0]["score"], recs[i][0]["id"])) if step == "low_score" else \
                (lambda i: (born.get(recs[i][0]["id"], ""), recs[i][0]["id"]))
            while len(build()) > limit and len(recs) > 1:  # >=1 kayit her zaman hayatta
                recs.pop(min(range(len(recs)), key=key))
                red += 1
        b = fit_budget([HEADER] + [r[1] for r in recs] + [_foot(len(hits))], limit,
                       render=lambda xs: "\n".join(xs))
        kept, text, over = [i - 1 for i in b["kept"] if 0 < i <= len(recs)], b["text"], b["over_budget"]
        if recs and not kept:  # sozlesme: en az 1 kayit her zaman hayatta
            text, over, kept = "\n".join([HEADER, recs[0][1], _foot(len(hits))]), len(b["text"]) > limit, [0]
            red += 1
        return {"text": text, "kept": len(kept), "reductions": red + len(b["reductions"]),
                "over_budget": over, "used_vector": False}
def _mk(base, name="x"):
    return MemoryRecall(os.path.join(base, name + ".sqlite3"))
def _store(base, name, extra=()):
    m = _mk(base, name)
    for i in range(6):
        m.add("filler note about unrelated topic number %d" % i, verified=True, source="t")
    return m, [m.add(t, verified=True, source="t") for t in (Q + " procedure runbook step by step",) + tuple(extra)]
def _cases():
    """M1..M17: (ad, gecti) listesi; her test taze store uzerinde kosar."""
    b, out = tempfile.mkdtemp(prefix="d115_"), []; src = open(os.path.abspath(__file__), encoding="utf-8").read()
    t = lambda n, c: out.append((n, bool(c)))
    ids = lambda m: [h["id"] for h in m.recall(Q)]
    m = _mk(b, "m1")
    i1 = m.add("ham metin durable kayit"); r1, n0 = m.get(i1), m.count()
    t("M1 add ham metin durable, id doner", len(i1) == 16 and r1["text"] == "ham metin durable kayit"
      and r1["status"] == "active")
    t("M2 add idempotent: ayni id, satir artmaz", m.add("ham metin durable kayit") == i1 and m.count() == n0)
    body, raw = m.get(m.add("api_key=ZZTOPSECRET9 token sk-ABCD1234EFGH"))["text"], open(m.path, "rb").read()
    t("M3 credential [ENV:VAR], ham deger DB'de yok", "[ENV:VAR]" in body and all(
        s not in body and s.encode() not in raw for s in ("ZZTOPSECRET9", "sk-ABCD1234EFGH")))
    m, _ = _store(b, "m4"); uv = m.add(Q + " unverified ledger note", verified=False, source="t")
    t("M4 verified=0 recall'da yok", uv not in ids(m))
    m, st = _store(b, "m5")
    old, new = st[0], m.add(Q + " procedure runbook step by step v2 final", verified=True, source="t")
    before, done = m.get(old)["text"], m.supersede(old, new, now()); ro, rn = m.get(old), m.get(new)
    t("M5 supersede: valid_until + link + old recall'da yok", done and ro["valid_until"]
      and ro["superseded_by"] == new and rn["supersedes"] == old and ro["status"] == "superseded"
      and old not in ids(m))
    t("M14 append-only: text byte-ayni + kaynakta silme yok", ro["text"] == before
      and re.search(r"execute\(\s*[\"']\s*" + "DEL" + "ETE", src, re.I) is None)
    m, _ = _store(b, "m6"); fut = m.add(Q + " future dated note", verified=True, source="t")
    m._q("UPDATE memories SET valid_from='2099-01-01T00:00:00Z' WHERE id=?", (fut,))
    t("M6 as_of zamansal: valid_from gelecekte olan yok", fut not in ids(m))
    m, _ = _store(b, "m7")
    t("M7 BM25 determinizm: ayni sira ve skorlar", m.recall(Q) == m.recall(Q) and len(m.recall(Q)) == 1)
    t("M8 muhafakar esik: alakasiz sorgu -> []", m.recall("quantum chromodynamics lattice") == [])
    t("M9 bos store -> [], crash yok", _mk(b, "m9").recall("deploy") == [])
    m, _ = _store(b, "m10", (Q + " body alpha\nline two alpha\nline three alpha",
                             Q + " body beta\nline two beta\nline three beta"))
    hits, r = m.recall(Q), m.inject(Q, 200); tiny = m.inject(Q, 10)
    t("M10 butce asimi: whole-item drop + reductions>0",
      len(hits) == 3 and r["reductions"] > 0 and r["kept"] < len(hits) and bool(r["text"]))
    t("M11 header/footer/en az 1 kayit hayatta", r["text"].startswith(HEADER)
      and r["text"].rstrip().endswith("]") and r["kept"] >= 1)
    t("M12 over_budget dogru (dusecek kalmadi, hala asim)",
      tiny["over_budget"] is True and tiny["kept"] == 1 and len(tiny["text"]) > 10)
    t("M13 used_vector=False ifsasi", tiny["used_vector"] is False and r["used_vector"] is False
      and "used_vector=False" in tiny["text"] and "used_vector=False" in r["text"])
    t("M15 fit_budget compaction_policy'den import (yerel def yok)",
      fit_budget.__module__ == "compaction_policy" and ("def " + "fit_budget(") not in src)
    t("M16 --demo exit 0", demo() == 0)
    m = _mk(b, "m17"); m.add("yaz a@b.co db mysql://u:Uydurma%s@h/x" % "P4r", source="c@d.co"); raw = open(m.path, "rb").read()
    t("M17 D-261 e-posta, baglanti cumlesi ve kaynak alani DB'de acik degil", not any(s in raw for s in (b"a@b.co", b"UydurmaP4r", b"c@d.co")))
    return out
def self_test():
    ok = _cases()
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1
def demo():
    """add (biri verified=0) -> recall -> supersede -> inject zinciri; exit 0."""
    m = _mk(tempfile.mkdtemp(prefix="d115_demo_"), "demo")
    for i in range(4):
        m.add("filler note about unrelated topic number %d" % i, verified=True, source="demo")
    old = m.add(Q + " procedure runbook step by step", verified=True, source="demo")
    for txt, ver in ((Q + " owner is platform team", True), (Q + " unverified draft note", False)):
        m.add(txt, verified=ver, source="demo")
    print("add: %d satir (3 karar kaydi, biri verified=0; 4 dolgu)" % m.count())
    print("recall:", [h["id"] for h in m.recall(Q)])
    new = m.add(Q + " procedure runbook step by step v2 final", verified=True, source="demo")
    print("supersede:", m.supersede(old, new, now()), "old.valid_until =", m.get(old)["valid_until"],
          "| recall:", [h["id"] for h in m.recall(Q)])
    r = m.inject(Q, 240)
    print("inject: kept=%d reductions=%d over=%s used_vector=%s chars=%d"
          % (r["kept"], r["reductions"], r["over_budget"], r["used_vector"], len(r["text"])))
    print(r["text"])
    return 0
def main(argv):
    if "--self-test" in argv:
        return self_test()
    if "--demo" in argv:
        return demo()
    print("kullanim: python tools/memory_recall.py [--self-test|--demo]")
    return 2
if __name__ == "__main__":
    sys.exit(main(sys.argv))
# [CAPABILITY_GAP] vector_search (yalniz BM25, used_vector=False her zaman) | semantic_dedup (icerik-hash)
# [CAPABILITY_GAP] llm_rerank yok | markdown_index_rebuild yok (kayitlar add() ile girer)
# [CAPABILITY_GAP] cross_session_sync yok (tek makine tek DB)
