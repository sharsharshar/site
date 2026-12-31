"""How many random logic puzzles have an answer, by how many rules they have. Needs python-sat.

A puzzle has n unknowns, each true or false. Every rule names three of them and what one should be, and is
met if at least one of the three is right. (This is random 3-SAT.)
"""

import random

from keep import keep
from pysat.solvers import Minisat22

SIZES = (10, 15, 20, 30, 40, 60, 80, 110, 150)
RULES = [round(2.5 + 0.075 * k, 3) for k in range(50)]  # rules for every unknown
TRIES = 200


def solvable(n, m, r):
    rules = [[v * r.choice((1, -1)) for v in r.sample(range(1, n + 1), 3)] for _ in range(m)]
    with Minisat22(bootstrap_with=rules) as s:
        return s.solve()


if __name__ == "__main__":
    r = random.Random(1)
    share = {n: [sum(solvable(n, round(n * a), r) for _ in range(TRIES)) / TRIES for a in RULES] for n in SIZES}
    for n, v in share.items():
        print(n, [round(x, 2) for x in v[::5]])
    keep(logic={"rules": RULES, "share": share})
