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

After reviewing actual sources, write admission decisions following `docs/usage.md`
and run the existing `scripts/maintenance.py admit` interface. Compatibility
claims must name their scope and evidence; current support cannot be inferred
from the search query or repository name. Keep uncertain candidates unresolved.
Use review batches rather than one PR per hit. Candidate triage is a staged
review process; it is not an independent LLM evaluation or complete census.
