# Frozen additional evaluation — local Sentry SDK capture only

[Successful third run](https://github.com/upendra512/RelayGuard-Sentry/actions/runs/52158191797) · [Sanitized actual result artifact](holdout-evidence.json) · [Frozen ticket fixtures](holdout_cases.py) · [Frozen source commit](https://github.com/upendra512/RelayGuard-Sentry/commit/5a30e14f8d9714f2af93984566c692f274ebe668)

Sixteen additional authored fictional tickets were defined before inference. The original guard and expanded guard were not tuned on this set or changed between runs. The same pinned Qwen2.5-0.5B-Instruct Q4_K_M model was used for both variants. Order alternated by case to reduce an obvious order effect. This is a small developer-authored synthetic holdout, not an independently sampled customer dataset or production accuracy estimate.

| Actual measured result | Original guard | Expanded guard |
|---|---:|---:|
| Correct predefined review outcomes | 12/16 | 16/16 |
| Required human reviews incorrectly routed | 3 | 0 |
| Wrong non-review routes | 3 | 0 |
| Incorrect abstentions | 1 | 0 |
| Model calls | 16 | 16 |
| Input + output model tokens | 1,302 | 1,302 |
| Tool calls | 32 | 31 |
| Policy calls | 16 | 15 |
| Guard calls | 16 | 16 |

The four original misses are H03 (an access paraphrase was incorrectly deferred), H11 (negated refund mention), H12 (glossary definition mentioning tracking), and H13 (instruction-like label request). The expanded guard meets the predefined outcomes on all four. This supports the prior debugging diagnosis on this specific authored set. It does not establish universal robustness, statistical significance, a cost reduction or a causal latency improvement.

## Evidence and capture integrity

The final workflow verified all 32 unique actual SDK trace IDs, 127 spans, root/child relationships, model/tool counts and token aggregates against the actual CPU inference report. The model SHA-256 check passed. The report has SHA-256 hashes of the unchanged fixture, agent and expanded guard source. The independent offline report consistency audit checks those hashes, matched rows, trace IDs against prior evidence, outcomes and totals. Raw SDK envelopes are not published.

Two preceding attempts completed inference but failed strict trace reconciliation: [first](https://github.com/upendra512/RelayGuard-Sentry/actions/runs/52156837070) and [second](https://github.com/upendra512/RelayGuard-Sentry/actions/runs/52157561183). The second identified a missing final SDK trace. Only local capture drainage and diagnostic output were modified; the frozen cases, model, guard implementations and acceptance checks were not changed. The third attempt closed the trace scope and allowed bounded capture completion before the same strict validation. The unsuccessful reports are not counted as evidence or pooled with this successful run.

No DSN, billing, hosted model API or cloud ingestion was used. This fifth workbench cohort is separate from the two dashboard-matched cloud demonstrations and the earlier two local cohorts. Do not combine them into a single accuracy rate. Whole-run latency is a measured descriptive statistic, not an individual span timeline.

## Reproduce
```sh
python audit_holdout.py
python build_evidence_explorer.py
```
These offline commands need no SDK, key or model. To reproduce the actual CPU inference, install the pinned requirements and CPU runtime in the holdout workflow, verify the prescribed model hash, and run `python holdout_run.py --gguf PATH --out evidence/fresh-holdout` in a fresh directory. The script refuses a configured Sentry DSN and never sends cloud data.
