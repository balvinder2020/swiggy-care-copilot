
import pandas as pd
import numpy as np
from pathlib import Path
from src.train import load_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance

X_train, X_test, y_train, y_test = load_split()

results = []
removed = []

for penalty in ["l1", "l2"]:
    model = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            penalty=penalty,
            solver="liblinear",
            C=1.0,
            random_state=42,
            max_iter=2000
        ))
    ])

    model.fit(X_train, y_train)
    coef = model.named_steps["classifier"].coef_[0]

    results.append({
        "Regularization": penalty.upper(),
        "Zero Coefficients": int(np.sum(coef == 0))
    })

    if penalty == "l1":
        removed = X_train.columns[coef == 0].tolist()

regularization = pd.DataFrame(results)

rf = RandomForestClassifier(
    n_estimators=150,
    oob_score=True,
    random_state=42,
    n_jobs=2
)

rf.fit(X_train, y_train)

perm = permutation_importance(
    rf, X_test, y_test,
    scoring="roc_auc",
    n_repeats=10,
    random_state=42,
    n_jobs=2
)

importance = pd.DataFrame({
    "Feature": X_train.columns,
    "Impurity Importance": rf.feature_importances_,
    "Permutation Importance": perm.importances_mean,
    "Permutation Std": perm.importances_std
})

top10 = importance.sort_values(
    "Impurity Importance",
    ascending=False
).head(10)

no_signal = top10.loc[
    top10["Permutation Importance"] <= 0,
    "Feature"
].tolist()

print(regularization)
print("\nL1 Removed Features:", removed)
print("\nOOB Score:", rf.oob_score_)
print("\nTop 10 Features:")
print(top10.to_string(index=False))
print("\nNon-positive permutation importance:", no_signal)

path = Path("docs/modelling_report.md")

report = path.read_text(encoding="utf-8")
report = report.split("\n## Regularization")[0]

report += (
    "\n## Regularization\n\n"
    + regularization.to_markdown(index=False)
    + f"\n\nL1 removed features: {removed}"
    + "\nBoth models used liblinear and C=1.0."
    + "\n\n## Feature Importance\n\n"
    + f"OOB Score: {rf.oob_score_:.4f}\n\n"
    + top10.to_markdown(index=False)
    + f"\n\nNon-positive permutation importance: {no_signal}"
    + "\nThese features show no positive measured "
      "signal in this permutation test."
)

path.write_text(report, encoding="utf-8")
