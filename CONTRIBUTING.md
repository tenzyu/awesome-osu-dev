# Contributing

This is a developer/research registry, not a popularity ranking. Zero-star, historical, forked and small projects are eligible. Unresolved discoveries belong in the candidate ledger; do not promote them without evidence. Do not exclude a resource just because it is obscure. No cheating tools or live competitive assistance; offline research and permitted broadcasting only.

## Source of truth

- `registry/repositories/`: stable internal IDs, host/provider identity, path/aliases, fork parent and per-field observations. A rename is not a new project. Never merge distinct provider IDs by name. Inspect conflicts manually.
- `registry/resources/`: preserved resource IDs, descriptions, parent/relations, curation, evidence references, artifact license and scoped assertions. One repository may host many distinct resources.
- `registry/evidence/`: content-addressed immutable observations. A changed observation gets a new ID; do not silently rewrite an existing receipt. The ID is `ev-` plus the first 24 hex characters of SHA-256 over sorted compact UTF-8 JSON of the evidence object without `id` (see `scripts/registry.py`).
- `registry/capabilities.json` and `schemas/`: controlled vocabulary and validation. Legacy client hints are not assertions.
- `discovery/`: query plans, raw candidate decisions, receipts and checkpoints. Preserve history; do not mark incomplete searches complete.

Use the reviewed admission commands in [docs/usage.md](docs/usage.md). When editing an existing resource, preserve its ID; add scoped assertions only with supporting resource evidence, exact target/facet and versions where established. `documented` describes source claims, not independent execution. `source-verified` requires a specific source locator and blob SHA, `execution-verified` a real execution report. Code, model weights, datasets and other assets have separate rights. Unspecified support or license remains unknown. Do not copy third-party descriptions or assets unnecessarily.

## Review and test

```sh
python -m pip install -r requirements-dev.txt
python scripts/catalog.py build
python scripts/catalog.py check
python -m unittest discover -s tests -v
node --test tests/search.test.mjs
node evals/retrieval.mjs /tmp/retrieval.json
```

Inspect generated README/catalog and query snapshot diffs. Submit canonical records, evidence, receipts and regenerated projections together. Keep metadata and human edits serialized; do not concurrently mutate the registry. Before release, run browser tests, historical reproduction, and the formal QA process where available. Optional, explicitly enabled GitHub Actions review PRs and Pages deployment are documented in [public operations](docs/operations.md). No auto-merge or upstream contribution is configured. The optional link checker is a bounded HTTPS health check, not a verification or licensing test. Never execute indexed third-party code as part of discovery. Disclose material AI assistance where required. Original annotations and maintenance code are CC0; third-party works retain their own terms.
