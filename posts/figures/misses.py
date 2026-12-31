"""Works out the miss rates in the guide's second results table: python3 misses.py. Needs only Python.

Runs a matrix multiply's loads through a small cache and prints the list to paste into the post.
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


def multiply(n):
    return ([(i, j, k) for i in range(n) for j in range(n) for k in range(n)],
            lambda i, j, k: [matrix("A", i, k, n), matrix("B", k, j, n), matrix("C", i, j, n)])


def run(steps, loads, size, best=False):
    return misses([line for step in steps for line in loads(*step)], size, best)


if __name__ == "__main__":
    steps, loads = multiply(16)
    print("loads that miss")
    for best, words in ((False, "dropping the line unused the longest"), (True, "dropping the best one, knowing what comes next")):
        print(words + ":")
        for name, key in (("three loops", lambda i, j, k: 0), ("swapped", lambda i, j, k: (i, k)),
                          ("tiles of 8", lambda i, j, k: (i // 8, k // 8, j // 8, i, k)), ("**tiles of 4**", lambda i, j, k: (i // 4, k // 4, j // 4, i, k))):
            print(f"  {name} {run(sorted(steps, key=lambda s: key(*s)), loads, 16, best):.1f}%")
