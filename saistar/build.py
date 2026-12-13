"""Builds the SaiStar site (home + industrial + academic + capability) from src/.

Outputs:
  index.html, industrial.html, academic.html   standalone pages for static hosting
  dist/                                         the same pages for the artifact preview
"""
import math, pathlib, re
root = pathlib.Path(__file__).parent
src = root / "src"
css = (src / "base.css").read_text()
header = (src / "header.html").read_text()
footer = (src / "footer.html").read_text()
logo = '<img src="assets/saistar-lockup-dark.png" alt="SaiStar" width="900" height="270">'
logo_full = '<img src="assets/saistar-logo-dark.png" alt="SaiStar, Scientific AI in Science-Technology Advanced Research" width="1200" height="428">'

def C(x, y, r, extra=""): return f'<circle cx="{x}" cy="{y}" r="{r}"{extra}/>'
grida = "".join(C(30 + i*40, 30 + j*30, 7) for i in range(7) for j in (0, 2))
layers = "".join(C(40 + i*30, y, 6) for i in range(8) for y in (30, 60, 90))
surf = "".join(C(40 + i*22, 72, 8) for i in range(11))
mof = "".join(f'<polygon points="{" ".join(f"{cx+28*math.cos(math.pi/3*k):.1f},{60+28*math.sin(math.pi/3*k):.1f}" for k in range(6))}"/>' for cx in (60, 150, 240)) + '<path d="M88 60H122M178 60H212"/>'
L = [(50, [30, 60, 90]), (130, [20, 47, 74, 101]), (210, [35, 60, 85]), (260, [60])]
nf = []
for (x1, a), (x2, b) in zip(L, L[1:]):
    nf += [f'<line x1="{x1}" y1="{p}" x2="{x2}" y2="{q}" stroke="#4e9bff" stroke-opacity=".35"/>' for p in a for q in b]
for k, (x, ys) in enumerate(L):
    nf += [C(x, y, 7 if k < 3 else 9, f' fill="{"#12a9c6" if k == 3 else "#4e9bff"}"') for y in ys]
art = {"GRIDA": grida, "LAYERS": layers, "SURF": surf, "MOF": mof, "NETFA": "".join(nf)}

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&family=Geist+Mono:wght@500&family=Literata:ital,wght@1,600&display=swap" rel="stylesheet">'
pages = {"home": "index.html", "industrial": "industrial.html", "academic": "academic.html", "capability": "capability.html"}
cur = {"industrial": "CUR_IND", "academic": "CUR_ACA", "capability": "CUR_CAP"}
(root / "dist").mkdir(exist_ok=True)
for key, out in pages.items():
    body = (src / f"{key}.html").read_text()
    title = re.search(r"<!--TITLE (.*?) -->", body).group(1)
    search = re.search(r"<!--SEARCH (.*?) -->", body, re.S).group(1)
    body = re.sub(r"<!--(TITLE|SEARCH).*?-->\n?", "", body, flags=re.S)
    page_css = ""
    m = re.match(r"\s*<style>(.*?)</style>", body, re.S)
    if m: page_css, body = m.group(1), body[m.end():]
    h = header
    for k, v in cur.items(): h = h.replace("{{%s}}" % v, ' aria-current="page"' if k == key else "")
    body = body.replace("{{HEADER}}", h).replace("{{FOOTER}}", footer).replace("{{LOGO_FULL_DARK}}", logo_full).replace("{{LOGO_DARK}}", logo)
    for k, v in art.items(): body = body.replace("{{%s}}" % k, v)
    assert "{{" not in body, (key, re.findall(r"\{\{\w+\}\}", body))
    meta = f'<title>{title}</title>\n<meta name="claude:search" content="{search}">\n<meta name="claude:viewport-fit-sides" content="cover">\n{FONTS}\n<style>\n{css}\n{page_css}</style>\n'
    full = f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<link rel="icon" href="assets/saistar-icon.svg" type="image/svg+xml">\n{meta}</head>\n<body>\n{body}\n</body>\n</html>\n'
    (root / out).write_text(full)
    # artifact: the home page is wrapped by the host, so it carries content only; subpages are full documents
    (root / "dist" / out).write_text(meta + body if key == "home" else full)
print("built", ", ".join(pages.values()))
