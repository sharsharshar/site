"""Every number in the charts about guessing branches: python3 branches.py. Needs numpy, and takes a few seconds."""

import random
import numpy as np
from keep import keep

# ---- five ways to guess, on nine patterns ----


def patterns(n=4000):
    r = random.Random(7)
    p = {}
    p["loop of 100"] = [i % 100 != 99 for i in range(n)]
    p["loop of 8"] = [i % 8 != 7 for i in range(n)]
    p["loop of 4"] = [i % 4 != 3 for i in range(n)]
    p["every other"] = [i % 2 == 0 for i in range(n)]
    p["two on, two off"] = [i % 4 < 2 for i in range(n)]
    p["sorted data"] = [i >= n // 2 for i in range(n)]
    p["9 in 10"] = [r.random() < 0.9 for _ in range(n)]
    p["7 in 10"] = [r.random() < 0.7 for _ in range(n)]
    p["coin flips"] = [r.random() < 0.5 for _ in range(n)]
    return p


def always(t):
    return [True] * len(t)


def last(t):
    return [True] + t[:-1]


def two_bit(t):
    s, o = 2, []
    for x in t:
        o.append(s >= 2)
        s = min(3, s + 1) if x else max(0, s - 1)
    return o


def history(t, h):
    table, past, o = {}, 0, []
    for x in t:
        s = table.get(past, 2)
        o.append(s >= 2)
        table[past] = min(3, s + 1) if x else max(0, s - 1)
        past = (past << 1 | x) & (1 << h) - 1
    return o


WAYS = {
    "always taken": always,
    "same as last time": last,
    "two-bit counter": two_bit,
    "last 4 branches": lambda t: history(t, 4),
    "last 10 branches": lambda t: history(t, 10),
}


def grid():
    keep(
        branches={
            k: {q: round(100 * sum(a == b for a, b in zip(f(t), t)) / len(t), 1) for q, t in patterns().items()}
            for k, f in WAYS.items()
        }
    )


# ---- one predictor, with a part taken out ----


def busy(seed):
    r, t = random.Random(seed), []
    kinds = (
        [("loop", r.randint(3, 30)) for _ in range(14)]
        + [("bias", r.choice((0.02, 0.05, 0.95, 0.98, 0.9))) for _ in range(60)]
        + [("copy", r.randint(1, 4)) for _ in range(22)]
        + [("turn", 0) for _ in range(10)]
    )
    at, last, pcs = [0] * len(kinds), [0] * 8, [r.randrange(1 << 16) for _ in kinds]
    order = list(range(len(kinds)))
    r.shuffle(order)
    i = 0
    while len(t) < 30000:
        b = order[i % len(order)]
        i += 1
        k, v = kinds[b]
        for _ in range(v if k == "loop" else 1):
            at[b] += 1
            if k == "loop":
                d = at[b] % v != 0
            elif k == "bias":
                d = r.random() < v
            elif k == "copy":
                d = last[-v]
            else:
                d = at[b] % 2
            d = int(d)
            t.append((pcs[b], d))
            last = last[1:] + [d]
    return t


def predictor(t, history=8, bits=2, mix=True, plain=True, choose=True, size=12):
    n = 1 << size
    top = (1 << bits) - 1
    g, p, c = [top // 2 + 1] * n, [top // 2 + 1] * n, [2] * n
    h, ok = 0, 0
    for pc, d in t:
        a = pc % n
        gi = (a ^ h << (size - history)) % n if mix else h
        x, y = g[gi] > top // 2, p[a] > top // 2
        guess = x if not plain else y if not history else (x if c[a] > 1 else y) if choose else (x if h & 1 else y)
        ok += guess == d
        if x != y:
            c[a] = max(0, min(3, c[a] + (1 if x == d else -1)))
        for tab, i in ((g, gi), (p, a)):
            tab[i] = max(0, min(top, tab[i] + (1 if d else -1)))
        if history:
            h = (h << 1 | d) & ((1 << history) - 1)
    return ok / len(t)


def parts():
    P = [busy(s) for s in range(12)]
    score = lambda **k: 100 * float(np.mean([predictor(t, **k) for t in P]))
    keep(
        parts={
            "all": score(),
            "rows": [
                ["recent history", score(history=0)],
                ["the branch's address", score(mix=False, plain=False)],
                ["the second table", score(plain=False)],
                ["counters that hesitate", score(bits=1)],
                ["most of the space", score(size=8)],
            ],
        }
    )


if __name__ == "__main__":
    for f in (grid, parts):
        f()
