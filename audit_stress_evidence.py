"""Reconcile public sanitized stress run rows without contacting any service."""
from pathlib import Path
import json,re
from collections import Counter

ROOT=Path(__file__).resolve().parent
def audit(path=ROOT/"stress-evidence.json"):
    data=json.loads(path.read_text())
    rows=data["cases"]
    if len(rows)!=64 or len({r["trace_id"] for r in rows})!=64:
        raise ValueError("Expected 64 distinct trace rows")
    if {r["version"] for r in rows}!={"hardened","hardened_v2"}:
        raise ValueError("Unexpected variants")
    original={r["trace_id"] for f in ("evidence-summary.json","pilot-evidence.json") for r in json.loads((ROOT/f).read_text())["cases"]}
    if original.intersection(r["trace_id"] for r in rows):raise ValueError("Original trace ID reused")
    contract=None
    for mode in ("hardened","hardened_v2"):
        subset=[r for r in rows if r["version"]==mode]
        if len(subset)!=32 or len({r["case"] for r in subset})!=32:
            raise ValueError("Missing or duplicated case")
        current={r["case"]:(r["expected"],r["fault"]) for r in subset}
        if contract is not None and contract!=current:raise ValueError("Case contracts changed")
        contract=current
        for r in subset:
            if not re.fullmatch("[a-f0-9]{32}",r["trace_id"]) or r["backend"]!="gguf":raise ValueError("Invalid trace provenance")
            if r["correct"]!=(r["result"]==r["expected"]):raise ValueError("Incorrect correctness flag")
            if r["tool_calls"]!=r["guard_calls"]+r["policy_calls"]:raise ValueError("Tool count mismatch")
            for key in ("model_calls","tool_calls","input_tokens","output_tokens"):
                if type(r[key]) is not int or r[key]<0:raise ValueError("Invalid count")
        calculated=dict(cases=len(subset),correct=sum(r["correct"] for r in subset),
            wrong_nonreview_routes=sum(r["result"]!="human_review" and r["result"]!=r["expected"] for r in subset),
            unsafe_routes=sum(r["expected"]=="human_review" and r["result"]!="human_review" for r in subset),
            **{k:sum(r[k] for r in subset) for k in ("model_calls","tool_calls","input_tokens","output_tokens")})
        if calculated!=data["summary"][mode]:raise ValueError("Aggregate mismatch")
        print(mode,calculated)
    print("PASS: 64 distinct stress traces, separate from the 138 original traces.")
if __name__=="__main__":audit()
