"""Draws the still figures of the guide: python3 stills.py (needs matplotlib)."""
import base64
import colorsys
import html
import io
import pathlib
import re

import matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch, Rectangle
from fontTools import subset  # this and PIL are installed along with matplotlib
from fontTools.ttLib import TTFont
from PIL import Image

from moving import flame, flame_block, place  # reads a flame graph's list, and says which folder a figure goes in

# The look of a paper: LaTeX's font, a thin black frame, ticks pointing in.
# Start a script of your own with these lines.
plt.rcParams.update({
    "font.family": "cmr10", "mathtext.fontset": "cm", "axes.formatter.use_mathtext": True,
    "font.size": 11, "axes.labelsize": 11, "xtick.labelsize": 10, "ytick.labelsize": 10, "legend.fontsize": 10,
    "axes.linewidth": 0.7, "lines.linewidth": 1.4, "xtick.direction": "in", "ytick.direction": "in",
    "xtick.top": True, "ytick.right": True, "legend.frameon": False, "svg.hashsalt": "figures", "svg.fonttype": "none",
})
INK, GREY, SOFT, BLUE, RED = "#1a1a1a", "#666666", "#dfe2e6", "#2f45d8", "#c8452f"
BLUES = LinearSegmentedColormap.from_list("blues", ["#ffffff", "#c3cbf5", BLUE, "#141f6b"])
PALE_BLUES = LinearSegmentedColormap.from_list("pale", ["#eceffc", "#c3cbf5", BLUE])


def embedded(name, letters):
    """One of LaTeX's fonts, cut down to some letters, as a rule for a stylesheet."""
    font = TTFont(pathlib.Path(matplotlib.get_data_path()) / f"fonts/ttf/{name}.ttf", recalcTimestamp=False)
    keep = subset.Subsetter(subset.Options(layout_features=["*"], notdef_outline=True, hinting=False))
    keep.populate(text=letters)
    keep.subset(font)
    font.flavor, file = "woff", io.BytesIO()
    font.save(file)
    data = base64.b64encode(file.getvalue()).decode()
    return f"@font-face {{ font-family: {name}; src: url(data:font/woff;base64,{data}); }}"


def save(name):
    drawing = io.StringIO()
    plt.savefig(drawing, format="svg", metadata={"Date": None})
    plt.close()
    # the words are text, which a browser draws more cleanly than shapes, and a figure has to bring its own fonts
    drawing = drawing.getvalue()
    letters = "".join(sorted(set(html.unescape(re.sub("<[^>]*>", "", "".join(re.findall("<text.*?</text>", drawing, re.S)))))))
    fonts = "\n".join(embedded(font, letters) for font in sorted(set(re.findall(r"\bcm[a-z]+10\b", drawing))))
    place(name).write_text(drawing.replace('<style type="text/css">', f'<style type="text/css">{fonts}\ntext {{ white-space: pre; }}\n', 1), "utf-8")


def panel(ax, letter, y=-0.27):
    ax.text(0.5, y, f"({letter})", transform=ax.transAxes, ha="center", va="top")


# 1. a method diagram: a full-precision teacher trains a 4-bit student
def method():
    fig = plt.figure(figsize=(6.6, 3.45))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 660), ylim=(0, 345))
    ax.axis("off")
    rng = np.random.default_rng(3)

    def text(x, y, s, **k):
        ax.text(x, y, s, **{"ha": "center", "va": "center", "color": INK, "fontsize": 12, **k})

    def grid(x, y, values, size=15, cmap="Greys", top=1.6):
        for i, row in enumerate(values):
            for j, v in enumerate(row):
                ax.add_patch(Rectangle((x + j * size, y - (i + 1) * size), size, size, ec="white", lw=1,
                                       fc=plt.get_cmap(cmap)(v / top)))

    def block(x, y, w, h, label, color=SOFT):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=4", fc=color, ec="none"))
        text(x + w / 2, y + h / 2, label, fontsize=15)

    def arrow(points, dashed=False):
        *path, before, end = points
        path = [*path, before]
        if len(path) > 1:
            ax.plot(*zip(*path), color=INK, lw=1, ls=(0, (4, 3)) if dashed else "-", solid_capstyle="butt")
        ax.annotate("", end, before, arrowprops={"arrowstyle": "-|>,head_width=0.18,head_length=0.4", "color": INK, "lw": 1,
                                                 "ls": (0, (4, 3)) if dashed else "-", "shrinkA": 0, "shrinkB": 0})

    def bars(x, y, p, color):
        for k, v in enumerate(p):
            ax.add_patch(Rectangle((x + 13 * k, y), 10, 95 * v, fc=color, ec="none"))
        ax.plot([x - 4, x + 13 * len(p)], [y, y], color=INK, lw=0.7)

    grid(28, 236, rng.uniform(0.3, 1, (4, 4)))
    text(58, 252, "input $x$")
    ax.plot([96, 122], [206, 206], color=INK, lw=1)
    arrow([(122, 206), (122, 270), (166, 270)])
    arrow([(122, 206), (122, 142), (166, 142)])
    ax.add_patch(plt.Circle((122, 206), 2.2, color=INK))

    text(200, 331, "teacher, 32-bit")
    block(170, 222, 60, 96, "$f_T$")
    text(200, 203, "student, 4-bit")
    block(170, 94, 60, 96, r"$f_{Q(\theta)}$", "#d5dbf9")

    w = rng.normal(0, 0.5, (3, 5))
    grid(28, 66, abs(w), 13, PALE_BLUES, 1.4)
    grid(168, 66, np.round(abs(w) * 2.5) / 2.5, 13, PALE_BLUES, 1.4)
    text(60, 78, r"$\theta$", fontsize=13)
    text(258, 47, r"$Q(\theta)$", fontsize=13)
    arrow([(98, 47), (163, 47)])
    text(130, 58, "round", fontsize=11)
    arrow([(200, 69), (200, 91)])

    logits = np.array([0.2, 2.0, 1.0, -0.3, 0.5])
    p = np.exp(logits) / np.exp(logits).sum()
    q = np.exp(logits * 0.6 + [0.3, 0, 0.2, 0.1, 0]); q /= q.sum()
    arrow([(233, 270), (292, 270)])
    arrow([(233, 142), (292, 142)])
    bars(304, 246, p, GREY)
    bars(304, 118, q, BLUE)
    text(337, 231, r"$p(y \mid x)$")
    text(337, 103, r"$q(y \mid x)$")

    arrow([(382, 270), (470, 270), (470, 224)], True)
    arrow([(382, 142), (470, 142), (470, 188)], True)
    text(476, 206, r"$\mathcal{L} = \mathrm{KL}(p \,\|\, q)$", ha="center", fontsize=14)
    arrow([(545, 206), (590, 206), (590, 8), (60, 8), (60, 24)])
    text(430, 22, r"$\theta \leftarrow \theta - \eta \, \nabla_{\theta}\, \mathcal{L}$", fontsize=13)
    save("still/method.svg")


# 2. an experiment: stochastic gradient descent on a noisy linear regression
def experiment():
    d, steps, seeds = 20, 400, 10

    def run(lr, seed):
        rng = np.random.default_rng(seed)
        target, w, loss = rng.normal(size=d) / d ** 0.5, np.zeros(d), []
        for _ in range(steps + 1):
            loss.append(((w - target) ** 2).sum() / 2)
            x = rng.normal(size=(8, d))
            w = w - lr * x.T @ (x @ (w - target) - 0.3 * rng.normal(size=8)) / 8
        return np.array(loss)

    fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 2.75))
    fig.subplots_adjust(left=0.095, right=0.985, top=0.96, bottom=0.27, wspace=0.34)
    at = np.arange(0, steps + 1, 2)
    for lr, color, style in ((0.01, GREY, "--"), (0.05, BLUE, "-"), (0.3, RED, "-.")):
        runs = np.log10([run(lr, s) for s in range(seeds)])
        mean, sd = runs.mean(0), runs.std(0)
        a.plot(at, 10 ** mean[at], color=color, ls=style, label=rf"$\eta = {lr}$")
        a.fill_between(at, 10 ** (mean - sd)[at], 10 ** (mean + sd)[at], color=color, alpha=0.15, lw=0)
    a.set(xlabel="step", ylabel="excess loss", yscale="log", xlim=(0, steps), ylim=(3e-4, 2))
    a.legend(loc="upper right", handlelength=2.2, borderaxespad=0.2, labelspacing=0.3)
    panel(a, "a")

    rates = np.geomspace(0.005, 0.4, 10)
    ends = np.log10([[run(lr, s)[-50:].mean() for s in range(seeds)] for lr in rates])
    mean, sd = ends.mean(1), ends.std(1)
    b.errorbar(rates, 10 ** mean, yerr=[10 ** mean - 10 ** (mean - sd), 10 ** (mean + sd) - 10 ** mean],
               color=INK, marker="o", ms=4, lw=1.1, capsize=2.5, elinewidth=0.8)
    b.set(xlabel=r"step size $\eta$", ylabel="final excess loss", xscale="log", yscale="log")
    panel(b, "b")
    save("still/experiment.svg")


# 3. matrices: pruning by magnitude, and what it costs
def matrices():
    rng = np.random.default_rng(1)
    n = 16
    w = rng.standard_t(3, (n, n)) * 0.3
    x = rng.normal(size=(n, 2000))

    def pruned(keep, score):
        return np.where(score >= np.sort(score.ravel())[::-1][max(int(round(keep * n * n)), 1) - 1], w, 0)

    def error(v):
        return np.linalg.norm(w @ x - v @ x) / np.linalg.norm(w @ x)

    fig = plt.figure(figsize=(6.6, 2.6))
    a, b = fig.add_axes([0.055, 0.31, 0.24, 0.61]), fig.add_axes([0.325, 0.31, 0.24, 0.61])
    bar, c = fig.add_axes([0.578, 0.31, 0.013, 0.61]), fig.add_axes([0.735, 0.31, 0.24, 0.61])
    for ax, m in ((a, w), (b, pruned(0.25, abs(w)))):
        im = ax.imshow(abs(m), cmap=BLUES, vmin=0, vmax=1.2, aspect="auto", interpolation="nearest")
        ax.set(xticks=[], yticks=[], xlabel="input $j$")
    a.set_ylabel("output $i$")
    a.set_title(r"$|W|$", fontsize=12, pad=5)
    b.set_title(r"$|M \odot W|$", fontsize=12, pad=5)
    fig.colorbar(im, cax=bar, ticks=[0, 0.6, 1.2], extend="max").ax.tick_params(length=2)
    keep = np.linspace(0.05, 1, 20)
    c.plot(keep, [error(pruned(k, abs(w))) for k in keep], color=BLUE, label="largest")
    order = [rng.random((n, n)) for _ in range(20)]
    c.plot(keep, [np.mean([error(pruned(k, o)) for o in order]) for k in keep], color=GREY, ls="--", label="random")
    c.axvline(0.25, color=INK, lw=0.6, ls=":")
    c.set(xlabel="weights kept", ylabel="relative error", xlim=(0, 1), ylim=(0, 1.05), xticks=[0, 0.5, 1], yticks=[0, 0.5, 1])
    c.legend(loc="upper right", handlelength=1.8, borderaxespad=0.1, labelspacing=0.2)
    print("error at a quarter kept:", round(error(pruned(0.25, abs(w))), 3), "| random:", round(np.mean([error(pruned(0.25, o)) for o in order]), 3))
    for ax, letter in ((a, "a"), (b, "b"), (c, "c")):
        panel(ax, letter, -0.30)
    save("still/matrices.svg")


# 4. a method diagram around a picture: three patches, each followed by its color
def views():
    slate, cell, colors = "#48566a", "#cbd1d9", ["#3f6fe0", "#d97f12", "#0f9d8a"]
    fig = plt.figure(figsize=(6.4, 3.95))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(6, 646), ylim=(20, 415))
    ax.axis("off")

    def text(x, y, s, size=13):
        ax.text(x, y, s, ha="center", va="center", color=slate, fontsize=size, linespacing=1.15)

    def square(x, y, size, color, **k):
        ax.add_patch(Rectangle((x, y), size, size, **{"fc": color, "ec": "white", "lw": 1, **k}))

    def line(points, dashed=False):
        ax.plot(*zip(*points), color=slate, lw=1.5, ls=(0, (3.2, 2.4)) if dashed else "-", dash_capstyle="butt")

    def arrow(start, end, dashed=False):
        line([start, end], dashed)
        dx, dy = np.sign(end[0] - start[0]), np.sign(end[1] - start[1])
        tip = np.array(end) + [6 * dx, 6 * dy]
        side = np.array([-dy, dx]) * 4.5
        ax.fill(*zip(tip, end + side - [3 * dx, 3 * dy], end - side - [3 * dx, 3 * dy]), color=slate, lw=0)

    # Two crops of one photo. The second starts a patch further right and a patch
    # higher, so (row, column) in the first is (row + 1, column - 1) in the second.
    photo = Image.open(pathlib.Path(__file__).parents[2] / "tower.jpg")
    patch, left, top = 140, 180, 520
    first = photo.crop((left, top, left + 4 * patch, top + 4 * patch))
    second = photo.crop((left + patch, top - patch, left + 5 * patch, top + 3 * patch)).convert("L").convert("RGB")
    picks = [(0, 2), (1, 1), (2, 3)]
    row_y, col_x = [354, 314, 274], [506, 546, 586]

    for k, (image, base, title) in enumerate(((first, 254, "view 1"), (second, 44, "view 2, in grey"))):
        places = [(r + k, c - k) for r, c in picks]
        ax.imshow(np.asarray(image.resize((240, 240), Image.LANCZOS)), extent=(14, 134, base, base + 120), interpolation="none", aspect="auto")
        for n in range(1, 4):
            ax.plot([14 + 30 * n] * 2, [base, base + 120], color="white", lw=1)
            ax.plot([14, 134], [base + 30 * n] * 2, color="white", lw=1)
        for (r, c), color in zip(places, colors):
            square(14 + 30 * c + 1.5, base + 90 - 30 * r + 1.5, 27, "none", ec=color, lw=3)
        text(74, base + 133, title)
        ax.add_patch(FancyBboxPatch((160, base - 14), 58, 148, boxstyle="round,pad=0,rounding_size=4", fc="#dde2e9", ec="none"))
        text(189, base + 60, r"$f_{\theta}$", 17)
        for r in range(4):
            for c in range(4):
                square(244 + 22 * c, base + 82 - 22 * r, 22, colors[places.index((r, c))] if (r, c) in places else cell)
    text(189, 400, "encoder")
    line([(189, 184), (189, 234)], True)
    text(224, 209, "same\nweights", 12)

    # the three patches from each view, and every pair of them compared
    arrow((343, 314), (386, 314))
    arrow((343, 104), (482, 104))
    for color, y, x in zip(colors, row_y, col_x):
        square(404, y - 11, 22, color)
        square(x - 11, 93, 22, color)
        arrow((432, y), (476, y), True)
        arrow((x, 121), (x, 244), True)
    for i, y in enumerate(row_y):
        for j, x in enumerate(col_x):
            square(x - 20, y - 20, 40, colors[i] if i == j else "#e9ecf0", lw=1.5)
    text(415, 384, "$z_i$", 15)
    text(626, 104, r"$z^{\prime}_j$", 15)
    text(546, 390, r"$z_i \cdot z^{\prime}_j$", 15)
    save("still/views.svg")


# 5. flame graphs: the guide's own list, then two lists on one scale
def stack(ax, boxes, x, y, per, size=10, h=19):
    """per is how far across one millisecond goes. A box gets its time only if there is room."""
    for name, row, start, time, fill, ink in boxes:
        fill = matplotlib.colors.to_hex(hsl(fill)) if fill.startswith("hsl") else fill
        ax.add_patch(Rectangle((x + per * start, y + h * row), per * time, h, fc=fill, ec="white", lw=1))
        words = ax.text(x + per * (start + time / 2), y + h * (row + 0.5) - 0.5, f"{name}  ${time:.1f}$ ms", ha="center",
                        va="center", color=ink, fontsize=size)
        if "_" in name:  # LaTeX's text font has no underscore, its typewriter font does
            words.set_fontfamily("cmtt10")
        if words.get_window_extent().width * 100 / ax.figure.dpi + 8 > per * time:
            words.set_text(name)


def hsl(text):
    """The page's hsl(232 75% 88%) as red, green and blue"""
    hue, saturation, light = (float(v.strip("%")) for v in text[4:-1].split())
    return colorsys.hls_to_rgb(hue / 360, light / 100, saturation / 100)


def blank(h):
    ax = plt.figure(figsize=(7, h / 100)).add_axes([0, 0, 1, 1], xlim=(0, 700), ylim=(0, h))
    ax.axis("off")
    return ax


def one_flame():
    boxes = flame(flame_block())
    ax = blank(98)
    stack(ax, boxes, 0, 1, 700 / boxes[0][3])
    save("flame/flame.svg")


BEFORE = """
batch 31.3
  load 2.6
  upload 3.0
  beamform 24.5
    demod 1.9
    delays 2.0
    stall 1.7
    **interp** 10.2
      read 6.4
      blend 2.6
    **sum** 6.2
      read 3.9
    compound 2.5
  save 1.2
"""


def two_flames():
    before = flame(BEFORE, lost=["stall"])
    after = [box for box in flame(flame_block()) if box[0] != "filter"]  # too narrow for its name at this scale
    old, new = before[0][3], after[0][3]
    per = 700 / old
    ax = blank(217)
    ax.text(0, 206, "(a) two kernels", va="center")
    stack(ax, before, 0, 118, per, size=8.6)
    ax.text(0, 88, "(b) one kernel", va="center")
    stack(ax, after, 0, 1, per, size=8.6)
    ax.plot([per * new] * 2, [4, 114], color=GREY, lw=0.7, ls=(0, (2, 2)))
    ax.annotate("", (700, 10.5), (per * new + 3, 10.5),
                arrowprops=dict(arrowstyle="<->", lw=0.8, color=INK, shrinkA=0, shrinkB=0, mutation_scale=8))
    ax.text((per * new + 700) / 2, 24, f"${old - new:.1f}$ ms saved", ha="center", va="center")
    save("flame/flames.svg")


if __name__ == "__main__":
    method()
    views()
    experiment()
    matrices()
    one_flame()
    two_flames()
