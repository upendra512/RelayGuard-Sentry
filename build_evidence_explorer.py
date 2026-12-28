"""Create an offline, interactive index of already published, sanitized traces.

This is NOT a Sentry interface or a new execution. No network or model required.
"""
from pathlib import Path
import json, base64
from audit_published_evidence import audit
from audit_stress_evidence import audit as audit_stress
from audit_cloud_guard_demo import audit as audit_followup
from evaluation_cases import ALL
from stress_cases import STRESS
from holdout_cases import HOLDOUT
from audit_holdout import audit as audit_holdout

ROOT=Path(__file__).resolve().parent
def build(out=ROOT/"evidence-explorer.html"):
    sources={}
    cohorts=[("cloud","pilot-evidence.json",6,ALL),("local","evidence-summary.json",40,ALL),("stress","stress-evidence.json",32,STRESS),("followup","cloud-guard-evidence.json",6,STRESS)]
    if (ROOT/"holdout-evidence.json").exists(): cohorts.append(("holdout","holdout-evidence.json",len(HOLDOUT),HOLDOUT))
    for key,filename,count,fixtures in cohorts:
        if key=="holdout": audit_holdout(ROOT/filename)
        elif key=="stress": audit_stress(ROOT/filename)
        elif key=="followup": audit_followup(ROOT/filename)
        else: audit(ROOT/filename,count,key=="cloud")
        data=json.loads((ROOT/filename).read_text())
        tickets={c[0]:c[1] for c in fixtures}
        # Only reviewed report fields and public fictional fixture text; never raw SDK payloads.
        fields=("case","version","fault","expected","result","correct","model_calls","tool_calls","input_tokens","output_tokens","duration_ms","trace_id","contract_mismatches","route_overrides","policy_calls","guard_calls","guard_reason","cohort","error")
        sources[key]=[{**{k:row.get(k) for k in fields},"ticket":tickets[row["case"]]} for row in data["cases"]]
    payload=json.dumps(sources,separators=(",",":"),ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    template=(ROOT/"explorer-template.html").read_text()
    if template.count("__REVIEWED_DATA__")!=1 or template.count("__TRACE_IMAGES__")!=1: raise ValueError("Invalid template slot")
    screenshots={key:"data:image/jpeg;base64,"+base64.b64encode((ROOT/"proof"/filename).read_bytes()).decode("ascii") for key,filename in (("before","sentry-cloud-v1-s13.jpg"),("after","sentry-cloud-v2-s13.jpg"))}
    Path(out).write_text(template.replace("__REVIEWED_DATA__",payload).replace("__TRACE_IMAGES__",json.dumps(screenshots,separators=(",",":"))),encoding="utf-8")
    print(f"Built {Path(out).name}: {sum(map(len,sources.values()))} verified published rows")
if __name__=="__main__":build()
