"""Run the same fresh synthetic tickets through frozen and expanded guards.

Actual CPU model calls and SDK capture only; never accepts a Sentry key or live
flag. Existing published metrics are not overwritten. No raw envelopes published.
"""
import argparse, json, os, time
from dataclasses import asdict
from pathlib import Path
from collections import defaultdict
import sentry_sdk
from agent import Model, run_case, setup_tracing, summarize
from stress_cases import STRESS

def run(gguf, out):
    if os.getenv("SENTRY_DSN"):
        raise RuntimeError("Unset SENTRY_DSN; stress evaluation is strictly local-only")
    out=Path(out);out.mkdir(parents=True, exist_ok=True)
    envelope=out/"sdk-envelopes.jsonl"
    if envelope.exists() or (out/"report.json").exists():
        raise RuntimeError("Use a fresh evidence directory")
    setup_tracing(envelope,False,"relayguard@stress-v2")
    model=Model("gguf","Qwen2.5-0.5B-Instruct-Q4_K_M",gguf)
    model.classify("My password reset fails.","ACCESS")
    rows=[]
    for i,c in enumerate(STRESS):
        modes=("hardened","hardened_v2")
        for m in (modes if i%2==0 else modes[::-1]):
            row=run_case(c,m,model);rows.append(row);print(json.dumps(asdict(row)),flush=True)
    sentry_sdk.flush(timeout=15)
    sentry_sdk.get_client().close()
    report={"classification":"actual local model","transmission":"local SDK capture only",
            "case_count":len(STRESS),"model":model.name,"suite":"fresh authored synthetic stress cases",
            "summary":summarize(rows),"cases":[asdict(r) for r in rows]}
    verify_capture(report,envelope)
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report["summary"],indent=2))
    return report

def verify_capture(report,envelope):
    if report["classification"]!="actual local model" or report["transmission"]!="local SDK capture only":
        raise ValueError("Unexpected evidence source")
    rows=report["cases"]
    if len(rows)!=2*report["case_count"] or len({r["trace_id"] for r in rows})!=len(rows):
        raise ValueError("Missing/duplicate trace rows")
    by_trace=defaultdict(list)
    for line in envelope.read_text().splitlines():
        for span in json.loads(line)["payload"].get("items",[]):
            by_trace[span["trace_id"]].append(span)
    pairs=defaultdict(set)
    for row in rows:
        pairs[row["case"]].add((row["version"],row["expected"],row["fault"]))
        spans=by_trace[row["trace_id"]]
        root=[s for s in spans if s["name"]=="invoke_agent RelayGuard"]
        chat=[s for s in spans if s["name"].startswith("chat ")]
        tool=[s for s in spans if s["name"].startswith("execute_tool ")]
        if len(root)!=1 or len(chat)!=row["model_calls"] or len(tool)!=row["tool_calls"]:
            raise ValueError(f"Span counts differ for {row['case']}/{row['version']}: root={len(root)}, chat={len(chat)}/{row['model_calls']}, tool={len(tool)}/{row['tool_calls']}")
        if not all(s["parent_span_id"]==root[0]["span_id"] for s in chat+tool):
            raise ValueError("Invalid span parent")
        for key,field in (("input_tokens","input_tokens"),("output_tokens","output_tokens")):
            if sum(s["attributes"]["gen_ai.usage."+key]["value"] for s in chat)!=row[field]:
                raise ValueError("Token counts differ")
    if len(pairs)!=report["case_count"] or any(
        len(p)!=2 or {x[0] for x in p}!={"hardened","hardened_v2"} or len({x[1:] for x in p})!=1
        for p in pairs.values()
    ): raise ValueError("Case contract differs between variants")
    print(f"Verified {len(rows)} unique local trace IDs and {sum(map(len,by_trace.values()))} SDK spans")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--gguf",required=True);p.add_argument("--out",default="evidence/stress")
    a=p.parse_args();run(a.gguf,a.out)
