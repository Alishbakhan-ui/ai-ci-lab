import json
import os
import sys

# Task 4: thresholds can be changed with environment variables
LIMITS = {
    "p95_ms": float(os.environ.get("P95_LIMIT", "0.10")),
    "p99_ms": float(os.environ.get("P99_LIMIT", "0.20")),
    "peak_kb": float(os.environ.get("MEM_LIMIT", "0.15")),
    "mean_ms": float(os.environ.get("MEAN_LIMIT", "0.20")),     # Practice Q3
}

# TODO 1: read baseline and current
with open("perf/baseline.json") as f:
    baseline = json.load(f)
with open("perf/current.json") as f:
    current = json.load(f)

# TODO 2: fail if any metric is worse than its limit
failed = False
for metric, limit in LIMITS.items():
    base, cur = baseline[metric], current[metric]
    change = (cur - base) / base
    status = "FAIL" if change > limit else "ok"
    failed = failed or change > limit
    print(f"{metric:<8} baseline={base:<10} current={cur:<10} "
          f"change={change:+.1%} (limit +{limit:.0%})  {status}")

if failed:
    print("Performance gate FAILED: the pull request is slower than main")
    sys.exit(1)

# TODO 3
print("Performance OK")
