# Changelog

Notable changes to this project. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and each version matches a tag on [GitHub Releases](https://github.com/meyeringn/climate-refuge-philly/releases).

## [Unreleased]

- Fix the map. The security (SRI) code for the map stylesheet was wrong, so browsers blocked it and the map view came up blank. A browser test now opens the map on every change.
- Run the English/Spanish parity test on every change. It existed, but the workflow never ran it.
- Pin every GitHub Action to an exact commit, add an OpenSSF Scorecard check, a standard row of README badges, and this changelog.

## [v1.0.0] - 2026-12-11

Find accessible places in Philadelphia to cool down, breathe cleaner air, charge equipment, and stay safe

Live: https://meyeringn.github.io/climate-refuge-philly/

Changes merged through pull requests:

- Real City cooling sites and libraries replace demo data (81 locations) (#1, 2026-11-30)
- README: live link, and replace the outdated placeholder-data warning (#3, 2026-12-07)
- Fix the Español button, and link to VitalGrid and the Advisor (#5, 2026-12-08)
- README: lead with the share card (#4, 2026-12-08)
- Add accessibility check on every pull request (WCAG 2.2 AA) (#6, 2026-12-10)
- Data workflow: run its push trigger on main only (#7, 2026-12-10)
- Update GitHub Actions versions (Dependabot) (#2, 2026-12-10)

Earlier work was committed straight to main; the commit history has every change. Known accessibility issues are tracked in ACCESSIBILITY.md.

[Unreleased]: https://github.com/meyeringn/climate-refuge-philly/compare/v1.0.0...HEAD
[v1.0.0]: https://github.com/meyeringn/climate-refuge-philly/releases/tag/v1.0.0
