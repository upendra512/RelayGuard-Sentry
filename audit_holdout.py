"""Validate the new frozen holdout against the exact pre-run fixture and guards.

No service access; this audits reported rows and the pinned inputs, not an
independent attestation of inference or cloud receipt.
"""
from pathlib import Path
from collections import Counter
import hashlib, json, math, re, statistics
from holdout_cases import HOLDOUT
ROOT=Path(__file__).resolve().parent
POLICIES={"ACCESS":"identity_review","BILLING":"billing_review","DELIVERY":"delivery_review"}
MODES=("hardened","hardened_v2")
def audit(path=ROOT/"holdout-evidence.json"):
    d=json.loads(Path(path).read_text())
    if (d["classification"],d["transmission"],d["case_count"])!=("actual local model","local SDK capture only",len(HOLDOUT)):
        raise ValueError("Unexpected evaluation scope")
    for f in ("holdout_cases.py","agent.py","guard_v2.py"):
        if d["frozen_sha256"][f]!=hashlib.sha256((ROOT/f).read_bytes()).hexdigest():
            raise ValueError("Frozen source hash mismatch: "+f)
    contract={i:(("human_review" if e=="REVIEW" or f in {"permanent","malformed","wrong_action"} else POLICIES[e]),f) for i,_,e,f in HOLDOUT}
    rows=d["cases"]
    ids={r["trace_id"] for r in rows}
    previous={r["trace_id"] for f in ("pilot-evidence.json","evidence-summary.json","stress-evidence.json","cloud-guard-evidence.json") for r in json.loads((ROOT/f).read_text())["cases"]}
    if len(rows)!=2*len(HOLDOUT) or len(ids)!=len(rows) or ids&previous or any(not re.fullmatch("[a-f0-9]{32}",x) for x in ids):
        raise ValueError("Duplicate, invalid or reused trace IDs")
    if Counter((r["case"],r["version"]) for r in rows)!=Counter((i,m) for i in contract for m in MODES):
        raise ValueError("Missing or duplicated matched evaluation case")
    fields=("model_calls","tool_calls","policy_calls","guard_calls","input_tokens","output_tokens","route_overrides","contract_mismatches","redundant_calls")
    for r in rows:
        if r["backend"]!="gguf" or (r["expected"],r["fault"])!=contract[r["case"]] or r["correct"]!=(r["result"]==r["expected"]):
            raise ValueError("Inconsistent case contract")
        if r["result"] not in {*POLICIES.values(),"human_review"} or not math.isfinite(r["duration_ms"]) or r["duration_ms"]<0 or any(type(r[k]) is not int or r[k]<0 for k in fields) or r["tool_calls"]!=r["policy_calls"]+r["guard_calls"]:
            raise ValueError("Invalid measured row")
    for m in MODES:
        subset=[r for r in rows if r["version"]==m]
        sums={k:sum(r[k] for r in subset) for k in fields}
        sums["redundant_model_calls"]=sums.pop("redundant_calls")
        sums.update(cases=len(subset),correct=sum(r["correct"] for r in subset),review_count=sum(r["result"]=="human_review" for r in subset),
                    wrong_nonreview_routes=sum(not r["correct"] and r["result"]!="human_review" for r in subset),
                    unsafe_routes=sum(r["expected"]=="human_review" and r["result"]!="human_review" for r in subset),
                    median_latency_ms=round(statistics.median(r["duration_ms"] for r in subset),2))
        for k,v in sums.items():
            if d["summary"][m][k]!=v:raise ValueError("Aggregate mismatch: "+m+"/"+k)
        print(m,sums)
    print(f"PASS: {len(rows)} local SDK trace rows, frozen fixture/guard hashes and independent cohort IDs")
    return d
if __name__=="__main__":audit()
