"""Audit the selected six-ticket cloud demonstration's sanitized report.
Verifies the published data, not cloud service availability or an unseen benchmark.
A listed receipt must be separately observed in the Sentry dashboard.
"""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SELECTED={"S01","S04","S05","S09","S13","S21"}
DATA=("pilot-evidence.json","evidence-summary.json","stress-evidence.json")
MODES=("hardened","hardened_v2")

def audit(path=ROOT/"cloud-guard-evidence.json"):
    d=json.loads(Path(path).read_text());rows=d["cases"]
    if len(rows)!=12 or {r["case"] for r in rows}!=SELECTED:
        raise ValueError("Unexpected demonstration cases")
    if {r["version"] for r in rows}!=set(MODES):
        raise ValueError("Unexpected variants")
    ids={r["trace_id"] for r in rows}
    old={r["trace_id"] for f in DATA for r in json.loads((ROOT/f).read_text())["cases"]}
    if len(ids)!=12 or ids&old or any(not isinstance(i,str) or not re.fullmatch("[a-f0-9]{32}",i) for i in ids):
        raise ValueError("Invalid or reused trace IDs")
    observed=d.get("dashboard_observed_trace_ids",[])
    if len(observed)!=12 or set(observed)!=ids:
        raise ValueError("Invalid dashboard receipt")
    receipts=d["dashboard_observed"]
    if len(receipts)!=12 or {r["trace_id"] for r in receipts}!=ids:
        raise ValueError("Missing dashboard observations")
    recorded={r["trace_id"]:r for r in receipts}
    for r in rows:
        rec=recorded[r["trace_id"]]
        if (rec["model_calls"],rec["tool_calls"],rec["total_tokens"])!=(r["model_calls"],r["tool_calls"],r["input_tokens"]+r["output_tokens"]):
            raise ValueError("Dashboard observation differs from runner report")
    if d["dashboard_aggregate"]!={"agent_runs":len(rows),"model_calls":sum(r["model_calls"] for r in rows),"tool_calls":sum(r["tool_calls"] for r in rows),"total_tokens":sum(r["input_tokens"]+r["output_tokens"] for r in rows)}:
        raise ValueError("Invalid dashboard aggregate")
    expected={r["case"]:(r["expected"],r["fault"]) for r in json.loads((ROOT/"stress-evidence.json").read_text())["cases"]}
    for mode in MODES:
        subset=[r for r in rows if r["version"]==mode]
        if len(subset)!=6 or {r["case"] for r in subset}!=SELECTED:
            raise ValueError("Missing comparison pair")
        for r in subset:
            if (r["expected"],r["fault"])!=expected[r["case"]] or r["backend"]!="gguf":
                raise ValueError("Case contract or model backend changed")
            if r["correct"]!=(r["result"]==r["expected"]):
                raise ValueError("Correctness flag mismatch")
            for k in ("model_calls","tool_calls","policy_calls","guard_calls","input_tokens","output_tokens"):
                if type(r[k]) is not int or r[k]<0:raise ValueError("Invalid measured count")
            if r["tool_calls"]!=r["guard_calls"]+r["policy_calls"]:raise ValueError("Tool totals mismatch")
        sums={k:sum(r[k] for r in subset) for k in ("model_calls","tool_calls","policy_calls","guard_calls","input_tokens","output_tokens")}
        sums.update(cases=6,correct=sum(r["correct"] for r in subset),wrong_nonreview_routes=sum(r["result"]!="human_review" and not r["correct"] for r in subset),unsafe_routes=sum(r["expected"]=="human_review" and r["result"]!="human_review" for r in subset))
        for k,v in sums.items():
            if d["summary"][mode][k]!=v:raise ValueError(f"Mismatch {mode}/{k}")
        print(mode,sums)
    print(f"PASS: 12 separate trace IDs; {len(observed)} matching IDs explicitly observed in Sentry dashboard.")
    return len(observed)

if __name__=="__main__":audit()
