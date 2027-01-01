# Using and maintaining the registry

## Use without installation

Open the [public catalog](https://tenzyu.github.io/awesome-osu-dev/) or `site/catalog.html` in a modern browser. It contains the snapshot, styles, renderer and the shared query engine, with no network dependency. Alternatively serve the repository on loopback (`python -m http.server 8000 --bind 127.0.0.1`) and open `http://127.0.0.1:8000/site/`. The multi-file site is suitable for static hosting. For opt-in public GitHub Pages and scheduled maintenance, see [public operations](operations.md). Deployment status is available in [current release status](status.md).

The table includes all resource records (including unresolved historical leads), not just README selections. Search and combine filters; sort by popularity or activity independently of relevance. `0` is an observed count, not unknown. Repository stars, forks, branch push dates and releases describe the repository, not a component or its quality. Unknown fields and unsuccessful refreshes remain visible. Click a row's evidence disclosure for scope, sources, related components and limitations. A possible match is not verified support. Legacy client labels are retained as hints only.

## Agent CLI (Node.js 22+, no npm dependencies)

```sh
node scripts/osu-index.mjs --help
node scripts/osu-index.mjs search 'beatmap embedding'
node scripts/osu-index.mjs search --plan '{"capabilities":["replay.decode"],"filters":{"language":["Rust"],"compatibility":{"target":"lazer","facet":"file-read"}},"unknown_policy":"separate"}'
node scripts/osu-index.mjs search --plan '{"filters":{"stars_max":0},"sort":"pushed-desc","limit":25}'
node scripts/osu-index.mjs resolve 'https://github.com/remeliah/osr-rs'
node scripts/osu-index.mjs get osr-rs
node scripts/osu-index.mjs explain osr-rs --plan '{"capabilities":["replay.decode"]}'
node scripts/osu-index.mjs coverage
```

Use `--plan-file` for long plans. The [query schema](../schemas/query.json)
defines the available filters. Translate nuanced requests into explicit
constraints using the [capability vocabulary](../registry/capabilities.json).

- Merge `matches` and `possible` in `ordered_ids` order. For the next page,
  set `cursor` to the returned `next_cursor`. Keep the rest of the plan and the
  snapshot fixed. Stop when `next_cursor` is null.
- Use `resolve` to check ambiguous names or URLs and `get` to inspect the resource's
  assertions and cited evidence. Check the target, facet, versions, rulesets
  and platforms before citing support. Unspecified versions cannot establish
  an exact version match.
- Set `"allow_partial": false` to keep partial support out of confirmed matches.
  Add `"unknown_policy": "exclude"` to omit possible results. Report gaps
  as limits of this snapshot.

`site/data.json` is the self-contained machine snapshot. `docs/catalog-index.json` remains the generated legacy projection for existing consumers. Do not edit either directly.

## Update (maintainer fallback; scheduled maintenance is the default)

Use `nix develop` for the locked development shell, or the virtual environment below. Fresh observations require network access.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
# Optional: export GITHUB_TOKEN from your own read-capable credential manager.
# Never paste a token into a record, receipt or command-line argument.
python scripts/maintenance.py discover --budget 20
python scripts/maintenance.py refresh --budget 60
python scripts/catalog.py build
python scripts/catalog.py check
```

Discovery uses bounded public GitHub REST search, date partitions and pagination. It records each page, result IDs, incomplete/failed partitions, and checkpoints. Re-run the same query/date range/checkpoint to resume; use an explicit new checkpoint for a new plan. For example:

```sh
python scripts/maintenance.py discover --query 'osu lazer stars:0 fork:true' --start 2020-01-01 --end 2026-12-13 --checkpoint discovery/checkpoints/low-stars.json --budget 20
python scripts/maintenance.py refresh --repo remeliah/osr-rs --force --budget 3
```

A nonzero maintenance result may mean a partial run, budget exhaustion, transport failure or a rate limit; inspect the checkpoint and attempts. Never interpret a failed page as an empty page. Keep unsuccessful receipts. A successful refresh observes repository metadata, latest public non-prerelease release, and default-branch head; 404 is not proof of deletion or no releases. Last push is not the same as a code commit, release, or maintenance guarantee. Field-level freshness is derived from observation dates. API data is not license permission. Network-free builds use the stored observations.

Review discovery candidates through [candidate triage](triage.md). For a
manually researched resource outside the candidate ledger, use
`python scripts/maintenance.py add-resource record.json` with a record that follows
the [legacy schema](../schemas/legacy-projection.json). Both paths validate the
proposed graph before writing local changes.
Other source families require manual evidence review.

## Scheduled maintenance

Run `python scripts/operations.py --report operation.json` to resume a durable discovery window, refresh repository metadata and prepare public evidence references with bounded budgets. For semantic review, see [candidate triage](triage.md). Merge or commit the reviewed state to persist checkpoints. See [public operations](operations.md).

## Validate and evaluate

```sh
# Nix: nix flake check runs the core gate.
nix develop --command python scripts/verify.py
nix develop .#browser --command python scripts/verify.py --browser

# Non-Nix: install requirements-dev.txt and requirements-browser.txt,
# install Chromium with python -m playwright install chromium,
# then run the same verification command.
```

The current retrieval suite is a known-positive development/challenge set, not an independent formal holdout. See `evals/README.md` for model adapter execution and the frozen formal gate. Never use the structured scorer alone as proof of source entailment. Historical v2 fixtures/experiments are retained for reproducibility, outside the production registry path. The current status is in [status.md](status.md).
