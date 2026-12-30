"""Draws the still rooflines of the guide: python3 rooflines.py (needs matplotlib)."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

from stills import BLUE, GREY, INK, panel, save  # and with them the look of a paper

# a made-up GPU, and one matrix multiply written three ways: name, flop per byte, TFLOP/s
MEMORY, PEAK = 1, 80
STEPS = [("three loops", 0.25, 0.16), ("tiles", 14, 8), ("tiles in tiles", 220, 64)]
FASTER = [f"${p / STEPS[0][2]:g}{{\\times}}$" for _, _, p in STEPS]


# ---- shared pieces ----

def plot(height, box, slopes=(MEMORY,)):
    """An empty roofline: a thin frame, a slope for each memory in TB/s, and the flat part."""
    fig = plt.figure(figsize=(6.2, height)) if isinstance(height, (int, float)) else height
    ax = fig.add_axes(box, xscale="log", yscale="log", xlim=(0.1, 1000), ylim=(0.05, 250),
                      xlabel="operational intensity (flop/byte)", ylabel="performance (TFLOP/s)")
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(lambda v, _: f"${v:g}$")
    for bw in slopes:
        main = bw == MEMORY
        ax.plot([0.01, PEAK / bw], [0.01 * bw, PEAK], color=INK if main else GREY, lw=1.4 if main else 0.9)
    ax.plot([PEAK / max(slopes), 1000], [PEAK] * 2, color=INK, lw=1.4)
    return ax


def on_slope(ax, i, words, bw=MEMORY, up=5, **k):
    """Words lying along a slope, `up` points above it"""
    ax.figure.canvas.draw()
    (x0, y0), (x1, y1) = ax.transData.transform([(1, 1), (10, 10)])
    turn = np.arctan2(y1 - y0, x1 - x0)
    ax.annotate(words, (i, i * bw), (-up * np.sin(turn), up * np.cos(turn)), textcoords="offset points", ha="center",
                va="bottom", rotation=np.degrees(turn), rotation_mode="anchor", **k)


def on_flat(ax, words):
    ax.annotate(words, (1000, PEAK), (-8, 5), textcoords="offset points", ha="right")


def dot(ax, i, p, name="", at=(8, -1), color=INK, ha="left", hollow=False):
    ax.plot(i, p, "o", ms=5.8, color="white" if hollow else color, mec=color if hollow else "white",
            mew=1.1 if hollow else 0.8, zorder=5)
    ax.annotate(name, (i, p), at, textcoords="offset points", va="center", ha=ha, color=color)


def arrow(ax, start, end):
    ax.annotate("", end, start, arrowprops={"arrowstyle": "-|>,head_width=0.18,head_length=0.4", "color": BLUE,
                                            "lw": 1.1, "shrinkA": 5, "shrinkB": 5})


def sheet(fig):
    """A layer over the whole figure, measured in hundredths of an inch, for the little matrices"""
    w, h = fig.get_size_inches() * 100
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, w), ylim=(0, h))
    ax.axis("off")
    return ax


# What a little matrix looks like: a color for each row and column
CELL, PALE = "#e4e7eb", "#a9b4f0"


def cells(chosen, nearby=lambda r, c: False):
    return lambda r, c: BLUE if chosen(r, c) else PALE if nearby(r, c) else CELL


def corner(n):
    return lambda r, c: r < n and c < n


ROW, COLUMN, ONE = cells(lambda r, c: r == 2), cells(lambda r, c: c == 4), cells(lambda r, c: (r, c) == (2, 4))
TILE, TILES = cells(corner(4)), cells(corner(2), corner(4))


def matrix(ax, x, y, look, size=6, edge=0.6):
    """8 by 8, with its top left corner at x and y"""
    for r in range(8):
        for c in range(8):
            ax.add_patch(Rectangle((x + c * size, y - (r + 1) * size), size, size, fc=look(r, c), ec="white", lw=edge, zorder=4))


# ---- the figures ----

def basic():
    """The plain one: a single roof, and where a few kernels sit"""
    ax = plot(3.4, [0.1, 0.15, 0.87, 0.83])
    on_slope(ax, 1.6, "memory, $1$ TB/s")
    on_flat(ax, "math units, $80$ TFLOP/s")
    ax.plot([PEAK / MEMORY] * 2, [0.05, PEAK], color=GREY, lw=0.8, ls=(0, (4, 3)))
    for words, side, ha in (("memory-bound", -8, "right"), ("compute-bound", 8, "left")):
        ax.annotate(words, (PEAK / MEMORY, 0.05), (side, 9), textcoords="offset points", ha=ha, color=GREY)
    dot(ax, 0.25, 0.21, "dot product")
    dot(ax, 1, 0.7, "stencil")
    dot(ax, 6, 0.6, "FFT")
    dot(ax, 268, 55, "matrix multiply", at=(0, -13), ha="center")
    save("roofline/basic.svg")


def levels():
    """Several memories, each with a slope"""
    ax = plot(3.4, [0.1, 0.15, 0.87, 0.83], (MEMORY, 5, 25))
    on_slope(ax, 0.33, "L1 cache, $25$ TB/s", 25, 3.5, fontsize=10, color=GREY)
    on_slope(ax, 0.75, "L2 cache, $5$ TB/s", 5, 3.5, fontsize=10, color=GREY)
    on_slope(ax, 1.7, "memory, $1$ TB/s", MEMORY, 3.5, fontsize=10)
    on_flat(ax, "math units, $80$ TFLOP/s")
    dot(ax, 0.25, 0.13, "dot product")
    dot(ax, 1.6, 0.9, "stencil")
    dot(ax, 40, 3, "FFT")
    arrow(ax, (14, 6), (14, 50))
    dot(ax, 14, 6, "matrix multiply", color=BLUE, hollow=True)
    dot(ax, 14, 50, "tiled", at=(9, -3), color=BLUE)
    save("roofline/levels.svg")


def climb(ax):
    for (_, *a), (_, *b) in zip(STEPS, STEPS[1:]):
        arrow(ax, a, b)
    for _, i, p in STEPS:
        dot(ax, i, p, color=BLUE)


def tiles():
    """A change small enough to draw inside the plot"""
    ax = plot(3.6, [0.1, 0.145, 0.87, 0.835])
    on_slope(ax, 1.6, "memory, $1$ TB/s")
    on_flat(ax, "math units, $80$ TFLOP/s")
    climb(ax)
    over = sheet(ax.figure)
    for (name, i, p), times, look, move in zip(STEPS, FASTER, (ROW, TILE, TILES), ((26, 14), (22, -12), (-24, -20))):
        x, y = over.transData.inverted().transform(ax.transData.transform((i, p))) + move
        matrix(over, x, y, look)
        if look is ROW:
            over.text(x + 56, y - 24, name, va="center")
        else:
            over.text(x + 24, y - 54, f"{name}\n{times} faster", ha="center", va="top", linespacing=1.2)
    save("roofline/tiles.svg")


def panels():
    """A bigger change, with a panel of its own"""
    ax = plot(plt.figure(figsize=(6.6, 3.2)), [0.088, 0.235, 0.5, 0.74])
    on_slope(ax, 1.3, "memory", up=4)
    on_flat(ax, "math units")
    climb(ax)
    for k, ((_, i, p), at) in enumerate(zip(STEPS, ((9, -4), (9, -5), (-3, -15)))):
        ax.annotate(f"${k + 1}$", (i, p), at, textcoords="offset points", va="center", color=BLUE)

    over = sheet(ax.figure)
    middle = {"ha": "center", "va": "center"}
    for x, letter in zip((462, 530, 598), "CAB"):
        over.text(x + 24, 311, f"${letter}$", fontsize=11.5, **middle)
    for k, looks in enumerate(((ONE, ROW, COLUMN), (TILE,) * 3, (TILES,) * 3)):
        y = 302 - 82 * k
        for x, look in zip((462, 530, 598), looks):
            matrix(over, x, y, look)
        over.text(438, y - 24, f"${k + 1}$", color=BLUE, **middle)
        over.text(520, y - 24, "$=$", **middle)
        over.text(588, y - 24, r"$\cdot$", fontsize=14, **middle)
        over.text(554, y - 59, STEPS[k][0] + (f", {FASTER[k]} faster" if k else ""), fontsize=10, **middle)
    panel(ax, "a", -0.235)
    over.text(554, 19.6, "(b)", ha="center", va="top")
    save("roofline/panels.svg")


def soft():
    """The same change with no frame: two greys, and white lines through them at each ten"""
    slate, left, floor, across, up = "#48566a", 44, 46, 143, 78  # across and up are how far a factor of ten goes
    ax = plt.figure(figsize=(6.4, 3.38)).add_axes([0, 0, 1, 1], xlim=(0, 640), ylim=(0, 338))
    ax.axis("off")

    def at(i, p):
        return np.array([left + across * (np.log10(i) + 1), floor + up * (np.log10(p) + 1)])

    def text(x, y, s, size=12, **k):
        ax.text(x, y, s, **{"ha": "center", "va": "center", "color": slate, "fontsize": size, "linespacing": 1.15, **k})

    (ridge, top), right = at(PEAK / MEMORY, PEAK), at(1000, 1)[0]
    ax.add_patch(Polygon([(left, floor), (ridge, top), (ridge, floor)], fc="#f1f2f4", ec="none"))
    ax.add_patch(Rectangle((ridge, floor), right - ridge, top - floor, fc="#e3e6ea", ec="none"))
    inside = Polygon([(left, floor), (ridge, top), (right, top), (right, floor)], transform=ax.transData)
    for v in (1, 10, 100):
        x, y = at(v, v)
        text(left - 9, y, f"${v}$", 11, ha="right")
        for line in (([x, x], [floor, top]), ([left, right], [y, y])):
            if y < top or line[0][0] == x:
                ax.plot(*line, color="white", lw=1.4)[0].set_clip_path(inside)
    ax.plot([ridge] * 2, [floor, top], color="white", lw=2.5)
    for v, ha in ((0.1, "left"), (1, "center"), (10, "center"), (100, "center"), (1000, "right")):
        text(at(v, 1)[0], floor - 13, f"${v:g}$", 11, ha=ha)
    text((left + right) / 2, 11, "operational intensity (flop/byte)")
    text(6, at(1, 100)[1] + 28, "performance (TFLOP/s)", ha="left")
    text(right, top + 12, "math units, $80$ TFLOP/s", 12.5, ha="right")
    turn = np.arctan2(up, across)
    text(*at(1.1, 1.1) + 11 * np.array([-np.sin(turn), np.cos(turn)]), "memory, $1$ TB/s", 12.5,
         rotation=np.degrees(turn), rotation_mode="anchor")

    steps = [at(0.25, 0.17), at(8.5, 6.6), at(268, 66)]
    for a, b in zip(steps, steps[1:]):
        d = (b - a) / np.hypot(*(b - a))
        side, tip = np.array([-d[1], d[0]]) * 4.5, b - 9 * d
        ax.plot(*zip(a + 9 * d, tip - 7 * d), color=BLUE, lw=1.6, solid_capstyle="butt")
        ax.fill(*zip(tip, tip - 9 * d + side, tip - 9 * d - side), color=BLUE, lw=0)
    for step in steps:
        ax.add_patch(Circle(step, 5.5, fc=BLUE, ec="white", lw=1.4, zorder=5))
    for k, ((x, y), look) in enumerate(zip(((at(1.35, 1)[0], floor + 55), (at(28, 1)[0] - 24, at(1, 5.6)[1]),
                                           (steps[2][0] - 24, at(1, 31)[1])), (ROW, TILE, TILES))):
        def white(r, c, look=look):  # on grey, the rest of the matrix is white
            return "white" if look(r, c) == CELL else "#8f9cec" if look(r, c) == PALE else BLUE
        for r in range(8):
            for c in range(8):
                ax.add_patch(Rectangle((x + 6 * c + 0.4, y - 6 * r - 5.6), 5.2, 5.2, fc=white(r, c), lw=0, zorder=3))
        if k:
            text(x + 24, y - 67, f"{STEPS[k][0]}\n{FASTER[k]}")
        else:
            text(x + 57, y - 24, "three\nloops", ha="left")
    save("roofline/soft.svg")


if __name__ == "__main__":
    basic()
    levels()
    tiles()
    panels()
    soft()
