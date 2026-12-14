# SaiStar / SaiStar — brand and website

SaiStar Solutions Inc. (brand ψ* SaiStar); R&D division: ψ*lab. Website: saistars.com.

## Website
- `index.html` (home), `industrial.html` (Industrial projects), `academic.html`, `capability.html` (printable one-page capability statement) (Academic projects): standalone static pages
- `src/`: sources (`base.css`, `header.html`, `footer.html`, `home.html`, `industrial.html`, `academic.html`, `capability.html` (printable one-page capability statement))
- `build.py`: run `python3 build.py` to rebuild the pages (and `dist/`, the artifact preview copy)

Prototype notes: the contact form is not connected, and hello@araz.ai is a sample address.

## Logo (`assets/`)
Vector rebuild of the approved design (`araz-logo-original.png`): an integral from A to Z with sphere limits and a silver orbit.
- `araz-logo.svg` / `araz-logo-dark.svg`: full logo with tagline (light / dark backgrounds)
- `araz-logo-compact.svg` / `araz-logo-compact-dark.svg`: header lockup, no tagline
- `araz-logo-mark.svg` / `araz-logo-mark-dark.svg`: symbol only
- `araz-icon.svg`: square app icon / favicon
- PNG exports of each; `tools/make_logo.py` regenerates the SVGs (needs fontTools, Literata 700 and Geist 500 TTFs)


## Brand (December 2026)

The site was rebranded to **SaiStar — Scientific AI in Science-Technology Advanced Research**. Logo files: `assets/saistar-logo.png` (light), `assets/saistar-logo-dark.png` (for dark backgrounds), `assets/saistar-lockup*.png` (without tagline), `assets/saistar-icon.svg` (favicon), `assets/saistar-logo-original.png` (as supplied). The previous Araz AI logos are kept in `assets/archive-araz/`.
