"""Araz AI logo v3: vector rebuild of the approved raster design (integral with sphere limits, silver orbit)."""
import sys, math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
F, OUT = sys.argv[1], sys.argv[2]
LIT = TTFont(f"{F}/Literata-700.ttf"); GE = TTFont(f"{F}/Geist-500.ttf")
def text(font, t, size, x, y, fill, track=0):
    gs = font.getGlyphSet(); cmap = font.getBestCmap(); s = size / font["head"].unitsPerEm; out = []; cx = x
    for ch in t:
        n = cmap[ord(ch)]; pen = SVGPathPen(gs); gs[n].draw(TransformPen(pen, (s, 0, 0, -s, cx, y))); out.append(pen.getCommands()); cx += gs[n].width * s + track
    return f'<path fill="{fill}" d="{" ".join(out)}"/>', cx - x - track
def bez(p0, p1, p2, p3, n):
    pts = []
    for i in range(n):
        t = i / n; u = 1 - t
        pts.append(tuple(u**3*a + 3*u*u*t*b + 3*u*t*t*c + t**3*d for a, b, c, d in zip(p0, p1, p2, p3)))
    return pts
T, B = (152, 46), (52, 182)
center = bez(T, (134, 18), (110, 34), (106, 70), 24) + bez((106, 70), (102, 100), (96, 130), (92, 152), 24) + bez((92, 152), (88, 178), (70, 190), B, 24) + [B]
def integral_path():
    n = len(center); L, R = [], []
    for i, (x, y) in enumerate(center):
        a = center[max(i-1, 0)]; b = center[min(i+1, n-1)]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy) or 1
        nx, ny = -dy/d, dx/d; t = i/(n-1); w = 1.6 + 5.4*math.sin(math.pi*t)**1.3
        L.append((x+nx*w, y+ny*w)); R.append((x-nx*w, y-ny*w))
    pts = L + R[::-1]
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
def mark(id_, navy, silver_a, silver_b, g1, g2, g3, ball1, ball1b, ball2, ball2b, sx=0):
    defs = f'''<defs><linearGradient id="{id_}i" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{g1}"/><stop offset=".55" stop-color="{g2}"/><stop offset="1" stop-color="{g3}"/></linearGradient>
<linearGradient id="{id_}o" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{silver_a}"/><stop offset=".5" stop-color="{silver_b}"/><stop offset="1" stop-color="{silver_a}" stop-opacity=".2"/></linearGradient>
<radialGradient id="{id_}b1" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="{ball1b}"/><stop offset="1" stop-color="{ball1}"/></radialGradient>
<radialGradient id="{id_}b2" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="{ball2b}"/><stop offset="1" stop-color="{ball2}"/></radialGradient></defs>'''
    orbit = f'<ellipse cx="150" cy="128" rx="142" ry="36" transform="rotate(-13 150 128)" fill="none" stroke="url(#{id_}o)" stroke-width="3.2"/>'
    integ = f'<path d="{integral_path()}" fill="url(#{id_}i)"/>'
    balls = f'<circle cx="{T[0]}" cy="{T[1]}" r="10" fill="url(#{id_}b1)"/><circle cx="{B[0]}" cy="{B[1]}" r="10.5" fill="url(#{id_}b2)"/>'
    z, _ = text(LIT, "Z", 38, 168, 46, navy); a, _ = text(LIT, "A", 38, 56, 232, navy)
    ai, w = text(LIT, "AI", 122, 128, 182, navy, -2)
    return defs + orbit + integ + balls + z + a + ai, 128 + w
def svg(vb, body, label): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{label}"><title>Araz AI</title>{body}</svg>\n'
LIGHT = dict(navy="#0d2150", silver_a="#c3c9d6", silver_b="#7d879d", g1="#00336f", g2="#0477b5", g3="#018baa", ball1="#0058a3", ball1b="#4fb0f0", ball2="#017e9c", ball2b="#5fd3e6")
DARK = dict(navy="#ffffff", silver_a="#5d6a85", silver_b="#c9d2e3", g1="#4ea3ff", g2="#2aa8de", g3="#3cc7d9", ball1="#1e84e0", ball1b="#9fd6ff", ball2="#139fbd", ball2b="#a6f0fa")
for name, pal in (("", LIGHT), ("-dark", DARK)):
    m, mw = mark("m" + name.strip("-"), **pal)
    open(f"{OUT}/araz-logo-mark{name}.svg", "w").write(svg(f"0 0 {mw+12:.0f} 250", m, "Araz AI logo: the integral from A to Z of AI"))
    m, mw = mark("f" + name.strip("-"), **pal); x = mw + 40
    tag_fill = "#2b3a5c" if not name else "#b9c3d6"; rule = "#b8bfcc" if not name else "#3a4660"
    b = m + f'<line x1="{x}" y1="56" x2="{x}" y2="226" stroke="{rule}" stroke-width="2.5"/>'
    t1, w1 = text(LIT, "Araz AI", 104, x + 40, 168, pal["navy"], -1)
    t2, w2 = text(GE, "Advanced Research, A to Z", 37, x + 42, 222, tag_fill, .5)
    W = x + 42 + max(w1, w2)
    b += t1 + t2 + f'<defs><linearGradient id="u{name}" x1="0" x2="1"><stop offset="0" stop-color="#0477b5" stop-opacity=".2"/><stop offset=".4" stop-color="#029adf"/><stop offset="1" stop-color="#029adf" stop-opacity=".15"/></linearGradient></defs><rect x="{x+42}" y="240" width="{max(w1,w2)}" height="3.5" rx="1.75" fill="url(#u{name})"/>'
    open(f"{OUT}/araz-logo{name}.svg", "w").write(svg(f"0 0 {W+24:.0f} 262", b, "Araz AI — Advanced Research, A to Z"))
m, mw = mark("ic", **DARK)
s = 230 / (mw + 20)
icon = f'<rect width="256" height="256" rx="52" fill="#0b1d42"/><g transform="translate({(256 - mw*s)/2 - 4:.1f} {(256 - 250*s)/2 + 4:.1f}) scale({s:.3f})">{m}</g>'
open(f"{OUT}/araz-icon.svg", "w").write(svg("0 0 256 256", icon, "Araz AI icon"))
print("ok")
# compact header/footer lockups: mark + wordmark, no tagline
for name, pal in (("", LIGHT), ("-dark", DARK)):
    m, mw = mark("c" + (name.strip("-") or "l"), **pal)
    t1, w1 = text(LIT, "Araz AI", 112, mw + 34, 178, pal["navy"], -1)
    open(f"{OUT}/araz-logo-compact{name}.svg", "w").write(svg(f"0 0 {mw + 34 + w1 + 12:.0f} 250", m + t1, "Araz AI"))
print("compact ok")
