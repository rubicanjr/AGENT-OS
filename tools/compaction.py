#!/usr/bin/env python3
# compaction.py - D-97 3 seviyeli compaction + D-103 sertlestirme. stdlib. G-10: sadece ekleme.
# S1 CLEAR (~%40, side-call yok) | S2 SUMMARY (~%95, 1 side-call) | S3 OPAQUE = [CAPABILITY_GAP]
# D-103: adoption guard, attempt imzasi, hook iptali, replacement history (in-place rewrite yok).
# [CAPABILITY_GAP] async_compaction / remote_compaction / compaction_quality yok (local+mock).
import json, sys

CHAR_PER_TOKEN = 4      # [ESTIMATED] model bazli tokenizer yok; chars/4 yaklasik
KEEP_LAST = 6
SUMMARY_MARK, CLEARED, GAP = "[SUMMARY]", "[CLEARED]", "[CAPABILITY_GAP]"
_V = {"version": 0, "attempts": [], "failure": None, "hook_cancelled": False}

def _text(m):
    c = m.get("content")
    s = c if isinstance(c, str) else ("" if c is None else json.dumps(c, ensure_ascii=False, default=str))
    tc = m.get("tool_calls")
    return s + (json.dumps(tc, ensure_ascii=False, default=str) if tc else "")

def estimate_tokens(messages):
    """[ESTIMATED] chars/4; gercek tokenizer yok."""
    return sum(len(_text(m)) for m in messages if isinstance(m, dict)) // CHAR_PER_TOKEN

def _head_end(messages):
    i = 0
    while i < len(messages) and messages[i].get("role") == "system":
        i += 1
    return i + 1 if i < len(messages) and messages[i].get("role") == "user" else i

def safe_cut(messages, cut):
    """recent slice tool result ile baslayamaz: kesim noktasi geri kaydirilir."""
    cut = max(0, min(int(cut), len(messages)))
    while 0 < cut < len(messages) and messages[cut].get("role") == "tool":
        cut -= 1
    return cut

def clear_results(messages):
    """S1: tool icerigi bosaltilir; ID/name/status alanlari kalir."""
    out, cleared = [], 0
    for m in messages:
        if m.get("role") == "tool" and m.get("content") != CLEARED and _text(m):
            nm = dict(m); nm["content"] = CLEARED; out.append(nm); cleared += 1
        else:
            out.append(dict(m))
    return out, cleared

def _summarize(middle):
    roles, tools = {}, []
    for m in middle:
        r = m.get("role", "?"); roles[r] = roles.get(r, 0) + 1
        tools += [f for f in [(tc.get("function") or {}).get("name") for tc in m.get("tool_calls") or []] if f]
    parts = ["%d mesaj ozetlendi (lossy)" % len(middle),
             "roller: " + ", ".join("%s=%d" % kv for kv in sorted(roles.items()))]
    if tools:
        parts.append("araclar: " + ", ".join(tools[:8]))
    parts.append("token~%d [ESTIMATED]" % estimate_tokens(middle))
    return {"role": "user", "content": SUMMARY_MARK + " " + "; ".join(parts)}

def compact_head_last_middle(messages, keep_last=KEEP_LAST):
    """Head (system + ilk user) ve son N sabit; middle tek ozet mesajina iner."""
    if not messages:
        return []
    h = _head_end(messages)
    t = safe_cut(messages, max(h, len(messages) - int(keep_last)))
    middle = messages[h:t]
    return [dict(m) for m in messages[:h]] + ([_summarize(middle)] if middle else []) + \
        [dict(m) for m in messages[t:]]

# ---- D-103 (append-only; D-97 fonksiyon imzalari korunur) ----
def history_version(): return _V["version"]
def bump_version():
    _V["version"] += 1; return _V["version"]
def adoption_check(candidate, current_version):
    """candidate.generation != history_version -> candidate cop (codex async_compaction.rs)."""
    ok = int((candidate or {}).get("generation", -1)) == int(current_version)
    if not ok: _V["failure"] = "stale_candidate"
    return ok
def attempt_signature(attempt):
    """4'lu imza (codex compact.rs): history_version, model_id, compaction_hash, auth_owner."""
    a = attempt or {}
    return (int(a.get("history_version", -1)), str(a.get("model_id", "")),
            str(a.get("compaction_hash", "")), str(a.get("auth_owner", "")))
def attempt_started(attempt):
    """Ayni imzayla tekrar baslatma engeli; True = yeni attempt serbest."""
    sig = attempt_signature(attempt)
    if sig in _V["attempts"]: return False
    _V["attempts"].append(sig)
    return True
def pre_compact_hook_cancelled(hook_result=None):
    """D-102 exec_policy iptali (exit=2 / False) -> compaction yok, history korunur."""
    c = hook_result is False or (isinstance(hook_result, dict) and hook_result.get("exit") == 2)
    _V["hook_cancelled"] = bool(c)
    return bool(c)
def compaction_failure_preserves_input(messages, reason="unknown"):
    """Basarisizlikta orijinal messages KORUNUR; candidate cop, retry yok."""
    _V["failure"] = str(reason)
    return [dict(m) for m in (messages or [])]
def split_static_dynamic(messages):
    """system_prompts.md: statik prefix (cache korunur) | dinamik tur soneki (cache kirar)."""
    msgs = [dict(m) for m in (messages or [])]
    return msgs[:_head_end(msgs)], msgs[_head_end(msgs):]
def insert_initial_context_before_last_real_user_or_summary(messages, initial_context=None, world_state=None):
    """Replacement history AYRI kurulur; messages DEGISMEZ. Statik block son gercek user
    (yoksa ilk summary) mesajindan ONCE yerlestirilir."""
    msgs = [dict(m) for m in (messages or [])]
    real = [i for i, m in enumerate(msgs) if m.get("role") == "user"
            and not str(m.get("content")).startswith(SUMMARY_MARK)]
    sums = [i for i, m in enumerate(msgs) if str(m.get("content", "")).startswith(SUMMARY_MARK)]
    idx = real[-1] if real else (sums[0] if sums else len(msgs))
    block = [{"role": "system", "content": "## %s\n%s" % (l, v)}
             for l, v in (("INITIAL_CONTEXT", initial_context), ("WORLD_STATE", world_state)) if v]
    return msgs[:idx] + block + msgs[idx:]

def maybe_compact(messages, token_limit, keep_last=KEEP_LAST, tracer=None, spec=None, arm=None):
    """Esik asilirsa CLEAR, hala asiksa SUMMARY; D-103 kapisi: hook -> attempt -> adoption.
    Donus: (new_messages, action, side_calls); side_calls butceye sayilir."""
    spec, msgs = spec or {}, [dict(m) for m in messages]
    log = tracer.log if tracer is not None else (lambda *a, **k: None)
    log("compaction_start", history_version=_V["version"], token_count=estimate_tokens(msgs))
    if pre_compact_hook_cancelled(spec.get("pre_compact_hook")):
        log("compaction_hook_cancelled", hook_type="exec_policy")
        return msgs, "HOOK_CANCELLED", 0
    at = spec.get("compaction_attempt")
    if at is not None:
        if not attempt_started(at): return msgs, "ATTEMPT_DUPLICATE", 0
        if not adoption_check({"generation": at.get("history_version")}, _V["version"]):
            return msgs, "STALE_CANDIDATE", 0
    if not token_limit or token_limit <= 0 or estimate_tokens(msgs) <= token_limit:
        return msgs, "NONE", 0
    base, side = max(1, estimate_tokens(msgs)), 0
    cand, _ = clear_results(msgs)
    action = "CLEAR" if estimate_tokens(cand) <= token_limit else "SUMMARY"
    if action == "SUMMARY":
        h, t = _head_end(cand), safe_cut(cand, max(_head_end(cand), len(cand) - int(keep_last)))
        cand, side = compact_head_last_middle(cand, keep_last), (1 if t > h else 0)
    log("compaction_candidate", generation=_V["version"],
        size_reduction=round(1 - estimate_tokens(cand) / float(base), 3))
    if estimate_tokens(cand) >= base:  # azalma yok -> adopt etme, girdi korunur
        compaction_failure_preserves_input(msgs, "no_reduction")
        log("compaction_failed", reason="no_reduction", input_preserved=True)
        return msgs, "FAILED", 0
    gen = bump_version()
    out = insert_initial_context_before_last_real_user_or_summary(cand, (arm or {}).get("system"),
                                                                 spec.get("spec_id"))
    log("compaction_adopted", new_version=gen, final_tokens=estimate_tokens(cand))
    return out, action, side

def opaque():
    """S3: provider destekli opaque item yok; uydurma yapilmaz."""
    return GAP + " provider_native_compaction desteklenmiyor"

def _pairs_ok(msgs):
    p = 0
    for m in msgs:
        r, tc = m.get("role"), len(m.get("tool_calls") or [])
        if r == "assistant" and tc: p += tc
        elif r == "tool":
            if p <= 0: return False
            p -= 1
        else: p = 0
    return True

def _big(ac, tl):
    m = [{"role": "system", "content": "sys"}, {"role": "user", "content": "gorev"}]
    m += [x for i in range(1, 9) for x in ({"role": "assistant", "content": "a%d " % i + "y" * ac},
                                           {"role": "tool", "name": "t%d" % i, "content": "x" * tl})]
    return m + [{"role": "assistant", "content": "son%d" % i} for i in range(6)]

def _pairs():
    p = [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}]
    p += [x for i, n in (("1", "a"), ("2", "b")) for x in (
        {"role": "assistant", "content": "", "tool_calls": [{"id": i, "function": {"name": n}}]},
        {"role": "tool", "tool_call_id": i, "name": n, "content": "r"})]
    return p + [{"role": "assistant", "content": c} for c in ("x", "y")]

def self_test():
    ok, msgs = [], _big(4000, 2666); base = estimate_tokens(msgs)
    out, action, side = maybe_compact(msgs, int(base * 0.62))
    ok.append(("Test1 CLEAR tetiklendi", action == "CLEAR" and side == 0))
    ok.append(("Test1 ~%40 kucultme", 0.35 <= 1 - estimate_tokens(out) / float(base) <= 0.45))
    m2 = _big(8000, 400); o2, a2, s2 = maybe_compact(m2, estimate_tokens(m2) // 2)
    ok.append(("Test2 SUMMARY tetiklendi", a2 == "SUMMARY" and s2 == 1))
    ok.append(("Test2 head korunur", o2[0] == m2[0] and o2[1] == m2[1]))
    ok.append(("Test2 son 6 korunur", o2[-6:] == m2[-6:]))
    p, o3 = _pairs(), compact_head_last_middle(_pairs(), keep_last=3)
    ok.append(("Test3 kesim geri kaydi", safe_cut(p, 5) == 4 and p[4].get("tool_calls") is not None))
    ok.append(("Test3 pair bozulmadi", _pairs_ok(o3) and o3[3].get("tool_calls") is not None))
    o4, a4, s4 = maybe_compact([{"role": "user", "content": "kisa"}], 100000)
    ok.append(("Test4 NONE side_calls=0", a4 == "NONE" and s4 == 0))
    ok.append(("Test5 OPAQUE gap", opaque().startswith(GAP)))
    ok.append(("estimate ~chars/4", estimate_tokens([{"role": "user", "content": "x" * 400}]) == 100))
    _V.update(version=2, attempts=[], failure=None, hook_cancelled=False)
    ok.append(("C1 yanlis version -> candidate cop",
               adoption_check({"generation": 1}, history_version()) is False and _V["failure"] == "stale_candidate"))
    at = {"history_version": 2, "model_id": "m", "compaction_hash": "h", "auth_owner": "u"}
    ok.append(("C2 ayni imza tekrar engelli", attempt_started(at) is True and attempt_started(dict(at)) is False))
    ok.append(("C3 hook iptali -> history korunur",
               pre_compact_hook_cancelled({"exit": 2}) is True
               and maybe_compact(msgs, 1, spec={"pre_compact_hook": {"exit": 2}})[1] == "HOOK_CANCELLED"))
    bm = [{"role": "system", "content": "s"}, {"role": "user", "content": "u"},
          {"role": "assistant", "content": "a"}]
    snap = json.dumps(bm, sort_keys=True)
    rep = insert_initial_context_before_last_real_user_or_summary(bm, "ctx", "ws")
    ok.append(("C4 in-place rewrite yok", json.dumps(bm, sort_keys=True) == snap
               and rep is not bm and rep[1]["content"].startswith("## INITIAL_CONTEXT")))
    cp = compaction_failure_preserves_input(bm, "x")
    ok.append(("C5 basarisizlikta girdi korunur", cp == bm and cp is not bm and _V["failure"] == "x"))
    st, dy = split_static_dynamic(bm)
    ok.append(("C6 statik/dinamik ayrildi", len(st) == 2 and len(dy) == 1 and st[0]["role"] == "system"))
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1

def main(argv):
    if "--self-test" in argv:
        return self_test()
    print("kullanim: python tools/compaction.py --self-test")
    return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv))
