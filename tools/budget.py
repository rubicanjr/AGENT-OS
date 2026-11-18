#!/usr/bin/env python3
# budget.py - D-96 budget + repeated call guard. Yalniz stdlib.
import json, sys, time

REPEAT_LIMIT = 3


class Budget:
    """step/token/sure tavani + ayni cagri tekrar korumasi."""

    def __init__(self, max_steps=15, max_tokens=200000, max_seconds=120, repeat_limit=REPEAT_LIMIT):
        if min(max_steps, max_tokens, max_seconds) <= 0:
            raise ValueError("butce degerleri pozitif olmali")
        self.max_steps, self.max_tokens, self.max_seconds = max_steps, max_tokens, max_seconds
        self.repeat_limit = max(2, repeat_limit)
        self.reset()

    def reset(self):
        self.steps, self.tokens, self.t0 = 0, 0, time.monotonic()
        self.seen_calls, self.limit_hit = {}, None

    def elapsed(self):
        return round(time.monotonic() - self.t0, 3)

    def remaining(self):
        return {"steps": max(0, self.max_steps - self.steps),
                "tokens": max(0, self.max_tokens - self.tokens),
                "seconds": max(0.0, round(self.max_seconds - self.elapsed(), 3))}

    def spend(self, tokens=0, steps=1):
        self.tokens += max(0, int(tokens))
        self.steps += max(0, int(steps))
        return self.remaining()

    def exceeded(self):
        # her model/tool cagrisi ONCESI cagrilir; ilk asim kalici kaydedilir
        if self.limit_hit:
            return self.limit_hit
        if self.steps >= self.max_steps:
            self.limit_hit = "step_limit"
        elif self.tokens >= self.max_tokens:
            self.limit_hit = "token_limit"
        elif self.elapsed() >= self.max_seconds:
            self.limit_hit = "time_limit"
        return self.limit_hit

    @staticmethod
    def key(tool_name, args):
        return str(tool_name) + "|" + json.dumps(args or {}, sort_keys=True, ensure_ascii=False, default=str)

    def repeated(self, tool_name, args):
        # ayni (arac, arguman) 3. kez gelirse yaklasim degistirme uyarisi doner
        k = self.key(tool_name, args)
        n = self.seen_calls.get(k, 0) + 1
        self.seen_calls[k] = n
        return ("same_call_%d_times_change_approach" % n) if n >= self.repeat_limit else None

    def note_edit(self):
        # basarili edit gormus cagrilari sifirlar
        self.seen_calls.clear()
        return True

    def snapshot(self):
        return {"steps": self.steps, "tokens": self.tokens, "elapsed": self.elapsed(),
                "limits": {"steps": self.max_steps, "tokens": self.max_tokens, "seconds": self.max_seconds},
                "repeat_limit": self.repeat_limit, "limit_hit": self.limit_hit}


def self_test():
    ok = []
    b = Budget(max_steps=2, max_tokens=10, max_seconds=60)
    ok.append(("baslangic temiz", b.exceeded() is None))
    b.spend(tokens=5)
    ok.append(("adim 1 gecerli", b.exceeded() is None))
    b.spend(tokens=5)
    ok.append(("step_limit", b.exceeded() == "step_limit"))
    ok.append(("limit kalici", b.exceeded() == "step_limit"))
    t = Budget(max_tokens=5)
    t.spend(tokens=5)
    ok.append(("token_limit", t.exceeded() == "token_limit"))
    s = Budget(max_seconds=1)
    s.t0 -= 5
    ok.append(("time_limit", s.exceeded() == "time_limit"))
    r = Budget()
    ok.append(("tekrar 1-2 sessiz", r.repeated("edit", {"p": 1}) is None and r.repeated("edit", {"p": 1}) is None))
    ok.append(("3. tekrar uyarisi", r.repeated("edit", {"p": 1}) == "same_call_3_times_change_approach"))
    r.note_edit()
    ok.append(("edit reset", r.repeated("edit", {"p": 1}) is None))
    ok.append(("arguman sirasi onemsiz", Budget.key("x", {"a": 1, "b": 2}) == Budget.key("x", {"b": 2, "a": 1})))
    ok.append(("reset sayaclari siler", b.reset() is None and b.steps == 0 and b.tokens == 0))
    for name, passed in ok:
        print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    print("kullanim: python tools/budget.py --self-test")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
