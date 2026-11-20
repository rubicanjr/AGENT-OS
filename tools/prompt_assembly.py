#!/usr/bin/env python3
# prompt_assembly.py - D-109 cache-dostu prompt tier sirasi + cache breakpoint + skills delta. Yalniz stdlib.
# Kural: worktree-bagimli satirlar volatile'da; paylasilan prefix (stable+context) degismez kalir.
import sys, time

CAPABILITY_GAPS = ["provider_cache_control_runtime", "skills_index_store"]
DEFAULT_IDENTITY = "AGENT OS coordinator (stable tier)"
WORKTREE_MARKERS = ("worktree", "cwd", "branch", "git ", "/worktrees/")


def is_worktree_dependent(line):
    low = str(line or "").lower()
    return any(m in low for m in WORKTREE_MARKERS)


def assemble(messages=None, static=None, dynamic=None, worktree_lines=None, skills_note="", now=None):
    # stable -> context -> volatile; yalniz volatile tur degisken satirlari tasir
    msgs = [m for m in (messages or []) if isinstance(m, dict)]
    stable = str(static).strip() if str(static or "").strip() else DEFAULT_IDENTITY
    ctx = [str(dynamic).strip()] if str(dynamic or "").strip() else []
    ctx += [str(m.get("content", "")) for m in msgs if str(m.get("content", "")).strip()]
    vol = [str(l).strip() for l in (worktree_lines or []) if str(l).strip()]
    if skills_note:
        vol.append(str(skills_note).strip())
    if now is not False:
        vol.append("session_time=%s" % time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)))
    body = "\n".join(ctx)
    return {"stable": stable, "context": body, "volatile": "\n".join(vol),
            "prefix": (stable + "\n" + body) if body else stable, "messages": msgs,
            "order": ["stable", "context", "volatile"]}


def cache_breakpoints(msgs, max_bp=4):
    # system_and_3: BP1 system, BP2-4 son 3 non-system mesaj (Anthropic max 4)
    msgs, limit = list(msgs or []), max(1, min(int(max_bp), 4))
    sys_idx = [i for i, m in enumerate(msgs) if isinstance(m, dict) and m.get("role") == "system"][:1]
    rest = [i for i, m in enumerate(msgs) if isinstance(m, dict) and m.get("role") != "system"]
    picked = sys_idx + rest[-(limit - len(sys_idx)):] if limit > len(sys_idx) else sys_idx[:limit]
    return sorted(picked)


def skills_index_delta(old_index, new_index):
    # degisim varsa one-shot not; yoksa bos string (prefix bozulmaz)
    old, new = [str(x) for x in (old_index or [])], [str(x) for x in (new_index or [])]
    added = [x for x in new if x not in old]
    removed = [x for x in old if x not in new]
    if not added and not removed:
        return ""
    return "[SKILLS_DELTA] added=%s removed=%s" % (",".join(added) or "-", ",".join(removed) or "-")


def self_test():
    msgs = [{"role": "system", "content": "sys"}, {"role": "user", "content": "soru"},
            {"role": "assistant", "content": "cevap"}]
    a = assemble(msgs, static="S", dynamic="C", worktree_lines=["cwd=/worktrees/p/s"], now=0)
    ok = [("P1 tier sirasi stable->context->volatile", a["order"] == ["stable", "context", "volatile"]
           and a["stable"] == "S" and "C" in a["context"] and "cwd=" in a["volatile"])]
    ok.append(("P2 worktree satiri volatile'da (prefix bozmaz)", "worktrees" not in a["prefix"]
               and "worktrees" in a["volatile"] and is_worktree_dependent("cwd=/worktrees/p/s")))
    bp = cache_breakpoints(msgs + [{"role": "user", "content": "x%d" % i} for i in range(5)])
    ok.append(("P3 breakpoint <=4 + system_and_3", len(bp) <= 4 and bp[0] == 0 and len(bp) == 4
               and bp[-3:] == [5, 6, 7]))
    note = skills_index_delta(["a", "b"], ["b", "c"])
    ok.append(("P4 skills delta degisimse one-shot not", "added=c" in note and "removed=a" in note))
    ok.append(("P5 delta yoksa prefix byte-byte ayni", skills_index_delta(["a"], ["a"]) == ""
               and assemble(msgs, static="S", dynamic="C", worktree_lines=["cwd=/x"], now=0)["prefix"]
               == assemble(msgs, static="S", dynamic="C", worktree_lines=["cwd=/y"], now=0)["prefix"]))
    e = assemble([], now=0)
    ok.append(("P6 bos static -> stable varsayilan kimlik", e["stable"] == DEFAULT_IDENTITY
               and e["context"] == "" and e["prefix"] == DEFAULT_IDENTITY))
    ok.append(("P7 message yok -> volatile timestamp tek satir", e["volatile"].count("\n") == 0
               and e["volatile"].startswith("session_time=")))
    ok.append(("P8 deterministik: ayni girdi -> ayni cikti", assemble(msgs, static="S", dynamic="C",
               worktree_lines=["cwd=/x"], skills_note="[SKILLS_DELTA] added=z removed=-", now=0)
               == assemble(msgs, static="S", dynamic="C", worktree_lines=["cwd=/x"],
                           skills_note="[SKILLS_DELTA] added=z removed=-", now=0)))
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    print("kullanim: python tools/prompt_assembly.py --self-test")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
