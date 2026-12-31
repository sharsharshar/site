"""Every number in the charts about guessing branches: python3 branches.py. Needs numpy, and takes a few seconds."""

import random, zlib
from multiprocessing import Pool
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


# ---- seven predictors on 8 made-up programs, each with 7 kinds of branch ----

KINDS = ["loop", "lean", "turn", "cycle", "copy", "pair", "noise"]


def program(p, T=24000):
    r = random.Random(p + 1)
    size = [6, 8, 12, 16, 24, 32, 48, 64][p]
    fs = []
    for _ in range(size):
        f = []
        for k in r.sample(range(7), 7):
            f.append(
                {
                    "kind": k,
                    "pc": r.randrange(1 << 20),
                    "n": r.randint(3, 6 + 2 * p),
                    "lean": r.choice((0.02, 0.04, 0.96, 0.98)),
                    "cycle": [r.randrange(2) for _ in range(r.randint(3, 7))],
                    "a": r.randint(1, 5),
                    "b": r.randint(2, 6),
                    "flip": r.randrange(2),
                    "odds": r.uniform(0.6, 0.8),
                    "at": 0,
                }
            )
        fs.append(f)
    w = [1 / (i + 1) ** 0.7 for i in range(size)]
    past, out, cur = [0] * 8, [], 0
    while len(out) < T:
        for _ in range(r.randint(2, 6)):  # call the same function a few times
            for b in fs[cur]:
                k = KINDS[b["kind"]]
                b["at"] += 1
                i = b["at"]
                for j in range(b["n"] if k == "loop" else 1):
                    d = (
                        j < b["n"] - 1
                        if k == "loop"
                        else r.random() < b["lean"]
                        if k == "lean"
                        else i % 2
                        if k == "turn"
                        else b["cycle"][i % len(b["cycle"])]
                        if k == "cycle"
                        else past[-b["a"]] ^ b["flip"]
                        if k == "copy"
                        else past[-b["a"]] ^ past[-b["b"]]
                        if k == "pair"
                        else r.random() < b["odds"]
                    )
                    d = int(d)
                    out.append((b["pc"], d, b["kind"]))
                    past = past[1:] + [d]
        cur = r.choices(range(size), w)[0]
    return out


up = lambda t, i, d, top: t.__setitem__(i, min(top, t[i] + 1) if d else max(0, t[i] - 1))


class Bit:  # does what it did last time
    def __init__(s, L):
        s.n = 1 << (8 + 2 * L)
        s.t = [1] * s.n
        s.store, s.touch = s.n, 1

    def __call__(s, pc, d):
        i = pc % s.n
        g = s.t[i]
        s.t[i] = d
        return g


class Two:  # needs two surprises to change its mind
    def __init__(s, L):
        s.n = 1 << (7 + 2 * L)
        s.t = [2] * s.n
        s.store, s.touch = 2 * s.n, 2

    def __call__(s, pc, d):
        i = pc % s.n
        g = s.t[i] > 1
        up(s.t, i, d, 3)
        return g


class Shared:  # gshare: the branch and the recent history pick the counter
    def __init__(s, L):
        s.b = 8 + 2 * L
        s.n = 1 << s.b
        s.t = [2] * s.n
        s.h = 0
        s.store, s.touch = 2 * s.n + s.b, s.b + 2

    def __call__(s, pc, d):
        i = (pc ^ s.h) % s.n
        g = s.t[i] > 1
        up(s.t, i, d, 3)
        s.h = (s.h << 1 | d) % s.n
        return g


class Own:  # each branch keeps its own history
    def __init__(s, L):
        s.k = 6 + 2 * L
        s.m = 1 << (5 + 2 * L)
        s.h = [0] * s.m
        s.t = [2] * (1 << s.k)
        s.store, s.touch = s.m * s.k + 2 * len(s.t), s.k + 2

    def __call__(s, pc, d):
        j = pc % s.m
        i = s.h[j]
        g = s.t[i] > 1
        up(s.t, i, d, 3)
        s.h[j] = (i << 1 | d) % len(s.t)
        return g


class Both:  # two of them, and a table that picks
    def __init__(s, L):
        s.a, s.b, s.n = Own(L), Shared(L), 1 << (7 + 2 * L)
        s.c = [2] * s.n
        s.store, s.touch = s.a.store + s.b.store + 2 * s.n, s.a.touch + s.b.touch + 2

    def __call__(s, pc, d):
        x, y, i = s.a(pc, d), s.b(pc, d), pc % s.n
        g = y if s.c[i] > 1 else x
        if x != y:
            up(s.c, i, y == d, 3)
        return g


class Weights:  # a perceptron over the history
    def __init__(s, L):
        s.k = (8, 16, 28)[L]
        s.m = (16, 64, 256)[L]
        s.w = [[0] * (s.k + 1) for _ in range(s.m)]
        s.h = [1] * (s.k + 1)
        s.lim = int(1.93 * s.k + 14)
        s.store, s.touch = 8 * s.m * (s.k + 1) + s.k, 8 * (s.k + 1) + s.k

    def __call__(s, pc, d):
        w = s.w[pc % s.m]
        y = sum(a * b for a, b in zip(w, s.h))
        g = y >= 0
        t = 1 if d else -1
        if g != d or abs(y) <= s.lim:
            s.w[pc % s.m] = [max(-127, min(127, a + t * b)) for a, b in zip(w, s.h)]
        s.h = [1, t] + s.h[1:-1]
        return g


class Tagged:  # tables with longer and longer histories, checked by a tag
    H = (4, 9, 20)

    def __init__(s, L):
        s.b = 5 + 2 * L
        s.n = 1 << s.b
        s.base = Two(L)
        s.t = [[None] * s.n for _ in s.H]
        s.h = 0
        s.r = random.Random(1)
        s.store, s.touch = s.base.store + 3 * 13 * s.n + 20, 2 + 39 + 20

    def __call__(s, pc, d):
        spots = []
        for k, l in enumerate(s.H):
            x = zlib.crc32(b"%d,%d,%d" % (pc, s.h % (1 << l), k))
            spots.append((x % s.n, x >> 20 & 255))
        hit = [k for k, (i, tag) in enumerate(spots) if s.t[k][i] and s.t[k][i][0] == tag]
        low = s.base.t[pc % s.base.n] > 1
        g = alt = low
        if hit:
            g = s.t[hit[-1]][spots[hit[-1]][0]][1] > 3
            alt = s.t[hit[-2]][spots[hit[-2]][0]][1] > 3 if len(hit) > 1 else low
        if hit:
            e = s.t[hit[-1]][spots[hit[-1]][0]]
            e[1] = min(7, e[1] + 1) if d else max(0, e[1] - 1)
            if g != alt:
                e[2] = min(3, e[2] + 1) if g == d else max(0, e[2] - 1)
        else:
            s.base(pc, d)
        if g != d:
            free = [
                k
                for k in range((hit[-1] + 1) if hit else 0, 3)
                if not s.t[k][spots[k][0]] or s.t[k][spots[k][0]][2] == 0
            ]
            if free:
                k = free[0] if s.r.random() < 0.67 else free[-1]
                s.t[k][spots[k][0]] = [spots[k][1], 4 if d else 3, 0]
            else:
                for k in range((hit[-1] + 1) if hit else 0, 3):
                    s.t[k][spots[k][0]][2] -= 1
        s.h = (s.h << 1 | d) & ((1 << 20) - 1)
        return g


ALL = {
    "last time": Bit,
    "two-bit": Two,
    "own history": Own,
    "shared history": Shared,
    "both": Both,
    "weights": Weights,
    "tagged": Tagged,
}


def job(a):
    name, L, p = a
    m = ALL[name](L)
    ok, n = [0] * 7, [0] * 7
    for i, (pc, d, k) in enumerate(program(p)):
        g = m(pc, d)
        if i >= 4000:
            ok[k] += bool(g) == bool(d)
            n[k] += 1
    return name, L, p, [100 * x / y for x, y in zip(ok, n)], 100 * sum(ok) / sum(n), m.store, m.touch


def cases():
    jobs = [(k, L, p) for k in ALL for L in range(3) for p in range(8)]
    with Pool(4) as q:
        got = q.map(job, jobs, chunksize=2)
    cells = {
        k: np.mean([[c for n, l, p, c, *_ in got if (n, l) == (k, L)] for L in range(3)], 0) for k in ALL
    }  # over three sizes
    keep(cases={"kinds": KINDS, "right": {k: v.reshape(-1).tolist() for k, v in cells.items()}})


if __name__ == "__main__":
    for f in (grid, parts, cases):
        f()
