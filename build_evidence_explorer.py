"""Create an offline, interactive index of already published, sanitized traces.

This is NOT a Sentry interface or a new execution. No network or model required.
"""
from pathlib import Path
import json
from audit_published_evidence import audit

ROOT=Path(__file__).resolve().parent
def build(out=ROOT/"evidence-explorer.html"):
    sources={}
    for key,filename,count in (("cloud","pilot-evidence.json",6),("local","evidence-summary.json",40)):
        audit(ROOT/filename,count,key=="cloud")
        data=json.loads((ROOT/filename).read_text())
        # Use only the reviewed, published report fields (no raw SDK envelopes).
        fields=("case","version","fault","expected","result","correct","model_calls","tool_calls","input_tokens","output_tokens","duration_ms","trace_id","contract_mismatches","route_overrides","policy_calls","guard_calls","guard_reason","cohort","error")
        sources[key]=[{k:row.get(k) for k in fields} for row in data["cases"]]
    payload=json.dumps(sources,separators=(",",":"),ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    template=(ROOT/"explorer-template.html").read_text()
    if template.count("__REVIEWED_DATA__")!=1: raise ValueError("Invalid template slot")
    Path(out).write_text(template.replace("__REVIEWED_DATA__",payload),encoding="utf-8")
    print(f"Built {Path(out).name}: {sum(map(len,sources.values()))} verified published rows")
if __name__=="__main__":build()
