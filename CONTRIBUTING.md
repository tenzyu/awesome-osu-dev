# Contributing

Consider zero-star, historical, forked and small projects on technical merit.
Keep unverified leads in the candidate ledger until review. Exclude cheating
tools and live competitive assistance. Allow only offline research and
permitted broadcasting.

## Source of truth

- `registry/repositories/`: stable internal IDs, host/provider identity, path/aliases, fork parent and per-field observations. A rename is not a new project. Never merge distinct provider IDs by name. Inspect conflicts manually.
- `registry/resources/`: preserved resource IDs, descriptions, parent/relations, curation, evidence references, artifact license and scoped assertions. One repository may host many distinct resources.
- `registry/evidence/`: content-addressed immutable observations. A changed observation gets a new ID; do not silently rewrite an existing receipt. Use [registry.digest](scripts/registry.py) as described in [triage](docs/triage.md).
- `registry/capabilities.json` and `schemas/`: controlled vocabulary and validation. Legacy client hints are not assertions.
- `discovery/`: query plans, raw candidate decisions, receipts and checkpoints. Preserve history; do not mark incomplete searches complete.

Follow [candidate triage](docs/triage.md) for discoveries and
[manual admission](docs/usage.md) for other resources. Preserve resource IDs.
Cite evidence for each assertion and specify its target, facet and known
versions. Distinguish documented claims, source inspection and independent
execution using the [verification levels](docs/coverage.md). Leave unverified
support and licensing unknown. Check rights separately for code, model weights,
datasets and other assets. Avoid copying third-party descriptions or assets
unnecessarily.

## Review and test

```sh
nix develop  # or install requirements-dev.txt with Python 3.12 and Node 22
python scripts/catalog.py build
python scripts/verify.py
# Browser suite: nix develop .#browser --command python scripts/verify.py --browser
```

Inspect generated README/catalog and query snapshot diffs. Submit canonical records, evidence, receipts and regenerated projections together. Keep metadata and human edits serialized; do not concurrently mutate the registry. Before release, run the browser suite and formal QA where available. The core gate includes historical reproduction. Optional, explicitly enabled GitHub Actions review PRs and Pages deployment are documented in [public operations](docs/operations.md). No auto-merge or upstream contribution is configured. The optional link checker is a bounded HTTPS health check, not a verification or licensing test. Never execute indexed third-party code as part of discovery. Disclose material AI assistance where required. Original annotations and maintenance code are CC0; third-party works retain their own terms.
