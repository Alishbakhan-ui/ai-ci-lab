# Build failure model: before vs after new features

Test set: 25% of 600 builds (stratified, random_state=42).
Before = files_changed, lines_changed, deps_updated.
After = before + test_duration_trend, author_recent_commits.

| Model | Features | Precision | Recall | False alarm rate | F1 |
|---|---|---|---|---|---|
| Logistic regression | Before (3) | 0.643 | 0.562 | 0.233 | 0.600 |
| Logistic regression | After (5) | 0.721 | 0.688 | 0.198 | 0.704 |
| Random forest | Before (3) | 0.554 | 0.484 | 0.291 | 0.517 |
| Random forest | After (5) | 0.583 | 0.547 | 0.291 | 0.565 |

**Choice:** The saved model is logistic regression with the 5 features (still the best, so no switch was needed), because it has the best F1 (0.704 vs 0.565), which balances catching failed builds (recall) against false alarms.
