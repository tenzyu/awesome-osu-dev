# Validation record

Snapshot: 2026-12-13. All commands below were executed locally unless noted.

| Gate | Result |
| --- | --- |
| Catalog generation and deterministic projection check | PASS — 205 records, 122 selected |
| JSON Schema (Draft 2020-12), unique IDs/URLs/aliases, evidence gates, relations and parent cycles | PASS |
| Unit and adversarial regression suite | PASS — 23 tests |
| Representative `jq` capability lookups | PASS — BoBERT token encoder; osu-rs child resources; CM3P local embeddings and dataset |
| Public link checker, mocked responses and public-address guard | PASS in unit tests |
| Real public link-check sample | INCONCLUSIVE — 3 of 3 DNS failures, exit 2 |
| awesome-lint 2.3.0 | NOT RUN — package absent from local npm cache; network unavailable. Advisory CI configured. |
| CI on GitHub | NOT RUN — no repository created/published |
| Listed tools, models and papers | NO independent execution or benchmark verification; see per-record levels |
| Saturation / ecosystem-wide coverage | NOT ESTABLISHED |

Reproduce local checks:

```sh
python -m pip install -r requirements-dev.txt
python scripts/catalog.py build
python scripts/catalog.py check
python -m unittest discover -s tests -v
```

A network-enabled runner can optionally execute `python scripts/check_links.py` and `npx --yes --package=awesome-lint@2.3.0 awesome-lint`. The link checker exits 2 for inconclusive failures and 1 for detected 404/410 responses. Neither check is proof of a resource's technical accuracy or rights. These CI jobs have not run remotely.

Process: applied the requested pstack workflows to the local artifact. `poteto-mode` kept changes local and reversible; `figure-it-out` separated evidence, generation and validation; `swarm` used bounded parallel source retrieval (no independent worker capability exposed); `principle-build-the-lever` created the generator and reusable checks; `interrogate` tested adversarial record mutations and stale projections. This is not an independent multi-agent review.

## Round v2 (2026-12-13)

| Gate | Result |
| --- | --- |
| Original ZIP baseline | PASS: 205 records, 122 selected, original 23 tests |
| Updated schema, evidence, relationships and generated projections | PASS: 264 records, 170 selected |
| Exact baseline comparison | PASS: 59 net new IDs, 0 deleted, 37 changed baseline records, 33 discovery promotions |
| Discovery log audit | PASS: 8 queries, 48 returned occurrences, 47 distinct repository tokens, 26 documented or source-verified distinct results |
| Regression suite | PASS: 31 tests, including frozen-round history, false identity, false counts, invalid promotions and evidence references |
| Source code spot-check | 8 total source-verified records; no new claim of independent replay parsing correctness |
| Rust replay lookup | PASS: 6 documented or stronger records, including a catalog-only fork and a historical database parser |
| Public link probe (real network) | INCONCLUSIVE: 5 of 5 DNS failures, exit 2; see link-sample-v2.json |
| awesome-lint | NOT RUN: local npm cache query returned no package; network unavailable |
| Independent worker review | NOT RUN: parallel connector retrieval and separate validation passes instead |
| GitHub CI / publication | NOT RUN: no remote writes |
| Exhaustive discovery, independent product execution, weight/data rights | NOT ESTABLISHED |

Round log retained baseline and immutable end snapshots so later catalog edits do not silently change historical discovery statistics. New source records and lifecycle relationships are validated independently. This round did not execute downloaded third-party code or collect beatmaps or replays.
