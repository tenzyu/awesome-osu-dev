# Public GitHub operations

The registry is a public-data index, not a live API. Git is the source of truth;
GitHub Actions prepares reviewable updates; GitHub Pages hosts the validated
static projection. No server, database, paid LLM API or personal access token is
required for these operations. The current release is still a release candidate.

## First publish (maintainer only)

Review the scope, original CC0 annotations, third-party source links, and rights
before making the repository public. The included audit is heuristic, not a
legal or privacy approval. Remove any credentials, unpublished materials or
unwanted local metadata from the working tree and Git history.

```sh
python -m pip install -r requirements-dev.txt
python scripts/publication.py audit
python scripts/catalog.py check
python -m unittest discover -s tests -v
node --test tests/search.test.mjs
node evals/retrieval.mjs /tmp/retrieval.json
```

Initialize a repository from the extracted directory if it is not already one.
The following is an example for the intended owner/name; run only after you
have personally approved public visibility and confirmed the name is available:

```sh
git init -b main
git add .
git commit -m 'Initial public registry release candidate'
gh repo create tenzyu/awesome-osu-dev --public --source=. --remote=origin --push
```

Do not run `git init` inside a repository that already has a history you intend
to preserve. If a repository already exists, configure the intended remote and
review the diff rather than replacing it. Nothing in this distribution creates,
pushes, merges or publishes a remote repository on its own.

## GitHub settings and optional automation

1. Keep the default workflow permissions read-only; enable pull-request checks
   and require review of contributions. Do not use `pull_request_target` for
   running proposed code. Set appropriate rules for the default branch.
2. To publish the site, set Settings -> Pages -> Build and deployment -> Source
   to **GitHub Actions**, restrict `github-pages` environment deployments to the
   default branch, then set Actions repository variable `REGISTRY_PAGES=true`.
   Dispatch **Validate catalog** on the default branch (or push a reviewed commit).
3. To enable review PRs, set repository variable `REGISTRY_MAINTENANCE_PR=true`
   and allow Actions to create PRs in Settings -> Actions -> General. This GitHub
   option also permits approvals at the platform level; the included workflow
   never approves or merges. If your policy disallows it, leave the variable
   unset and use the review patch artifact instead.
4. Run **Registry maintenance** once from the default branch to bootstrap. The
   scheduled workflow then runs daily at 03:23 UTC. Link health is a separate
   read-only Monday job at 03:43 UTC. Schedules may be delayed or automatically
   disabled after prolonged inactivity (currently 60 days on public repositories).

Use `gh variable set REGISTRY_PAGES --body true` or
`gh variable set REGISTRY_MAINTENANCE_PR --body true` from the correct authenticated
repository if preferred. These variables opt in to external deployment or PR
creation, respectively; neither is enabled by the distributed files.

GitHub documentation: [Pages publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site),
[workflow token events](https://docs.github.com/en/actions/concepts/security/github_token),
[repository Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository),
[scheduled workflow behavior](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows).

## Steady state

| Job | Trigger | Authority | Outcome |
| --- | --- | --- | --- |
| Validate catalog | Push / PR / dispatch | Read | Schema, reproducibility, historical retention, search QA, Chromium |
| Registry maintenance | Daily / dispatch, default branch only | Read | Bounded discovery, metadata observations, evidence preparation, a patch and reports |
| Propose | Successful preparation + explicit variable | Branch / PR write | Review PR; no merge and no approval |
| Pages build/deploy | Successful validation + explicit variable + default branch | Separate read / Pages write jobs | Only the validated static assets |
| Public link health | Weekly / dispatch | Read | Health report; broken or inconclusive is not deletion |

All `uses:` actions are pinned to resolved upstream commit IDs (see the workflow
comments for major versions). Dependencies still require normal supply-chain
review. Dependabot groups monthly version updates into at most one open PR
per ecosystem (GitHub Actions or pip); security updates are not suppressed by
that limit. Review combined changes and validate on the actual hosted runner.
After changing Actions, verify default-branch Pages deployment and dispatch
maintenance; its artifact transfer and review-PR job cannot be certified by
the PR's catalog tests alone. Python requirements and the Nix lock are separate, intentionally supported
profiles. Hosted CI is the release integration authority; Nix is the locked
local profile. Do not infer identical dependency versions or browser binaries.
Use the shared regression gate in both; see [usage](usage.md) for commands.
Metadata refresh and displayed freshness derive their endpoint/TTL rules from
the [metadata policy](../schemas/metadata-policy.json), not separately maintained
numeric values.
The advisory `awesome-lint` step does not gate publication, and it is not
an indication of inclusion in the upstream awesome list. Fork PR jobs have no
write permission or secrets from this workflow. No discovered third-party code
is executed. Do not approve workflows from untrusted contributors without review.

The maintenance prepare job makes at most 15 discovery, 300 metadata and 150
evidence preparation requests per invocation, with serial bounded operations, rate-limit handling, and durable
checkpoints. This is a request budget, not a claim of total coverage. It stores an
immutable active date window until completed or explicitly censored, then uses a
seven-day overlapping creation-date window to catch recently indexed projects.
A changed query family restarts a historical sweep after the active plan ends.
Run a manual historical rescan for older changes (renames and newly indexed old
repositories); daily incremental discovery alone does not find every such change.

Metadata refresh uses current per-endpoint observations, preserves prior data on
failure and prioritizes missing values. Candidate results are not automatically promoted. The same workflow prepares
commit-pinned public README references in `discovery/triage-preparation.json`;
it does not persist or upload raw README content. Prepared references are not
semantic decisions. An agent or maintainer reviews actual sources and admits
only relevant entries using [triage](triage.md). Censored searches need narrower queries and human review.

The `registry-review` artifact includes `registry.patch`, `base.txt`,
`operation.json`, and `retrieval.json`. When automatic PRs are enabled, a separate
write-permission job checks the base, applies only allowlisted data/projection
changes and proposes a new branch. It refuses to overwrite an unmerged automation
PR; later observations remain artifacts until the previous PR is merged or closed.
A total transport failure does not open a PR. No state is persisted across hosted
runners unless you merge the review changes. Review at least once per update cycle
if freshness is important. If an automation-created PR requires workflow approval,
approve the CI run or run the checks yourself before merging. If creation fails
after pushing, inspect the orphaned `automation/registry-*` branch and create a
PR manually or remove that branch after review.

Without PR automation, download the review artifact from the intended run and
apply it locally from the recorded base on a new branch:

```sh
# First inspect base.txt, operation.json and the patch.
test "$(git rev-parse HEAD)" = "$(cat /path/to/review/base.txt)"
git switch -c review/registry-update
python scripts/publication.py check-patch /path/to/review/registry.patch
git apply --check --index /path/to/review/registry.patch
git apply --index /path/to/review/registry.patch
python scripts/publication.py check-staged
python scripts/publication.py audit
python scripts/catalog.py check
```

Run the normal regression checks; commit and open your own PR when satisfied.
If the base is stale, rerun maintenance on the current default branch rather than
forcing or blindly rebasing the generated snapshot.

## Public site and agent entry points

After enabling Pages, use the actual Pages deployment URL shown by GitHub (for
`tenzyu/awesome-osu-dev`, normally `https://tenzyu.github.io/awesome-osu-dev/`).
The artifact contains only `index.html`, standalone `catalog.html`, shared engine,
renderer, styles, `data.json`, manifests, `.nojekyll` and `llms.txt`. Links to
README, coverage and usage are pinned to the source commit. The deployment
manifest hashes deployed bytes; `source-manifest.json` retains the original
build manifest. No discovery logs, work-in-progress candidates, credentials or
other repository files are copied into Pages separately (the indexed resource
snapshot itself contains public resource/evidence fields). The public Git repo
still contains the full reviewed provenance and candidate ledger.

Use `AGENTS.md` for the CLI/query protocol. The Pages `llms.txt` is a discovery
hint, not a guarantee a model will consult it. `data.json` is a versioned JSON
snapshot, not a real-time endpoint. For an offline package, open `site/catalog.html`.

## Recovery and quality

Disable the appropriate opt-in variable or workflow if a run is faulty. Revert
an incorrect reviewed merge with a normal Git commit, rebuild, check and redeploy;
never erase historical evidence silently. Preserve checkpoints until a recovery
plan is reviewed. If no Pages job runs, inspect Actions, environment permissions
and the opt-in variable. If a scheduled run stops, check workflow enablement.

The 95% metadata freshness objective, independent discovery coverage, and formal
200-intent / repeated-model evaluation are not waived by deployment. Publish
actual snapshot metrics and known limitations, not a completeness certificate.
See [release status](status.md) and [coverage](coverage.md).
