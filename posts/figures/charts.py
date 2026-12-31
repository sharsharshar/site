"""Draws the still charts of the guide: python3 charts.py, or python3 charts.py heat bands (needs matplotlib).

The numbers are in charts.json. The scripts in numbers/ work them out.
"""

import json, math, sys
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle
from moving import HERE
from stills import BLUE, BLUES, GREY, INK, RED, save  # and with them the look of a paper

D = json.loads((HERE / "charts.json").read_text())
LIGHT_BLUE, LIGHT_RED = "#7f90ea", "#d9806b"  # marks
PALE_BLUE, PALE_RED = "#e9ecfc", "#fbece8"  # behind them
DARK_RED, DULL = "#b04a30", "#c5c8ce"  # words, and marks that are not the point
BLUERED = LinearSegmentedColormap.from_list("bluered", ["#d9806b", "#f3cabf", "#fdfdfd", "#cdd4f8", "#7f90ea"])
DEEPER = LinearSegmentedColormap.from_list(
    "deeper", ["#c2523a", "#df917e", "#f5d2c8", "#fdfdfd", "#d3d9f9", "#8f9eee", "#4a5edb"]
)

# the nine eviction rules, on 50 workloads
MISS = {k: np.array(v) for k, v in D["rules"]["miss"].items()}
KIND = D["rules"]["kinds"]
RULES = [k for k in MISS if k != "best"]
SHARE = {k: (1 - MISS[k]) / (1 - MISS["best"]) for k in RULES}  # of the hits that were possible

# ---- shared pieces ----


def bare(ax, keep=("bottom",)):
    for s in ax.spines:
        ax.spines[s].set_visible(s in keep)
    ax.tick_params(
        top=False, right=False, left="left" in keep, bottom="bottom" in keep, which="both", direction="out", length=3
    )


def rows(fig, box, names, xlim):
    """A plot with a name for each row"""
    ax = fig.add_axes(box, xlim=xlim, ylim=(len(names) - 0.4, -0.6))
    bare(ax)
    ax.set_yticks([])
    for i, n in enumerate(names):
        ax.text(-0.02, i, n, ha="right", va="center", transform=ax.get_yaxis_transform())
    return ax


def title(ax, s, y=1.03, x=0):
    ax.text(x, y, s, transform=ax.transAxes, va="bottom", fontsize=10.5)


def note(ax, i, s, c):
    ax.text(1.03, i, s, transform=ax.get_yaxis_transform(), va="center", color=c, fontsize=10)


# ---- diagrams ----


def flow():
    fig = plt.figure(figsize=(6.6, 2.95))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 660), ylim=(0, 295))
    ax.axis("off")

    def text(x, y, s, size=11, c=INK, **k):
        ax.text(x, y, s, **{"ha": "center", "va": "center", "fontsize": size, "color": c, **k})

    def box(x, y, name, does, c=INK, w=104):
        ax.add_patch(
            FancyBboxPatch(
                (x - w / 2, y - 21),
                w,
                42,
                boxstyle="round,pad=0,rounding_size=4",
                fc="white",
                ec=c,
                lw=1.4 if c == BLUE else 0.9,
            )
        )
        text(x, y + 7.5, name, c=c)
        text(x, y - 8.5, does, 9, GREY)

    def ask(x, y, s):
        ax.add_patch(Polygon([(x - 50, y), (x, y + 28), (x + 50, y), (x, y - 28)], fc="white", ec=INK, lw=0.9))
        text(x, y, s, 9.5, linespacing=1.1)

    def go(*p, dashed=False, c=INK):
        st = (0, (4, 3)) if dashed else "-"
        if len(p) > 2:
            ax.plot(*zip(*p[:-1]), color=c, lw=0.9, ls=st, solid_capstyle="butt")
        ax.annotate(
            "",
            p[-1],
            p[-2],
            arrowprops={
                "arrowstyle": "-|>,head_width=0.16,head_length=0.36",
                "color": c,
                "lw": 0.9,
                "shrinkA": 0,
                "shrinkB": 0,
                "ls": st,
            },
        )

    def files(x, y, name, size):
        for d in (6, 3, 0):
            ax.add_patch(
                Polygon(
                    [
                        (x + d, y + d),
                        (x + d, y + 26 + d),
                        (x + 13 + d, y + 26 + d),
                        (x + 20 + d, y + 19 + d),
                        (x + 20 + d, y + d),
                    ],
                    fc="#f3f4f6",
                    ec=INK,
                    lw=0.7,
                )
            )
        text(x + 33, y + 21, name, 10, ha="left")
        text(x + 33, y + 8, size, 9, GREY, ha="left")

    T, B = 172, 52
    box(62, T, "Write", "Verilog")
    box(212, T, "Simulate", "run the tests")
    ask(362, T, "tests\npass?")
    box(520, T, "Synthesize", "code to gates", BLUE)
    box(520, B, "Place, route", "gates to a layout", w=110)
    ask(362, B, "fast\nenough?")
    box(212, B, "Check", "the drawing rules")
    box(62, B, "Send off", "to be made")
    go((114, T), (160, T))
    go((264, T), (312, T))
    go((412, T), (468, T))
    text(438, T + 9, "yes", 9.5, GREY)
    go((520, T - 21), (520, B + 21))
    go((465, B), (412, B))
    go((312, B), (264, B))
    text(289, B + 9, "yes", 9.5, GREY)
    go((160, B), (114, B))
    go((362, T + 28), (362, 246), (62, 246), (62, T + 21), dashed=True)
    text(212, 256, "no: fix the code", 9.5, GREY)
    go((362, B + 28), (362, 112), (490, 112), (490, T - 21), dashed=True, c=BLUE)
    text(368, 101, "no: ask for faster gates", 9.5, BLUE, ha="left")
    files(500, 226, "Cell library", "about $500$ gates")
    go((512, 224), (512, T + 21))
    save("still/flow.svg")


def machine():
    n = D["mesi"]
    fig = plt.figure(figsize=(5.6, 3.55))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 560), ylim=(0, 355))
    ax.axis("off")
    at = {"I": (92, 268), "E": (468, 268), "S": (92, 72), "M": (468, 72)}
    name = {"I": "not here", "E": "only copy", "S": "shared", "M": "changed"}
    R = 38
    for k, (x, y) in at.items():
        ax.add_patch(Circle((x, y), R, fc=PALE_BLUE if k != "I" else "#f3f4f6", ec="none", zorder=4))
        ax.text(x, y + 6, k, ha="center", va="center", fontsize=15, zorder=5)
        ax.text(x, y - 13, name[k], ha="center", va="center", fontsize=8.5, color=GREY, zorder=5)

    def go(k, off, t, dx=0, dy=0, ha="center"):
        a, b = np.array(at[k[0]], float), np.array(at[k[1]], float)
        u = (b - a) / np.hypot(*(b - a))
        p = np.array([-u[1], u[0]])
        v = n[k]
        w = 0.8 + 6 * v / max(n.values())
        c = BLUE if k == "EM" else LIGHT_RED if k[1] == "I" else "#9aa0a9"
        s, e = a + u * math.sqrt(R * R - off * off) + p * off, b - u * (math.sqrt(R * R - off * off) + 2) + p * off
        h = 6 + 1.6 * w
        ax.plot(*zip(s, e - u * h * 0.9), color=c, lw=w, solid_capstyle="butt", zorder=2)
        ax.add_patch(plt.Polygon([e, e - u * h + p * h * 0.55, e - u * h - p * h * 0.55], fc=c, ec="none", zorder=3))
        m = s + (e - s) * t
        ax.text(
            m[0] + dx,
            m[1] + dy,
            f"${v:,}$".replace(",", "{,}"),
            ha=ha,
            va="center",
            fontsize=9.5,
            color=BLUE if k == "EM" else DARK_RED if k[1] == "I" else GREY,
            zorder=6,
            bbox={"fc": "white", "ec": "none", "pad": 1.2} if k in ("MI", "IM", "ES") else None,
        )

    go("IE", 12, 0.5, 0, 12)
    go("EI", 12, 0.5, 0, -12)
    go("IS", 12, 0.5, 9, 0, "left")
    go("SI", 12, 0.5, -9, 0, "right")
    go("SM", 12, 0.5, 0, 11)
    go("MS", 12, 0.5, 0, -11)
    go("EM", 0, 0.5, 9, 0, "left")
    go("IM", 11, 0.3)
    go("MI", 11, 0.3)
    go("ES", 0, 0.28)
    save("still/machine.svg")


# ---- every pair, and every case ----


def wins(a, b):
    return int((MISS[a] < MISS[b] - 0.0021).sum()), int((MISS[b] < MISS[a] - 0.0021).sum())


def heads():
    order = sorted(RULES, key=lambda a: -sum(wins(a, b)[0] - wins(a, b)[1] for b in RULES))
    n = len(order)
    fig = plt.figure(figsize=(6.4, 3.75))
    ax = fig.add_axes([0.125, 0.015, 0.87, 0.885], xlim=(0, n), ylim=(n, 0))
    ax.axis("off")
    for r, a in enumerate(order):
        ax.text(-0.12, r + 0.5, a, ha="right", va="center")
        ax.text(r + 0.5, -0.14, a, ha="center", va="bottom", fontsize=9.5)
        for c, b in enumerate(order):
            if a == b:
                ax.add_patch(Rectangle((c + 0.04, r + 0.05), 0.92, 0.9, fc="#f5f5f6", ec="none"))
                continue
            w, l = wins(a, b)
            s = w / (w + l)
            ax.add_patch(Rectangle((c + 0.04, r + 0.05), 0.92, 0.9, fc=BLUERED(0.5 + (s - 0.5) * 0.95), ec="none"))
            ax.text(c + 0.5, r + 0.42, f"${w}$-${l}$", ha="center", va="center", fontsize=10.5)
            ax.text(c + 0.5, r + 0.74, f"${100 * s:.0f}\\%$", ha="center", va="center", fontsize=7.5, color=GREY)
    save("charts/heads.svg")


def heat():
    order = np.argsort([-np.mean([SHARE[k][w] for k in RULES]) for w in range(len(KIND))])
    rows = sorted(RULES, key=lambda k: -SHARE[k].mean())
    fig = plt.figure(figsize=(6.7, 2.75))
    ax = fig.add_axes([0.115, 0.17, 0.88, 0.66])
    shade = lambda v: np.where(v >= 0.8, 0.5 + (v - 0.8) / 0.2 * 0.5, 0.5 * np.clip((v - 0.2) / 0.6, 0, 1))
    ax.pcolormesh(
        np.arange(51),
        np.arange(10),
        shade(np.array([SHARE[k][order] for k in rows])),
        cmap=BLUERED,
        vmin=0,
        vmax=1,
        ec="white",
        lw=0.5,
    )
    ax.set(xlim=(0, 50), ylim=(9, 0))
    ax.axis("off")
    for r, k in enumerate(rows):
        ax.text(-0.5, r + 0.5, k, ha="right", va="center", fontsize=10)
    for c, w in enumerate(order):
        ax.text(c + 0.5, 9.25, KIND[w], rotation=90, ha="center", va="top", fontsize=6.5, color=GREY)
    bar = fig.add_axes([0.115, 0.9, 0.3, 0.035])
    v = np.linspace(0.2, 1, 121)
    bar.pcolormesh(v, [0, 1], shade((v[1:] + v[:-1]) / 2)[None], cmap=BLUERED, vmin=0, vmax=1)
    bar.set_yticks([])
    bar.set_xticks([0.2, 0.4, 0.6, 0.8, 1], ["$20$", "$40$", "$60$", "$80$", "$100$"], fontsize=8.5)
    bar.tick_params(length=2, top=True, bottom=False, labeltop=True, labelbottom=False, pad=2, direction="out")
    [s.set_visible(False) for s in bar.spines.values()]
    fig.text(0.43, 0.915, "hits, as a percent of the most possible; white is $80$", va="center", fontsize=9.5)
    save("charts/heat.svg")


def grid():
    B = D["branches"]
    rows = list(B)
    cols = sorted(next(iter(B.values())), key=lambda c: -sum(B[r][c] for r in rows))
    fig = plt.figure(figsize=(6.6, 2.75))
    ax = fig.add_axes([0.215, 0.045, 0.775, 0.62], xlim=(0, len(cols)), ylim=(len(rows), 0))
    ax.axis("off")
    for r, k in enumerate(rows):
        ax.text(-0.12, r + 0.5, k, ha="right", va="center")
        for c, q in enumerate(cols):
            v = B[k][q]
            f = max(0, (v - 40) / 60) ** 1.6
            ax.add_patch(Rectangle((c, r), 1, 1, fc=BLUES(0.03 + 0.63 * f), ec="white", lw=1.5))
            ax.text(
                c + 0.5,
                r + 0.5,
                f"${v:.0f}$",
                ha="center",
                va="center",
                fontsize=10,
                color="white" if f > 0.69 else INK,
            )
    for c, q in enumerate(cols):
        ax.text(c + 0.42, -0.15, q, rotation=38, ha="left", va="bottom", fontsize=10, rotation_mode="anchor")
    save("charts/grid.svg")


def cases():
    M = {k: np.array(v) for k, v in D["cases"]["right"].items()}
    order = np.argsort(-np.mean([M[k] for k in M], 0), kind="stable")
    names = sorted(M, key=lambda k: -M[k].mean())
    at = np.array([0, 0.12, 0.3, 0.5, 0.7, 0.84, 1])
    shade = lambda v: np.interp(v, [40, 60, 70, 80, 90, 95, 100], at)
    fig = plt.figure(figsize=(7.4, 2.6))
    ax = fig.add_axes([0.14, 0.235, 0.855, 0.575], xlim=(0, 56), ylim=(7, 0))
    ax.axis("off")
    ax.pcolormesh(
        np.arange(57),
        np.arange(8),
        shade(np.array([M[k][order] for k in names])),
        cmap=DEEPER,
        vmin=0,
        vmax=1,
        ec="white",
        lw=0.6,
    )
    for r, k in enumerate(names):
        ax.text(-0.6, r + 0.5, k, ha="right", va="center", fontsize=10.5)
    for c, w in enumerate(order):
        ax.text(c + 0.5, 7.28, f"${w // 7 + 1}$", ha="center", va="top", fontsize=7.5)
        ax.text(c + 0.5, 8.12, D["cases"]["kinds"][w % 7], rotation=90, ha="center", va="top", fontsize=7.5, color=GREY)
    ax.text(-0.6, 7.24, "program", ha="right", va="top", fontsize=9)
    ax.text(-0.6, 8.2, "kind", ha="right", va="top", fontsize=9, color=GREY)
    bar = fig.add_axes([0.14, 0.865, 0.27, 0.04])
    v = np.linspace(0, 1, 101)
    bar.pcolormesh(v, [0, 1], ((v[1:] + v[:-1]) / 2)[None], cmap=DEEPER, vmin=0, vmax=1)
    bar.set_yticks([])
    bar.set_xticks(at, ["$40$", "$60$", "$70$", "$80$", "$90$", "$95$", "$100$"], fontsize=8.5)
    bar.tick_params(length=2, top=True, bottom=False, labeltop=True, labelbottom=False, pad=2, direction="out")
    [s.set_visible(False) for s in bar.spines.values()]
    fig.text(0.423, 0.883, "guessed right (%), over three sizes; white is $80$", va="center", fontsize=9.5)
    save("charts/cases.svg")


# ---- shares and shapes ----


def shares():
    cols = ("#7f90ea", "#b4bff5", "#e2e6fb", "#f6d3ca", "#df917e")
    cuts = ((0.95, 9), (0.9, 0.95), (0.8, 0.9), (0.6, 0.8), (-9, 0.6))
    rows = sorted(
        ((k, [100 * np.mean((lo <= SHARE[k]) & (SHARE[k] < hi)) for lo, hi in cuts]) for k in RULES),
        key=lambda r: -(r[1][0] + r[1][1]),
    )
    fig = plt.figure(figsize=(6.0, 4.35))
    ax = fig.add_axes([0.035, 0.105, 0.86, 0.8], xlim=(0, 100), ylim=(len(rows) - 0.35, -0.6))
    for r, (k, v) in enumerate(rows):
        x = 0
        ax.text(0, r - 0.27, k, va="bottom", fontsize=10)
        for w, c in zip(v, cols):
            if w:
                ax.add_patch(Rectangle((x, r - 0.2), w, 0.46, fc=c, ec="white", lw=1))
            if w >= 4:
                ax.text(x + w / 2, r + 0.03, f"${w:.0f}$", ha="center", va="center", fontsize=9.5)
            x += w
        ax.text(102, r + 0.03, f"${v[0] + v[1]:.0f}\\%$", va="center")
    for x, c, w in zip(
        (0, 21, 42, 62, 82), cols, ("$95\\%$ or more", "$90$ to $95$", "$80$ to $90$", "$60$ to $80$", "under $60$")
    ):
        ax.add_patch(Rectangle((x, -1.14), 2.4, 0.24, fc=c, ec="none", clip_on=False))
        ax.text(x + 3.4, -1.02, w, va="center", fontsize=9.5)
    ax.text(102, -1.02, "good", va="center", fontsize=10)
    bare(ax)
    ax.set_yticks([])
    ax.set_xticks([0, 50, 100], ["$0$", "$50$", "$100\\%$"])
    ax.set_xlabel("share of the 50 workloads")
    save("charts/shares.svg")


def bands():
    fig = plt.figure(figsize=(6.4, 2.35))
    ax = fig.add_axes([0.125, 0.2, 0.75, 0.63], xlim=(0, 100), ylim=(3.5, -0.5))
    cols = ("#eceef1", "#c9cdd4", "#eebfb4", RED)
    for r, (k, v) in enumerate(sorted(D["flips"].items(), key=lambda kv: kv[1][3])):
        x = 0
        for w, c in zip(v, cols):
            ax.add_patch(Rectangle((x, r - 0.34), w, 0.68, fc=c, ec="white", lw=1))
            if w > 5:
                ax.text(
                    x + w / 2,
                    r,
                    f"${w:.0f}$",
                    ha="center",
                    va="center",
                    fontsize=10,
                    color="white" if c == RED else INK,
                )
            x += w
        ax.text(-1.8, r, k, ha="right", va="center")
        ax.text(102.5, r, f"${v[3]:.1f}\\%$", va="center", color=RED)
    bare(ax)
    ax.set_yticks([])
    ax.set_xticks([0, 50, 100], ["$0$", "$50$", "$100\\%$"])
    ax.set_xlabel("share of all bit flips")
    for x, c, w in zip((0, 24, 47, 68), cols, ("under $0.001$", "under $0.1$", "under $3$", "$3$ or more")):
        ax.add_patch(Rectangle((x, -1.09), 2.6, 0.32, fc=c, ec="none", clip_on=False))
        ax.text(x + 3.8, -0.93, w, va="center", fontsize=10)
    save("charts/bands.svg")


def hexagon():
    d = D["sorts"]
    order = [0, 4, 5, 3, 1, 2]
    names = [d["axes"][i].replace("two sorted halves", "two sorted\nhalves") for i in order]
    fig = plt.figure(figsize=(5.9, 3.45))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(-1.75, 2.95), ylim=(-1.3, 1.45))
    ax.set_aspect("equal")
    ax.axis("off")
    ang = [math.pi / 2 - k * math.pi / 3 for k in range(6)]
    P = lambda v: [(r * math.cos(a), r * math.sin(a)) for r, a in zip(v, ang)]
    ring = lambda r, **k: ax.add_patch(plt.Polygon(P([r] * 6), fc="none", **k))
    ring(1, ec="#c9ccd3", lw=0.9)
    ring(0.5, ec="#9aa0a9", lw=0.8)
    [ax.plot([0, x], [0, y], color="#e4e6ea", lw=0.8, zorder=0) for x, y in P([1] * 6)]
    for (x, y), n in zip(P([1.09] * 6), names):
        ax.text(
            x,
            y + (0.02 if abs(x) < 0.1 and y > 0 else -0.03 if abs(x) < 0.1 else 0),
            n,
            ha="center" if abs(x) < 0.1 else "left" if x > 0 else "right",
            va="bottom" if abs(x) < 0.1 and y > 0 else "top" if abs(x) < 0.1 else "center",
            fontsize=10.5,
            linespacing=1.1,
        )
    for k, (n, c, ls, f, t) in enumerate(
        (
            ("merge", BLUE, "-", LIGHT_BLUE, BLUE),
            ("insertion", LIGHT_RED, (0, (1.2, 1.6)), LIGHT_RED, DARK_RED),
            ("heapsort", INK, (0, (4, 2.5)), "none", INK),
        )
    ):
        p = P([d["score"][n][i] / 100 for i in order])
        ax.add_patch(plt.Polygon(p, fc=f, ec="none", alpha=0.17, zorder=2))
        ax.add_patch(plt.Polygon(p, fc="none", ec=c, lw=1.5, ls=ls, zorder=4))
        ax.plot(*zip(*p), "o", ms=4, color=c, mew=0, zorder=5)
        y = 0.32 - 0.25 * k
        ax.plot([1.72, 1.98], [y, y], color=c, lw=1.5, ls=ls)
        ax.plot(1.85, y, "o", ms=4, color=c, mew=0)
        ax.text(2.06, y, {"merge": "merge sort", "insertion": "insertion sort"}.get(n, n), va="center", color=t)
    ax.text(0.05, 0.52, "$50$", fontsize=8, color=GREY, va="bottom")
    ax.text(0.07, 1.03, "$100$", fontsize=8, color=GREY, va="center")
    save("charts/hexagon.svg")


# ---- before and after ----


def three():
    fig = plt.figure(figsize=(6.6, 1.75))
    A, B = D["adders"]["ripple"], D["adders"]["Kogge-Stone"]
    for i, (letter, title, unit, a, b, top) in enumerate(
        (
            ("a", "Delay", "levels", A["levels"], B["levels"], 80),
            ("b", "Size", "cells", A["cells"], B["cells"], 400),
            ("c", "Longest wire", "columns", 1, 32, 40),
        )
    ):
        ax = fig.add_axes([0.165 + 0.29 * i, 0.3, 0.225, 0.46], xlim=(0, top), ylim=(1.55, -0.55))
        bare(ax)
        for r, (v, c, t) in enumerate(((a, "#dadde2", GREY), (b, "#a9b4f0", BLUE))):
            ax.barh(r, v, 0.66, color=c)
            ax.text(v + top * 0.03, r, f"${v}$", va="center", color=t)
        ax.set_yticks([])
        ax.set_xticks([0, top / 2, top], [f"${v:g}$" for v in (0, top / 2, top)])
        ax.set_xlabel(unit)
        ax.text(0, 1.1, f"({letter})  {title}", transform=ax.transAxes, va="bottom")
        if not i:
            ax.text(-3, 0, "ripple", ha="right", va="center", color=GREY)
            ax.text(-3, 1, "Kogge-Stone", ha="right", va="center", fontsize=10.5)
    save("charts/three.svg")


def dumbbell():
    d = sorted(D["gray"], key=lambda r: r[2] / r[1])
    fig = plt.figure(figsize=(6.2, 2.75))
    ax = rows(fig, [0.235, 0.17, 0.66, 0.72], [r[0] for r in d], (0, 8.4))
    for v in (2, 4, 6, 8):
        ax.axvline(v, color="#efefef", lw=0.8, zorder=0)
    for i, (_, a, b) in enumerate(d):
        c = LIGHT_BLUE if b < a - 0.02 else LIGHT_RED if b > a + 0.05 else DULL
        ax.plot([a, b], [i, i], color=c, lw=1.4, alpha=0.6, zorder=1)
        ax.plot(a, i, "o", ms=6, mfc="white", mec="#8b9098", mew=1.1, zorder=2)
        ax.plot(b, i, "o", ms=6, color=c, mew=0, zorder=3)
        ax.text(
            1.02,
            i,
            f"${a / b:.1f}\\times$",
            transform=ax.get_yaxis_transform(),
            va="center",
            color=BLUE if c == LIGHT_BLUE else DARK_RED if c == LIGHT_RED else GREY,
        )
    ax.plot(0.1, -1.0, "o", ms=6, mfc="white", mec="#8b9098", mew=1.1, clip_on=False)
    ax.text(0.28, -1.0, "plain binary", va="center", fontsize=10)
    ax.plot(2.1, -1.0, "o", ms=6, color=LIGHT_BLUE, mew=0, clip_on=False)
    ax.text(2.28, -1.0, "Gray code", va="center", fontsize=10)
    ax.text(1.02, -1.0, "fewer", transform=ax.get_yaxis_transform(), va="center", fontsize=10)
    ax.set_xticks(range(0, 9, 2), [f"${v}$" for v in range(0, 9, 2)])
    ax.set_xlabel("wires that change, out of 8")
    save("charts/dumbbell.svg")


def switches():
    A = D["switches"]
    fig = plt.figure(figsize=(5.6, 3.1))
    ax = fig.add_axes([0.2, 0.36, 0.78, 0.6], xlim=(-0.6, len(A) - 0.4), ylim=(0, 50))
    bare(ax, ("bottom", "left"))
    for i, (*on, v) in enumerate(A):
        ax.bar(i, v, 0.58, color=BLUE if on == [1, 0, 0] else "#c9cdd4")
        ax.text(i, v + 1.2, f"${v:.1f}$", ha="center", color=BLUE if on == [1, 0, 0] else INK)
        for r, x in enumerate(on):
            y = -8 - 8 * r
            ax.plot(i, y, "o", ms=6, color=INK if x else "white", mec=INK if x else "#b9bdc4", mew=0.9, clip_on=False)
    for r, n in enumerate(("tiles", "loops swapped", "best eviction")):
        ax.text(-0.72, -8 - 8 * r, n, ha="right", va="center")
    ax.set_xticks([])
    ax.set_yticks([0, 20, 40], ["$0$", "$20$", "$40$"])
    ax.set_ylabel("loads that miss (%)")
    save("charts/switches.svg")


def without():
    a, d = D["parts"]["all"], sorted(D["parts"]["rows"], key=lambda r: -r[1])
    fig = plt.figure(figsize=(6.2, 2.25))
    ax = rows(fig, [0.265, 0.2, 0.635, 0.66], [r[0] for r in d], (84, 95))
    for v in (86, 88, 90, 92):
        ax.axvline(v, color="#efefef", lw=0.8, zorder=0)
    ax.axvline(a, color=BLUE, lw=1.3)
    ax.text(
        a,
        -0.85,
        f"with everything, ${a:.1f}$",
        ha="right",
        va="center",
        color=BLUE,
        fontsize=10,
        transform=ax.transData,
    )
    for i, (_, v) in enumerate(d):
        ax.plot([v, a], [i, i], color="#f0c6ba", lw=3.2, solid_capstyle="butt", zorder=1)
        ax.plot(v, i, "o", ms=6, color=INK if i < len(d) - 1 else LIGHT_RED, mew=0, zorder=3)
        ax.text(
            1.03,
            i,
            f"$-{a - v:.1f}$",
            transform=ax.get_yaxis_transform(),
            va="center",
            color=GREY if i < len(d) - 1 else DARK_RED,
        )
    ax.set_xticks(range(84, 95, 2), [f"${v}$" for v in range(84, 95, 2)])
    ax.set_xlabel("branches guessed right (%)")
    save("charts/without.svg")


# ---- either side of a line ----


def ranges():
    d = D["ahead"]
    fig = plt.figure(figsize=(6.2, 2.95))
    ax = rows(fig, [0.27, 0.16, 0.63, 0.81], [r[0] for r in d], (0, 2.3))
    for i, (_, m, lo, hi) in enumerate(d):
        bad, good = m > 1.05, m < 0.95
        c = LIGHT_RED if bad else LIGHT_BLUE if good else "#a0a5ad"
        if bad:
            ax.add_patch(
                Rectangle(
                    (-0.42, i - 0.5),
                    1.55,
                    1,
                    transform=ax.get_yaxis_transform(),
                    fc=PALE_RED,
                    ec="none",
                    clip_on=False,
                    zorder=-1,
                )
            )
        ax.plot([lo, hi], [i, i], color=c, lw=1.6, solid_capstyle="butt")
        ax.plot(m, i, "o", ms=6, color=c, mew=0)
        ax.text(
            1.03,
            i,
            f"${m:.2f}\\times$",
            transform=ax.get_yaxis_transform(),
            va="center",
            color=DARK_RED if bad else BLUE if good else GREY,
        )
    ax.axvline(1, color=INK, lw=0.8, ls=(0, (2, 2)), zorder=0)
    ax.set_xticks([0, 0.5, 1, 1.5, 2], ["$0$", "$0.5$", "$1$", "$1.5$", "$2$"])
    ax.set_xlabel("misses with fetching ahead, over misses without")
    save("charts/ranges.svg")


def chance():
    d = [r for r in D["slots"] if r[1] < 3]
    d.sort(key=lambda r: r[1])
    S = {r[0]: r for r in D["slots"]}
    fig = plt.figure(figsize=(6.9, 2.75))
    ax = rows(
        fig,
        [0.215, 0.17, 0.245, 0.66],
        [r[0].replace("words, as sums of letters", "sums of letters") for r in d],
        (-0.1, 2.2),
    )
    title(ax, "(a)  Pairs of keys that collide", x=-0.85, y=1.13)
    for i, (_, u, v, *_) in enumerate(d):
        bad = u > 1.5
        if bad:
            ax.add_patch(
                Rectangle(
                    (-0.85, i - 0.5),
                    2.08,
                    1,
                    transform=ax.get_yaxis_transform(),
                    fc=PALE_RED,
                    ec="none",
                    clip_on=False,
                    zorder=-1,
                )
            )
        c = LIGHT_RED if u > 1 else LIGHT_BLUE
        ax.plot([1, u], [i - 0.12] * 2, color=c, lw=1.4, alpha=0.75)
        ax.plot(u, i - 0.12, "o", ms=5, color=c, mew=0, clip_on=False)
        ax.plot([1, v], [i + 0.18] * 2, color="#c5c8ce", lw=1)
        ax.plot(v, i + 0.18, "D", ms=3.8, mfc="white", mec=INK, mew=0.9, clip_on=False, zorder=4)
        note(ax, i, f"${u:.1f}\\times$", DARK_RED if u > 1 else BLUE)
    ax.axvline(1, color=INK, lw=0.8, ls=(0, (2, 2)), zorder=0)
    ax.set_xticks([0, 1, 2], ["$0$", "$1$", "$2$"])
    ax.set_xlabel("over what luck would give")
    q = [
        ("squares", "low bits", S["squares"][3]),
        ("squares", "multiplied first", S["squares"][4]),
        ("pointers", "low bits", S["pointers"][3]),
        ("pointers", "multiplied first", S["pointers"][4]),
    ]
    b = fig.add_axes([0.735, 0.17, 0.17, 0.66], xlim=(0, 80), ylim=(3.5, -0.5))
    bare(b)
    b.set_yticks([])
    title(b, "(b)  Keys with their own slot", x=-0.95, y=1.13)
    for i, (n, s, v) in enumerate(q):
        m = i % 2
        b.barh(i, max(100 * v / 120, 0.8), 0.5, color=LIGHT_BLUE if m else DULL)
        b.text(-3.5, i - 0.16, n, ha="right", va="center")
        b.text(-3.5, i + 0.2, s, ha="right", va="center", fontsize=8.5, color=GREY)
        note(b, i, f"${v}/120$", BLUE if m else GREY)
    b.set_xticks([0, 40, 80], ["$0$", "$40$", "$80$"])
    b.set_xlabel("share of keys (%)")
    k = fig.add_axes([0, 0, 1, 1], xlim=(0, 1), ylim=(0, 1))
    k.axis("off")
    k.set_zorder(-2)
    k.plot(0.038, 0.875, "o", ms=5, color=LIGHT_BLUE, mew=0)
    k.text(0.052, 0.875, "low bits", va="center", fontsize=9.5)
    k.plot(0.146, 0.875, "D", ms=3.8, mfc="white", mec=INK, mew=0.9)
    k.text(0.16, 0.875, "multiplied first", va="center", fontsize=9.5)
    save("charts/chance.svg")


def tracks():
    a, n = sorted(D["goes"], key=lambda r: -r[1] - r[2]), D["newest"]
    fig = plt.figure(figsize=(7.0, 3.15))
    ax = rows(fig, [0.215, 0.15, 0.21, 0.69], [r[0] for r in a], (-1.05, 0.95))
    title(ax, "(a)  What goes with missing", x=-0.98, y=1.12)
    for i, (_, u, v) in enumerate(a):
        c = DULL if abs(u + v) < 0.6 else LIGHT_BLUE if u > 0 else LIGHT_RED
        t = GREY if c == DULL else BLUE if u > 0 else DARK_RED
        ax.plot([0, u], [i - 0.1] * 2, color=c, lw=1.4, alpha=0.7)
        ax.plot(u, i - 0.1, "o", ms=5, color=c if c != DULL else "#8b9098", mew=0)
        ax.plot(v, i + 0.16, "D", ms=3.8, mfc="white", mec=INK, mew=0.9)
        note(ax, i, f"${u:+.2f}$", t)
    ax.set_xticks([-0.8, 0, 0.8], ["$-0.8$", "$0$", "$0.8$"])
    ax.set_xlabel("correlation with misses")
    b = rows(fig, [0.72, 0.15, 0.195, 0.69], [r[0] for r in n], (-36, 58))
    title(b, "(b)  Dropping the newest line instead", x=-0.88, y=1.12)
    for i, (_, p, q) in enumerate(n):
        bad, good = p[0] < -5 and q[0] < -5, p[0] > 5 and q[0] > 5
        c = LIGHT_RED if bad else LIGHT_BLUE if good else "#8b9098"
        if bad or good:
            b.add_patch(
                Rectangle(
                    (-0.95, i - 0.5),
                    2.35,
                    1,
                    transform=b.get_yaxis_transform(),
                    fc=PALE_RED if bad else PALE_BLUE,
                    ec="none",
                    clip_on=False,
                    zorder=-1,
                )
            )
        b.plot(p[1:], [i - 0.13] * 2, color=c, lw=1.4)
        b.plot(p[0], i - 0.13, "o", ms=5, color=c, mew=0)
        b.plot(q[1:], [i + 0.18] * 2, color="#b9bdc4", lw=1)
        b.plot(q[0], i + 0.18, "D", ms=3.8, mfc="white", mec=INK, mew=0.9, zorder=4)
        note(b, i, f"${p[0]:+.0f}$" if abs(p[0]) >= 0.5 else "$0$", DARK_RED if bad else BLUE if good else GREY)
    b.set_xticks([-25, 0, 25, 50], ["$-25$", "$0$", "$25$", "$50$"])
    b.set_xlabel("fewer misses (points)")
    for z in (ax, b):
        z.axvline(0, color=INK, lw=0.8, ls=(0, (2, 2)), zorder=0)
    k = fig.add_axes([0, 0, 1, 1], xlim=(0, 1), ylim=(0, 1))
    k.axis("off")
    k.set_zorder(-2)
    for x in (0.012, 0.553):
        k.plot(x + 0.006, 0.875, "o", ms=5, color=LIGHT_BLUE, mew=0)
        k.text(x + 0.02, 0.875, "4 lines", va="center", fontsize=9.5)
        k.plot(x + 0.106, 0.875, "D", ms=3.8, mfc="white", mec=INK, mew=0.9)
        k.text(x + 0.12, 0.875, "8 lines", va="center", fontsize=9.5)
    save("charts/tracks.svg")


ALL = {
    f.__name__: f
    for f in (
        flow,
        machine,
        heads,
        heat,
        grid,
        cases,
        shares,
        bands,
        hexagon,
        three,
        dumbbell,
        switches,
        without,
        ranges,
        chance,
        tracks,
    )
}
if __name__ == "__main__":
    for name in sys.argv[1:] or ALL:
        ALL[name]()
