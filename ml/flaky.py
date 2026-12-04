import pandas as pd

df = pd.read_csv("ml/test_runs.csv").sort_values(["test", "run"])

# TODO 1: 1/0 column for failed runs
df["fail"] = (df["result"] == "fail").astype(int)

# TODO 2: flips per test (a run whose result differs from the previous run)
flips = df.groupby("test")["fail"].apply(lambda s: int((s.diff().fillna(0) != 0).sum()))
runs = df.groupby("test")["run"].count()

# TODO 3: flip rate = flips / (runs - 1), ranked
report = pd.DataFrame({"runs": runs, "flips": flips})
report["flip_rate"] = (report["flips"] / (report["runs"] - 1)).round(3)
report = report.sort_values("flip_rate", ascending=False)
print(report.to_string())

# TODO 4: quarantine tests with flip rate >= 0.20
quarantined = report[report["flip_rate"] >= 0.20].index.tolist()
with open("quarantine.txt", "w") as f:
    f.write("".join(t + "\n" for t in quarantined))
print(f"\nQuarantined ({len(quarantined)}): {', '.join(quarantined) or 'none'}")
