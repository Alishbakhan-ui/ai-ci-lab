import os
import subprocess
import sys

import joblib
import pandas as pd

FEATURES = ["files_changed", "lines_changed", "deps_updated",
            "test_duration_trend", "author_recent_commits"]   # Task 2: 2 new features
MARKER = "<!-- ai-ci-risk-report -->"   # Task 3: lets the workflow find and update its own comment


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def diff_features(base):
    files = lines = deps = test_added = test_deleted = 0
    for row in git("diff", "--numstat", f"{base}...HEAD").splitlines():
        added, deleted, path = row.split("\t", 2)
        files += 1
        if added == "-":            # binary file: no line counts
            continue
        added, deleted = int(added), int(deleted)
        lines += added + deleted
        if path.endswith("requirements.txt"):
            deps += added           # each added requirements line = one dependency change
        if path.startswith("tests/"):
            test_added += added
            test_deleted += deleted

    # test_duration_trend: growth of the test code as a proxy for how much slower the tests get
    current_test_lines = 0
    if os.path.isdir("tests"):
        for name in os.listdir("tests"):
            if name.endswith(".py"):
                with open(os.path.join("tests", name), errors="ignore") as f:
                    current_test_lines += sum(1 for _ in f)
    base_test_lines = max(current_test_lines - test_added + test_deleted, 1)
    trend = max(-0.5, min(1.0, (test_added - test_deleted) / base_test_lines))

    # author_recent_commits: commits by the same author on the base branch in the last 30 days
    author = git("log", "-1", "--no-merges", "--format=%ae").strip()
    recent = git("log", base, "--since=30 days ago", f"--author={author}", "--oneline")
    return {
        "files_changed": files,
        "lines_changed": lines,
        "deps_updated": deps,
        "test_duration_trend": round(trend, 3),
        "author_recent_commits": len(recent.splitlines()),
    }


feats = diff_features(sys.argv[1] if len(sys.argv) > 1 else "origin/main")

# TODO 1: load the model and get the failure probability
model = joblib.load("ml/model.joblib")
X = pd.DataFrame([feats])[FEATURES]
prob = float(model.predict_proba(X)[0][1])

# TODO 2: LOW / MEDIUM / HIGH
if prob < 0.30:
    level = "LOW"
elif prob < 0.60:
    level = "MEDIUM"
else:
    level = "HIGH"

# TODO 3: print the result and the top 2 reasons (coef * value for logistic regression)
if hasattr(model, "coef_"):
    weights = model.coef_[0] * X.iloc[0].values
else:  # random forest: importance * value scaled by the training mean
    means = pd.read_csv("ml/build_history.csv")[FEATURES].abs().mean().values
    weights = model.feature_importances_ * X.iloc[0].values / means
reasons = sorted(zip(FEATURES, weights), key=lambda t: t[1], reverse=True)[:2]

print(f"Build risk: {level} ({prob:.2f})")
print("Top reasons:")
for name, w in reasons:
    print(f"  - {name} = {feats[name]} (contribution {w:+.2f})")

# TODO 4: risk_comment.md and risk_level.txt
path = {"LOW": "fast path: core tests only", "MEDIUM": "full test suite",
        "HIGH": "full test suite and extra review"}[level]
md = [MARKER, f"## Build risk: {level} ({prob:.2f})", "", f"Pipeline path: **{path}**", "",
      "| Signal | Value |", "|---|---|"]
md += [f"| {k} | {v} |" for k, v in feats.items()]
md += ["", "**Top reasons:**"]
md += [f"- `{name}` = {feats[name]} (contribution {w:+.2f})" for name, w in reasons]
md += ["", "_The score is a guide, not a guarantee: "
       "the full suite still runs before a release._", ""]
with open("risk_comment.md", "w") as f:
    f.write("\n".join(md))
with open("risk_level.txt", "w") as f:
    f.write(level + "\n")

# TODO 5: step output for GitHub Actions
if os.environ.get("GITHUB_OUTPUT"):
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        f.write(f"level={level}\n")
