# Verification — expanded experiment

- Python unittest: **6 passed** (controlled comparison, parent/child span relationships, guard examples, route disagreement, invalid output, extended fault and retry bounds).
- Actual Qwen2.5 0.5B GGUF CPU run: 40 designed cases × 3 variants, 120 unique traces; 571 Sentry SDK spans captured locally. `verify_evidence.py` checked one root per trace, child relationships, counts of chat/tool spans, and exact input/output-token totals.
- Model SHA256 is recorded in README. Inference was actual; the fault schedule and dataset were intentionally synthetic.
- Local dashboard generated from the real report. Published sanitized summary contains outcomes, counts and trace IDs. Raw SDK envelopes may contain machine metadata and are excluded.
- Baseline abstains across all requests; contract-only changes expose 25 wrong non-review routes. Hardened matches all 40 designed expected outcomes (not an independent benchmark; examples and guard developed together).
- **Not verified:** Sentry cloud receipt, dashboard filters/trace screenshots, actual reviewer experience, production-level robustness. Sentry logs are disabled. Hosted account, demo recording, and final contest publication remain pending.
