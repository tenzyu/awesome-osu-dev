# Retrieval and model QA

`node evals/retrieval.mjs /tmp/retrieval.json` scores known-positive retrieval and negative controls with raw lexical queries and authored plans. The development/challenge cases in `cases.json` have source receipts but are not blind, independent, or exhaustive. The query engine was developed with access to these questions; results are not estimates of generalization.

`run_llm.py` accepts an explicitly configured local executable, e.g. `python my_adapter.py`, that reads a JSON request from stdin and writes a JSON response to stdout. No shell is used, no provider or credential is embedded. The adapter must implement `stage: plan` (return query plan) and `stage: answer` (return the supplied structured response contract). Choose an authorized model and log the exact identifier, effort, snapshot and run conditions:

```sh
python evals/run_llm.py --adapter 'python my_adapter.py' --model 'exact-model-version' --effort medium --repeats 3 --out eval-results.json
```

The default conditions are no-index, README, full JSON, query engine, expert plan, and gold context. For saved interactive answers, `--score-file` checks the snapshot and recomputes structured scores without making model calls. Review the output trace, citations, exact scope, unresolved references and negative claims. The scorer does not prove semantic entailment or relevance of free-form answers; independent reviewers must assess those. No fake model adapter is included as evaluation evidence.

The formal RFC gate remains unchanged: independently authored and adjudicated holdout with at least 200 distinct intents, sufficient per-slice samples, source judgments independent of catalog wording, at least three actual model runs per condition, and the coverage, retrieval, citation, unsupported-claim and absence gates in `docs/architecture/registry-v3.md`. Freeze the holdout before tuning, group paraphrases by intent, record denominators, uncertainty and failures, and report provider/rate/budget errors separately. No formal model certification is issued by this development suite.
