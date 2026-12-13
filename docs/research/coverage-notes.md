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
