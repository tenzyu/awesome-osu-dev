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

List ready-to-review candidates with `python scripts/triage.py ready --limit 20`;
focus terms are optional. The output includes the pinned source pointer and
integrity receipt, not raw README bytes. Fetch and inspect that source before
creating admission decisions.

## Reopen prepared sources and resolve fork lineage

Use the same pinned preparation receipt instead of looking up the current
default branch again. `python scripts/triage.py hydrate --limit 100 --out ../review.json`
reopens the exact public README bytes, verifies size, Git blob ID and SHA-256,
and checkpoints a private review packet. Re-running reuses only matching
verified bytes. Explicit `--candidate github:ID` selections allow bounded
non-overlapping batches; equal size, Git blob ID and SHA-256 share verified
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

Use `python scripts/maintenance.py admission-base` to obtain the canonical
input digest before reviewing a batch. The input to `maintenance.py admit`
is an object with `base` and `decisions`, not the historical array format.

Each decision names `candidate_id`, `decision` and `reason`.
A defer decision records a concrete blocker against the prepared digest
without creating a negative claim. Accept/reject require a nonempty
`evidence` array using the canonical evidence schema without `id`.
At least one retrieved primary document must match the prepared URL and
blob hash. For accept, `resource` follows the canonical resource schema
except that `repository_id`, `evidence_ids` and `relevance` are
owned by admission. Scoped assertions are supplied directly; reference
evidence using `ev-` plus the first 24 hex characters of the canonical
JSON digest (see `registry.digest`). Existing lead identities and evidence
are preserved. Do not use legacy hints as support for assertions.

When a published Cargo package already has a resource, use the
**associate** decision with its existing resource_id instead of submitting
a replacement resource. The evidence array must include the prepared
README and these typed identity observations:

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

This is a Cargo-specific evidence adapter, not a universal entity
resolution oracle. Unrecognized URLs and unproved semantic duplicates
remain subject to review. Typed observations are reviewed source facts;
schema validation does not independently authenticate external claims.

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
