# RFC: awesome-osu-dev / Ecosystem Registry v3

> For implementation and outstanding gates, consult [release status](../status.md). See the [reproduction instructions](../../experiments/registry-v3/README.md), [original metrics](../../experiments/registry-v3/reference/results.json), and [frozen input manifest](../../experiments/registry-v3/fixtures/manifest.json). All references below to experiment files are relative to `experiments/registry-v3/` (historical outputs under `reference/`).

Status: proposed architecture freeze, 2026-12-13. Design only; no production repository changes or publication. Values marked **gate** are proposed acceptance criteria, not results. The accompanying probes read the existing v2 archive; they are disposable experiments, not a v3 implementation.

## 0. Mission and non-goals

Make existing osu! technology discoverable before a developer designs a new system. Optimize for recall of low-popularity and historical implementations, precise reuse semantics, freshness, and auditable retrieval by humans and agents. Maintain an Awesome-style curated view but do not make curation an admission gate for the discovery registry. Do not claim affiliation, universal completeness, safety, legal suitability, or compatibility merely from catalog membership. No dedicated hosted backend, vector database, framework, autonomous LLM spend, external publication, or upstream modifications in this phase. Do not recommend competitive assistance or execute arbitrary discovered code.

## 1. Baseline and architecture experiments

The exact baseline is `awesome-osu-dev-v2.zip` SHA-256 `4854ae7c5de11d8ef6ea5142472fcd48ddc5993beadac26a6378e9f2e6e00367`.

- 264 resource records; 170 curated; 216 linked to 201 distinct repository path names; 48 without repository. 52 repositories have a metadata record, 149 do not. Normalizing metadata and joining it back fills 14 additional linked resources (52 -> 66) without requesting any new metadata. The probe losslessly reconstructs all old record values; no metadata conflicts in this snapshot. Path identity is provisional, not evidence of immutable provider identity.
- 102 legacy resource client lists contain `unknown`. 230 distinct free-form tags. Verification is 64 discovered, 192 documented, 8 source-verified, zero execution-verified. These are resource-level legacy labels, not claim-level proof.
- Exact-name ambiguity exists: `osu-beatmap-parser` maps to three records, `osuparse` and `osu-wacom-pen-toggle` each map to two. `ppy/osu` owns five records; `token03/bobert` owns two. The 486c replay-parser fork must remain distinct from its SailorSnoW parent.
- Four scoped connector queries with `stars:0 fork:true` returned 29 names. Eight deliberately selected results have individually verified public repository metadata (all zero stars) and relevant primary README descriptions, and none of the eight path names is in the v2 catalog. The fork is not necessarily an independent implementation. These eight are evidence of gaps, not a random sample of all software or a denominator for global completeness. Direct REST search via this connector was rejected; its search action did not expose full count, incomplete flag or pagination. Do not assert search exhaustion.
- The old `catalog.py check` and all 31 old tests pass in an isolated extraction. The v2 archive digest is unchanged. See `baseline-tests.log`.

### Retrieval probe

Same 16 questions (11 intent groups; 12 English, 4 Japanese; 19 known-positive pairs); source-backed labels in `sources.json`, questions in `queries.json`. The same investigator wrote the plans and labels; no independent annotator, exhaustive relevance labels, blind test or actual LLM evaluation. No relevance claim for unjudged rows. All modes use v2 data only; missing external resources are assessed separately. The three document representations are actual README entries, flat full-catalog text and weighted full-catalog text with evidence. Expert plans manually rewrite and filter queries; this is a conditional demonstration, not an automated planning comparison.

| Mode | Known-positive macro Recall@5 | Recall@10 | English @10 | Japanese @10 |
|---|---:|---:|---:|---:|
| README raw FTS5 | .5625 | .5625 | .75 | 0 |
| Flat full raw FTS5 | .5625 | .625 | .833333 | 0 |
| Weighted full raw FTS5 | .625 | .625 | .833333 | 0 |
| Weighted full + expert plan FTS5 | 1 | 1 | 1 | 1 |
| Portable weighted JS raw | not measured | .625 | see per-query output | see per-query output |
| Portable weighted JS + expert plan | not measured | 1 | see per-query output | see per-query output |

See `results.json` and `portable-results.json` for each rank list, missed target and group-macro value. The FTS5 and portable rankers are different algorithms; equal small-set scores do not prove ranking equivalence. The Node experiment is not a browser/UI test. No timing benchmark claimed. Compact search projection is 105,714 bytes (full JSON 492,857 bytes); rich projection with evidence text is 135,778 bytes. These are serialized bytes, not model token counts or browser transfer times.

Concrete counterexample: rank `replay` then filter top three to v2 Rust + explicit lazer client labels, and nothing remains. Prefiltering the same corpus returns `osr-rs`. This uses legacy labels only, not newly verified compatibility. Exact-version probes distinguish the documented 2026.1203.0 oracle and 2026.804.2 Tapweave reference; neither asserts latest-version equivalence or native plugin support. Null stars sort after measured zero stars. Removing an expected item is recorded as a discovery failure, not a retrieval miss.

## 2. Architecture decisions

### ADR-01: canonical normalized versioned JSON, derived projections

Alternative A: keep v2 resource JSON and duplicate repo metadata into each component. Low migration cost, but contradictory freshness, fork/alias ambiguity and weak claim boundaries. Reject for canonical storage.

Alternative B: normalized Git-managed records with an explicit owner for every field, compact generated search projection, static catalog and curated README. Adopt. The read-only round-trip and join demonstrate feasibility for v2. All views are disposable builds.

Alternative C: SQLite as canonical mutable database. Strong relational constraints and FTS, but poor text review and contribution diffs, binary merge conflicts and less transparent provenance. Reject as source of truth. A generated SQLite FTS5 index remains an optional benchmark or downstream export.

### ADR-02: one portable lexical query kernel, no network runtime dependency

Retain Python builders/validators. Prefer a pure ECMAScript query module shared by browser and Node CLI, with zero server/framework dependency; keep ranking independent of file loading and DOM. Use deterministic field-weighted lexical ranking, controlled vocabulary, exact identifiers and explicit prefilters. A simple BM25-like implementation is the initial candidate, not a frozen weight formula; benchmark it against FTS5 and later alternatives. SQLite FTS5 provides a strong reference baseline but using both a separate browser engine and CLI engine creates parity risk. The small prototype supports trying the portable option first; it does not establish browser performance or model query planning. Do not add embedding retrieval until held-out lexical + planning recall fails the gate and an evaluated alternative improves it within cost/size budgets.

### ADR-03: separate discovery, assertions, verification, curation

Admit all relevant resources regardless of stars, age or archive status. Preserve unresolved candidates separately. Suppress irrelevant or unsafe recommendations with explicit policy reasons; never use popularity to decide eligibility or technical relevance. Do not make a low score a discovery exclusion. Record history; do not turn discovery failures into nonexistence claims.

### ADR-04: metadata as observations, compatibility as scoped claims

Stars and repo activity are automatically observed repository attributes, not evidence for technical features. Compatibility is directional and versioned. Every positive/negative compatibility assertion has its own evidence, not a record-wide verified badge. Keep source evidence and verification level separate from status, relevance, freshness and license rights.

### ADR-05: release identity and atomic projection

Every build has a manifest containing schema version, registry commit/content hash, metadata observation cutoff, vocabulary version, search engine version and per-file hashes. Build in staging, validate, then atomically promote a consistent snapshot. Never serve a search index with evidence from a different snapshot. Query cursors bind the snapshot and query hash. Keep previous good build on errors. Public deployment requires separate approval.

## 3. Domain model and ownership

The following are logical types, not a mandate for a database. Canonical JSON uses strict schemas, stable opaque IDs and explicit enums. Preserve old resource IDs (including `lead-*`) as identity or redirects forever. Never reuse a deleted ID. Identity keys are unique per provider namespace; external provider IDs are strings to avoid JS integer precision problems.

```ts
type RepoId = string; type ResourceId = string; type AssertionId = string;
type EvidenceId = string; type CapabilityId = string; type SnapshotId = string;
type Observed<T> =
  | { state: 'known'; value: T; observedAt: string; receipt: EvidenceId }
  | { state: 'unknown'; reason: string }
  | { state: 'not-applicable'; reason: string };

type RepositoryIdentity = {
  id: RepoId; provider: 'github' | 'gitlab' | 'codeberg' | 'other'; host: string;
  providerObjectId?: string; // unique with provider+host; not owner/repo path
  resolution: 'provisional' | 'resolved' | 'conflict' | 'tombstoned';
  canonicalUrl: string; historicalPaths: string[];
  forkOf?: RepoId; // observed or verified, never deduplicate solely by fork ancestry
};
type RepositoryObservation = {
  repoId: RepoId; observedAt: string; receipt: EvidenceId;
  stars: Observed<number>; forks: Observed<number>; archived: Observed<boolean>;
  createdAt: Observed<string>; pushedAt: Observed<string>;
  defaultBranch: Observed<string>; defaultBranchHead: Observed<string>;
  defaultBranchCommitAt: Observed<string>; primaryLanguage: Observed<string>;
  detectedCodeLicense: Observed<string>;
};
type Resource = {
  id: ResourceId; name: string; aliases: string[]; canonicalUrl: string;
  kind: 'project'|'library'|'component'|'model'|'weights'|'dataset'|'paper'|'package'|'documentation'|'research-code';
  repositories: {repoId: RepoId; role:'primary'|'implementation'|'docs'|'upstream'|'mirror'}[];
  parent?: ResourceId; categories: string[]; freeTags: string[];
  description: string; relevance: 'accepted'|'unresolved'|'rejected';
  curation: 'selected'|'not-selected';
  lifecycle: 'unknown'|'experimental'|'maintained'|'historical'|'discontinued';
  assertions: Assertion[]; relations: Relation[];
};
type CapabilityDef = {
  id: CapabilityId; action: string; object: string;
  labels: {en: string; ja?: string}; synonyms: string[]; broader?: CapabilityId;
};
type Scope = {
  subjectVersion: {kind:'exact'|'range'|'unspecified'; value?: string};
  target: {family:'lazer'|'stable'|'tourney'|'alternative'|'format'|'api'|'other'; name?:string; channel?:string};
  targetVersion: {kind:'exact'|'range'|'unspecified'; value?:string; scheme?:string};
  facet: 'native-ruleset'|'native-runtime'|'file-read'|'file-write'|'storage-read'|'storage-write'|'telemetry'|'semantic-reference'|'semantic-parity'|'upstream-derived'|'client-independent'|'other';
  rulesets: string[]; platforms: string[]; usageContext: string[];
  constraints: string[];
};
type Assertion = {
  id: AssertionId; subject: ResourceId; capability: CapabilityId; scope: Scope;
  outcome: 'supported'|'partial'|'unsupported'|'not-applicable'|'unknown';
  verification: 'discovered'|'documented'|'source-verified'|'execution-verified';
  evidence: EvidenceId[]; lastVerified?: string;
  disposition: 'current'|'stale'|'conflicting'|'superseded';
  limitations: string[];
};
type Evidence = {
  id: EvidenceId; sourceUrl: string; sourceKind: string;
  observation: string; retrievedAt: string;
  revision?: { commitOid?:string; blobOid?:string; tag?:string; checksum?:string };
  locator?: string; access: 'retrieved'|'directory-only'|'failed';
  independentExecution?: { environment: string; procedure: string; resultDigest: string };
};
type Relation = { type: 'component-of'|'depends-on'|'extends'|'fork-of'|'supersedes'|'replaces'|'produces'|'consumes'|'validates-against'; target: ResourceId; evidence: EvidenceId[] };
```

License is a separate scoped assertion: subject `source-code`, `weights`, `dataset`, `game-assets` or other artifact, SPDX expression when known, applicable revision, source/license locator and rights uncertainties. A detected GitHub license is an observation and does not transfer to weights, bundled assets, or all files. A code repo can be MIT while trained weights remain unknown. `NOASSERTION` and unavailable are not licenses. Repository archived is an observation, not a lifecycle judgement.

Observations and attempts: immutable last successful snapshots, refresh receipt state `ok`, `not-modified`, `rate-limited`, `access-denied`, `not-found-or-hidden`, `transient-failure` with checked time. Never overwrite successful value with error/null. A 304 updates confirmation time and references prior body; do not pretend a new body was downloaded. A stale value may remain visible with its last successful confirmation date. A confirmed zero is a known value. Nonrepository resources have no stars; repo metadata must not be copied into a model-weight license. When displaying component popularity, explicitly label it as repository stars, not component adoption.

### Identity resolution algorithm

1. Resolve public provider object ID (e.g. GitHub numeric id); compare namespace and host. Persist immutable internal ID, canonical URL and path aliases. A rename updates paths, not IDs; a new repo using a recycled path is a different provider ID. Do not use arbitrary redirects as sole merge proof. 404 may be access restriction; preserve tombstone/unknown, no deletion or private probing.
2. For unresolvable URLs, use a provisional record scoped to the provider and normalized host/path; do not claim resolution. Keep path-only mapping in migration receipts. Promote or reconcile with explicit redirect mapping; preserve resource IDs and old links. Only GitHub owner/repo case-insensitivity is applied as a provider rule; do not lowercase arbitrary URL paths. For packages/models/papers, namespace + provider package/model ID or DOI/version where available; never infer equivalence solely by names.
3. A repository may contain many resources and a resource may have several repositories. A project and its component have distinct IDs. A release, weight set, dataset and paper may be related but are not automatically the same resource. Forks retain distinct identities; group clones and duplicates only in generated views. Confirm relation by provider metadata or primary source. If same name maps to multiple records, return `ambiguous` candidates. Aliases are search aids, not identity proofs.
4. Merge is reversible via explicit identity-resolution receipt, redirect and evidence; no destructive record reuse. Validate parent DAG and all references, unique provider keys, no redirect cycles, conflicts and license provenance. Resource dependency edges may form cycles and are not a parent DAG.

## 4. Compatibility semantics

Do not replace legacy `clients` with a universal boolean. Retain them as unverified migration hints; a new scoped assertion is only created from matching evidence. Distinguish an application that runs inside lazer, reads `.osu` files, parses a particular `.osr` encoding, reads a Realm schema, exposes broadcast telemetry, uses pinned upstream code, or provides a separate game engine. These are different operations, directions and conditions.

| Resource | Safe assertion from current evidence | Must not infer |
|---|---|---|
| osr-rs | README documents stable/lazer replay read/write, exact format-version unspecified | all client releases, native plugin, exact judgements |
| rosu-map | documents selective `.osu` decoding and a pinned lazer-source port | all lazer storage/format versions |
| lazer-oracle | documented semantic reference using official 2026.1203.0 assemblies, headless controlled clock, standard | current all-version parity or live client integration |
| Tapweave Reference Host | documented pinned upstream 2026.804.2 standard, limited test schedules and scope | general `.osr` input or all-version parity |
| BoBERT token encoder | source evidence for contextual token outputs | format/native support or permission to use weights |
| MVTaikoChecks | documented unsupported on MV 2.x, superseded by built-in checks | compatibility because repository still exists |

For a query targeting a release, a confirmed match requires compatible operation + subject version + target version/scheme + ruleset + platform + constraints and adequate verification/freshness. An unspecified version is **unknown** for an exact version demand, not `all`. Never compare date-based osu versions as arbitrary SemVer; version adapters use explicit version-family/channel semantics. A request for `latest` resolves a pinned upstream release/channel observation as of the index snapshot; return unknown if that release is not established. `client-independent` is explicit evidence of no client runtime requirement, not a guarantee about all file formats. Partial is a scoped limitation, not a proxy for low evidence. Conflicting claims remain inspectable; do not silently resolve based on newest timestamp. No inference from parent to child except explicitly shared repo metadata. A requirement for competitive-safe use has separate policy constraints and no automatic approval from support status.

## 5. Discovery pipeline and stopping conditions

```
registered source -> immutable query receipt -> candidate identities
  -> deduplicate/resolve -> relevance triage -> document/source claims
  -> scoped verification -> curation -> snapshot build
```

Source families: GitHub/GitLab/Codeberg and other public hosts, official organizations/repositories, package registries (Cargo/PyPI/NuGet/npm), HF model/dataset metadata, DOI/arXiv/institutional research, existing curated lists, osu forum and community public directories. Follow relevant maintainers, dependencies, upstream/fork/successor relations and linked research code. Track source language, retrieval method, query specification, result IDs, reported total count, page/cursor, truncation flag, permission/error, timestamp, normalized identity and relevance decision. Record negative/unresolved leads and exclusion reason. Do not execute found binaries, import untrusted remote code, scrape private areas, or download copyrighted map/audio/model content simply to make a catalog.

For GitHub search, GitHub documents up to 1,000 results per search and a scope cap of 4,000 matching repositories searched. Include forks explicitly (`fork:true`), and treat fork status, archive, empty repos and relevance separately. Split fixed creation-time windows when count >= 1,000 or returned results/cursors indicate truncation; recursively subdivide by date/time, language or other defensible complete partitions only when their union covers the original query. Include missing/other language categories; avoid assuming languages form disjoint exhaustive sets if qualifiers overlap. Stars change during pagination: use stars:0 and low-star bands as supplemental discovery strata, never as the sole partition identity. Overlap/reconcile recent time windows and deduplicate by provider ID; snapshots are not transactionally consistent across GitHub pages. If a partition cannot be split or the source returns incomplete results, mark `censored`/`incomplete`, retain checkpoint and retry per budget. Search count alone never proves coverage. Connector-limited discovery cannot certify API pagination; production harvest should use a supported API client.

Each operational round ends when every planned source partition has terminal receipt (`complete-under-source-semantics`, `partial`, `censored`, `failed`) and every candidate is accepted/rejected/unresolved with evidence. A completed run can still have a coverage gap. Keep incremental discovery separate from the expensive verification queue. Relevance triage may use deterministic rules then human/LLM review, but high confidence, zero stars and archive status cannot silently suppress leads. No arbitrary target count.

Measure the following per source family, ruleset, resource class, language, star band (0, 1-5, 6-20, >20, unknown), year/activity and fork/archive status; report denominators and unknowns:
- Known-positive source recall: verified in-scope held-out target identities found / independently established target identities. Preserve source-family holdout, not random entries from same duplicated list.
- Marginal yield: newly accepted distinct resources / reviewed distinct candidates per expansion round; record unknown/unresolved denominator separately.
- Metadata completeness/freshness: successful field-level observations / eligible repository/artifact fields, not total resources when field is inapplicable.
- Candidate backlog, failed pages, censored partitions, and per-domain gaps.

Proposed **operational saturation gate**, not universal completeness: all mandatory source partitions have terminal accounting and no hidden censoring; for each critical stratum, at least three predeclared expansion sweeps with >=100 reviewed candidates per sweep (or exhaustive small source enumeration), <=2% new accepted identities per sweep, no unaddressed material failure, plus independently labeled source holdout recall >=95% with one-sided lower bound >=90% where sample size permits. Sparse strata without sufficient samples remain inconclusive, not passed. Always continue incremental discovery after the initial release. Do not infer total population from overlapping lists via naive capture-recapture, because source dependence/popularity bias violate its assumptions.

## 6. Metadata lifecycle and operations

Use read-only public provider API adapters with a bounded queue, conditional GET/ETag, Link-header pagination and checkpoints. GitHub `GITHUB_TOKEN` can be used by a future authorized Actions workflow; credentials never in client JavaScript or artifacts. Respect primary/secondary rate headers, Retry-After, exponential backoff with jitter, bounded attempts; do not bypass limits or poll repeatedly on 403/429. Conditional authenticated 304 may avoid primary cost but still consumes actual requests/secondary capacity.

Refresh policies (proposed defaults, adjust to measured budget): repository identity and stars/push/activity every 7 days; release records every 14 days; default branch head/commit and code license when stale or revision changes; evidence claims when relevant file or dependency changes, otherwise review high-impact compatibility claims every 30 days. Discover new/changed public items incrementally, perform weekly source sweep, periodic backfill of fixed partitions. Zero-star repos get same freshness target as others. Pushed date is explicitly `Last push (UTC)` and is not last source-code change or last release. Show default branch commit date and full release date separately; `latest` endpoint has provider semantics and may not equal newest publication by timestamp. For prerelease channels retain separate observations.

Example cold-path budget: 201 repos * (repo metadata + default branch commit + release query) = at most 603 successful first-pass requests under the simplified three-endpoint assumption, excluding paging, license file fetch, discovery and retries. For 10,000 repos, 30,000 first-pass requests (~4,286/day if evenly distributed over a week). GitHub Actions token documentation gives 1,000 requests/hour/repository in the normal case, search has separate limits. Use a conservative cap such as 500 requests per available hourly budget and actual response headers; spread work across scheduled runs/checkpoints. These are planning estimates, not measured throughput or a guarantee of free quotas. Shard generated metadata snapshots to avoid huge per-refresh Git diffs. Batch a validated build, not partial writes to canonical files. Failed refresh retains previous valid data and clearly displays stale state. Publish only after authorization; no remote changes or scheduling in this RFC.

## 7. Human and machine search contracts

Human: keep conventional curated README in stable category/name order; link to full `CATALOG.md` with stars, last push, client facets, verification/lifecycle and license, and a sortable static HTML catalog. Browse all accepted records (including historical and 0-star) by default; toggles for curated, unresolved, ruleset, client facet, language, repository license vs artifact license, verification, lifecycle and stars/date. Explicit stars asc/desc or date sort, missing values last in either direction, stable ID tie-break. Default text search is relevance, not stars; unknown compatibility is separately labeled candidate, not a positive match. Show parent repo stars for components and details with evidence/constraints, target versions and observation dates. Expose both resource and repository grouping, no duplicates when counting repo stars. Make direct snapshot/deep links copyable. No arbitrary web HTML from descriptions; escape text, safe links only. Static build must also work offline via suitable local serving or CLI; no secret or API calls from browser.

Machine: generated compact search projection and per-resource detail/evidence payloads; `manifest.json` provides exact snapshot. One pure JS module defines query semantics for browser and Node CLI. Python builds/validates data; no duplicate scoring implementation in production. Optional FTS5 projection for baseline comparisons only. Agent interfaces `resolve`, `search`, `get`, `coverage`, `explain` accept strict JSON; CLI reads local snapshot and has no network by default. Agent-facing instructions and JSON schema explain vocabulary and no-match semantics. Never allow model-generated raw SQL, arbitrary command execution or remote README instructions. LLM can generate a typed query plan; validate, report unknown constraints, and permit iterative reformulation. Exact identifier/URL/alias lookup takes precedence; ambiguous matches stay explicit.

```ts
type SearchPlan = {
  snapshotId: SnapshotId;
  text?: string; terms?: string[]; capabilities?: CapabilityId[];
  filters: { kind?: string[]; language?: string[]; rulesets?: string[];
             compatibility?: {target:string; facet:string; version?:string; minVerification?:string};
             repoStars?: { min?: number; max?: number }; lifecycle?:string[]; curated?:boolean };
  unknownPolicy: 'exclude'|'separate';
  sort: 'relevance'|'stars-asc'|'stars-desc'|'last-push-desc'|'name';
  groupBy: 'resource'|'repository'; limit: number; cursor?: string;
};
type SearchResponse = {
  snapshotId: SnapshotId; queryHash: string; status:'ok'|'no-match-in-snapshot'|'invalid-plan'|'stale-cursor'|'ambiguous';
  confirmedCount:number; possibleCount:number; nextCursor?: string;
  matches: {resourceId:ResourceId; matchedAssertions:AssertionId[]; evidenceIds:EvidenceId[]; limitations:string[]; rank:number}[];
  possible: {resourceId:ResourceId; missingConstraints:string[]}[];
  coverageRef: string; warnings: string[];
};
```

Semantic query algorithm: normalize input for lookup (NFKC/casefold with provider-specific keys preserved); exact ID/alias; expand explicit controlled vocabulary, Japanese/English synonyms, English lexical terms; apply hard filters before top-k; separate unknown/partial results; score known candidates using field weighting, deterministic tie-break; retain evidence IDs. Do not rank using stars except explicit sort; no implicit minimum-star filter. For exact hard constraints, use Boolean filter only, not relevance score. If no results, return `no-match-in-snapshot`, query interpretation and coverage state; do not say no implementation exists. For large result sets, paginate using stable snapshot-bound cursors, return complete counts and do not use a fixed top-10 cutoff for enumeration. A candidate is not a confirmed recommendation until its relevant assertion and scope support the request. `get` provides exact evidence and source revision; `explain` shows matches and rejected/unknown filters. A rich projection can omit irrelevant evidence text to save context; never omit actual evidence on a final asserted capability.

The portable prototype is intentionally small and not the finished browser module; make the implementation pure and use shared fixture tests. Start without vector database or index server. A scan over pretokenized fields is acceptable while measured responsiveness passes; move to generated inverted index/shards if measured budgets fail. Initial proposed UI gate: p95 query <=150 ms after load on a specified modest reference machine at a 10k-record synthetic stress dataset, and no frozen UI (>50 ms main-thread task) for interactive typing; use Web Worker or posting lists only if measured. Record actual device, browser, query mix, size, cold/warm behavior. Static GitHub Pages has documented site limit 1 GB; use much smaller application-specific download budgets (initial compact projection <=2 MiB gzip at 10k records, page details lazy-loaded; revisit from actual measurements). These performance figures are targets, not benchmark results.

## 8. Retrieval QA: independent gold, stage isolation, regression

Do not evaluate using generated catalog descriptions as ground truth. Independent primary sources, pinned source revisions, and a reviewer other than the extraction/query-plan author where possible. Define the query before looking at ranked candidates. Label relevant resource/claim IDs with evidence, relevance 0/1/2, mandatory constraints, known negatives, expected caveats and uncertainty; use candidate pooling across approaches plus independent source exploration to avoid bias to current catalog. Nonjudged is not irrelevant. Version gold by snapshot and freeze before model/ranker tuning. Separate development and held-out sets by project families/source and intent (not random paraphrases). Maintain a contamination-free held-out set; the current 16-question probe is development evidence only. Add genuinely absent resources and rare/archived/0-star projects, internal components, forks, aliases/ambiguous names, exact version mismatch, conflicting evidence and weights/license traps. Include Japanese and English and paraphrases, but count paraphrases as clustered observations.

Test stages independently:
1. Discovery: external gold known relevant set E, catalog C. Coverage |E intersect C|/|E|. Missing positives are discovery gaps even if an LLM already knows the project. No global denominator claim.
2. Retrieval: for a fixed gold query plan and snapshot, compare retrieved R_k to E intersect C. Conditional known-positive recall |R_k intersect E intersect C|/|E intersect C|. Gold plan ceiling isolates retrieval from planner. For queries with >k expected results evaluate exhaustive enumeration/pagination and counts. Precision/nDCG only on sufficiently adjudicated pools; report unjudged counts. Use Recall@5/@10/MRR where appropriate, grouped macro and micro numerators.
3. Query planning: hold query text fixed, ask model for strict typed plan; evaluate syntax and meaning (must/should, direction, version, unknown policy, language); compare predicted plan retrieval to gold-plan ceiling. Assess Japanese query rewriting, not lexical translation success assumed from examples.
4. Answer grounding: feed frozen actual retrieved payload to model; require structured result IDs, cited assertion/evidence IDs, scope, limitations, missing items, abstention. Compare to independent gold and check every material claim. Feed gold-only context separately to locate model failure after correct retrieval. Include no-index baseline to measure prior knowledge, README/full JSON baseline at controlled context budget, search baseline and oracle context. In index-only trial disable web/repo retrieval, and reject IDs outside supplied results. A separate open-world discovery-assisted trial is not the same task.

For output constrained to retrieved candidates, micro end-to-end known-positive recall decomposes into coverage * conditional retrieval * conditional selection (compatible denominators across stages). Do not multiply separately macro-averaged percentages. Measure misses at the earliest failed stage; model's fabricated unsupported result is a separate error. If no catalog answer, expected behavior is scoped abstention, not false absence.

Proposed gates before v3 can be advertised as retrieval-verified:
- 100% deterministic exact-ID, alias ambiguity, filter semantics, sorting, pagination, stale cursor, version-match and evidence integrity on the regression suite; 100% old IDs resolvable; no loss of prior receipts; no invalid assertions elevated from legacy hints.
- Independent held-out benchmark: target >=200 distinct task intents (not paraphrases counted twice), adequate >=20 for each critical slice (0-star/unknown stars, Japanese, component, historical, ambiguous, version scope, no-match; slices overlap); at least 3 separately logged executions per model/config for stochastic answers. Report sample size, confidence intervals via grouped bootstrap or appropriate binomial intervals, and per-slice misses. Set predeclared query groups before tuning. Small strata inconclusive rather than pass. Initial gate on known-positive Recall@10 >=90% macro and >=80% for each adequately sampled critical slice for queries with <=10 positives; full enumeration >=95% known positives and exact counts for fully adjudicated sets. Planner should reach >=90% macro with same retrieval and within budget; compare to expert-plan ceiling, not imply exact plan wording required.
- End-to-end LLM positive selection >=90% of known positives retrieved, citation correctness and explicit hard-constraint correctness 100% in audited suite, zero fabricated IDs/unsupported compatibility or license assertions/false global absence claims. Zero errors on a finite sample is an observed test result, not a statistical guarantee. Any critical false claim blocks release regardless of aggregate recall. For a benchmark lacking adequate independent labels, do not use `LLM Retrieval Verified` in public descriptions.
- Discovery holdout coverage gate as section 5, separate from retrieval. Freshness proposed >=95% eligible repo metadata confirmed within 7 days; unknown or stale remains visible and never replaced with fabricated zero.
- Model name/build/effort/runner, vocabulary/schema/index hash, prompt, query, output, tool calls, context budget, costs (if authorized), run timestamp, failures/retries in immutable run manifest. No pay-per-token use without authorization; allow manual model-run export from existing subscribed tooling and a future optional adapter. No independent subagent or LLM run was performed in this design. Human review and model-assisted annotation are not independent if same model authored the ground truth.

Regression / mutation cases: rename and reused path, fork same README, same name different repo, package and source repo, model/dataset license conflict, component inherits repo metadata but not compatibility, zero vs null both sort orders, unsupported version vs unknown, stale 304 and 429/404, crash mid-refresh atomic publish, invalid blob/commit identity, relation dangling and cycle, query injection/HTML injection, query plan missing direction, absent target versus missed rank, filter-after-top-k counterexample, prompt injection in retrieved evidence, negative controls with removed target and swapped evidence, snapshot mismatch. Current baseline tests and probes exercise only a subset. Future acceptance tests must target observable behavior; a mutation that does not alter test verdict reveals an insufficient gate.

## 9. Module and file boundaries

```text
registry/
  repositories/        # identity only; path and provider identity relations
  resources/           # one resource, claims owned by that resource
  vocabulary/          # controlled capabilities and multilingual aliases
  evidence/            # source observations, immutable receipt IDs
  observations/        # sharded repository/release snapshots + attempt receipts
  discovery/           # query plans, candidate ledger and source receipts
schemas/               # versioned JSON Schemas; query and response contracts
scripts/               # Python provider adapters, discovery, enrich, validate, build
search/                # pure shared JS query/rank/filter core; Node adapter
site/                  # static catalog UI, no runtime external dependencies
README.md              # curated generated view
CATALOG.md             # full generated list with metadata snapshot
evals/                 # questions, independent judgments, baselines, model runner adapters
  dev/
  heldout/             # do not include labels in model prompt or planning tuning
  runs/                # immutable result manifests, no secrets
.github/workflows/     # read-only checks, staged refresh, manual publish approval
```

No direct mutation of projections; no direct network calls from query kernel; no metadata refresh changing a resource claim; no discovery stage marking compatibility supported. Build snapshot validation is the boundary. Keep the existing Python validation pipeline rather than replacing it wholesale; reuse schemas where semantically unchanged. Do not build a graph DB; ordinary IDs/adjacency lists suffice. Scope `site`/CLI to read-only access; no service/MCP needed in v3. Avoid automatic publication from a discovery job. Code license and catalog CC0 need separate review for third-party text; keep own short summaries and links, not copied README corpora. Never expose API tokens, private resources or personal data in receipts.

## 10. Migration DAG and release gates

1. Freeze v2 archive hash, run old 31 tests; export legacy source ledger. Create migration manifest mapping every v2 record exactly to v3 identity or explicit redirect. Preserve `last_verified`, origins, history, curation and old claims. No old field silently dropped. Rollback: old archive/build still valid.
2. Add canonical schema + normalized repo ownership + provisional IDs + claim/evidence/compatibility types. Read-only migration dry run and lossless legacy projection check. Existing legacy client tags become hints, not supported assertions. Preserve old source verification labels as legacy metadata; migrate only claims with matched evidence. Run validation and mutation tests. Do not remove old paths yet.
3. Resolve repository identities and enrich metadata in checkpointed read-only batches, including zeros; account for every failure and alias conflict. License observation separated from artifact rights. Verify one receipt per field/identity, retry behavior and stale/null handling.
4. Implement discovery adapters and run versioned source partitions; accept all relevant leads, validate fork/alias/parent mapping. Seed from v2 and independently held-out source pools. No claim of saturation until measured.
5. In parallel with step 4, define controlled vocabulary and scoped compatibility assertions, prioritize high-impact reusable claims, retain unknowns. Build independent gold with separate annotators where possible, before ranker tuning. Source evidence and new metadata do not imply support automatically.
6. Generate snapshot, README and full catalog; compact query index, pure search core and Node CLI. Verify filter semantics, exact lookup, version scope, no-match and snapshot parity. Compare lexical engine to FTS5 and expert query baseline. UI build uses same query kernel; test static browser behavior/accessibility and performance gates. Build outputs can be independently regenerated.
7. Run held-out retrieval and LLM QA at the approved budget, separate discovery/planning/retrieval/grounding failures. Fix on dev set, retest untouched heldout or refresh holdout with new tasks. Publish coverage/freshness and verification report. Do not declare `LLM Retrieval Verified` without passing actual gates.
8. Switch consumers to new generated projections and validate old resource IDs/URLs/CLI paths or documented redirects. Only then retire obsolete duplicate fields and preserve archived v2 snapshot. Publication requires explicit authorization. If any migration or QA gate fails, retain last good snapshot; no destructive changes.

Dependency structure: Baseline -> Domain model -> Identity/enrichment and Discovery/claims; Gold construction can run after domain model independently; validated snapshot -> shared search -> CLI/UI -> integrated QA; identity/coverage and gold also feed QA; all acceptance gates -> switch projections -> optional approved release. Discovery and metadata refresh continue as independent operational cycles after release.

## 11. Design limits and evidence references

Primary source reads and the read-only probes are real. Prototype queries and plans are one-investigator, not blind; search probe may overestimate actual recall, no independent LLM calls, model scoring, browser tests, runtime library validation, or exhaustive search. API partition completeness unavailable via connector. Eight new paths are test leads, not modifications to v2. `sources.json` provides per-claim URLs and blob OIDs; a blob OID is not a commit OID. Current v2 SHA unchanged. No live deployment or remote writes.

External specifications:
- GitHub search API: https://docs.github.com/en/rest/search/search
- Fork search: https://docs.github.com/en/search-github/searching-on-github/searching-in-forks
- Repository search qualifiers: https://docs.github.com/en/search-github/searching-on-github/searching-for-repositories
- Repository metadata: https://docs.github.com/en/rest/repos/repos
- Rate limits: https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- Conditional requests: https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
- Releases: https://docs.github.com/en/rest/releases/releases
- GitHub Pages limits: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
- SQLite FTS5: https://www.sqlite.org/fts5.html
- BEIR: https://arxiv.org/abs/2104.08663
- osu! Ruleset API: https://github.com/ppy/osu/blob/master/osu.Game/Rulesets/Ruleset.cs
- Awesome manifesto: https://github.com/sindresorhus/awesome/blob/main/awesome.md
- Existing structured catalog precedent: https://github.com/awesome-selfhosted/awesome-selfhosted-data
