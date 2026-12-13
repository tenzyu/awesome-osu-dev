# 1.0.0-rc.2: public-operations validation

Release candidate prepared on 2026-12-13. Nothing was published or pushed to
GitHub. RC.1 remains unchanged; all 281 resource files and all 509 original
evidence files were compared byte-for-byte against the original RC.1 archive.
Twenty-four additional public GitHub repository observations were obtained via
GET-only connector calls and stored in `discovery/receipts/rc2-metadata.tsv`;
the canonical metadata observations link to those receipts. No new resources
or compatibility claims were added in this operational pass.

## Data quality at the retained snapshot

| Metric | RC.1 | RC.2 |
| --- | ---: | ---: |
| Resources | 281 | 281 |
| Linked repositories | 218 | 218 |
| Stars/forks known | 68 | 92 |
| Observed zero-star repositories | 21 | 23 |
| Last push/archived known | 90 | 103 |
| Resolved provider identity | 77 | 101 |
| Detected repository license | 62 | 69 |
| Latest public release known | 9 | 9 |
| Branch head known | 4 | 4 |

The 95% metadata gate is not satisfied. Freshness is now reported independently
from presence, using the stored snapshot cutoff and 7-day/14-day TTLs. At that
cutoff, 92 of 218 have fresh stars; 126 are unknown. Live browser/CLI field ages
are evaluated against the current clock. The initial 94 candidate identities,
76 unresolved candidates, 74 scoped assertions and the independent benchmark
limitations remain unchanged.

## Checks performed

- Schema, references, generated projections: pass.
- Python: 63/63, including durable-window continuation, censored history,
  malformed successful HTTP response negative control, mutable-metadata
  fixtures, privacy filtering for non-public fork parents, freshness counting,
  publication guard, malicious patch path rejection, and Pages staging.
- Node: 13/13 behavior checks. Popularity tests do not depend on future real stars.
- Retrieval: 34 development/challenge cases; 30/30 known-positive pairs present
  and retrieved in top 10, zero negative-control failures. This is not the
  independent formal benchmark. Missing gold resources now fail the regression.
- Frozen v2 experiment: reproduced.
- Actual Chromium offline: 11 checks pass. Actual staged Pages offline HTML:
  loaded, searched, verified commit-pinned navigation and asset hashes.
- Multi-file loopback browser navigation attempted: blocked by environment's
  browser policy (`ERR_BLOCKED_BY_ADMINISTRATOR`); Python loopback GET succeeds.
- Local Git review-patch lifecycle: checked/apply/staged allowlist/commit all
  passed in an isolated fixture repository; no remote push or PR.
- Publication audit: heuristic text scan passed; no guarantee of absence of
  credentials or rights/privacy issues. Human review remains required.
- YAML workflows parsed, all eight action commit IDs resolved from upstream
  GitHub API and verified against local workflow references. This does not
  certify hosted action execution or action supply-chain security.
- Live rolling maintenance smoke: one request per endpoint family, transport
  failure in both, 11 pending partitions retained, zero successful observations,
  exit 2. The smoke used a disposable copy; failure records did not overwrite
  release observations. See `rc2-checks/live-operation.json`.

## Public operation contract

Default workflows are read-only. A daily run prepares bounded data changes;
opt-in `REGISTRY_MAINTENANCE_PR=true` enables a separate review-only PR job.
No automatic approval or merge. Persist checkpoint progress by merging reviewed
patches. `REGISTRY_PAGES=true` enables validated static deployment on the default
branch, with a distinct Pages permission job. Unset variables leave both opt-in
operations disabled. The maintainer must configure GitHub settings and approve
publication. See `docs/operations.md` for setup and recovery.

## Remaining release blockers

Hosted workflow/Pages execution, live direct API pagination, non-GitHub automatic
discovery, metadata freshness target, independent discovery holdout/saturation,
and formal repeated 200-intent LLM benchmark remain unverified or incomplete.
No new LLM certification is issued. The release remains RC.2; the scope and
thresholds in the architecture RFC are not lowered. The operational changes
make those measurements and continuous updates possible after public deployment.
