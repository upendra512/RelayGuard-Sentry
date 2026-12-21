"""Cross-check captured SDK spans vs real local model reports."""
from pathlib import Path
import json, sys

for directory in map(Path,sys.argv[1:] or ["evidence/v2-expanded"]):
    report=json.loads((directory/"report.json").read_text())
    assert report["classification"]=="actual local model"
    assert report["transmission"]=="local SDK capture only"
    spans=[s for l in (directory/"sdk-envelopes.jsonl").read_text().splitlines() for s in json.loads(l)["payload"].get("items",[])]
    assert len(report["cases"]) == report["case_count"] * 3
    assert len({c["trace_id"] for c in report["cases"]}) == len(report["cases"])
    for case in report["cases"]:
        trace=[s for s in spans if s["trace_id"]==case["trace_id"]]
        root=[s for s in trace if s["name"]=="invoke_agent RelayGuard"]
        assert len(root)==1,(case["case"],case["version"])
        chat=[s for s in trace if s["name"].startswith("chat ")]
        tools=[s for s in trace if s["name"].startswith("execute_tool ")]
        assert len(chat)==case["model_calls"],case
        assert len(tools)==case["tool_calls"],case
        assert all(s["parent_span_id"]==root[0]["span_id"] for s in chat+tools)
        assert sum(s["attributes"]["gen_ai.usage.input_tokens"]["value"] for s in chat)==case["input_tokens"]
        assert sum(s["attributes"]["gen_ai.usage.output_tokens"]["value"] for s in chat)==case["output_tokens"]
    print(f"{directory}: verified {len(report['cases'])} actual inference traces, {len(spans)} SDK spans and exact token aggregates.")
