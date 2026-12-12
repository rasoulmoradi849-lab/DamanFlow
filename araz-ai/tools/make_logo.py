import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
F, OUT = sys.argv[1], sys.argv[2]
LM = TTFont(f"{F}/LibertinusMath.ttf"); LIT = {w: TTFont(f"{F}/Literata-{w}.ttf") for w in (400, 600, 700)}
def glyph(font, name, size, x, y, fill):
    gs = font.getGlyphSet(); s = size / font["head"].unitsPerEm
    pen = SVGPathPen(gs); gs[name].draw(TransformPen(pen, (s, 0, 0, -s, x, y)))
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', gs[name].width * s
def text(font, t, size, x, y, fill, track=0):
    cmap = font.getBestCmap(); out = []; cx = x
    for ch in t:
        p, w = glyph(font, cmap[ord(ch)], size, cx, y, fill); out.append(p); cx += w + track
    return "".join(out), cx - x - track
cm = LM.getBestCmap()
mA, mZ = cm.get(0x1D434), cm.get(0x1D44D)  # math italic A, Z
def mark(ink, blue, red, ox=0):
    p = []
    # integral glyph: bounds y -289..810 at 1000 upm; size 120 -> height ~132
    g, _ = glyph(LM, "integral", 120, ox + 6 - 50 * 0.12, 105, blue); p.append(g)
    z, _ = glyph(LM, mZ, 30, ox + 52, 22, red); p.append(z)
    a, _ = glyph(LM, mA, 30, ox + 30, 150, red); p.append(a)
    ai, w = text(LIT[700], "AI", 62, ox + 74, 96, ink, -1); p.append(ai)
    return "".join(p), 74 + w
def svg(vb, body, label): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{label}"><title>Araz AI</title>{body}</svg>\n'
INK, BLUE, RED, GREY = "#0c1220", "#0b4f8a", "#c1121f", "#4d5668"
m, mw = mark(INK, BLUE, RED)
open(f"{OUT}/araz-logo-mark.svg", "w").write(svg(f"-14 -12 {mw+30:.0f} 178", m, "Araz AI logo: the integral from A to Z of AI"))
def full(ink, grey, rule, blue, red):
    b, mw = mark(ink, blue, red); x = mw + 26
    b += f'<line x1="{x}" y1="30" x2="{x}" y2="130" stroke="{rule}" stroke-width="2"/>'
    t1, w1 = text(LIT[600], "Araz AI", 54, x + 26, 92, ink, -1); t2, w2 = text(LIT[400], "Advanced Research, A to Z", 17, x + 28, 122, grey)
    return b + t1 + t2, x + 28 + max(w1, w2) + 16
b, W = full(INK, GREY, "#d6d9e0", BLUE, RED)
open(f"{OUT}/araz-logo.svg", "w").write(svg(f"-14 -12 {W+24:.0f} 178", b, "Araz AI — Advanced Research, A to Z"))
b, W = full("#f2f4f8", "#b6bdcc", "#3a4152", "#8cc2ff", "#ff6b75")
open(f"{OUT}/araz-logo-dark.svg", "w").write(svg(f"-14 -12 {W+24:.0f} 178", b, "Araz AI — Advanced Research, A to Z"))
mi, mw2 = mark("#ffffff", "#8cc2ff", "#ff6b75")
icon = f'<rect width="200" height="200" rx="40" fill="#071e36"/><g transform="translate({(200-mw2)/2+4:.1f} 26)">{mi}</g>'
open(f"{OUT}/araz-icon.svg", "w").write(svg("0 0 200 200", icon, "Araz AI icon"))
print("ok", mA, mZ)
