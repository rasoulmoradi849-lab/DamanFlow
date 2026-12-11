"""Builds the Araz AI prototype site: inlines the logo mark and the station drawings."""
import pathlib, re
root = pathlib.Path(__file__).parent
page = (root / "src/page.html").read_text()
mark = (root / "assets/araz-logo-mark.svg").read_text()
inner = re.search(r"<title>Araz AI</title>(.*)</svg>", mark, re.S).group(1)
inner = inner.replace("#0b4f8a", "var(--blue)").replace("#c1121f", "var(--red)").replace("#10131a", "var(--ink)")
mark_svg = f'<svg viewBox="0 0 190 146" aria-hidden="true">{inner}</svg>'
# layered-oxide lattice: Li (carmine), transition metal (blue), oxygen (white)
lat = []
for r, (kind, y) in enumerate([("O", 26), ("TM", 50), ("O", 74), ("Li", 98), ("O", 122), ("TM", 146)]):
    off = 0 if r % 2 == 0 else 14
    for i in range(7):
        x = 16 + off + i * 28
        if x > 190: continue
        fill, rad = {"O": ("#ffffff", 6), "TM": ("#5aa9ff", 9), "Li": ("#ff8a92", 7)}[kind]
        lat.append(f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{fill}"/>')
lat.insert(0, '<rect x="4" y="86" width="192" height="24" fill="#ff8a92" fill-opacity=".14"/>')
# neural network: 3 - 5 - 2
layers = [(36, [40, 80, 120]), (100, [20, 50, 80, 110, 140]), (164, [60, 100])]
net = []
for (x1, ys1), (x2, ys2) in zip(layers, layers[1:]):
    for a in ys1:
        for b in ys2:
            net.append(f'<line x1="{x1}" y1="{a}" x2="{x2}" y2="{b}" stroke="rgba(255,255,255,.3)" stroke-width="1.2"/>')
for li, (x, ys) in enumerate(layers):
    col = ["#ffffff", "#5aa9ff", "#ff8a92"][li]
    net += [f'<circle cx="{x}" cy="{y}" r="9" fill="{col}"/>' for y in ys]
out = page.replace("{{MARK}}", mark_svg).replace("{{LATTICE}}", "".join(lat)).replace("{{NET}}", "".join(net))
(root / "artifact.html").write_text(out)
head = '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<link rel="icon" href="assets/araz-icon.svg" type="image/svg+xml">\n'
body_split = out.index("</style>") + len("</style>")
(root / "index.html").write_text(head + out[:body_split] + "\n</head>\n<body>\n" + out[body_split:] + "\n</body>\n</html>\n")
print("built")
