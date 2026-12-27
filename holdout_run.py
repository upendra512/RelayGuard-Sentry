"""Paired post-freeze evaluation of existing guards, actual CPU inference only."""
import argparse, hashlib, json, os, time
from dataclasses import asdict
from pathlib import Path
import sentry_sdk
from agent import Model, run_case, setup_tracing, summarize
from holdout_cases import HOLDOUT
from stress_run import verify_capture

def run(gguf, out):
    if os.environ.get("SENTRY_DSN"):
        raise RuntimeError("No cloud ingestion permitted for this evaluation")
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    envelope = out / "sdk-envelopes.jsonl"
    report_path = out / "report.json"
    if envelope.exists() or report_path.exists():
        raise RuntimeError("Use a fresh directory")
    root = Path(__file__).resolve().parent
    frozen = {f: hashlib.sha256((root/f).read_bytes()).hexdigest() for f in
              ("holdout_cases.py", "agent.py", "guard_v2.py")}
    setup_tracing(envelope, False, "relayguard@frozen-holdout")
    model = Model("gguf", "Qwen2.5-0.5B-Instruct-Q4_K_M", gguf)
    model.classify("My password reset fails.", "ACCESS")
    rows = []
    for i, case in enumerate(HOLDOUT):
        variants = ("hardened", "hardened_v2")
        for variant in (variants if i % 2 == 0 else variants[::-1]):
            row = run_case(case, variant, model); rows.append(row)
            print(json.dumps(asdict(row)), flush=True)
            # Drain SDK buffers after each completed trace, outside measured execution.
            sentry_sdk.flush(timeout=15)
    # SDK 3.1.0 batches completed spans asynchronously: the failed run omitted
    # exactly the final trace when the client closed. End the isolation scope,
    # then allow bounded background delivery before verifying all spans. No
    # agent reruns, fabricated spans, dropped rows or cloud transport.
    sentry_sdk.new_trace()
    deadline = time.monotonic() + 20
    last_id = rows[-1].trace_id
    while time.monotonic() < deadline:
        sentry_sdk.flush(timeout=5)
        if envelope.exists() and last_id in envelope.read_text(encoding="utf-8"):
            break
        time.sleep(0.5)
    sentry_sdk.flush(timeout=15)
    sentry_sdk.get_client().close()
    report = {"classification": "actual local model", "transmission": "local SDK capture only",
              "suite": "frozen newly authored synthetic tickets; not independently sampled",
              "case_count": len(HOLDOUT), "model": model.name, "frozen_sha256": frozen,
              "summary": summarize(rows), "cases": [asdict(r) for r in rows]}
    verify_capture(report, envelope)
    report_path.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(report["summary"], indent=2), flush=True)
    return report

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--gguf", required=True); p.add_argument("--out", required=True)
    a = p.parse_args(); run(a.gguf, a.out)
