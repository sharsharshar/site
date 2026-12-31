"""Seven ways to read handwritten digits, three changes to a small network, and a map of 640 digits. Needs numpy, scipy and scikit-learn.

The digits come with scikit-learn: 1,797 of them, 8 by 8, from 13 people.
"""

import itertools
import warnings

import numpy as np
from keep import fill, keep
from scipy.ndimage import gaussian_filter, rotate, shift
from sklearn.datasets import load_digits
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.manifold import TSNE
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier, NearestCentroid
from sklearn.neural_network import MLPClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

D = load_digits()
r = np.random.default_rng(1)
SPOIL = {
    "clean": lambda p: p,
    "faint": lambda p: p * 0.5,
    "blurred": lambda p: gaussian_filter(p, 0.8),
    "speckled": lambda p: np.clip(p + r.normal(0, 4, p.shape), 0, 16),
    "turned": lambda p: np.clip(rotate(p, r.choice((-25, 25)), reshape=False, order=1), 0, 16),
    "moved": lambda p: shift(p, (0, r.choice((-1, 1))), order=0),
}
WAYS = {
    "nearest one": KNeighborsClassifier(1),
    "curved lines": SVC(gamma=0.001),
    "straight lines": LogisticRegression(max_iter=5000, C=0.01),
    "200 trees": RandomForestClassifier(200, random_state=1),
    "one tree": DecisionTreeClassifier(random_state=1),
    "average digit": NearestCentroid(),
    "naive Bayes": GaussianNB(var_smoothing=1e-2),
}



def network(moved, wide, five, x, y, tx, ty):
    """Percent of the test digits read wrong, over eight starts"""
    if moved:  # four more copies, each a pixel to one side
        p = x.reshape(-1, 8, 8)
        x = np.concatenate([x, *(np.array([shift(q, by, order=0) for q in p]).reshape(-1, 64) for by in ((0, 1), (0, -1), (1, 0), (-1, 0)))])
        y = np.tile(y, 5)
    wrong = []
    for start in range(8):
        nets = [MLPClassifier((64 if wide else 8,), max_iter=60, random_state=10 * start + k).fit(x / 16, y) for k in range(5 if five else 1)]
        wrong.append(np.mean(sum(n.predict_proba(tx / 16) for n in nets).argmax(1) != ty))
    return round(100 * float(np.mean(wrong)), 1)


if __name__ == "__main__":
    x, y = D.data, D.target
    half = len(x) // 2  # learn from the first half, and test on the rest
    test = {k: np.array([f(p.reshape(8, 8)).ravel() for p in x[half:]]) for k, f in SPOIL.items()}
    right = {}
    for name, way in WAYS.items():
        way.fit(x[:half], y[:half])
        hit = {k: way.predict(t) == y[half:] for k, t in test.items()}
        right[name] = [round(100 * float(hit[k][y[half:] == d].mean()), 1) for d in range(10) for k in SPOIL]
        print(f"{name:15}", {k: round(100 * h.mean()) for k, h in hit.items()})
    warnings.filterwarnings("ignore")  # it stops before it has settled, on purpose
    nets = [[*on, network(*on, x[:half], y[:half], test["moved"], y[half:])] for on in itertools.product((0, 1), repeat=3)]
    print(nets)
    keep(nets=sorted(nets, key=lambda v: -v[3]), digits={"kinds": list(SPOIL), "right": right})

    some = np.concatenate([r.choice(np.flatnonzero(y == d), 64, replace=False) for d in range(10)])
    at = TSNE(perplexity=30, random_state=3, init="pca").fit_transform(x[some])
    at = (at - at.min(0)) / np.ptp(at, 0)
    names = ["zeros", "ones", "twos", "threes", "fours", "fives", "sixes", "sevens", "eights", "nines"]
    shades = lambda p: "".join("0123456789abcdefg"[int(v)] for v in p)  # 0 is paper, g is ink
    fill("explore/cloud.html", {"kinds": names, "points": [[round(float(a), 3), round(float(b), 3), int(y[i]), shades(x[i])] for (a, b), i in zip(at, some)]})
    near = np.array([y[some][np.argsort(((at - p) ** 2).sum(1))[1]] for p in at])
    print("nearest dot is the same digit:", round(100 * float((near == y[some]).mean())), "%")
