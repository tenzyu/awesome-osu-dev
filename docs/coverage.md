# Coverage and evidence report

Research snapshot: **2026-12-14**. This is a bounded discovery pass, not a census or a proof of novelty. Counts are computed from retained records. A component, paper or package is a record, not necessarily a distinct project.

| Metric | Count |
| --- | ---: |
| Catalog records | 378 |
| Selected for README | 178 |
| Catalog only | 200 |
| Distinct repository names (including leads) | 319 |
| Component records | 13 |
| Records with repository metadata | 332 |
| Records with directory-origin evidence | 109 |
| Records without an attached seed ID (not proof of global novelty) | 309 |
| Original seed evidence records retained | 92 |
| Seed IDs linked to catalog records | 73 |
| Seed IDs retained as contextual evidence only | 19 |

## Verification levels

| Level | Count |
| --- | ---: |
| discovered | 62 |
| documented | 297 |
| source-verified | 19 |
| execution-verified | 0 |

## Category coverage

| Category | Records | Selected | Discovered | Documented | Source verified | Execution verified |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Official Projects | 8 | 7 | 0 | 8 | 0 | 0 |
| Game Engines and Alternative Clients | 6 | 4 | 0 | 6 | 0 | 0 |
| Custom Rulesets | 18 | 7 | 1 | 17 | 0 | 0 |
| Parsers and Serialization | 35 | 12 | 3 | 23 | 9 | 0 |
| Difficulty and Performance | 25 | 14 | 5 | 20 | 0 | 0 |
| Replay Analysis and Simulation | 31 | 13 | 1 | 27 | 3 | 0 |
| Pattern Recognition and Retrieval | 14 | 8 | 3 | 10 | 1 | 0 |
| Machine Learning and Foundation Models | 9 | 5 | 3 | 5 | 1 | 0 |
| Generative Modeling | 7 | 6 | 0 | 7 | 0 | 0 |
| Player Modeling and Coaching | 12 | 7 | 2 | 10 | 0 | 0 |
| Practice Tools | 10 | 4 | 3 | 7 | 0 | 0 |
| Motor Learning and Experimental Methods | 3 | 3 | 0 | 3 | 0 | 0 |
| Mapping and Editing | 32 | 12 | 2 | 29 | 1 | 0 |
| Timing and Audio | 8 | 3 | 2 | 6 | 0 | 0 |
| Skinning and Rendering | 13 | 5 | 1 | 12 | 0 | 0 |
| Input Devices and Drivers | 12 | 2 | 9 | 3 | 0 | 0 |
| Latency and Performance | 8 | 7 | 0 | 7 | 1 | 0 |
| Testing and Verification | 8 | 6 | 0 | 7 | 1 | 0 |
| Storage and Library Management | 28 | 10 | 3 | 25 | 0 | 0 |
| Datasets and Research Artifacts | 7 | 2 | 0 | 7 | 0 | 0 |
| Networking and Multiplayer | 7 | 5 | 0 | 7 | 0 | 0 |
| Tournament Tools | 17 | 6 | 9 | 8 | 0 | 0 |
| Streaming and Video Production | 20 | 10 | 6 | 14 | 0 | 0 |
| Developer Libraries and SDKs | 26 | 14 | 3 | 21 | 2 | 0 |
| Papers and Research | 14 | 6 | 6 | 8 | 0 | 0 |

## Retained record origin coverage by category

These counts measure the incremental contents of this index relative to the attached seed, not search recall or discovery saturation. Directory and seed origins can overlap.

| Category | Has seed origin | No seed origin | Has directory origin | Verified with no seed origin |
| --- | ---: | ---: | ---: | ---: |
| Official Projects | 3 | 5 | 6 | 5 |
| Game Engines and Alternative Clients | 3 | 3 | 1 | 3 |
| Custom Rulesets | 0 | 18 | 0 | 17 |
| Parsers and Serialization | 1 | 34 | 5 | 31 |
| Difficulty and Performance | 1 | 24 | 11 | 19 |
| Replay Analysis and Simulation | 4 | 27 | 8 | 26 |
| Pattern Recognition and Retrieval | 6 | 8 | 6 | 6 |
| Machine Learning and Foundation Models | 3 | 6 | 0 | 3 |
| Generative Modeling | 2 | 5 | 1 | 5 |
| Player Modeling and Coaching | 8 | 4 | 1 | 2 |
| Practice Tools | 2 | 8 | 4 | 5 |
| Motor Learning and Experimental Methods | 3 | 0 | 0 | 0 |
| Mapping and Editing | 3 | 29 | 8 | 27 |
| Timing and Audio | 4 | 4 | 1 | 4 |
| Skinning and Rendering | 0 | 13 | 5 | 12 |
| Input Devices and Drivers | 1 | 11 | 1 | 3 |
| Latency and Performance | 7 | 1 | 2 | 1 |
| Testing and Verification | 6 | 2 | 4 | 2 |
| Storage and Library Management | 3 | 25 | 4 | 24 |
| Datasets and Research Artifacts | 1 | 6 | 0 | 6 |
| Networking and Multiplayer | 0 | 7 | 4 | 7 |
| Tournament Tools | 2 | 15 | 11 | 8 |
| Streaming and Video Production | 0 | 20 | 10 | 14 |
| Developer Libraries and SDKs | 0 | 26 | 15 | 23 |
| Papers and Research | 6 | 8 | 1 | 7 |

## Directory overlap and marginal discovery yield

Repository URL tokens extracted from four complete retrieved list files, normalized to lowercase owner/name. These counts include aliases and non-project links; they are not counts of recommended projects. The order is fixed for reproducibility, not a live chronological crawl.

| Source | Unique repo links | Added beyond earlier lists |
| --- | ---: | ---: |
| cl8n | 29 | 29 |
| circlepeople | 52 | 37 |
| osucord | 29 | 16 |
| tournaments | 18 | 16 |
| Union | 98 | — |

A nonzero marginal yield is a reason to keep searching. Web-only directory links, repository aliases, and component-level coverage require separate treatment. The original sets are in [reference-links.json](research/reference-links.json).

## Evidence and remaining gaps

### What the verification labels actually establish

- **Discovered:** a directory, dependency reference or earlier ledger identifies a lead; primary feature claims are not independently confirmed.
- **Documented:** retrieved project-authored documentation, package description or paper abstract supports the stated capability. A package listing does not verify its API behavior. Some web views are cached; retrieval date is not publication date or a live service-health test.
- **Source verified:** retrieved implementation file, locator and Git blob SHA support the specific claim. This does not establish runtime equivalence.
- **Execution verified:** an independently reproduced run supports the claim; no external product was assigned this label in this snapshot.

The code-license field is either metadata/documentation evidence or `unknown`; `not-archived` is the GitHub archive flag, not an active-maintenance judgment. Code, model, data and asset licenses are separate. Do not download corpora or assume that a repository license grants rights to scores, beatmaps, audio, game resources, or model weights. A Git blob SHA identifies retrieved file content; it is not a commit SHA or a pinned checkout. The links to branch files can change.

### Search methods and scope

- Seed reconciliation: retained the previous 92-source opportunity ledger, extracted resource references and revalidated the primary descriptions where obtainable. Issues, conceptual research and earlier hypotheses remain contextual rather than becoming asserted products.
- Four complete GitHub list files: extracted repository links, deduplicated exact owner/name tokens and retained in-scope unverified leads. General web directories were inspected through returned page snapshots, not fully crawled.
- GitHub connector: independent batches of repository README, selected metadata, implementation files and internal documentation; followed maintainer, dependency, citation, fork/alternative and parent-component relationships where supported.
- Packages: crates/docs.rs, PyPI, NuGet and npm as discovery routes; selected package pages read directly. No registry-wide pagination.
- Papers: MIREX/ISMIR bibliography, repository-linked papers, institutional abstracts and Hugging Face cards. No full-text systematic literature review or dataset download.
- Forum and Reddit: project author posts and prior evidence, including abraker's development threads and local-profiles' README-linked Reddit announcement. Not a representative survey or complete thread crawl.
- Cross-language: selected Japanese and Chinese resources. No systematic Korean/Chinese/Japanese/Russian search saturation established.

### Unresolved coverage and retrieval failures

Osuck's retrieved directory snapshot indicated 207 tools; its entire pagination and every outbound link were not enumerated. All records in the index are individually distinguished from directory-only leads. Four retrieved list files are retained as link sets, not copied prose. Additional GitHub repositories, non-GitHub code hosts, rulesets, device firmware, other modes, mapping/audio and historical projects remain discoverable. No source claims that there are no competing implementations.

BoBERT, CM3P and osuBERT weight cards could not be retrieved; rights and actual files are unknown. Some GitHub README requests failed (e.g. ossapi, aiosu, slider; package documents were used where available; Companella and TaikoNation remain leads or non-curated references). Rekosu and o!rdr primary pages yielded no usable documentation. Historical source URLs have not all been rechecked. Maintainer and fork relations are bounded to observed evidence, not an exhaustive graph.

**Saturation: NOT ESTABLISHED.** Directory overlap gives exact marginal yields for the four files, and the category table reports retained evidence depth. The wider exploratory searches were not captured as complete result sets or repeated in independent rounds per domain, so a domain-level marginal discovery rate cannot be estimated honestly. Next rounds should record query, source, cursor, raw result count, normalized identities, first-seen round, retained IDs, errors and exclusions; calculate new verified capabilities / unique inspected candidates by category before deciding to stop. Do not use a target number of entries as a stopping condition.

### Rules and scope

Study past plays, use offline alternative clients, synthetic fixtures and non-competitive measurement. Broadcast and tournament tools are listed for permitted roles only. No automatic input manipulation or live competitive assistance is recommended. See the [official rules](https://osu.ppy.sh/wiki/en/Rules) and [API documentation](https://osu.ppy.sh/docs/); check the applicable current terms before collecting or processing data. No game API harvesting or model/dataset download was performed in this research pass.

### Maintenance and contribution

See the [reference review](research/reference-review.md), [discovery log](research/discovery-log.json), [original seed](research/seed-ledger.json) and [contribution guide](../CONTRIBUTING.md). The Awesome README is a technical reading list; it intentionally excludes directory-only leads and rights-uncertain standalone weights or datasets. It may include historically relevant methods marked as such. Do not treat `unknown` as permissive or assume products are current. The scheduled link checker is a health signal only; a 200 response does not prove relevance or correctness.

### Round v2 update (2026-12-13)

The v1 notes above are retained as history; the generated tables reflect the current records. Round v2 rechecked 33 previously discovered records and added 59 net records. It preserved full returned repository-name sets for eight bounded GitHub queries, checked selected README and source files, resolved an explicit fork and a crate/repository identity, and consulted cached author posts and registry pages. The 8 queries were neither a complete enumeration nor a repeat-until-saturation experiment. Results are audited against the original baseline in `round-v2.json`.

The new source-verified Rust replay entries establish public exported symbols; replay decoding behavior was not independently executed. Model cards remain inaccessible. The previous Osuck snapshot reported 207 tools, while a newer search result showed 233; neither count establishes complete directory coverage. Forum discovery returned relevant projects even when a GitHub query returned no candidates. Code-host failures and inaccessible pages remain in the round log. No external repository was modified, no corpus downloaded, and no external app installed. Mixed live/competitive functionality, blocked rulesets and discontinued plug-ins remain catalog-only, not recommended for use. Custom rulesets are references for isolated offline experimentation only.

## Round v2: bounded capability-query audit

Baseline: 205 records. Added 59 records; promoted 33 existing discovered records. No baseline ID was removed.

48 returned repository occurrences, 47 distinct owner/name tokens, 47 not represented by repository token in the baseline. 26 distinct query-result records are documented or source-verified at the end of this pass. This is a bounded top-k return, not a measure of search recall. A newly linked token may be an existing package or fork, not a new product.

| Search domain | Queries | Returned occurrences | Unique repo tokens | First-seen tokens in pass | Verified distinct records |
| --- | ---: | ---: | ---: | ---: | ---: |
| Parsers and Serialization | 2 | 13 | 12 | 12 | 7 |
| Custom Rulesets | 1 | 15 | 15 | 15 | 14 |
| Input Devices and Drivers | 1 | 8 | 8 | 8 | 0 |
| Tournament Tools | 1 | 2 | 2 | 2 | 0 |
| Mapping and Editing | 1 | 2 | 2 | 2 | 1 |
| Streaming and Video Production | 1 | 8 | 8 | 8 | 4 |
| Practice Tools | 1 | 0 | 0 | 0 | 0 |

Zero-result searches are not evidence of nonexistence. For example the tapping-trainer query returned zero, but a subsequent author forum post identified Strain. Forks and package/repository identity merges are recorded separately.

Full returned lists, baseline identities, retrieval failures and reconciled IDs: [round-v2.json](research/round-v2.json). The baseline ZIP digest is recorded there. Domain-wide saturation remains unestablished.


## Registry operational coverage

Snapshot ID: `c80a12aac18798c2e08c084089c3d90688e27392ae8271a8f3906204601beab8`

Resolved repository identities: 317/319. Confirmed zero-star repositories: 108. Scoped assertions: 179 across 127 resources.

| Repository metadata field | Known | Denominator |
| --- | ---: | ---: |
| stars | 317 | 319 |
| forks | 317 | 319 |
| created_at | 317 | 319 |
| pushed_at | 317 | 319 |
| archived | 317 | 319 |
| language | 303 | 319 |
| default_branch | 317 | 319 |
| detected_license | 213 | 319 |
| latest_release | 146 | 319 |
| default_branch_head | 317 | 319 |
| default_branch_commit_at | 317 | 319 |

Freshness evaluated at the stored snapshot cutoff `2026-12-30T10:58:02Z` (not a live service). Failed attempts do not erase observations. Browser/CLI show individual field age relative to the current date.

| Field | Fresh | Stale | Unknown |
| --- | ---: | ---: | ---: |
| stars | 99 | 218 | 2 |
| forks | 99 | 218 | 2 |
| created_at | 99 | 218 | 2 |
| pushed_at | 99 | 218 | 2 |
| archived | 99 | 218 | 2 |
| language | 97 | 206 | 16 |
| default_branch | 99 | 218 | 2 |
| detected_license | 70 | 143 | 106 |
| latest_release | 54 | 92 | 173 |
| default_branch_head | 99 | 218 | 2 |
| default_branch_commit_at | 99 | 218 | 2 |

Candidate decision states: `{"accepted": 238, "rejected": 27, "unresolved": 8649}`. These are bounded discovery receipts, not a global recall estimate. Compatibility is assertion-level; legacy client hints are not positive assertions.

Pending candidate evidence preparation: {"prepared": 328, "unattempted": 8290, "unresolved": 31}. Prepared means a commit-pinned public README was retrieved and verified, not that the candidate is relevant or admitted. See [triage](triage.md).
Prepared candidates with recorded semantic review blockers: 89.
Pending fork comparisons at captured child/parent revisions: {"different-tree": 22, "same-tree": 2}. Equal tracked trees are not a decision; different trees are not a functional difference claim.
