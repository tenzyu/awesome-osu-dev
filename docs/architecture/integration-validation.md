# Integrated repository validation

This record covers the integration of the v2 catalog and v3 design experiment, before production migration or publication. See [release status](../status.md) for subsequent work.

Checks executed on the integrated tree:

- Existing canonical records, schemas, evidence and generated catalog JSON match the v2 archive byte-for-byte. All 264 records and 170 curated selections are retained.
- The only changed v2 files are the generated root README, its generator and `.gitignore`. The generator links the RFC and experiment; `.gitignore` excludes reproduction output.
- `python scripts/catalog.py check`: PASS.
- `python -m unittest discover -s tests -v`: 31/31 PASS.
- `python experiments/registry-v3/reproduce.py`: PASS. Original fixture and output hashes, historical FTS5 and JS per-query results, summary metrics and projection bytes match (runtime and input-container provenance excluded from behavioral comparisons).
- Original v2 and v3 design archive digests are recorded in the experiment manifest. The v2 source archive was not modified.

No external link check, hosted CI, actual model evaluation, or browser benchmark was run in this packaging round. Prior experiment limitations and planned v3 gates remain unchanged.
