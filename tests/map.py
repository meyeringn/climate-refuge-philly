"""Browser test for the map view. Catches a map that "loads" but shows up blank.

Run:  pip install playwright && python -m playwright install chromium
      npm install --no-save --no-package-lock leaflet@1.9.4
      python3 tests/map.py
Leaflet is served from the npm package in place of unpkg, so the browser still checks the
integrity (SRI) codes in index.html against the real files. A wrong code blocks the file.
Map tiles are faked. Any error in the browser console fails the test.
"""
import base64, functools, http.server, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
LEAFLET = ROOT / "node_modules" / "leaflet" / "dist"
PREFIX = "https://unpkg.com/leaflet@1.9.4/dist/"
TYPES = {".css": "text/css", ".js": "application/javascript", ".png": "image/png"}
PIXEL = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    if not LEAFLET.is_dir():
        sys.exit("Leaflet is missing. Run: npm install --no-save --no-package-lock leaflet@1.9.4")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    errors = []

    def route(r):
        url = r.request.url
        if url.startswith(PREFIX):
            f = LEAFLET / url[len(PREFIX):]
            r.fulfill(body=f.read_bytes(), content_type=TYPES[f.suffix], headers={"Access-Control-Allow-Origin": "*"})
        elif "tile.openstreetmap.org" in url:
            r.fulfill(body=PIXEL, content_type="image/png")
        elif url.startswith(base):
            r.continue_()
        else:  # fonts, analytics
            kind = "text/css" if "css" in url else "application/javascript"
            r.fulfill(body="", content_type=kind, headers={"Access-Control-Allow-Origin": "*"})

    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1100, "height": 900})
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.route("**/*", route)
        page.goto(f"{base}/index.html")
        page.click('button[data-view="map"]')
        page.wait_for_timeout(1000)
        got = page.evaluate("""() => {
          const map = document.querySelector('.leaflet-container');
          const pane = document.querySelector('.leaflet-pane');
          return map && pane && {overflow: getComputedStyle(map).overflow, pane: getComputedStyle(pane).position,
            dots: map.querySelectorAll('path.leaflet-interactive').length};
        }""")
        b.close()
    srv.shutdown()

    checks = {
        "no browser errors": not errors,
        "map styles are applied": bool(got) and got["overflow"] == "hidden" and got["pane"] == "absolute",
        "locations are drawn": bool(got) and got["dots"] > 10,
    }
    for name, ok in checks.items():
        print("PASS " if ok else "FAIL ", name)
    if errors:
        print("Errors:", *errors, sep="\n  ")
    if not all(checks.values()):
        print("Saw:", got)
        sys.exit(1)


if __name__ == "__main__":
    main()
