# 1.0.0-rc.1 release validation

Status: release candidate, not formal 1.0 certification. Measured 2026-12-13 UTC. The original integrated ZIP is unchanged (SHA-256 `a59b2bdcd0642cda0edb8a8cd1dd3157c9f8ecd6181289d7c810c434d7200495`). The historical v2 input and evidence are retained under `experiments/registry-v3/fixtures/` and `docs/research/`. `registry/` is now the production source of truth; legacy index and historical experiments are projections and reproducibility artifacts, not parallel editable catalogs.

## Measured data

- 281 resource records, 218 linked repositories, 509 content-addressed evidence records. All 264 baseline resource IDs and original evidence retained; 17 documented additions (eight design-stage long-tail records plus nine newly researched). Two previously curated o!TR records are now omitted from curated README because the provider reports them archived; records and evidence remain searchable.
- 168 curated; verification: 209 documented, 8 source-verified, 64 discovered; no newly asserted external execution verification.
- 68/218 repository stars and fork counts known (31.2%); 21 observed zero-star repositories; 90/218 last push and archived; 62 detected repository licenses, 9 latest public releases, 4 branch heads/commit times; 77 resolved provider identities. Unknowns are not zero; old values are not erased by failure.
- 74 scoped capability assertions across 57 resources. Legacy client labels alone cannot establish compatibility.
- Initial connector discovery: four search calls, 95 returned entries, 94 unique provider identities; 18 candidates already admitted or matched and 76 unresolved. This is bounded search evidence, not a census. No complete pagination or independent discovery holdout was established. See `discovery/receipts/` for observations, sources and failed primary reads.

## Executed checks

| Check | Result |
| --- | --- |
| Canonical schema, evidence IDs, relations, generated projections | Pass |
| Historical v2 invariants, full Python suite | 51/51 pass (31 retained, 20 new) |
| Shared Node query engine behavior | 13/13 pass |
| Frozen v2 experiment reproduction | Pass; previous raw 62.5%, expert 100% reproduced |
| Current retrieval development/challenge suite | 34 cases, 27 positive cases, 30/30 known-positive pairs in top 10, macro recall 100% for raw and planned queries; 7 negative controls, zero failures |
| Chromium 144 offline document | 11 checks pass: search, sort, zero-star, Japanese, scoped filters, version negative, evidence, pagination, errors/requests, mobile overflow |
| Python loopback HTTP | Snapshot GET succeeds |
| Real HTTP browser navigation | Blocked by managed browser policy; offline document tested separately |
| Initial live REST commands in this sandbox | Both attempted, transport failure, exit 2; checkpoint remains pending, known observations retained |
| Model-assisted interactive smoke | Four actual queries by the current conversation model: three positive questions and one unsupported future version; all four structured scores valid, positive recall 100%, zero bad citations or unsupported scoped claims in this small non-blind sample |
| Formal independent LLM benchmark | Not run; no isolated model endpoint available |
| GitHub Actions / remote deployment | Configured but not run; no publishing or remote writes |

Logs, query traces, scoped answers and structured scores: `release-checks/`. The current 34-case suite is authored by the same investigator and influenced retrieval development. It is not an unbiased comparison with the historical 16-question suite. The four interactive trials are not independent, blinded, or repeated. The structured scorer checks membership and cited assertions, not independent source entailment.

## Outstanding acceptance gates

The architecture RFC thresholds are unchanged. In particular the 95% metadata freshness/coverage objective is not met; the 95% independent discovery holdout and saturation gates are unmeasured. GitHub search responses obtained through the connector did not expose a complete census; direct network resolution was blocked in the execution environment. Automated discovery currently covers GitHub only; other registries, forums and papers require reviewed manual admission. No independently authored 200-intent test set or three model repeats per condition exists. The software includes an external adapter contract and test runner, not a provider credential or an actual independent model evaluation. The multi-file HTTP browser test and remote CI need a permitted environment. No claim of all-version compatibility, global absence, independent execution of indexed third-party software or legal permission is made.

Maintenance uses bounded GET-only requests and serial, per-file atomic writes; do not run two write processes concurrently. Build/check detects stale generated artifacts; a build is not a multi-file atomic transaction. CI produces review artifacts rather than automatically committing or publishing. Merge reviewed changes and preserve checkpoints to resume. No third-party source or binaries are executed by discovery.

The product is usable offline and can be updated and verified by an operator. These remaining quality and environment gates are why the package is a release candidate instead of final 1.0.0.
