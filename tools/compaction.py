#!/usr/bin/env python3
# compaction.py - D-97 3-seviyeli context compaction. Yalniz stdlib. G-10: sadece ekleme.
# S1 CLEAR_RESULTS (~%40, side-call yok) | S2 SUMMARIZE (~%95, 1 side-call)
# S3 OPAQUE = [CAPABILITY_GAP] (provider-native opaque item yok; uydurma yok).
# Prefix cache: head (system + ilk user) bayt-ayni kalir; timestamp/model/tool swap yok.
import json, sys

CHAR_PER_TOKEN = 4      # [ESTIMATED] model bazli tokenizer yok, chars/4 yaklasik
KEEP_LAST = 6
SUMMARY_MARK, CLEARED, GAP = "[SUMMARY]", "[CLEARED]", "[CAPABILITY_GAP]"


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
    """recent slice tool result ile baslayamaz: her assistant tool_call kendi
    tool result'lariyla kalacak sekilde kesim noktasi geri kaydirilir."""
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
    head_end = _head_end(messages)
    tail_start = safe_cut(messages, max(head_end, len(messages) - int(keep_last)))
    middle = messages[head_end:tail_start]
    head, tail = [dict(m) for m in messages[:head_end]], [dict(m) for m in messages[tail_start:]]
    return head + ([_summarize(middle)] if middle else []) + tail


def maybe_compact(messages, token_limit, keep_last=KEEP_LAST):
    """Esik asilirsa once CLEAR, hala asiksa SUMMARIZE.
    Donus: (new_messages, action, side_calls); side_calls butceye sayilir."""
    msgs = [dict(m) for m in messages]
    if not token_limit or token_limit <= 0 or estimate_tokens(msgs) <= token_limit:
        return msgs, "NONE", 0
    cleared, _ = clear_results(msgs)
    if estimate_tokens(cleared) <= token_limit:
        return cleared, "CLEAR", 0
    head_end = _head_end(cleared)
    tail_start = safe_cut(cleared, max(head_end, len(cleared) - int(keep_last)))
    return compact_head_last_middle(cleared, keep_last), "SUMMARY", 1 if tail_start > head_end else 0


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


def self_test():
    ok, msgs = [], _big(4000, 2666); base = estimate_tokens(msgs)
    out, action, side = maybe_compact(msgs, int(base * 0.62))
    ok.append(("Test1 CLEAR tetiklendi", action == "CLEAR" and side == 0))
    ok.append(("Test1 ~%40 kucultme", 0.35 <= 1 - estimate_tokens(out) / float(base) <= 0.45))
    m2 = _big(8000, 400); o2, a2, s2 = maybe_compact(m2, estimate_tokens(m2) // 2)
    ok.append(("Test2 SUMMARY tetiklendi", a2 == "SUMMARY" and s2 == 1))
    ok.append(("Test2 head korunur", o2[0] == m2[0] and o2[1] == m2[1]))
    ok.append(("Test2 son 6 korunur", o2[-6:] == m2[-6:]))
    p = [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}]
    p += [x for i, n in (("1", "a"), ("2", "b")) for x in (
        {"role": "assistant", "content": "", "tool_calls": [{"id": i, "function": {"name": n}}]},
        {"role": "tool", "tool_call_id": i, "name": n, "content": "r"})]
    p += [{"role": "assistant", "content": c} for c in ("x", "y")]
    o3 = compact_head_last_middle(p, keep_last=3)
    ok.append(("Test3 kesim geri kaydi", safe_cut(p, 5) == 4 and p[4].get("tool_calls") is not None))
    ok.append(("Test3 pair bozulmadi", _pairs_ok(o3) and o3[3].get("tool_calls") is not None))
    o4, a4, s4 = maybe_compact([{"role": "user", "content": "kisa"}], 100000)
    ok.append(("Test4 NONE side_calls=0", a4 == "NONE" and s4 == 0))
    ok.append(("Test5 OPAQUE gap", opaque().startswith(GAP)))
    ok.append(("estimate ~chars/4", estimate_tokens([{"role": "user", "content": "x" * 400}]) == 100))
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
