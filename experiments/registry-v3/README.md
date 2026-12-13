# Ecosystem Registry v3 design experiments

The [architecture RFC](../../docs/architecture/registry-v3.md) is a design for evolving the operational v2 catalog. It is not an implementation of the v3 production registry, metadata refresher, static catalog, or LLM QA. The current catalog remains in `../../catalog/`.

Run from the repository root with Python 3 (stdlib SQLite compiled with FTS5) and Node.js 22:

```sh
python experiments/registry-v3/reproduce.py
```

This offline experiment verifies frozen input and reference output hashes, runs the original normalization and FTS5 probes and portable lexical JS probe, and compares deterministic metrics, per-query rankings and the generated search projection against historical reference outputs. Runtime version and input-container provenance fields are excluded from the behavioral comparison, not fabricated or overwritten. Any deviation fails explicitly. Generated output is in `run/` (gitignored). No external API calls or model inference take place.

- `fixtures/`: immutable copies of the two inputs from the original v2 ZIP and their SHA-256 manifest. They are historical test fixtures, not a second editable registry. The original v2 ZIP digest is retained as provenance; running from these extracted files does not rehash the original ZIP.
- `queries.json`: 16-question, non-blind known-positive development probe with expert-authored plans, not an independent LLM evaluation.
- `sources.json` / `long_tail.json`: primary-source receipts and eight additional long-tail discoveries. These leads were collected during the design study and are not yet integrated into the v2 canonical catalog.
- `reference/`: unmodified historical output files and baseline test log.
- `probe.py` / `portable_search.mjs`: experimental implementations, not production search interfaces.

For a manual replay, `python experiments/registry-v3/probe.py` followed by `node experiments/registry-v3/portable_search.mjs` writes the same output directory. `probe.py` also accepts the original v2 ZIP as a positional argument, provided the two relevant inputs match the frozen hashes.

The reference experiments use Python SQLite 3.46.1 and Node.js v22.16.0; different runtimes can change ranking ties or tokenization. A reproduction failure is not proof that a resource is missing. The actual LLM QA, browser tests, comprehensive discovery, and v3 migration are future implementation gates, not completed features.
