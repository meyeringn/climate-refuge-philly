# Climate Refuge Philly

[![Tests](https://github.com/meyeringn/climate-refuge-philly/actions/workflows/tests.yml/badge.svg)](https://github.com/meyeringn/climate-refuge-philly/actions/workflows/tests.yml) [![Accessibility check](https://github.com/meyeringn/climate-refuge-philly/actions/workflows/accessibility.yml/badge.svg)](https://github.com/meyeringn/climate-refuge-philly/actions/workflows/accessibility.yml) [![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/meyeringn/climate-refuge-philly/badge)](https://scorecard.dev/viewer/?uri=github.com/meyeringn/climate-refuge-philly) [![License](https://img.shields.io/github/license/meyeringn/climate-refuge-philly)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/meyeringn/climate-refuge-philly?label=release)](https://github.com/meyeringn/climate-refuge-philly/releases/latest)

[![Share card for ClimateRefuge Philly, reading: Where can I go to cool down, breathe cleaner air, or charge medical equipment?](og-image.png)](https://meyeringn.github.io/climate-refuge-philly/)

When it's 98 degrees on the Broad Street Line platform and you can't remember the last time you drank water, you don't need a dashboard -- you need a place to go. Climate Refuge Philly is a mobile-first tool that helps you find somewhere nearby to cool down, catch a breath of cleaner air, sit for a minute, refill a water bottle, use an accessible restroom, or plug in a wheelchair, CPAP, or phone when it matters most.

**Live tool:** https://meyeringn.github.io/climate-refuge-philly/

**Data last verified:** November 2026

Philadelphia is the case study. The model is designed for any city.

It now runs on **real City of Philadelphia data**: every site the City lists as a cooling site, plus every Free Library branch (81 places as of November 2026), refreshed automatically every week and every day in heat season. It's still young, so every card says where its information came from and to call 311 before you go.

## What makes this different

Most cooling center maps treat "open" and "accessible" as the same thing. They aren't. This tool separates what's confirmed from what's reported from what's genuinely unknown -- because when someone is deciding where to bring a kid, an elderly parent, or themselves during a heat emergency, a guess dressed up as a fact is worse than an honest blank.

Three design commitments set this apart:

- **Disability-first framing.** Accessibility isn't a filter bolted on after the map works. Step-free entrances, accessible restrooms, indoor seating, quieter spaces, and power for medical equipment are first-class features, not afterthoughts.
- **Data honesty.** Every feature on every location gets one of three statuses: `confirmed`, `reported`, or `unknown`. Missing information stays visible as "unknown" rather than being hidden or treated as a "no." The data guide explains the verification standard.
- **No backend, no login, no cookies.** Page visits are counted anonymously with GoatCounter. The tool runs entirely client-side on vanilla HTML, CSS, and JavaScript. It loads fast on old phones over slow connections. It costs nothing to host. And anyone can open a file and see exactly how it works.

## Current prototype includes

- Philly-specific visual identity, with a custom skyline illustration (inline SVG, no image dependencies)
- English/Spanish bilingual toggle with localStorage persistence
- Accessible filter controls (cooling, air quality, rest, water, accessible restroom, charging)
- Clear "confirmed," "reported," and "unknown" status on every location -- because bad data is worse than no data
- Responsive refuge cards that hold up on a cracked phone screen in direct sun
- Optional map view (OpenStreetMap via Leaflet) alongside the list view
- Browser geolocation, opt-in
- High-contrast mode and reduced-motion support
- Community report form (GitHub issues or clipboard for non-GitHub users)
- 81 real locations from City open data: City cooling sites (PHA community centers, Parks & Recreation centers, community partner sites, libraries) and every Free Library branch
- Real distances from your location, nearest first, once you share it (no location is ever sent anywhere)

## Why this matters

Philly's heat doesn't land evenly. Formerly redlined neighborhoods run hotter -- sometimes 10+ degrees hotter -- than leafier parts of the city, and the people most exposed are often the least likely to have reliable AC, a car to escape in, or the spare income to just "go somewhere cooler." Add poor air quality on code orange/red days, and a shaded bench with a working water fountain stops being a nice-to-have and becomes infrastructure.

This isn't unique to Philadelphia. Every U.S. city has neighborhoods where heat exposure, disability prevalence, transit dependence, and poverty overlap. The data model and verification system here are designed to work anywhere those conditions exist.

## Adapt this for your city

This tool is built to be forked. Here's what it takes:

1. **Fork the repository** and rename it for your city.
2. **Replace `locations.js`** with your local data. The data schema (documented in `data-guide.md`) works for any city -- you'll need location names, addresses, coordinates, transit info, and feature statuses using the `confirmed`/`reported`/`unknown` system.
3. **Update the hero text and branding** in `index.html` to reflect your city. The SVG skyline is inline and replaceable.
4. **Add translations** in `config.js` if your community needs languages beyond English and Spanish.
5. **Verify your data.** This is the hard part and the most important part. Read `data-guide.md` for the verification standard. Don't promote unverified data as a public safety resource.

No build step. No API keys. No backend to maintain. If you can edit HTML and push to GitHub Pages, you can deploy this for your city tonight.

## Before you rely on it

Every location comes from City of Philadelphia open data (see "Data sources and methodology" below), but none has been field-verified by this project. Hours change, and accessibility details are only as good as the City's listing, which is why each one is marked `confirmed`, `reported`, or `unknown`. Call 311 or the site before you go, especially during a heat emergency. Field checks and community reports are the most important next step.

## Run it locally

Open `index.html` directly in a browser, or serve the folder so the map and assets load cleanly:

```
python3 -m http.server 8000
```

Then visit `http://localhost:8000`.

## Publish with GitHub Pages

1. Create a new GitHub repository.
2. Upload `index.html`, `styles.css`, `app.js`, `config.js`, `locations.js`, and this README.
3. Go to **Settings > Pages**.
4. Under **Build and deployment**, choose **Deploy from a branch**.
5. Select the `main` branch and `/root` folder.
6. Give it a minute -- GitHub Pages will hand you a live URL.

## Data sources and methodology

- **City of Philadelphia, Warming & Cooling Sites** (`Warming_Cooling_Sites_pub`, published by the City's GIS team): sites marked as cooling sites. Air conditioning is **confirmed** for these. Step-free entrance, drinking water and restrooms are **reported** when the City listing says yes, and **unknown** otherwise.
- **City of Philadelphia, Free Library locations** (`library_locations`): every branch, with phone and website. Air conditioning is **reported**, because the Health Department says branches are air-conditioned but doesn't confirm each one.
- **U.S. Census geocoder:** fills in ZIP codes the City listing leaves out.
- **Philadelphia neighborhoods:** OpenDataPhilly / Abaca Labs (CC BY 4.0).

`scripts/build_locations.py` builds `locations.js`, and `.github/workflows/refresh-locations.yml` runs it weekly (daily June–September), but only commits when the data passes `tests/locations.test.js`. Seating, quieter space, air filtration and power for medical equipment stay **unknown** until there's a source: still an open item, flagged here rather than swept under the rug.

## Tech stack

Vanilla HTML/CSS/JS, no build step. Leaflet + OpenStreetMap for the optional map view. No backend, no login, no cookies (anonymous visit counts only) -- runs entirely client-side so it can live for free on GitHub Pages.

## How to contribute

Open an issue or a pull request. If you know a Philly location that should be on this list -- or know one on it that's wrong -- that's exactly the kind of contribution this needs most right now. See `contributing.md` for the full guide.

## License

MIT.
