# Changelog

Repository-level changes: site, tooling and maintenance. Content changes are logged per project in [`fieldguide/CHANGELOG.md`](fieldguide/CHANGELOG.md) and [`quarry/CHANGELOG.md`](quarry/CHANGELOG.md). Releases use calendar versions, `vYYYY.MM.N`.

## v2026.12.0 — 2026-12-17

- **Fieldguide 3D graph visualization:** upgraded the ecosystem network map with interactive 3D perspective orbit, continuous auto-rotation, switchable 3D layouts (Ecosystem Ring with hub elevation, 3D Strata Stack, 3D Constellation), live 3D orientation gizmo with camera presets, shortest-path BFS tracing, 1-hop/2-hop neighborhood isolation, hub/degree threshold filtering, multi-dimension color encodings (layer, access model, workflow stage), and SVG/PNG snapshot export. Runs completely offline with zero external dependencies.

- **Upkeep draft:** after each weekly upkeep issue, an AI agent (Claude, via `anthropics/claude-code-action`) works through it and opens a draft PR with sourced catalogue edits, plus an issue comment listing what it left for a human. The agent runs with a read-only token; a separate job restricts its changes to content files, validates and builds before opening the PR. Needs the `ANTHROPIC_API_KEY` secret. Re-runnable for any issue from the Actions tab.
- **Automated releases:** the Release workflow runs on the 1st of each month. If `main` changed since the last tag, it finalizes the changelogs (`tools/release.py`: root `## Unreleased` → `vYYYY.MM.N`, project `## Unreleased` → next patch version), commits, tags, publishes the GitHub Release and redeploys the site. It can also be run by hand; pushing a tag yourself still works.
- CI can be dispatched by hand (used for the agent's branches).
- `upkeep/links.json`: TGStat acknowledged (Cloudflare challenge returns HTTP 403 to automated checks; verified up in a browser).
- `upkeep/watch.json`: the FTC consumer-protection press-release feed is replaced by the Federal Register's FTC document feed. ftc.gov's CDN answers every scripted request with a 404, so the old feed failed in every weekly run. The Federal Register feed carries the FTC's proposed consent orders, titled with the respondent's name (e.g. Avast, Mobilewalla), but not press releases or unsettled lawsuits.

## v2026.10.1 — 2026-10-07

First public release.

- `upkeep/claims.json`: all 59 claims verified against primary sources (16 corrected, catalogue text updated); every cited URL checked to resolve. Details in the project changelogs.
- `upkeep/links.json`: Shodan and NASA Earthdata acknowledged (they block GitHub runner IPs).

## v2026.10.0 — 2026-10-07

First tagged release.

- **Website:** landing page (`index.html`) linking both tools and their single-file downloads; social-preview images and tags; favicons; a build stamp (version and date) on every page.
- **Build:** `tools/build.py` replaces `tools/bundle.py`. It builds both single-file bundles into `dist/` and, with `--site`, the website into `_site/`.
- **Validation:** `tools/validate.mjs` checks both catalogues, cross-project links, the claims register and upkeep config; it runs in CI on every push and pull request.
- **Living-document maintenance:**
  - `upkeep/claims.json` claims register (59 dated facts with verification status and sources);
  - `tools/upkeep.py` checks for claims due, link health (including archived GitHub repositories) and a news watch over 17 regulator, court, security and OSINT feeds;
  - a weekly upkeep issue opened by GitHub Actions.
- **GitHub:** CI, Pages deploy (enabled once the repository is public), release (single files attached to tagged releases) and weekly-upkeep workflows; correction and new-entry issue forms; PR template.
- **Docs:** `MAINTAINING.md` (cadence, weekly routine, releases, going public), `CONTRIBUTING.md` (evidence standard, scope boundaries, licensing of contributions).
- **Licences:** code MIT (`LICENSE`), content CC BY 4.0 (`LICENSE-CONTENT`).
