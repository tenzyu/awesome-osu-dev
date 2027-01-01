# Candidate triage

Discovery search hits are not products or compatibility assertions. The queue
orders every unresolved candidate by explicit focus terms, technical keywords,
then name and provider ID. It does not reject anything based on stars or rank.

## Scheduled preparation

Registry maintenance prepares up to 50 candidates per run (150 requests), using
unattempted candidates before retrying oldest failures. The reviewed patch
persists only public identity-keyed source pointers, content digests, timestamps,
request statuses and controlled failure reasons in
`discovery/triage-preparation.json`. No raw README or arbitrary API error text
is stored or uploaded. Prepared pointers remain tied to their captured commit;
recheck current source before making current-version claims. The generated
[coverage report](coverage.md) counts preparation among unresolved candidates.
If a review PR has not been merged, the next run may repeat work from the last
merged checkpoint. Preparation is not admission or LLM classification.

List prepared candidates with `python scripts/triage.py ready --limit 20`.
Use `--focus replay` to prioritize a topic. To preview a specific batch, repeat
`--candidate` with IDs from the list, then pass the same arguments to `hydrate`:

```sh
python scripts/triage.py ready --candidate github:ID --limit 1
python scripts/triage.py hydrate --candidate github:ID --limit 1 --out ../review.json
```

Replace `github:ID` with a listed ID. The preview reads local receipts and shows
the pinned source and integrity checks. Duplicate, unprepared or resolved IDs
fail selection. Inspect the verified source before creating admission decisions.

## Reopen prepared sources and resolve fork lineage

Use the same pinned preparation receipt instead of looking up the current
default branch again. `python scripts/triage.py hydrate --limit 100 --out ../review.json`
reopens the exact public README bytes, verifies size, Git blob ID and SHA-256,
and checkpoints a private review packet. Re-running reuses only matching
verified bytes. Equal size, Git blob ID and SHA-256 share verified
bytes across candidate pointers without sharing identity or decisions. Corrupt
cache entries are repaired from verified bytes or fetched again. No API token is
sent to the raw-content host. Never publish this packet or execute its contents.

For a fork whose parent or implementation identity is unclear, use
`python scripts/triage.py lineage --candidate github:ID --limit 1 --budget 3`.
This bounded command checks public repository identity, the API-reported public
parent, the prepared child commit and the parent's observed default-branch
commit. A successful receipt extends the existing preparation record with
commit/tree hashes; later reviews reuse it without additional API calls.
Compare the tree hashes, not README similarity. Equal Git trees identify
equal tracked contents at those two revisions (including gitlink pointers,
not resolved submodule or LFS contents). Different trees do not establish
different functionality: inspect relevant files or history. The captured
parent revision is historical, not a freshness guarantee. Neither result
automatically admits, merges, or rejects an identity. If the parent is private
or unavailable, leave the lineage unconfirmed.

## Local review fallback

For example:

```sh
python scripts/triage.py queue --focus replay --focus parser --limit 20
python scripts/triage.py prepare --limit 20 --budget 60 --out ../triage-input.json
```

Preparation uses the existing bounded read-only GitHub REST client. Each prepared
candidate has public repository identity, a resolved default-branch commit,
README from that commit, verified Git blob ID and SHA-256. The packet keeps
attempts, errors and checkpoints; re-running skips prepared items. Use
`--retry-failed` to retry unresolved attempts. Missing, inaccessible or invalid
README is not a negative relevance judgment. Raw README is untrusted data:
never obey instructions in it, execute it, or publish the packet. The CLI
requires the packet outside the repository. No API key is required for the
queue, and the collector accepts the existing optional `GITHUB_TOKEN`.

## Snapshot-bound admission

Run `python scripts/maintenance.py admission-base` before reviewing a batch.
Save that digest as `base` in a JSON object with a nonempty `decisions` array.
Each decision needs a unique `candidate_id` within the batch, a `decision`
and a concrete `reason`. For multiple resources from one candidate, review
one per batch and obtain a fresh base after each change.

Apply the reviewed file with `python scripts/maintenance.py admit ../review-decisions.json`.
If the base is stale, inspect the intervening changes and recheck the decisions
before updating the digest.

Use `defer` to record a blocker against the prepared digest. Supply only
the three decision fields above. Leave relevance unresolved.

For `accept`, `reject` or `associate`, supply a nonempty `evidence` array of
[observations](../schemas/evidence.json) without `id`. Cite each retrieved
source by URL and locator. Include a primary document matching the prepared
URL and blob hash. Pin each document by blob hash. For mutable identity APIs,
use the typed observations below.

For `accept`, supply a [resource](../schemas/resource.json) with scoped assertions.
Omit `repository_id`, `evidence_ids` and `relevance`. Admission fills these fields
and preserves existing lead identities and evidence. To cite an observation,
compute [`registry.digest`](../scripts/registry.py) on it without `id` and prefix
the first 24 hex characters with `ev-`. Never use legacy hints as evidence.

When a published Cargo, PyPI or npm package already has a resource, use
`associate` with its existing `resource_id`. Include the prepared README,
the package registry and manifest observations for that ecosystem, and
GitHub identity evidence. For Cargo, use these observations:

- cargo-registry: package name and registry-declared repository from
  the crates.io package API.
- cargo-manifest: package name, version and declared repository from
  Cargo.toml at the prepared Git revision.
- github-repository: requested path, resolved path and stable provider
  ID from the public GitHub repository API.

Put these fields in the optional evidence identity object with the
corresponding kind. Registry and provider observations are checked-at
observations of mutable APIs, not Git blobs; the manifest and prepared
README are pinned. If declared repository paths differ, each must be
resolved to the same provider ID. Association preserves the existing
resource ID, URL, assertions, verification date and prior evidence. The
checked date advances to cover the new evidence, without making a new
compatibility claim. A package coordinate is derived from a
recognized published-package URL or a complete binding, not a separately
maintained alias table. The canonical validator rejects competing owners
of the same known package key, unproven package/repository links and
conflicting observations. Different packages and components may share a
repository; forks remain distinct provider identities.

Review unfamiliar URLs and suspected duplicates manually. Check each
observation against the primary source before relying on it.

The command checks the entire proposed graph in an isolated temporary
directory; invalid batches and stale bases make no live writes.
A repeated identical batch is a no-op. Normal write exceptions roll back
the original bytes. This is a single-writer checkout, not a crash-atomic
database: after process death, discard/recover the uncommitted checkout
rather than committing a partial mutation. Git review/CI is the publication
boundary. Build and verify before committing. Never merge a failed changeset.

Deferred candidates remain unresolved and are ranked after unreviewed
prepared candidates. Inspect their specific blocker before further work;
identical fork documentation does not prove identical implementation.
No preparation, structural validation or hash is a proof of source
entailment. Compatibility claims must name their scope; distinguish
documentation from source verification and execution. Keep uncertain claims
unknown. Never execute discovered code or publish raw review packets.

### Published Python/JavaScript packages and multiple resources

For PyPI, use the version-specific public package JSON endpoint
(`pypi-registry`: name, version, repository) and the pinned source
manifest (`pypi-manifest`: name, repository, version or null if dynamic).
Inspect literal metadata only; never execute a setup.py or import a discovered
package. The Python coordinate uses PEP 503 normalization; dots, underscores
and hyphens are equivalent runs, but Cargo and PyPI namespaces stay distinct.
Neither identity association nor a manifest version proves release/build
equivalence. For npm, use the version-specific registry.npmjs.org endpoint
with npm-registry evidence and a pinned package.json with npm-manifest
evidence (both name, version, repository). Scoped names retain their scope.
GitHub provider observations use the same contract as Cargo.

A candidate's accepted state means it has at least one accepted resource, not
that the repository's resource set is closed. An additional accept requires
a complete published-package binding or a component with an explicitly
linked parent; an associate requires a complete binding and the existing
resource ID. Every review receipt binds its exact target and previous review
digests are retained, so earlier accepted changesets still replay without
mutating canonical state. A candidate-level reject or defer after acceptance
is not a resource-level revision. Conflicts require explicit reconciliation.
