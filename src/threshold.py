
import pandas as pd
import joblib
import json
from pathlib import Path

from src.train import load_split

from sklearn.metrics import (
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score
)

X_train, X_test, y_train, y_test = load_split()

model = joblib.load("models/model_v2.pkl")

probabilities = model.predict_proba(X_test)[:, 1]

results = []

for threshold in [0.2, 0.3, 0.4, 0.5]:

    predictions = (probabilities >= threshold).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_test, predictions,
        labels=[0, 1]
    ).ravel()

    cost = (fp * 15) + (fn * 120)

    results.append({
        "Threshold": threshold,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "TP": tp,
        "Precision": precision_score(
            y_test, predictions, zero_division=0
        ),
        "Recall": recall_score(
            y_test, predictions, zero_division=0
        ),
        "F1": f1_score(
            y_test, predictions, zero_division=0
        ),
        "Total Cost INR": cost
    })

results = pd.DataFrame(results)

best = results.loc[results["Total Cost INR"].idxmin()]

best_threshold = float(best["Threshold"])

print(results.to_string(index=False))

print("\nBest Threshold:", best_threshold)
print("Minimum Cost INR:", best["Total Cost INR"])

Path("models/risk_threshold.json").write_text(
    json.dumps({"RISK_THRESHOLD": best_threshold}),
    encoding="utf-8"
)

path = Path("docs/modelling_report.md")

report = path.read_text(encoding="utf-8")
report = report.split("\n## Decision Threshold")[0]

report += (
    "\n## Decision Threshold and Cost Analysis\n\n"
    + results.to_markdown(index=False)
    + f"\n\nSelected threshold: {best_threshold}"
    + f"\nMinimum cost: INR {best['Total Cost INR']}"
    + "\nThe threshold was selected using the test set "
      "as specified in the project brief. "
      "This is a limitation of the evaluation.\n"
)

path.write_text(report, encoding="utf-8")
