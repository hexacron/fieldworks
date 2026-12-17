# Maintaining fieldworks as a living document

fieldworks stays accurate only if it is touched on a schedule. Automation finds the work and an AI agent drafts the fixes; a human checks and decides what merges. The routine below takes about 30 minutes a week plus a short monthly release.

```mermaid
flowchart LR
  W[Monday: upkeep issue opens] --> A[Agent drafts PR + triage comment]
  A --> T[Triage: claims · links · news]
  P[Public: corrections & suggestions] --> T
  T --> E[Review / finish edits in the PR]
  E --> C[CI: validate + build]
  C --> M[Merge to main → site redeploys]
  M --> R[Monthly: release workflow tags and publishes the single files]
```

## Cadence

| When | What | Time |
|---|---|---|
| **Weekly** (Monday issue) | Review the agent's draft PR and finish what it left for a human: verify due claims, fix links, triage news. Triage new correction / new-entry issues. | ~30 min |
| **Monthly** | Automatic: the Release workflow cuts a release on the 1st (below). Skim the release it published. A visible release history is what makes this credible as a living document. | ~2 min |
| **Quarterly** | Claims verified ≥ 90 days ago come back in the weekly issue automatically; clear them. Review the feed list in `upkeep/watch.json`. | spread over weekly sessions |
| **Yearly** | Review every `~ … (estimate)` cost figure in quarry; review known gaps in both projects' `docs/maintenance.md` and decide on new layers or archetypes; refresh the social-preview images. | half a day |

## The weekly upkeep issue

The **Weekly upkeep** workflow (`.github/workflows/upkeep.yml`) opens an issue labelled `upkeep` every Monday at 07:00 UTC. Run it on demand from the Actions tab, or locally:

```sh
node tools/validate.mjs --index dist/index.json
python3 tools/upkeep.py report --days 7      # or: claims | links | watch
```

The issue has three sections. Tick items as you go; one PR can resolve many items. Close the issue when done.

### Agent draft

Right after the issue opens, the **Upkeep draft** workflow (`.github/workflows/upkeep-draft.yml`) has Claude work through it:
1. It verifies claims, fixes links and triages news under the rules on this page and in CONTRIBUTING.md.
2. It opens a **draft PR** from `upkeep/issue-N` with the edits, with the sources in the description.
3. It comments on the issue with its decision for each item, including the ones it left under **Needs a human**.

CI is dispatched on the branch. The PR is a starting point, not a verdict: open every cited source before merging, then finish the remaining items by hand. Content changes are logged under `## Unreleased` in the changelogs; rename that heading when you cut the release.

Safety: the agent's job has a read-only token and returns only a patch. The publish job rejects any change outside the content files (data files except `quarry/src/data/core.js`, `upkeep/*.json`, changelogs, READMEs, project `docs/`), validates and builds before opening the PR.

Re-run it for any issue from Actions → **Upkeep draft** → Run workflow (issue number). A re-run force-pushes the branch, replacing earlier commits on it.

Setup (one-time):
- add the repository secret `ANTHROPIC_API_KEY` (Settings → Secrets and variables → Actions); without it the draft is skipped with a notice;
- enable Settings → Actions → General → **Allow GitHub Actions to create and approve pull requests**.

### Claims to verify

Each item is a dated fact from [`upkeep/claims.json`](upkeep/claims.json) that has never been verified (`status: "compiled"`) or was last verified more than `review_interval_days` (90) ago.

For each claim:
1. Check it against a primary source.
2. If the catalogue is wrong, fix the entry's text in the data file.
3. Update the claim: rewrite the `claim` text if needed, set `"status": "verified"`, set `"checked"` to today, and add the source URL(s) to `"sources"`.
4. If the fact no longer matters, delete the claim (and the catalogue text that depends on it).

New dated facts added to the catalogue get a claim in the same PR (the PR template asks).

### Links

Every catalogue URL is fetched. For GitHub repositories, the API is also queried for archived status.
- **Broken:** fix or remove the URL.
- **Archived repositories:** update the entry to say so (see `t_telethon`), then add the id to `archived_ok` in [`upkeep/links.json`](upkeep/links.json).
- **Blocked:** bot protection (HTTP 403/429/503). Open the URL in a browser; if the site works, add the id to `blocked_ok`.

Acknowledged ids stay hidden until you remove them, so the section only shows new problems.

### News watch

The news watch scans the feeds in [`upkeep/watch.json`](upkeep/watch.json) (regulators, courts via CourtListener searches, security press, OSINT community, privacy/tech press). It reports items from the last 7 days that mention a catalogued vendor or tool (names are taken from the validator's index automatically) or a watched topic keyword. Bold terms are catalogued entities.

For each item, decide one of:
- **No change.** Just tick it.
- **Update an entry.** Change the text, rating, recipe or vendor evidence level, and add or refresh the claim.
- **New entry.** Add it, or open a new-entry issue to do later.
- **New claim.** Register a dated fact you want re-checked later.

Tuning the watch:
- Too noisy: add generic names to `ignore_names`, or remove broad keywords.
- Too quiet: add feeds or keywords.
- `"all": true` on a feed reports every item (use it only for low-volume, high-relevance feeds), and `"ua": "browser"` is for feeds that reject non-browser user agents. It does not help against CDNs that fingerprint the client (ftc.gov blocks every scripted request, which is why FTC actions come from the Federal Register feed: consent-order notices name the respondent in the title).
- Feeds that fail are listed at the end of the section.

## Public contributions

- **Corrections:** triage within a week. Accept on evidence (see [CONTRIBUTING.md](CONTRIBUTING.md#evidence-standard)). Reply with what changed and close the issue, linking the PR.
- **Vendor objections:** treat them like any other correction. A credible contrary source removes an `inferred` attribution or changes its evidence level. Accurate, sourced facts stay. Keep the discussion on the issue.
- **New entries:** apply the inclusion rule in each project's curation rules. Label `new-entry` issues you accept but haven't done yet as a backlog.

## Releases

Versioning is calendar-based: `vYYYY.MM.N` (e.g. `v2026.10.0`; `N` counts releases within the month). Project changelogs keep their own `X.Y.Z` versions.

The **Release** workflow (`.github/workflows/release.yml`) runs on the 1st of every month at 09:00 UTC. If `main` has commits since the last tag, it:
1. validates and builds `main`;
2. runs `tools/release.py`, which picks the next tag and finalizes the changelogs:
   - root `CHANGELOG.md`: `## Unreleased` becomes `## vYYYY.MM.N — date` (if there is none, it adds a heading saying only content changed);
   - `fieldguide/` and `quarry/` changelogs: `## Unreleased` becomes the project's next patch version (`0.3.0` → `0.3.1`);
3. commits `Release vYYYY.MM.N` to `main`, tags it and pushes both;
4. builds both single-file HTML files stamped with the version and attaches them to a GitHub Release with generated notes, then redeploys the site so its build stamp shows the release.

A month with no commits gets no release. Keep logging changes under `## Unreleased`. For a minor or major project bump, rename that project's `## Unreleased` heading to the version yourself before the 1st; a heading that is already versioned is left alone.

Extra release: Actions → **Release** → Run workflow. Manual tag: finalize the changelogs, then `git tag vYYYY.MM.N && git push origin vYYYY.MM.N`; the workflow publishes that tag as-is.

The workflow pushes to `main` with the Actions token. If you add branch protection to `main`, allow GitHub Actions to bypass it, or the release fails at the push.

The website redeploys on every push to `main`. Release tags only drive the downloadable files and the release history.

## Build stamp

Pages show their build in the header (and on the landing page): `git describe` plus the UTC date, e.g. `v2026.10.0-3-gabc1234 · 2026-10-21`. Opening a source file directly shows `dev`. Readers can always tell how fresh their copy is, including a downloaded single file.

## Going public (one-time)

1. Settings → General → Danger zone → make the repository public.
2. Settings → Pages → Build and deployment → Source: **GitHub Actions**.
3. Actions → **Deploy site** → Run workflow (later deploys happen on every push to `main`). The site appears at `https://hexacron.github.io/fieldworks/`.
4. For a custom domain:
   - add it under Settings → Pages;
   - set the repository variable `SITE_URL` (Settings → Secrets and variables → Actions → Variables) to the full `https://` URL, so social-preview tags and upkeep deep links use it;
   - re-run **Deploy site**.
5. Check the social preview with a link-preview debugger (e.g. LinkedIn Post Inspector) for `/`, `/fieldguide/` and `/quarry/`.
6. Tag the first public release.

## Social-preview images

The images are in `assets/` (`og-fieldworks.jpg`, `og-fieldguide.jpg`, `og-quarry.jpg`, 1200×630). They are screenshots, so refresh them when the UI changes noticeably:
- **fieldguide:** the map with the legend collapsed.
- **quarry:** the Supply chain view in Families mode.
- **fieldworks:** the landing page.

Capture each at 1680×882 (or any 1.905 aspect ratio) without the build stamp, then scale to 1200×630 JPEG:
`sips -z 630 1200 -s format jpeg -s formatOptions 85 in.png --out assets/og-….jpg`.

## Tool reference

| Command | Purpose |
|---|---|
| `node tools/validate.mjs [--index dist/index.json]` | Validate both catalogues, the claims register and upkeep config; optionally write the entity index used by upkeep. Exit 1 on errors. |
| `python3 tools/build.py [--site] [--stamp TEXT] [--site-url URL]` | Single-file bundles into `dist/`; with `--site`, the full website into `_site/`. |
| `python3 tools/upkeep.py claims\|links\|watch\|report [--days N] [--out FILE]` | The weekly checks, individually or as one report. |
| `python3 tools/release.py` | Finalize the changelogs for the next `vYYYY.MM.N` and print the tag (the Release workflow commits, tags and pushes). |

All tools use only Node 18+ / Python 3.9+ standard libraries.
