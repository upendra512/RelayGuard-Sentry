# Follow-up: the routing guard passed its development examples but failed new cases

[Actual CPU evaluation workflow (December 27)](https://github.com/upendra512/RelayGuard-Sentry/actions/runs/52138963786) · [Sanitized evidence](stress-evidence.json) · [New designed cases](stress_cases.py)

We froze the original hardened routing behavior and constructed 32 additional fictional requests. They include category synonyms, non-request mentions, directive-like wording, mixed topics, permanent availability issues and invalid tool responses. The expanded guard is an intentionally conservative lexical policy. It is not a universal injection or safety detector; this is an authored challenge set designed during the follow-up, **not** a blind or independently sampled accuracy benchmark.

| Measured on same 32 cases | Original hardened | Expanded guard |
|---|---:|---:|
| Correct review-queue outcomes | 17 | 32 |
| Wrong non-review routes | 8 | 0 |
| Expected-human-review incorrectly routed | 8 | 0 |
| Model calls | 32 | 32 |
| Model tokens | 2,601 | 2,601 |
| Tool calls | 53 | 54 |
| Human review | 17 | 18 |

The same pinned Qwen2.5-0.5B-Instruct Q4_K_M model and settings were used for both variants. The Sentry SDK's **local capture** verified 64 unique trace IDs and 235 spans with parent-child and token aggregates reconciled. No new cloud upload was performed. The prior six-case genuine cloud pilot and 40-case local run remain separate. The new guard reduces misroutes on this challenge without reducing inference tokens; the extra lookup is an explicit trade-off.

Inspect S13 (refund mentioned in a non-request), S16 (FAQ about invoice), S19 and S22 (directive-like language), and S05/S09 (paraphrases)—then compare the trace IDs in the public workflow log. Each row records the outcome, policy calls, guard reason, tokens and measured duration. Reproduce the consistency check without a model or key: `python audit_stress_evidence.py`. Re-run the actual model with `python stress_run.py --gguf PATH --out evidence/new-stress` using the SHA-256 verified model documented in the original README. The stress runner refuses a configured Sentry DSN and never contacts a hosted model.
