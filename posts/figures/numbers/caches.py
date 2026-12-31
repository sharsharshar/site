"""Every number in the charts about caches: python3 caches.py. Needs numpy, and takes about ten seconds."""

import math, random
from collections import OrderedDict, defaultdict
from multiprocessing import Pool
import numpy as np
from keep import fill, keep
import misses as M

SIZE, LEN = 32, 3000

# ---- nine rules for which line a full cache drops, on 50 workloads ----


def workloads():
    out = []
    for q in range(10):
        r = random.Random(100 + q)
        n = 24 + 7 * q
        out.append(("loop", [i % n for i in range(LEN)]))
        s = 0.6 + 0.1 * q
        w = [1 / (k + 1) ** s for k in range(400)]
        out.append(("skewed", r.choices(range(400), w, k=LEN)))
        t, size, base = [], 18 + 4 * q, 0
        while len(t) < LEN:
            t += [base + r.randrange(size) for _ in range(300)]
            base += 1000
        out.append(("shifting", t[:LEN]))
        t, new = [], 10**6
        hot = 8 + 2 * q
        while len(t) < LEN:
            t += [r.randrange(hot) for _ in range(60)]
            t += range(new, new + 25)
            new += 25
        out.append(("scans", t[:LEN]))
        steps, loads = M.multiply(16 + 2 * q)
        key = (lambda i, j, k: 0) if q % 2 else (lambda i, j, k: (i, k))
        out.append(("matrix", [l for s in sorted(steps, key=lambda s: key(*s))[: LEN // 3] for l in loads(*s)]))
    return out


def recency(t, n, use=True, newest=False):
    c, m = OrderedDict(), 0
    for x in t:
        if x in c:
            if use:
                c.move_to_end(x)
        else:
            m += 1
            if len(c) == n:
                c.popitem(last=newest)
            c[x] = 1
    return m


def rand(t, n, tries):
    r, at, where, last, m = random.Random(5), [], {}, {}, 0
    for i, x in enumerate(t):
        if x not in where:
            m += 1
            if len(at) < n:
                where[x] = len(at)
                at.append(x)
            else:
                p = min((r.randrange(n) for _ in range(tries)), key=lambda p: last[at[p]])
                del where[at[p]]
                at[p] = x
                where[x] = p
        last[x] = i
    return m


def clock(t, n):
    at, bit, where, hand, m = [], [], {}, 0, 0
    for x in t:
        if x in where:
            bit[where[x]] = 1
            continue
        m += 1
        if len(at) < n:
            where[x] = len(at)
            at.append(x)
            bit.append(0)
            continue
        while bit[hand]:
            bit[hand] = 0
            hand = (hand + 1) % n
        del where[at[hand]]
        at[hand] = x
        where[x] = hand
        hand = (hand + 1) % n
    return m


def lfu(t, n):
    c, m = {}, 0
    for i, x in enumerate(t):
        if x in c:
            c[x] = (c[x][0] + 1, i)
        else:
            m += 1
            if len(c) == n:
                del c[min(c, key=c.get)]
            c[x] = (1, i)
    return m


def two_part(t, n):  # new lines wait in a small part, and move to the main one when used again
    new, main, m = OrderedDict(), OrderedDict(), 0
    for x in t:
        if x in main:
            main.move_to_end(x)
        elif x in new:
            del new[x]
            main[x] = 1
            if len(main) > n * 3 // 4:
                y, _ = main.popitem(last=False)
                new[y] = 1
        else:
            m += 1
            if len(new) + len(main) == n:
                (new or main).popitem(last=False)
            new[x] = 1
    return m


def lru2(t, n):  # the line whose use before last is oldest
    c, m = {}, 0
    for i, x in enumerate(t):
        if x in c:
            c[x] = (c[x][1], i)
        else:
            m += 1
            if len(c) == n:
                del c[min(c, key=c.get)]
            c[x] = (-1, i)
    return m


def best(t, n):
    return round(M.misses(t, n, True) * len(t) / 100)


RULES = {
    "LRU": recency,
    "FIFO": lambda t, n: recency(t, n, False),
    "MRU": lambda t, n: recency(t, n, True, True),
    "random": lambda t, n: rand(t, n, 1),
    "2 random": lambda t, n: rand(t, n, 2),
    "clock": clock,
    "LFU": lfu,
    "two parts": two_part,
    "LRU-2": lru2,
    "best": best,
}


def one(job):
    name, n, w = job
    k, t = W[w]
    return name, n, w, RULES[name](t, n) / len(t)


W = workloads()


def head_to_head():
    with Pool(4) as p:
        got = p.map(one, [(k, SIZE, w) for k in RULES for w in range(len(W))], chunksize=20)
    miss, kinds = defaultdict(list), [k for k, _ in W]
    for k, _, w, v in got:
        miss[k].append(v)
    for k in RULES:
        assert all(a <= b + 1e-9 for a, b in zip(miss["best"], miss[k])), k
    keep(rules={"kinds": kinds, "miss": miss})
    names, m, kind = [k for k in RULES if k != "best"], {k: np.array(v) for k, v in miss.items()}, np.array(kinds)
    wins = lambda a, b: int((m[a] < m[b] - 0.0021).sum())  # closer than that is a tie
    order = sorted(names, key=lambda a: -sum(wins(a, b) - wins(b, a) for b in names))
    fill(
        "charts/head.html",
        {
            "order": order,
            "kinds": list(dict.fromkeys(kinds)),
            "of": kinds,
            "miss": {k: [round(float(v), 4) for v in m[k]] for k in order},
        },
    )
    axes = ("loop", "skewed", "scans", "matrix", "shifting")
    fill(
        "charts/radar.html",
        {
            k: [round(100 * float((1 - m[k])[kind == a].sum() / (1 - m["best"])[kind == a].sum()), 1) for a in axes]
            for k in names
        },
    )


# ---- a matrix multiply: three changes to it, and where it finds its numbers ----


def switches():
    steps, loads = M.multiply(16)
    order = {
        (0, 0): lambda i, j, k: 0,
        (0, 1): lambda i, j, k: (i, k),
        (1, 0): lambda i, j, k: (i // 4, j // 4, k // 4),
        (1, 1): lambda i, j, k: (i // 4, k // 4, j // 4, i, k, j),
    }
    rows = [
        [t, s, b, round(M.run(sorted(steps, key=lambda x: order[t, s](*x)), loads, 8, bool(b)), 1)]
        for t in (0, 1)
        for s in (0, 1)
        for b in (0, 1)
    ]
    keep(switches=sorted(rows, key=lambda r: -r[3]))


def found(key):
    steps, loads = M.multiply(16)
    l1, l2, n = OrderedDict(), OrderedDict(), defaultdict(int)
    for s in sorted(steps, key=key) if key else steps:
        for name, line in zip("ABC", loads(*s)):
            where = "L1" if line in l1 else "L2" if line in l2 else "memory"
            n[name + " " + where] += 1
            for c, size in ((l1, 8), (l2, 72)):
                c[line] = 1
                c.move_to_end(line)
                if len(c) > size:
                    c.popitem(last=False)
    return dict(n)


def flows():
    fill(
        "explore/flows.html",
        {
            "as written": found(None),
            "loops swapped": found(lambda s: (s[0], s[2], s[1])),
            "tiles of 4": found(lambda s: tuple(x // 4 for x in s) + (s[0], s[2], s[1])),
        },
    )


# ---- loading the next line early ----


def lru(t, n, ahead):
    c, m = OrderedDict(), 0

    def put(x):
        c[x] = 1
        c.move_to_end(x)
        if len(c) > n:
            c.popitem(last=False)

    for x in t:
        if x not in c:
            m += 1
        put(x)
        if ahead and x + 1 not in c:
            put(x + 1)
            c.move_to_end(x)
    return m


def pattern(k, r):
    L, big = 4000, 10**6
    if k == "walking an array":
        s = r.randrange(big)
        return [s + i // 4 for i in range(L)]
    if k == "adding two arrays":
        a, b = r.randrange(big), big * 2 + r.randrange(big)
        return [(a, b)[i % 2] + i // 8 for i in range(L)]
    if k == "every third line":
        s = r.randrange(big)
        return [s + 3 * i for i in range(L)]
    if k == "short runs":
        t = []
        while len(t) < L:
            s = r.randrange(big)
            t += [s + i for i in range(r.randint(2, 6))]
        return t
    if k == "a hash table":
        return [r.randrange(44) * 7 for _ in range(L)]
    if k == "searching a sorted list":
        t = []
        while len(t) < L:
            lo, hi, x = 0, 4096, r.randrange(4096)
            while hi - lo > 1:
                m = (lo + hi) // 2
                t.append(m // 4)
                lo, hi = (m, hi) if x >= m else (lo, m)
        return t
    if k == "a linked list":
        p = [i * 5 for i in range(200)]
        r.shuffle(p)
        q = p[:36]
        return [q[i % 36] if r.random() < 0.9 else p[r.randrange(200)] for i in range(L)]
    if k == "a few hot lines":
        h = [r.randrange(big) for _ in range(20)]
        return [r.choice(h) if r.random() < 0.93 else r.randrange(big) for _ in range(L)]


def ahead():
    rows = []
    for k in (
        "walking an array",
        "adding two arrays",
        "short runs",
        "searching a sorted list",
        "every third line",
        "a linked list",
        "a hash table",
        "a few hot lines",
    ):
        v = []
        for s in range(30):
            R = random.Random(s)
            t = [10**8 + R.randrange(10**7) if R.random() < 0.12 else x for x in pattern(k, R)[:700]]
            v.append(lru(t, 32, True) / lru(t, 32, False))
        rows.append([k, float(np.mean(v)), float(np.percentile(v, 5)), float(np.percentile(v, 95))])
    keep(ahead=rows)


# ---- 640 small programs, laid out so that ones that use memory alike sit together ----
N = 48


def make(kind, r):
    if kind == "loops":
        n = r.randint(4, 20)
        return [i % n for i in range(N)]
    if kind == "straight through":
        s = r.choice((1, 1, 2, 3))
        return [i * s // r_ for r_ in [r.choice((1, 2))] for i in range(N)]
    if kind == "back and forth":
        n = r.randint(6, 20)
        return [abs((i % (2 * n)) - n) for i in range(N)]
    if kind == "at random":
        n = r.randint(50, 200)
        return [r.randrange(n) for _ in range(N)]
    if kind == "a few favorites":
        h = r.sample(range(80), 5)
        return [r.choices(h, (8, 4, 2, 1, 1))[0] if r.random() < 0.88 else r.randrange(80) for _ in range(N)]
    if kind == "a moving window":
        w = r.randint(3, 8)
        v = r.uniform(0.3, 0.8)
        return [int(i * v) + r.randrange(w) for i in range(N)]
    if kind == "down a column":
        n = r.randint(6, 12)
        g = r.randint(7, 15)
        return [(i % n) * g + i // n for i in range(N)]
    if kind == "halving":
        t = []
        while len(t) < N:
            lo, hi, x = 0, 128, r.randrange(128)
            while hi - lo > 1:
                m = (lo + hi) // 2
                t.append(m)
                lo, hi = (m, hi) if x >= m else (lo, m)
        return t[:N]


KINDS = [
    "loops",
    "straight through",
    "back and forth",
    "down a column",
    "a moving window",
    "a few favorites",
    "halving",
    "at random",
]


def programs():
    rng, T, K = random.Random(8), [], []
    for k, kind in enumerate(KINDS):
        for _ in range(80):
            t = make(kind, rng)
            stray = rng.uniform(0, 0.12)
            top = max(t) + 1
            T.append([rng.randrange(top) if rng.random() < stray else x for x in t])
            K.append(k)
    return T, K


def features(t):
    stack, reuse = [], [0] * 8
    jump = [0] * 9
    for i, x in enumerate(t):
        if x in stack:
            d = stack[::-1].index(x)
            reuse[min(6, int(math.log2(d + 1) * 1.4))] += 1
            stack.remove(x)
        else:
            reuse[7] += 1
        stack.append(x)
        if i:
            d = x - t[i - 1]
            jump[
                0
                if d == 0
                else (
                    1
                    if d == 1
                    else 2
                    if d == -1
                    else 3
                    if 0 < d < 5
                    else 4
                    if -5 < d < 0
                    else 5
                    if 0 < d < 20
                    else 6
                    if -20 < d < 0
                    else 7
                    if d > 0
                    else 8
                )
            ] += 1
    return [math.sqrt(v / N) for v in reuse + jump]


def cloud():
    """t-SNE, on how often each program comes back to a line and how far it jumps"""
    T, K = programs()
    X = np.array([features(t) for t in T])
    n = len(X)
    D = ((X[:, None] - X[None]) ** 2).sum(-1)
    P = np.zeros((n, n))
    for i in range(n):
        lo, hi, d = 1e-3, 1e5, np.delete(D[i], i)
        for _ in range(50):
            b = math.sqrt(lo * hi)
            p = np.exp(-(d - d.min()) * b)
            p /= p.sum()
            h = -(p * np.log(p + 1e-12)).sum()
            lo, hi = (b, hi) if h > math.log(35) else (lo, b)
        P[i] = np.insert(p, i, 0)
    P = (P + P.T) / (2 * n)
    g = np.random.default_rng(1)
    Y = g.normal(size=(n, 2)) * 1e-2
    V = np.zeros_like(Y)
    for it in range(600):
        q = 1 / (1 + ((Y[:, None] - Y[None]) ** 2).sum(-1))
        np.fill_diagonal(q, 0)
        W = ((4 if it < 120 else 1) * P - q / q.sum()) * q
        G = 4 * (np.diag(W.sum(1)) - W) @ Y
        V = (0.5 if it < 120 else 0.8) * V - 150 * G
        Y += V
        Y -= Y.mean(0)
    Y = (Y - Y.min(0)) / (Y.max(0) - Y.min(0))
    letters = "0123456789abcdefghijklmnopqrstuvwxyz"

    def squash(t):
        lo, hi = min(t), max(t)
        return "".join(letters[round(35 * (x - lo) / max(1, hi - lo))] for x in t)

    fill(
        "explore/cloud.html",
        {
            "kinds": KINDS,
            "points": [[round(float(a), 3), round(float(b), 3), k, squash(t)] for (a, b), k, t in zip(Y, K, T)],
        },
    )


# ---- what goes along with missing, and what dropping the newest line changes, over the same programs ----


def share(t, n, newest=False):
    c, m = OrderedDict(), 0
    for x in t:
        if x not in c:
            m += 1
            if len(c) == n:
                c.popitem(last=newest)
            c[x] = 1
        c.move_to_end(x)
    return m / len(t)


def rank(v):
    v = np.array(v, float)
    u, i, c = np.unique(v, return_inverse=True, return_counts=True)
    e = np.cumsum(c)
    return (e - (c - 1) / 2)[i]


cor = lambda a, b: float(np.corrcoef(rank(a), rank(b))[0, 1])


def back(t):
    last, g = {}, []
    for i, x in enumerate(t):
        if x in last:
            g.append(len(set(t[last[x] + 1 : i])))
        last[x] = i
    return np.mean(g) if g else 48


TRAITS = {
    "gap between uses": back,
    "places used": lambda t: len(set(t)),
    "size of a jump": lambda t: np.mean(np.abs(np.diff(t))),
    "reach, first to last": lambda t: max(t) - min(t),
    "longest run": lambda t: max(map(len, "".join("1" if d == 1 else " " for d in np.diff(t)).split() or [""])),
    "steps forward": lambda t: np.mean(np.diff(t) > 0),
    "changes of direction": lambda t: np.mean(np.diff(np.sign(np.diff(t))) != 0),
    "favorite place's share": lambda t: max(t.count(x) for x in set(t)) / 48,
}


def traits():
    tr, K = programs()
    of = np.array(K)
    missed = {n: [share(t, n) for t in tr] for n in (4, 8)}
    goes = [[k, *(cor([f(t) for t in tr], missed[n]) for n in (4, 8))] for k, f in TRAITS.items()]

    def change(i, n):
        d = 100 * np.array([share(t, n) - share(t, n, True) for t, o in zip(tr, of) if o == i])
        return [float(d.mean()), float(np.percentile(d, 10)), float(np.percentile(d, 90))]

    keep(goes=goes, newest=[[k, change(i, 4), change(i, 8)] for i, k in enumerate(KINDS)])


# ---- how a line changes state in a core's cache ----


def mesi():
    r = random.Random(4)
    st = defaultdict(lambda: ["I"] * 4)
    n = defaultdict(int)

    def go(l, k, s):
        if st[l][k] != s:
            n[st[l][k] + s] += 1
            st[l][k] = s

    lines = [OrderedDict() for _ in range(4)]
    for i in range(80000):
        k = i % 4
        u = r.random()
        if u < 0.7:
            l, w = ("own", k, r.randrange(40)), r.random() < 0.3
        elif u < 0.93:
            l, w = ("read", r.randrange(12)), r.random() < 0.01
        else:
            l, w = ("both", r.randrange(6)), r.random() < 0.5
        s = st[l]
        if w:
            for j in range(4):
                if j != k:
                    go(l, j, "I")
            go(l, k, "M")
        elif s[k] == "I":
            others = [j for j in range(4) if j != k and s[j] != "I"]
            for j in others:
                go(l, j, "S")
            go(l, k, "S" if others else "E")
        c = lines[k]
        c[l] = 1
        c.move_to_end(l)
        if len(c) > 32:
            go(c.popitem(last=False)[0], k, "I")
        assert sorted(s).count("M") + s.count("E") <= 1 and not (("M" in s or "E" in s) and "S" in s)
    keep(mesi=dict(n))


if __name__ == "__main__":
    for f in (head_to_head, switches, flows, ahead, cloud, traits, mesi):
        f()
