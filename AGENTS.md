# Agent instructions: querying the registry

Use this index before suggesting a new osu! implementation. Prefer actual indexed
Resource IDs and their scoped evidence over model memory. This is a bounded registry,
not a proof of global nonexistence or an execution endorsement.

## Search protocol

1. Read `docs/usage.md` and `schemas/query.json` if unfamiliar with the interface.
2. Translate the request into controlled capabilities and explicit constraints;
   use `node scripts/osu-index.mjs search --plan-file plan.json` or start with
   `node scripts/osu-index.mjs search 'replay parser'` (Node 22+, no npm dependencies).
3. Use `unknown_policy: "separate"` unless the request requires confirmed-only;
   don't confuse possible matches with supported assertions. Follow the cursor
   when enumerating. Prefer relevance sorting over stars for a technical question.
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

Canonical data: `registry/`, reviewed discoveries: `discovery/`. README, site JSON,
manifest, HTML and `docs/catalog*.{md,json}` are generated. Follow CONTRIBUTING.
Start with [current status](docs/status.md), [operations](docs/operations.md) and
[triage](docs/triage.md). Use `python scripts/triage.py ready` to select scheduled preparation receipts, inspect pinned
primary sources via the resumable hydration and fork-lineage commands in the triage guide, and batch evidence-backed admission using the canonical changeset protocol in triage.md. Record concrete blockers as deferred decisions; do not turn uncertainty into rejection. Do not ask the maintainer
to run routine collection when authorized tools can perform it. Keep raw review
packets out of public commits and artifacts. Run `python scripts/verify.py`
before proposing a change; update the generator rather than generated README.
Do not execute indexed source code, expose credentials, or contribute externally
without the maintainer's authorization. No third-party code or assets are granted
CC0 merely by inclusion in this registry. Formal independent LLM QA is outstanding.
