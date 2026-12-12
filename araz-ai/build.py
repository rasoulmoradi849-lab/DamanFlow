"""Builds the Araz AI prototype site: inlines the logo mark and the station drawings."""
import pathlib, re
root = pathlib.Path(__file__).parent
page = (root / "src/page.html").read_text()
mark = (root / "assets/araz-logo-mark.svg").read_text()
inner = re.search(r"<title>Araz AI</title>(.*)</svg>", mark, re.S).group(1)
inner = inner.replace("#0b4f8a", "#8cc2ff").replace("#c1121f", "#ff6b75").replace("#0c1220", "#ffffff")
vb = re.search(r'viewBox="([^"]+)"', mark).group(1)
mark_svg = f'<svg viewBox="{vb}" aria-hidden="true">{inner}</svg>'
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
def C(x,y,r,extra=""): return f'<circle cx="{x}" cy="{y}" r="{r}"{extra}/>'
grida="".join(C(30+i*40,30+j*30,7) for i in range(7) for j in (0,2) )
layers="".join(C(40+i*30,y,6) for i in range(8) for y in (30,60,90))
surf="".join(C(40+i*22,72,8) for i in range(11))
import math
mof="".join(f'<polygon points="{" ".join(f"{cx+28*math.cos(math.pi/3*k):.1f},{60+28*math.sin(math.pi/3*k):.1f}" for k in range(6))}"/>' for cx in (60,150,240))+'<path d="M88 60H122M178 60H212"/>'
L=[(50,[30,60,90]),(130,[20,47,74,101]),(210,[35,60,85]),(260,[60])]
nf=[]
for (x1,a),(x2,b) in zip(L,L[1:]):
    nf+= [f'<line x1="{x1}" y1="{p}" x2="{x2}" y2="{q}" stroke="#5aa2ff" stroke-opacity=".35"/>' for p in a for q in b]
for k,(x,ys) in enumerate(L):
    nf+= [C(x,y,7 if k<3 else 9,f' fill="{"#ff5a66" if k==3 else "#5aa2ff"}"') for y in ys]
out = page.replace("{{MARK}}", mark_svg)
for k,v in {"GRIDA":grida,"LAYERS":layers,"SURF":surf,"MOF":mof,"NETFA":"".join(nf)}.items(): out=out.replace("{{%s}}"%k,v)
(root / "artifact.html").write_text(out)
head = '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<link rel="icon" href="assets/araz-icon.svg" type="image/svg+xml">\n'
body_split = out.index("</style>") + len("</style>")
(root / "index.html").write_text(head + out[:body_split] + "\n</head>\n<body>\n" + out[body_split:] + "\n</body>\n</html>\n")
print("built")
