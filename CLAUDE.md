# Climate Refuge Philly

Static, mobile-first refuge finder (GitHub Pages from `main`): cooling sites and Free Library branches from City of Philadelphia open data, with confirmed / reported / unknown accessibility details. Plain HTML, CSS, and JS; Leaflet from unpkg (with SRI) is the only library.

## Commands
- `node --test tests/*.test.js`: data shape, status and English/Spanish parity tests. Run after every change, along with `node --check app.js && node --check config.js`.
- `python3 tests/map.py`: opens the map in a real browser and fails on any console error. Needs `pip install playwright && python -m playwright install chromium` and `npm install --no-save --no-package-lock leaflet@1.9.4`. Run after touching the map or any `<link>` or `<script>` tag.
- `python3 scripts/build_locations.py` (add `--offline` to use the snapshots in `data/raw/`): regenerates `locations.js`. The `refresh-locations` workflow runs this on a schedule and commits changes, so pull before you push.
- Preview: `python3 -m http.server 8000`, then open http://localhost:8000.

## Where things live
- `config.js`: settings, `reportFormUrl`, and every English and Spanish string (`i18n.en` / `i18n.es`).
- `locations.js`: generated. Don't hand-edit; change `build_locations.py` or `data-guide.md` rules instead.
- `report.html` + `report.js`: the community report form. It builds a GitHub issue or copyable text; nothing is sent anywhere by the page itself.

## Rules
- Data honesty: every feature is `confirmed`, `reported`, or `unknown`. Never upgrade `unknown` to a yes, and never hide unknowns.
- Every user-facing string needs English and Spanish in `config.js`.
- Use identity-first language: "Disabled people", "personas discapacitadas". Never "people with disabilities".
- WCAG 2.1 AA; the high-contrast toggle must keep working on every page. Update `ACCESSIBILITY.md` "Known issues" when you find or fix a barrier.
- Each page has a Content-Security-Policy meta tag. Adding an outside host (tiles, API, font) means updating it on every page that needs it.
- Analytics: GoatCounter, page path only. No cookies, no other trackers.
- Never write an `integrity` code from memory. Compute it from the real file: `openssl dgst -sha256 -binary node_modules/leaflet/dist/leaflet.css | base64`. A wrong code makes the browser block the file.

## Workflow
- Small, targeted edits. Don't regenerate whole files.
- Update "Data last verified" in `config.js` and the README when you re-check data.
