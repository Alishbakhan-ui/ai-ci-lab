import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600
df = pd.DataFrame({
    "files_changed": rng.integers(1, 40, n),
    "lines_changed": rng.integers(5, 1500, n),
    "deps_updated": rng.integers(0, 8, n),
    # Task 2: two new features
    # change in test-suite duration vs the previous build
    # (-0.5 = 50% faster, 1.0 = twice as slow)
    "test_duration_trend": rng.uniform(-0.5, 1.0, n).round(3),
    # commits by the same author in the last 30 days (experienced authors break fewer builds)
    "author_recent_commits": rng.integers(0, 25, n),
})

# TODO 1: failure score that grows with every risky feature (plus a little noise)
score = (
    0.04 * df["files_changed"]
    + 0.0015 * df["lines_changed"]
    + 0.25 * df["deps_updated"]
    + 2.0 * df["test_duration_trend"]
    - 0.12 * df["author_recent_commits"]
    - 2.3
    + rng.normal(0, 0.3, n)
)

# TODO 2: score -> probability -> sampled 0/1 label
probability = 1 / (1 + np.exp(-score))
df["failed"] = (rng.random(n) < probability).astype(int)
df.to_csv("ml/build_history.csv", index=False)
print(f"build_history.csv: {n} builds, failure rate {df['failed'].mean():.0%}")

# TODO 3: test_runs.csv -> 5 tests x 20 runs, some of them flaky
fail_chance = {
    "test_parse_orders": 0.0,
    "test_order_total": 0.0,
    "test_bad_line_raises": 0.0,
    "test_checkout_api": 0.35,
    "test_payment_timeout": 0.45,
}
rows = []
for test, chance in fail_chance.items():
    for run in range(1, 21):
        result = "fail" if rng.random() < chance else "pass"
        rows.append({"test": test, "run": run, "result": result})
pd.DataFrame(rows).to_csv("ml/test_runs.csv", index=False)
print("test_runs.csv: 5 tests x 20 runs")
