"""Works out the miss rates in the guide's results tables: python3 misses.py. Needs only Python.

Runs each kernel's loads through a small cache and prints the lists to paste into the post.
cache.html, the simulator in figures-moving, does the same thing in the page.
"""
from collections import OrderedDict

LINE = 4  # numbers in a line


def misses(loads, size, best=False):
    """The share of `loads`, a list of line names, that are not in a cache of `size` lines"""
    held, missed, after, later = OrderedDict(), 0, [0] * len(loads), {}
    if best:  # when each line is wanted next
        for t in range(len(loads) - 1, -1, -1):
            after[t], later[loads[t]] = later.get(loads[t], len(loads)), t
    for t, line in enumerate(loads):
        if line not in held:
            missed += 1
            if len(held) == size:
                held.pop(max(held, key=held.get)) if best else held.popitem(last=False)
        held[line] = after[t]
        held.move_to_end(line)
    return 100 * missed / len(loads)


def matrix(name, r, c, wide):
    return name, (r * wide + c) // LINE


def vector(name, i):
    return name, i // LINE


def multiply(n):
    return ([(i, j, k) for i in range(n) for j in range(n) for k in range(n)],
            lambda i, j, k: [matrix("A", i, k, n), matrix("B", k, j, n), matrix("C", i, j, n)])


def kernels(n=48, m=512, s=256, t=4):
    """name: (steps, the loads of a step, the order of the steps once tiled)"""
    def lu(k, i, j):
        return [matrix("A", i, k, n), matrix("A", k, j, n)] + ([matrix("A", i, j, n)] if j > k else [])

    steps, loads = multiply(n)
    return {
        "matrix multiply": (steps, loads, lambda i, j, k: (i // t, k // t, j // t, i, k, j)),
        "A times its transpose": ([(i, j, k) for i, j, k in steps if j <= i],
                                  lambda i, j, k: [matrix("A", i, k, n), matrix("A", j, k, n), matrix("C", i, j, n)],
                                  lambda i, j, k: (i // t, j // t, k // t)),
        "LU": ([(k, i, j) for k in range(n) for i in range(k + 1, n) for j in range(k, n)], lu,
               lambda k, i, j: (k // t, i // t, j // t)),
        "transpose": ([(i, j) for i in range(n) for j in range(n)],
                      lambda i, j: [matrix("A", i, j, n), matrix("B", j, i, n)], lambda i, j: (i // t, j // t)),
        "n-body": ([(i, j) for i in range(m) for j in range(m) if i != j],
                   lambda i, j: [vector("x", i), vector("x", j), vector("f", i)], lambda i, j: (j // 64,)),
        "stencil over time": ([(a, i) for a in range(48) for i in range(1, m - 1)],
                              lambda a, i: [vector(a % 2, i - 1), vector(a % 2, i), vector(a % 2, i + 1), vector(1 - a % 2, i)],
                              lambda a, i: (a // 12, (i + a) // 12)),
        "edit distance": ([(i, j) for i in range(1, s) for j in range(1, s)],
                          lambda i, j: [matrix("D", i - 1, j - 1, s), matrix("D", i - 1, j, s), matrix("D", i, j - 1, s), matrix("D", i, j, s)],
                          lambda i, j: (i // 8, j // 16)),
        "matrix times vector": ([(i, j) for i in range(48) for j in range(m)],
                                lambda i, j: [matrix("A", i, j, m), vector("x", j), vector("y", i)], lambda i, j: (j // 64,)),
        "dot product": ([(i,) for i in range(4096)], lambda i: [vector("x", i), vector("y", i)], lambda i: (i // 64,)),
    }


def run(steps, loads, size, best=False):
    return misses([line for step in steps for line in loads(*step)], size, best)


if __name__ == "__main__":
    rows = [(name, run(steps, loads, 32), run(sorted(steps, key=lambda s: tiled(*s)), loads, 32))
            for name, (steps, loads, tiled) in kernels().items()]
    print("loads that miss: plain, tiled")
    for name, plain, tiled in sorted(rows, key=lambda r: r[2] - r[1]):
        print(f"{name} {plain:.1f}% {tiled:.1f}%")

    steps, loads = multiply(16)
    print("\nloads that miss")
    for best, words in ((False, "dropping the line unused the longest"), (True, "dropping the best one, knowing what comes next")):
        print(words + ":")
        for name, key in (("three loops", lambda i, j, k: 0), ("swapped", lambda i, j, k: (i, k)),
                          ("tiles of 8", lambda i, j, k: (i // 8, k // 8, j // 8, i, k)), ("**tiles of 4**", lambda i, j, k: (i // 4, k // 4, j // 4, i, k))):
            print(f"  {name} {run(sorted(steps, key=lambda s: key(*s)), loads, 16, best):.1f}%")
