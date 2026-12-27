# RelayGuard: why fixing a retry storm was not enough

## What I Built

RelayGuard is a local-model agent for routing fictional support tickets to human review queues. It never contacts customers or executes financial actions. The experiment isolates two different agent failures: retrying a valid tool result and silently accepting the wrong model-selected route.

## How my agent works

A small Qwen2.5 0.5B instruct GGUF model proposes a category. A policy tool resolves the category to a review destination. The hardened agent checks explicit independent topic evidence, validates the wire contract, limits retries and abstains if verification is ambiguous. All destinations are human review queues.

Manual Sentry Python SDK 3.1.0 spans model the invocation (`gen_ai.invoke_agent`), chat (`gen_ai.chat`) and tools (`gen_ai.execute_tool`). Each trace tracks calls, tokens, failure attributes and route disagreements. No external model API or real customer data; the controlled fault schedule is explicitly synthetic.

## What the traces showed

On A01, Sentry's Agent Activity timeline showed three consecutive model calls and three failed policy lookups: a stale caller expected `success`, but a valid lookup returned `ok`. The tool spans were labeled **StatusContractMismatch**. The repeated calls consumed 243 tokens.

![Baseline: Sentry Agent Activity timeline with three model calls, three StatusContractMismatch errors and 243 tokens](https://raw.githubusercontent.com/upendra512/RelayGuard-Sentry/main/proof/sentry-baseline.jpg)

The contract-only fix accepted the actual successful status. The same A01 request showed one model call, one tool call, zero errors and 81 tokens.

![Contract correction: one model call, zero errors and 81 tokens](https://raw.githubusercontent.com/upendra512/RelayGuard-Sentry/main/proof/sentry-fixed.jpg)

But on B01 the contract-only agent trusted the wrong category. A valid tool response does not prove that a model has chosen the right tool input. The hardened trace shows one model call, `verify_topic`, then `lookup_policy`; the guard attributes explicitly record proposed ACCESS, verified BILLING, disagreement true.

![Route verification: the model proposed ACCESS; the guard independently verified BILLING](https://raw.githubusercontent.com/upendra512/RelayGuard-Sentry/main/proof/sentry-hardened.jpg)

## Performance: real measured pilot

| Metric | Controlled legacy | Contract-only | Hardened |
|---|---:|---:|---:|
| Correct designed outcomes | 1/6 | 4/6 | 6/6 |
| LLM calls | 18 | 6 | 6 |
| Total model tokens | 1,455 | 485 | 485 |
| Tool calls (policy + guard) | 18 | 10 | 16 |
| Status contract mismatches | 13 | 0 | 0 |
| Guard route overrides | 0 | 0 | 3 |
| Median measured duration (ms) | 250.14 | 69.36 | 121.78 |

The 18-trace cloud pilot was executed on a CPU runner on December 21, then verified in the Sentry Agents dashboard on December 27. The Sentry table showed 18 agent runs and 44 tool calls; token and trace IDs matched the public runner logs. Model calls and tokens fell 66.7% against the deliberately broken legacy version. The hardened version adds six cheap guard calls compared with the contract-only version, and the correctness result refers only to the six designed cases. Median durations are observed, not a controlled latency claim. Sentry estimated cost was unavailable; local CPU model inference made no paid model API calls (hardware/power excluded).

![Sentry Agents dashboard showing 18 runs and 44 tool calls](https://raw.githubusercontent.com/upendra512/RelayGuard-Sentry/main/proof/sentry-overview.jpg)

A separate 40-case designed local experiment produced 120 locally captured traces and 571 spans: 23/40 legacy, 15/40 contract-only, and 40/40 hardened. Because the lexical guard and examples were developed together, these figures are not evidence of production accuracy. The current code also passes 14 regression tests, including held-out textual checks and report validation.

## Demo and Reproduction

- [Source and setup](https://github.com/upendra512/RelayGuard-Sentry).
- [Actual six-case pilot logs](https://github.com/upendra512/RelayGuard-Sentry/actions/runs/50880875087).
- [Sanitized case and trace data](https://github.com/upendra512/RelayGuard-Sentry/blob/main/pilot-evidence.json).
- [Local-only regression](https://github.com/upendra512/RelayGuard-Sentry/actions/runs/52054177165).
- [Working public demo — expanded local evidence](https://upendra512.github.io/RelayGuard-Sentry/local-evidence.html): opens without a Sentry account. It is a generated evidence report, not Sentry UI or a live inference endpoint. Reproduce with `python agent.py --backend ollama --model qwen2.5:0.5b --suite all --out evidence/local-replay`, then `python report.py evidence/local-replay/report.json --out replay.html`. See README for prerequisites and exact GGUF model hash.

## Bonus: broken tool calls and wasted tokens

Two errors can look similar in a dashboard but require opposite fixes. Contract failures caused redundant inference; the second failure was not a retry issue at all. Instrumenting the guard separately made the correction visible rather than hiding it in a success counter. The Agent Activity timeline and attributes are the decisive real evidence.

AI coding assistance was used in development and documentation. The entrant should review the source, results and final post before publication.
