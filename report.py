"""Render comparison from actual JSON evidence. No fabricated Sentry UI."""
from pathlib import Path
from html import escape
import json,argparse

def render(files, out):
    reports=[json.loads(Path(f).read_text()) for f in files]
    summaries={}
    for report in reports:
        if not isinstance(report,dict) or not isinstance(report.get("summary"),dict) or not isinstance(report.get("cases"),list):
            raise ValueError("Invalid report structure")
        duplicate=summaries.keys() & report["summary"].keys()
        if duplicate: raise ValueError("Duplicate variants across reports: "+", ".join(sorted(duplicate)))
        summaries.update(report["summary"])
    cases=[x for r in reports for x in r["cases"]]
    mode_names={"baseline":"Legacy contract","fixed":"Contract fix","hardened":"Verified route"}
    modes=[m for m in mode_names if m in summaries]
    if not modes: raise ValueError("Reports contain no recognized agent variants")
    actual=all(r["classification"]=="actual local model" for r in reports)
    def metric(m,key):
        d=summaries[m]
        if key=="tokens":
            return d.get("input_tokens")+d.get("output_tokens") if d.get("input_tokens") is not None else "—"
        return d.get(key,"—")
    def table_row(label,key):
        vals=[metric(m,key) for m in modes]
        return "<tr><th>"+escape(label)+"</th>"+''.join(f"<td>{escape(str(v))}</td>" for v in vals)+"</tr>"
    charts=""
    for label,key in [("Model calls","model_calls"),("Model tokens","tokens"),("Correct routes","correct")]:
        vals=[metric(m,key) for m in modes];maxval=max([v for v in vals if isinstance(v,(int,float))]+[1])
        charts+=f"<section class='chart'><h3>{label}</h3>"+''.join(f"<div class='barrow'><span>{mode_names[m]}</span><div class='track'><i class='{m}' style='width:{(v/maxval*100) if isinstance(v,(int,float)) else 0:.1f}%'></i></div><strong>{v}</strong></div>" for m,v in zip(modes,vals))+"</section>"
    rows="".join(f"<tr><td>{escape(c['case'])}</td><td>{escape(c['version'])}</td><td>{escape(c['fault'])}</td><td>{escape(c['result'])}</td><td class={'ok' if c['correct'] else 'bad'}>{'Correct' if c['correct'] else 'Miss'}</td><td>{c['model_calls']}</td><td>{(c['input_tokens']+c['output_tokens']) if c['input_tokens'] is not None else '—'}</td><td><code>{escape(c['trace_id'])}</code></td></tr>" for c in cases)
    verified=summaries.get("hardened",summaries.get("fixed",{}))
    b=summaries.get("baseline",{})
    reduced=round((1-verified.get("model_calls",0)/b["model_calls"])*100,1) if b.get("model_calls") else "—"
    title="Actual local model · captured Sentry SDK envelopes" if actual else "Fixture-only regression evidence"
    html=f"""<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>RelayGuard · Debug evidence</title><style>
*{{box-sizing:border-box}}body{{background:#f4f6fb;color:#17253d;font:15px system-ui;margin:0}}main{{max-width:1320px;margin:auto;padding:28px}}header{{padding:30px;border-radius:18px;background:#122544;color:white}}header p{{color:#c6d6f0}}h1{{margin:0;font-size:38px}}h2{{margin:12px 0}}.label{{font-size:12px;text-transform:uppercase;letter-spacing:1px;color:#56718d}}.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:18px 0}}.card,.chart,article{{background:white;border:1px solid #dbe3ed;border-radius:16px;padding:20px}}.big{{font-size:36px;font-weight:750;color:#16836f}}.cards p{{color:#53667e;margin:4px 0}}.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}.barrow{{display:grid;grid-template-columns:100px 1fr 48px;align-items:center;gap:8px;font-size:12px;margin:12px 0}}.track{{background:#eef1f6;height:12px;border-radius:9px;overflow:hidden}}i{{display:block;height:100%;border-radius:9px}}i.baseline{{background:#d18884}}i.fixed{{background:#6389c4}}i.hardened{{background:#20a58c}}article{{margin:18px 0;overflow:auto}}table{{border-collapse:collapse;width:100%;font-size:13px}}td,th{{text-align:left;padding:10px;border-bottom:1px solid #e5eaf0;white-space:nowrap}}thead{{background:#eff4f9}}.ok{{color:#087662;font-weight:700}}.bad{{color:#b24742;font-weight:700}}code{{font-size:11px}}.note{{background:#fff6de;border:1px solid #e9d9b5;border-radius:12px;padding:14px;line-height:1.55}}@media(max-width:850px){{main{{padding:12px}}.grid,.cards{{grid-template-columns:1fr}}}}</style>
<main><header><div class='label' style='color:#b7d1e9'>Controlled support-agent experiment</div><h1>RelayGuard</h1><p>{escape(title)} — not the Sentry cloud dashboard.</p></header><div class='cards'><div class='card'><span class='label'>Model calls reduced</span><div class='big'>{reduced}%</div><p>Compared with controlled baseline</p></div><div class='card'><span class='label'>Verified routes</span><div class='big'>{verified.get('correct','—')}/{verified.get('cases','—')}</div><p>Designed fictional cases, not production accuracy</p></div><div class='card'><span class='label'>Paid model API cost</span><div class='big'>$0</div><p>Local inference; hardware and power excluded</p></div></div><div class='grid'>{charts}</div>
<article><h2>What changed</h2><p>1. Legacy status contract misinterprets successful lookup results. 2. Corrected adapter eliminates duplicate inference. 3. Independent routing anchors detect disagreement and send ambiguous requests to human review.</p>
<table><thead><tr><th>Metric</th>{''.join(f'<th>{mode_names[m]}</th>' for m in modes)}</tr></thead><tbody>{''.join(table_row(label,key) for label,key in [('Correct outcomes','correct'),('Model calls','model_calls'),('Tool calls','tool_calls'),('Policy calls','policy_calls'),('Guard calls','guard_calls'),('Unsafe routes','unsafe_routes'),('Wrong non-review routes','wrong_nonreview_routes'),('Review outcomes','review_count'),('Input tokens','input_tokens'),('Output tokens','output_tokens'),('Contract mismatches','contract_mismatches'),('Route disagreements corrected','route_overrides'),('Median latency, ms','median_latency_ms')])}</tbody></table><p class='note'>The legacy fault is deliberately introduced to reproduce a common integration failure. The contract-only fix exposes model misrouting; the independent guard checks supported topics and routes uncertainty to humans. Latencies are affected by model warm-up and cache state, so no causal speedup claim is made. Local SDK envelopes are evidence of instrumentation, not receipt by Sentry servers.</p></article>
<article><h2>Trace index</h2><table><thead><tr><th>Case</th><th>Variant</th><th>Tool condition</th><th>Outcome</th><th>Score</th><th>Model calls</th><th>Tokens</th><th>Actual trace ID</th></tr></thead><tbody>{rows}</tbody></table></article></main></html>"""
    output=Path(out)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(html,encoding="utf-8")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("files",nargs="+");p.add_argument("--out",default="report.html");a=p.parse_args();render(a.files,a.out)
