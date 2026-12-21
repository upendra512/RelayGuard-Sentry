# When one status string made our agent repeat successful tool calls

**Draft only — do not publish before real Sentry dashboard verification.**

**What I built:** RelayGuard, a small support-ticket routing agent that proposes a review queue via a local LLM, looks up the corresponding synthetic policy, and fails closed when verification cannot complete. No real customers or financial actions.

**Debugging story:** I designed a controlled reproduction of a migration bug: the current policy lookup returns `ok` but a stale caller checks for `success`. The agent re-plans and calls the same tool unnecessarily, ultimately sending valid tickets to human review. Actual local inference also revealed that a tiny model can confidently misclassify familiar-looking text.

**Sentry integration:** Manual `gen_ai.invoke_agent`, `gen_ai.chat`, and `gen_ai.execute_tool` spans capture token counts, tool outcomes and trace IDs. A route verifier records proposed and independently supported categories, failing closed when ambiguous. The first experiment captured real SDK envelopes locally.

**Measured local run**

| Metric | Legacy | Contract fix | Route guard |
|---|---:|---:|---:|
| Correct designed outcomes | 23/40 | 15/40 | 40/40 |
| Model calls | 120 | 40 | 40 |
| Total model tokens | 9,609 | 3,203 | 3,203 |
| Status mismatches | 102 | 0 | 0 |
| Policy calls | 120 | 54 | 37 |
| Guard calls | 0 | 0 | 40 |
| Wrong non-review routes | 0 | 25 | 0 |

The baseline intentionally abstains on all cases because of the mismatch. Repairing the contract reduces inference but exposes model misrouting. Hardened routing restores correct outcomes on these designed cases, not on an independent production sample. The benchmark used actual local inference and captured 120 traces/571 SDK spans locally. An earlier pilot had a guard/tool counter defect; the expanded run corrects policy attempt accounting, and regression tests cover transient, permanent and invalid response cases. No external model API cost; hardware/power excluded.

**REQUIRED before posting:** Replace this section with authentic Sentry dashboard screenshots and trace IDs from the actual live run; recompute the metrics using its report. Include model/tool spans and token usage, one mismatch trace, a fixed trace, and a verified-route trace. Include Conversations if visible. Add a real demo video or working link, source/setup instructions, and any test credentials needed. Disclose AI coding assistance. Do not use the local evidence HTML as a Sentry dashboard screenshot.

**Demo plan:** 15s problem and safe review boundary; 30s legacy trace and repeated tool calls; 30s contract fix; 30s guard disagreement; 20s final measured comparison and limitations.
