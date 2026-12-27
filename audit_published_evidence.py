"""Recompute published RelayGuard metrics offline; no network, secrets or dependencies.

Validates consistency of sanitized exports, not the authenticity of Sentry receipt,
fresh model execution, or production accuracy. Inspect the separately linked cloud
run and screenshots for provenance.
"""
from collections import Counter
from pathlib import Path
from statistics import median
import json
import re

ROOT = Path(__file__).resolve().parent
VARIANTS = ("baseline", "fixed", "hardened")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def audit(path, expected_count, cloud):
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data["cases"]
    require(len(rows) == 3 * expected_count, f"{path.name}: wrong row count")
    require({r["version"] for r in rows} == set(VARIANTS), "unknown variant")
    ids = [r["trace_id"] for r in rows]
    require(len(ids) == len(set(ids)), "duplicate trace IDs")
    require(all(re.fullmatch("[0-9a-f]{32}", x) for x in ids), "invalid trace ID")
    reference = None
    result = {}
    for variant in VARIANTS:
        cases = [r for r in rows if r["version"] == variant]
        require(len(cases) == expected_count, f"{variant}: wrong case count")
        counts = Counter(r["case"] for r in cases)
        require(all(n == 1 for n in counts.values()), "duplicate case in variant")
        contract = {r["case"]: (r["expected"], r["fault"]) for r in cases}
        if reference is None:
            reference = contract
        require(contract == reference, "variants do not share the same case contract")
        for row in cases:
            require(row["backend"] == "gguf", "non-GGUF row")
            require(row["correct"] == (row["result"] == row["expected"]), "incorrect correctness flag")
            require(row["tool_calls"] == row["policy_calls"] + row["guard_calls"], "tool count mismatch")
            for key in ("model_calls", "policy_calls", "guard_calls", "input_tokens",
                        "output_tokens", "contract_mismatches", "route_overrides"):
                require(type(row[key]) is int and row[key] >= 0, f"invalid {key}")
        recomputed = {"cases": len(cases), "correct": sum(r["correct"] for r in cases)}
        for key in ("model_calls", "policy_calls", "guard_calls", "tool_calls",
                    "input_tokens", "output_tokens", "contract_mismatches", "route_overrides"):
            recomputed[key] = sum(r[key] for r in cases)
        recomputed["total_tokens"] = recomputed["input_tokens"] + recomputed["output_tokens"]
        recomputed["median_latency_ms"] = round(median(r["duration_ms"] for r in cases), 2)
        recomputed["review_count"] = sum(r["result"] == "human_review" for r in cases)
        recomputed["wrong_nonreview_routes"] = sum(not r["correct"] and r["result"] != "human_review" for r in cases)
        recomputed["redundant_model_calls"] = sum(r["redundant_calls"] for r in cases)
        summary = next(s for s in data["summary"] if s["variant"] == variant) if cloud else data["summary"][variant]
        for key, value in recomputed.items():
            if key in summary:
                require(abs(summary[key] - value) < 0.011, f"{variant}: {key} differs")
        result[variant] = recomputed
    print(f"{path.name}: {len(rows)} trace rows; {expected_count} cases × 3 variants")
    for variant, metrics in result.items():
        print(f"  {variant:9} correct={metrics['correct']}/{expected_count} "
              f"model calls={metrics['model_calls']} tools={metrics['tool_calls']} "
              f"tokens={metrics['total_tokens']} mismatches={metrics['contract_mismatches']}")
    return set(ids), result


def main():
    cloud_ids, cloud = audit(ROOT / "pilot-evidence.json", 6, cloud=True)
    local_ids, local = audit(ROOT / "evidence-summary.json", 40, cloud=False)
    require(not cloud_ids & local_ids, "local and cloud trace IDs overlap")
    require(sum(v["tool_calls"] for v in cloud.values()) == 44, "cloud tool totals differ")
    for name, metrics in (("cloud", cloud), ("local", local)):
        reduction = 100 * (1 - metrics["hardened"]["total_tokens"] / metrics["baseline"]["total_tokens"])
        print(f"{name}: baseline-to-hardened token reduction {reduction:.1f}%")
    print("PASS: all 138 distinct exported trace rows reconcile. No network requests.")


if __name__ == "__main__":
    main()
