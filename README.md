# RelayGuard — Debug Your Agent with Sentry

A standalone solo entry for the DEV Sentry Agent Tracing Challenge, published December 27, 2026 (not NightGuard). The agent routes **fictional** support requests to review queues; it never contacts customers, executes financial transactions, or accesses real customer data. It exposes a controlled migration bug (a legacy success status differs from the current wire contract), fixes redundant retries, and then hardens weak local-model routing against deterministic evidence.

## Judge review — start here

[Published challenge entry](https://dev.to/upendrasingh/relayguard-why-fixing-a-retry-storm-was-not-enough-m57) · [Interactive recorded evidence](https://upendra512.github.io/RelayGuard-Sentry/local-evidence.html) · [Actual CPU pilot run](https://github.com/upendra512/RelayGuard-Sentry/actions/runs/50880875087)

The key finding: eliminating redundant retries improved resource use but exposed incorrect routing. A separate verification span identified the disagreement without hiding it behind a successful tool result.

| Review step | Evidence | What to check |
|---|---|---|
| 1. Cloud overview | [Actual Sentry dashboard](proof/sentry-overview.jpg) | 18 agent runs, 44 tool calls; six cases across three versions |
| 2. Failure and fix | [A01 legacy](proof/sentry-baseline.jpg) → [A01 corrected](proof/sentry-fixed.jpg) | 3 model calls and 243 tokens → 1 model call and 81 tokens; status-contract failures disappear |
| 3. Second failure | [B01 verification span](proof/sentry-hardened.jpg) | Proposed ACCESS, verified BILLING; the guard is visible as its own operation |
| 4. Reproduce the numbers | [Cloud pilot data](pilot-evidence.json), [local capture data](evidence-summary.json) | Run `python audit_published_evidence.py` using Python's standard library; no keys or model download |

The offline audit reconciles all 138 exported trace rows, including distinct trace IDs, comparable case contracts, token totals, model/tool counts, and correctness flags. It checks internal consistency, not a new cloud execution or independent production-level accuracy. The full 40-case experiment was captured locally; only the separate six-case pilot was sent to Sentry.

## December 27 follow-up — browse the recorded evidence and stress the guard

- [Recorded trace explorer](https://upendra512.github.io/RelayGuard-Sentry/evidence-explorer.html) ([self-contained HTML source](evidence-explorer.html)): compare the original cloud and local evidence separately, filter case outcomes, inspect individual trace IDs, and reconcile measured token usage. The viewer uses recorded evidence, not a new Sentry session.
- [New guard stress evaluation](STRESS_EVALUATION.md): on 32 additional authored fictional tickets, the original hardened guard returned 17 correct outcomes and the expanded guard returned 32. Wrong non-review routes fell from 8 to 0. Both consumed 2,601 model tokens; the expanded guard performed one additional tool lookup. This is a designed synthetic challenge set, not a blind accuracy benchmark.
- [Sanitized stress evidence](stress-evidence.json) · [Actual free CPU runner](https://github.com/upendra512/RelayGuard-Sentry/actions/runs/52138963786). 64 new unique **local** Sentry SDK traces, separate from the original 138 recorded traces; no additional cloud ingestion. Run `python audit_stress_evidence.py` to reconcile the new report without a model, account or key.

The original submitted demo and authentic cloud pilot below remain intact.

## Verified Sentry cloud pilot — December 21 run, December 27 audit

| Metric | Controlled legacy | Contract-only | Hardened |
|---|---:|---:|---:|
| Correct designed outcomes | 1/6 | 4/6 | 6/6 |
| LLM calls | 18 | 6 | 6 |
| Total model tokens | 1,455 | 485 | 485 |
| Tool calls (policy + guard) | 18 | 10 | 16 |
| Status contract mismatches | 13 | 0 | 0 |
| Guard route overrides | 0 | 0 | 3 |
| Median measured duration (ms) | 250.14 | 69.36 | 121.78 |

[Public CPU pilot workflow and trace log](https://github.com/upendra512/RelayGuard-Sentry/actions/runs/50880875087); [sanitized per-case export](pilot-evidence.json). All 18 trace IDs, LLM counts, tool counts and token totals matched the actual Sentry Agents trace table. Sentry showed 18 runs and 44 tool calls. Examples: A01 legacy `935067d9db194a348401087b75a666a5` showed 3 LLM calls, 3 failed `lookup_policy` spans labeled StatusContractMismatch, and 243 tokens; contract-only `43b0d6312ee74e5bbec5188d981dcc41` showed 1 LLM call, 0 errors, 81 tokens. B01 hardened `4884def84a9f4b1aa238541b8eaaa640` showed one LLM call, 80 tokens and both verify_topic and lookup_policy. The guard attributes recorded proposed ACCESS, verified BILLING, disagreement true. The Sentry estimated-cost chart showed no data, not zero reported cost; local CPU inference did not incur an external model API fee. Durations are observations from one runner, not causal speedup measurements. This small designed pilot is separate from the 40-case local comparison below; it is not an independent accuracy benchmark.

The four authentic Sentry screenshots are included here with the entrant's approval: [overview](proof/sentry-overview.jpg), [legacy mismatch](proof/sentry-baseline.jpg), [corrected contract](proof/sentry-fixed.jpg), [route disagreement](proof/sentry-hardened.jpg). No further cloud run is needed. The trace IDs already appear in the public workflow log.

## What is actually verified

One actual CPU inference run, 40 designed fictional cases × 3 agent variants using Qwen2.5 0.5B Instruct GGUF and Sentry Python SDK 3.1.0. The SDK emitted 120 unique traces and 571 spans to a **local transport**, cross-checked against per-case token counts and parent span IDs. A separate six-case cloud pilot is verified below; no chargeable model API. Sentry logs are disabled.

| Metric | Controlled legacy | Contract-only fix | Hardened |
|---|---:|---:|---:|
| Correct designed outcomes | 23/40 | 15/40 | 40/40 |
| Model calls | 120 | 40 | 40 |
| Input + output tokens | 9,609 | 3,203 | 3,203 |
| Policy calls | 120 | 54 | 37 |
| Guard calls | 0 | 0 | 40 |
| Status-contract mismatches | 102 | 0 | 0 |
| Wrong non-review routes | 0 | 25 | 0 |
| Human review outcomes | 40 | 7 | 23 |
| Route disagreements resolved | 0 | 0 | 28 |

The broken baseline abstains on every case, so its 23 correct outcomes are all cases expected to escalate. The intermediate fix removes the retry storm but exposes unsafe routing. The hardened variant checks independently supported topics, rejects ambiguous/instruction-like input, validates the policy action and bounds retries. It reduced model calls and tokens by 66.7% relative to the deliberately broken baseline. It introduces additional guard calls; this is a tradeoff, not a claim that every operation became cheaper.

These are designed examples, not an independent test of real-world accuracy or proof of production robustness; the lexical guard and examples were developed together. A human reviews every destination. No latency causality claim (warm-up/cache effects). No external model API cost; hardware and power excluded.

- [Sanitized per-case evidence](evidence-summary.json) — trace IDs, measured tokens and outcomes; no raw SDK runtime metadata.
- [Public evidence demo](https://upendra512.github.io/RelayGuard-Sentry/local-evidence.html) — verified working on GitHub Pages, opens without sign-in; not a Sentry dashboard. [Offline HTML](local-evidence.html).
- [Testing details](TEST_RESULTS.md).

## Free setup on Windows (PowerShell)
Install Python 3.12 and Ollama if they aren't already present. Free local model inference; no cloud model APIs.
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest -v
ollama pull qwen2.5:0.5b
# Start Ollama in its normal local desktop app or another terminal.
python agent.py --backend ollama --model qwen2.5:0.5b --suite all --out evidence/local-replay
```
Open generated evidence using:
```powershell
python report.py evidence/local-replay/report.json --out replay.html
```
The model endpoint is fixed at loopback with HTTP proxy disabled. Model outputs are validated. Fixture test mode is deliberately blocked from live Sentry uploads.

For the exact model file used in the initial actual run (a reproducible alternative to Ollama):
- [Model download](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf)
- SHA-256: `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`
- Install the optional llama-cpp-python CPU package, preferably from a compatible wheel.
- `python agent.py --backend gguf --gguf PATH_TO_MODEL --model Qwen2.5-0.5B-Instruct-Q4_K_M --suite all --out evidence/replay`
- The model file is not bundled. No API account is needed for local inference.

## Optional independent replay — genuine Sentry dashboard evidence

1. For a new independent reproduction, create a free Sentry Developer account/project (Python) at https://sentry.io/. Stay on the free plan and decline paid upgrades.
2. Set your project's DSN locally, never publish keys or account-specific data:
   ```powershell
   $env:SENTRY_DSN = "YOUR_PROJECT_DSN"
   python agent.py --backend ollama --model qwen2.5:0.5b --live --suite pilot --out evidence/sentry-live
   ```
   Or use the GGUF model instead, with `--live`. The pilot runs six cases in all three variants, alternating order. The full suite has 40 cases; only run it live if the free quota is sufficient. A warm-up call is outside the measured comparison. Use the same model and settings across variants. Do not claim uploaded traces until actually seen.
   On the public repository, an optional manual-only **Sentry live pilot** workflow runs the same six cases on a standard CPU runner. Only configure `SENTRY_DSN` as an encrypted repository Actions secret in a project you control, review the workflow and quota, and dispatch once. The runner summary supplies trace IDs and measured results; it does not establish cloud receipt.
3. In Sentry Explore > Agents, filter environment `contest-synthetic` and agent RelayGuard. Open trace IDs printed in the report. Verify model + tool spans and token counts. Capture a baseline contract-mismatch trace, its fixed counterpart, and a hardened trace showing `verify_topic` and disagreement attributes. Use the conversation view if available.
4. Use the measured pilot results above, attach the reviewed genuine screenshots and use the [draft DEV post](DEV_DRAFT.md). A local demo can be replayed without cloud access. Free plan allows Agent Tracing for one user; cap run volume and do not activate paid billing.
5. The challenge entry was already published on December 27. See [submission handoff](SUBMISSION_CHECKLIST.md) for the final verification links; there is no need to create another entry.

## Safety and reproducibility
The challenge's core is debugging, not pretending a historical failure. The baseline intentionally reproduces a known class of wire-contract mismatch as a controlled experiment. A second problem (model misrouting) was observed with real inference and addressed on this suite by an explicit lexical guard. A human reviews every destination; ambiguous text fails closed. No real data is present. The raw locally captured envelopes include SDK runtime metadata; do not upload them to a public repository without reviewing them. `evidence/` is gitignored; share sanitized reports and genuine dashboard captures instead. Verify local results with `python verify_evidence.py evidence/v2-expanded` when raw envelopes are available locally; for new runs supply their output directory.

References:
- https://dev.to/challenges/sentry-2026-12-02
- https://docs.sentry.io/platforms/python/agent-tracing/manual-instrumentation/
- https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF

Original project developed with AI coding assistance; disclose this when submitting. Review and verify every claim and ensure it represents your own entry.
