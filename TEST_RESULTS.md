# Verification — expanded experiment

- Python unittest: **6 passed** (controlled comparison, parent/child span relationships, guard examples, route disagreement, invalid output, extended fault and retry bounds).
- Actual Qwen2.5 0.5B GGUF CPU run: 40 designed cases × 3 variants, 120 unique traces; 571 Sentry SDK spans captured locally. `verify_evidence.py` checked one root per trace, child relationships, counts of chat/tool spans, and exact input/output-token totals.
- Model SHA256 is recorded in README. Inference was actual; the fault schedule and dataset were intentionally synthetic.
- Local dashboard generated from the real report. Published sanitized summary contains outcomes, counts and trace IDs. Raw SDK envelopes may contain machine metadata and are excluded.
- Baseline abstains across all requests; contract-only changes expose 25 wrong non-review routes. Hardened matches all 40 designed expected outcomes (not an independent benchmark; examples and guard developed together).
- Sentry logs are disabled. Production-level robustness and independent reviewer experience remain unverified.

## December 27 audit
- [Current main regression](https://github.com/upendra512/RelayGuard-Sentry/actions/runs/52054177165): **14 tests passed**. Includes guard held-out textual regression checks, experiment inputs, IDs/messages, local-model response contract, unknown routes, duplicate report variants and report creation. These are tests, not a new model accuracy benchmark.
- [Actual six-case cloud pilot](https://github.com/upendra512/RelayGuard-Sentry/actions/runs/50880875087) verified in Sentry Agents on December 27: all 18 trace IDs matched the measured logs, with 44 tool spans in aggregate. A01's live timeline showed StatusContractMismatch versus clean corrected lookup; B01's verify_topic attributes recorded ACCESS -> BILLING, disagreement true. Screenshot captures are genuine and publicly available under proof/ with entrant approval. No new cloud requests were made during this audit.
