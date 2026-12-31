"""How much of a room a robot has to search to find its way across: prints the list for the results table. Needs only Python.

A plain search spreads out evenly from where it starts (Dijkstra's algorithm). An aimed one tries places nearer the goal
first (A*). Both find a shortest way.
"""

import heapq
import random

W, H = 61, 41


def rooms():
    r = random.Random(4)
    empty = lambda: [[False] * W for _ in range(H)]
    out = {k: empty() for k in ("empty room", "a few boxes", "one wall", "four rooms", "warehouse shelves", "cluttered floor", "dead end", "maze", "winding corridor")}
    for _ in range(14):
        x, y = r.randrange(6, W - 9), r.randrange(2, H - 6)
        for i in range(4):
            for j in range(4):
                out["a few boxes"][y + j][x + i] = True
    for y in range(6, H):
        out["one wall"][y][30] = True
    for x in range(W):
        out["four rooms"][20][x] = x not in (12, 13, 47, 48)
    for y in range(H):
        out["four rooms"][y][30] = y not in (9, 10, 31, 32)
    for x in range(6, W - 5):
        for y in range(4, H - 3):
            out["warehouse shelves"][y][x] = x % 4 < 2 and y % 12 not in (0, 1)
    for y in range(H):
        for x in range(W):
            out["cluttered floor"][y][x] = r.random() < 0.28
    for x in range(12, 46):
        out["dead end"][6][x] = out["dead end"][34][x] = True
    for y in range(6, 35):
        out["dead end"][y][45] = True
    m = [[True] * W for _ in range(H)]  # cut out a maze, one step of two at a time
    m[1][1], path = False, [(1, 1)]
    while path:
        x, y = path[-1]
        ways = [(a, b) for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2)) if 0 < x + a < W and 0 < y + b < H and m[y + b][x + a]]
        if ways:
            a, b = r.choice(ways)
            m[y + b // 2][x + a // 2] = m[y + b][x + a] = False
            path.append((x + a, y + b))
        else:
            path.pop()
    out["maze"] = m
    for k, x in enumerate(range(4, W - 1, 4)):
        for y in range(H):
            out["winding corridor"][y][x] = y != (0 if k % 2 else H - 1)
    return out


def search(room, start, goal, aimed):
    """The share of the free floor it looks at, and how long the way is"""
    guess = lambda x, y: abs(x - goal[0]) + abs(y - goal[1]) if aimed else 0
    line, best, seen = [(guess(*start), 0, start)], {start: 0}, set()
    while line:
        _, minus, at = heapq.heappop(line)
        if at in seen:
            continue
        seen.add(at)
        if at == goal:
            return 100 * len(seen) / sum(not c for row in room for c in row), -minus
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x, y = at[0] + a, at[1] + b
            far = -minus + 1
            if 0 <= x < W and 0 <= y < H and not room[y][x] and far < best.get((x, y), 1e9):
                best[x, y] = far
                heapq.heappush(line, (far + guess(x, y), -far, (x, y)))
    raise ValueError("no way through")


if __name__ == "__main__":
    rows = []
    for name, room in rooms().items():
        start, goal = ((1, 1), (W - 2, H - 2)) if name == "maze" else ((2, 20), (W - 3, 22))
        if name == "winding corridor":
            start, goal = (1, 0), (W - 1, 20)
        for x, y in (start, goal):
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    if name == "cluttered floor":
                        room[y + j][x + i] = False
        (a, far), (b, same) = (search(room, start, goal, k) for k in (False, True))
        assert far == same, name
        rows.append((name, a, b))
    for name, a, b in sorted(rows, key=lambda v: v[2] / v[1]):
        print(f"{name} {a:.0f}% {b:.0f}%")
