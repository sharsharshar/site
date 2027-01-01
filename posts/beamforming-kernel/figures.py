"""Draws the figures of this post, with the guide's tools in ../figures/moving.py.

    python3 posts/beamforming-kernel/figures.py das                         delay and sum
    ~/echobubbles/.venv/bin/python posts/beamforming-kernel/figures.py svd  the tissue filter, which reads the recordings in ~/echobubbles
"""
import sys, io, re, json, math, base64, pathlib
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


def svd():
    """The strongest patterns taken out of 64 frames: works out the pictures and fills in the data line of tissue-filter.html.
    Aleph's beamformed images of the middle slice of recording 0, and the bubbles they tracked within 0.9 mm of it."""
    import h5py
    from PIL import Image
    ECHO = pathlib.Path.home()/"echobubbles"; N, CUTS, RANGE = 64, 31, 22    # frames in the window, places the cut can be, decibels from white to black
    NEWEST, LINE = 151, 1.2                                                  # the newest frame, and where the line is (mm); a tracked bubble is on it
    with h5py.File(ECHO/"reference_y0_acq0.h5", "r") as f:
        w = f["compound_image"][NEWEST-N+1:NEWEST+1, 0]; x, z = f["grid/x"][0, 0]*1e3, f["grid/z"][:, 0, 0]*1e3
    _, h, wide = w.shape; col = int(abs(x-LINE).argmin()); M = w.reshape(N, -1).T.astype(np.complex128)    # M: pixels by frames
    ev, V = np.linalg.eigh((M.conj().T@M)); s, V = np.sqrt(np.maximum(ev[::-1], 0)), V[:, ::-1]; US, VH = M@V, V.conj().T
    on = np.arange(h)*wide+col; assert np.allclose(US[on]@VH, M[on], atol=1e-6*abs(M).max())
    pics = [abs(US[:, c:]@VH[c:, -1]).reshape(h, wide) for c in range(CUTS)]; mats = [abs(US[on][:, c:]@VH[c:]) for c in range(CUTS)]
    top = lambda m: np.quantile(m, .9995)
    def packed(a, kind, **how):
        b = io.BytesIO(); Image.fromarray(a).save(b, kind, **how); return f"data:image/{kind.lower()};base64,"+base64.b64encode(b.getvalue()).decode()
    def grey(m, quality): return packed((255*np.clip(1+20*np.log10(m/top(m)+1e-9)/RANGE, 0, 1)).astype("uint8"), "WEBP", quality=quality, method=6)
    def blue(m, axis):                                                       # each pattern on its own scale
        v = np.clip(m/np.quantile(m, .99, axis=axis, keepdims=True), 0, 1); stops = np.array([[255, 255, 255], [195, 203, 245], [47, 69, 216], [20, 31, 107]])
        rgb = np.stack([np.interp(v, np.linspace(0, 1, 4), stops[:, k]) for k in range(3)], -1).astype("uint8")
        return packed(np.asarray(Image.fromarray(rgb).quantize(24).convert("RGB")), "WEBP", lossless=True, method=6)
    t = np.load(ECHO/"reference_tracks_acq0.npz"); p, seen = t["positions"], (t["frames"] == NEWEST)&(abs(t["positions"][:, 1]) < .9)
    share = lambda v, a: round(float((v-a[0])/(a[-1]-a[0])*100), 2)
    data = dict(line=round((col+.5)/wide*100, 2), marks=[[share(a, x), share(c, z)] for a, _, c in p[seen]], bars=[round(float(100*(1+np.log10(v/s[0])/5)), 1) for v in s[:30]],
                gain=[f"{float(f'{top(pics[0])/top(m):.2g}'):,.0f}" for m in pics], u=blue(abs(US[on]/s), 0), v=blue(abs(VH), 1), mats=[grey(m, 70) for m in mats], pics=[grey(m, 50) for m in pics])
    page = HERE/"tissue-filter.html"; line = f"  const data = {json.dumps(data, separators=(',', ':'))};"
    text, n = re.subn(r"^  const data = .*;$", lambda _: line, page.read_text("utf-8"), flags=re.M); assert n == 1
    page.write_text(text, "utf-8"); print(f"svd: {len(data['marks'])} tracked bubbles, brightened {data['gain'][13]} times after 13, {page.stat().st_size//1024} KB")


if __name__ == "__main__":
    figures = [das, svd]
    names = sys.argv[1:] or [d.__name__ for d in figures]
    if wrong := set(names) - {d.__name__ for d in figures}:
        sys.exit("no such figure: " + ", ".join(sorted(wrong)))
    for draw in figures:
        if draw.__name__ in names:
            draw()
