"""One intentionally small paired cloud demonstration, using the existing free project.
The selected fictional tickets are a demonstration from the previous stress suite,
including one control. These are NOT an unseen or independently sampled test.
This script is never called during tests.
"""
from dataclasses import asdict
import argparse, json, os
from pathlib import Path
import sentry_sdk
from agent import Model, run_case, setup_tracing, summarize
from stress_cases import STRESS
SELECTED=("S01","S04","S05","S09","S13","S21")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--gguf",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    if not os.environ.get("SENTRY_DSN"):
        p.error("Missing approved project DSN; no upload attempted")
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    target=out/"report.json"
    if target.exists():p.error("Refusing to overwrite pilot evidence")
    tickets={c[0]:c for c in STRESS}
    if any(k not in tickets for k in SELECTED) or len(SELECTED)!=6:
        p.error("Six-case pilot contract invalid")
    setup_tracing(out/"unused.jsonl",True,"relayguard@cloud-guard-v2-demo")
    model=Model("gguf","Qwen2.5-0.5B-Instruct-Q4_K_M",a.gguf)
    model.classify("My password reset fails.","ACCESS")
    results=[]
    try:
        for i,key in enumerate(SELECTED):
            variants=("hardened","hardened_v2")
            for v in (variants if i%2==0 else variants[::-1]):
                row=run_case(tickets[key],v,model);results.append(row)
                print("CLOUD_PILOT_ROW "+json.dumps(asdict(row)),flush=True)
        sentry_sdk.flush(timeout=15)
    finally:
        sentry_sdk.get_client().close()
    rows=[asdict(r) for r in results]
    if len(rows)!=12 or len({r["trace_id"] for r in rows})!=12:
        raise RuntimeError("Unexpected trace count")
    report={"classification":"actual CPU model, cloud delivery requested; verify actual Sentry receipt separately",
            "suite":"six previously examined stress tickets, deliberately selected demonstration, including one control",
            "release":"relayguard@cloud-guard-v2-demo","selected":SELECTED,"summary":summarize(results),"cases":rows}
    target.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("CLOUD_PILOT_SUMMARY "+json.dumps(report["summary"]),flush=True)
if __name__=="__main__":main()
