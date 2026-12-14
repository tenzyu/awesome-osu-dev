# Current release status

This is an operational release candidate, not a certified census or LLM-verified
release. The current version is in [VERSION](../VERSION); measured snapshot
counts and field-level freshness are generated in [coverage.md](coverage.md).
Use the [Validate catalog](https://github.com/tenzyu/awesome-osu-dev/actions/workflows/validate.yml)
and [Registry maintenance](https://github.com/tenzyu/awesome-osu-dev/actions/workflows/maintenance.yml)
run histories for live execution evidence, not a number copied into this file.

The hosted catalog deployment and maintenance review-PR lifecycle were exercised
before and after PRs [#7](https://github.com/tenzyu/awesome-osu-dev/pull/7) and
[#8](https://github.com/tenzyu/awesome-osu-dev/pull/8). The PR #8 merge CI includes
browser checks and Pages deployment. Evidence preparation is distinct from
semantic review, and neither candidate counts nor development regression success
establish discovery recall or model quality.

Outstanding certification work:

- Semantic triage and evidence-backed admission of relevant unresolved candidates.
- Non-GitHub automated discovery and independent source-family holdout/saturation.
- Metadata freshness (95% eligible fields confirmed within seven days).
- Independent 200-intent retrieval/planner/LLM evaluation with repeated actual
  model runs, source judgments and hard-constraint/citation checks.
- UI performance gates at the specified stress scale and reference environment.

The acceptance contract is the [architecture RFC](architecture/registry-v3.md); it is the dated design and proposed gates, not an implementation inventory. Current domain contracts and operations are [schemas](../schemas), [usage](usage.md) and [triage](triage.md).
The [RC.1](research/release-validation.md) and
[RC.2](research/release-validation-rc2.md) reports are dated historical evidence,
not a live status dashboard. Do not rewrite their measurements when the
registry grows.
