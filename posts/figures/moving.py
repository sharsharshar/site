"""Draws the moving figures of the guide. Needs only Python.

    python3 moving.py                 all of them
    python3 moving.py gcd sorts       only these

Each function below draws one figure and works out everything it shows. To make a new
one, copy the function closest to it. noise, drift, gcd, fill, sorts, kernels and playhead
use the Fig class, which is the easier way; the others write their CSS out in full.
The math font comes from KaTeX and is embedded, because a figure cannot use the page's.
"""
import base64, math, pathlib, random, re, struct, sys, textwrap
from collections import Counter

HERE = pathlib.Path(__file__).parent
INK, GREY, LINE, PALE, BAR, BLUE, WASH, RED = "#1a1a1a", "#666", "#ccc", "#f5f5f5", "#e2e2e2", "#2f45d8", "#e4e8fb", "#c8452f"
# how wide Georgia's characters are, from space to ~, in 2048ths of the text size
WIDTHS = dict(zip(map(chr, range(32, 127)), map(int, """
494 678 843 1317 1249 1674 1455 441 768 768 967 1317 552 766 552 960 1257 880 1144 1130 1157 1082 1159 1029
1221 1159 640 640 1317 1317 1317 980 1902 1374 1339 1315 1534 1338 1227 1485 1669 798 1060 1422 1236 1899 1571 1524
1249 1524 1437 1149 1267 1549 1365 1998 1455 1260 1232 768 960 768 1317 1317 1024 1032 1147 930 1176 990 666 1043
1192 600 598 1097 586 1804 1210 1104 1170 1146 839 885 707 1178 1017 1510 1034 1008 909 881 768 881 1317""".split())))


# ---- shared pieces ----

def num(x, places=2):
    return f"{x:.{places}f}".rstrip("0").rstrip(".")

def width(s, size=16):
    return sum(WIDTHS[c] for c in s)*size/2048

def place(name):
    """Where a file of the guide goes: "still/x.svg" is posts/figures-still/x.svg, and "x.svg" is beside this script."""
    return HERE.parent/f"figures-{name}" if "/" in name else HERE/name

def svg(name, w, h, note, body, css):
    """Text is in the page's font. Classes: num (numbers) and var (variables) are in its math font."""
    faces = ""
    for file, style, used in (("math.woff2", "normal", "num|sub"), ("math-italic.woff2", "italic", "var")):
        if re.search(rf'class="[^"]*\b({used})\b', body):
            data = base64.b64encode((HERE/file).read_bytes()).decode()
            faces += f"@font-face {{ font-family: figure-math; font-style: {style}; src: url(data:font/woff2;base64,{data}); }}\n"
    base = faces + '''text { font: 16px Charter, "Bitstream Charter", "Iowan Old Style", Georgia, serif; fill: #1a1a1a; }
.num { font-family: figure-math, serif; font-size: 18px; } .var { font-family: figure-math, serif; font-style: italic; font-size: 18px; }
.sub { font-family: figure-math, serif; font-size: 12.5px; }
.soft { fill: #666; } .hot { fill: #2f45d8; } .mid { text-anchor: middle; } .end { text-anchor: end; }
''' if "<text" in body else ""
    css = textwrap.indent(base + "\n".join(l.strip() for l in css.strip().split("\n")), "    ")
    place(name).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <!-- {note} -->
  <style>
{css}
  </style>
{body}
</svg>
''')

def formula(*parts):
    """('var', 'a'), ('sub', '1'), ('num', ' + '), ('', 'words') -> tspans, with the subscripts lowered"""
    o, low = "", False
    for cls, t in parts:
        if not t: continue
        d = ' dy="4"' if cls == "sub" and not low else ' dy="-4"' if low and cls != "sub" else ""
        c = f' class="{cls}"' if cls else ""
        low = cls == "sub"; o += f"<tspan{c}{d}>{t}</tspan>"
    return o

f = num

class Fig:
    def __init__(s, w, h, total): s.w, s.h, s.T, s.b, s.k, s.css = w, h, total, [], {}, []
    def add(s, x): s.b.append("  "+x)
    def pct(s, t): return f(100*t/s.T)+"%"
    def anim(s, frames, timing="step-end"):
        """frames: [(time in seconds, css)]; returns the class that plays them."""
        key = (tuple(frames), timing)
        if key not in s.k:
            n = s.k[key] = f"k{len(s.k)}"
            s.css.append(f"    .{n} {{ animation: {n} {f(s.T)}s {timing} infinite; }} @keyframes {n} {{ " + " ".join(f"{s.pct(t)} {{ {c} }}" for t, c in frames) + " }")
        return s.k[key]
    def on(s, a, b=None):                      # visible from a until b (or the end)
        fr = [(0, f"opacity: {int(a <= 0)};")]
        if a > 0: fr.append((a, "opacity: 1;"))
        if b is not None: fr.append((b, "opacity: 0;"))
        return s.anim(fr)
    def fade(s, a, d=.3, down=False):          # comes in (or goes) over d seconds from a
        x, y = (1, 0) if down else (0, 1)
        return s.anim([(0, f"opacity: {x};"), (a, f"opacity: {x};"), (round(a+d, 2), f"opacity: {y};"), (s.T, f"opacity: {y};")], "ease-out")
    def between(s, a, b):                      # comes in at a and goes at b
        return s.anim([(0, "opacity: 0;"), (round(a, 2), "opacity: 0;"), (round(a+.25, 2), "opacity: 1;"), (round(b, 2), "opacity: 1;"), (round(b+.25, 2), "opacity: 0;"), (s.T, "opacity: 0;")], "ease-out")
    def fresh(s, a, b):                        # fades in blue at a, turns black after b
        return s.anim([(0, f"opacity: 0; fill: {BLUE};"), (round(a, 2), f"opacity: 0; fill: {BLUE};"), (round(a+.25, 2), f"opacity: 1; fill: {BLUE};"),
                       (round(b, 2), f"opacity: 1; fill: {BLUE};"), (round(b+.45, 2), f"opacity: 1; fill: {INK};"), (s.T, f"opacity: 1; fill: {INK};")], "ease-out")
    def begin(s):                              # what is drawn until end() fades out together before the loop restarts
        s.add(f'<g class="{s.anim([(0, "opacity: 0;"), (.25, "opacity: 1;"), (round(s.T-.5, 2), "opacity: 1;"), (s.T, "opacity: 0;")], "linear")}">')
    def end(s): s.add("</g>")
    def strip(s, x, y, w, lines, a, b, cls=""):
        """A line of text that changes 30 times a second: all its values in a column, stepped past a window."""
        n, i = len(lines)-1, len(s.b)
        c = s.anim([(0, "transform: none;")]+([(a, f"transform: none; animation-timing-function: steps({n});")] if a else [])+[(b, f"transform: translateY({-24*n}px);"), (s.T, f"transform: translateY({-24*n}px);")], "linear" if a else f"steps({n})")
        s.add(f'<clipPath id="c{i}"><rect x="{f(x-w)}" y="{f(y-17)}" width="{f(w)}" height="24"/></clipPath><g clip-path="url(#c{i})"><text class="end {cls}{c}">' + "".join(f'<tspan x="{f(x)}" y="{f(y+24*k)}">{t}</tspan>' for k, t in enumerate(lines)) + "</text></g>")
    def text(s, x, y, t, cls="", extra=""): s.add(f'<text x="{f(x)}" y="{f(y)}"' + (f' class="{cls.strip()}"' if cls.strip() else "") + f'{extra}>{t}</text>')
    def rect(s, x, y, w, h, fill, rx=2, cls="", extra=""): s.add(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{rx}" fill="{fill}"' + (f' class="{cls}"' if cls else "") + f'{extra}/>')
    def save(s, name, note):
        svg(name, s.w, s.h, note, "\n".join(s.b), "\n".join([f".bad {{ fill: {RED}; }}", *s.css]))

def wrap(words, w, size=16):
    """[(index, x, line)] for words set in a column w wide, and the number of lines"""
    x, line, out, sp = 0, 0, [], width(" ", size)
    for i, t in enumerate(words):
        if x and x+width(t, size) > w: x, line = 0, line+1
        out.append((i, x, line)); x += width(t, size)+sp
    return out, line+1

def fit(t):
    """Holds a word to the width planned for it, if the reader has another font."""
    return f' textLength="{num(width(re.sub("<[^>]*>", "", t)))}"'

def flame(text, lost=()):
    """The boxes of a ```flame list: [(name, row, start, time, fill, color of the name)]. Names in `lost` are red."""
    out, open_, end = [], [], {}
    for line in filter(str.strip, text.split("\n")):
        indent, bold, name, time = re.match(r"( *)(\*\*)?(.+?)(?:\*\*)? +([\d.]+)(?: *[^\s:]+)?(?::.*)?$", line).groups()
        while open_ and open_[-1][0] >= len(indent): open_.pop()
        row, start, within = len(open_), end.get(len(open_), 0), any(o[1] for o in open_)
        color = "#d2725f" if name in lost else BLUE if bold else f"hsl(232 75% {min(80+4*row, 92)}%)" if within else f"hsl(0 0% {min(80+3*row, 92)}%)"
        out.append((name, row, round(start, 6), float(time), color, "#fff" if bold or name in lost else INK))
        end[row], end[row+1] = start+float(time), start; open_.append((len(indent), bold))
    return out

def flame_block():
    """The first ```flame list in the guide's page on flame graphs"""
    return re.search(r"^```flame\n(.*?)^```", place("flame/post.md").read_text("utf-8"), re.S | re.M)[1]

EASE = "cubic-bezier(0.4, 0, 0.6, 1)"
def ease(u):                                   # the same curve, for numbers that go with a bar
    lo, hi = 0, 1
    for _ in range(40):
        m = (lo+hi)/2; x = 3*m*(1-m)**2*.4+3*m*m*(1-m)*.6+m**3
        lo, hi = (m, hi) if x < u else (lo, m)
    return 3*lo*lo*(1-lo)+lo**3


# ---- the figures ----

def adder():
    """An opener with detail: an unknown circuit tried on every input"""
    WIRE = "#bbb"
    STEP, N, HOLD = .9, 8, 4                       # seconds an input, inputs, steps held at the end
    T, ALL = STEP*(N+HOLD), N+HOLD
    pct = lambda n: f"{100*n/ALL:.3f}".rstrip("0").rstrip(".")+"%"
    rows = []
    for v in range(8):
        a, b, c = v >> 2 & 1, v >> 1 & 1, v & 1
        p = a ^ b
        rows.append(dict(a=a, b=b, c=c, p=p, y=p ^ c, g=p & c, h=a & b, z=(p & c) | (a & b)))
        assert 2*rows[-1]["z"]+rows[-1]["y"] == a+b+c
    def frames(name, on, off, bits):               # jumps at each change, last value kept while it holds
        k, last = [], None
        for n, v in enumerate(bits):
            if n and v != last: k += [f"{pct(n)} {{ {on if last else off} }}", f"{pct(n+.22)} {{ {on if v else off} }}"]
            elif not n: k.append(f"0% {{ {on if v else off} }}")
            last = v
        k += [f"{pct(ALL-.5)} {{ {on if last else off} }}", f"100% {{ {on if bits[0] else off} }}"]
        return f"    @keyframes {name} {{ {' '.join(k)} }}"
    css, W, G, D = [], [], [], []
    for net in "abcpyghz":
        bits = [r[net] for r in rows]
        css.append(frames("w"+net, f"stroke: {BLUE}; stroke-width: 2.5;", f"stroke: {WIRE}; stroke-width: 1.5;", bits))
        if net in "pyghz": css.append(frames("g"+net, f"fill: {WASH};", "fill: #fff;", bits))
        if net in "abcyz": css.append(frames("o"+net, "opacity: 1;", "opacity: 0;", bits)); css.append(frames("n"+net, "opacity: 0;", "opacity: 1;", bits))
    Y = 28                                         # everything in the circuit sits this much lower
    def wire(net, *paths, dots=()):
        W.append(f'  <g class="wire" style="animation-name: w{net}">' + "".join(f'<path d="{d}"/>' for d in paths) + "</g>")
        W.extend(f'  <circle cx="{x}" cy="{y}" r="3" fill="{GREY}"/>' for x, y in dots)
    wire("a", "M52 75H128", "M96 75V215H280", dots=[(96, 75)])
    wire("b", "M52 95H128", "M76 95V235H280", dots=[(76, 95)])
    wire("c", "M52 175H280", "M236 175V105H288", dots=[(236, 175)])
    wire("p", "M166 85H288", "M206 85V155H280", dots=[(206, 85)])
    wire("y", "M322 95H420"); wire("g", "M322 165H342V185H366"); wire("h", "M322 225H342V205H366"); wire("z", "M400 195H420")
    def gate(kind, net, x, y):
        if kind == "and": d = f"M{x} {y-20}h24a20 20 0 0 1 0 40h-24z"
        else: d = f"M{x} {y-20}Q{x+11} {y} {x} {y+20}Q{x+30} {y+20} {x+46} {y}Q{x+30} {y-20} {x} {y-20}z"
        extra = f'<path d="M{x-6} {y-20}Q{x+5} {y} {x-6} {y+20}" fill="none" stroke="{INK}" stroke-width="1.5"/>' if kind == "xor" else ""
        G.append(f'  <path class="gate" style="animation-name: g{net}" d="{d}"/>{extra}')
    gate("xor", "p", 124, 85); gate("xor", "y", 282, 95); gate("and", "g", 280, 165); gate("and", "h", 280, 225); gate("or", "z", 358, 195)
    for net, x, y in (("a", 0, 80), ("b", 0, 100), ("c", 0, 180), ("y", 432, 100), ("z", 432, 200)):
        dx, lx = (30, 6) if x == 0 else (0, 22)
        D.append(f'  <text class="var mid" x="{x+lx+4}" y="{y}">{net}</text><text class="num soft bit" style="animation-name: n{net}; opacity: 0" x="{x+dx}" y="{y}">0</text><text class="num hot bit" style="animation-name: o{net}" x="{x+dx}" y="{y}">1</text>')
    X, R0, RH = 548, 66, 22
    cols = dict(a=16, b=44, c=72, z=128, y=148)
    tab = [f'  <text class="var soft mid" x="{X+dx}" y="{R0-14}">{n}</text>' for n, dx in cols.items()]
    tab.append(f'  <line x1="{X}" x2="{X+232}" y1="{R0-6}" y2="{R0-6}" stroke="{WIRE}"/>')
    for n, r in enumerate(rows):
        y = R0+RH*n
        css.append(f"    @keyframes r{n} {{ 0%, {pct(n)} {{ opacity: {int(n==0)}; }} {pct(n+.3)}, {pct(ALL-.5)} {{ opacity: 1; }} 100% {{ opacity: {int(n==0)}; }} }}")
        ones = r["a"]+r["b"]+r["c"]
        if not n: tab.append(f'  <rect class="mark" x="{X}" y="{y}" width="232" height="{RH}" rx="2" fill="{WASH}"/>')
        tab.append(f'  <g class="row" style="animation-name: r{n}">' + "".join(f'<text class="num mid" x="{X+dx}" y="{y+16}">{r[c]}</text>' for c, dx in cols.items())
                   + f'<text class="soft end" x="{X+224}" y="{y+16}">{ones} {"one" if ones == 1 else "ones"}</text></g>')
        tab.append(f'  <text class="soft end now" x="450" y="16" style="animation-delay: {(n-ALL)*STEP:.1f}s">input {n+1} of 8</text>')
    end = R0+RH*8
    tab.append(f'  <g class="last"><text class="hot end" x="450" y="16">identified</text><text x="{X}" y="{end+28}">a full adder: <tspan class="var">zy</tspan> counts the ones</text></g>')
    body = "\n".join([f'  <text x="0" y="16">unknown circuit</text><text x="{X}" y="16">what it does</text>',
                      f'  <g transform="translate(0 {Y-14})">', *W, *G, *D, "  </g>", *tab])
    svg("moving/adder.svg", 784, 282, "Five gates tried on all eight inputs. A wire is blue and thick while it carries\n       a 1. Each answer is written into the table, and the table says what the circuit is.", body, f'''
        .wire {{ fill: none; stroke: {BLUE}; stroke-width: 2.5; }} .gate {{ fill: {WASH}; stroke: {INK}; stroke-width: 1.5; }}
        .now {{ opacity: 0; animation: now {T:.1f}s step-end infinite; }}
        .wire, .gate, .bit, .row, .mark {{ animation: mark {T:.1f}s ease-in-out infinite; }}
        @keyframes mark {{ {" ".join(f"{pct(n)} {{ opacity: 1; transform: translateY({RH*max(n-1,0)}px); }} {pct(n+.3)} {{ opacity: 1; transform: translateY({RH*n}px); }}" for n in range(8))} {pct(8)} {{ opacity: 1; transform: translateY({RH*7}px); }} {pct(8.4)} {{ opacity: 0; transform: translateY({RH*7}px); }} {pct(8.5)}, {pct(ALL-.5)} {{ opacity: 0; transform: none; }} 100% {{ opacity: 1; transform: none; }} }}
        .last {{ animation: last {T:.1f}s infinite; }}
        @keyframes now {{ 0% {{ opacity: 1; }} {pct(1)} {{ opacity: 0; }} }}
        @keyframes last {{ 0%, {pct(8)} {{ opacity: 0; }} {pct(8.4)}, {pct(ALL-.5)} {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
    ''' + "\n".join(css))


def array():
    """An opener without words: a systolic array as a sketch"""
    f = num; pct = lambda x: f(100*x)+"%"
    A, B = [[1,2,0],[3,1,2],[0,2,1]], [[2,1,3],[1,0,2],[4,2,1]]
    C, CYC, X0, Y0, P, S = .8, 11, 285, 106, 52, 46
    at = lambda j: P*j if j >= 0 else -44 + 18*(j+1)
    def march(ax):
        k = [f"0% {{ transform: translate{ax}({f(at(-4))}px); opacity: 0; }}"]
        for n, j in enumerate(range(-4, 4)):
            k.append(f"{pct((n+.33)/CYC)}, {pct((n+1)/CYC)} {{ transform: translate{ax}({f(at(j))}px); opacity: {0 if j in (-4,3) else 1}; }}")
        return " ".join(k) + f" 100% {{ transform: translate{ax}({f(at(3))}px); opacity: 0; }}"
    def dl(c):
        c = c-CYC if c > 0 else c
        return f'style="animation-delay: {f(c*C)}s"'
    b = []
    for i in range(3):
        for j in range(3):
            x, y, tot = X0+P*j, Y0+P*i, sum(A[i][k]*B[k][j] for k in range(3))
            box = f'x="{x}" y="{y}" width="{S}" height="{S}" rx="2"'
            b.append(f'  <g opacity="{f(.12+.43*tot/15)}"><rect class="done" {box} {dl(i+j+.3)}/></g><rect class="busy" {box} {dl(i+j+.3)}/><rect class="edge" {box}/>')
    for i in range(3):
        for k in range(3):
            b.append(f'  <circle class="across" cx="{X0+S/2-7:g}" cy="{Y0+P*i+S/2+7:g}" r="4" {dl(i+k-4)}/><circle class="down" cx="{X0+P*i+S/2+7:g}" cy="{Y0+S/2-7:g}" r="4" {dl(i+k-4)}/>')
    svg("moving/array.svg", 720, 280, "A sketch of a systolic array: blue dots step in from the left, black ones from\n       above, once a cycle. A cell turns blue while pairs meet in it, then keeps a grey\n       as dark as its total.", "\n".join(b), f'''
        .edge {{ fill: none; stroke: #1a1a1a; opacity: 0.55; }}
        .done {{ fill: #1a1a1a; animation: done {f(C*CYC)}s infinite; }}
        .busy {{ fill: #0000cc; opacity: 0; animation: busy {f(C*CYC)}s infinite; }}
        .across {{ fill: #0000cc; opacity: 0; animation: across {f(C*CYC)}s infinite; }}
        .down {{ fill: #1a1a1a; opacity: 0; animation: down {f(C*CYC)}s infinite; }}
        @keyframes done {{ 0% {{ opacity: 1; }} {pct(.25/CYC)}, {pct(2.8/CYC)} {{ opacity: 0; }} {pct(3.3/CYC)}, 100% {{ opacity: 1; }} }}
        @keyframes busy {{ 0% {{ opacity: 0; }} {pct(.25/CYC)}, {pct(2.8/CYC)} {{ opacity: 0.12; }} {pct(3.2/CYC)}, 100% {{ opacity: 0; }} }}
        @keyframes across {{ {march("X")} }}
        @keyframes down {{ {march("Y")} }}
    ''')


def systolic():
    """The same array with its numbers, one step a cycle"""
    f = lambda x: num(x, 1); pct = lambda x: f(100*x)+"%"
    A, B = [[1,2,0],[3,1,2],[0,2,1]], [[2,1,3],[1,0,2],[4,2,1]]
    C, CYC = 0.8, 11                      # seconds a cycle, cycles a loop
    T = C*CYC
    X0, Y0, P, S = 96, 104, 66, 60        # first cell, pitch, size
    at = lambda j: P*j if j >= 0 else -34 + 26*(j+1)     # a number queues close together, then steps cell to cell
    def march(axis):
        k = []
        for n, j in enumerate(range(-4, 4)):          # one step a cycle, moving in the first third of it
            mv = f"translate{axis}({f(at(j))}px)"; o = 0 if j in (-4, 3) else 1
            k.append(f"{pct((n+.33)/CYC)}, {pct((n+1)/CYC)} {{ transform: {mv}; opacity: {o}; }}")
        return f"0% {{ transform: translate{axis}({f(at(-4))}px); opacity: 0; }} " + " ".join(k) + f" 100% {{ transform: translate{axis}({f(at(3))}px); opacity: 0; }}"
    Q = 4                                  # cycles from entering the queue to the first cell
    css = f'''
        .big {{ font-size: 23px; }}
        .a, .b, .on, .v, .bar, .now {{ animation: {f(T)}s infinite backwards; }}
        .a {{ animation-name: right; fill: {BLUE}; }} .b {{ animation-name: down; }}
        .on {{ animation-name: on; opacity: 0; fill: {WASH}; }}
        .v0 {{ animation-name: v0; opacity: 0; }} .v1 {{ animation-name: v1; opacity: 0; }} .v2 {{ animation-name: v2; }}
        .bar {{ animation-name: bar; fill: #bbb; }} .now {{ animation-name: now; opacity: 0; }}
        @keyframes right {{ {march("X")} }}
        @keyframes down {{ {march("Y")} }}
        @keyframes on {{ 0% {{ opacity: 0; }} {pct(.2/CYC)}, {pct(2.95/CYC)} {{ opacity: 1; }} {pct(3.2/CYC)}, 100% {{ opacity: 0; }} }}
        @keyframes v0 {{ 0% {{ opacity: 0; }} {pct(.2/CYC)}, {pct(1/CYC)} {{ opacity: 1; }} {pct(1.2/CYC)}, 100% {{ opacity: 0; }} }}
        @keyframes v1 {{ 0%, {pct(1/CYC)} {{ opacity: 0; }} {pct(1.2/CYC)}, {pct(2/CYC)} {{ opacity: 1; }} {pct(2.2/CYC)}, 100% {{ opacity: 0; }} }}
        @keyframes v2 {{ 0% {{ opacity: 1; }} {pct(.2/CYC)}, {pct(2/CYC)} {{ opacity: 0; }} {pct(2.2/CYC)}, 100% {{ opacity: 1; }} }}
        @keyframes bar {{ 0% {{ fill: #bbb; }} {pct(.2/CYC)}, {pct(1/CYC)} {{ fill: {BLUE}; }} {pct(1.2/CYC)}, 100% {{ fill: #bbb; }} }}
        @keyframes now {{ 0% {{ opacity: 0; }} {pct(.2/CYC)}, {pct(1/CYC)} {{ opacity: 1; }} {pct(1.2/CYC)}, 100% {{ opacity: 0; }} }}
        @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .a, .b {{ opacity: 0; }} }}'''
    def dl(c):  # always under way, so the last round's answer shows until this one replaces it
        c = c - CYC if c > 0 else c
        return f'style="animation-delay:{round(c*C, 2)}s"'
    b = []
    for i in range(3):
        for j in range(3):
            x, y, t = X0+P*j, Y0+P*i, i+j
            run = [sum(A[i][k]*B[k][j] for k in range(n+1)) for n in range(3)]
            b.append(f'  <rect x="{x}" y="{y}" width="{S}" height="{S}" rx="3" fill="{PALE}"/><rect class="on" x="{x}" y="{y}" width="{S}" height="{S}" rx="3" {dl(t+.3)}/>')
            for n in range(3):
                b.append(f'  <text class="num big mid v v{n}" x="{x+30}" y="{y+38}" {dl(t+.3)}>{run[n]}</text>')
    for i in range(3):
        for k in range(3):
            b.append(f'  <text class="num a mid" x="{X0+11}" y="{Y0+P*i+52}" {dl(i+k-Q)}>{A[i][k]}</text>')
            b.append(f'  <text class="num b mid" x="{X0+P*i+49}" y="{Y0+18}" {dl(i+k-Q)}>{B[k][i]}</text>')
    busy = [sum(0 <= t-i-j <= 2 for i in range(3) for j in range(3)) for t in range(7)]
    bx, by, bw = 392, 236, 34
    b.append(f'  <text x="{bx}" y="{Y0-4}">cells busy</text>')
    for t, n in enumerate(busy):
        x, h = bx+bw*t, n*11
        b.append(f'  <rect class="bar" x="{x}" y="{by-h}" width="22" height="{h}" rx="2" {dl(t+.3)}/><text class="num mid now" x="{x+11}" y="{by-h-7}" {dl(t+.3)}>{n}</text>')
        b.append(f'  <text class="num mid soft" x="{x+11}" y="{by+20}">{t+1}</text>')
    b.append(f'  <line x1="{bx-4}" x2="{bx+bw*7-8}" y1="{by}" y2="{by}" stroke="{LINE}"/>')
    b.append(f'  <text class="soft" x="{bx}" y="{by+44}">cycle</text>')
    parts = [p for k in "123" for p in (("num", " + ") if k > "1" else ("", ""), ("var", "a"), ("sub", k), ("var", "b"), ("sub", k))]
    b.append(f'  <text class="soft mid" x="{X0+96}" y="{Y0+P*3+20}">{formula(("", "each cell adds up "), *parts)}</text>')
    svg("moving/systolic.svg", 640, 332, "A 3 by 3 systolic array. Each number of A steps right and each number of B steps\n       down, once a cycle; a cell multiplies the pair it holds and adds it to its total.", "\n".join(b), css)
    assert [[sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)] for i in range(3)] == [[4,1,7],[15,7,13],[6,2,5]]


def flipflop():
    """Waveforms behind a cover that slides away"""
    f = lambda x: num(x, 1); pct = lambda x: f(100*x)+"%"
    W, X, PER = 560, 70, 80
    D = [(0,0),(.35,1),(1.4,0),(2.08,1),(2.3,0),(2.72,1),(2.86,0),(3.3,1),(5.35,0)]  # times are in clock periods; edges at n + .5
    d_at = lambda t: [v for s, v in D if s <= t][-1]
    qs = [(0,0)] + [(n+.5+.04, d_at(n+.5)) for n in range(6)]
    clk = [(0,0)] + [p for n in range(6) for p in ((n+.5,1),(n+1,0))]
    def trace(tr, y, h=26):
        s, last = f"M{X} {y - h*tr[0][1]}", tr[0][1]
        for t, v in tr[1:]:
            if v != last: s += f"H{f(X+PER*t)}V{y-h*v}"; last = v
        return s + f"H{X+PER*6}"
    b = [f'  <line x1="{X+PER*(n+.5)}" x2="{X+PER*(n+.5)}" y1="22" y2="160" stroke="{LINE}"/>' for n in range(6)]
    for lab, tr, y, col in (("clock", clk, 50, GREY), ("d", D, 100, INK), ("q", qs, 150, BLUE)):
        b.append(f'  <text x="0" y="{y-8}" class="{"var" if len(lab)==1 else "soft"}">{lab}</text><path d="{trace(tr, y)}" fill="none" stroke="{col}" stroke-width="2"/>')
    for n in range(6): b.append(f'  <circle cx="{X+PER*(n+.5)}" cy="{100-26*d_at(n+.5)}" r="4.5" fill="{BLUE}" stroke="#fff" stroke-width="2"/>')
    b.append(f'  <g class="sweep"><rect x="{X}" y="0" width="{PER*6+20}" height="170" fill="#fff"/><line x1="{X}" x2="{X}" y1="14" y2="162" stroke="{INK}"/></g>')
    svg("moving/flipflop.svg", W, 170, "A D flip-flop: q copies d at each rising edge of the clock and holds it in between.\n       A white cover slides off to the right to draw the traces.", "\n".join(b), f'''
        .sweep {{ animation: sweep 9s linear infinite; transform: translateX({PER*6+22}px); }}
        @keyframes sweep {{ from {{ transform: translateX(0); }} 72%, 94% {{ transform: translateX({PER*6+22}px); opacity: 1; }} 94.01% {{ transform: translateX(0); opacity: 0; }} to {{ transform: translateX(0); opacity: 1; }} }}
        @media (prefers-reduced-motion: reduce) {{ .sweep {{ animation: none; }} }}''')


def stepsize():
    """Gradient descent on x squared with a small and a large step"""
    f = lambda x: num(x, 1); pct = lambda x: f(100*x)+"%"
    def panel(ox, lr, x0, col, head, sub):
        px, py = (lambda x: ox+125+110*x), (lambda x: 196-140*x*x)
        curve = "M" + "L".join(f"{f(px(x/20))} {f(py(x/20))}" for x in range(-20, 21))
        xs = [x0]
        for _ in range(8): xs.append(xs[-1]*(1-2*lr))
        assert max(map(abs, xs)) <= 1.0, xs
        o = [f'  <text x="{ox}" y="16">{head}</text><text class="soft" x="{ox}" y="36">{sub}</text>', f'  <path d="{curve}" fill="none" stroke="#bbb" stroke-width="2"/>']
        for n, x in enumerate(xs):
            s = f'style="animation-name:s{n}"'
            if n: o.append(f'  <line class="step" {s} x1="{f(px(xs[n-1]))}" y1="{f(py(xs[n-1]))}" x2="{f(px(x))}" y2="{f(py(x))}" stroke="{col}" stroke-width="1.5"/>')
        for n, x in enumerate(xs):
            o.append(f'  <circle class="step" style="animation-name:s{n}" cx="{f(px(x))}" cy="{f(py(x))}" r="5" fill="{col}" stroke="#fff" stroke-width="2"/>')
        return "\n".join(o)
    keys = "\n    ".join(f"@keyframes s{n} {{ 0%, {pct(.04+.07*n)} {{ opacity: 0; }} {pct(.065+.07*n)}, 95% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}" for n in range(9))
    svg("moving/stepsize.svg", 560, 212, "Eight steps of gradient descent on x squared, computed. Left, step size 0.15; right, 1.05.",
        panel(0, .15, -.97, BLUE, "small steps", "settles at the bottom") + "\n" + panel(310, 1.05, .44, RED, "steps too large", "overshoots further each time"), f'''
        .step {{ animation: 8s infinite; }}
        {keys}
        @media (prefers-reduced-motion: reduce) {{ .step {{ animation: none; }} }}''')


def noise():
    """One source, two results: a message over a noisy wire, bare and with a Hamming(7,4) code"""
    ABC = "abcdefghijklmnopqrstuvwxyz ,.;-'"                       # 32 symbols, five bits each
    MSG = "a message sent over a noisy wire arrives with some of its letters changed, unless it carries enough extra bits to repair itself."
    bits = lambda s: [ABC.index(c) >> k & 1 for c in s for k in (4,3,2,1,0)]
    unbits = lambda b: "".join(ABC[int("".join(map(str, b[i:i+5])), 2)] for i in range(0, len(b)//5*5, 5))
    def encode(b):
        b = b+[0]*(-len(b) % 4); o = []
        for i in range(0, len(b), 4):
            p, q, r, s = b[i:i+4]; o += [p^q^s, p^r^s, p, q^r^s, q, r, s]
        return o
    def decode(b):
        o = []
        for i in range(0, len(b), 7):
            w = b[i:i+7]; bad = 0
            for n in range(7):
                if w[n]: bad ^= n+1
            if bad: w = w[:]; w[bad-1] ^= 1
            o += [w[2], w[4], w[5], w[6]]
        return o
    def channel(b, seed, p=.01):
        r = random.Random(seed); hit = [i for i in range(len(b)) if r.random() < p]
        return [v ^ (i in set(hit)) for i, v in enumerate(b)], hit
    plain, coded = bits(MSG), encode(bits(MSG))
    good = sum(unbits(decode(channel(coded, seed)[0]))[:len(MSG)] == MSG for seed in range(4000))
    print(f"noise: the code repairs the whole message in {good/40:.0f}% of runs")
    for seed in range(1000):                                       # a run where it does, at the expected number of flips
        a, ha = channel(plain, seed); c, hc = channel(coded, seed+5000); got = unbits(a)
        if (unbits(decode(c))[:len(MSG)] == MSG and len(ha) == round(.01*len(plain)) and len(hc) == round(.01*len(coded))
            and all((x == " ") == (y == " ") for x, y in zip(MSG, got))): break
    wrong = sum(x != y for x, y in zip(MSG, got))
    words, bad = MSG.split(" "), got.split(" ")
    dt = .3; end = dt*len(words); F = Fig(720, 268, end+4.2)
    def stream(x, y, w, ws, truth, late):
        for i, px, line in wrap(ws, w)[0]:
            t = "".join(c if c == d else f'<tspan class="bad">{c}</tspan>' for c, d in zip(ws[i], truth[i]))
            F.text(x+px, y+24*line, t, F.fresh(dt*i+late, dt*(i+1)+late), fit(ws[i]))
    F.text(0, 71, "sender"); F.rect(0, 82, 290, 112, PALE); F.begin(); F.text(290, 71, "done", "soft end "+F.fade(end)); stream(12, 106, 268, words, words, 0); F.end()
    F.add(f'<path d="M302 138H330" stroke="{GREY}" stroke-width="1.5"/><path d="M338 138l-10 -5v10z" fill="{GREY}"/>')
    F.text(320, 162, "noise", "soft mid")
    for y, name, ws, n, hit, col, verdict, cls in ((0, "received, letters sent bare", bad, len(plain), ha, RED, f"{wrong} letters wrong", "bad"),
                                                   (142, "received, with a Hamming code", words, len(coded), hc, BLUE, "all repaired", "hot")):
        F.text(350, y+16, name); F.rect(350, y+26, 370, 82, PALE); F.rect(350, y+113, 370, 7, BAR); F.begin()
        F.text(720, y+16, verdict, f"{cls} end "+F.fade(end+.5)); stream(362, y+49, 348, ws, words, .4)
        grow = F.anim([(0, "transform: scaleX(0);"), (.4, "transform: scaleX(0);"), (end+.4, "transform: scaleX(1);"), (F.T, "transform: scaleX(1);")], "linear")
        F.rect(350, y+113, 370, 7, "#bbb", 2, grow, ' style="transform-origin: 350px 0"')
        for h in hit: F.rect(350+370*h/n-1, y+111, 2.5, 11, col, 0, F.fade(round(.4+end*h/n, 2), .2))
        F.end()
    F.save("moving/noise.svg", "One message sent twice over a wire that flips 1% of its bits. Letters are five bits;\n       the second copy is sent in a Hamming(7,4) code. The ticks are the bits that flipped.")


def drift():
    """Racing bars: the same number added 10,000 times"""
    f32 = lambda x: struct.unpack("f", struct.pack("f", x))[0]
    N, FR = 10000, 225; F = Fig(640, 236, 11.5); run = 7.5
    def sums(v, rnd):
        v, s, out = rnd(v), 0.0, {0: 0.0}
        for n in range(1, N+1):
            s = rnd(s+v)
            out[n] = s
        return out
    F.text(0, 16, formula(("var", "a"), ("sub", "1"), ("num", " + "), ("var", "a"), ("sub", "2"), ("num", " + ⋯ + "), ("var", "a"), ("sub", "10000"), ("", ", the same number added 10,000 times")))
    ns = [round(ease(k/FR)*N) for k in range(FR+1)]
    F.begin(); F.strip(640, 16, 130, [f"{n:,} added" for n in ns], 0, run, "soft "); F.end()
    for g, (v, col, note, cls) in enumerate(((.1, RED, "drifts", "bad"), (.125, BLUE, "exact", "hot"))):
        y = 58+98*g
        F.text(0, y, formula(("var", "a"), ("num", f" = {v}"))); F.begin(); F.text(92, y, note, cls+" "+F.fade(run+.2)); F.end()
        for r, (name, rnd, dec) in enumerate((("32-bit floats", f32, 6), ("64-bit floats", float, 12))):
            yy = y+28+27*r; s = sums(v, rnd); F.text(0, yy, name, "soft")
            F.rect(112, yy-13, 340, 16, "#eee"); F.begin()
            F.rect(112, yy-13, 340, 16, col, 2, F.anim([(0, "transform: scaleX(0);"), (run, "transform: scaleX(1);"), (F.T, "transform: scaleX(1);")], EASE), ' style="transform-origin: 112px 0" opacity="0.75"')
            col_ = []
            for n in ns:
                got = f"{s[n]:.{dec}f}"; true = f"{n/10 if v == .1 else n/8:.{dec}f}"
                j = next((i for i in range(len(got)) if len(got) != len(true) or got[i] != true[i]), len(got))
                col_.append(got[:j]+(f'<tspan class="bad">{got[j:]}</tspan>' if j < len(got) else ""))
            F.strip(640, yy, 170, col_, 0, run, "num "); F.end()
    F.save("moving/drift.svg", "0.1 and 0.125 each added up 10,000 times. 0.1 has no exact binary form, 0.125 does.\n       Digits that differ from the true total are red.")


def gcd():
    """Side by side logs: two ways to the greatest common divisor"""
    def subtract(a, b):
        o = []
        while a != b:
            hi, lo = max(a, b), min(a, b); o.append((hi, "−", lo, hi-lo)); a, b = lo, hi-lo
        return o, a
    def remainder(a, b):
        o = []
        while b: o.append((a, "mod", b, a % b)); a, b = b, a % b
        return o, a
    A0, B0 = 7416, 42
    (sub, g1), (rem, g2) = subtract(A0, B0), remainder(A0, B0); assert g1 == g2 == math.gcd(A0, B0)
    st, fast = .7, 4.5; F = Fig(640, 290, 5*st+fast+3.6)
    for x, name, log in ((0, "subtract the smaller", sub), (330, "take the remainder", rem)):
        F.rect(x+.5, .5, 309, 289, "none", 6, extra=f' stroke="{LINE}"'); F.text(x+16, 28, name); F.rect(x+16, 264, 278, 8, BAR, 4); F.begin()
        long = len(log) > 8; m = len(log); show = log[:5] if long else log
        line = lambda i, s: (F.text(x+16, 62+25*i, f'<tspan class="num">{s[0]}</tspan>' + (" mod " if s[1] == "mod" else f'<tspan class="num"> {s[1]} </tspan>') + f'<tspan class="num">{s[2]}</tspan><tspan class="num"> = </tspan><tspan class="num">{s[3]}</tspan>', cl(i)))
        cl = lambda i: F.fade(round(st*(i if i < 5 else 5)+(fast if i > 5 else 0), 2)) if i else F.on(0)
        for i, s in enumerate(show): line(i, s)
        done = 5*st+fast if long else st*m
        if long:
            F.text(x+16, 62+125, f"… {m-6} steps later …", "soft "+F.fade(5*st)); line(6, log[-1])
        F.text(x+16, 62+25*(7 if long else m), f'the answer is <tspan class="num">{g1}</tspan>', "hot "+F.fade(round(done+.4, 2)))
        ticks = [(st*i, i+1) for i in range(min(m, 5))]
        for i, (t, n) in enumerate(ticks):
            F.text(x+294, 28, f'{n} step{"s"*(n > 1)}', "soft end "+(F.on(round(t, 2), round(st*(i+1), 2)) if i+1 < len(ticks) or long else F.on(round(t, 2))))
        if long:
            q = round(fast*30); F.add(f'<g class="{F.on(5*st)}">'); F.strip(x+294, 28, 80, [f"{5+round((m-5)*ease(k/q))} steps" for k in range(q+1)], 5*st, done, "soft "); F.add("</g>")
        top = len(sub); fr = [(0, f"width: {f(278/top)}px;")] + [(t+d, f"width: {f(278*(n-1+bool(d))/top)}px;") for t, n in ticks[1:] for d in (0, .3)] + ([(5*st, f"width: {f(278*5/top)}px;"), (done, f"width: {f(278)}px;")] if long else []) + [(F.T, f"width: {f(278*m/top)}px;")]
        F.rect(x+16, 264, 278*m/top, 8, BLUE, min(4, 278*m/top/2), F.anim([(round(t, 2), c) for t, c in fr], EASE)); F.end()
    F.save("moving/gcd.svg", f"The greatest common divisor of {A0} and {B0} two ways, one step at a time.")


def fill():
    """Filling in: a passage, commonest words first"""
    LINC = ("Four score and seven years ago our fathers brought forth on this continent, a new nation, conceived in Liberty, and dedicated to the proposition that all men are created equal. "
            "Now we are engaged in a great civil war, testing whether that nation, or any nation so conceived and so dedicated, can long endure. We are met on a great battle-field of that war. "
            "We have come to dedicate a portion of that field, as a final resting place for those who here gave their lives that that nation might live. It is altogether fitting and proper that we should do this.")
    ws = LINC.split(); key = [re.sub(r"[^a-z-]", "", w.lower()) for w in ws]; cnt = Counter(key); NS = 10; hold = .95
    order = sorted(range(len(ws)), key=lambda i: (-cnt[key[i]], key.index(key[i]), i)); step = {i: n*NS//len(ws) for n, i in enumerate(order)}
    place, lines = wrap(ws, 640); F = Fig(640, 46+25*lines, .8+hold*NS+3.5); keep = lambda a: F.anim([(0, "opacity: 1;"), (a, "opacity: 1;"), (round(a+.25, 2), "opacity: 0;"), (round(F.T-.5, 2), "opacity: 0;"), (F.T, "opacity: 1;")], "ease-out")
    F.text(0, 16, "the opening of the Gettysburg Address, commonest words first")
    F.begin()
    for d in range(NS):
        a = round(.8+hold*d, 2); x = 640-6-15*(NS-1-d); F.add(f'<circle cx="{x}" cy="11" r="4" fill="{BAR}"/><circle cx="{x}" cy="11" r="4" fill="{BLUE}" class="{F.fade(a)}"/>')
    F.end()
    for i, x, l in place:
        a = round(.8+hold*step[i], 2); y = 56+25*l
        F.rect(x, y-11, width(ws[i])-1, 11, BAR, 2, keep(a))
    F.begin()
    for i, x, l in place:
        a = round(.8+hold*step[i], 2); y = 56+25*l; F.text(x, y, ws[i], F.fresh(a, round(a+hold, 2)), fit(ws[i]))
    F.end()
    F.save("moving/fill.svg", "The opening of the Gettysburg Address, its words filled in over ten steps in order of\n       how often each occurs in the passage. New words are blue.")


def sorts():
    """Tiles: two sorts on the same words"""
    W0 = "chip fuse gate bond node wire".split()
    def bubble(w):
        w, o = w[:], []
        for e in range(len(w)-1, 0, -1):
            sw = False
            for i in range(e):
                s = w[i] > w[i+1]; o.append((i, i+1, s)); sw |= s
                if s: w[i], w[i+1] = w[i+1], w[i]
            if not sw: break
        return o, w
    def insertion(w):
        w, o = w[:], []
        for e in range(1, len(w)):
            for i in range(e, 0, -1):
                s = w[i-1] > w[i]; o.append((i-1, i, s))
                if not s: break
                w[i-1], w[i] = w[i], w[i-1]
        return o, w
    dt = .75; lead = .8
    runs = [("bubble sort", *bubble(W0)), ("insertion sort", *insertion(W0))]; assert all(r[2] == sorted(W0) for r in runs)
    F = Fig(640, 118, lead+dt*max(len(r[1]) for r in runs)+3); TW, P = 44, 50
    F.add(f'<path d="M320 4V114" stroke="{LINE}"/>')
    for x0, (name, log, _) in zip((0, 343), runs):
        F.text(x0+147, 16, name, "mid"); w = W0[:]; pos = {t: [(0, i)] for i, t in enumerate(w)}
        for n, (i, j, s) in enumerate(log):
            if s:
                t = lead+dt*n
                for a, b in ((w[i], j), (w[j], i)): pos[a] += [(t+.25, pos[a][-1][1]), (t+.55, b)]
                w[i], w[j] = w[j], w[i]
        for t, p in pos.items():
            c = F.anim([(round(a, 2), f"transform: translateX({x0+P*b}px);") for a, b in p]+[(round(F.T-.7, 2), f"transform: translateX({x0+P*p[-1][1]}px);"), (F.T, f"transform: translateX({x0+P*p[0][1]}px);")], EASE)
            F.add(f'<g class="{c}"><rect y="34" width="{TW}" height="34" rx="4" fill="{WASH}"/><text class="mid" x="{TW/2:g}" y="56">{t}</text></g>')
        at = lambda i: f"transform: translateX({P*i}px);"; z = round(lead+dt*len(log), 2); i0, iz = log[0][0], log[-1][0]
        ring = [(0, "opacity: 0; "+at(i0)), (round(lead-.25, 2), "opacity: 0; "+at(i0)), (lead, "opacity: 1; "+at(i0))]
        for n in range(1, len(log)): ring += [(round(lead+dt*n-.15, 2), "opacity: 1; "+at(log[n-1][0])), (round(lead+dt*n+.1, 2), "opacity: 1; "+at(log[n][0]))]
        ring += [(z, "opacity: 1; "+at(iz)), (round(z+.3, 2), "opacity: 0; "+at(iz)), (F.T, "opacity: 0; "+at(iz))]
        F.add(f'<rect x="{x0-2}" y="32" width="{P+TW+4}" height="38" rx="6" fill="none" stroke="{BLUE}" stroke-width="2" class="{F.anim(ring, EASE)}"/>')
        for n in range(len(log)+1):
            a = lead+dt*(n-1) if n else 0; c = F.on(round(a, 2), round(lead+dt*n, 2)) if n < len(log) else F.on(round(a, 2))
            F.text(x0+147, 98, f'<tspan class="num">{n}</tspan> comparison{"s"*(n != 1)}', "soft mid "+c)
    F.save("moving/sorts.svg", "Bubble sort and insertion sort on the same six words. The outline is the pair being\n       compared; a pair in the wrong order swaps places.")


def kernels():
    """A race that is a picture: filled in block by block, in two passes and in one"""
    stall, first, second, one = 1.7, 10.2, 6.2, 8.4                # milliseconds, made up
    two = round(stall+first+second, 1); slow, lead = .42, .5       # seconds a millisecond, seconds before the start
    COLS, ROWS, P, S = 14, 6, 24, 21; W = COLS*P-3; R = 720-W; at = lambda t: round(lead+t*slow, 2)
    F = Fig(720, 246, at(two)+3.6)
    def shade(c, r):                               # a blood vessel that forks, dark where the echo is strong
        d = min(abs(r-(4.2-.32*c)), abs(r-(1.6+.24*(c-7))) if c >= 7 else 9)
        return "#"+f"{round(232-140*math.exp(-(d/.75)**2)-14*((c*7+r*5) % 3)/2):02x}"*3
    def cells(ox, passes):                         # a block is blue while it is worked on, and the last pass leaves its grey
        for r in range(ROWS):
            for c in range(COLS):
                rest = PALE; k = [(0, f"fill: {rest};")]
                for n, (a, b) in enumerate(passes, 1):
                    t = at(a)+(r*COLS+c)*(at(b)-at(a)-.45)/(COLS*ROWS-1); done = shade(c, r) if n == len(passes) else "#cfd6f8"
                    k += [(round(t, 2), f"fill: {rest};"), (round(t+.1, 2), f"fill: {BLUE};"), (round(t+.45, 2), f"fill: {done};")]; rest = done
                F.rect(ox+P*c, 52+P*r, S, S, PALE, 3, F.anim(k+[(F.T, f"fill: {rest};")], "linear"))
    def track(ox, a, b, color, extra=""):          # the bar under a picture, from a to b
        grow = F.anim([(0, "transform: scaleX(0);"), (at(a), "transform: scaleX(0);"), (at(b), "transform: scaleX(1);"), (F.T, "transform: scaleX(1);")], "linear")
        F.rect(ox+W*a/two, 205, W*(b-a)/two, 7, color, 2, grow, f' style="transform-origin: {num(ox+W*a/two)}px 0"{extra}')
    for ox, title, sub in ((0, "two kernels", "goes over the picture twice"), (R, "one kernel", "goes over it once")):
        F.text(ox, 16, title); F.text(ox, 38, sub, "soft"); F.rect(ox, 205, W, 7, BAR)
        for i in range(COLS*ROWS): F.rect(ox+P*(i % COLS), 52+P*(i//COLS), S, S, PALE, 3)
    F.begin()
    cells(0, [(stall, stall+first), (stall+first, two)]); cells(R, [(0, one)])
    track(0, 0, stall, RED, ' opacity="0.75"'); track(0, stall, two, "#bbb"); track(R, 0, one, BLUE)
    for x, ms in ((W, two), (720, one)):
        n = round(ms*slow*30); F.strip(x, 16, 90, [f'<tspan class="num">{ms*i/n:.1f}</tspan> ms' for i in range(n+1)], lead, at(ms))
    F.text(0, 236, "waiting for memory", "bad "+F.between(.1, at(stall)-.25))
    F.text(0, 236, "first pass, interpolating", "soft "+F.between(at(stall), at(stall+first)-.25))
    F.text(0, 236, "second pass, adding up", "soft "+F.between(at(stall+first), at(two)-.1))
    F.text(0, 236, "done", "soft "+F.fade(at(two)+.15))
    F.text(R, 236, "interpolating and adding up", "soft "+F.between(.1, at(one)-.1))
    F.text(R, 236, "done", "soft "+F.between(at(one)+.15, at(two)-.1))
    F.text(R, 236, f'<tspan class="num">{two-one:.1f}</tspan> ms sooner', "hot "+F.fade(at(two)+.15))
    F.end()
    F.save("moving/kernels.svg", "Beamforming one batch of frames with two kernels and with one, on the same clock.\n       Each square is a block of pixels. The times are made up.")


def playhead():
    """The guide's flame graph, filling in as its steps run"""
    todo = flame(flame_block()); total = todo[0][3]; begins = {name: t for name, _, t, *_ in todo}
    slow, lead, H = .42, .4, 24; at = lambda t: round(lead+t*slow, 2)       # seconds a millisecond, seconds before the start, height of a row
    top = max(row for _, row, *_ in todo); F = Fig(660, 34+(top+1)*H+30, at(total)+3.2); k = F.w/total; base = 34+top*H
    F.text(0, 16, "one batch of frames")
    for _, row, t, ms, *_ in todo: F.rect(k*t, base-H*row, k*ms-1, H-1, PALE, 0)
    F.begin(); n = round(total*slow*30); F.strip(F.w, 16, 90, [f'<tspan class="num">{total*i/n:.1f}</tspan> ms' for i in range(n+1)], lead, at(total))
    for name, row, t, ms, color, ink in todo:
        grow = F.anim([(0, "transform: scaleX(0);"), (at(t), "transform: scaleX(0);"), (at(t+ms), "transform: scaleX(1);"), (F.T, "transform: scaleX(1);")], "linear")
        F.rect(k*t, base-H*row, k*ms-1, H-1, color, 0, grow, f' style="transform-origin: {num(k*t)}px 0"')
        w = width(name, 14); seen = at(t+min((w+2)/k, ms))                  # the name waits until its box is behind it
        F.text(k*t+6, base-H*row+16.5, name, F.fade(seen, .2), f' style="font-size: 14px; fill: {ink}" textLength="{num(w)}"')
    end = f"transform: translateX({num(F.w-1.5)}px);"
    F.add(f'<path d="M.75 30V{base+H+3}" stroke="{GREY}" stroke-width="1.5" class="{F.anim([(0, "transform: none;"), (lead, "transform: none;"), (at(total), end), (F.T, end)], "linear")}"/>')
    says = [(0, "getting the echoes onto the GPU"), (begins["demod"], "finding which echoes belong to which pixel"), (begins["das"], "adding up the echoes for every pixel"), (begins["compound"], "tidying up and copying back")]
    for (a, words), b in zip(says, [a for a, _ in says[1:]]+[None]):
        F.text(0, base+H+22, words, "soft "+(F.between(at(a), at(b)-.25) if b else F.fade(at(a))))
    F.end(); F.save("flame/playhead.svg", "The flame graph in the post, filling in as time passes. The line is the time.")


if __name__ == "__main__":
    figures = [adder, array, systolic, flipflop, stepsize, noise, drift, gcd, fill, sorts, kernels, playhead]
    names = sys.argv[1:] or [d.__name__ for d in figures]
    if wrong := set(names) - {d.__name__ for d in figures}:
        sys.exit("no such figure: " + ", ".join(sorted(wrong)))
    for draw in figures:
        if draw.__name__ in names:
            draw()
