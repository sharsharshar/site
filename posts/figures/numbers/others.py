"""The numbers in the charts about bits, adders, sorting and hashing: python3 others.py. Needs numpy."""

import math, random, struct
from collections import defaultdict
import numpy as np
from keep import keep
import misses as M

# ---- how far off a number ends up when one of its bits flips ----


def pack(kind, x):
    if kind == "float32":
        return struct.unpack(">I", struct.pack(">f", x))[0], 32
    if kind == "bfloat16":
        return struct.unpack(">I", struct.pack(">f", x))[0] >> 16, 16
    if kind == "float16":
        return struct.unpack(">H", struct.pack(">e", x))[0], 16
    if kind == "int8":
        return max(-127, min(127, round(x / 3 * 127))) & 255, 8


def unpack(kind, b):
    if kind == "float32":
        return struct.unpack(">f", struct.pack(">I", b))[0]
    if kind == "bfloat16":
        return struct.unpack(">f", struct.pack(">I", b << 16))[0]
    if kind == "float16":
        return struct.unpack(">e", struct.pack(">H", b))[0]
    return ((b ^ 128) - 128) * 3 / 127


def flips():
    rng = random.Random(4)
    xs = [rng.gauss(0, 1) for _ in range(4000)]
    out = {}
    for kind in ("float32", "bfloat16", "float16", "int8"):
        bands = [0] * 4
        total = 0
        for x in xs:
            b, n = pack(kind, x)
            v = unpack(kind, b)
            for i in range(n):
                w = unpack(kind, b ^ 1 << i)
                e = abs(w - v)
                total += 1
                bands[3 if not e < 3 else 2 if e >= 0.1 else 1 if e >= 0.001 else 0] += 1
        out[kind] = [round(100 * b / total, 1) for b in bands]
    keep(flips=out)


# ---- two adders: how many levels and cells ----


def ripple(n):
    return [[(i, i - 1)] for i in range(1, n)]


def kogge(n):
    return [[(i, i - 2**d) for i in range(2**d, n)] for d in range(int(math.log2(n)))]


def check(net, n):
    rng = random.Random(1)
    for _ in range(200):
        a, b = rng.getrandbits(n), rng.getrandbits(n)
        g = [(a >> i & b >> i) & 1 for i in range(n)]
        p = [((a ^ b) >> i) & 1 for i in range(n)]
        lo = list(range(n))
        G, P = g[:], p[:]
        for level in net:
            G2, P2, lo2 = G[:], P[:], lo[:]
            for hi, l in level:
                assert lo[hi] == l + 1, (hi, l, lo[hi])
                G2[hi] = G[hi] | P[hi] & G[l]
                P2[hi] = P[hi] & P[l]
                lo2[hi] = lo[l]
            G, P, lo = G2, P2, lo2
        assert all(x == 0 for x in lo)
        s = sum((p[i] ^ (G[i - 1] if i else 0)) << i for i in range(n)) | G[n - 1] << n
        assert s == a + b


def adders():
    nets = {"ripple": ripple(64), "Kogge-Stone": kogge(64)}
    for net in nets.values():
        check(net, 64)
    keep(adders={k: {"levels": len(net), "cells": sum(map(len, net))} for k, net in nets.items()})


# ---- wires that change with every number sent, in plain binary and in Gray code ----


def changes(v):
    return sum(bin(a ^ b).count("1") for a, b in zip(v, v[1:])) / (len(v) - 1)


def gray():
    r = random.Random(1)
    N = 20000
    walk = [128]
    for _ in range(N):
        walk.append(min(255, max(0, walk[-1] + r.choice((-2, -1, 0, 1, 2)))))
    text = (M.__doc__ + open(M.__file__).read()).encode()
    S = {
        "counting up": [i % 256 for i in range(N)],
        "a slow wave": [round(127.5 + 127.5 * math.sin(i / 200)) for i in range(N)],
        "a wandering sensor": walk,
        "counting in fours": [4 * i % 256 for i in range(N)],
        "text": list(text),
        "random bytes": [r.randrange(256) for _ in range(N)],
        "0 and 255 in turn": [255 * (i % 2) for i in range(N)],
    }
    keep(gray=[[k, round(changes(v), 2), round(changes([x ^ x >> 1 for x in v]), 2)] for k, v in S.items()])


# ---- comparisons made by four sorts on six kinds of list ----


def insertion(a):
    a, n = a[:], 0
    for i in range(1, len(a)):
        j = i
        while j:
            n += 1
            if a[j - 1] <= a[j]:
                break
            a[j - 1], a[j] = a[j], a[j - 1]
            j -= 1
    return a, n


def merge(a):
    if len(a) < 2:
        return a, 0
    (l, x), (r, y) = merge(a[: len(a) // 2]), merge(a[len(a) // 2 :])
    o, n, i, j = [], x + y, 0, 0
    while i < len(l) and j < len(r):
        n += 1
        if l[i] <= r[j]:
            o.append(l[i])
            i += 1
        else:
            o.append(r[j])
            j += 1
    return o + l[i:] + r[j:], n


def quick(a):  # splits on the first number
    if len(a) < 2:
        return a, 0
    p, l, r = a[0], [x for x in a[1:] if x < a[0]], [x for x in a[1:] if x >= a[0]]
    (l, x), (r, y) = quick(l), quick(r)
    return l + [p] + r, x + y + len(a) - 1


def heap(a):
    a, n = a[:], 0

    def down(i, m):
        nonlocal n
        while 2 * i + 1 < m:
            c = 2 * i + 1
            if c + 1 < m:
                n += 1
                c += a[c + 1] > a[c]
            n += 1
            if a[i] >= a[c]:
                return
            a[i], a[c] = a[c], a[i]
            i = c

    for i in range(len(a) // 2 - 1, -1, -1):
        down(i, len(a))
    for m in range(len(a) - 1, 0, -1):
        a[0], a[m] = a[m], a[0]
        down(0, m)
    return a, n


def near(r):
    a = list(range(64))
    [a.__setitem__(slice(i, i + 2), a[i : i + 2][::-1]) for i in r.sample(range(0, 63, 2), 6)]
    return a


LISTS = {
    "shuffled": lambda r: r.sample(range(64), 64),
    "in order": lambda r: list(range(64)),
    "nearly in order": near,
    "backwards": lambda r: list(range(64))[::-1],
    "few values": lambda r: [r.randrange(4) for _ in range(64)],
    "two sorted halves": lambda r: (lambda a: sorted(a[:32]) + sorted(a[32:]))(r.sample(range(64), 64)),
}


def sorts():
    n = {}
    for name, f in (("insertion", insertion), ("merge", merge), ("quicksort", quick), ("heapsort", heap)):
        n[name] = []
        for g in LISTS.values():
            c = []
            for s in range(40):
                a = g(random.Random(s))
                o, k = f(a)
                assert o == sorted(a)
                c.append(k)
            n[name].append(float(np.mean(c)))
    low = np.min(list(n.values()), 0)
    keep(sorts={"axes": list(LISTS), "score": {k: (100 * low / np.array(v)).tolist() for k, v in n.items()}})


# ---- keys that land in the same slot, over what luck would give ----


def slots():
    r = random.Random(2)
    words = "the of and to in is was he for it with as his on be at by had not are but from or have an they which one you were all her she there would their we him been has when who will no more if out so up said what its about than into them can only other time new some could these two may first then do any like my now over such our man me even most made after also did many off before must well back through years where much your way down should because long each just state people those too mr how little good world make very year still see own work men day get here old between both life being under three never know same last another while us".split()[
        :120
    ]
    primes = lambda n: [k for k in range(2, 2000) if all(k % q for q in range(2, int(k**0.5) + 1))][:n]
    sets = {
        "one after another": list(range(1000, 1120)),
        "every third": list(range(0, 360, 3)),
        "primes": primes(120),
        "words, as sums of letters": [sum(w.encode()) for w in words],
        "random": r.sample(range(10**6), 120),
        "squares": [k * k for k in range(120)],
        "every fourth": list(range(0, 480, 4)),
        "pointers": [0x1000 + 16 * k for k in range(120)],
    }

    def pairs(slots):
        c = defaultdict(int)
        [c.__setitem__(s, c[s] + 1) for s in slots]
        return sum(v * (v - 1) / 2 for v in c.values()), sum(v == 1 for v in c.values())

    low8, mul = (lambda k: k % 256), (lambda k: (k * 2654435769 % 2**32) >> 24)
    luck = 120 * 119 / 2 / 256
    keep(
        slots=[
            [
                k,
                pairs(map(low8, v))[0] / luck,
                pairs(map(mul, v))[0] / luck,
                pairs(map(low8, v))[1],
                pairs(map(mul, v))[1],
            ]
            for k, v in sets.items()
        ]
    )


if __name__ == "__main__":
    for f in (flips, adders, gray, sorts, slots):
        f()
