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
SITE = "https://saistars.com"
DESC = {
 "home": "SaiStar (ψ*) is a U.S.-based scientific research corporation. Its R&D division ψ*lab builds machine-learning, quantum-chemistry and multiscale simulation methods for materials, porous media, reservoirs, groundwater and biomedical systems.",
 "industrial": "Computational R&D for industry from SaiStar: research support, conducted projects and consulting in energy, materials, subsurface, water and life sciences.",
 "academic": "SaiStar academic projects: research collaborations, computational work packages, grant support, graduate mentorship and methods training.",
 "capability": "Capability statement of SaiStar Solutions Inc.: core competencies, R&D programs, key personnel, NAICS codes and contact.",
 "co2": "Molecular-dynamics and Monte Carlo simulation of CO₂ capture from flue gas in porous sorbents such as metal–organic frameworks and zeolites, with animated illustrations of selectivity, water competition, diffusion and regeneration, from ψ*lab Program 3.",
 "subsurface": "Program 3 of ψ*lab: multiphase flow in porous and fractured rock from the pore to the reservoir, for CO₂ storage, hydrogen storage, geothermal energy and enhanced oil recovery, with an animated illustration of CO₂ trapping in a pore network.",
 "rtpinn": "Reactive transport PINN models from ψ*lab Program 3: physics-informed neural networks trained on CrunchFlow simulations of olivine serpentinization to lizardite, magnetite and brucite, running in the browser, with an animated illustration of the reaction front and the network.",
 "drug": "Molecular-dynamics study from ψ*lab Program 5 of doxorubicin and curcumin co-loaded on graphene oxide at pH 7.4 and 5.0, testing pH-triggered selective drug release, with animated illustrations of the molecules and of the carrier's path into a tumour cell.",
 "lithium": "ψ*lab Program 7, critical minerals: a 2-D CrunchFlow reactive transport study of in-situ sulfuric acid leaching of spodumene for lithium, with animated maps, synchronized well data and four kinetic cases.",
 "mlip": "ψ*lab Program 8, machine learning in materials science: a MACE-MP-0 foundation potential fine-tuned on DFT+U data for Fe-bearing olivine–water interfaces and refined by active learning, with animated message passing, digitized force errors, phonons and interfacial water.",
 "reels": "ψ*Reels from SaiStar ψ*lab: short animated science reels with real simulation curves, made for LinkedIn and social media. Reel 01: in-situ lithium leaching, same well signal and 23-fold different lithium recovery.",
 "cuzeo": "ψ*lab Program 2 project: which single-copper species sit in the Cu-SSZ-13 zeolite during stepwise methane-to-methanol conversion, studied with periodic DFT and ab initio thermodynamics, with animated cycle, candidate-site gallery, digitized stability maps and functional sensitivity.",
 "nextgen": "Next-generation universities and education in the intelligence era: skills-based learning, AI tutors, verifiable credentials and the Nuvisca Institute initiative, with research, education and publication services and a request form for students, research groups, researchers and universities.",
 "pfas": "ψ*lab Program 10, PFAS destruction: animated unzipping of a PFOA molecule, three ways to break C–F bonds (electrochemical oxidation, hydrated electrons, plasma) and a concentrate-then-destroy treatment train for groundwater.",
 "geoh2": "ψ*lab Program 9, Geologic Hydrogen and Planetary Energy & Mining: how serpentinization of iron-rich rock makes hydrogen, the temperature window, stacked stimulation levers toward a 10⁴–10⁵ speed-up and a stimulated well field, with animated illustrations.",
 "erw": "ψ*lab Program 4: a time-resolved reanalysis of leachate cation charge and alkalinity in enhanced rock weathering soil columns, with an animated column, digitized curves and each rock's cation fingerprint.",
 "olivine": "Molecular-dynamics movies of water at forsterite and fayalite olivine (010) surfaces, bare and hydroxylated, from ψ*lab Program 3 on reservoirs and subsurface energy.",
 "geo": "Subsurface projects of ψ*lab Program 3 with animated illustrations: CO₂ storage in saline aquifers, underground hydrogen storage, geothermal heat from fractured rock and contaminant plumes in aquifers, modelled with reservoir simulation, fracture networks, percolation theory and ML surrogates.",
}
pages = {"home": "index.html", "industrial": "industrial.html", "academic": "academic.html", "capability": "capability.html", "olivine": "olivine-water.html", "co2": "co2-capture.html", "subsurface": "porous-media.html", "geo": "subsurface.html", "rtpinn": "reactive-transport-pinn.html", "drug": "drug-delivery.html", "lithium": "lithium-leaching.html", "mlip": "ml-potentials.html", "erw": "enhanced-weathering.html", "geoh2": "geologic-hydrogen.html", "pfas": "pfas-destruction.html", "nextgen": "next-generation-education.html", "cuzeo": "copper-zeolite-catalysis.html", "reels": "reels.html"}
cur = {"industrial": "CUR_IND", "academic": "CUR_ACA", "capability": "CUR_CAP"}
(root / "dist").mkdir(exist_ok=True)
import shutil
site = root / "site"
shutil.rmtree(site, ignore_errors=True); (site / "assets").mkdir(parents=True)
media = root / "assets" / "media"
if media.exists(): shutil.copytree(media, site / "media")
for a in ["moradi.jpg", "sahimi.jpg", "saistar-lockup-dark.png", "saistar-logo-dark.png", "saistar-logo.png", "saistar-icon.svg"]:
    shutil.copy(root / "assets" / a, site / "assets" / a)
(site / "CNAME").write_text("saistars.com\n")
(site / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
# research movies: assets/media/<id>.mp4 (+ optional .webm and _poster.png); a placeholder shows until the files exist
MOVIES = [
 ("Fo010_bare", "Forsterite (010), bare surface", "Mg₂SiO₄ slab freshly cleaved, in contact with water.", ["Mg", "Bare"]),
 ("Fo010_OH", "Forsterite (010), hydroxylated", "The same surface with its sites capped by hydroxyl groups; chloride ions (yellow) in the water.", ["Mg", "Hydroxylated"]),
 ("Fa010_bare", "Fayalite (010), bare surface", "The iron end member Fe₂SiO₄, freshly cleaved, in contact with water.", ["Fe", "Bare"]),
 ("Fa010_OH", "Fayalite (010), hydroxylated", "The iron surface with its sites capped by hydroxyl groups; chloride ions (yellow) in the water.", ["Fe", "Hydroxylated"]),
]
SLAB = '<svg viewBox="0 0 320 180" aria-hidden="true"><g fill="#4e9bff" fill-opacity=".25">' + "".join(C(16 + i*24, y, 5) for i in range(13) for y in (22, 40, 140, 158)) + '</g><rect x="0" y="66" width="320" height="48" fill="#4e9bff" fill-opacity=".45"/><g fill="#f2a516">' + "".join(C(16 + i*24, 90, 6) for i in range(13)) + '</g></svg>'
def movie(mid, title, text, tags):
    if (media / f"{mid}.mp4").exists():
        pf = next((f"{mid}_poster.{e}" for e in ("jpg", "png") if (media / f"{mid}_poster.{e}").exists()), None)
        poster = f' poster="media/{pf}"' if pf else ""
        webm = f'<source src="media/{mid}.webm" type="video/webm">' if (media / f"{mid}.webm").exists() else ""
        frame = f'<video autoplay muted loop playsinline controls preload="metadata"{poster} aria-label="{title}">{webm}<source src="media/{mid}.mp4" type="video/mp4"></video>'
    else:
        frame = f'<div class="pending">{SLAB}<span>Movie in preparation</span></div>'
    t = "".join(f"<span>{x}</span>" for x in tags)
    return f'    <figure class="mov"><div class="frame">{frame}</div><figcaption><b>{title}</b><span>{text}</span><div class="tags">{t}</div></figcaption></figure>'
art["ERWDATA"] = (root / "assets" / "data" / "erw_columns.json").read_text().strip()
art["MACEDATA"] = (root / "assets" / "data" / "mace_olivine.json").read_text().strip()
art["CUMAPS"] = (root / "assets" / "data" / "cu_maps.json").read_text().strip()
import json as _j
art["LITS"] = _j.dumps(_j.loads((root / "assets" / "data" / "li_leach.json").read_text())["ts"], separators=(",", ":"))
_cm = _j.loads((root / "assets" / "data" / "cu_maps.json").read_text())
art["CUREEL"] = _j.dumps({"m1": _cm["m1"], "m2": _cm["m2"], "star": [round((_cm["C3"][0] - _cm["T"][0]) / (_cm["T"][1] - _cm["T"][0]), 4), round((_cm["logp"][0] - _cm["C3"][1]) / (_cm["logp"][0] - _cm["logp"][1]), 4)]}, separators=(",", ":"))
art["LIDATA"] = (root / "assets" / "data" / "li_leach.json").read_text().strip()
art["MOVIES"] = "\n".join(movie(*m) for m in MOVIES)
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
    # public site: no preview-only meta, plus SEO and social tags
    url = SITE + "/" + ("" if out == "index.html" else out[:-5])  # clean URLs: the host serves /page for page.html
    pub = (f'<title>{title}</title>\n<meta name="description" content="{DESC[key]}">\n<link rel="canonical" href="{url}">\n'
           f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="SaiStar">\n<meta property="og:title" content="{title}">\n'
           f'<meta property="og:description" content="{DESC[key]}">\n<meta property="og:url" content="{url}">\n<meta property="og:image" content="{SITE}/assets/saistar-logo.png">\n'
           f'{FONTS}\n<style>\n{css}\n{page_css}</style>\n')
    # internal links use clean URLs too, so no link points at an address that redirects
    (site / out).write_text(re.sub(r'href="(index|industrial|academic|capability|olivine-water|co2-capture|porous-media|subsurface|reactive-transport-pinn|drug-delivery|lithium-leaching|ml-potentials|enhanced-weathering|geologic-hydrogen|pfas-destruction|next-generation-education|copper-zeolite-catalysis|reels)\.html', lambda m: 'href="' + ("./" if m.group(1) == "index" else m.group(1)), full.replace(meta, pub)))
    # artifact: the home page is wrapped by the host, so it carries content only; subpages are full documents
    (root / "dist" / out).write_text(meta + body if key == "home" else full)
# Nuvisca prototype (copied from github.com/rasoulmoradi849-lab/NuvisCA prototype/), served at /nuvisca/
nv = root / "nuvisca"
if nv.exists():
    (site / "nuvisca").mkdir()
    for a in ["curricula.js", "emblem.png", "logo-full.png"]:
        shutil.copy(nv / a, site / "nuvisca" / a)
    h = (nv / "index.html").read_text()
    ASK = "Online accounts are not open yet. To ask about Nuvisca, use the request form at saistars.com."
    for short in ["Sign in to claude.ai to register", "Sign in to claude.ai to enroll", "Sign in to claude.ai first"]:
        h = h.replace(short, "Opens soon")
    h = re.sub(r'<p class="big">Sign in to \w+</p>', '<p class="big">Opening soon</p>', h)
    h = re.sub(r'[^.<>`"]*claude\.ai[^.<>`"]*\.?', " " + ASK, h)
    h = re.sub(r'(\s*' + re.escape(ASK) + r')+', " " + ASK, h)
    bar = ('<div style="background:#0b1f3a;color:#e6ecf7;font:14px/1.45 system-ui,sans-serif;padding:9px 16px;text-align:center">'
           'Preview of the Nuvisca Institute website, presented by <a href="https://saistars.com/next-generation-education" style="color:#ffcf6e">SaiStar</a>. '
           'Applications and student accounts are not open yet. <a href="https://saistars.com/next-generation-education#request" style="color:#ffcf6e">Ask about Nuvisca</a></div>')
    h = h.replace("Sign in to get started", "Accounts opening soon")
    h = h.replace("Open this page signed in, with access from Nuvisca. ", "").replace("Open this page signed in, with access from Nuvisca.", "")
    i = h.index("<style>")   # the prototype is an artifact body: give it a full document
    h = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
         '<meta name="description" content="Nuvisca Institute of Science &amp; Technology: an AI-native institute for the intelligence era, with skills-based programs and verifiable credentials. Website preview presented by SaiStar.">\n'
         '<link rel="icon" href="emblem.png" type="image/png">\n' + h[:i] + '</head>\n<body>\n' + bar + h[i:] + '\n</body>\n</html>\n')
    (site / "nuvisca" / "index.html").write_text(h)
    pages_extra = ["nuvisca/"]
else:
    pages_extra = []
(site / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}/{'' if o == 'index.html' else o[:-5]}</loc></url>\n" for o in pages.values()) + "".join(f"  <url><loc>{SITE}/{x}</loc></url>\n" for x in pages_extra) + "</urlset>\n")
shutil.make_archive(str(root / "saistars-site"), "zip", site)
print("built", ", ".join(pages.values()), "+ site/ and saistars-site.zip")
