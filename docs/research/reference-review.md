# Reference projects and design decisions

Review snapshot: 2026-12-13. Git file hashes below are blob SHA-1 values, not commit identifiers. No external contribution or repository publication was performed.

| Reference | Observed practice | Decision |
| --- | --- | --- |
| [sindresorhus/awesome manifesto](https://github.com/sindresorhus/awesome/blob/main/awesome.md) | Curation, concise reader value, clear scope, contents, badge, contribution and CC0 guidance. Blob `aa378616fbc5debd028668b1425a503e55bfc80d`. | Use familiar Markdown list and separate broad discovery from curation; no claim of inclusion in the upstream Awesome index. |
| [awesome-selfhosted-data](https://github.com/awesome-selfhosted/awesome-selfhosted-data/blob/master/README.md) | Structured per-project data generates list and site; maintenance workflows; [contribution policy](https://github.com/awesome-selfhosted/awesome-selfhosted-data/blob/master/CONTRIBUTING.md). Blobs `1d8cb074a53107bd9662eeea2a2baf57408cd91d`, `f226a5116db29649f9f73cf16ebfc2cf848b5a28`. | Per-record source files and generated views. No hosted site. Respect the upstream human-only contribution policy. |
| [cl8n/awesome-osu](https://github.com/cl8n/awesome-osu/blob/master/README.md) | Archived; author explicitly points to more recent directories. Blob `204b452275c3df10bbe552ff495e33ac8e4dc36c`. | Historical seed; not a viable default target for ongoing contributions. |
| [CirclePeople/osu-list](https://github.com/CirclePeople/osu-list/blob/main/README.md) | Broad community catalog with API and utility libraries, Markdown tables, contribution rules. Blob `e91edcf4c100bfe30e9efb6faef532b615b84e01`. Metadata snapshot unarchived; last push 2024-05-08. | Strongest existing overlap for developer libraries. Discuss a developer subsection or links before duplicating ordinary items; maintainer willingness unknown. |
| [osucord/resources](https://github.com/osucord/resources/blob/main/README.md) / [content](https://github.com/osucord/resources/blob/main/content.md) | Community link collection with daily health checks and PR checking; prefers maintained, accessible community-facing resources. Blobs `f9d12f1b7ff8f3836946f37f9259b0a9af09c0ba`, `fb2bfbbf2ba3fe59823792ee9aa2662cf1edae18`. | Appropriate target for polished player-facing tools. Internal symbols, archived research and detailed evidence metadata are a different editorial purpose; upstream acceptance unknown. |
| [Osuck Tools](https://tools.osuck.net/) | General community tool discovery with categories and pagination. Retrieved page snapshot stated 207 tools; not a full enumeration. | Use as a seed and cross-link, not a claim of exhaustive coverage. |
| [Awesome osu! tournaments](https://awesome-osu.subject.moe/) / [source](https://github.com/MiraiSubject/awesome-osu-tournaments/blob/master/README.md) | Specialized official support, tournament APIs and organizer tooling. Blob `dea35b96fef1e9bbc3e26eefb3fb7132f495edc0`. | Reuse existing comprehensive tournament coverage; retain only developer-relevant references here. |

## Why a separate local index?

The existing lists are real competitors and useful contributors to discovery. A specialized catalog makes it possible to keep code-level evidence, package and model relationships, historical implementations and unresolved leads without turning a player-facing directory into a research database. This is a proposed editorial distinction, not a claim of uniqueness. If maintainers of an existing list want these records and the evidence policy, contributing or merging the dataset may be preferable to publishing a competing list.

## Data shape decision

| Option | Assessment |
| --- | --- |
| Markdown only | Minimal, but multi-tag discovery, evidence state and reliable generation checks become fragile. |
| Per-entry YAML | Good contributor ergonomics, but needs a YAML parser and careful scalar coercion policy. |
| Per-entry JSON + JSON Schema | Selected. Stable typing, simple diff/merge behavior, direct AI consumption and one development dependency for schema validation. |
| SQL/graph database | Not justified by current size, would increase contributor and deployment cost. |

The canonical source is the JSON record set plus taxonomy. README, full catalog, merged JSON and coverage counts are generated. The small Python generator uses no network; the link checker is separate and optional. No dedicated search service, model or game client is built.

License decision: CC0 is a proposed license for original annotations and maintenance code, inspired by the Awesome manifesto. It does not relicense source projects, linked content, third-party contributions, or the historical evidence ledger. At review time the repository was local pending publication approval. See the [adopted license](../../LICENSE) for current terms.
