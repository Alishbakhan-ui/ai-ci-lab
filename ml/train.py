import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (confusion_matrix, f1_score, precision_score, recall_score,
                             roc_auc_score)
from sklearn.model_selection import train_test_split

OLD_FEATURES = ["files_changed", "lines_changed", "deps_updated"]
# Task 2: two new features added
FEATURES = OLD_FEATURES + ["test_duration_trend", "author_recent_commits"]
df = pd.read_csv("ml/build_history.csv")
y = df["failed"]

# TODO 1: 75/25 split, stratified, fixed random_state (same rows for every model)
train_idx, test_idx = train_test_split(df.index, test_size=0.25, stratify=y, random_state=42)


def make_models():
    # TODO 2: the two models
    return {
        "logreg": LogisticRegression(max_iter=5000),
        "forest": RandomForestClassifier(random_state=42),
    }


def evaluate(features, label):
    X_train, X_test = df.loc[train_idx, features], df.loc[test_idx, features]
    y_train, y_test = y[train_idx], y[test_idx]
    results, fitted = {}, {}
    print(f"--- {label} ({len(features)} features) ---")
    for name, model in make_models().items():
        # TODO 3: fit, predict, print precision, recall and false alarm rate
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
        r = {
            "precision": precision_score(y_test, pred),
            "recall": recall_score(y_test, pred),
            "false_alarm": fp / (fp + tn),
            "f1": f1_score(y_test, pred),
            # Practice Q2: ROC-AUC uses the predicted probabilities, not the 0/1 predictions
            "roc_auc": roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]),
        }
        results[name], fitted[name] = r, model
        print(f"{name:<7} precision={r['precision']:.3f}  recall={r['recall']:.3f}  "
              f"false_alarm={r['false_alarm']:.3f}  f1={r['f1']:.3f}  roc_auc={r['roc_auc']:.3f}")
    return results, fitted


before, _ = evaluate(OLD_FEATURES, "Before")
after, models = evaluate(FEATURES, "After")

# Practice Q2: three largest random forest feature importances, descending
importances = pd.Series(models["forest"].feature_importances_, index=FEATURES)
print("Top 3 random forest feature importances:")
for name, value in importances.sort_values(ascending=False).head(3).items():
    print(f"  {name:<22} {value:.3f}")

# TODO 4 / Task 2: save whichever model performs better (highest F1) with the new features
best = max(after, key=lambda name: after[name]["f1"])
joblib.dump(models[best], "ml/model.joblib")
print(f"Saved {best} to ml/model.joblib")

# Task 2: metrics.md
names = {"logreg": "Logistic regression", "forest": "Random forest"}
lines = [
    "# Build failure model: before vs after new features",
    "",
    "Test set: 25% of 600 builds (stratified, random_state=42).",
    "Before = files_changed, lines_changed, deps_updated.",
    "After = before + test_duration_trend, author_recent_commits.",
    "",
    "| Model | Features | Precision | Recall | False alarm rate | F1 |",
    "|---|---|---|---|---|---|",
]
for name in ["logreg", "forest"]:
    for label, res in [("Before (3)", before), ("After (5)", after)]:
        r = res[name]
        lines.append(f"| {names[name]} | {label} | {r['precision']:.3f} | {r['recall']:.3f} | "
                     f"{r['false_alarm']:.3f} | {r['f1']:.3f} |")
other = "forest" if best == "logreg" else "logreg"
lines += [
    "",
    f"**Choice:** The saved model is {names[best].lower()} with the 5 features"
    + (" (still the best, so no switch was needed)" if best == "logreg"
       else " (switched from logistic regression)")
    + ", because it "
    f"has the best F1 ({after[best]['f1']:.3f} vs {after[other]['f1']:.3f}), which balances "
    "catching failed builds (recall) against false alarms.",
    "",
]
open("ml/metrics.md", "w").write("\n".join(lines))
print("Wrote ml/metrics.md")
