"""Draws the figures of this post, with the guide's tools in ../figures/moving.py.

    python3 posts/beamforming-kernel/figures.py das race stages symmetry operations overlap settings speedups     everything but the two below
    ~/echobubbles/.venv/bin/python posts/beamforming-kernel/figures.py svd detect

The second line draws the tissue filter and the cutoff, which read the recordings in ~/echobubbles.
operations and overlap read the recordings of the GPU in ~/echobubbles/traces, and race and settings the results in ~/echobubbles/sweeps.
"""
import sys, io, re, csv, json, math, base64, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent/"figures"))
import moving
from moving import Fig, INK, GREY, BAR, BLUE, EASE, num
moving.place = lambda name: HERE/name                 # the guide's tools, but this post's folder

PHONE = "@media (max-width: 480px) { text { font-size: 21px; } .head { text-anchor: end; transform: translateX(%spx); } }"


def das():
    """Delay and sum for a pixel on a bubble, then for an empty one.
    Real: the speed of sound, the width of a row of sensors, and the bubble's place (from Aleph's tracks).
    Drawn: the echoes and their noise. The two sums are added up from what is drawn."""
    C, F0 = 1.6, 2.0                                  # mm per microsecond, MHz
    XS = np.linspace(-13.83, 13.83, 9)                # nine sensors, spread over a row of 134
    BUBBLE, EMPTY = (3.83, 32.47), (-5.5, 31.6)       # sideways, depth in mm
    tau = lambda p: p[1]/C+np.hypot(XS-p[0], p[1])/C  # out to the pixel, and back to every sensor
    tb, te = tau(BUBBLE), tau(EMPTY)

    T, ASK, L1, L2 = 13.2, 4.8, 6.3, 9.3              # seconds: the loop, the delays appear, shift for the bubble, for the empty pixel
    F = Fig(600, 322, T)
    MM, OX, OY = 6.3, 96, 30                          # the scene: pixels per mm, middle of the probe, its face
    sx, sy = (lambda x: OX+MM*x), (lambda z: OY+MM*z)
    TX, TW, US = 262, 338, 43                         # the traces: left edge, width, pixels per microsecond
    row = lambda i: 38+25*i
    w0 = tb.min()-1.9                                 # the moment at the left edge of the traces
    at = lambda t: TX+US*(t-w0)
    line, go, hit = TX+US*3.9, .6, 2.5                # where traces get lined up; the pulse leaves; it reaches the bubble
    k = (hit-go)/(BUBBLE[1]/C)                        # seconds of film per microsecond
    F.begin(); F.add('<g transform="translate(0 4)">')

    # the scene
    F.add(f'<clipPath id="scene"><rect x="0" y="{OY}" width="{2*OX}" height="{num(MM*36.5)}"/></clipPath>')
    F.rect(0, sy(3.5), 2*OX, MM*5, "#ececec", 0); F.text(4, sy(3.5)+21, "skull", "soft")
    F.add('<g clip-path="url(#scene)">')
    down = F.anim([(0, "transform: none; opacity: 0;"), (go-.05, "transform: none; opacity: 0;"), (go, "transform: none; opacity: 1;"), (hit, f"transform: translateY({num(MM*BUBBLE[1])}px); opacity: 1;"), (hit+.3, f"transform: translateY({num(MM*BUBBLE[1]+33)}px); opacity: 0;"), (T, "opacity: 0;")], "linear")
    F.add(f'<line x1="{num(sx(-13.9))}" x2="{num(sx(13.9))}" y1="{OY}" y2="{OY}" stroke="{GREY}" stroke-width="2.5" class="{down}"/>')
    reach = 39; out = hit+k*reach/C                   # the echo is a circle that grows to this many mm
    grow = F.anim([(0, "transform: scale(0); opacity: 0;"), (hit, "transform: scale(0); opacity: 1;"), (round(out, 2), "transform: scale(1); opacity: 1;"), (round(out+.3, 2), "transform: scale(1.1); opacity: 0;"), (T, "transform: scale(1.1); opacity: 0;")], "linear")
    F.add(f'<circle cx="{num(sx(BUBBLE[0]))}" cy="{num(sy(BUBBLE[1]))}" r="{num(MM*reach)}" fill="none" stroke="{BLUE}" stroke-width="2" vector-effect="non-scaling-stroke" style="transform-origin: {num(sx(BUBBLE[0]))}px {num(sy(BUBBLE[1]))}px" class="{grow}"/></g>')
    for x in XS: F.rect(sx(x)-7, OY-9, 14, 8, GREY, 1)
    F.text(0, 14, "sensors")
    F.add(f'<circle cx="{num(sx(BUBBLE[0]))}" cy="{num(sy(BUBBLE[1]))}" r="4.5" fill="{INK}"/>')
    F.text(sx(BUBBLE[0])+10, sy(BUBBLE[1])+18, "bubble")
    for p, shown in ((BUBBLE, F.between(ASK, L2-.3)), (EMPTY, F.fade(L2, .25))):      # the pixel being asked about, and its way back
        F.add(f'<g class="{shown}">'+"".join(f'<line x1="{num(sx(p[0]))}" y1="{num(sy(p[1]))}" x2="{num(sx(x))}" y2="{OY}" stroke="{BLUE}" stroke-width=".8" opacity=".55"/>' for x in XS)+
              f'<rect x="{num(sx(p[0])-8)}" y="{num(sy(p[1])-8)}" width="16" height="16" fill="none" stroke="{BLUE}" stroke-width="2"/></g>')

    # the traces
    for shown, words in ((F.between(.2, ASK-.3), "what each sensor hears"), (F.between(ASK, L1), "when this pixel's echo should arrive"),
                         (F.between(L1+.3, L2-.3), "shifted to line them up"), (F.fade(L2, .25), "the same for a pixel with nothing in it")):
        F.text(TX, 14, words, "head "+shown)
    F.add(f'<clipPath id="win"><rect x="{TX}" y="20" width="{TW}" height="{row(8)-6}"/></clipPath><g clip-path="url(#win)">')
    rng = np.random.default_rng(4); ts = np.arange(-9, 17, .04); wave = []
    for i in range(9):
        t = w0+ts-tb[i]; noise = np.convolve(rng.normal(size=len(ts)+8), np.hanning(9), "same")[4:-4]*.05
        v = np.exp(-2.896*t*t)*np.cos(2*math.pi*F0*t)+noise; wave.append(v)
        a, b = (f"transform: translateX({num(line-at(d[i]))}px);" for d in (tb, te))
        c = F.anim([(0, "transform: none;"), (L1, "transform: none;"), (L1+1, a), (L2+.5, a), (L2+1.5, b), (T, b)], EASE)
        F.add(f'<g class="{c}"><path d="M'+"L".join(f"{num(TX+US*t, 1)} {num(row(i)-10*y, 1)}" for t, y in zip(ts, v))+f'" fill="none" stroke="{INK}" stroke-width="1.2"/>'+
              "".join(f'<circle cx="{num(at(d[i]))}" cy="{row(i)}" r="3.6" fill="{BLUE}" stroke="#fff" stroke-width="1.2" class="{shown}"/>' for d, shown in ((tb, F.between(ASK, L2+.2)), (te, F.fade(L2+.2, .25))))+"</g>")
    off = f"transform: translateX({TW+4}px);"         # a cover slides off as the echoes come in
    F.add(f'<g class="{F.anim([(0, "transform: none;"), (round(go+k*w0, 2), "transform: none;"), (round(go+k*(w0+TW/US), 2), off), (T, off)], "linear")}"><rect x="{TX-2}" y="18" width="{TW+4}" height="240" fill="#fff"/>'+
          "".join(f'<line x1="{TX}" x2="{TX+TW}" y1="{row(i)}" y2="{row(i)}" stroke="{BAR}"/>' for i in range(9))+"</g></g>")
    F.add(f'<line x1="{num(line)}" x2="{num(line)}" y1="24" y2="306" stroke="{BLUE}" stroke-width="1" class="{F.fade(L1+.2, .25)}"/>')

    # the sums
    base = 284; F.text(TX-8, base+5, "sum", "end "+F.fade(L1-.2))
    for d, shown, color, words, cls in ((tb, F.between(L1+1.1, L2+.3), BLUE, "they add up", "hot"), (te, F.fade(L2+1.7, .25), GREY, "they mostly cancel", "soft")):
        u = np.arange(-3.9, TW/US-3.9, .04); s = sum(np.interp(u+q, w0+ts, v) for q, v in zip(d, wave))/9
        print(f"das: {words}: {abs(np.interp(0, u, s)):.2f} of what nine perfect echoes would give")
        F.add(f'<g class="{shown}"><path d="M'+"L".join(f"{num(line+US*t, 1)} {num(base-24*y, 1)}" for t, y in zip(u, s))+f'" fill="none" stroke="{color}" stroke-width="2"/>')
        F.text(600, base-14, words, cls+" end clear"); F.add("</g>")
    F.add("</g>"); F.end()
    F.css.append(".clear { stroke: #fff; stroke-width: 6px; stroke-linejoin: round; paint-order: stroke; }")      # the line stops around these words
    F.css.append(PHONE % TW)
    F.css.append("@media (prefers-reduced-motion: reduce) { * { animation-play-state: paused !important; animation-delay: -8.5s !important; } }")
    F.save("delay-and-sum.svg", "Delay and sum for two pixels. The speed of sound, the width of the row of sensors and the bubble's place are real;\n       the echoes are drawn. The sums are added up from the traces.")


ECHO = pathlib.Path.home()/"echobubbles"
NEWEST = 151                                                                 # the frame that svd and detect show, in the middle slice of recording 0


def packed(a, kind, **how):
    """An array as a picture that fits in the page"""
    from PIL import Image
    b = io.BytesIO(); Image.fromarray(a).save(b, kind, **how); return f"data:image/{kind.lower()};base64,"+base64.b64encode(b.getvalue()).decode()

def decibels(m, top, span=22): return (255*np.clip(1+20*np.log10(m/top+1e-9)/span, 0, 1)).astype("uint8")

def fill(name, data):
    """Puts the numbers on the `const data` line of a page"""
    page = HERE/name; line = f"  const data = {json.dumps(data, separators=(',', ':'))};"
    text, n = re.subn(r"^  const data = .*;$", lambda _: line, page.read_text("utf-8"), flags=re.M); assert n == 1
    page.write_text(text, "utf-8"); return f"{page.stat().st_size//1024} KB"


def svd():
    """The strongest patterns taken out of 64 frames: works out the pictures and fills in the data line of tissue-filter.html.
    Aleph's beamformed images of the middle slice of recording 0, and the bubbles they tracked within 0.9 mm of it."""
    import h5py
    from PIL import Image
    N, CUTS, LINE = 64, 31, 1.2                                              # frames in the window, places the cut can be, where the line is (mm); a tracked bubble is on it
    with h5py.File(ECHO/"reference_y0_acq0.h5", "r") as f:
        w = f["compound_image"][NEWEST-N+1:NEWEST+1, 0]; x, z = f["grid/x"][0, 0]*1e3, f["grid/z"][:, 0, 0]*1e3
    _, h, wide = w.shape; col = int(abs(x-LINE).argmin()); M = w.reshape(N, -1).T.astype(np.complex128)    # M: pixels by frames
    ev, V = np.linalg.eigh((M.conj().T@M)); s, V = np.sqrt(np.maximum(ev[::-1], 0)), V[:, ::-1]; US, VH = M@V, V.conj().T
    on = np.arange(h)*wide+col; assert np.allclose(US[on]@VH, M[on], atol=1e-6*abs(M).max())
    pics = [abs(US[:, c:]@VH[c:, -1]).reshape(h, wide) for c in range(CUTS)]; mats = [abs(US[on][:, c:]@VH[c:]) for c in range(CUTS)]
    top = lambda m: np.quantile(m, .9995)
    def grey(m, quality): return packed(decibels(m, top(m)), "WEBP", quality=quality, method=6)
    def blue(m, axis):                                                       # each pattern on its own scale
        v = np.clip(m/np.quantile(m, .99, axis=axis, keepdims=True), 0, 1); stops = np.array([[255, 255, 255], [195, 203, 245], [47, 69, 216], [20, 31, 107]])
        rgb = np.stack([np.interp(v, np.linspace(0, 1, 4), stops[:, k]) for k in range(3)], -1).astype("uint8")
        return packed(np.asarray(Image.fromarray(rgb).quantize(24).convert("RGB")), "WEBP", lossless=True, method=6)
    t = np.load(ECHO/"reference_tracks_acq0.npz"); p, seen = t["positions"], (t["frames"] == NEWEST)&(abs(t["positions"][:, 1]) < .9)
    share = lambda v, a: round(float((v-a[0])/(a[-1]-a[0])*100), 2)
    data = dict(line=round((col+.5)/wide*100, 2), marks=[[share(a, x), share(c, z)] for a, _, c in p[seen]], bars=[round(float(100*(1+np.log10(v/s[0])/5)), 1) for v in s[:30]],
                gain=[f"{float(f'{top(pics[0])/top(m):.2g}'):,.0f}" for m in pics], u=blue(abs(US[on]/s), 0), v=blue(abs(VH), 1), mats=[grey(m, 70) for m in mats], pics=[grey(m, 50) for m in pics])
    print(f"svd: {len(data['marks'])} tracked bubbles, brightened {data['gain'][13]} times after 13,", fill("tissue-filter.html", data))


def detect():
    """Which spots are bubbles: scores the spots of one slice as algo.py in echobubbles does, and fills in the data line of detection.html."""
    import h5py
    from PIL import Image
    from scipy.ndimage import gaussian_filter, gaussian_filter1d, maximum_filter
    SHOWN, STEP, NEAR, HALF = 1002, 6, 16, 7                                 # scores on the curve, scores between places the cutoff can be, close-ups, half their width in pixels
    with h5py.File(ECHO/"reference_y0_acq0.h5", "r") as f:
        w = f["compound_image"][:NEWEST+1, 0]; x, z = f["grid/x"][0, 0]*1e3, f["grid/z"][:, 0, 0]*1e3
    frames = w.reshape(len(w), -1).astype(np.complex128); G = frames@frames.conj().T; found = []; mean = square = None
    for k in range(23, NEWEST+1):                                            # the filter starts once it has 24 frames
        lo = max(0, k-63); n = k+1-lo; u = np.linalg.eigh(G[lo:k+1, lo:k+1])[1][:, :n-round(13*n/64)]
        image = abs((u[-1]@u.conj().T)@frames[lo:k+1]).reshape(w.shape[1:]); s = gaussian_filter(image, 1); lit = s[s > 0]     # the corners of the picture are empty
        mean, square = (lit.mean(), (lit**2).mean()) if mean is None else (.95*mean+.05*lit.mean(), .95*square+.05*(lit**2).mean())
        score = (s-mean)/np.sqrt(square-mean**2); spots = np.argwhere((score == maximum_filter(score, 5))&(score > 2)); found.append((spots, score[tuple(spots.T)]))
    pool = np.sort(np.concatenate([s for _, s in found[-64:]]))[::-1]; n = len(pool)
    bend = np.gradient(np.gradient(gaussian_filter1d(pool, max(1, n//100)))); rule = n//20+int(np.argmax(bend[n//20:]))     # the sharpest bend after the top 5%
    spots, score = found[-1]; order = np.argsort(-score); spots, score = spots[order], score[order]; kept = int((score >= pool[rule]).sum())
    assert rule+1 == round((rule+1)/STEP)*STEP, "the cutoff is not one of the places the line can be"
    curve = pool[np.r_[0, np.arange(STEP, SHOWN+1, STEP)-1]]                 # with the line at i, the i*STEP highest scores are kept
    t = np.load(ECHO/"reference_tracks_acq0.npz"); p = t["positions"]; p = p[(abs(t["frames"]-NEWEST) <= 3)&(abs(p[:, 1]) < 2)]
    close = [bool((np.hypot(p[:, 0]-x[c], p[:, 2]-z[r]) < .75).any()) for r, c in spots]                                     # near one of Aleph's, as in the post
    share = lambda v, a: round(float((v-a[0])/(a[-1]-a[0])*100), 2); top = np.quantile(image, .9995); edge = np.pad(image, HALF)
    strip = np.concatenate([edge[r:r+2*HALF+1, c:c+2*HALF+1] for r, c in spots[:NEAR]], 1); strip = Image.fromarray(decibels(strip, top))
    data = dict(rule=(rule+1)//STEP, all=len(spots), end=f"{round(SHOWN, -3):,}th of {n:,}", curve=[round(float(v), 3) for v in curve],
                spots=[[share(x[c], x), share(z[r], z), round(float(v), 3), int(a), round(float((pool > v).sum()/SHOWN*100), 2)] for (r, c), v, a in zip(spots, score, close) if v >= curve[-1]],
                near=packed(np.asarray(strip.resize((strip.width*3, strip.height*3), Image.BICUBIC)), "WEBP", quality=70, method=6), frame=packed(decibels(image, top), "WEBP", quality=55, method=6))
    print(f"detect: cutoff {pool[rule]:.2f} keeps {rule+1} of {n} scores and {kept} of {len(spots)} spots, {sum(close[:kept])} near one of Aleph's,", fill("detection.html", data))


def symmetry():
    """Slice 3 and its mirror image, and the distance from every slice to every row of sensors. The positions are the scanner's, in mm."""
    ROWS, SLICES = (np.arange(8)-3.5)*1.664, np.linspace(-6.656, 6.656, 13)  # every other one of the 25 slices
    DEEP, ONE = 14, 2                                                        # the pixel, straight below a row's middle; slice 3 counts as 2 from 0
    far = np.hypot(SLICES[:, None]-ROWS, DEEP); assert np.allclose(far, far[::-1, ::-1])
    F = Fig(600, 350, 1); SOFT = "#8b919c"

    # (a) the two slices
    MM, CX, TOP = 17, 124, 50; X = lambda y: CX+MM*y; LOW = TOP+MM*DEEP; END = LOW+34
    def line(x1, y1, x2, y2, color, w=1, more=""): F.add(f'<line x1="{num(x1)}" y1="{num(y1)}" x2="{num(x2)}" y2="{num(y2)}" stroke="{color}" stroke-width="{w}"{more}/>')
    F.text(CX, 16, "(a) 8 rows of sensors", "mid")
    for i, r in enumerate(ROWS): F.rect(X(r)-9, TOP-8, 18, 8, GREY, 1); F.text(X(r), TOP-14, i+1, "mid soft")
    for s in SLICES: line(X(s), TOP+6, X(s), END, "#dfe1e6")
    line(CX, TOP+2, CX, END, INK, more=' stroke-dasharray="3 4"')
    for s, color, cls, at in ((ONE, BLUE, "hot", -22), (12-ONE, SOFT, "end soft", 22)):  # at: keeps the names clear of 1 and 13
        for r in ROWS: line(X(SLICES[s]), LOW, X(r), TOP, color, 1.4)
        line(X(SLICES[s]), TOP+6, X(SLICES[s]), END, color, 2.5); F.rect(X(SLICES[s])-5, LOW-5, 10, 10, "#fff", 0, extra=f' stroke="{color}" stroke-width="2"')
        F.text(X(SLICES[s])+at, END+20, f"slice {s+1}", f"{cls} name")
    for s in (0, 6, 12): F.text(X(SLICES[s]), END+20, s+1, "mid soft small")

    # (b) every distance; the kernel works out the blue ones
    LEFT, W, H = 306, 22, 27.5
    def shade(v, color): u = .1+.9*(v-far.min())/(far.max()-far.min()); return "#"+"".join(f"{round(255+(c-255)*u):02x}" for c in color)
    F.text(LEFT-4, 16, "(b) distances")
    for s in range(13):
        for r in range(8): F.rect(LEFT+W*s, TOP+H*r, W-1.5, H-1.5, shade(far[s, r], (47, 69, 216) if s < 6 or (s == 6 and r < 4) else (70, 74, 82)), 0)
    for r in range(8): F.text(LEFT-10, TOP+H*r+19, r+1, "mid soft")
    for s, cls in ((0, "small"), (ONE, ""), (6, "small"), (12-ONE, ""), (12, "small")): F.text(LEFT+W*(s+.5)-.75, TOP-8, s+1, f"mid soft {cls}")
    for s in (ONE, 12-ONE): F.rect(LEFT+W*s-2, TOP-2, W+2.5, 8*H+2.5, "none", 0, extra=f' stroke="{INK}" stroke-width="1.5"')
    F.text(LEFT+W*3, TOP+8*H+24, "worked out", "mid hot"); F.text(LEFT+W*10, TOP+8*H+24, "reused", "mid soft")
    F.css.append(".small { font-size: 12px; }"); F.css.append("@media (max-width: 480px) { text { font-size: 19px; } .name { font-size: 17px; } .small { font-size: 14px; } }")
    F.save("symmetry.svg", "A slice, its mirror image, and the distances they share, for a pixel 14 mm deep.")
    blue = 6*8+4; print(f"symmetry: {blue} of {far.size} distances are worked out, from {far.min():.1f} to {far.max():.1f} mm")


def operations():
    """Everything the GPU did for detection in one frame, before and after the rewrite, from two PyTorch profiler recordings"""
    def detection(name):                                                     # [(start, length, name)] in ms
        ev = json.loads((ECHO/"traces"/name).read_text())["traceEvents"]
        gpu = sorted((e for e in ev if e.get("ph") == "X" and e.get("cat") in ("kernel", "gpu_memcpy", "gpu_memset")), key=lambda e: e["ts"])
        n = len(gpu)//5; gpu = gpu[2*n:3*n]                                  # the third of the five frames
        sums = [i for i, e in enumerate(gpu) if e["name"].startswith("weighted_sum")]  # the filter ends with one; the fine patch starts right before another
        ops = gpu[sums[0]+1:sums[1]-1 if len(sums) > 1 else n]
        return [((e["ts"]-ops[0]["ts"])/1e3, e["dur"]/1e3, e["name"]) for e in ops]
    before, after = detection("1_early_4c87572.json"), detection("2_first_round_ab42410.json")
    long = lambda ops: max(a+d for a, d, _ in ops)
    KERNELS = {"smooth_stats_kernel": ("smoothing", "#9aa8ff"), "plane_stats_kernel": ("background", "#16247f"), "peak_list_kernel": ("scoring", BLUE)}
    REST = "#b9bdc6"; F = Fig(600, 166, 1); K = 600/long(before)
    def strip(y, title, ops, color, thin=.9):
        F.text(0, y, title); F.rect(0, y+10, long(ops)*K, 44, "#f1f2f4", 0)
        for a, d, name in sorted(ops, key=lambda o: o[2] in KERNELS):        # the three kernels go on top
            w = max(d*K, 3 if name in KERNELS else thin); F.rect(min(a*K, long(ops)*K-w), y+10, w, 44, color(name), 0)
    found = [name for *_, name in before].index("cupy_getitem_mask")+1       # the spots are listed; the cutoff and the positions come after
    before = [(a, d, "replaced" if i < found else name) for i, (a, d, name) in enumerate(before)]
    strip(16, "(a) before", before, lambda name: BLUE if name == "replaced" else REST)
    strip(106, "(b) after", after, lambda name: KERNELS[name][1] if name in KERNELS else REST)
    for i, (name, color) in enumerate([*KERNELS.values(), ("the rest", REST)]):
        x, y = 250+170*(i//2), 131+24*(i%2); F.rect(x, y-11, 12, 12, color, 0); F.text(x+20, y, name, "soft")
    F.css.append("@media (max-width: 480px) { text { font-size: 21px; } }")
    F.save("operations.svg", "What the GPU did for detection in one frame, before and after the rewrite. Recorded with the PyTorch profiler.")
    for name, ops in (("before", before), ("after", after)): print(f"operations: {name} {len(ops)} ({sum(n in KERNELS or n == 'replaced' for *_, n in ops)} blue), {long(ops):.2f} ms long, busy for {sum(d for _, d, _ in ops):.2f} ms", {name: f"{d*1e3:.0f} us" for _, d, name in ops if name in KERNELS})


def overlap():
    """Four frames on the GPU, one at a time and overlapping, from two PyTorch profiler recordings: fills in the data line of overlap.html"""
    END = 16.6                                                               # ms to show, until frame 3 is done in both
    NEW = ("cupy_mean", "cupy_subtract__complex64", "upsample_kernel", "cupy_copy__float32_float32", "das_grid_kernel")  # the frame that just came in
    def run(name, ahead):
        ev = json.loads((ECHO/"traces"/name).read_text())["traceEvents"]
        gpu = sorted((e for e in ev if e.get("ph") == "X" and e.get("cat") in ("kernel", "gpu_memcpy", "gpu_memset")), key=lambda e: e["ts"])
        call, arrived, ops, filtered = -1, [], [], True
        for e in gpu:
            arrives = "HtoD" in e["name"] and e["dur"] > 100                 # the raw frame is the only big copy
            if arrives: call += 1; arrived.append(e["ts"]); filtered = False
            new = arrives or e["name"].startswith(NEW)                       # step_ahead does these for the new frame and the rest for the one before
            step = 1 if e["name"].startswith(("das", "cupy_copy__float32")) else 0 if new else 3 if filtered else 2  # copy in, beamform, filter, detect
            ops.append([call if new or not ahead else call-1, step, e["ts"], e["dur"]])
            filtered = filtered or e["name"].startswith("weighted_sum")
        ops = [[f, s, round((a-arrived[1])/1e3, 3), round(d/1e3, 3)] for f, s, a, d in ops if a >= arrived[1]]
        blocks = []                                                          # one per step, split where the GPU turns to another frame or waits for the CPU
        for f, s, a, d in ops:
            last = next((b for b in reversed(blocks) if b[0] == f), None)
            if last and last[1] == s and a-last[3] < .4 and not any(g != f and last[3] <= t < a for g, _, t, _ in ops): last[3] = max(last[3], round(a+d, 3))
            else: blocks.append([f, s, a, round(a+d, 3)])
        busy = sum(min(a+d, END)-a for _, _, a, d in ops if a < END); print(f"overlap: {name} idle {1-busy/END:.0%}, {len(blocks)} blocks, frames", {f: (min(b[2] for b in blocks if b[0] == f), max(b[3] for b in blocks if b[0] == f)) for f in (1, 2, 3, 4)})
        return dict(ops=[[f, a, d] for f, _, a, d in ops if a < END], blocks=[b for b in blocks if b[0] < 5])
    print("overlap.html", fill("overlap.html", dict(end=END, runs=[run("7_one_frame_at_a_time_step.json", False), run("5_even_pieces_step_ahead.json", True)])))


def settings():
    """Found for 30 settings of the filter, on the 20 recordings they were tried on and the 10 kept aside: fills in the data line of filter-settings.html"""
    import csv
    LENGTHS, WINDOWS, AT64 = (5, 6, 7, 8, 10, 12, 14, 17, 20), (32, 48, 64, 80, 96), (8, 10, 13, 16, 19, 22)
    removed = [[round(c*w/64) for c in AT64] for w in WINDOWS]
    sums = {}                                                                # track points added up over recordings, for each shortest track allowed
    for r in csv.DictReader(open(ECHO/"sweeps"/"filter.csv")):
        if r["setup"] == "grid" and r["from_frame"] == "96":
            at = sums.setdefault((r["part"], int(r["window"]), int(r["removed"])), np.zeros((len(LENGTHS), 4)))
            at[LENGTHS.index(int(r["min_track_length"]))] += [float(r[k] or 0) for k in ("their_points_found", "their_points", "our_points_near", "our_points")]
    def found(at, near=.8):                                                  # percent found once short tracks are dropped until 80% of ours is near theirs
        f, n = at[:, 0]/at[:, 1], at[:, 2]/np.maximum(at[:, 3], 1)
        i = next((i for i, v in enumerate(n) if v >= near), None)
        return 0. if i is None else 100*f[0] if i == 0 else 100*(f[i-1]+(near-n[i-1])/(n[i]-n[i-1])*(f[i]-f[i-1]))
    table = [[[round(float(found(sums[part, w, c])), 3) for c in cs] for w, cs in zip(WINDOWS, removed)] for part in ("pool", "locked")]
    size = fill("filter-settings.html", dict(windows=WINDOWS, removed=removed, share=[round(100*c/64) for c in AT64], found=table))
    print(f"filter-settings.html {size}; 64 frames and 13: {table[0][2][2]:.1f} and {table[1][2][2]:.1f}; 96 and 15: {table[0][4][1]:.1f} and {table[1][4][1]:.1f}")


def race():
    """CuPy and Triton filling in the same slice, which is taken from tissue-filter.html.
    Real: the times, and CuPy's 2,048 pixels at a time. Worked out, not measured: the 40 arrays that das_gpu in gpu.py at
    commit 4c87572 makes, 6.3 GB over the 10,626 pixels, and the 8 bytes per pixel that the Triton kernel writes."""
    mean = {r["version"]: float(r["mean"]) for r in csv.DictReader(open(ECHO/"sweeps/rerun.csv")) if r["what"] == "beamform one slice"}
    cupy, triton = mean["cupy, vectorized"], mean["triton, simple"]
    picture = json.loads(re.search(r"^  const data = (.*);$", (HERE/"tissue-filter.html").read_text(encoding="utf-8"), re.M)[1])["pics"][0]
    T, LEAD, SLOW, PW, PH, TOP, BLANK = 13, .5, 10/cupy, 285, 160, 44, "#f1f2f4"   # SLOW: seconds of film per ms, so CuPy takes 10 s
    bands = [min(1, 2048*(i+1)/10626) for i in range(6)]
    F = Fig(600, 262, T)
    F.add(f'<defs><image id="slice" width="{PW}" height="{PH}" preserveAspectRatio="none" href="{picture}"/></defs>'); F.begin()
    def side(x, name, how, wrote):
        F.text(x, 16, name); F.text(x, 36, how, "soft"); F.add(f'<use href="#slice" x="{x}" y="{TOP}"/>'); F.rect(x, TOP+PH+10, PW, 6, BAR, 0); F.text(x, TOP+PH+38, wrote, "soft")
    def cover(x, a, b, cls): F.rect(x-.5, TOP+PH*a, PW+1, PH*(b-a)+(1 if b < 1 else .5), BLANK, 0, cls)   # a little over, so that no edge of the picture shows
    def bar(x, frames): F.rect(x, TOP+PH+10, PW, 6, BLUE, 0, F.anim([(s, f"transform: scaleX({v});") for s, v in frames], "linear"), f' style="transform-origin: {x}px 0"')

    side(0, "CuPy", "2,048 pixels at a time", "40 steps, 6.3 GB written")
    F.strip(PW, 16, 90, [f"{cupy*i/300:.1f} ms" for i in range(301)], LEAD, LEAD+cupy*SLOW)
    fills, done = [(0, 0), (LEAD, 0)], 0
    for b in bands:
        at = LEAD+cupy*b*SLOW; cover(0, done, b, F.fade(at, .15, down=True)); fills += [(round(at-.01, 2), 1), (round(at, 2), int(b == 1))]; done = b
    bar(0, fills+[(T, 1)])

    x, end = 315, LEAD+triton*SLOW
    side(x, "Triton", "many small blocks at once", "1 kernel, 85 KB written")
    F.text(x+PW, 16, f"{triton:.2f} ms", "end "+F.fade(end, .1)); cover(x, 0, 1, F.fade(LEAD, triton*SLOW, down=True)); bar(x, [(0, 0), (LEAD, 0), (round(end, 2), 1), (T, 1)])
    F.end(); F.css.append("@media (max-width: 480px) { text { font-size: 19px; } .soft { font-size: 16px; } }")
    F.css.append("@media (prefers-reduced-motion: reduce) { * { animation-play-state: paused !important; animation-delay: -5s !important; } }")
    F.save("race.svg", f"Beamforming one slice with CuPy and with Triton, {1000*SLOW:.0f} times slower than real. The times are measured.")


def stages():
    """Where the time of a frame goes in four versions: lists like the guide's ```flame blocks, where ** is what the next part cuts.
    The times are in the logs of each version, in ~/echobubbles/thread_export/Echobubbles_Algo_Build_Progress_Review.full.md:
    (a) lines 11677 to 11684, its fine patch being what that leaves of the 33.57 ms on line 11674, (b) 12871 to 12881,
    (c) 13827 and 13828, (d) 16357. Not in those: launching and waiting, which is detection less the GPU's own work: 0.6 ms in (c), and in (d) the 0.42 ms that operations() adds up.
    "other" is the upload, and from (c) on also the positions."""
    VERSIONS = [("first full version", "33.6", """
one frame 33.57
  beamforming 15.53
    image 12.03
    fine patch 3.50
  filtering 8.75
    **eigenvectors** 5.33
    matrix 2.27
    removal 1.15
  detection 8.14
  other 1.15"""), ("after Removing Waste", "20.2", """
one frame 20.64
  beamforming 12.18
    **image** 8.80
    **fine patch** 3.38
  filtering 3.46
    eigenvectors 0.76
    matrix 2.02
    removal 0.68
  detection 4.09
  other 0.91"""), ("after Trading Accuracy for Speed", "9.8", """
one frame 10.3
  beamforming 3.9
    image 3.9
  filtering 2.1
    eigenvectors 0.6
    matrix 1.1
    removal 0.4
  detection 2.9
    **launching, waiting** 2.3
  other 1.4"""), ("after Rewriting Detection", "7.2", """
one frame 7.95
  beamforming 3.31
    image 3.31
  filtering 1.96
    eigenvectors 0.53
    matrix 1.03
    removal 0.40
  detection 1.36
    launching, waiting 0.94
  other 1.32""")]
    NOTES = {"one frame": "The parts were timed one by one, so they add up to a little more.",
             "beamforming": "Turns the readings into an image.",
             "image": "It skips sensors that add nothing, then approximates sines and cosines and uses 13 slices instead of 25.",
             "fine patch": "It moved positions by less than 0.1 mm.",
             "filtering": "Removes the tissue.",
             "eigenvectors": "Only the 13 that get removed, instead of all 64.",
             "matrix": "Saves the frame and compares it with the 63 before it.",
             "removal": "Takes the strongest patterns out of the image.",
             "detection": "A cutoff that never recompiles, then three Triton kernels.",
             "launching, waiting": "Only measured from (c) on. The rest of detection is the GPU working.",
             "other": "Copies the frame to the GPU, and from (c) on also refines the positions."}
    versions = []
    for name, frame, text in VERSIONS:
        boxes = moving.flame(text)
        for i, (_, row, start, time, *_) in enumerate(boxes):                # what is on top of a box fits on it
            inside = sum(b[3] for b in boxes if b[1] == row+1 and start-1e-6 <= b[2] < start+time-1e-6); assert inside <= time+.011, (name, boxes[i][0], inside, time)
        versions.append(dict(name=name, frame=frame, boxes=[[n, row, round(start, 3), time, int(color == BLUE)] for n, row, start, time, color, _ in boxes]))
    assert {b[0] for v in versions for b in v["boxes"]} == set(NOTES)
    print("stages.html", fill("stages.html", dict(versions=versions, gone=["fine patch"], notes=NOTES)))


def speedups():
    """Time per frame after each change, on a log axis. The numbers are the post's own, except 4.15: the version at 4.5 ms timed again with
    the laptop cooled down and on the high performance plan, like all that follow it (notes.md, "every step since 12-28, on high performance")."""
    STEPS = {"Initial GPU Implementation": [("first full version", "33.6"), ("fewer eigenvectors", "26.3"), ("skipped sensors", "20.2"), ("reduced precision", "14.4"), ("fewer slices", "9.8"), ("new detection", "7.2")],
             "Reaching Real Time": [("cheaper filter math", "6.2"), ("overlapping frames", "5.5"), ("new kernel", "4.4"), ("room for tracking", "4.1")],
             "Improving Accuracy": [("filter and detector", "4.5")],
             "Headroom": [("faster power plan", "4.15"), ("bigger head start", "3.96"), ("32-bit detector", "3.61"), ("cheaper launches", "3.30"), ("separate tracking", "3.10")]}
    LEFT, ROW, HEAD = 206, 23, 30; H = 68+HEAD*len(STEPS)+ROW*sum(map(len, STEPS.values()))
    F = Fig(600, H, 1); X = lambda ms: LEFT+336*math.log(ms/2.8)/math.log(40/2.8)
    def line(x1, y1, x2, y2, more): F.add(f'<line x1="{num(x1)}" x2="{num(x2)}" y1="{num(y1)}" y2="{num(y2)}" {more}/>')
    line(X(4.5), 24, X(4.5), H-30, f'stroke="{INK}" stroke-dasharray="3 4"'); F.text(X(4.5), 16, "4.5 ms, the next frame")
    for ms, label in ((3, "3 ms"), (5, "5"), (10, "10 ms"), (20, "20"), (30, "30 ms")): line(X(ms), 30, X(ms), H-30, 'stroke="#eceef1"'); F.text(X(ms), H-8, label, "mid soft")
    y, before, tracking = 24, None, False
    for group, steps in STEPS.items():
        y += HEAD; F.text(0, y-9, group)
        for name, label in steps:
            ms, mid = float(label), y+ROW/2; tracking |= name == "room for tracking"        # part of the frame from there on
            color = moving.RED if before and ms > before else BLUE if tracking and ms < 4.5 else "#8f949e"
            if before: line(X(before), mid, X(ms), mid, f'stroke="{color}" stroke-width="2" opacity=".35"')
            F.text(LEFT-12, mid+5, name, "end soft"); F.add(f'<circle cx="{num(X(ms))}" cy="{num(mid)}" r="5.5" fill="{color}"/>'); F.text(X(max(ms, before or ms))+11, mid+5, label, "soft")
            before = ms; y += ROW
    F.css.append(".soft { paint-order: stroke; stroke: #fff; stroke-width: 5px; stroke-linejoin: round; } @media (max-width: 480px) { text { font-size: 17.5px; } }")
    F.save("speedups.svg", "Time per frame after each change, against the 4.5 ms between frames.")


if __name__ == "__main__":
    figures = [das, svd, detect, race, stages, symmetry, operations, overlap, settings, speedups]
    names = sys.argv[1:] or [d.__name__ for d in figures]
    if wrong := set(names) - {d.__name__ for d in figures}:
        sys.exit("no such figure: " + ", ".join(sorted(wrong)))
    for draw in figures:
        if draw.__name__ in names:
            draw()
