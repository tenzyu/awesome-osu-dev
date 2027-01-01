# Agent instructions: querying the registry

Use this index before suggesting a new osu! implementation. Prefer actual indexed
Resource IDs and their scoped evidence over model memory. This is a bounded registry,
not a proof of global nonexistence or an execution endorsement.

## Search protocol

1. Read `docs/usage.md` and `schemas/query.json` if unfamiliar with the interface.
2. Translate the request into controlled capabilities and explicit constraints;
   use `node scripts/osu-index.mjs search --plan-file plan.json` or start with
   `node scripts/osu-index.mjs search 'replay parser'` (Node 22+, no npm dependencies).
3. Keep possible matches separate. For confirmed-only requests, set
   `"unknown_policy": "exclude"`. To require full support, also set
   `"allow_partial": false`. Follow [pagination](docs/usage.md) when enumerating.
   Prefer relevance over stars for technical questions.
4. Use `node scripts/osu-index.mjs get <resource-id>` to inspect evidence,
   revisions, limitations, related components and licenses. Repository stars,
   last push and detected code license are not compatibility or legal guarantees.
5. Cite primary source URLs and the scoped claim. Distinguish documentation,
   source verification, independent execution, and unknown version support.
   Never infer full current lazer parity from an upstream-derived implementation.
6. If results are absent, say "no matching record in this snapshot" and consult
   coverage (`node scripts/osu-index.mjs coverage`) before external discovery.
   Do not claim a product category is globally new without independent research.

## Maintaining the index

Follow [CONTRIBUTING](CONTRIBUTING.md) for canonical data, generation and checks.
Edit [scripts/catalog.py](scripts/catalog.py) to change the generated README,
catalog, coverage report, site snapshot, offline HTML or manifest.
Run `python scripts/verify.py` before proposing changes. See [release status](docs/status.md) and [operations](docs/operations.md).

Use `python scripts/triage.py ready` to select prepared candidates. Follow
[triage](docs/triage.md) to inspect pinned sources, compare fork lineage and
submit evidence-backed decisions. Defer concrete blockers. Never reject a
candidate solely because evidence is missing. Use authorized tools for routine
collection before asking the maintainer for help. Keep raw review packets
out of public commits and artifacts.

Do not execute indexed code, expose credentials or contribute externally
without maintainer authorization. Third-party code and assets retain their
own terms. Formal independent LLM QA remains outstanding.
