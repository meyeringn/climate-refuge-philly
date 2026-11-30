"""Build locations.js from City of Philadelphia open data.

Runs on GitHub Actions (.github/workflows/refresh-locations.yml), weekly and
daily in summer, and commits locations.js when anything changes. Standard
library only. Run locally:  python3 scripts/build_locations.py
(add --offline to rebuild from the snapshots already in data/raw/).

Sources (City of Philadelphia ArcGIS, owner maps.phl.data):
  Warming_Cooling_Sites_pub  sites the City marks as cooling sites
  library_locations          every Free Library of Philadelphia branch

How features are labeled (see data-guide.md):
  airConditioning  "confirmed" when the City lists the site as a cooling site;
                   "reported" for library branches not on that list (the Health
                   Department says branches are air-conditioned, but not per site)
  stepFree, water, restroom  "reported" when the City listing says yes,
                   otherwise "unknown" (never "no")
  seating, quiet, cleanAir, power  "unknown": no City source yet
"""
import json, math, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CITY = "https://services.arcgis.com/fLeGjb7u4uXqeF9q/arcgis/rest/services/"
LAYERS = {"cooling": "Warming_Cooling_Sites_pub", "libraries": "library_locations"}
UA = {"User-Agent": "climate-refuge-philly (github.com/meyeringn/climate-refuge-philly)"}
TYPES = {"pha": "PHA community center", "library": "Library", "ppr": "Parks & Recreation center",
         "community partner": "Community partner site"}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch(service):
    base = CITY + service + "/FeatureServer/0/query?"
    q = {"where": "1=1", "outFields": "*", "returnGeometry": "true", "outSR": "4326", "f": "json"}
    d = get_json(base + urllib.parse.urlencode(q))
    if "error" in d:
        raise RuntimeError(f"{service}: {d['error']}")
    rows = [{"attributes": f["attributes"], "point": [f["geometry"]["x"], f["geometry"]["y"]]}
            for f in d.get("features", []) if f.get("geometry")]
    if len(rows) < 10:
        raise RuntimeError(f"{service}: only {len(rows)} features; refusing to replace the data")
    return rows


def yes(v):
    return str(v or "").strip().lower() == "yes"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def miles(a, b):
    lon1, lat1, lon2, lat2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 3958.8 * 2 * math.asin(math.sqrt(h))


def point_in_ring(x, y, ring):
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def neighborhood_finder():
    feats = json.loads((RAW / "neighborhoods.geojson").read_text())["features"]
    def find(pt):
        for f in feats:
            g = f["geometry"]
            for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
                if point_in_ring(pt[0], pt[1], poly[0]) and not any(point_in_ring(pt[0], pt[1], h) for h in poly[1:]):
                    return f["properties"].get("name") or ""
        return ""
    return find


GEOCODER = "https://geocoding.geo.census.gov/geocoder/locations/onelineaddress"
ZIP_CACHE = RAW / "zip-cache.json"


def fill_zips(locs, online):
    """City cooling-site records have no ZIP code. Look each address up once with the
    U.S. Census geocoder and cache it, so ZIP searches find these sites."""
    cache = json.loads(ZIP_CACHE.read_text()) if ZIP_CACHE.exists() else {}
    for l in locs:
        if l["zip"]:
            continue
        if l["address"] not in cache and online:
            try:
                q = urllib.parse.urlencode({"address": l["address"], "benchmark": "Public_AR_Current", "format": "json"})
                m = get_json(f"{GEOCODER}?{q}").get("result", {}).get("addressMatches", [])
                cache[l["address"]] = (m[0].get("addressComponents") or {}).get("zip", "") if m else ""
            except Exception:
                continue
        z = cache.get(l["address"], "")
        if z:
            l["zip"] = z
            l["address"] = f"{l['address']} {z}"
    ZIP_CACHE.write_text(json.dumps(dict(sorted(cache.items())), indent=0) + "\n")


def build(cooling, libraries, retrieved):
    hood = neighborhood_finder()
    month = time.strftime("%B %Y", time.strptime(retrieved, "%Y-%m-%d"))
    out = []
    for f in cooling:
        a = f["attributes"]
        if not yes(a.get("cooling_site")) or str(a.get("site_status") or "open").lower() != "open":
            continue
        name = (a.get("site_name") or "").strip()
        kind = TYPES.get(str(a.get("site_type") or "").strip().lower(), (a.get("site_type") or "City cooling site").strip())
        hours = (a.get("site_hours") or "").strip().strip("()")
        out.append({
            "id": slug(name), "name": name, "type": kind,
            "address": f"{(a.get('site_address') or '').strip()}, Philadelphia, PA",
            "neighborhood": hood(f["point"]), "zip": "",
            "lat": round(f["point"][1], 5), "lng": round(f["point"][0], 5),
            "verified": month, "transit": "", "website": "", "phone": "",
            "notes": (f"City-listed hours: {hours}. " if hours else "") +
                     "Hours change during Heat Health Emergencies. Call 311 to confirm before you go.",
            "source": "City of Philadelphia, Warming & Cooling Sites (open data)",
            "features": {
                "stepFree": "reported" if yes(a.get("handicap_accessible")) else "unknown",
                "restroom": "reported" if "restroom" in str(a.get("facilities_include") or "").lower() else "unknown",
                "seating": "unknown", "quiet": "unknown",
                "airConditioning": "confirmed", "cleanAir": "unknown",
                "water": "reported" if yes(a.get("water_station")) else "unknown",
                "power": "unknown",
            },
        })
    for f in libraries:
        a = f["attributes"]
        name = (a.get("building") or "").strip()
        same = next((r for r in out if miles([r["lng"], r["lat"]], f["point"]) < 0.04), None)
        zip5 = str(a.get("zip_code") or "")[:5]
        if same:  # library already on the City cooling list: add its contact details
            same.update(website=a.get("library_url") or "", phone=a.get("phone_number") or "", zip=zip5, type="Library")
            continue
        out.append({
            "id": slug(name), "name": name, "type": "Library",
            "address": f"{(a.get('address') or '').strip()}, Philadelphia, PA {zip5}".strip(),
            "neighborhood": hood(f["point"]), "zip": zip5,
            "lat": round(f["point"][1], 5), "lng": round(f["point"][0], 5),
            "verified": month, "transit": "", "website": a.get("library_url") or "", "phone": a.get("phone_number") or "",
            "notes": "Free Library branches are air-conditioned and open to the public during regular hours. "
                     "Check the branch's hours online or call before you go.",
            "source": "City of Philadelphia, Free Library locations (open data)",
            "features": {"stepFree": "unknown", "restroom": "unknown", "seating": "unknown", "quiet": "unknown",
                         "airConditioning": "reported", "cleanAir": "unknown", "water": "unknown", "power": "unknown"},
        })
    seen = {}
    for r in out:  # keep ids unique
        n = seen.get(r["id"], 0); seen[r["id"]] = n + 1
        if n:
            r["id"] = f"{r['id']}-{n + 1}"
    out.sort(key=lambda r: r["name"].lower())
    return out


def main():
    offline = "--offline" in sys.argv
    RAW.mkdir(parents=True, exist_ok=True)
    if offline:
        snap = {k: json.loads((RAW / f"{k}.json").read_text()) for k in LAYERS}
    else:
        today = time.strftime("%Y-%m-%d")
        snap = {k: {"source": CITY + v, "retrieved": today, "features": fetch(v)} for k, v in LAYERS.items()}
        for k, v in snap.items():
            (RAW / f"{k}.json").write_text(json.dumps(v, separators=(",", ":")) + "\n")
    retrieved = min(v["retrieved"] for v in snap.values())
    locs = build(snap["cooling"]["features"], snap["libraries"]["features"], retrieved)
    fill_zips(locs, online=not offline)
    header = ("// Generated by scripts/build_locations.py from City of Philadelphia open data "
              f"(retrieved {retrieved}). Do not edit by hand: changes are overwritten on the next refresh.\n")
    (ROOT / "locations.js").write_text(header + "window.CRF_LOCATIONS = " + json.dumps(locs, indent=2, ensure_ascii=False) + ";\n")
    print(f"{len(locs)} locations ({sum(1 for l in locs if l['type'] == 'Library')} libraries), retrieved {retrieved}")


if __name__ == "__main__":
    main()
