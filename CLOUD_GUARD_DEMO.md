# Sentry: matched six-ticket cloud demonstration

**27 December 2026.** One approved free-tier CPU run compared the original routing guard and its expanded version, using a pinned Qwen2.5-0.5B-Instruct-Q4_K_M model. All six tickets are fictional and had already been examined during stress testing: five earlier failures and one positive control. This is a targeted debugging demonstration, not an unseen benchmark, accuracy estimate or statistical performance claim.

- [Successful GitHub Actions run](https://github.com/upendra512/RelayGuard-Sentry/actions/runs/52142184658)
- [Public evidence workbench (original cohorts)](https://upendra512.github.io/RelayGuard-Sentry/evidence-explorer.html)
- [Sanitized case results and dashboard observations](cloud-guard-evidence.json)

| Measured quantity | Original guard | Expanded guard |
|---|---:|---:|
| Correct route | 1/6 | 6/6 |
| Incorrect non-review route | 2 | 0 |
| Missed required human review | 2 | 0 |
| Model calls | 6 | 6 |
| Input + output tokens | 493 | 493 |
| Tool calls | 9 | 11 |
| Guard calls | 6 | 6 |
| Policy lookup calls | 3 | 5 |

Five errors are corrected for the same token budget; the expanded guard makes two additional appropriate policy lookup calls in aggregate. Duration is recorded but not used to claim a latency improvement. No paid inference API or billing was used; the absent Sentry cost metric is not treated as a measured zero.

## Sentry receipt

In Sentry Agent Monitoring, the filtered release showed 12 agent runs and 20 tool calls. All twelve full trace IDs were matched against the runner output, along with individual model/tool/token counts (12 model calls, 986 tokens). This is a reviewer-recorded observation, not a signed service export. The twelve records are separate from the original 202 evidence rows. A deliberately injected transient fault in S04 produced an expected error event; the resulting route was correct.

![Actual Sentry release dashboard](proof/sentry-cloud-v2-overview.jpg)

### Ticket S13: a refund mentioned only in negated context

The fictional ticket is “This is not about my refund; where can I find your opening hours?” Both runs use one model call and 85 tokens. The original guard treats the negated refund as a billing request and calls the policy tool; the expanded guard recognizes non-request context and sends the ticket to human review without the inappropriate policy lookup.

Before — `f831a94333774501af2a59cd4aa23c6a`:

![Actual original guard trace with billing classification](proof/sentry-cloud-v1-s13.jpg)

After — `d475fbcb2b944471bb65215dfec664a0`:

![Actual expanded guard trace with non-request classification](proof/sentry-cloud-v2-s13.jpg)

## Reproducibility

Run `python audit_cloud_guard_demo.py` to validate the sanitized report against the previously published stress cases, ensure identifiers are not reused, and check per-case and aggregate counts against the recorded dashboard observations. It does not contact Sentry, run paid APIs, or create new cloud traces. The original demonstration workflow is scoped to the isolated pilot branch and a specific script path.
