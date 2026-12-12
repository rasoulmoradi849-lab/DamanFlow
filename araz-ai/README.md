# Araz AI — brand and website prototype

Araz AI LLC: *Advanced Research, A to Z*. The logo is the integral from A to Z of AI.

- `assets/` — logo files (SVG with outlined type: Libertinus Math integral and italic limits, Literata wordmark; plus PNG exports)
- `tools/make_logo.py` — regenerates the logo SVGs (needs fontTools and the Libertinus Math and Literata TTFs)
  - `araz-logo.svg` / `.png` — full logo, light backgrounds
  - `araz-logo-dark.svg` / `.png` — full logo, dark backgrounds
  - `araz-logo-mark.svg` / `.png` — integral mark only
  - `araz-icon.svg` / `.png` — square app icon / favicon
- `index.html` — standalone prototype website (open in a browser)
- `src/page.html` + `build.py` — source; run `python3 build.py` to rebuild `index.html`

Prototype notes: the contact form is not connected, and the email address and prices are placeholders.
