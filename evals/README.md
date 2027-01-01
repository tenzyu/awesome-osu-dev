# Retrieval and model QA

`node evals/retrieval.mjs /tmp/retrieval.json` scores known-positive retrieval and negative controls with raw lexical queries and authored plans. The development/challenge cases in `cases.json` have source receipts but are not blind, independent, or exhaustive. The query engine was developed with access to these questions; results are not estimates of generalization.

`run_llm.py` accepts an explicitly configured local executable, e.g. `python my_adapter.py`, that reads a JSON request from stdin and writes a JSON response to stdout. No shell is used, no provider or credential is embedded. The adapter must implement `stage: plan` (return query plan) and `stage: answer` (return the supplied structured response contract). Choose an authorized model and log the exact identifier, effort, snapshot and run conditions:

```sh
python evals/run_llm.py --adapter 'python my_adapter.py' --model 'exact-model-version' --effort medium --repeats 3 --out eval-results.json
```

By default the runner evaluates all six [conditions](run_llm.py).
For one trial, append `--condition query-engine --limit 1 --repeats 1`.
The adapter receives one planning request and, if the plan succeeds, one
answer request. Use `--score-file` to check the snapshot and rescore saved
trials offline. Review traces, citations, scope, unresolved references and
absence claims. Independent reviewers must check free-form answers for
relevance and source support.

## Formal evaluation

The [architecture RFC](../docs/architecture/registry-v3.md) requires an
independently authored and adjudicated holdout with at least 200 distinct
intents, sufficient samples per slice and source judgments independent of
catalog wording. Run each condition at least three times with actual models.
Apply the RFC gates for coverage, retrieval, citation, unsupported claims and
absence. Freeze the holdout before tuning, group paraphrases by intent, record denominators, uncertainty and failures, and report provider/rate/budget errors separately. No formal model certification is issued by this development suite.
