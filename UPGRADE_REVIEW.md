# RelayGuard — submission update for entrant review

This is a review-only companion to the original published DEV entry. It does not replace that article or authorize editing it.

## Proposed update

The original retry-contract fix addressed unnecessary model calls. Our subsequent evaluation asks whether successful tool responses actually imply correct decisions. The original guard was compared against an expanded, conservative context guard with the same local model and explicit synthetic case contracts.

The new evidence workbench makes that investigation reproducible: choose recorded cohort, search a ticket, compare expected and actual routes, inspect measured total duration and tool/model call counts, view the recorded decision rationale, and export the selected sanitized records. The S13 view contains the actual redacted Sentry trace screenshots, not a reconstructed waterfall.

- 32 designed stress cases: 17/32 → 32/32 correct outcomes; 8 → 0 wrong non-review routes; 2,601 model tokens in each variant. Captured locally through the actual Sentry SDK.
- Six previously examined tickets: 1/6 → 6/6 correct outcomes; 2 → 0 incorrect non-review routes; 493 model tokens in each variant. All 12 genuine trace IDs were matched to Sentry. Five earlier failures and one positive control were intentionally selected, so this is a demonstration, not an independent benchmark.
- 16 frozen additional authored cases: 12/16 → 16/16 correct, 3 → 0 required human reviews incorrectly routed, 1,302 model tokens per variant. Actual local SDK capture verified 32 trace IDs and 127 spans. Two failed capture attempts are documented, and cases and guards remained unchanged. [Methodology](HOLDOUT_EVALUATION.md).
- The screenshots, original retry-fix cohort, 40-case local cohort and the expanded guard cohorts remain distinct. No production accuracy, cloud receipt for local runs, per-span durations for archived data or estimated dollar savings are claimed.

## Review links
- [Updated workbench source and offline build](https://github.com/upendra512/RelayGuard-Sentry/tree/contest-visual-workbench)
- [Genuine cloud demonstration methodology](CLOUD_GUARD_DEMO.md)
- [Stress evaluation](STRESS_EVALUATION.md)
- [Verified browser UI and captioned evidence walkthrough](https://github.com/upendra512/RelayGuard-Sentry/actions/runs/52157893356)

## Release gate
Confirm the exact contest deadline and rules, approve this review branch only after checks complete, and inspect the text and links before editing the existing DEV entry. Do not duplicate the entry, invent community feedback, omit required disclosures or upload any more data to Sentry.
